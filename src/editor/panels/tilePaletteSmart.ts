// 브러시 · 낱장 타일(고급).
//
// 칠하기는 여기서 다시 만들지 않는다. 브러시 카드는 대표 칸을 고르거나
// (오토타일은 기존 엔진이 이웃을 맞춘다) structureKit 스탬프를 켠다.
// 낱장 탭은 메타데이터 이름으로 용도별 묶음을 보여주고, 칸 격자 자체는 tilePalette 가 유지한다.

import { requestAiRegionHandoff } from "@/editor/aiRegionHandoff";
import { editorState } from "@/editor/editorState";
import { isMapGestureActive, subscribeMapGesture } from "@/editor/mapGestureState";
import { dismissLocationDrawModeForTool } from "@/editor/locationDrawMode";
import {
  brushMatchesUse,
  brushPreviewMosaic,
  paletteBrushCards,
  paletteTilesByUse,
  PALETTE_USE_CHIPS,
  representativeMaterials,
  searchPaletteCatalog,
  shortPaletteName,
  tileShortLabel,
  type BrushCard,
  type CatalogSearchResult,
  type PaletteUseGroupId,
  type PaletteUseId,
} from "@/editor/panels/tilePaletteCatalog";
import {
  favoriteTilesSnapshot,
  isFavoriteTile,
  recordRecentTile,
  recentTilesView,
  toggleFavoriteTile,
} from "@/editor/panels/tileBrushTools";
import {
  beodeulObjectImageUrl,
  beodeulPlaceableObjectForKit,
  resolveBeodeulObjectUrl,
  type BeodeulPlaceableObject,
} from "@/assets/beodeulPlaceableObjects";
import {
  ASSET_TILESET,
  BUNDLED_EASYRPG_CHIPSET_ASSETS,
  BUNDLED_REFERENCE_CHIPSET_ASSETS,
  TEX_TILESET,
} from "@/assets/bundled";
import { bundledChipsetTileSize, bundledChipsetTilesPerRow } from "@/assets/bundledChipsetGeometry";
import { withInlineAsset } from "@/assets/inlineAssetStore";
import { activeTileGrafts, hasActiveTileGrafts, uploadedGraftGeometryIn } from "@/assets/tileGrafts";
import { clearSharedTilesetBitmapCache, readySharedTilesetBitmap } from "@/editor/decodedTilesetBitmap";
import { tileVisibleOnLayer } from "@/editor/tileLayerClassification";
import { tilesetBaseImageUrl, tilesetImageUrl, tilesetTileBackgroundStyle } from "@/editor/tilesetImage";
import { paletteStampFromKit } from "@/editor/harnessSuggestion/structureKitModel";
import { uploadedAssetUrl } from "@/project/persistence/assetAccessors";
import {
  ensureSharedPrefabCatalogReady,
  installSharedPrefabOnTileset,
  preloadSharedPrefabSource,
  querySharedPrefabsForTileset,
  sharedPrefabCatalogReady,
  sharedPrefabSourceReady,
  type SharedPrefabEntry,
} from "@/project/sharedPrefabCatalog";
import { store } from "@/project/store";
import {
  artStyleGroupLabel,
  sharedThemeChipsForStyle,
  sharedThemeGroupForTilesetId,
  tilesetArtStyleGroup,
  type ArtStyleGroupId,
  type SharedThemeGroupId,
} from "@/project/tilesetArtStyleGroup";
import type { SectionStructureKitDef, TileGraft, TilesetDef } from "@/project/types";
import { el } from "@/util/dom";
import { getLocale, type SupportedLocale } from "@/i18n";
import { setBrushSettingsOpen } from "@/editor/panels/brushSettingsDisclosure";
import { toast } from "@/util/toast";

export type PaletteViewId = "brush" | "tiles";
export type PaletteStyleScope = "map" | "all" | SharedThemeGroupId;

/** 한 화면에 만드는 카드 수. 나머지는 스크롤할 때 채운다. */
export const PALETTE_CARD_WINDOW = 24;
/** 높이를 재기 전에 쓰는 줄 간격(카드 + 간격). 붙은 뒤에는 실제 카드 높이로 바꾼다. */
export const PALETTE_CARD_ROW_PX = 80;
const CARD_GAP_PX = 4;
/** 낱장 타일 격자의 열. 브러시 카드는 BRUSH_COLUMNS. */
export const CARD_COLUMNS = 4;
export const BRUSH_COLUMNS = 3;
export const BRUSH_CARD_ROW_PX = 96;
/** 시트에서 잘라 내는 칸. 이보다 크면 큰 시트의 background-size 가 텍스처 한도를 넘긴다. */
export const PALETTE_THUMB_PX = 32;
const SEARCH_DELAY_MS = 120;
const RECENT_ROW = 8;
/** 탭이 aria-controls 로 가리키는 본문. */
export const PALETTE_SMART_PANEL_ID = "palette-smart-panel";

const viewByTileset = new Map<string, PaletteViewId>();
let useChip: PaletteUseId = "all";
let styleScope: PaletteStyleScope = "map";
let catalogQuery = "";
let activeTerrainId: string | null = null;
let searchOpen = false;
let filterOpen = false;
let favoritesManage = false;
let menuOpen = false;
let rawSheetOpen = false;
let searchTimer: ReturnType<typeof setTimeout> | null = null;
let restoreCardFocus: string | null = null;
const expandedUses = new Set<PaletteUseGroupId>();
const variantUses = new Set<PaletteUseGroupId>();
let menuEl: HTMLElement | null = null;
let tipEl: HTMLElement | null = null;
let dismissMenu: ((event: Event) => void) | null = null;
let sharedPrefabLoadSeq = 0;

function clearMenuDismiss(): void {
  if (!dismissMenu || typeof document === "undefined") return;
  document.removeEventListener("pointerdown", dismissMenu);
  dismissMenu = null;
}

export function resetSmartPaletteForTests(): void {
  viewByTileset.clear();
  clearSharedTilesetBitmapCache();
  brushThumbnailCache.clear();
  beodeulBrushImages.clear();
  clearBrushScenePaintQueue();
  useChip = "all";
  styleScope = "map";
  catalogQuery = "";
  activeTerrainId = null;
  sharedPrefabLoadSeq = 0;
  searchOpen = false;
  filterOpen = false;
  favoritesManage = false;
  menuOpen = false;
  rawSheetOpen = false;
  expandedUses.clear();
  expandedDefaultsApplied = false;
  variantUses.clear();
  if (searchTimer !== null) {
    clearTimeout(searchTimer);
    searchTimer = null;
  }
  closePaletteTileMenu();
  clearMenuDismiss();
  hidePaletteTileTip();
}

export function currentPaletteView(tileset: TilesetDef): PaletteViewId {
  if (paletteBrushCards(tileset).length === 0 && !tilesetArtStyleGroup(tileset)) return "tiles";
  const stored = viewByTileset.get(tileset.id);
  return stored === "tiles" ? "tiles" : "brush";
}

/** 「팔레트에서 위치 보기」. 이름 있는 묶음은 그 칸을 숨기므로, 칸 격자를 연 뒤에 기존 리빌이 찾는다. */
export function preparePaletteTileReveal(tileset: TilesetDef): void {
  if (paletteBrushCards(tileset).length === 0 && !tilesetArtStyleGroup(tileset)) return;
  viewByTileset.set(tileset.id, "tiles");
  rawSheetOpen = true;
}

function activeSmartLayer(): "lower" | "upper" {
  return editorState.get().layer === "upper" ? "upper" : "lower";
}

function brushCardMatchesActiveLayer(card: BrushCard, layer: "lower" | "upper"): boolean {
  if (layer !== "upper") return true;
  if (card.terrain) return card.terrain.layer === "upper";
  if (card.prefab) {
    return card.prefab.kit.ai?.layerHome === "upper"
      || card.prefab.kit.rows.some((row) => (row.upperTiles ?? []).some((tile) => tile >= 0));
  }
  return false;
}

function brushCardsForActiveLayer(tileset: TilesetDef): readonly BrushCard[] {
  const layer = activeSmartLayer();
  const cards = paletteBrushCards(tileset);
  return layer === "upper" ? cards.filter((card) => brushCardMatchesActiveLayer(card, layer)) : cards;
}

/** refreshTilePalette 가 같은 화면을 다시 그리지 않게 하는 토큰. */
export function smartPaletteInputToken(tileset: TilesetDef): string {
  if (paletteBrushCards(tileset).length === 0 && !tilesetArtStyleGroup(tileset)) return "raw";
  const open = [...expandedUses].sort().join(",");
  return [
    activeSmartLayer(),
    currentPaletteView(tileset),
    useChip,
    styleScope,
    sharedPrefabCatalogReady() ? "sharedReady" : "",
    catalogQuery,
    filterOpen ? "filter" : "",
    favoritesManage ? "manage" : "",
    rawSheetOpen ? "raw" : "",
    activeTerrainId ?? "",
    open,
  ].join("|");
}

export function clearSmartTerrainSelection(): void {
  sharedPrefabLoadSeq += 1;
  activeTerrainId = null;
}

export function isRawPaletteSheetOpen(): boolean {
  return rawSheetOpen;
}

export function setRawPaletteSheetOpen(next: boolean): void {
  rawSheetOpen = next;
}

/** 맥락 공개형 조절. 검색·⋯ 만 두고, 브러시 화면에서는 자주 쓰는 칸 줄에 붙인다. */
export function makePaletteContextChrome(tileset: TilesetDef, onRerender: () => void): HTMLElement {
  const view = currentPaletteView(tileset);
  const search = makeCatalogSearch(onRerender, view === "tiles" ? "라벨·태그 검색" : "브러시·타일 이름 검색");
  search.hidden = !searchOpen && catalogQuery.trim().length === 0;
  const menu = el("div", {
    class: "palette-more-menu",
    attrs: { role: "menu", "aria-label": "타일 팔레트 메뉴" },
    dataset: { testid: "palette-more-menu" },
  });
  menu.hidden = !menuOpen;
  let headRef: HTMLElement | null = null;
  const syncMenuOpen = (next: boolean): void => {
    menuOpen = next;
    menu.hidden = !next;
    more.classList.toggle("is-active", next);
    more.setAttribute("aria-expanded", String(next));
    clearMenuDismiss();
    if (next && typeof document !== "undefined") {
      dismissMenu = (event: Event): void => {
        const target = event.target;
        if (target instanceof Node && headRef?.contains(target)) return;
        syncMenuOpen(false);
      };
      queueMicrotask(() => {
        if (dismissMenu) document.addEventListener("pointerdown", dismissMenu);
      });
    }
  };
  const item = (testId: string, label: string, onClick: () => void, pressed?: boolean): HTMLButtonElement => el("button", {
    class: "palette-more-item" + (pressed ? " is-active" : ""),
    text: label,
    attrs: {
      type: "button",
      role: "menuitem",
      "aria-pressed": pressed === undefined ? "false" : String(pressed),
      "aria-selected": pressed ? "true" : "false",
    },
    dataset: { testid: testId },
    on: {
      click: () => {
        syncMenuOpen(false);
        onClick();
      },
    },
  });
  menu.append(
    item("palette-tab-tiles", "낱장 타일 보기", () => {
      catalogQuery = "";
      searchOpen = false;
      viewByTileset.set(tileset.id, "tiles");
      onRerender();
    }, view === "tiles"),
    item("palette-filter-toggle", "분류로 거르기", () => {
      filterOpen = !filterOpen;
      onRerender();
    }, filterOpen),
    item("palette-favorites-manage", "즐겨찾기 관리", () => {
      favoritesManage = !favoritesManage;
      onRerender();
    }, favoritesManage),
    el("hr", { class: "palette-more-rule" }),
    item("palette-change-tileset", "타일셋 바꾸기", () => {
      document.querySelector<HTMLButtonElement>('[data-testid="palette-tileset-name"]')?.click();
    }),
    item("palette-menu-brush-settings", "붓 설정", () => setBrushSettingsOpen(true)),
    item("palette-tab-brush", "브러시", () => {
      catalogQuery = "";
      searchOpen = false;
      viewByTileset.set(tileset.id, "brush");
      onRerender();
    }, view === "brush"),
  );
  const backToBrush = menu.querySelector<HTMLElement>('[data-testid="palette-tab-brush"]');
  if (backToBrush) backToBrush.hidden = view === "brush";
  const searchButton = el("button", {
    class: "palette-icon-button" + (searchOpen || catalogQuery.trim().length > 0 ? " is-active" : ""),
    attrs: { type: "button", "aria-label": "검색", "aria-expanded": String(!search.hidden), title: "검색" },
    dataset: { testid: "palette-search-toggle" },
    children: [searchIcon()],
    on: {
      click: () => {
        const nextOpen = Boolean(search.hidden);
        searchOpen = nextOpen;
        syncMenuOpen(false);
        search.hidden = !nextOpen && catalogQuery.trim().length === 0;
        const expanded = !search.hidden;
        searchButton.classList.toggle("is-active", expanded);
        searchButton.setAttribute("aria-expanded", String(expanded));
        if (expanded) requestAnimationFrame(() => search.querySelector<HTMLInputElement>('[data-testid="palette-catalog-search"]')?.focus());
      },
    },
  });
  const more = el("button", {
    class: "palette-icon-button palette-more-button" + (menuOpen ? " is-active" : ""),
    text: "⋯",
    attrs: { type: "button", "aria-label": "더 보기", "aria-expanded": String(menuOpen), "aria-haspopup": "menu", title: "더 보기" },
    dataset: { testid: "palette-more" },
    on: {
      click: (event) => {
        event.stopPropagation();
        syncMenuOpen(!menuOpen);
      },
    },
  });
  const headChildren: HTMLElement[] = view === "tiles"
    ? [el("span", { class: "palette-head-title", dataset: { testid: "palette-head-title" }, text: `${paletteHeadTitle()} · 낱장` }), searchButton, more, menu]
    : [searchButton, more, menu];
  const head = el("div", {
    class: "palette-context-head",
    dataset: { testid: "palette-context-head" },
    children: headChildren,
  });
  headRef = head;
  const chrome = el("div", { class: "palette-context-chrome", dataset: { testid: "palette-context-chrome" }, children: [head, search] });
  if (menuOpen) syncMenuOpen(true);
  else clearMenuDismiss();
  return chrome;
}

export function makePaletteSmartTabs(tileset: TilesetDef, onRerender: () => void): HTMLElement {
  const view = currentPaletteView(tileset);
  const tabs = el("div", {
    class: "palette-smart-tabs",
    attrs: { role: "tablist", "aria-label": "타일 팔레트" },
    dataset: { testid: "palette-smart-tabs" },
  });
  const items: readonly { readonly id: PaletteViewId; readonly label: string; readonly title: string }[] = [
    { id: "brush", label: "브러시", title: `브러시 ${paletteBrushCards(tileset).length}` },
    { id: "tiles", label: "낱장 타일(고급)", title: `낱장 타일 ${tileset.count}` },
  ];
  for (const item of items) {
    const selected = view === item.id;
    tabs.append(el("button", {
      class: "palette-smart-tab" + (selected ? " is-active" : ""),
      text: item.label,
      attrs: {
        type: "button",
        role: "tab",
        "aria-selected": selected ? "true" : "false",
        "aria-controls": PALETTE_SMART_PANEL_ID,
        tabindex: selected ? "0" : "-1",
        title: item.title,
      },
      dataset: { testid: `palette-tab-${item.id}`, paletteView: item.id },
      on: {
        keydown: (event) => movePaletteTabFocus(tabs, event),
        click: () => {
          const hadQuery = catalogQuery.trim().length > 0;
          if (searchTimer !== null) {
            clearTimeout(searchTimer);
            searchTimer = null;
          }
          if (hadQuery) catalogQuery = "";
          if (currentPaletteView(tileset) === item.id && !hadQuery) return;
          viewByTileset.set(tileset.id, item.id);
          const hadFocus = document.activeElement?.closest(".palette-smart-tabs") === tabs;
          onRerender();
          if (hadFocus) document.querySelector<HTMLElement>(`[data-testid="palette-tab-${item.id}"]`)?.focus();
        },
      },
    }));
  }
  return tabs;
}

function movePaletteTabFocus(tabs: HTMLElement, event: Event): void {
  if (!(event instanceof KeyboardEvent)) return;
  const buttons = Array.from(tabs.querySelectorAll<HTMLButtonElement>('[role="tab"]'));
  const current = buttons.findIndex((button) => button === event.currentTarget);
  if (current < 0) return;
  const last = buttons.length - 1;
  const next = event.key === "ArrowRight" ? (current === last ? 0 : current + 1)
    : event.key === "ArrowLeft" ? (current === 0 ? last : current - 1)
    : event.key === "Home" ? 0
    : event.key === "End" ? last
    : null;
  if (next === null) return;
  event.preventDefault();
  for (const [index, button] of buttons.entries()) button.tabIndex = index === next ? 0 : -1;
  buttons[next]?.focus();
}

type PaletteBrushDisplayItem =
  | { readonly kind: "own"; readonly card: BrushCard }
  | { readonly kind: "shared"; readonly entry: SharedPrefabEntry };

function resolveEffectiveStyleScope(
  style: ArtStyleGroupId | null,
  ownCount: number,
): PaletteStyleScope {
  if (!style) return "map";
  if (styleScope === "map") return ownCount > 0 ? "map" : "all";
  if (styleScope === "all") return "all";
  return sharedThemeChipsForStyle(style).some((chip) => chip.id === styleScope)
    ? styleScope
    : ownCount > 0 ? "map" : "all";
}

const LOCALIZED_THEME_CHIP_LABELS: Readonly<Record<Exclude<SupportedLocale, "ko">, Readonly<Record<SharedThemeGroupId, string>>>> = {
  en: {
    beodeul: "Harbor & Town",
    interior: "Interior",
    modern: "Modern",
    campus: "Campus",
    jp: "Japan City",
    joseon: "Joseon",
    east: "Eastern & Desert",
    fantasy: "Fantasy",
    scifi: "Sci-Fi & Steam",
    "monster-outdoor": "Outdoor",
    "monster-indoor": "Indoor & Gym",
    "monster-emerald": "Emerald Tone",
  },
  ja: {
    beodeul: "港・町",
    interior: "室内・家具",
    modern: "現代・車両",
    campus: "学園",
    jp: "日本の街",
    joseon: "朝鮮",
    east: "東洋・砂漠",
    fantasy: "ファンタジー",
    scifi: "SF・蒸気",
    "monster-outdoor": "野外",
    "monster-indoor": "室内・ジム",
    "monster-emerald": "エメラルド",
  },
  zh: {
    beodeul: "港镇・村庄",
    interior: "室内・家具",
    modern: "现代・车辆",
    campus: "校园",
    jp: "日式都市",
    joseon: "朝鲜",
    east: "东方・沙漠",
    fantasy: "奇幻・自然",
    scifi: "科幻・蒸汽",
    "monster-outdoor": "野外",
    "monster-indoor": "室内・道馆",
    "monster-emerald": "翡翠色调",
  },
};

function localizedThemeChipLabel(id: SharedThemeGroupId, fallbackKo: string): string {
  const locale = getLocale();
  if (locale === "ko") return fallbackKo;
  return LOCALIZED_THEME_CHIP_LABELS[locale]?.[id] ?? fallbackKo;
}

function makeStyleScopeChips(
  style: ArtStyleGroupId,
  effectiveScope: PaletteStyleScope,
  ownCount: number,
  onRerender: () => void,
): HTMLElement {
  const row = el("div", {
    class: "palette-smart-chips",
    attrs: { role: "toolbar", "aria-label": "화풍 테마 범위" },
    dataset: { testid: "palette-style-scope-chips" },
  });
  const localized = getLocale() !== "ko";
  const addChip = (id: PaletteStyleScope, label: string, title = label, preLocalized = false): void => {
    const selected = effectiveScope === id;
    row.append(el("button", {
      class: "palette-smart-chip" + (selected ? " is-active" : ""),
      text: label,
      attrs: {
        type: "button",
        "aria-pressed": selected ? "true" : "false",
        title,
        ...(preLocalized ? { translate: "no" } : {}),
      },
      dataset: { testid: `palette-scope-${id}`, paletteScope: id },
      on: {
        click: () => {
          styleScope = id;
          onRerender();
        },
      },
    }));
  };
  // 방향 C: 칩은 한 줄 가로 스크롤이다 — 글자를 줄이고 긴 이름은 title 이 말한다.
  if (ownCount > 0) addChip("map", "이 맵", "현재 맵");
  addChip("all", "전체", `${artStyleGroupLabel(style)} 전체`);
  for (const chip of sharedThemeChipsForStyle(style)) {
    const label = localizedThemeChipLabel(chip.id, chip.label);
    addChip(chip.id, label, label, localized);
  }
  return row;
}

/**
 * 브러시 탭. 검색·최근·즐겨찾기·화풍 범위 칩·용도 칩·카드.
 * 낱장 탭은 makePaletteAdvancedBrowser.
 */
export function makePaletteSmartBody(
  tileset: TilesetDef,
  onRerender: () => void,
  onSelectTile: (index: number) => void,
  onSelectionSync?: () => boolean,
): HTMLElement {
  const activeLayer = activeSmartLayer();
  const shell = el("div", {
    class: "palette-smart",
    dataset: { testid: "palette-smart", paletteView: "brush", paletteLayer: activeLayer },
  });
  const ownAllCards = brushCardsForActiveLayer(tileset);
  const style = tilesetArtStyleGroup(tileset);
  const effectiveScope = resolveEffectiveStyleScope(style, ownAllCards.length);
  // 방향 C(2026-11-30): 머리 줄은 「바닥 타일」 제목 + 검색·⋯ 다(시안 mock-C). 자주 쓰는 타일 줄은 ⋯ 메뉴 맨 위로 옮겼다.
  const row = makeFrequentRow(tileset, onSelectTile, onRerender);
  const recentTilesHost = row.querySelector<HTMLElement>(".palette-recent-tiles");
  if (recentTilesHost) {
    frequentTilesRefreshBySmart.set(shell, () => fillFrequentTiles(recentTilesHost, tileset, onSelectTile, onRerender));
  }
  const recent = row.querySelector<HTMLElement>(".palette-recent-section");
  const chrome = makePaletteContextChrome(tileset, onRerender);
  const head = chrome.querySelector<HTMLElement>(".palette-context-head");
  if (head) {
    head.classList.add("is-on-swatch");
    const menu = head.querySelector<HTMLElement>(".palette-more-menu");
    if (recent && menu) menu.prepend(recent, el("hr", { class: "palette-more-rule" }));
    row.append(head);
  }
  shell.append(row, chrome);
  if (style) {
    shell.append(makeStyleScopeChips(style, effectiveScope, ownAllCards.length, onRerender));
  }
  const chips = makeUseChips(tileset, "brush", onRerender, effectiveScope);
  chips.hidden = !filterOpen;
  shell.append(chips);
  const query = catalogQuery.trim();
  if (query.length > 0) {
    shell.append(makeSearchResults(tileset, query, onRerender, onSelectTile, effectiveScope));
    installPaletteTileContextMenu(shell, tileset, onSelectTile, onRerender);
    return shell;
  }
  const body = el("div", {
    class: "palette-smart-body",
    attrs: { id: PALETTE_SMART_PANEL_ID, role: "tabpanel" },
    dataset: { testid: "palette-smart-body" },
  });
  const ownCards = ownAllCards.filter((card) => brushMatchesUse(card, useChip));
  const emptyBrushText = activeLayer === "upper" && ownAllCards.length === 0
    ? "이 맵에는 상위 레이어용 브러시가 아직 없습니다. ⋯ 메뉴의 「낱장 타일 보기」나 「기물」 모드를 사용해 보세요."
    : "이 분류에 해당하는 브러시가 없습니다.";
  if (effectiveScope === "map") {
    mountCardWindow(body, ownCards, BRUSH_COLUMNS, BRUSH_CARD_ROW_PX, (card) => makeBrushCard(tileset, card, onRerender, onSelectionSync), emptyBrushText);
  } else if (!ensureSharedPrefabCatalogReady(onRerender)) {
    body.append(el("p", {
      class: "palette-smart-note",
      text: "같은 화풍 프리팹 목록을 불러오는 중…",
      dataset: { testid: "palette-smart-loading" },
    }));
  } else {
    const includeOwn = effectiveScope === "all" || sharedThemeGroupForTilesetId(tileset.id) === effectiveScope;
    const shared = querySharedPrefabsForTileset(tileset, {
      theme: effectiveScope === "all" ? "all" : effectiveScope,
      use: useChip,
    }).entries;
    const items: PaletteBrushDisplayItem[] = [
      ...(includeOwn ? ownCards.map((card): PaletteBrushDisplayItem => ({ kind: "own", card })) : []),
      ...shared.map((entry): PaletteBrushDisplayItem => ({ kind: "shared", entry })),
    ];
    mountCardWindow(
      body,
      items,
      BRUSH_COLUMNS,
      BRUSH_CARD_ROW_PX,
      (item) => item.kind === "own" ? makeBrushCard(tileset, item.card, onRerender, onSelectionSync) : makeSharedPrefabCard(tileset, item.entry, onRerender),
      "이 분류에 해당하는 브러시·프리팹이 없습니다.",
    );
  }
  shell.append(body);
  installPaletteTileContextMenu(shell, tileset, onSelectTile, onRerender);
  return shell;
}

/** 낱장 타일(고급). 용도별 접힘 헤더와 짧은 이름. 우클릭 메뉴는 팔레트 루트가 받는다. */
export function makePaletteAdvancedBrowser(
  tileset: TilesetDef,
  onRerender: () => void,
  onSelectTile: (index: number) => void,
): HTMLElement {
  const shell = el("div", {
    class: "palette-smart palette-advanced",
    dataset: { testid: "palette-advanced", paletteView: "tiles" },
  });
  const chips = makeUseChips(tileset, "tiles", onRerender);
  chips.hidden = !filterOpen;
  shell.append(chips);
  const body = el("div", {
    class: "palette-smart-body palette-advanced-body",
    attrs: { id: PALETTE_SMART_PANEL_ID, role: "tabpanel" },
    dataset: { testid: "palette-advanced-body" },
  });
  const activeLayer = activeSmartLayer();
  const groups = paletteTilesByUse(tileset);
  ensureDefaultExpanded(groups);
  const tokens = catalogQuery.trim().toLowerCase().split(/\s+/u).filter((token) => token.length > 0);
  let any = false;
  for (const chip of PALETTE_USE_CHIPS) {
    if (chip.id === "all") continue;
    if (useChip !== "all" && useChip !== chip.id) continue;
    const materials = representativeMaterials(tileset, chip.id)
      .filter((item) => activeLayer !== "upper" || tileVisibleOnLayer(tileset, item.index, "upper"))
      .filter((item) => {
        if (tokens.length === 0) return true;
        const described = [item.index, ...item.variants].map((index) => {
          const meta = tileset.tileMeta?.[index];
          return `${tileShortLabel(tileset, index)} ${index} ${(meta?.tags ?? []).join(" ")}`;
        }).join(" ");
        const blob = described.toLowerCase();
        return tokens.every((token) => blob.includes(token));
      });
    if (materials.length === 0) continue;
    any = true;
    const open = useChip !== "all" || expandedUses.has(chip.id);
    body.append(makeGroupHeader(chip.id, chip.label, materials.length, open, onRerender));
    if (!open) continue;
    const grid = el("div", {
      class: "palette-adv-grid",
      attrs: { role: "listbox", "aria-label": chip.label },
      dataset: { testid: `palette-adv-grid-${chip.id}` },
    });
    for (const item of materials) grid.append(makeAdvancedTile(tileset, item.index, onSelectTile, item.label));
    if (variantUses.has(chip.id)) {
      for (const item of materials) {
        for (const index of item.variants) {
          if (activeLayer === "upper" && !tileVisibleOnLayer(tileset, index, "upper")) continue;
          grid.append(makeAdvancedTile(tileset, index, onSelectTile));
        }
      }
    }
    body.append(grid);
    const variantCount = materials.reduce(
      (sum, item) => sum + item.variants.filter((index) => activeLayer !== "upper" || tileVisibleOnLayer(tileset, index, "upper")).length,
      0,
    );
    if (variantCount > 0) {
      const showing = variantUses.has(chip.id);
      body.append(el("button", {
        class: "palette-adv-more",
        text: showing ? "변형 접기" : `변형 ${variantCount}`,
        attrs: { type: "button" },
        dataset: { testid: `palette-adv-more-${chip.id}` },
        on: {
          click: () => {
            if (showing) variantUses.delete(chip.id);
            else variantUses.add(chip.id);
            onRerender();
          },
        },
      }));
    }
  }
  if (!any) {
    body.append(el("p", {
      class: "palette-smart-note",
      text: tokens.length > 0 ? "맞는 타일이 없습니다." : "이 분류에 해당하는 타일이 없습니다.",
      dataset: { testid: "palette-advanced-empty" },
    }));
  }
  shell.append(body);
  shell.append(el("button", {
    class: "palette-raw-toggle",
    text: "전체 칸 격자",
    attrs: { type: "button", title: "이름 없이 칸만 늘어선 그림판을 엽니다" },
    dataset: { testid: "palette-raw-sheet-toggle" },
    on: {
      click: () => {
        rawSheetOpen = true;
        onRerender();
      },
    },
  }));
  return shell;
}

let expandedDefaultsApplied = false;

function ensureDefaultExpanded(groups: ReadonlyMap<PaletteUseGroupId, readonly number[]>): void {
  if (useChip !== "all" || expandedDefaultsApplied) return;
  expandedDefaultsApplied = true;
  const order: readonly PaletteUseGroupId[] = ["earth", "water", "path", "structure", "decor", "special"];
  let opened = 0;
  for (const id of order) {
    if ((groups.get(id)?.length ?? 0) === 0) continue;
    expandedUses.add(id);
    opened += 1;
    if (opened >= 2) break;
  }
}

function makeGroupHeader(
  id: PaletteUseGroupId,
  label: string,
  count: number,
  open: boolean,
  onRerender: () => void,
): HTMLElement {
  const button = el("button", {
    class: "palette-adv-group" + (open ? " is-open" : ""),
    attrs: { type: "button", "aria-expanded": open ? "true" : "false" },
    dataset: { testid: `palette-adv-group-${id}`, paletteUse: id },
    on: {
      click: () => {
        if (useChip !== "all") {
          useChip = "all";
          expandedUses.add(id);
        } else if (expandedUses.has(id)) expandedUses.delete(id);
        else expandedUses.add(id);
        onRerender();
      },
    },
  });
  button.append(
    el("span", { class: "palette-adv-chevron", attrs: { "aria-hidden": "true" }, text: open ? "▾" : "▸" }),
    el("span", { class: "palette-adv-group-label", text: label }),
    el("span", { class: "palette-adv-count", text: String(count) }),
  );
  return button;
}

function makeAdvancedTile(tileset: TilesetDef, index: number, onSelectTile: (index: number) => void, label = tileShortLabel(tileset, index)): HTMLElement {
  const active = editorState.get().selectedTile === index && !editorState.get().activePaletteStamp && activeTerrainId === null;
  const button = el("button", {
    class: "palette-adv-tile" + (active ? " is-active" : ""),
    attrs: {
      type: "button",
      title: label,
      "aria-label": `${label} 타일`,
    },
    dataset: { testid: `palette-adv-tile-${index}`, paletteTile: String(index) },
    on: {
      click: () => {
        sharedPrefabLoadSeq += 1;
        activeTerrainId = null;
        onSelectTile(index);
      },
      mouseenter: () => showPaletteTileTip(button, label),
      mouseleave: () => hidePaletteTileTip(),
      focus: () => showPaletteTileTip(button, label),
      blur: () => hidePaletteTileTip(),
    },
  });
  button.append(singleThumb(tileset, index), el("span", { class: "palette-adv-label", text: label }));
  return button;
}

function makeCatalogSearch(onRerender: () => void, placeholder: string): HTMLElement {
  const input = el("input", {
    class: "tile-search-input palette-catalog-search",
    attrs: {
      type: "search",
      placeholder,
      "aria-label": placeholder,
    },
    value: catalogQuery,
    dataset: { testid: "palette-catalog-search" },
    on: {
      input: (event) => {
        const target = event.currentTarget;
        if (!(target instanceof HTMLInputElement)) return;
        catalogQuery = target.value;
        if (searchTimer !== null) clearTimeout(searchTimer);
        searchTimer = setTimeout(() => {
          searchTimer = null;
          onRerender();
        }, SEARCH_DELAY_MS);
      },
    },
  });
  const clear = el("button", {
    class: "palette-catalog-clear",
    text: "×",
    attrs: { type: "button", "aria-label": "검색어 지우기", title: "검색어 지우기" },
    dataset: { testid: "palette-catalog-clear" },
    on: {
      click: () => {
        if (searchTimer !== null) clearTimeout(searchTimer);
        searchTimer = null;
        catalogQuery = "";
        input.value = "";
        onRerender();
      },
    },
  });
  clear.hidden = catalogQuery.length === 0;
  input.addEventListener("input", () => { clear.hidden = input.value.length === 0; });
  return el("div", { class: "palette-smart-search", children: [searchIcon(), input, clear] });
}

function searchIcon(): HTMLElement {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("viewBox", "0 0 16 16");
  svg.setAttribute("width", "14");
  svg.setAttribute("height", "14");
  svg.setAttribute("aria-hidden", "true");
  const circle = document.createElementNS("http://www.w3.org/2000/svg", "circle");
  circle.setAttribute("cx", "7");
  circle.setAttribute("cy", "7");
  circle.setAttribute("r", "4.25");
  circle.setAttribute("fill", "none");
  circle.setAttribute("stroke", "currentColor");
  circle.setAttribute("stroke-width", "1.5");
  const stem = document.createElementNS("http://www.w3.org/2000/svg", "path");
  stem.setAttribute("d", "M10.5 10.5 L13.5 13.5");
  stem.setAttribute("fill", "none");
  stem.setAttribute("stroke", "currentColor");
  stem.setAttribute("stroke-width", "1.5");
  stem.setAttribute("stroke-linecap", "round");
  svg.append(circle, stem);
  const wrap = el("span", { class: "palette-search-icon", attrs: { "aria-hidden": "true" } });
  wrap.append(svg);
  return wrap;
}

const frequentTilesRefreshBySmart = new WeakMap<HTMLElement, () => void>();

function fillFrequentTiles(
  container: HTMLElement,
  tileset: TilesetDef,
  onSelectTile: (index: number) => void,
  onRerender: () => void,
): void {
  const list = frequentTiles(tileset);
  const sig = `${tileset.id}|${activeSmartLayer()}|${favoritesManage ? "1" : "0"}|${list.map((index) => `${index}${isFavoriteTile(index) ? "*" : ""}`).join(",")}`;
  if (container.dataset.frequentSig === sig) {
    const state = editorState.get();
    for (const mini of container.querySelectorAll<HTMLElement>(".palette-recent-tile")) {
      const tile = Number(mini.dataset.paletteTile ?? "-1");
      mini.classList.toggle("is-active", state.selectedTile === tile && !state.activePaletteStamp);
    }
    return;
  }
  container.dataset.frequentSig = sig;
  container.replaceChildren();
  for (const index of list) {
    const button = makeMiniTile(tileset, index, `palette-recent-${index}`, onSelectTile);
    if (isFavoriteTile(index)) button.classList.add("is-favorite");
    if (favoritesManage) {
      button.append(el("span", {
        class: "palette-frequent-star" + (isFavoriteTile(index) ? " is-on" : ""),
        text: "★",
        attrs: { "aria-hidden": "true" },
      }));
      button.addEventListener("click", (event) => {
        event.stopPropagation();
        toggleFavoriteTile(index);
        onRerender();
      }, true);
    }
    container.append(button);
  }
}

function makeFrequentRow(
  tileset: TilesetDef,
  onSelectTile: (index: number) => void,
  onRerender: () => void,
): HTMLElement {
  const row = el("div", { class: "palette-shortcut-row", dataset: { testid: "palette-shortcut-row" } });
  row.append(el("span", { class: "palette-head-title", dataset: { testid: "palette-head-title" }, text: paletteHeadTitle() }));
  const tiles = el("div", { class: "palette-recent-tiles", attrs: { role: "list", "aria-label": "자주 쓰는" } });
  fillFrequentTiles(tiles, tileset, onSelectTile, onRerender);
  row.append(el("div", {
    class: "palette-recent-section",
    children: [el("span", { class: "palette-more-heading", text: "자주 쓰는 타일" }), tiles],
  }));
  return row;
}

/** 팔레트 머리 제목 — 톱바에서 고른 레이어를 그대로 말한다(팔레트는 레이어를 따른다). */
function paletteHeadTitle(): string {
  const layer = editorState.get().layer;
  if (layer === "upper") return "상위 타일";
  if (layer === "lower") return "바닥 타일";
  return "타일";
}

function frequentTiles(tileset: TilesetDef): number[] {
  const layer = activeSmartLayer();
  const out: number[] = [];
  const seen = new Set<number>();
  const push = (index: number): void => {
    if (index < 0 || index >= tileset.count || seen.has(index) || out.length >= RECENT_ROW) return;
    if (layer === "upper" && !tileVisibleOnLayer(tileset, index, "upper")) return;
    seen.add(index);
    out.push(index);
  };
  for (const index of favoriteTilesSnapshot()) push(index);
  for (const index of recentTilesOrDefaults(tileset)) push(index);
  return out;
}

function recentTilesOrDefaults(tileset: TilesetDef): number[] {
  const layer = activeSmartLayer();
  const recent = recentTilesView()
    .filter((index) => index >= 0 && index < tileset.count && (layer !== "upper" || tileVisibleOnLayer(tileset, index, "upper")))
    .slice(0, RECENT_ROW);
  if (recent.length > 0) return [...recent];
  const picked: number[] = [];
  const seen = new Set<number>();
  for (const card of brushCardsForActiveLayer(tileset)) {
    if (card.paintTile < 0 || seen.has(card.paintTile)) continue;
    if (layer === "upper" && !tileVisibleOnLayer(tileset, card.paintTile, "upper")) continue;
    seen.add(card.paintTile);
    picked.push(card.paintTile);
    if (picked.length >= 6) break;
  }
  return picked;
}

function makeMiniTile(
  tileset: TilesetDef,
  index: number,
  testId: string,
  onSelectTile: (index: number) => void,
): HTMLElement {
  const label = tileShortLabel(tileset, index);
  const active = editorState.get().selectedTile === index && !editorState.get().activePaletteStamp;
  return el("button", {
    class: "palette-recent-tile" + (active ? " is-active" : ""),
    attrs: { type: "button", title: label, "aria-label": label },
    dataset: { testid: testId, paletteTile: String(index) },
    children: [tileCell(tileset, index)],
    on: {
      click: () => {
        sharedPrefabLoadSeq += 1;
        activeTerrainId = null;
        onSelectTile(index);
      },
    },
  });
}

function makeUseChips(
  tileset: TilesetDef,
  view: PaletteViewId,
  onRerender: () => void,
  effectiveScope: PaletteStyleScope = "map",
): HTMLElement {
  const row = el("div", {
    class: "palette-smart-chips",
    attrs: { role: "toolbar", "aria-label": "타일 용도" },
    dataset: { testid: "palette-use-chips" },
  });
  const activeLayer = activeSmartLayer();
  const brush = view === "brush" ? brushCardsForActiveLayer(tileset) : null;
  const sharedByUse = view === "brush" && effectiveScope !== "map" && sharedPrefabCatalogReady()
    ? querySharedPrefabsForTileset(tileset, { theme: effectiveScope === "all" ? "all" : effectiveScope }).entries
    : null;
  for (const chip of PALETTE_USE_CHIPS) {
    if (chip.id !== "all") {
      const ownCount = brush
        ? brush.filter((card) => card.use === chip.id).length
        : representativeMaterials(tileset, chip.id)
          .filter((item) => activeLayer !== "upper" || tileVisibleOnLayer(tileset, item.index, "upper")).length;
      const sharedCount = sharedByUse ? sharedByUse.filter((entry) => entry.use === chip.id).length : 0;
      if (ownCount + sharedCount === 0) continue;
    }
    const selected = useChip === chip.id;
    row.append(el("button", {
      class: "palette-smart-chip" + (selected ? " is-active" : ""),
      text: chip.label,
      attrs: { type: "button", "aria-pressed": selected ? "true" : "false" },
      dataset: { testid: `palette-use-chip-${chip.id}`, paletteUse: chip.id },
      on: {
        click: () => {
          useChip = chip.id;
          onRerender();
        },
      },
    }));
  }
  return row;
}

function makeSearchResults(
  tileset: TilesetDef,
  query: string,
  onRerender: () => void,
  onSelectTile: (index: number) => void,
  effectiveScope: PaletteStyleScope = "map",
): HTMLElement {
  const activeLayer = activeSmartLayer();
  const rawResult = searchPaletteCatalog(tileset, query);
  const layerCards = brushCardsForActiveLayer(tileset);
  const allowedPrefabIds = activeLayer === "upper"
    ? new Set(layerCards.flatMap((card) => card.prefab ? [card.prefab.id] : []))
    : null;
  const result: CatalogSearchResult = activeLayer !== "upper"
    ? rawResult
    : (() => {
        const terrain = rawResult.terrain.filter((hit) => hit.kind === "terrain" && hit.card.layer === "upper");
        const groups = rawResult.groups.filter((hit) => hit.kind === "group" && tileVisibleOnLayer(tileset, hit.card.paintTile, "upper"));
        const prefabs = rawResult.prefabs.filter((hit) => hit.kind === "prefab" && allowedPrefabIds?.has(hit.card.id));
        const tiles = rawResult.tiles.filter((hit) => hit.kind === "tile" && tileVisibleOnLayer(tileset, hit.index, "upper"));
        return {
          terrain,
          groups,
          prefabs,
          tiles,
          terrainTotal: terrain.length,
          groupTotal: groups.length,
          prefabTotal: prefabs.length,
          tileTotal: tiles.length,
        };
      })();
  const style = tilesetArtStyleGroup(tileset);
  const sharedReady = style ? ensureSharedPrefabCatalogReady(onRerender) : false;
  const shared = style && sharedReady
    ? querySharedPrefabsForTileset(tileset, {
      theme: effectiveScope !== "map" && effectiveScope !== "all" ? effectiveScope : "all",
      query,
      limit: 36,
    })
    : { entries: [] as readonly SharedPrefabEntry[], total: 0 };
  const body = el("div", {
    class: "palette-smart-body",
    attrs: { id: PALETTE_SMART_PANEL_ID, role: "tabpanel" },
    dataset: { testid: "palette-search-results" },
  });
  const total = result.terrainTotal + result.groupTotal + result.prefabTotal + result.tileTotal + shared.total;
  const summaryText = shared.total > 0
    ? `${searchSummary(result)} · 같은 화풍 ${shared.total}`
    : searchSummary(result);
  body.append(el("p", {
    class: "palette-smart-note",
    text: total === 0 ? "맞는 브러시·타일이 없습니다." : summaryText,
    dataset: { testid: "palette-search-summary" },
  }));
  appendSearchSection(body, "브러시", result.terrain, result.terrainTotal, (hit) => {
    if (hit.kind !== "terrain") return el("span");
    const card = paletteBrushCards(tileset).find((item) => item.terrain?.id === hit.card.id);
    return card ? makeBrushCard(tileset, card, onRerender) : makeNamedTile(tileset, hit.card.paintTile, hit.card.name, onSelectTile);
  });
  appendSearchSection(body, "묶음", result.groups, result.groupTotal, (hit) => {
    if (hit.kind !== "group") return el("span");
    return makeNamedTile(tileset, hit.card.paintTile, hit.card.name, onSelectTile);
  });
  appendSearchSection(body, "프리팹", result.prefabs, result.prefabTotal, (hit) => {
    if (hit.kind !== "prefab") return el("span");
    const card = paletteBrushCards(tileset).find((item) => item.prefab?.id === hit.card.id);
    return card ? makeBrushCard(tileset, card, onRerender) : makeNamedTile(tileset, hit.card.paintTile, hit.card.name, onSelectTile);
  });
  if (shared.entries.length > 0 && style) {
    const extra = shared.total > shared.entries.length ? ` · ${shared.total - shared.entries.length}개 더 있음` : "";
    const title = `같은 화풍 프리팹 (${artStyleGroupLabel(style)})${extra}`;
    body.append(el("h4", { class: "palette-smart-section", text: title }));
    const grid = el("div", { class: "palette-card-grid palette-card-window is-brush", attrs: { role: "listbox", "aria-label": title } });
    installCardRoving(grid, BRUSH_COLUMNS);
    for (const entry of shared.entries) grid.append(makeSharedPrefabCard(tileset, entry, onRerender));
    syncCardTabStop(grid);
    body.append(grid);
  }
  appendSearchSection(body, "개별 타일", result.tiles, result.tileTotal, (hit) => {
    if (hit.kind !== "tile") return el("span");
    return makeNamedTile(tileset, hit.index, hit.label, onSelectTile);
  });
  return body;
}

function searchSummary(result: CatalogSearchResult): string {
  return `브러시 ${result.terrainTotal} · 묶음 ${result.groupTotal} · 프리팹 ${result.prefabTotal} · 타일 ${result.tileTotal}`;
}

function appendSearchSection(
  body: HTMLElement,
  title: string,
  hits: readonly { readonly kind: string }[],
  total: number,
  renderHit: (hit: CatalogSearchResult["terrain"][number]) => HTMLElement,
): void {
  if (hits.length === 0) return;
  const extra = total > hits.length ? ` · ${total - hits.length}개 더 있음` : "";
  body.append(el("h4", { class: "palette-smart-section", text: `${title}${extra}` }));
  const grid = el("div", { class: "palette-card-grid palette-card-window is-brush", attrs: { role: "listbox", "aria-label": title } });
  installCardRoving(grid, BRUSH_COLUMNS);
  for (const hit of hits) grid.append(renderHit(hit as CatalogSearchResult["terrain"][number]));
  syncCardTabStop(grid);
  body.append(grid);
}

function syncBrushCardNodeActive(button: HTMLElement): void {
  const kind = button.dataset.brushKind;
  if (!kind) return;
  const state = editorState.get();
  let active = false;
  if (kind === "prefab") {
    const kitId = button.dataset.prefabKitId ?? "";
    active = Boolean(kitId) && state.activePaletteStamp?.kitId === kitId;
  } else {
    const cardId = button.dataset.brushCardId ?? "";
    const paintTile = Number(button.dataset.paletteTile ?? "-1");
    active = Boolean(cardId) && activeTerrainId === cardId && state.selectedTile === paintTile && !state.activePaletteStamp && !state.activeInteractivePropId;
  }
  button.classList.toggle("is-active", active);
  const selected = active ? "true" : "false";
  if (button.getAttribute("aria-selected") !== selected) button.setAttribute("aria-selected", selected);
}

export function syncSmartPaletteCardSelection(root: HTMLElement): boolean {
  const smart = root.querySelector<HTMLElement>('[data-testid="palette-smart"]');
  if (!smart) return false;
  const headTitle = smart.querySelector<HTMLElement>('[data-testid="palette-head-title"]');
  if (headTitle) {
    const nextTitle = paletteHeadTitle();
    if (headTitle.textContent !== nextTitle) headTitle.textContent = nextTitle;
  }
  for (const card of smart.querySelectorAll<HTMLElement>(".palette-brush-card")) {
    syncBrushCardNodeActive(card);
  }
  for (const grid of smart.querySelectorAll<HTMLElement>(".palette-card-window")) {
    syncCardTabStop(grid, { preferSelected: true, clearRestore: false });
  }
  restoreCardFocus = null;
  const refreshFrequent = frequentTilesRefreshBySmart.get(smart);
  if (refreshFrequent) {
    refreshFrequent();
  } else {
    const state = editorState.get();
    for (const mini of smart.querySelectorAll<HTMLElement>(".palette-recent-tile")) {
      const tile = Number(mini.dataset.paletteTile ?? "-1");
      mini.classList.toggle("is-active", state.selectedTile === tile && !state.activePaletteStamp);
    }
  }
  return true;
}

function makeBrushCard(
  tileset: TilesetDef,
  card: BrushCard,
  onRerender: () => void,
  onSelectionSync?: () => boolean,
): HTMLElement {
  const state = editorState.get();
  const active = card.kind === "prefab"
    ? state.activePaletteStamp?.kitId === card.prefab?.id
    : activeTerrainId === card.id && state.selectedTile === card.paintTile && !state.activePaletteStamp;
  const badge = card.badge === "auto" ? "경계 자동" : card.badge === "stamp" ? "한 번에 배치" : "";
  const fullName = card.subtitle && card.subtitle !== card.title ? `${card.title} — ${card.subtitle}` : card.title;
  const button = el("button", {
    class: "palette-card palette-brush-card" + (active ? " is-active" : ""),
    attrs: {
      type: "button",
      role: "option",
      title: fullName,
      "aria-label": badge ? `${fullName}, ${badge}` : fullName,
      "aria-selected": active ? "true" : "false",
      tabindex: "-1",
    },
    dataset: {
      testid: `palette-brush-${card.id}`,
      paletteTile: String(card.paintTile),
      brushKind: card.kind,
      brushCardId: card.id,
      ...(card.prefab ? { prefabKitId: card.prefab.id } : {}),
    },
    on: {
      click: () => {
        if (document.activeElement === button) restoreCardFocus = `palette-brush-${card.id}`;
        const before = editorState.get();
        if (card.terrain) selectTerrainCard(card);
        else if (card.prefab) selectPrefabCard(tileset, card);
        const after = editorState.get();
        const canSyncInPlace = before.layer !== "event"
          && after.layer !== "event"
          && before.layer === after.layer
          && before.upperEditUnit === after.upperEditUnit
          && before.tool === after.tool
          && after.tool !== "relief"
          && after.tool !== "wfc";
        if (canSyncInPlace && onSelectionSync?.()) {
          restoreCardFocus = null;
          return;
        }
        onRerender();
      },
    },
  });
  const mosaic = brushPreviewMosaic(tileset, card);
  const beodeul = card.prefab ? beodeulPlaceableObjectForKit(card.prefab.id) : undefined;
  const preview = beodeul
    ? brushSceneWithBeodeulOverlay(tileset, mosaic, beodeul)
    : brushScene(tileset, mosaic);
  button.append(preview, el("span", { class: "palette-card-name", text: card.title }));
  return button;
}

function makeNamedTile(
  tileset: TilesetDef,
  index: number,
  label: string,
  onSelectTile: (index: number) => void,
): HTMLElement {
  const name = shortPaletteName(label);
  return el("button", {
    class: "palette-card palette-brush-card",
    attrs: { type: "button", title: name },
    dataset: { testid: `palette-search-tile-${index}`, paletteTile: String(index) },
    children: [
      singleThumb(tileset, index),
      el("span", { class: "palette-card-name", text: name }),
    ],
    on: {
      click: () => {
        sharedPrefabLoadSeq += 1;
        activeTerrainId = null;
        onSelectTile(index);
      },
    },
  });
}

function selectTerrainCard(card: BrushCard): void {
  const terrain = card.terrain;
  if (!terrain) return;
  sharedPrefabLoadSeq += 1;
  dismissLocationDrawModeForTool("paint");
  activeTerrainId = terrain.id;
  recordRecentTile(terrain.paintTile);
  const state = editorState.get();
  const keep = state.tool === "paint" || state.tool === "fill" || state.tool === "erase";
  editorState.set({
    activePaletteStamp: null,
    activeInteractivePropId: null,
    selectedTile: terrain.paintTile,
    layer: terrain.layer,
    tool: keep ? state.tool : "paint",
    autoConnectMode: terrain.kind === "autotile" ? true : state.autoConnectMode,
  });
  if (terrain.kind === "autotile" && !state.autoConnectMode) {
    toast("오토타일이라 「이웃 연결」을 켰어요.", {
      kind: "ok",
      action: { label: "되돌리기", onClick: () => editorState.set({ autoConnectMode: false }) },
    });
  }
  if (state.layer !== "event" && state.layer !== terrain.layer) {
    toast(terrain.layer === "upper" ? "상위 레이어 타일 — 상위 레이어 편집으로 전환" : "하위 레이어 타일 — 하위 레이어 편집으로 전환", "ok");
  }
}

function activateSharedPrefabStamp(tilesetId: string, entry: SharedPrefabEntry): void {
  let installed: SectionStructureKitDef | undefined;
  store.update((project) => {
    const target = project.tilesets[tilesetId];
    if (!target) return;
    installed = installSharedPrefabOnTileset(target, entry);
  });
  if (!installed) {
    toast("이 프리팹을 현재 맵에 설치하지 못했습니다.", "error");
    return;
  }
  dismissLocationDrawModeForTool("paint");
  activeTerrainId = null;
  const tilesetTileSize = store.getCurrent().tilesets[tilesetId]?.tileSize;
  editorState.set({
    activePaletteStamp: paletteStampFromKit(installed, tilesetId, tilesetTileSize),
    activeInteractivePropId: null,
    tool: "paint",
    paintShape: "pen",
  });
}

function selectSharedPrefabCard(tileset: TilesetDef, entry: SharedPrefabEntry, onRerender: () => void): void {
  const token = ++sharedPrefabLoadSeq;
  const active = editorState.get().activePaletteStamp?.kitId === entry.installedKitId;
  activeTerrainId = null;
  if (active) {
    editorState.set({ activePaletteStamp: null });
    onRerender();
    return;
  }
  if (!sharedPrefabSourceReady(entry)) {
    const wait = preloadSharedPrefabSource(entry);
    if (wait) {
      const before = editorState.get();
      const expectedMapId = before.currentMapId;
      const expectedStamp = before.activePaletteStamp;
      const expectedTile = before.selectedTile;
      const expectedTool = before.tool;
      const expectedShape = before.paintShape;
      const expectedProp = before.activeInteractivePropId;
      void wait.then(() => {
        if (token !== sharedPrefabLoadSeq) return;
        const cur = editorState.get();
        if (
          cur.currentMapId !== expectedMapId ||
          cur.activePaletteStamp !== expectedStamp ||
          cur.selectedTile !== expectedTile ||
          cur.tool !== expectedTool ||
          cur.paintShape !== expectedShape ||
          cur.activeInteractivePropId !== expectedProp
        ) {
          return;
        }
        if (expectedMapId && store.getCurrent().maps[expectedMapId]?.tilesetId !== tileset.id) {
          return;
        }
        activateSharedPrefabStamp(tileset.id, entry);
        onRerender();
      });
      return;
    }
  }
  activateSharedPrefabStamp(tileset.id, entry);
  onRerender();
}

function makeSharedPrefabCard(tileset: TilesetDef, entry: SharedPrefabEntry, onRerender: () => void): HTMLElement {
  const active = editorState.get().activePaletteStamp?.kitId === entry.installedKitId;
  const fullName = `${entry.title} — ${entry.sourceTilesetName} (${entry.width}×${entry.height})`;
  const testId = `palette-shared-${entry.uid}`;
  const button = el("button", {
    class: "palette-card palette-brush-card" + (active ? " is-active" : ""),
    attrs: {
      type: "button",
      role: "option",
      title: fullName,
      "aria-label": `${fullName}, 한 번에 배치`,
      "aria-selected": active ? "true" : "false",
      tabindex: "-1",
    },
    dataset: {
      testid: testId,
      brushKind: "prefab",
      prefabKitId: entry.installedKitId,
      sourceTileset: entry.sourceTilesetId,
    },
    on: {
      click: () => {
        if (document.activeElement === button) restoreCardFocus = testId;
        selectSharedPrefabCard(tileset, entry, onRerender);
      },
    },
  });
  const preview = brushSceneFromImageUrl(entry.previewImageUrl, 16, entry.previewTilesPerRow, {
    columns: entry.previewColumns,
    tiles: entry.previewTiles,
    overlays: entry.previewOverlays,
  });
  button.append(preview, el("span", { class: "palette-card-name", text: entry.title }));
  return button;
}

function selectPrefabCard(tileset: TilesetDef, card: BrushCard): void {
  const prefab = card.prefab;
  if (!prefab) return;
  sharedPrefabLoadSeq += 1;
  const active = editorState.get().activePaletteStamp?.kitId === prefab.id;
  activeTerrainId = null;
  if (active) {
    editorState.set({ activePaletteStamp: null });
    return;
  }
  dismissLocationDrawModeForTool("paint");
  recordRecentTile(prefab.paintTile);
  editorState.set({
    activePaletteStamp: paletteStampFromKit(prefab.kit, tileset.id, tileset.tileSize),
    activeInteractivePropId: null,
    tool: "paint",
    paintShape: "pen",
  });
}

function singleThumb(tileset: TilesetDef, tile: number): HTMLElement {
  return el("span", {
    class: "palette-card-thumb",
    attrs: { "aria-hidden": "true" },
    children: [tileCell(tileset, tile)],
  });
}

function readyTilesetSource(url: string): CanvasImageSource | Promise<CanvasImageSource | null> {
  return readySharedTilesetBitmap(url);
}

/**
 * 완성된 브러시 미리보기(최대 64×64px)의 LRU 캐시.
 * 거대한 타일셋 아틀라스(2048×7664 등)에서 카드마다 drawImage 를 9~16번 반복하는 대신
 * 첫 1회만 오프스크린에 구워 두고 스크롤/리렌더 시 1회 복사로 끝낸다.
 */
const BRUSH_THUMB_CACHE_LIMIT = 160;
const brushThumbnailCache = new Map<string, HTMLCanvasElement>();

function getCachedBrushThumbnail(key: string): HTMLCanvasElement | undefined {
  const cached = brushThumbnailCache.get(key);
  if (!cached) return undefined;
  brushThumbnailCache.delete(key);
  brushThumbnailCache.set(key, cached);
  return cached;
}

function setCachedBrushThumbnail(key: string, canvas: HTMLCanvasElement): void {
  if (brushThumbnailCache.size >= BRUSH_THUMB_CACHE_LIMIT) {
    const oldest = brushThumbnailCache.keys().next().value;
    if (oldest !== undefined) brushThumbnailCache.delete(oldest);
  }
  brushThumbnailCache.set(key, canvas);
}

/**
 * 브러시 썸네일 rAF 시간 분할 페인트 큐(프레임당 5ms 예산).
 * 타일셋 이미지 onload 또는 팔레트 마운트 시 카드 40개가 단일 태스크에 몰려 260~288ms LongTask 를
 * 만드는 것을 막고, 이미 DOM 에서 떨어진(detached) 캔버스는 즉시 건너뛴다.
 */
const BRUSH_PAINT_BUDGET_MS = 5;
type BrushPaintJob = () => void;
const brushPaintQueue: BrushPaintJob[] = [];
let brushPaintRaf: number | null = null;
const repaintUnfinishedCanvas = new WeakMap<HTMLCanvasElement, () => void>();

function clearBrushScenePaintQueue(): void {
  brushPaintQueue.length = 0;
  if (brushPaintRaf !== null && typeof cancelAnimationFrame === "function") {
    cancelAnimationFrame(brushPaintRaf);
  }
  brushPaintRaf = null;
}

function flushBrushPaintQueue(): void {
  brushPaintRaf = null;
  const start = typeof performance !== "undefined" ? performance.now() : Date.now();
  while (brushPaintQueue.length > 0) {
    const job = brushPaintQueue.shift()!;
    job();
    const elapsed = (typeof performance !== "undefined" ? performance.now() : Date.now()) - start;
    if (elapsed >= BRUSH_PAINT_BUDGET_MS) break;
  }
  if (brushPaintQueue.length > 0 && typeof requestAnimationFrame === "function") {
    brushPaintRaf = requestAnimationFrame(flushBrushPaintQueue);
  }
}

function enqueueBrushScenePaint(job: BrushPaintJob): void {
  if (typeof requestAnimationFrame !== "function") {
    job();
    return;
  }
  brushPaintQueue.push(job);
  if (brushPaintRaf === null) {
    brushPaintRaf = requestAnimationFrame(flushBrushPaintQueue);
  }
}

function mosaicCacheKey(
  imageUrl: string,
  source: number,
  safePerRow: number,
  draw: number,
  columns: number,
  mosaic: { readonly tiles: readonly number[]; readonly overlays?: readonly number[]; readonly stacks?: readonly (readonly number[])[] },
): string {
  const tilesPart = mosaic.tiles.join(",");
  const overlaysPart = mosaic.overlays ? mosaic.overlays.join(",") : "";
  const stacksPart = mosaic.stacks ? mosaic.stacks.map((s) => s.join(".")).join(";") : "";
  return `${imageUrl}|${source}|${safePerRow}|${draw}|${columns}|${tilesPart}|${overlaysPart}|${stacksPart}`;
}

let sharedBrushResizeObserver: ResizeObserver | null = null;
const brushCanvasByFrame = new WeakMap<Element, HTMLCanvasElement>();
const pendingBrushFrames = new Set<HTMLElement>();
let brushResizeRaf = 0;
let brushResizeGestureUnsub: (() => void) | null = null;

function flushBrushFrameResize(): void {
  brushResizeRaf = 0;
  if (isMapGestureActive()) {
    if (!brushResizeGestureUnsub) {
      brushResizeGestureUnsub = subscribeMapGesture((active) => {
        if (active) return;
        brushResizeGestureUnsub?.();
        brushResizeGestureUnsub = null;
        if (pendingBrushFrames.size > 0 && !brushResizeRaf && typeof requestAnimationFrame === "function") {
          brushResizeRaf = requestAnimationFrame(flushBrushFrameResize);
        }
      });
    }
    return;
  }
  const pairs: Array<{ readonly canvas: HTMLCanvasElement; readonly box: number }> = [];
  for (const frame of pendingBrushFrames) {
    if (!frame.isConnected) {
      sharedBrushResizeObserver?.unobserve(frame);
      continue;
    }
    const targetCanvas = brushCanvasByFrame.get(frame);
    if (!targetCanvas) continue;
    const box = Math.floor(Math.min(frame.clientWidth, frame.clientHeight) || frame.clientWidth);
    if (box > 0) pairs.push({ canvas: targetCanvas, box });
  }
  pendingBrushFrames.clear();
  for (const pair of pairs) applyBrushCanvasSize(pair.canvas, pair.box);
}

function observeBrushPreviewFrame(frame: HTMLElement, canvas: HTMLCanvasElement): void {
  if (typeof ResizeObserver !== "function") return;
  brushCanvasByFrame.set(frame, canvas);
  if (!sharedBrushResizeObserver) {
    sharedBrushResizeObserver = new ResizeObserver((entries) => {
      for (const entry of entries) {
        pendingBrushFrames.add(entry.target as HTMLElement);
      }
      if (!brushResizeRaf && typeof requestAnimationFrame === "function") {
        brushResizeRaf = requestAnimationFrame(flushBrushFrameResize);
      }
    });
  }
  sharedBrushResizeObserver.observe(frame);
}

/**
 * 미리보기 칸을 정수 배로 가득 채운다. 넘친 자리는 칸이 잘라 가운데를 보여 준다.
 * 비트맵 크기는 그대로라 픽셀이 갈라지지 않는다.
 */
function applyBrushCanvasSize(canvas: HTMLCanvasElement, box: number): void {
  const longSide = Math.max(canvas.width, canvas.height);
  if (box <= 0 || longSide <= 0) return;
  const scale = Math.max(1, Math.ceil(box / longSide));
  const nextW = `${canvas.width * scale}px`;
  const nextH = `${canvas.height * scale}px`;
  if (canvas.style.width !== nextW) canvas.style.width = nextW;
  if (canvas.style.height !== nextH) canvas.style.height = nextH;
}

/** Read-all → Write-all 배치 맞춤 — 카드 40개에서 40연타 Layout Thrashing 을 1회 레이아웃으로 줄인다. */
function fitBrushCanvasBatch(container: HTMLElement): void {
  const frames = container.querySelectorAll<HTMLElement>(".palette-brush-preview");
  if (frames.length === 0) return;
  const pairs: Array<{ readonly canvas: HTMLCanvasElement; readonly box: number }> = [];
  for (const frame of frames) {
    const canvas = frame.querySelector("canvas");
    if (!canvas) continue;
    const box = Math.floor(Math.min(frame.clientWidth, frame.clientHeight) || frame.clientWidth);
    if (box > 0) pairs.push({ canvas, box });
  }
  for (const pair of pairs) applyBrushCanvasSize(pair.canvas, pair.box);
}

type BrushMosaicInput = {
  readonly columns: number;
  readonly tiles: readonly number[];
  readonly overlays?: readonly number[];
  readonly stacks?: readonly (readonly number[])[];
};

const BEODEUL_BRUSH_IMAGE_CACHE_LIMIT = 512;
const beodeulBrushImages = new Map<string, HTMLImageElement>();

function getBeodeulBrushImage(url: string): HTMLImageElement {
  const cached = beodeulBrushImages.get(url);
  if (cached) {
    beodeulBrushImages.delete(url);
    beodeulBrushImages.set(url, cached);
    return cached;
  }
  const image = new Image();
  image.decoding = "async";
  image.src = url;
  if (beodeulBrushImages.size >= BEODEUL_BRUSH_IMAGE_CACHE_LIMIT) {
    const oldest = beodeulBrushImages.keys().next().value;
    if (oldest !== undefined) beodeulBrushImages.delete(oldest);
  }
  beodeulBrushImages.set(url, image);
  return image;
}

const BUNDLED_CHIPSET_PATH_BY_KEY: ReadonlyMap<string, string> = new Map(
  [...BUNDLED_EASYRPG_CHIPSET_ASSETS, ...BUNDLED_REFERENCE_CHIPSET_ASSETS].map((asset) => [asset.textureKey, asset.path]),
);

const graftMapByTilesetGrafts = new WeakMap<readonly TileGraft[], { readonly length: number; readonly map: ReadonlyMap<number, TileGraft> }>();

function graftByTargetFor(tileset: TilesetDef): ReadonlyMap<number, TileGraft> | null {
  const source = tileset.tileGrafts;
  if (!source || source.length === 0) return null;
  const cached = graftMapByTilesetGrafts.get(source);
  if (cached && cached.length === source.length) return cached.map;
  const map = new Map<number, TileGraft>();
  for (const graft of activeTileGrafts(tileset)) map.set(graft.targetTile, graft);
  graftMapByTilesetGrafts.set(source, { length: source.length, map });
  return map;
}

function resolveGraftSourceUrl(sourceChipset: string): string | null {
  const uploaded = store.getCurrent().assets.uploaded[sourceChipset];
  const uploadedUrl = uploaded ? uploadedAssetUrl(uploaded) : "";
  if (uploadedUrl) return withInlineAsset(uploadedUrl);
  const beodeulUrl = resolveBeodeulObjectUrl(sourceChipset);
  if (beodeulUrl) return withInlineAsset(beodeulUrl);
  const bundledPath = sourceChipset === TEX_TILESET ? ASSET_TILESET : BUNDLED_CHIPSET_PATH_BY_KEY.get(sourceChipset);
  return bundledPath ? withInlineAsset(`/${bundledPath}`) : null;
}

function collectMosaicTileIds(mosaic: BrushMosaicInput): number[] {
  const ids: number[] = [];
  for (const tile of mosaic.tiles) if (tile >= 0) ids.push(tile);
  for (const stack of mosaic.stacks ?? []) {
    for (const tile of stack) if (tile >= 0) ids.push(tile);
  }
  for (const tile of mosaic.overlays ?? []) if (tile >= 0) ids.push(tile);
  return ids;
}

function drawBeodeulOverlay(
  context: CanvasRenderingContext2D,
  image: HTMLImageElement,
  width: number,
  height: number,
): void {
  const natW = image.naturalWidth;
  const natH = image.naturalHeight;
  if (natW <= 0 || natH <= 0) return;
  let drawW = natW;
  let drawH = natH;
  if (natW > width || natH > height) {
    const scale = Math.min(width / natW, height / natH);
    drawW = Math.max(1, Math.round(natW * scale));
    drawH = Math.max(1, Math.round(natH * scale));
  } else if (natW <= 24 && natH <= 24 && natW * 2 <= width && natH * 2 <= height) {
    drawW = natW * 2;
    drawH = natH * 2;
  }
  const dx = Math.floor((width - drawW) / 2);
  const dy = Math.floor((height - drawH) / 2);
  context.imageSmoothingEnabled = false;
  context.drawImage(image, dx, dy, drawW, drawH);
}

/**
 * `bd-object:*` 상위 프리팹은 개별 PNG(`/assets/beodeul-objects/<id>.png`)가 원본이다.
 * 첫 부팅 직후 수천 장 이식 아틀라스 베이크가 끝나기 전에도 빈 초록 잔디 칸 대신
 * 바탕 타일 위에 개별 PNG 를 직접 얹어 즉시 렌더하고 로드 완료 시 다시 칠한다.
 */
function brushSceneWithBeodeulOverlay(
  tileset: TilesetDef,
  mosaic: BrushMosaicInput,
  beodeul: BeodeulPlaceableObject,
): HTMLElement {
  const baseUrl = tilesetBaseImageUrl(tileset);
  const beodeulUrl = withInlineAsset(beodeulObjectImageUrl(beodeul));
  const columns = Math.max(1, mosaic.columns);
  const rows = Math.max(1, Math.ceil(mosaic.tiles.length / columns));
  const source = Math.max(1, tileset.tileSize || 16);
  const safePerRow = Math.max(1, tileset.tilesPerRow || 1);
  let draw = source;
  while (Math.max(columns, rows) * draw > 64 && draw % 2 === 0) draw /= 2;
  const width = columns * draw;
  const height = rows * draw;
  const canvas = document.createElement("canvas");
  canvas.className = "palette-brush-scene";
  canvas.width = width;
  canvas.height = height;
  canvas.setAttribute("aria-hidden", "true");
  const frame = el("span", { class: "palette-brush-preview", attrs: { "aria-hidden": "true" } });
  frame.append(canvas);
  observeBrushPreviewFrame(frame, canvas);
  const cacheKey = `${mosaicCacheKey(baseUrl, source, safePerRow, draw, columns, { tiles: mosaic.tiles })}|beodeul:${beodeulUrl}`;
  const paintFromCache = (cached: HTMLCanvasElement): void => {
    const context = canvas.getContext("2d");
    if (!context) return;
    context.imageSmoothingEnabled = false;
    context.drawImage(cached, 0, 0);
    repaintUnfinishedCanvas.delete(canvas);
  };
  const cachedThumb = getCachedBrushThumbnail(cacheKey);
  if (cachedThumb) {
    paintFromCache(cachedThumb);
    return frame;
  }
  let awaitingBeodeul = false;
  const drawBackgroundTiles = (context: CanvasRenderingContext2D, baseImage: CanvasImageSource): void => {
    context.imageSmoothingEnabled = false;
    mosaic.tiles.forEach((tile, index) => {
      if (tile < 0) return;
      const sx = (tile % safePerRow) * source;
      const sy = Math.floor(tile / safePerRow) * source;
      const dx = (index % columns) * draw;
      const dy = Math.floor(index / columns) * draw;
      context.drawImage(baseImage, sx, sy, source, source, dx, dy, draw, draw);
    });
  };
  const paint = (baseImage: CanvasImageSource, requireConnected = true): void => {
    if (requireConnected && !canvas.isConnected) return;
    const existing = getCachedBrushThumbnail(cacheKey);
    if (existing) {
      paintFromCache(existing);
      return;
    }
    const beodeulImg = getBeodeulBrushImage(beodeulUrl);
    if (beodeulImg.complete && beodeulImg.naturalWidth > 0) {
      const offscreen = document.createElement("canvas");
      offscreen.width = width;
      offscreen.height = height;
      const offCtx = offscreen.getContext("2d");
      const targetCtx = canvas.getContext("2d");
      const context = offCtx ?? targetCtx;
      if (!context) return;
      drawBackgroundTiles(context, baseImage);
      drawBeodeulOverlay(context, beodeulImg, width, height);
      if (offCtx && targetCtx) {
        setCachedBrushThumbnail(cacheKey, offscreen);
        targetCtx.clearRect(0, 0, width, height);
        targetCtx.imageSmoothingEnabled = false;
        targetCtx.drawImage(offscreen, 0, 0);
      }
      repaintUnfinishedCanvas.delete(canvas);
      return;
    }
    const targetCtx = canvas.getContext("2d");
    if (targetCtx) drawBackgroundTiles(targetCtx, baseImage);
    if (beodeulImg.complete && beodeulImg.naturalWidth === 0) {
      if (beodeulBrushImages.get(beodeulUrl) === beodeulImg) beodeulBrushImages.delete(beodeulUrl);
      repaintUnfinishedCanvas.delete(canvas);
      return;
    }
    if (!awaitingBeodeul) {
      awaitingBeodeul = true;
      beodeulImg.addEventListener("load", () => {
        awaitingBeodeul = false;
        if (canvas.isConnected) enqueueBrushScenePaint(() => paint(baseImage, true));
      }, { once: true });
      beodeulImg.addEventListener("error", () => {
        awaitingBeodeul = false;
        if (beodeulBrushImages.get(beodeulUrl) === beodeulImg) beodeulBrushImages.delete(beodeulUrl);
      }, { once: true });
    }
  };
  const triggerPaint = (): void => {
    // 개별 PNG 로드를 즉시 시작해 바탕 타일 디코딩과 병렬로 받는다(테스트 DOM 제외).
    const isTestDom = typeof navigator !== "undefined" && /happy-?dom|jsdom/i.test(navigator.userAgent);
    if (!isTestDom && typeof Image === "function") getBeodeulBrushImage(beodeulUrl);
    const ready = readyTilesetSource(baseUrl);
    if (ready instanceof Promise) {
      void ready.then((sourceImg) => {
        if (sourceImg && canvas.isConnected) enqueueBrushScenePaint(() => paint(sourceImg, true));
      });
    } else if (typeof requestAnimationFrame !== "function") {
      paint(ready, false);
    } else {
      enqueueBrushScenePaint(() => paint(ready, true));
    }
  };
  repaintUnfinishedCanvas.set(canvas, triggerPaint);
  triggerPaint();
  return frame;
}

/** 이식 아틀라스 베이크 전에도 이식 원본 시트(1~2장)에서 해당 칸만 직접 블릿해 빈 초록 썸네일을 막는다. */
function brushSceneWithDirectGrafts(
  tileset: TilesetDef,
  baseUrl: string,
  mosaic: BrushMosaicInput,
  graftMap: ReadonlyMap<number, TileGraft>,
): HTMLElement {
  const columns = Math.max(1, mosaic.columns);
  const rows = Math.max(1, Math.ceil(mosaic.tiles.length / columns));
  const source = Math.max(1, tileset.tileSize || 16);
  const safePerRow = Math.max(1, tileset.tilesPerRow || 1);
  let draw = source;
  while (Math.max(columns, rows) * draw > 64 && draw % 2 === 0) draw /= 2;
  const width = columns * draw;
  const height = rows * draw;
  const canvas = document.createElement("canvas");
  canvas.className = "palette-brush-scene";
  canvas.width = width;
  canvas.height = height;
  canvas.setAttribute("aria-hidden", "true");
  const frame = el("span", { class: "palette-brush-preview", attrs: { "aria-hidden": "true" } });
  frame.append(canvas);
  observeBrushPreviewFrame(frame, canvas);

  const sourceInfos = new Map<string, { readonly url: string; readonly tileSize: number; readonly tilesPerRow: number }>();
  for (const tile of collectMosaicTileIds(mosaic)) {
    const graft = graftMap.get(tile);
    if (!graft || sourceInfos.has(graft.sourceChipset)) continue;
    const url = resolveGraftSourceUrl(graft.sourceChipset);
    if (!url) continue;
    const isUploaded = Boolean(store.getCurrent().assets.uploaded[graft.sourceChipset]);
    const uploadedGeom = isUploaded ? uploadedGraftGeometryIn(store.getCurrent().tilesets, graft.sourceChipset) : null;
    sourceInfos.set(graft.sourceChipset, {
      url,
      tileSize: Math.max(1, graft.sourceTileSize || uploadedGeom?.tileSize || bundledChipsetTileSize(graft.sourceChipset) || source),
      tilesPerRow: Math.max(1, graft.sourceTilesPerRow || uploadedGeom?.tilesPerRow || bundledChipsetTilesPerRow(graft.sourceChipset) || 1),
    });
  }
  const graftSig = [...sourceInfos.entries()].map(([k, v]) => `${k}:${v.url}`).sort().join(",");
  const cacheKey = `${mosaicCacheKey(baseUrl, source, safePerRow, draw, columns, mosaic)}|direct-graft:${graftSig}`;
  const paintFromCache = (cached: HTMLCanvasElement): void => {
    const context = canvas.getContext("2d");
    if (!context) return;
    context.imageSmoothingEnabled = false;
    context.drawImage(cached, 0, 0);
    repaintUnfinishedCanvas.delete(canvas);
  };
  const cachedThumb = getCachedBrushThumbnail(cacheKey);
  if (cachedThumb) {
    paintFromCache(cachedThumb);
    return frame;
  }

  const paint = (
    baseImage: CanvasImageSource,
    resolvedSources: ReadonlyMap<string, CanvasImageSource>,
    allReady: boolean,
    requireConnected = true,
  ): void => {
    if (requireConnected && !canvas.isConnected) return;
    const existing = getCachedBrushThumbnail(cacheKey);
    if (existing) {
      paintFromCache(existing);
      return;
    }
    const offscreen = allReady ? document.createElement("canvas") : null;
    if (offscreen) {
      offscreen.width = width;
      offscreen.height = height;
    }
    const offCtx = offscreen?.getContext("2d") ?? null;
    const targetCtx = canvas.getContext("2d");
    const context = offCtx ?? targetCtx;
    if (!context) return;
    context.imageSmoothingEnabled = false;
    const drawTile = (tile: number, dx: number, dy: number): void => {
      if (tile < 0) return;
      const graft = graftMap.get(tile);
      if (graft) {
        const info = sourceInfos.get(graft.sourceChipset);
        const srcImg = resolvedSources.get(graft.sourceChipset);
        if (info && srcImg) {
          const sx = (graft.sourceTile % info.tilesPerRow) * info.tileSize;
          const sy = Math.floor(graft.sourceTile / info.tilesPerRow) * info.tileSize;
          context.drawImage(srcImg, sx, sy, info.tileSize, info.tileSize, dx, dy, draw, draw);
          return;
        }
      }
      const sx = (tile % safePerRow) * source;
      const sy = Math.floor(tile / safePerRow) * source;
      context.drawImage(baseImage, sx, sy, source, source, dx, dy, draw, draw);
    };
    mosaic.tiles.forEach((tile, index) => {
      const dx = (index % columns) * draw;
      const dy = Math.floor(index / columns) * draw;
      drawTile(tile, dx, dy);
      for (const extra of mosaic.stacks?.[index] ?? []) drawTile(extra, dx, dy);
      drawTile(mosaic.overlays?.[index] ?? -1, dx, dy);
    });
    if (offscreen && offCtx && targetCtx) {
      setCachedBrushThumbnail(cacheKey, offscreen);
      targetCtx.clearRect(0, 0, width, height);
      targetCtx.imageSmoothingEnabled = false;
      targetCtx.drawImage(offscreen, 0, 0);
    }
    if (allReady) repaintUnfinishedCanvas.delete(canvas);
  };

  const triggerPaint = (): void => {
    const resolvedSources = new Map<string, CanvasImageSource>();
    const pendingPromises: Promise<void>[] = [];
    for (const [chipKey, info] of sourceInfos.entries()) {
      const ready = readyTilesetSource(info.url);
      if (ready instanceof Promise) {
        pendingPromises.push(ready.then((img) => {
          if (img) resolvedSources.set(chipKey, img);
        }));
      } else {
        resolvedSources.set(chipKey, ready);
      }
    }
    const baseReady = readyTilesetSource(baseUrl);
    const finish = (baseImg: CanvasImageSource, requireConnected: boolean): void => {
      if (pendingPromises.length === 0) {
        if (!requireConnected) paint(baseImg, resolvedSources, true, false);
        else enqueueBrushScenePaint(() => paint(baseImg, resolvedSources, true, true));
        return;
      }
      if (!requireConnected) paint(baseImg, resolvedSources, false, false);
      else enqueueBrushScenePaint(() => paint(baseImg, resolvedSources, false, true));
      void Promise.all(pendingPromises).then(() => {
        if (canvas.isConnected) {
          const complete = resolvedSources.size >= sourceInfos.size;
          enqueueBrushScenePaint(() => paint(baseImg, resolvedSources, complete, true));
        }
      });
    };
    if (baseReady instanceof Promise) {
      void baseReady.then((baseImg) => {
        if (baseImg && canvas.isConnected) finish(baseImg, true);
      });
    } else if (typeof requestAnimationFrame !== "function") {
      finish(baseReady, false);
    } else {
      finish(baseReady, true);
    }
  };
  repaintUnfinishedCanvas.set(canvas, triggerPaint);
  triggerPaint();
  return frame;
}

/** 브러시 미리보기는 칸을 CSS 격자로 늘리지 않는다. 정수 화소로 한 장에 그린 뒤 픽셀 배율로 키운다. */
function brushScene(tileset: TilesetDef, mosaic: BrushMosaicInput): HTMLElement {
  const imageUrl = tilesetImageUrl(tileset);
  const baseUrl = tilesetBaseImageUrl(tileset);
  if (imageUrl === baseUrl && hasActiveTileGrafts(tileset)) {
    const graftMap = graftByTargetFor(tileset);
    if (graftMap && collectMosaicTileIds(mosaic).some((tile) => graftMap.has(tile))) {
      return brushSceneWithDirectGrafts(tileset, baseUrl, mosaic, graftMap);
    }
  }
  return brushSceneFromImageUrl(imageUrl, Math.max(1, tileset.tileSize || 16), tileset.tilesPerRow, mosaic);
}

function brushSceneFromImageUrl(
  imageUrl: string,
  tileSize: number,
  tilesPerRow: number,
  mosaic: { readonly columns: number; readonly tiles: readonly number[]; readonly overlays?: readonly number[]; readonly stacks?: readonly (readonly number[])[] },
): HTMLElement {
  const columns = Math.max(1, mosaic.columns);
  const rows = Math.max(1, Math.ceil(mosaic.tiles.length / columns));
  const source = Math.max(1, tileSize || 16);
  const safePerRow = Math.max(1, tilesPerRow || 1);
  let draw = source;
  while (Math.max(columns, rows) * draw > 64 && draw % 2 === 0) draw /= 2;
  const width = columns * draw;
  const height = rows * draw;
  const canvas = document.createElement("canvas");
  canvas.className = "palette-brush-scene";
  canvas.width = width;
  canvas.height = height;
  canvas.setAttribute("aria-hidden", "true");
  const frame = el("span", { class: "palette-brush-preview", attrs: { "aria-hidden": "true" } });
  frame.append(canvas);
  observeBrushPreviewFrame(frame, canvas);
  const cacheKey = mosaicCacheKey(imageUrl, source, safePerRow, draw, columns, mosaic);
  const paintFromCache = (cached: HTMLCanvasElement): void => {
    const context = canvas.getContext("2d");
    if (!context) return;
    context.imageSmoothingEnabled = false;
    context.drawImage(cached, 0, 0);
    repaintUnfinishedCanvas.delete(canvas);
  };
  const cachedThumb = getCachedBrushThumbnail(cacheKey);
  if (cachedThumb) {
    paintFromCache(cachedThumb);
    return frame;
  }
  const paint = (image: CanvasImageSource, requireConnected = true): void => {
    if (requireConnected && !canvas.isConnected) return;
    const existing = getCachedBrushThumbnail(cacheKey);
    if (existing) {
      paintFromCache(existing);
      return;
    }
    const offscreen = document.createElement("canvas");
    offscreen.width = width;
    offscreen.height = height;
    const offCtx = offscreen.getContext("2d");
    const targetCtx = canvas.getContext("2d");
    const context = offCtx ?? targetCtx;
    if (!context) return;
    context.imageSmoothingEnabled = false;
    const drawTile = (tile: number, dx: number, dy: number): void => {
      if (tile < 0) return;
      const sx = (tile % safePerRow) * source;
      const sy = Math.floor(tile / safePerRow) * source;
      context.drawImage(image, sx, sy, source, source, dx, dy, draw, draw);
    };
    mosaic.tiles.forEach((tile, index) => {
      const dx = (index % columns) * draw;
      const dy = Math.floor(index / columns) * draw;
      drawTile(tile, dx, dy);
      for (const extra of mosaic.stacks?.[index] ?? []) drawTile(extra, dx, dy);
      drawTile(mosaic.overlays?.[index] ?? -1, dx, dy);
    });
    if (offCtx && targetCtx) {
      setCachedBrushThumbnail(cacheKey, offscreen);
      targetCtx.imageSmoothingEnabled = false;
      targetCtx.drawImage(offscreen, 0, 0);
    }
    repaintUnfinishedCanvas.delete(canvas);
  };
  const triggerPaint = (): void => {
    const ready = readyTilesetSource(imageUrl);
    if (ready instanceof Promise) {
      void ready.then((sourceImg) => {
        if (sourceImg && canvas.isConnected) enqueueBrushScenePaint(() => paint(sourceImg, true));
      });
    } else if (typeof requestAnimationFrame !== "function") {
      paint(ready, false);
    } else {
      enqueueBrushScenePaint(() => paint(ready, true));
    }
  };
  repaintUnfinishedCanvas.set(canvas, triggerPaint);
  triggerPaint();
  return frame;
}

function tileCell(tileset: TilesetDef, tile: number, overlay = -1): HTMLElement {
  const sprites: HTMLElement[] = [];
  if (tile >= 0) sprites.push(tileSprite(tileset, tile, false));
  if (overlay >= 0) sprites.push(tileSprite(tileset, overlay, true));
  if (sprites.length === 0) return el("span", { class: "palette-card-cell is-empty", attrs: { "aria-hidden": "true" } });
  return el("span", { class: "palette-card-cell", attrs: { "aria-hidden": "true" }, children: sprites });
}

function tileSprite(tileset: TilesetDef, tile: number, overlay: boolean): HTMLElement {
  return el("span", {
    class: overlay ? "palette-card-sprite is-overlay" : "palette-card-sprite",
    attrs: { "aria-hidden": "true", style: tilesetTileBackgroundStyle(tileset, tile, PALETTE_THUMB_PX) },
  });
}

function mountCardWindow<T>(
  host: HTMLElement,
  items: readonly T[],
  columns: number,
  rowPx: number,
  renderItem: (item: T) => HTMLElement,
  emptyText: string,
): void {
  if (items.length === 0) {
    host.append(el("p", {
      class: "palette-smart-note",
      text: emptyText,
      dataset: { testid: "palette-smart-empty" },
    }));
    return;
  }
  const spacer = el("div", { class: "palette-card-spacer", dataset: { itemCount: String(items.length) } });
  const windowEl = el("div", {
    class: "palette-card-window is-brush",
    attrs: { role: "listbox", "aria-label": "브러시", "data-editor-navigation-owner": "true" },
    dataset: { columns: String(columns) },
  });
  installCardRoving(windowEl, columns);
  spacer.append(windowEl);
  host.append(spacer);
  let stride = rowPx;
  let cachedCols = columns;
  let measuredStride = false;
  let lastRangeKey = "";
  let lastMeasuredWidth = -1;
  let scrollFrame: number | null = null;
  const renderedCards = new Map<number, HTMLElement>();
  const MAX_CARD_CACHE = 160;

  const paint = (remeasure = false): void => {
    if (remeasure || !measuredStride) {
      cachedCols = usedColumnCount(windowEl, columns);
      if (windowEl.dataset.columns !== String(cachedCols)) windowEl.dataset.columns = String(cachedCols);
      const card = windowEl.querySelector<HTMLElement>(".palette-card");
      const measured = card?.offsetHeight ?? 0;
      if (measured > 0) {
        stride = measured + CARD_GAP_PX;
        measuredStride = true;
      }
    }
    const cols = cachedCols;
    const rows = Math.ceil(items.length / cols);
    const nextHeight = `${Math.max(stride - CARD_GAP_PX, rows * stride - CARD_GAP_PX)}px`;
    if (spacer.style.height !== nextHeight) spacer.style.height = nextHeight;
    const height = host.clientHeight;
    const startRow = height > 0 ? Math.max(0, Math.floor(host.scrollTop / stride) - 1) : 0;
    const start = startRow * cols;
    const visibleRows = height > 0
      ? Math.ceil(height / stride) + 3
      : Math.ceil(PALETTE_CARD_WINDOW / cols);
    const end = Math.min(items.length, start + visibleRows * cols);
    const nextTop = `${startRow * stride}px`;
    if (windowEl.style.top !== nextTop) windowEl.style.top = nextTop;
    const rangeKey = `${cols}|${start}|${end}|${items.length}`;
    if (rangeKey === lastRangeKey) {
      if (remeasure) {
        const width = host.clientWidth;
        if (width !== lastMeasuredWidth) {
          lastMeasuredWidth = width;
          fitBrushCanvasBatch(windowEl);
        }
      }
      return;
    }
    lastRangeKey = rangeKey;
    lastMeasuredWidth = host.clientWidth;
    const active = typeof document === "undefined" ? null : document.activeElement;
    if (active instanceof HTMLElement && windowEl.contains(active)) {
      const focusedCard = active.closest(".palette-card");
      if (focusedCard instanceof HTMLElement && focusedCard.dataset.testid) {
        restoreCardFocus = focusedCard.dataset.testid;
      }
    }
    const nodes: HTMLElement[] = [];
    for (let index = start; index < end; index += 1) {
      const item = items[index];
      if (item === undefined) continue;
      let node = renderedCards.get(index);
      if (!node) {
        node = renderItem(item);
        renderedCards.set(index, node);
      } else {
        syncBrushCardNodeActive(node);
      }
      nodes.push(node);
    }
    if (renderedCards.size > MAX_CARD_CACHE) {
      for (const key of renderedCards.keys()) {
        if (key < start - cols * 4 || key >= end + cols * 4) {
          renderedCards.delete(key);
        }
      }
    }
    windowEl.replaceChildren(...nodes);
    for (const node of nodes) {
      const canvas = node.querySelector("canvas");
      if (canvas) repaintUnfinishedCanvas.get(canvas)?.();
    }
    fitBrushCanvasBatch(windowEl);
    syncCardTabStop(windowEl);
  };
  paint(true);
  const onScroll = (): void => {
    if (typeof requestAnimationFrame !== "function") {
      paint(false);
      return;
    }
    if (scrollFrame !== null) return;
    scrollFrame = requestAnimationFrame(() => {
      scrollFrame = null;
      if (host.isConnected) paint(false);
    });
  };
  host.addEventListener("scroll", onScroll, { passive: true });
  installBrushScroll(host);
  if (typeof ResizeObserver === "function") {
    let resizeRaf = 0;
    const observer = new ResizeObserver(() => {
      if (!host.isConnected) {
        observer.disconnect();
        if (scrollFrame !== null && typeof cancelAnimationFrame === "function") {
          cancelAnimationFrame(scrollFrame);
          scrollFrame = null;
        }
        return;
      }
      if (resizeRaf) return;
      resizeRaf = requestAnimationFrame(() => {
        resizeRaf = 0;
        if (host.isConnected) paint(true);
      });
    });
    observer.observe(host);
  } else if (typeof requestAnimationFrame === "function") {
    requestAnimationFrame(() => { if (host.isConnected) paint(true); });
  }
}

function installBrushScroll(host: HTMLElement): void {
  let drag: { pointerId: number; y: number; top: number; moved: boolean } | null = null;
  host.addEventListener("pointerdown", (event) => {
    if (event.button !== 0) return;
    drag = { pointerId: event.pointerId, y: event.clientY, top: host.scrollTop, moved: false };
  });
  host.addEventListener("pointermove", (event) => {
    if (!drag || event.pointerId !== drag.pointerId) return;
    const dy = event.clientY - drag.y;
    if (!drag.moved && Math.abs(dy) < 6) return;
    drag.moved = true;
    if (host.setPointerCapture) host.setPointerCapture(event.pointerId);
    host.scrollTop = drag.top - dy;
  });
  const end = (event: PointerEvent): void => {
    if (!drag || event.pointerId !== drag.pointerId) return;
    if (drag.moved) {
      const stopClick = (click: Event): void => {
        click.preventDefault();
        click.stopPropagation();
        host.removeEventListener("click", stopClick, true);
      };
      host.addEventListener("click", stopClick, true);
    }
    drag = null;
  };
  host.addEventListener("pointerup", end);
  host.addEventListener("pointercancel", end);
}

function windowCards(windowEl: HTMLElement): HTMLElement[] {
  return Array.from(windowEl.querySelectorAll<HTMLElement>(".palette-card"));
}

function syncCardTabStop(
  windowEl: HTMLElement,
  options?: { readonly preferSelected?: boolean; readonly clearRestore?: boolean },
): void {
  const cards = windowCards(windowEl);
  if (cards.length === 0) return;
  const focused = typeof document === "undefined" ? null : document.activeElement;
  const restore = restoreCardFocus ? cards.find((card) => card.dataset.testid === restoreCardFocus) : undefined;
  const stop = restore
    ?? (options?.preferSelected ? cards.find((card) => card.getAttribute("aria-selected") === "true") : undefined)
    ?? cards.find((card) => card === focused)
    ?? cards.find((card) => card.getAttribute("aria-selected") === "true")
    ?? cards[0]!;
  for (const card of cards) card.tabIndex = card === stop ? 0 : -1;
  if (restore && restore.isConnected) {
    restore.focus({ preventScroll: true });
    restoreCardFocus = null;
  } else if (options?.clearRestore !== false) {
    restoreCardFocus = null;
  }
}

/** 배치된 칸 수. 너비가 0이면(헤드리스) 호출자가 넘긴 열 수를 쓴다. */
function usedColumnCount(windowEl: HTMLElement, fallback: number): number {
  if (windowEl.clientWidth <= 0 || typeof getComputedStyle !== "function") return fallback;
  let template = "";
  try {
    // 가짜·부분 스타일 객체는 gridTemplateColumns 를 비워 둘 수 있다 — 문자열이 아니면 열 수를 모른다.
    const value: unknown = getComputedStyle(windowEl).gridTemplateColumns;
    template = typeof value === "string" ? value : "";
  } catch { return fallback; }
  const tracks = template.split(/\s+/u).filter((part) => /^\d+(?:\.\d+)?px$/u.test(part) && Number.parseFloat(part) > 0);
  return tracks.length > 0 ? tracks.length : fallback;
}

function installCardRoving(windowEl: HTMLElement, columns: number): void {
  windowEl.addEventListener("keydown", (event: KeyboardEvent) => {
    const cards = windowCards(windowEl);
    const current = cards.findIndex((card) => card === event.target);
    if (current < 0) return;
    const cols = Number(windowEl.dataset.columns) || columns;
    const last = cards.length - 1;
    const next = event.key === "ArrowRight" ? current + 1
      : event.key === "ArrowLeft" ? current - 1
      : event.key === "ArrowDown" ? current + cols
      : event.key === "ArrowUp" ? current - cols
      : event.key === "Home" ? 0
      : event.key === "End" ? last
      : null;
    if (next === null) return;
    event.preventDefault();
    event.stopPropagation();
    const target = cards[Math.max(0, Math.min(last, next))];
    if (!target) return;
    for (const card of cards) card.tabIndex = card === target ? 0 : -1;
    target.focus();
  });
}

export function installPaletteTileContextMenu(
  root: HTMLElement,
  tileset: TilesetDef,
  onSelectTile: (index: number) => void,
  onRerender: () => void,
): void {
  root.addEventListener("contextmenu", (event) => {
    if (!(event.target instanceof Element)) return;
    const host = event.target.closest<HTMLElement>("[data-palette-tile], .chipset-tile");
    if (!host || !root.contains(host)) return;
    const index = Number(host.dataset.paletteTile ?? host.dataset.tileIndex);
    if (!Number.isInteger(index) || index < 0 || index >= tileset.count) return;
    event.preventDefault();
    openPaletteTileMenu(event.clientX, event.clientY, tileset, index, onSelectTile, onRerender);
  });
}

function openPaletteTileMenu(
  x: number,
  y: number,
  tileset: TilesetDef,
  index: number,
  onSelectTile: (index: number) => void,
  onRerender: () => void,
): void {
  closePaletteTileMenu();
  const label = tileShortLabel(tileset, index);
  const favorite = isFavoriteTile(index);
  const region = selectedRegion();
  const menu = el("div", {
    class: "palette-tile-menu",
    attrs: { role: "menu" },
    dataset: { testid: "palette-tile-menu" },
  });
  menu.append(menuItem("palette-menu-select", "이 타일 선택", false, () => {
    closePaletteTileMenu();
    activeTerrainId = null;
    onSelectTile(index);
  }));
  menu.append(menuItem("palette-menu-favorite", favorite ? "즐겨찾기에서 빼기" : "즐겨찾기에 추가", false, () => {
    toggleFavoriteTile(index);
    closePaletteTileMenu();
    onRerender();
  }));
  const fill = menuItem("palette-menu-fill", "조수에게: 이 타일로 선택 영역 채우기", !region, () => {
    if (!region) {
      toast("맵에서 영역을 먼저 선택하세요. 캔버스에서 우클릭으로 드래그하면 영역이 잡힙니다.", "info");
      return;
    }
    closePaletteTileMenu();
    requestAiRegionHandoff({
      mapId: region.mapId,
      region: { x: region.x, y: region.y, width: region.width, height: region.height },
      instruction: `선택 영역(${region.x},${region.y} ${region.width}×${region.height})을 「${label}」 타일 ${index}번으로 채워 줘.`,
      autoRun: true,
    });
  });
  if (!region) fill.title = "맵에서 영역을 먼저 선택하세요. 캔버스에서 우클릭으로 드래그하면 영역이 잡힙니다.";
  menu.append(fill);
  document.body.append(menu);
  const width = menu.offsetWidth || 260;
  const height = menu.offsetHeight || 148;
  const maxLeft = Math.max(8, window.innerWidth - width - 8);
  let top = y;
  if (top + height > window.innerHeight - 8) top = y - height;
  if (top < 8) top = 8;
  menu.style.left = `${Math.min(Math.max(8, x), maxLeft)}px`;
  menu.style.top = `${top}px`;
  menuEl = menu;
  const close = (event: Event): void => {
    if (event.target instanceof Node && menu.contains(event.target)) return;
    closePaletteTileMenu();
  };
  const onKey = (event: KeyboardEvent): void => {
    if (event.key === "Escape") closePaletteTileMenu();
  };
  setTimeout(() => {
    document.addEventListener("pointerdown", close);
    document.addEventListener("keydown", onKey);
    menu.dataset.bound = "1";
    (menu as HTMLElement & { __close?: (event: Event) => void }).__close = close;
    (menu as HTMLElement & { __key?: (event: KeyboardEvent) => void }).__key = onKey;
  }, 0);
}

function menuItem(testId: string, label: string, muted: boolean, onClick: () => void): HTMLButtonElement {
  return el("button", {
    class: "palette-tile-menu-item" + (muted ? " is-disabled" : ""),
    text: label,
    attrs: { type: "button", role: "menuitem", "aria-disabled": muted ? "true" : "false" },
    dataset: { testid: testId },
    on: { click: () => onClick() },
  });
}

function closePaletteTileMenu(): void {
  const menu = menuEl;
  menuEl = null;
  if (!menu) return;
  const extra = menu as HTMLElement & { __close?: (event: Event) => void; __key?: (event: KeyboardEvent) => void };
  if (extra.__close) document.removeEventListener("pointerdown", extra.__close);
  if (extra.__key) document.removeEventListener("keydown", extra.__key);
  menu.remove();
}

function selectedRegion(): { mapId: string; x: number; y: number; width: number; height: number } | null {
  const state = editorState.get();
  const selection = state.selection;
  const mapId = state.currentMapId;
  if (!selection || !mapId || selection.mapId !== mapId) return null;
  if (selection.width < 1 || selection.height < 1) return null;
  return { mapId, x: selection.x, y: selection.y, width: selection.width, height: selection.height };
}

function showPaletteTileTip(anchor: HTMLElement, text: string): void {
  if (!tipEl) {
    tipEl = el("div", { class: "palette-tile-tip", attrs: { role: "tooltip" }, dataset: { testid: "palette-tile-tooltip" } });
    document.body.append(tipEl);
  }
  tipEl.textContent = text;
  tipEl.hidden = false;
  const rect = anchor.getBoundingClientRect();
  const width = tipEl.offsetWidth || 72;
  const height = tipEl.offsetHeight || 24;
  const above = rect.top - height - 6;
  const top = above >= 8 ? above : rect.bottom + 6;
  const left = Math.min(Math.max(8, rect.left + rect.width / 2 - width / 2), window.innerWidth - width - 8);
  tipEl.style.left = `${left}px`;
  tipEl.style.top = `${top}px`;
}

function hidePaletteTileTip(): void {
  if (tipEl) tipEl.hidden = true;
}
