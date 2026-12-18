// editor/panels/eventEditor/npcGraphicObjectTabs.ts
// 이벤트 그래픽 피커의 「상호작용 오브젝트(iprop 156종)」 패널과 「타일셋(프리팹 · 개별 타일)」 탭 UI.
import { el } from "@/util/dom";
import {
  allInteractiveProps,
  interactivePropFootprint,
  interactivePropFrameIndex,
  interactivePropFromSpriteId,
  interactivePropPassRows,
  interactivePropSpriteId,
  interactivePropStripUrl,
  type InteractivePropCategory,
  type InteractivePropEntry,
} from "@/project/interactiveProps";
import {
  resolveTilesetKitSprite,
  resolveTilesetTileSprite,
  tilesetKitFootprint,
  tilesetKitPassRows,
  tilesetKitSpriteId,
  tilesetTileSpriteId,
} from "@/project/tilesetEventSprites";
import {
  paletteCatalogFor,
  prefabThumbTiles,
  tileShortLabel,
  type PrefabCard,
} from "@/editor/panels/tilePaletteCatalog";
import { tilesetImageUrl, tilesetTileBackgroundStyle } from "@/editor/tilesetImage";
import type { CharacterFootprint, EventPageGraphic, MapId, Project, SectionStructureKitDef, TilesetDef } from "@/project/types";

export interface ObjectTabCommitResult {
  readonly graphic: EventPageGraphic;
  readonly footprint: CharacterFootprint;
  readonly passRows: number;
}

export interface GraphicObjectTabPane {
  readonly root: HTMLElement;
  readonly count: number;
  readonly searchInput?: HTMLInputElement;
  readonly commit: (baseGraphic: EventPageGraphic) => ObjectTabCommitResult | null;
}

export interface VisualCardOptions {
  readonly testid: string;
  readonly label: string;
  readonly fullTitle?: string;
  readonly badge?: string;
  readonly active: boolean;
  readonly dataset?: Record<string, string>;
  readonly sprite: HTMLElement;
  readonly onSelect: () => void;
  readonly onCommit?: () => void;
}

/** 시각 피커 공통 썸네일 카드 버튼 생성 (클릭: 선택, 더블클릭: 즉시 적용) */
export function createVisualCard(opts: VisualCardOptions): HTMLButtonElement {
  const btn = document.createElement("button");
  btn.type = "button";
  btn.className = `event-graphic-resource-row npc-visual-card${opts.active ? " active" : ""}`;
  btn.dataset.testid = opts.testid;
  if (opts.dataset) {
    for (const [k, v] of Object.entries(opts.dataset)) btn.dataset[k] = v;
  }
  btn.title = opts.fullTitle ?? opts.label;
  btn.setAttribute("role", "option");
  btn.setAttribute("aria-selected", String(opts.active));

  const thumbBox = document.createElement("span");
  thumbBox.className = "npc-card-thumb";
  thumbBox.setAttribute("aria-hidden", "true");
  opts.sprite.classList.add("npc-card-sprite");
  thumbBox.append(opts.sprite);
  if (opts.badge) {
    const badgeEl = document.createElement("span");
    badgeEl.className = "npc-card-badge";
    badgeEl.textContent = opts.badge;
    thumbBox.append(badgeEl);
  }

  const labelEl = document.createElement("span");
  labelEl.className = "npc-card-label";
  labelEl.textContent = opts.label;

  btn.append(thumbBox, labelEl);
  btn.addEventListener("click", opts.onSelect);
  if (opts.onCommit) {
    btn.addEventListener("dblclick", () => {
      opts.onSelect();
      opts.onCommit!();
    });
  }
  return btn;
}

/** 인스펙터 메타데이터 배지 묶음 렌더링 */
export function setInspectorMeta(container: HTMLElement, pills: readonly string[]): void {
  container.replaceChildren();
  for (const text of pills) {
    if (!text) continue;
    const pill = document.createElement("span");
    pill.className = "npc-meta-pill";
    pill.textContent = text;
    container.append(pill);
  }
}

/** 이름 끝에 이미 붙은 "3×5" 같은 크기 접미사를 정리해 배지와의 중복을 없앤다. */
export function cleanDimensionSuffix(name: string): string {
  const cleaned = name.replace(/\s+\d+[×x]\d+$/u, "").trim();
  return cleaned || name;
}

const PROP_CATEGORY_CHIPS: readonly { readonly id: "all" | InteractivePropCategory; readonly label: string }[] = [
  { id: "all", label: "전체" },
  { id: "door-pass", label: "문·통로" },
  { id: "container", label: "상자·수납" },
  { id: "breakable", label: "돌·항아리" },
  { id: "gimmick", label: "장치·기믹" },
  { id: "light-fire", label: "조명·불" },
  { id: "machine", label: "기계" },
  { id: "water-env", label: "물·환경" },
];

const INITIAL_TILE_RENDER_CAP = 192;
const TILE_RENDER_STEP = 192;
const PROP_RENDER_STEP = 48;
const PREFAB_RENDER_STEP = 60;

/** 상호작용 오브젝트(문·상자·돌·항아리·장치 등 156종) 선택 패널 */
export function createInteractivePropTabPane(
  project: Project,
  initialGraphic: EventPageGraphic,
  onCommit?: () => void,
  dockedSearch = false,
): GraphicObjectTabPane {
  const allProps = allInteractiveProps(project);
  const initialProp = interactivePropFromSpriteId(initialGraphic.sprite?.id, project);
  let selectedProp: InteractivePropEntry | undefined = initialProp ?? allProps[0];
  let selectedFrame = initialProp ? interactivePropFrameIndex(initialProp, initialGraphic.pattern) : 0;
  let activeCategory: "all" | InteractivePropCategory = "all";
  let query = "";
  let propLimit = PROP_RENDER_STEP;

  const root = el("div", {
    class: "npc-object-tab-panel",
    dataset: { testid: "event-graphic-prop-panel" },
  });

  const searchInput = el("input", {
    class: "npc-object-search",
    attrs: { type: "search", placeholder: "문, 돌, 상자, 횃불, 레버 검색…", "aria-label": "오브젝트 검색" },
    dataset: { testid: "event-graphic-prop-search" },
  }) as HTMLInputElement;

  const chipRow = el("div", { class: "npc-object-chips" });
  const chipButtons: HTMLButtonElement[] = PROP_CATEGORY_CHIPS.map((chip) => {
    const btn = el("button", {
      class: `npc-object-chip${chip.id === activeCategory ? " active" : ""}`,
      text: chip.label,
      attrs: { type: "button" },
      dataset: { testid: `event-graphic-prop-cat-${chip.id}`, category: chip.id },
      on: {
        click: () => {
          activeCategory = chip.id;
          propLimit = PROP_RENDER_STEP;
          for (const b of chipButtons) b.classList.toggle("active", b.dataset.category === activeCategory);
          renderList();
        },
      },
    }) as HTMLButtonElement;
    chipRow.append(btn);
    return btn;
  });

  const catalogPane = document.createElement("div");
  catalogPane.className = "npc-tileset-catalog-pane";

  const propTitle = el("div", { class: "npc-vehicle-title", dataset: { testid: "event-graphic-prop-title" } });
  const propMeta = el("div", { class: "npc-vehicle-meta", dataset: { testid: "event-graphic-prop-meta" } });
  const inspectorHeader = el("div", { class: "npc-inspector-header", children: [propTitle, propMeta] });
  const previewStage = el("div", { class: "npc-vehicle-preview-stage" });
  const previewSprite = el("div", {
    class: "npc-card-sprite",
    dataset: { testid: "event-graphic-prop-preview" },
  });
  previewStage.append(previewSprite);
  const frameRow = el("div", { class: "npc-vehicle-dir-grid", dataset: { testid: "event-graphic-prop-frames" } });
  const idCaption = el("p", { class: "npc-inspector-id" });
  const hint = el("p", {
    class: "npc-inspector-hint",
    text: "초기 상태를 고를 수 있고, 더블클릭으로 바로 적용됩니다.",
  });
  const rightPane = el("div", {
    class: "npc-vehicle-right-pane",
    children: [inspectorHeader, previewStage, frameRow, idCaption, hint],
  });

  const body = el("div", { class: "npc-visual-picker-frame", children: [catalogPane, rightPane] });
  if (dockedSearch) {
    root.append(chipRow, body);
  } else {
    root.append(el("div", { class: "npc-object-toolbar", children: [searchInput, chipRow] }), body);
  }

  searchInput.addEventListener("input", () => {
    query = searchInput.value.trim().toLowerCase();
    propLimit = PROP_RENDER_STEP;
    renderList();
  });

  function filteredProps(): readonly InteractivePropEntry[] {
    return allProps.filter((prop) => {
      if (activeCategory !== "all" && prop.category !== activeCategory) return false;
      if (!query) return true;
      const hay = `${prop.name} ${prop.id} ${prop.category} ${(prop.roles ?? []).join(" ")} ${prop.tags.join(" ")}`.toLowerCase();
      return hay.includes(query);
    });
  }

  function renderList(): void {
    const items = filteredProps();
    catalogPane.replaceChildren();
    if (items.length === 0) {
      catalogPane.append(el("p", { class: "npc-inspector-hint", text: "조건에 맞는 오브젝트가 없습니다." }));
      renderPreview();
      return;
    }
    if (!selectedProp || !items.some((p) => p.id === selectedProp!.id)) {
      selectedProp = items[0];
      selectedFrame = 0;
    }
    const grid = el("div", {
      class: "npc-visual-grid",
      attrs: { role: "listbox", "aria-label": "오브젝트" },
      dataset: { testid: "event-graphic-prop-list" },
    });
    const slice = items.slice(0, propLimit);
    for (const prop of slice) {
      const fp = interactivePropFootprint(prop);
      const sprite = document.createElement("span");
      applyInteractivePropFrameCrop(sprite, project, prop, 0, 48, 48);
      const btn = createVisualCard({
        testid: `event-graphic-prop-${prop.id}`,
        label: prop.name,
        badge: `${fp.width}×${fp.height}`,
        active: selectedProp?.id === prop.id,
        dataset: { propId: prop.id },
        sprite,
        onSelect: () => {
          selectedProp = prop;
          selectedFrame = 0;
          for (const row of grid.querySelectorAll<HTMLButtonElement>(".event-graphic-resource-row")) {
            const active = row.dataset.propId === prop.id;
            row.classList.toggle("active", active);
            row.setAttribute("aria-selected", String(active));
          }
          renderPreview();
        },
        onCommit,
      });
      grid.append(btn);
    }
    catalogPane.append(grid);
    if (items.length > slice.length) {
      catalogPane.append(
        el("button", {
          class: "btn npc-tileset-more-btn",
          text: `더 보기 (${slice.length} / ${items.length})`,
          attrs: { type: "button" },
          on: { click: () => { propLimit += PROP_RENDER_STEP; renderList(); } },
        }),
      );
    }
    renderPreview();
  }

  function renderPreview(): void {
    if (!selectedProp) {
      propTitle.textContent = "선택된 오브젝트 없음";
      setInspectorMeta(propMeta, []);
      idCaption.textContent = "";
      frameRow.replaceChildren();
      return;
    }
    const fp = interactivePropFootprint(selectedProp);
    const id = interactivePropSpriteId(selectedProp.id);
    propTitle.textContent = selectedProp.name;
    propTitle.title = selectedProp.name;
    setInspectorMeta(propMeta, [`${fp.width}×${fp.height}칸`, `${selectedProp.frames}프레임`]);
    idCaption.textContent = id;
    idCaption.title = id;
    applyInteractivePropFrameCrop(previewSprite, project, selectedProp, selectedFrame, 200, 128);

    frameRow.replaceChildren();
    const total = Math.max(1, selectedProp.frames);
    for (let i = 0; i < total; i += 1) {
      const label = i === 0 ? "기본" : i === total - 1 && total > 1 ? `열림/끝` : `단계 ${i + 1}`;
      const btn = el("button", {
        class: `npc-vehicle-dir-btn${selectedFrame === i ? " active" : ""}`,
        text: label,
        attrs: { type: "button", "aria-pressed": String(selectedFrame === i) },
        dataset: { testid: `event-graphic-prop-frame-${i}` },
        on: {
          click: () => {
            selectedFrame = i;
            renderPreview();
          },
        },
      });
      frameRow.append(btn);
    }
  }

  renderList();

  return {
    root,
    count: allProps.length,
    searchInput,
    commit(baseGraphic) {
      if (!selectedProp) return null;
      const footprint = interactivePropFootprint(selectedProp);
      const nextGraphic: EventPageGraphic = {
        ...baseGraphic,
        sprite: { type: "bundled", id: interactivePropSpriteId(selectedProp.id) },
        pattern: selectedFrame,
        scale: 1,
        scaleMode: "auto",
      };
      delete nextGraphic.appearanceId;
      return {
        graphic: nextGraphic,
        footprint,
        passRows: interactivePropPassRows(selectedProp),
      };
    },
  };
}

/** 현재 맵 타일셋(또는 프로젝트 내 다른 타일셋)의 프리팹 오브젝트(`kit:`) 및 1×1 타일(`tile:`) 선택 탭 */
export function createTilesetObjectTabPane(
  project: Project,
  mapId: MapId,
  initialGraphic: EventPageGraphic,
  onCommit?: () => void,
): GraphicObjectTabPane {
  const tilesetList = Object.values(project.tilesets);
  const initialTile = resolveTilesetTileSprite(project, initialGraphic.sprite?.id);
  const initialKit = resolveTilesetKitSprite(project, initialGraphic.sprite?.id);
  const mapTilesetId = project.maps[mapId]?.tilesetId;

  let activeTilesetId = initialKit?.tilesetId
    ?? initialTile?.tilesetId
    ?? (mapTilesetId && project.tilesets[mapTilesetId] ? mapTilesetId : tilesetList[0]?.id ?? "");

  const currentTileset = (): TilesetDef | undefined => project.tilesets[activeTilesetId];
  const initialPrefabs = currentTileset() ? paletteCatalogFor(currentTileset()!).prefabs : [];

  let subMode: "prefab" | "tile" = initialTile
    ? "tile"
    : initialKit
      ? "prefab"
      : (initialPrefabs.length > 0 ? "prefab" : "tile");
  let selectedKitId: string | undefined = initialKit?.kitId ?? initialPrefabs[0]?.id;
  let selectedTileIndex: number = initialTile?.tileIndex ?? 0;
  let query = "";
  let tileLimit = INITIAL_TILE_RENDER_CAP;
  let prefabLimit = PREFAB_RENDER_STEP;

  const root = el("div", {
    class: "npc-object-tab-panel",
    dataset: { testid: "event-graphic-tileset-panel" },
  });

  const tsSelect = el("select", {
    class: "npc-tileset-select",
    attrs: { "aria-label": "타일셋 선택" },
    dataset: { testid: "event-graphic-tileset-select" },
    children: tilesetList.map((ts) =>
      el("option", {
        attrs: { value: ts.id },
        text: ts.id === mapTilesetId ? `${ts.name || ts.id} (현재 맵)` : (ts.name || ts.id),
      }),
    ),
  }) as HTMLSelectElement;
  tsSelect.value = activeTilesetId;

  const searchInput = el("input", {
    class: "npc-object-search",
    attrs: { type: "search", placeholder: "문, 돌, 바위, 나무, 자동차, 번호 검색…", "aria-label": "타일셋 오브젝트 검색" },
    dataset: { testid: "event-graphic-tileset-search" },
  }) as HTMLInputElement;

  const prefabModeBtn = el("button", {
    class: "npc-sub-seg-btn",
    text: "오브젝트",
    attrs: { type: "button" },
    dataset: { testid: "event-graphic-tileset-mode-prefab" },
    on: { click: () => { subMode = "prefab"; syncSubMode(); renderCatalog(); } },
  }) as HTMLButtonElement;
  const tileModeBtn = el("button", {
    class: "npc-sub-seg-btn",
    text: "1×1 타일",
    attrs: { type: "button" },
    dataset: { testid: "event-graphic-tileset-mode-tile" },
    on: { click: () => { subMode = "tile"; syncSubMode(); renderCatalog(); } },
  }) as HTMLButtonElement;
  const segWrap = el("div", { class: "npc-sub-segmented", children: [prefabModeBtn, tileModeBtn] });

  const topBar = el("div", { class: "npc-picker-topbar", children: [tsSelect, segWrap, searchInput] });

  const catalogPane = document.createElement("div");
  catalogPane.className = "npc-tileset-catalog-pane";
  catalogPane.dataset.testid = "event-graphic-tileset-catalog";

  const selTitle = el("div", { class: "npc-vehicle-title", dataset: { testid: "event-graphic-tileset-title" } });
  const selMeta = el("div", { class: "npc-vehicle-meta", dataset: { testid: "event-graphic-tileset-meta" } });
  const inspectorHeader = el("div", { class: "npc-inspector-header", children: [selTitle, selMeta] });
  const previewStage = el("div", {
    class: "npc-vehicle-preview-stage",
    dataset: { testid: "event-graphic-tileset-preview" },
  });
  const idCaption = el("p", { class: "npc-inspector-id" });
  const hint = el("p", {
    class: "npc-inspector-hint",
    text: "타일셋 오브젝트·개별 타일을 이벤트로 놓고 이동·전환할 수 있어요. 더블클릭으로 바로 적용됩니다.",
  });
  const rightPane = el("div", {
    class: "npc-vehicle-right-pane",
    children: [inspectorHeader, previewStage, idCaption, hint],
  });

  const body = el("div", { class: "npc-visual-picker-frame", children: [catalogPane, rightPane] });
  root.append(topBar, body);

  tsSelect.addEventListener("change", () => {
    activeTilesetId = tsSelect.value;
    tileLimit = INITIAL_TILE_RENDER_CAP;
    prefabLimit = PREFAB_RENDER_STEP;
    const ts = currentTileset();
    const prefabs = ts ? paletteCatalogFor(ts).prefabs : [];
    selectedKitId = prefabs[0]?.id;
    selectedTileIndex = 0;
    if (subMode === "prefab" && prefabs.length === 0) subMode = "tile";
    syncSubMode();
    renderCatalog();
  });

  searchInput.addEventListener("input", () => {
    query = searchInput.value.trim().toLowerCase();
    tileLimit = INITIAL_TILE_RENDER_CAP;
    prefabLimit = PREFAB_RENDER_STEP;
    renderCatalog();
  });

  function syncSubMode(): void {
    const ts = currentTileset();
    const prefabCount = ts ? paletteCatalogFor(ts).prefabs.length : 0;
    prefabModeBtn.textContent = `오브젝트 (${prefabCount.toLocaleString()})`;
    prefabModeBtn.classList.toggle("active", subMode === "prefab");
    tileModeBtn.classList.toggle("active", subMode === "tile");
  }

  function renderCatalog(): void {
    catalogPane.replaceChildren();
    const ts = currentTileset();
    if (!ts) {
      catalogPane.append(el("p", { class: "npc-inspector-hint", text: "선택할 타일셋이 없습니다." }));
      renderPreview();
      return;
    }
    const imgUrl = tilesetImageUrl(ts);
    if (subMode === "prefab") {
      const prefabs = paletteCatalogFor(ts).prefabs.filter((card) => {
        if (!query) return true;
        return card.searchBlob.toLowerCase().includes(query) || card.name.toLowerCase().includes(query) || card.id.toLowerCase().includes(query);
      });
      if (prefabs.length === 0) {
        catalogPane.append(
          el("p", {
            class: "npc-inspector-hint",
            text: query ? "검색과 일치하는 오브젝트가 없습니다. 「1×1 타일」도 확인해 보세요." : "이 타일셋에는 등록된 멀티타일 오브젝트가 없습니다. 「1×1 타일」에서 직접 고르세요.",
          }),
        );
        renderPreview();
        return;
      }
      if (!selectedKitId || !prefabs.some((c) => c.id === selectedKitId)) {
        selectedKitId = prefabs[0]!.id;
      }
      const grid = el("div", { class: "npc-visual-grid", attrs: { role: "listbox", "aria-label": "타일셋 오브젝트" } });
      const prefabSlice = prefabs.slice(0, prefabLimit);
      for (const card of prefabSlice) {
        const displayName = cleanDimensionSuffix(card.name);
        const thumb = renderKitMosaicElement(ts, card.kit, imgUrl, 52, 48, true);
        const btn = createVisualCard({
          testid: `event-graphic-kit-${card.id}`,
          label: displayName,
          fullTitle: `${displayName} (${card.width}×${card.height}칸)`,
          badge: `${card.width}×${card.height}`,
          active: selectedKitId === card.id,
          dataset: { kitId: card.id },
          sprite: thumb,
          onSelect: () => {
            selectedKitId = card.id;
            for (const row of grid.querySelectorAll<HTMLButtonElement>(".event-graphic-resource-row")) {
              const active = row.dataset.kitId === card.id;
              row.classList.toggle("active", active);
              row.setAttribute("aria-selected", String(active));
            }
            renderPreview();
          },
          onCommit,
        });
        grid.append(btn);
      }
      catalogPane.append(grid);
      if (prefabs.length > prefabSlice.length) {
        catalogPane.append(
          el("button", {
            class: "btn npc-tileset-more-btn",
            text: `더 보기 (${prefabSlice.length} / ${prefabs.length})`,
            attrs: { type: "button" },
            on: { click: () => { prefabLimit += PREFAB_RENDER_STEP; renderCatalog(); } },
          }),
        );
      }
      renderPreview();
      return;
    }

    // 개별 1×1 타일 모드
    const total = Math.max(0, ts.count || 0);
    const matching: number[] = [];
    const numericQuery = /^\d+$/u.test(query) ? Number(query) : null;
    for (let i = 0; i < total; i += 1) {
      if (!query) {
        matching.push(i);
      } else if (numericQuery !== null && String(i).includes(query)) {
        matching.push(i);
      } else {
        const label = tileShortLabel(ts, i).toLowerCase();
        if (label.includes(query)) matching.push(i);
      }
    }
    if (matching.length === 0) {
      catalogPane.append(el("p", { class: "npc-inspector-hint", text: "조건에 맞는 타일이 없습니다." }));
      renderPreview();
      return;
    }
    if (!matching.includes(selectedTileIndex)) {
      selectedTileIndex = matching[0]!;
    }
    const grid = el("div", { class: "npc-tileset-tile-grid", dataset: { testid: "event-graphic-tile-grid" } });
    const slice = matching.slice(0, tileLimit);
    for (const tileIdx of slice) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `npc-tileset-tile-cell${selectedTileIndex === tileIdx ? " active" : ""}`;
      btn.dataset.testid = `event-graphic-tile-${tileIdx}`;
      btn.dataset.tileIndex = String(tileIdx);
      btn.title = `#${tileIdx} ${tileShortLabel(ts, tileIdx)}`.trim();
      btn.setAttribute("aria-label", btn.title);
      btn.style.cssText = `${tilesetTileBackgroundStyle(ts, tileIdx, 30, imgUrl)};image-rendering:pixelated;background-repeat:no-repeat;`;
      const selectTile = () => {
        selectedTileIndex = tileIdx;
        for (const cell of grid.querySelectorAll<HTMLButtonElement>(".npc-tileset-tile-cell")) {
          cell.classList.toggle("active", cell.dataset.tileIndex === String(tileIdx));
        }
        renderPreview();
      };
      btn.addEventListener("click", selectTile);
      if (onCommit) {
        btn.addEventListener("dblclick", () => {
          selectTile();
          onCommit();
        });
      }
      grid.append(btn);
    }
    catalogPane.append(grid);
    if (matching.length > slice.length) {
      const moreBtn = el("button", {
        class: "btn npc-tileset-more-btn",
        text: `더 보기 (${slice.length} / ${matching.length})`,
        attrs: { type: "button" },
        on: {
          click: () => {
            tileLimit += TILE_RENDER_STEP;
            renderCatalog();
          },
        },
      });
      catalogPane.append(moreBtn);
    }
    renderPreview();
  }

  function renderPreview(): void {
    previewStage.replaceChildren();
    const ts = currentTileset();
    if (!ts) {
      selTitle.textContent = "선택된 항목 없음";
      setInspectorMeta(selMeta, []);
      idCaption.textContent = "";
      return;
    }
    const imgUrl = tilesetImageUrl(ts);
    if (subMode === "prefab") {
      const card: PrefabCard | undefined = paletteCatalogFor(ts).prefabs.find((c) => c.id === selectedKitId);
      if (!card) {
        selTitle.textContent = "선택된 오브젝트 없음";
        setInspectorMeta(selMeta, []);
        idCaption.textContent = "";
        return;
      }
      const displayName = cleanDimensionSuffix(card.name);
      const id = tilesetKitSpriteId(ts.id, card.id);
      selTitle.textContent = displayName;
      selTitle.title = displayName;
      setInspectorMeta(selMeta, [`${card.width}×${card.height}칸`, ts.name || ts.id]);
      idCaption.textContent = id;
      idCaption.title = id;
      previewStage.append(renderKitMosaicElement(ts, card.kit, imgUrl, 204, 132, false));
      return;
    }
    const label = tileShortLabel(ts, selectedTileIndex);
    const id = tilesetTileSpriteId(ts.id, selectedTileIndex);
    selTitle.textContent = label || `타일 #${selectedTileIndex}`;
    selTitle.title = selTitle.textContent;
    setInspectorMeta(selMeta, ["1×1칸", `타일 #${selectedTileIndex}`]);
    idCaption.textContent = id;
    idCaption.title = id;
    const cell = document.createElement("div");
    cell.className = "npc-card-sprite";
    cell.style.cssText = `width:80px;height:80px;${tilesetTileBackgroundStyle(ts, selectedTileIndex, 80, imgUrl)};image-rendering:pixelated;background-repeat:no-repeat;`;
    previewStage.append(cell);
  }

  syncSubMode();
  renderCatalog();

  return {
    root,
    count: initialPrefabs.length,
    commit(baseGraphic) {
      const ts = currentTileset();
      if (!ts) return null;
      if (subMode === "prefab") {
        const kit = (ts.structureKits ?? []).find((k): k is SectionStructureKitDef => k.kind === "section" && k.id === selectedKitId);
        if (!kit) return null;
        const footprint = tilesetKitFootprint(kit);
        const nextGraphic: EventPageGraphic = {
          ...baseGraphic,
          sprite: { type: "bundled", id: tilesetKitSpriteId(ts.id, kit.id) },
          scale: 1,
          scaleMode: "auto",
        };
        delete nextGraphic.appearanceId;
        delete nextGraphic.pattern;
        return { graphic: nextGraphic, footprint, passRows: tilesetKitPassRows(kit) };
      }
      const nextGraphic: EventPageGraphic = {
        ...baseGraphic,
        sprite: { type: "bundled", id: tilesetTileSpriteId(ts.id, selectedTileIndex) },
        scale: 1,
        scaleMode: "auto",
      };
      delete nextGraphic.appearanceId;
      delete nextGraphic.pattern;
      return { graphic: nextGraphic, footprint: { width: 1, height: 1 }, passRows: 1 };
    },
  };
}

function applyInteractivePropFrameCrop(
  target: HTMLElement,
  project: Project,
  prop: InteractivePropEntry,
  frameIndex: number,
  maxWidth: number,
  maxHeight: number,
): void {
  const clamped = Math.max(0, Math.min(Math.max(0, prop.frames - 1), frameIndex));
  const rawScale = Math.min(maxWidth / prop.frameWidth, maxHeight / prop.frameHeight);
  const scale = rawScale >= 1 ? Math.min(3, Math.floor(rawScale * 2) / 2) : rawScale;
  target.style.width = `${Math.max(1, Math.round(prop.frameWidth * scale))}px`;
  target.style.height = `${Math.max(1, Math.round(prop.frameHeight * scale))}px`;
  target.style.backgroundImage = `url("${interactivePropStripUrl(prop, project)}")`;
  target.style.backgroundRepeat = "no-repeat";
  target.style.backgroundSize = `${Math.round(prop.frameWidth * prop.frames * scale)}px ${Math.round(prop.frameHeight * scale)}px`;
  target.style.backgroundPosition = `-${Math.round(clamped * prop.frameWidth * scale)}px 0px`;
  target.style.imageRendering = "pixelated";
}

/** 타일셋 구조 킷(멀티타일 오브젝트)을 DOM 타일 격자로 미리보기 렌더링한다. */
export function renderKitMosaicElement(
  tileset: TilesetDef,
  kit: SectionStructureKitDef,
  imageUrl: string,
  maxWidth: number,
  maxHeight: number,
  compact: boolean,
): HTMLElement {
  const tileCount = Math.max(1, tileset.count || 0);
  if (compact) {
    const thumb = prefabThumbTiles(kit, tileCount);
    const cols = Math.max(1, thumb.columns);
    const rows = Math.max(1, Math.ceil(thumb.tiles.length / cols));
    const cellPx = Math.max(6, Math.floor(Math.min(maxWidth / cols, maxHeight / rows)));
    const box = document.createElement("span");
    box.style.display = "inline-grid";
    box.style.gridTemplateColumns = `repeat(${cols}, ${cellPx}px)`;
    box.style.gridAutoRows = `${cellPx}px`;
    box.style.width = `${cols * cellPx}px`;
    box.style.height = `${rows * cellPx}px`;
    for (const tileIdx of thumb.tiles) {
      const cell = document.createElement("span");
      cell.style.width = `${cellPx}px`;
      cell.style.height = `${cellPx}px`;
      if (tileIdx >= 0 && tileIdx < tileCount) {
        cell.style.cssText += `;${tilesetTileBackgroundStyle(tileset, tileIdx, cellPx, imageUrl)};image-rendering:pixelated;background-repeat:no-repeat;`;
      }
      box.append(cell);
    }
    return box;
  }

  const cols = Math.max(1, kit.width || kit.rows[0]?.tiles.length || 1);
  const rows = Math.max(1, kit.height || kit.rows.length || 1);
  const cellPx = Math.max(8, Math.min(32, Math.floor(Math.min(maxWidth / cols, maxHeight / rows))));
  const grid = document.createElement("div");
  grid.style.display = "grid";
  grid.style.gridTemplateColumns = `repeat(${cols}, ${cellPx}px)`;
  grid.style.gridAutoRows = `${cellPx}px`;
  grid.style.width = `${cols * cellPx}px`;
  grid.style.height = `${rows * cellPx}px`;
  for (let y = 0; y < rows; y += 1) {
    const rowDef = kit.rows[y];
    for (let x = 0; x < cols; x += 1) {
      const cell = document.createElement("div");
      cell.style.position = "relative";
      cell.style.width = `${cellPx}px`;
      cell.style.height = `${cellPx}px`;
      const lower = rowDef?.tiles[x];
      const upper = rowDef?.upperTiles?.[x];
      if (typeof lower === "number" && lower >= 0 && lower < tileCount) {
        const layer = document.createElement("div");
        layer.style.cssText = `position:absolute;inset:0;${tilesetTileBackgroundStyle(tileset, lower, cellPx, imageUrl)};image-rendering:pixelated;background-repeat:no-repeat;`;
        cell.append(layer);
      }
      if (typeof upper === "number" && upper >= 0 && upper < tileCount) {
        const layer = document.createElement("div");
        layer.style.cssText = `position:absolute;inset:0;${tilesetTileBackgroundStyle(tileset, upper, cellPx, imageUrl)};image-rendering:pixelated;background-repeat:no-repeat;`;
        cell.append(layer);
      }
      grid.append(cell);
    }
  }
  return grid;
}
