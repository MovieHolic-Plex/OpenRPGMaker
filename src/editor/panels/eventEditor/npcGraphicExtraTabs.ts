// editor/panels/eventEditor/npcGraphicExtraTabs.ts
// 이벤트 그래픽 피커의 필드용 확장 서브 패널(인벤토리 UI 아이콘 · 인배틀 몬스터 제외):
// - 버들항 기본 기물 1,797종 (`tex_beodeul_object_*`)
// - 농사 작물 8종 (`FARMING_CROP_SPRITE_ASSETS`)
// - 내 업로드 스프라이트 (`uploaded[kind="sprite"]`)
import { el } from "@/util/dom";
import {
  BEODEUL_PLACEABLE_OBJECTS,
  beodeulObjectFootprint,
  beodeulObjectGroup,
  beodeulObjectImageUrl,
  beodeulObjectPassRows,
  beodeulObjectTextureKey,
  beodeulPlaceableObjectForTexture,
  type BeodeulPlaceableObject,
} from "@/assets/beodeulPlaceableObjects";
import { FARMING_CROP_SPRITE_ASSETS, type FarmingCropSpriteAsset } from "@/assets/farmingSprites";
import { uploadedAssetUrl } from "@/project/persistence/assetAccessors";
import { uploadedSpriteFrame, uploadedSpriteGeometry } from "@/project/uploadedSpriteGeometry";
import type { EventPageGraphic, Project, UploadedAsset } from "@/project/types";
import {
  cleanDimensionSuffix,
  createVisualCard,
  setInspectorMeta,
  type GraphicObjectTabPane,
  type ObjectTabCommitResult,
} from "./npcGraphicObjectTabs";

const BEODEUL_PAGE_SIZE = 72;

const BEODEUL_CATEGORY_CHIPS: readonly { readonly id: "all" | BeodeulPlaceableObject["category"]; readonly label: string }[] = [
  { id: "all", label: "전체" },
  { id: "prop", label: "소품" },
  { id: "indoor", label: "실내" },
  { id: "nature", label: "자연" },
  { id: "structure", label: "구조물" },
];

/** 버들항 기본 기물 1,797종(`tex_beodeul_object_*`) 선택 서브 패널 */
export function createBeodeulObjectSubPane(
  initialGraphic: EventPageGraphic,
  onCommit?: () => void,
  dockedSearch = false,
): GraphicObjectTabPane {
  const initialObj = initialGraphic.sprite?.id ? beodeulPlaceableObjectForTexture(initialGraphic.sprite.id) : undefined;
  let selected: BeodeulPlaceableObject | undefined = initialObj ?? BEODEUL_PLACEABLE_OBJECTS[0];
  let activeCategory: "all" | BeodeulPlaceableObject["category"] = "all";
  let query = "";
  let limit = BEODEUL_PAGE_SIZE;

  const root = el("div", {
    class: "npc-object-tab-panel",
    dataset: { testid: "event-graphic-beodeul-panel" },
  });

  const searchInput = el("input", {
    class: "npc-object-search",
    attrs: { type: "search", placeholder: "모루, 책상, 간판, 나무, 바위, 울타리 검색…", "aria-label": "버들항 기물 검색" },
    dataset: { testid: "event-graphic-beodeul-search" },
  }) as HTMLInputElement;

  const chipRow = el("div", { class: "npc-object-chips" });
  const chipButtons: HTMLButtonElement[] = BEODEUL_CATEGORY_CHIPS.map((chip) => {
    const btn = el("button", {
      class: `npc-object-chip${chip.id === activeCategory ? " active" : ""}`,
      text: chip.label,
      attrs: { type: "button" },
      dataset: { testid: `event-graphic-beodeul-cat-${chip.id}`, category: chip.id },
      on: {
        click: () => {
          activeCategory = chip.id;
          limit = BEODEUL_PAGE_SIZE;
          for (const b of chipButtons) b.classList.toggle("active", b.dataset.category === activeCategory);
          renderList();
        },
      },
    }) as HTMLButtonElement;
    chipRow.append(btn);
    return btn;
  });

  const listWrap = document.createElement("div");
  listWrap.className = "npc-tileset-catalog-pane";

  const titleEl = el("div", { class: "npc-vehicle-title", dataset: { testid: "event-graphic-beodeul-title" } });
  const metaEl = el("div", { class: "npc-vehicle-meta", dataset: { testid: "event-graphic-beodeul-meta" } });
  const inspectorHeader = el("div", { class: "npc-inspector-header", children: [titleEl, metaEl] });
  const previewStage = el("div", { class: "npc-vehicle-preview-stage" });
  const previewImg = el("div", {
    class: "npc-card-sprite",
    dataset: { testid: "event-graphic-beodeul-preview" },
  });
  previewStage.append(previewImg);
  const idCaption = el("p", { class: "npc-inspector-id" });
  const hint = el("p", {
    class: "npc-inspector-hint",
    text: "16px 격자 기물입니다. 크기에 맞춰 발자국·통행이 자동 적용되며 더블클릭으로 바로 적용됩니다.",
  });
  const rightPane = el("div", {
    class: "npc-vehicle-right-pane",
    children: [inspectorHeader, previewStage, idCaption, hint],
  });

  const body = el("div", { class: "npc-visual-picker-frame", children: [listWrap, rightPane] });
  if (dockedSearch) {
    root.append(chipRow, body);
  } else {
    root.append(el("div", { class: "npc-object-toolbar", children: [searchInput, chipRow] }), body);
  }

  searchInput.addEventListener("input", () => {
    query = searchInput.value.trim().toLowerCase();
    limit = BEODEUL_PAGE_SIZE;
    renderList();
  });

  function filtered(): readonly BeodeulPlaceableObject[] {
    return BEODEUL_PLACEABLE_OBJECTS.filter((obj) => {
      if (activeCategory !== "all" && obj.category !== activeCategory) return false;
      if (!query) return true;
      const groupLabel = beodeulObjectGroup(obj.group)?.labelKo ?? "";
      const hay = `${obj.nameKo} ${obj.id} ${groupLabel} ${obj.tags.join(" ")}`.toLowerCase();
      return hay.includes(query);
    });
  }

  function renderList(): void {
    const items = filtered();
    listWrap.replaceChildren();
    if (items.length === 0) {
      listWrap.append(el("p", { class: "npc-inspector-hint", text: "조건에 맞는 기물이 없습니다." }));
      renderPreview();
      return;
    }
    if (!selected || !items.some((o) => o.id === selected!.id)) {
      selected = items[0];
    }
    const grid = el("div", {
      class: "npc-visual-grid",
      attrs: { role: "listbox", "aria-label": "버들항 기물" },
      dataset: { testid: "event-graphic-beodeul-list" },
    });
    const slice = items.slice(0, limit);
    for (const obj of slice) {
      const displayName = cleanDimensionSuffix(obj.nameKo);
      const sprite = document.createElement("span");
      applySimpleImageBox(sprite, beodeulObjectImageUrl(obj), obj.widthPx, obj.heightPx, 52, 48);
      const btn = createVisualCard({
        testid: `event-graphic-beodeul-${obj.id}`,
        label: displayName,
        fullTitle: `${displayName} (${obj.widthTiles}×${obj.heightTiles}칸)`,
        badge: `${obj.widthTiles}×${obj.heightTiles}`,
        active: selected?.id === obj.id,
        dataset: { objectId: obj.id },
        sprite,
        onSelect: () => {
          selected = obj;
          for (const row of grid.querySelectorAll<HTMLButtonElement>(".event-graphic-resource-row")) {
            const active = row.dataset.objectId === obj.id;
            row.classList.toggle("active", active);
            row.setAttribute("aria-selected", String(active));
          }
          renderPreview();
        },
        onCommit,
      });
      grid.append(btn);
    }
    listWrap.append(grid);
    if (items.length > slice.length) {
      listWrap.append(
        el("button", {
          class: "btn npc-tileset-more-btn",
          text: `더 보기 (${slice.length} / ${items.length.toLocaleString()})`,
          attrs: { type: "button" },
          on: { click: () => { limit += BEODEUL_PAGE_SIZE; renderList(); } },
        }),
      );
    }
    renderPreview();
  }

  function renderPreview(): void {
    if (!selected) {
      titleEl.textContent = "선택된 기물 없음";
      setInspectorMeta(metaEl, []);
      idCaption.textContent = "";
      return;
    }
    const key = beodeulObjectTextureKey(selected.id);
    const groupLabel = beodeulObjectGroup(selected.group)?.labelKo;
    const displayName = cleanDimensionSuffix(selected.nameKo);
    titleEl.textContent = displayName;
    titleEl.title = displayName;
    setInspectorMeta(metaEl, [
      `${selected.widthTiles}×${selected.heightTiles}칸`,
      groupLabel ?? "",
    ]);
    idCaption.textContent = key;
    idCaption.title = key;
    applySimpleImageBox(previewImg, beodeulObjectImageUrl(selected), selected.widthPx, selected.heightPx, 200, 132);
  }

  renderList();

  return {
    root,
    count: BEODEUL_PLACEABLE_OBJECTS.length,
    searchInput,
    commit(baseGraphic): ObjectTabCommitResult | null {
      if (!selected) return null;
      const footprint = beodeulObjectFootprint(selected);
      const nextGraphic: EventPageGraphic = {
        ...baseGraphic,
        sprite: { type: "bundled", id: beodeulObjectTextureKey(selected.id) },
        scale: 1,
        scaleMode: "auto",
      };
      delete nextGraphic.appearanceId;
      delete nextGraphic.pattern;
      return {
        graphic: nextGraphic,
        footprint,
        passRows: beodeulObjectPassRows(selected),
      };
    },
  };
}

/** 농사 작물(8종) 선택 서브 패널 */
export function createFarmingCropSubPane(
  initialGraphic: EventPageGraphic,
  onCommit?: () => void,
  dockedSearch = false,
): GraphicObjectTabPane {
  const initialId = initialGraphic.sprite?.id;
  const initialCrop = initialId ? FARMING_CROP_SPRITE_ASSETS.find((a) => a.id === initialId) : undefined;
  let selectedCrop: FarmingCropSpriteAsset | undefined = initialCrop ?? FARMING_CROP_SPRITE_ASSETS[0];
  let selectedCropFrame = initialCrop ? clampFrame(initialGraphic.pattern, initialCrop.frameCount) : 0;
  let query = "";

  const root = el("div", {
    class: "npc-object-tab-panel",
    dataset: { testid: "event-graphic-crop-panel" },
  });

  const searchInput = el("input", {
    class: "npc-object-search",
    attrs: { type: "search", placeholder: "옥수수, 감자, 토마토, 밀, 당근 검색…", "aria-label": "작물 검색" },
    dataset: { testid: "event-graphic-crop-search" },
  }) as HTMLInputElement;

  const listWrap = document.createElement("div");
  listWrap.className = "npc-tileset-catalog-pane";

  const titleEl = el("div", { class: "npc-vehicle-title", dataset: { testid: "event-graphic-crop-title" } });
  const metaEl = el("div", { class: "npc-vehicle-meta", dataset: { testid: "event-graphic-crop-meta" } });
  const inspectorHeader = el("div", { class: "npc-inspector-header", children: [titleEl, metaEl] });
  const previewStage = el("div", { class: "npc-vehicle-preview-stage" });
  const previewSprite = el("div", {
    class: "npc-card-sprite",
    dataset: { testid: "event-graphic-crop-preview" },
  });
  previewStage.append(previewSprite);
  const frameRow = el("div", { class: "npc-vehicle-dir-grid", dataset: { testid: "event-graphic-crop-frames" } });
  const idCaption = el("p", { class: "npc-inspector-id" });
  const hint = el("p", {
    class: "npc-inspector-hint",
    text: "밭 위에 배치하는 성장 단계별 작물 스프라이트입니다. 더블클릭으로 바로 적용됩니다.",
  });
  const rightPane = el("div", {
    class: "npc-vehicle-right-pane",
    children: [inspectorHeader, previewStage, frameRow, idCaption, hint],
  });

  const body = el("div", { class: "npc-visual-picker-frame", children: [listWrap, rightPane] });
  if (dockedSearch) {
    root.append(body);
  } else {
    root.append(el("div", { class: "npc-object-toolbar", children: [searchInput] }), body);
  }

  searchInput.addEventListener("input", () => {
    query = searchInput.value.trim().toLowerCase();
    renderCatalog();
  });

  function renderCatalog(): void {
    listWrap.replaceChildren();
    const items = FARMING_CROP_SPRITE_ASSETS.filter((asset) => !query || `${asset.name} ${asset.id}`.toLowerCase().includes(query));
    if (items.length === 0) {
      listWrap.append(el("p", { class: "npc-inspector-hint", text: "조건에 맞는 작물이 없습니다." }));
      renderPreview();
      return;
    }
    if (!selectedCrop || !items.some((a) => a.id === selectedCrop!.id)) {
      selectedCrop = items[0];
      selectedCropFrame = 0;
    }
    const grid = el("div", {
      class: "npc-visual-grid",
      attrs: { role: "listbox", "aria-label": "농사 작물" },
      dataset: { testid: "event-graphic-crop-list" },
    });
    for (const crop of items) {
      const sprite = document.createElement("span");
      applyStripFrameBox(sprite, `/${crop.path}`, crop.frameWidth, crop.frameHeight, crop.frameCount, crop.frameCount - 1, 48, 48);
      const btn = createVisualCard({
        testid: `event-graphic-crop-${crop.id}`,
        label: crop.name,
        badge: `${crop.frameCount}단계`,
        active: selectedCrop?.id === crop.id,
        dataset: { cropId: crop.id },
        sprite,
        onSelect: () => {
          selectedCrop = crop;
          selectedCropFrame = 0;
          for (const row of grid.querySelectorAll<HTMLButtonElement>(".event-graphic-resource-row")) {
            const active = row.dataset.cropId === crop.id;
            row.classList.toggle("active", active);
            row.setAttribute("aria-selected", String(active));
          }
          renderPreview();
        },
        onCommit,
      });
      grid.append(btn);
    }
    listWrap.append(grid);
    renderPreview();
  }

  function renderPreview(): void {
    frameRow.replaceChildren();
    if (!selectedCrop) {
      titleEl.textContent = "선택된 작물 없음";
      setInspectorMeta(metaEl, []);
      idCaption.textContent = "";
      return;
    }
    titleEl.textContent = selectedCrop.name;
    titleEl.title = selectedCrop.name;
    setInspectorMeta(metaEl, ["1×1칸", `${selectedCrop.frameCount}단계 성장`]);
    idCaption.textContent = selectedCrop.id;
    idCaption.title = selectedCrop.id;
    applyStripFrameBox(previewSprite, `/${selectedCrop.path}`, selectedCrop.frameWidth, selectedCrop.frameHeight, selectedCrop.frameCount, selectedCropFrame, 96, 96);
    for (let i = 0; i < selectedCrop.frameCount; i += 1) {
      const label = i === 0 ? "새싹" : i === selectedCrop.frameCount - 1 ? "수확" : `${i + 1}단계`;
      frameRow.append(
        el("button", {
          class: `npc-vehicle-dir-btn${selectedCropFrame === i ? " active" : ""}`,
          text: label,
          attrs: { type: "button", "aria-pressed": String(selectedCropFrame === i) },
          dataset: { testid: `event-graphic-crop-frame-${i}` },
          on: { click: () => { selectedCropFrame = i; renderPreview(); } },
        }),
      );
    }
  }

  renderCatalog();

  return {
    root,
    count: FARMING_CROP_SPRITE_ASSETS.length,
    searchInput,
    commit(baseGraphic): ObjectTabCommitResult | null {
      if (!selectedCrop) return null;
      const nextGraphic: EventPageGraphic = {
        ...baseGraphic,
        sprite: { type: "bundled", id: selectedCrop.id },
        pattern: selectedCropFrame,
        scale: 1,
        scaleMode: "auto",
      };
      delete nextGraphic.appearanceId;
      return { graphic: nextGraphic, footprint: { width: 1, height: 1 }, passRows: 1 };
    },
  };
}

/** 내 업로드 스프라이트(`uploaded[kind="sprite"]`) 선택 서브 패널 */
export function createUploadedSpriteSubPane(
  project: Project,
  initialGraphic: EventPageGraphic,
  onCommit?: () => void,
  dockedSearch = false,
): GraphicObjectTabPane {
  const initialId = initialGraphic.sprite?.id;
  const uploadedSprites = Object.values(project.assets.uploaded).filter((a) => a.kind === "sprite");
  const initialUpload = initialId ? uploadedSprites.find((a) => a.id === initialId) : undefined;
  let selectedUpload: UploadedAsset | undefined = initialUpload ?? uploadedSprites[0];
  let selectedUploadFrame = initialUpload ? Math.max(0, Math.trunc(initialGraphic.pattern ?? 0)) : 0;
  let query = "";

  const root = el("div", {
    class: "npc-object-tab-panel",
    dataset: { testid: "event-graphic-upload-panel" },
  });

  const searchInput = el("input", {
    class: "npc-object-search",
    attrs: { type: "search", placeholder: "업로드한 스프라이트 이름 검색…", "aria-label": "내 스프라이트 검색" },
    dataset: { testid: "event-graphic-upload-search" },
  }) as HTMLInputElement;

  const listWrap = document.createElement("div");
  listWrap.className = "npc-tileset-catalog-pane";

  const titleEl = el("div", { class: "npc-vehicle-title", dataset: { testid: "event-graphic-upload-title" } });
  const metaEl = el("div", { class: "npc-vehicle-meta", dataset: { testid: "event-graphic-upload-meta" } });
  const inspectorHeader = el("div", { class: "npc-inspector-header", children: [titleEl, metaEl] });
  const previewStage = el("div", { class: "npc-vehicle-preview-stage" });
  const previewSprite = el("div", {
    class: "npc-card-sprite",
    dataset: { testid: "event-graphic-upload-preview" },
  });
  previewStage.append(previewSprite);
  const frameRow = el("div", { class: "npc-vehicle-dir-grid", dataset: { testid: "event-graphic-upload-frames" } });
  const idCaption = el("p", { class: "npc-inspector-id" });
  const hint = el("p", {
    class: "npc-inspector-hint",
    text: "자료 보관함에 올린 커스텀 필드 스프라이트입니다. 더블클릭으로 바로 적용됩니다.",
  });
  const rightPane = el("div", {
    class: "npc-vehicle-right-pane",
    children: [inspectorHeader, previewStage, frameRow, idCaption, hint],
  });

  const body = el("div", { class: "npc-visual-picker-frame", children: [listWrap, rightPane] });
  if (dockedSearch) {
    root.append(body);
  } else {
    root.append(el("div", { class: "npc-object-toolbar", children: [searchInput] }), body);
  }

  searchInput.addEventListener("input", () => {
    query = searchInput.value.trim().toLowerCase();
    renderCatalog();
  });

  function renderCatalog(): void {
    listWrap.replaceChildren();
    const items = uploadedSprites.filter((asset) => !query || `${asset.name} ${asset.id}`.toLowerCase().includes(query));
    if (items.length === 0) {
      listWrap.append(el("p", { class: "npc-inspector-hint", text: "업로드된 스프라이트가 없습니다. 자료 보관함에서 스프라이트를 올리면 여기에 표시됩니다." }));
      renderPreview();
      return;
    }
    if (!selectedUpload || !items.some((a) => a.id === selectedUpload!.id)) {
      selectedUpload = items[0];
      selectedUploadFrame = 0;
    }
    const grid = el("div", {
      class: "npc-visual-grid",
      attrs: { role: "listbox", "aria-label": "내 스프라이트" },
      dataset: { testid: "event-graphic-upload-sprite-list" },
    });
    for (const asset of items) {
      const sprite = document.createElement("span");
      applyUploadedSpritePreview(sprite, asset, 0, 48, 48);
      const btn = createVisualCard({
        testid: `event-graphic-upload-sprite-${asset.id}`,
        label: asset.name,
        active: selectedUpload?.id === asset.id,
        dataset: { uploadId: asset.id },
        sprite,
        onSelect: () => {
          selectedUpload = asset;
          selectedUploadFrame = 0;
          for (const row of grid.querySelectorAll<HTMLButtonElement>(".event-graphic-resource-row")) {
            const active = row.dataset.uploadId === asset.id;
            row.classList.toggle("active", active);
            row.setAttribute("aria-selected", String(active));
          }
          renderPreview();
        },
        onCommit,
      });
      grid.append(btn);
    }
    listWrap.append(grid);
    renderPreview();
  }

  function renderPreview(): void {
    frameRow.replaceChildren();
    if (!selectedUpload) {
      titleEl.textContent = "업로드된 스프라이트 없음";
      setInspectorMeta(metaEl, []);
      idCaption.textContent = "";
      return;
    }
    const sheet = uploadedSpriteGeometry(selectedUpload);
    const totalFrames = Math.max(1, sheet?.frames ?? 1);
    selectedUploadFrame = Math.min(selectedUploadFrame, totalFrames - 1);
    titleEl.textContent = selectedUpload.name;
    titleEl.title = selectedUpload.name;
    setInspectorMeta(metaEl, [`${totalFrames}프레임`, "업로드"]);
    idCaption.textContent = selectedUpload.id;
    idCaption.title = selectedUpload.id;
    applyUploadedSpritePreview(previewSprite, selectedUpload, selectedUploadFrame, 160, 112);
    if (totalFrames > 1) {
      for (let i = 0; i < Math.min(totalFrames, 12); i += 1) {
        frameRow.append(
          el("button", {
            class: `npc-vehicle-dir-btn${selectedUploadFrame === i ? " active" : ""}`,
            text: `#${i + 1}`,
            attrs: { type: "button", "aria-pressed": String(selectedUploadFrame === i) },
            dataset: { testid: `event-graphic-upload-frame-${i}` },
            on: { click: () => { selectedUploadFrame = i; renderPreview(); } },
          }),
        );
      }
    }
  }

  renderCatalog();

  return {
    root,
    count: uploadedSprites.length,
    searchInput,
    commit(baseGraphic): ObjectTabCommitResult | null {
      if (!selectedUpload) return null;
      const nextGraphic: EventPageGraphic = {
        ...baseGraphic,
        sprite: { type: "uploaded", id: selectedUpload.id },
        pattern: selectedUploadFrame,
      };
      delete nextGraphic.appearanceId;
      return { graphic: nextGraphic, footprint: { width: 1, height: 1 }, passRows: 1 };
    },
  };
}

function clampFrame(pattern: number | undefined, count: number): number {
  const n = typeof pattern === "number" ? Math.trunc(pattern) : 0;
  return Math.max(0, Math.min(Math.max(0, count - 1), n));
}

function applySimpleImageBox(
  target: HTMLElement,
  url: string,
  width: number,
  height: number,
  maxWidth: number,
  maxHeight: number,
): void {
  const safeW = Math.max(1, width);
  const safeH = Math.max(1, height);
  const rawScale = Math.min(maxWidth / safeW, maxHeight / safeH);
  const scale = rawScale >= 1 ? Math.min(4, Math.floor(rawScale * 2) / 2) : rawScale;
  target.style.width = `${Math.max(1, Math.round(safeW * scale))}px`;
  target.style.height = `${Math.max(1, Math.round(safeH * scale))}px`;
  target.style.backgroundImage = `url("${url}")`;
  target.style.backgroundRepeat = "no-repeat";
  target.style.backgroundSize = "100% 100%";
  target.style.backgroundPosition = "center";
  target.style.imageRendering = "pixelated";
}

function applyContainedImageBox(target: HTMLElement, url: string, width: number, height: number): void {
  target.style.width = `${width}px`;
  target.style.height = `${height}px`;
  target.style.backgroundImage = `url("${url}")`;
  target.style.backgroundRepeat = "no-repeat";
  target.style.backgroundSize = "contain";
  target.style.backgroundPosition = "center";
  target.style.imageRendering = "pixelated";
}

function applyStripFrameBox(
  target: HTMLElement,
  url: string,
  frameW: number,
  frameH: number,
  frameCount: number,
  frameIndex: number,
  maxWidth: number,
  maxHeight: number,
): void {
  const clamped = clampFrame(frameIndex, frameCount);
  const rawScale = Math.min(maxWidth / frameW, maxHeight / frameH);
  const scale = rawScale >= 1 ? Math.min(4, Math.floor(rawScale * 2) / 2) : rawScale;
  target.style.width = `${Math.max(1, Math.round(frameW * scale))}px`;
  target.style.height = `${Math.max(1, Math.round(frameH * scale))}px`;
  target.style.backgroundImage = `url("${url}")`;
  target.style.backgroundRepeat = "no-repeat";
  target.style.backgroundSize = `${Math.round(frameW * frameCount * scale)}px ${Math.round(frameH * scale)}px`;
  target.style.backgroundPosition = `-${Math.round(clamped * frameW * scale)}px 0px`;
  target.style.imageRendering = "pixelated";
}

function applyUploadedSpritePreview(
  target: HTMLElement,
  asset: UploadedAsset,
  frameIndex: number,
  maxWidth: number,
  maxHeight: number,
): void {
  const url = uploadedAssetUrl(asset);
  const sheet = uploadedSpriteGeometry(asset);
  const frame = uploadedSpriteFrame(asset, frameIndex);
  if (!url) return;
  if (!sheet || !frame) {
    applyContainedImageBox(target, url, maxWidth, maxHeight);
    return;
  }
  const rawScale = Math.min(maxWidth / frame.width, maxHeight / frame.height);
  const scale = rawScale >= 1 ? Math.min(3, Math.floor(rawScale * 2) / 2) : rawScale;
  target.style.width = `${Math.max(1, Math.round(frame.width * scale))}px`;
  target.style.height = `${Math.max(1, Math.round(frame.height * scale))}px`;
  target.style.backgroundImage = `url("${url}")`;
  target.style.backgroundRepeat = "no-repeat";
  target.style.backgroundSize = `${Math.round(sheet.width * scale)}px ${Math.round(sheet.height * scale)}px`;
  target.style.backgroundPosition = `-${Math.round(frame.x * scale)}px -${Math.round(frame.y * scale)}px`;
  target.style.imageRendering = "pixelated";
}
