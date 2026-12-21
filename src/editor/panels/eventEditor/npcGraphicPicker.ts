import { projectCharsetAssets, type CharsetPickerAsset } from "@/assets/charsetCatalog";
import { applyCharsetFrameCrop, charsetFrameCropPosition, type CharsetCellDimensions } from "@/assets/charsetFrameCrop";
import { findCharsetSemantic, upsertCharsetLabelOverride } from "@/assets/charsetSemantics";
import { findGiantBossCharsetAsset, findGiantBossCharsetSemantic, giantBossOccupiedSlots } from "@/assets/giantBossCharsets";
import { findGiantAirshipCharsetAsset, findGiantAirshipCharsetSemantic, giantAirshipOccupiedSlots } from "@/assets/giantAirshipCharsets";
import { fantasyRealmsOccupiedSlots } from "@/assets/fantasyRealmsCharsets";
import { oprnMonsterOccupiedSlots } from "@/assets/oprnMonsterCharsets";
import {
  CHARSET_CHARACTER_COUNT,
  CHARSET_FRAME_HEIGHT,
  CHARSET_FRAME_WIDTH,
  charsetFrameIndex,
  decodeCharsetFrameIndex,
  type CharsetFrameSelection,
} from "@/assets/easyrpgRtp";
import { updateEventPage } from "@/editor/eventPages";
import { el } from "@/util/dom";
import { store } from "@/project/store";
import {
  interactivePropFootprint,
  interactivePropFrameIndex,
  interactivePropFromSpriteId,
  interactivePropPassRows,
} from "@/project/interactiveProps";
import {
  allTransitVehicleSprites,
  transitVehicleAvailableDirections,
  transitVehicleFootprint,
  transitVehicleFrameForDirection,
  transitVehicleFromSpriteId,
  transitVehicleImageUrl,
  transitVehiclePassRows,
  transitVehicleSpriteId,
} from "@/project/transitVehicleSprites";
import {
  isTilesetEventSpriteId,
  resolveTilesetKitSprite,
  resolveTilesetTileSprite,
  tilesetKitFootprint,
  tilesetKitPassRows,
} from "@/project/tilesetEventSprites";
import {
  beodeulObjectFootprint,
  beodeulObjectPassRows,
  beodeulPlaceableObjectForTexture,
} from "@/assets/beodeulPlaceableObjects";
import { resolveCc0IconAssetUrl } from "@/assets/cc0IconAssets";
import { FARMING_CROP_SPRITE_ASSETS } from "@/assets/farmingSprites";
import {
  createInteractivePropTabPane,
  createTilesetObjectTabPane,
  createVisualCard,
  setInspectorMeta,
} from "./npcGraphicObjectTabs";
import {
  createBeodeulObjectSubPane,
  createFarmingCropSubPane,
  createUploadedSpriteSubPane,
} from "./npcGraphicExtraTabs";
import type { TransitDir, TransitVehicleDef } from "@/project/mapTransit";
import { sharedCharacterIndices, HARNESS_CHARACTER_PREFIX } from '@/project/sharedCharacters';
import type { EventPage, EventPageGraphic, MapId } from "@/project/types";
import {
  renderDirectionRadioGroup,
  renderGraphicResourceList,
  renderNpcGraphicPickerFooter,
  renderPatternRadioGroup,
  setActiveGraphicResource,
  setClass,
} from "./npcGraphicPickerControls";

const SLOT_SCALE = 2;
const WALK_PREVIEW_SCALE = 2;
const WALK_PATTERNS = [0, 1, 2] as const;
const DEFAULT_SELECTION = {
  characterIndex: 0,
  direction: "down",
  pattern: 1,
} as const satisfies CharsetFrameSelection;
type NpcGraphicSelection = CharsetFrameSelection & {
  readonly asset: CharsetPickerAsset;
};

function currentCharsetAssets(): readonly CharsetPickerAsset[] {
  return projectCharsetAssets(store.getCurrent());
}

export function renderNpcGraphicPicker(
  mapId: MapId,
  eventId: string,
  page: EventPage,
  close: () => void
): HTMLElement {
  const root = document.createElement("div");
  root.className = "npc-graphic-picker event-graphic-rm-picker";
  root.dataset.testid = "npc-graphic-picker";

  const assets = currentCharsetAssets();
  const recovery = el("p", {
    class: "npc-charset-teach-status", attrs: { role: "status", "aria-live": "polite" },
    dataset: { testid: "event-graphic-recovery" },
  });
  const placeholder = el("button", {
    class: "btn", text: "그림 없이 계속", attrs: { type: "button" },
    dataset: { testid: "event-graphic-placeholder" },
    on: { click: () => {
      // No sprite is already invisible; preserve the separate authored hide flag.
      const graphic = { ...page.graphic };
      delete graphic.sprite;
      updateEventPage(mapId, eventId, page.id, { graphic });
      close();
    } },
  });
  const first = assets[0];
  if (!first) {
    recovery.dataset.code = "graphic-not-found";
    recovery.textContent = "기본·업로드 캐릭터 목록이 비어 있습니다. 취소한 뒤 소재에서 캐릭터 그림을 가져오거나, 그림 없이 계속할 수 있습니다. 기존 이벤트 내용은 유지됩니다.";
    const footer = renderNpcGraphicPickerFooter(() => {}, close);
    footer.querySelector<HTMLButtonElement>('[data-testid="event-graphic-confirm"]')!.disabled = true;
    footer.append(placeholder);
    root.append(recovery, footer);
    return root;
  }
  const currentProject = store.getCurrent();
  let selection = initialSelection(page, assets, first);
  let directSpriteId = page.graphic.sprite?.id ?? selection.asset.textureKey;
  const initialSpriteId = page.graphic.sprite?.id;
  const vehicles = allTransitVehicleSprites();
  const initialVehicle = transitVehicleFromSpriteId(initialSpriteId);
  const initialProp = interactivePropFromSpriteId(initialSpriteId, currentProject);
  const initialBeodeulObj = initialSpriteId ? beodeulPlaceableObjectForTexture(initialSpriteId) : undefined;
  const initialTilesetObj = isTilesetEventSpriteId(initialSpriteId);
  const initialCrop = initialSpriteId ? FARMING_CROP_SPRITE_ASSETS.some((c) => c.id === initialSpriteId) : false;
  const initialUploadKind = initialSpriteId ? currentProject.assets.uploaded[initialSpriteId]?.kind : undefined;
  const initialUploadedSprite = initialUploadKind === "sprite";
  type PickerMode = "charset" | "prop" | "tileset" | "vehicle";
  let activeMode: PickerMode = initialVehicle
    ? "vehicle"
    : initialProp || initialBeodeulObj || initialCrop || initialUploadedSprite
      ? "prop"
      : initialTilesetObj
        ? "tileset"
        : "charset";
  let selectedVehicle: TransitVehicleDef = initialVehicle ?? vehicles[0]!;
  let selectedVehicleDir: TransitDir = pickVehicleDirection(selectedVehicle, page.graphic.direction);

  const resourceList = renderGraphicResourceList(assets, (asset) => {
    applySelection({ ...selection, asset });
  });

  const slotButtons: HTMLButtonElement[] = [];
  const slotGrid = document.createElement("div");
  slotGrid.className = "npc-character-grid event-graphic-preview-panel";
  slotGrid.dataset.testid = "event-graphic-preview-panel";
  for (let index = 0; index < CHARSET_CHARACTER_COUNT; index += 1) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "npc-character-cell";
    button.dataset.testid = `npc-character-slot-${index}`;
    button.dataset.slot = String(index);
    button.title = `캐릭터 슬롯 ${index + 1}`;
    button.addEventListener("click", () => {
      applySelection({ ...selection, characterIndex: index });
    });
    slotButtons.push(button);
    slotGrid.append(button);
  }

  const frameProbe = document.createElement("div");
  frameProbe.className = "npc-frame-preview event-graphic-frame-probe";
  frameProbe.dataset.testid = "npc-frame-preview";

  const walkPreview = document.createElement("div");
  walkPreview.className = "npc-walk-preview";
  walkPreview.dataset.testid = "npc-walk-preview";
  walkPreview.title = "걷기 애니메이션 미리보기";

  const probeStack = document.createElement("div");
  probeStack.className = "event-graphic-probe-stack";
  probeStack.append(frameProbe, walkPreview);

  const directionGroup = renderDirectionRadioGroup(selection.direction, (direction) => {
    applySelection({ ...selection, direction });
  });
  const patternGroup = renderPatternRadioGroup(selection.pattern, (pattern) => {
    applySelection({ ...selection, pattern });
  });

  const optionArea = document.createElement("div");
  optionArea.className = "event-graphic-option-area";
  const teach = renderCharsetTeachForm(() => selection, () => {
    refresh();
  });
  // 처음 고를 때 필요한 것은 그림과 확인뿐이다(btn-trim-r2: 모습 창 15→6). 방향·걸음 패턴·이름 가르치기는 접어 둔다.
  const more = document.createElement("details");
  more.className = "npc-graphic-more";
  more.dataset.testid = "npc-graphic-more";
  const moreSummary = document.createElement("summary");
  moreSummary.textContent = "방향 · 걸음 · 이름";
  more.append(moreSummary, directionGroup.root, patternGroup.root, teach.root);
  optionArea.append(more);

  const directBox = document.createElement("div");
  directBox.className = "event-graphic-direct-box";
  const directInput = document.createElement("input");
  directInput.type = "text";
  directInput.value = directSpriteId;
  directInput.dataset.testid = "event-graphic-direct-sprite-input";
  directInput.setAttribute("aria-label", "캐릭터 그림 ID");
  directInput.addEventListener("input", () => {
    directSpriteId = directInput.value.trim();
    clearRecovery();
  });
  directBox.append(directInput, recovery);

  const advancedDetails = document.createElement("details");
  advancedDetails.className = "npc-advanced-sprite";
  const advancedSummary = document.createElement("summary");
  advancedSummary.textContent = "고급 · 파일 이름 직접 넣기";
  advancedDetails.append(advancedSummary, directBox);

  const rightPane = document.createElement("div");
  rightPane.className = "event-graphic-right-pane";
  rightPane.append(slotGrid, optionArea, advancedDetails, probeStack);

  const pickerFrame = document.createElement("div");
  pickerFrame.className = "event-graphic-picker-frame";
  pickerFrame.append(resourceList.root, rightPane);

  // 차량(4방향 jpCityVehicles 29종) 선택 패널 — 도로 노선(Transit)용 차량 스프라이트를 시각 카드 그리드로 고른다.
  let vehicleQuery = "";
  const vehicleSearchInput = el("input", {
    class: "npc-object-search",
    attrs: { type: "search", placeholder: "택시, 경찰차, 버스, 트럭, 구급차, 전철 검색…", "aria-label": "차량 검색" },
    dataset: { testid: "event-graphic-vehicle-search" },
  }) as HTMLInputElement;
  const vehicleCatalogPane = document.createElement("div");
  vehicleCatalogPane.className = "npc-tileset-catalog-pane";
  const vehicleGrid = el("div", {
    class: "npc-visual-grid npc-visual-grid--wide",
    attrs: { role: "listbox", "aria-label": "차량" },
    dataset: { testid: "event-graphic-vehicle-list" },
  });
  vehicleCatalogPane.append(vehicleGrid);

  const vehicleRowButtons: HTMLButtonElement[] = vehicles.map((vehicle) => {
    const fp = transitVehicleFootprint(vehicle, "right");
    const sprite = document.createElement("span");
    applyVehicleFrameCrop(sprite, vehicle, "right", 128, 42);
    const button = createVisualCard({
      testid: `event-graphic-vehicle-${vehicle.id}`,
      label: vehicle.name,
      badge: `${fp.width}×${fp.height}`,
      active: vehicle.id === selectedVehicle.id,
      dataset: { vehicleId: vehicle.id },
      sprite,
      onSelect: () => {
        selectedVehicle = vehicle;
        selectedVehicleDir = pickVehicleDirection(vehicle, selectedVehicleDir);
        refreshVehiclePane();
      },
      onCommit: () => commitSelection(),
    });
    vehicleGrid.append(button);
    return button;
  });

  vehicleSearchInput.addEventListener("input", () => {
    vehicleQuery = vehicleSearchInput.value.trim().toLowerCase();
    for (let i = 0; i < vehicles.length; i += 1) {
      const v = vehicles[i]!;
      const btn = vehicleRowButtons[i]!;
      const match = !vehicleQuery || `${v.name} ${v.id}`.toLowerCase().includes(vehicleQuery);
      btn.hidden = !match;
    }
  });

  const vehicleTitle = el("div", { class: "npc-vehicle-title", dataset: { testid: "event-graphic-vehicle-title" } });
  const vehicleMeta = el("div", { class: "npc-vehicle-meta", dataset: { testid: "event-graphic-vehicle-meta" } });
  const vehicleInspectorHeader = el("div", { class: "npc-inspector-header", children: [vehicleTitle, vehicleMeta] });
  const vehiclePreviewStage = el("div", { class: "npc-vehicle-preview-stage" });
  const vehiclePreviewSprite = el("div", {
    class: "npc-card-sprite",
    dataset: { testid: "event-graphic-vehicle-preview" },
  });
  vehiclePreviewStage.append(vehiclePreviewSprite);

  const vehicleDirRow = el("div", {
    class: "npc-vehicle-dir-grid",
    dataset: { testid: "event-graphic-vehicle-dirs" },
  });
  const vehicleDirButtons: Record<TransitDir, HTMLButtonElement> = {
    right: createVehicleDirButton("right", "→ 오른쪽"),
    left: createVehicleDirButton("left", "← 왼쪽"),
    up: createVehicleDirButton("up", "↑ 위"),
    down: createVehicleDirButton("down", "↓ 아래"),
  };
  for (const dir of ["right", "left", "up", "down"] as const) {
    vehicleDirButtons[dir].addEventListener("click", () => {
      selectedVehicleDir = dir;
      refreshVehiclePane();
    });
    vehicleDirRow.append(vehicleDirButtons[dir]);
  }
  const vehicleIdCaption = el("p", { class: "npc-inspector-id" });
  const vehicleHint = el("p", {
    class: "npc-inspector-hint",
    text: "방향·차체 크기에 맞춰 발자국과 통행이 자동 적용되며 더블클릭으로 바로 적용됩니다.",
  });

  const vehicleRightPane = el("div", {
    class: "npc-vehicle-right-pane",
    children: [vehicleInspectorHeader, vehiclePreviewStage, vehicleDirRow, vehicleIdCaption, vehicleHint],
  });
  const vehicleBody = el("div", {
    class: "npc-visual-picker-frame",
    children: [vehicleCatalogPane, vehicleRightPane],
  });
  const vehicleFrame = el("div", {
    class: "npc-object-tab-panel",
    dataset: { testid: "event-graphic-vehicle-panel" },
    children: [el("div", { class: "npc-picker-topbar", children: [vehicleSearchInput] }), vehicleBody],
  });

  const interactivePropPane = createInteractivePropTabPane(currentProject, page.graphic, () => commitSelection(), true);
  const beodeulObjectPane = createBeodeulObjectSubPane(page.graphic, () => commitSelection(), true);
  const farmingCropPane = createFarmingCropSubPane(page.graphic, () => commitSelection(), true);
  const uploadedSpritePane = createUploadedSpriteSubPane(currentProject, page.graphic, () => commitSelection(), true);
  type PropSubMode = "interactive" | "beodeul" | "crop" | "upload";
  let propSubMode: PropSubMode = initialBeodeulObj
    ? "beodeul"
    : initialCrop
      ? "crop"
      : initialUploadedSprite
        ? "upload"
        : "interactive";
  const propHub = el("div", { class: "npc-object-tab-panel", dataset: { testid: "event-graphic-prop-hub" } });
  const interactiveSubBtn = el("button", {
    class: "npc-sub-seg-btn",
    text: `상호작용 (${interactivePropPane.count})`,
    attrs: { type: "button" },
    dataset: { testid: "event-graphic-prop-sub-interactive" },
    on: { click: () => { propSubMode = "interactive"; syncPropSubMode(); } },
  }) as HTMLButtonElement;
  const beodeulSubBtn = el("button", {
    class: "npc-sub-seg-btn",
    text: `버들항 기물 (${beodeulObjectPane.count.toLocaleString()})`,
    attrs: { type: "button" },
    dataset: { testid: "event-graphic-prop-sub-beodeul" },
    on: { click: () => { propSubMode = "beodeul"; syncPropSubMode(); } },
  }) as HTMLButtonElement;
  const cropSubBtn = el("button", {
    class: "npc-sub-seg-btn",
    text: `작물 (${farmingCropPane.count})`,
    attrs: { type: "button" },
    dataset: { testid: "event-graphic-prop-sub-crop" },
    on: { click: () => { propSubMode = "crop"; syncPropSubMode(); } },
  }) as HTMLButtonElement;
  const uploadSubBtn = el("button", {
    class: "npc-sub-seg-btn",
    text: `내 스프라이트 (${uploadedSpritePane.count})`,
    attrs: { type: "button" },
    dataset: { testid: "event-graphic-prop-sub-upload" },
    on: { click: () => { propSubMode = "upload"; syncPropSubMode(); } },
  }) as HTMLButtonElement;
  const propSegWrap = el("div", {
    class: "npc-sub-segmented",
    children: uploadedSpritePane.count > 0
      ? [interactiveSubBtn, beodeulSubBtn, cropSubBtn, uploadSubBtn]
      : [interactiveSubBtn, beodeulSubBtn, cropSubBtn],
  });
  const propTopBarChildren: HTMLElement[] = [propSegWrap];
  for (const p of [interactivePropPane, beodeulObjectPane, farmingCropPane, uploadedSpritePane]) {
    if (p.searchInput) propTopBarChildren.push(p.searchInput);
  }
  propHub.append(
    el("div", { class: "npc-picker-topbar", children: propTopBarChildren }),
    interactivePropPane.root,
    beodeulObjectPane.root,
    farmingCropPane.root,
    uploadedSpritePane.root,
  );
  function syncPropSubMode(): void {
    const entries: readonly [PropSubMode, typeof interactivePropPane, HTMLButtonElement][] = [
      ["interactive", interactivePropPane, interactiveSubBtn],
      ["beodeul", beodeulObjectPane, beodeulSubBtn],
      ["crop", farmingCropPane, cropSubBtn],
      ["upload", uploadedSpritePane, uploadSubBtn],
    ];
    for (const [mode, pane, btn] of entries) {
      const active = propSubMode === mode;
      pane.root.hidden = !active;
      if (pane.searchInput) pane.searchInput.hidden = !active;
      setClass(btn, "active", active);
    }
  }
  syncPropSubMode();

  const tilesetPane = createTilesetObjectTabPane(currentProject, mapId, page.graphic, () => commitSelection());

  const tabBar = el("div", {
    class: "npc-graphic-mode-tabs",
    attrs: { role: "tablist", "aria-label": "그래픽 종류" },
  });
  const makeModeTab = (
    label: string,
    testid: string,
    mode: PickerMode,
    count?: number,
  ): HTMLButtonElement => {
    const btn = el("button", {
      class: "npc-graphic-mode-tab",
      attrs: { type: "button", role: "tab" },
      dataset: { testid },
      on: { click: () => setMode(mode) },
    }) as HTMLButtonElement;
    btn.append(document.createTextNode(label));
    if (typeof count === "number") {
      btn.append(el("span", { class: "npc-tab-count", text: count.toLocaleString() }));
    }
    return btn;
  };
  const propTotalCount = interactivePropPane.count + beodeulObjectPane.count + farmingCropPane.count + uploadedSpritePane.count;
  const charsetTab = makeModeTab("캐릭터", "event-graphic-tab-charset", "charset");
  const propTab = makeModeTab("기물·오브젝트", "event-graphic-tab-prop", "prop", propTotalCount);
  const tilesetTab = makeModeTab("타일셋", "event-graphic-tab-tileset", "tileset");
  const vehicleTab = makeModeTab("차량", "event-graphic-tab-vehicle", "vehicle", vehicles.length);
  tabBar.append(charsetTab, propTab, tilesetTab, vehicleTab);

  const footer = renderNpcGraphicPickerFooter(commitSelection, close);
  footer.append(placeholder);
  root.append(tabBar, pickerFrame, propHub, tilesetPane.root, vehicleFrame, footer);
  refresh();
  refreshVehiclePane();
  syncModeVisibility();
  return root;

  function setMode(nextMode: PickerMode): void {
    activeMode = nextMode;
    syncModeVisibility();
  }

  function syncModeVisibility(): void {
    pickerFrame.hidden = activeMode !== "charset";
    propHub.hidden = activeMode !== "prop";
    tilesetPane.root.hidden = activeMode !== "tileset";
    vehicleFrame.hidden = activeMode !== "vehicle";
    const tabs: readonly [HTMLButtonElement, PickerMode][] = [
      [charsetTab, "charset"],
      [propTab, "prop"],
      [tilesetTab, "tileset"],
      [vehicleTab, "vehicle"],
    ];
    for (const [btn, mode] of tabs) {
      const active = activeMode === mode;
      setClass(btn, "active", active);
      btn.setAttribute("aria-selected", String(active));
    }
  }

  function refreshVehiclePane(): void {
    const availableDirs = transitVehicleAvailableDirections(selectedVehicle);
    if (!availableDirs.includes(selectedVehicleDir)) {
      selectedVehicleDir = availableDirs[0] ?? "right";
    }
    for (const button of vehicleRowButtons) {
      const active = button.dataset.vehicleId === selectedVehicle.id;
      setClass(button, "active", active);
      button.setAttribute("aria-selected", String(active));
    }
    const footprint = transitVehicleFootprint(selectedVehicle, selectedVehicleDir);
    const id = transitVehicleSpriteId(selectedVehicle.id);
    vehicleTitle.textContent = selectedVehicle.name;
    vehicleTitle.title = selectedVehicle.name;
    setInspectorMeta(vehicleMeta, [`${footprint.width}×${footprint.height}칸`, `${availableDirs.length}방향`]);
    vehicleIdCaption.textContent = id;
    vehicleIdCaption.title = id;
    applyVehicleFrameCrop(vehiclePreviewSprite, selectedVehicle, selectedVehicleDir, 208, 128);
    for (const dir of ["right", "left", "up", "down"] as const) {
      const btn = vehicleDirButtons[dir];
      const supported = availableDirs.includes(dir);
      btn.hidden = !supported;
      btn.disabled = !supported;
      setClass(btn, "active", supported && selectedVehicleDir === dir);
      btn.setAttribute("aria-pressed", String(supported && selectedVehicleDir === dir));
    }
  }

  function applySelection(next: NpcGraphicSelection): void {
    const indices = occupiedSlotsFor(next.asset.textureKey);
    selection = indices && !indices.includes(next.characterIndex) ? {...next, characterIndex:indices[0] ?? 0} : next;
    directSpriteId = next.asset.textureKey;
    clearRecovery();
    refresh();
  }

  function clearRecovery(): void {
    recovery.textContent = "";
    delete recovery.dataset.code;
    directInput.removeAttribute("aria-invalid");
  }

  function commitSelection(): void {
    if (activeMode === "prop") {
      const pane = propSubMode === "beodeul"
        ? beodeulObjectPane
        : propSubMode === "crop"
          ? farmingCropPane
          : propSubMode === "upload"
            ? uploadedSpritePane
            : interactivePropPane;
      const committed = pane.commit(page.graphic);
      if (!committed) return;
      updateEventPage(mapId, eventId, page.id, committed);
      close();
      return;
    }
    if (activeMode === "tileset") {
      const committed = tilesetPane.commit(page.graphic);
      if (!committed) return;
      updateEventPage(mapId, eventId, page.id, committed);
      close();
      return;
    }
    if (activeMode === "vehicle") {
      const footprint = transitVehicleFootprint(selectedVehicle, selectedVehicleDir);
      const nextGraphic: EventPageGraphic = {
        ...page.graphic,
        sprite: { type: "bundled", id: transitVehicleSpriteId(selectedVehicle.id) },
        direction: selectedVehicleDir,
        scale: 1,
        scaleMode: "auto",
      };
      delete nextGraphic.appearanceId;
      delete nextGraphic.pattern;
      updateEventPage(mapId, eventId, page.id, {
        graphic: nextGraphic,
        footprint,
        passRows: transitVehiclePassRows(footprint),
      });
      close();
      return;
    }
    const result = graphicForConfirmedSelection(page.graphic, selection, directSpriteId);
    if (result.status === "no-match") {
      recovery.dataset.code = "graphic-not-found";
      recovery.textContent = "기본·업로드 캐릭터 목록에 입력한 ID의 그림이 없습니다. 목록에서 직접 고르거나, 그림 없이 계속 또는 취소를 선택하세요. 기존 이벤트 내용은 유지됩니다.";
      advancedDetails.open = true;
      directInput.setAttribute("aria-invalid", "true");
      directInput.focus();
      return;
    }
    const confirmedId = result.graphic.sprite?.id;
    const confirmedProp = interactivePropFromSpriteId(confirmedId, store.getCurrent());
    if (confirmedProp) {
      updateEventPage(mapId, eventId, page.id, {
        graphic: { ...result.graphic, scale: 1, scaleMode: "auto" },
        footprint: interactivePropFootprint(confirmedProp),
        passRows: interactivePropPassRows(confirmedProp),
      });
      close();
      return;
    }
    const confirmedKit = resolveTilesetKitSprite(store.getCurrent(), confirmedId);
    if (confirmedKit) {
      updateEventPage(mapId, eventId, page.id, {
        graphic: { ...result.graphic, scale: 1, scaleMode: "auto" },
        footprint: tilesetKitFootprint(confirmedKit.kit),
        passRows: tilesetKitPassRows(confirmedKit.kit),
      });
      close();
      return;
    }
    if (resolveTilesetTileSprite(store.getCurrent(), confirmedId)) {
      updateEventPage(mapId, eventId, page.id, {
        graphic: { ...result.graphic, scale: 1, scaleMode: "auto" },
        footprint: { width: 1, height: 1 },
        passRows: 1,
      });
      close();
      return;
    }
    const confirmedBeodeul = confirmedId ? beodeulPlaceableObjectForTexture(confirmedId) : undefined;
    if (confirmedBeodeul) {
      updateEventPage(mapId, eventId, page.id, {
        graphic: { ...result.graphic, scale: 1, scaleMode: "auto" },
        footprint: beodeulObjectFootprint(confirmedBeodeul),
        passRows: beodeulObjectPassRows(confirmedBeodeul),
      });
      close();
      return;
    }
    const vehicle = transitVehicleFromSpriteId(confirmedId);
    if (vehicle) {
      const dir = pickVehicleDirection(vehicle, result.graphic.direction);
      const footprint = transitVehicleFootprint(vehicle, dir);
      updateEventPage(mapId, eventId, page.id, {
        graphic: { ...result.graphic, direction: dir, scale: 1, scaleMode: "auto" },
        footprint,
        passRows: transitVehiclePassRows(footprint),
      });
      close();
      return;
    }
    const giant = findGiantBossCharsetAsset(result.graphic.sprite?.id) ?? findGiantAirshipCharsetAsset(result.graphic.sprite?.id);
    if (giant) {
      updateEventPage(mapId, eventId, page.id, {
        graphic: { ...result.graphic, scale: 1, scaleMode: "auto" },
        footprint: giant.footprint,
        passRows: giant.passRows,
      });
    } else {
      updateEventPage(mapId, eventId, page.id, { graphic: result.graphic });
    }
    close();
  }

  function refresh(): void {
    directInput.value = directSpriteId;
    setActiveGraphicResource(resourceList.buttons, selection.asset.textureKey);
    directionGroup.setValue(selection.direction);
    patternGroup.setValue(selection.pattern);
    applyFrameDataset(frameProbe, selection);
    applyWalkPreviewStyle(walkPreview, selection);
    for (const button of slotButtons) {
      const slot = Number(button.dataset.slot ?? "-1");
      const indices = occupiedSlotsFor(selection.asset.textureKey);
      button.hidden = indices !== undefined && !indices.includes(slot);
      setClass(button, "active", slot === selection.characterIndex);
      applyPreviewStyle(button, { ...selection, characterIndex: slot }, SLOT_SCALE);
      const taught = slotTeachState(selection.asset.textureKey, slot);
      button.title = taught.label;
      button.setAttribute("aria-label", taught.label);
    }
    teach.sync();
  }
}

function occupiedSlotsFor(textureKey: string): readonly number[] | undefined {
  return sharedCharacterIndices(textureKey)
    ?? giantBossOccupiedSlots(textureKey)
    ?? giantAirshipOccupiedSlots(textureKey)
    ?? fantasyRealmsOccupiedSlots(textureKey)
    ?? oprnMonsterOccupiedSlots(textureKey);
}

function pickVehicleDirection(vehicle: TransitVehicleDef, preferred?: string): TransitDir {
  const available = transitVehicleAvailableDirections(vehicle);
  if (preferred && (available as readonly string[]).includes(preferred)) {
    return preferred as TransitDir;
  }
  return available[0] ?? "right";
}

function createVehicleDirButton(dir: TransitDir, label: string): HTMLButtonElement {
  return el("button", {
    class: "npc-vehicle-dir-btn",
    text: label,
    attrs: { type: "button" },
    dataset: { testid: `event-graphic-vehicle-dir-${dir}`, direction: dir },
  }) as HTMLButtonElement;
}

function applyVehicleFrameCrop(
  target: HTMLElement,
  vehicle: TransitVehicleDef,
  dir: TransitDir,
  maxWidth: number,
  maxHeight: number,
): void {
  const { rect } = transitVehicleFrameForDirection(vehicle, dir);
  const rawScale = Math.min(maxWidth / rect.w, maxHeight / rect.h);
  const scale = rawScale >= 1 ? Math.min(2, Math.floor(rawScale * 2) / 2) : rawScale;
  target.style.width = `${Math.max(1, Math.round(rect.w * scale))}px`;
  target.style.height = `${Math.max(1, Math.round(rect.h * scale))}px`;
  target.style.backgroundImage = `url("${transitVehicleImageUrl(vehicle)}")`;
  target.style.backgroundRepeat = "no-repeat";
  target.style.backgroundSize = `${Math.round(vehicle.width * scale)}px ${Math.round(vehicle.height * scale)}px`;
  target.style.backgroundPosition = `-${Math.round(rect.x * scale)}px -${Math.round(rect.y * scale)}px`;
  target.style.imageRendering = "pixelated";
}

function initialSelection(page: EventPage, assets: readonly CharsetPickerAsset[], first: CharsetPickerAsset): NpcGraphicSelection {
  const asset = page.graphic.sprite ? assets.find((a) => a.textureKey === page.graphic.sprite?.id) : undefined;
  if (!asset) {
    return { asset: first, ...DEFAULT_SELECTION };
  }
  const decoded = decodeCharsetFrameIndex(page.graphic.pattern ?? charsetFrameIndex(DEFAULT_SELECTION));
  const indices = occupiedSlotsFor(asset.textureKey);
  const characterIndex = indices && !indices.includes(decoded.characterIndex) ? (indices[0] ?? 0) : decoded.characterIndex;
  return { asset, ...decoded, characterIndex };
}

function assetCellOptions(asset: CharsetPickerAsset): { readonly cellSize?: CharsetCellDimensions; readonly fit: number } {
  if (!asset.cellWidth && !asset.cellHeight && !asset.sheetGrid) return { fit: 1 };
  const cellW = asset.cellWidth ?? CHARSET_FRAME_WIDTH;
  const cellH = asset.cellHeight ?? CHARSET_FRAME_HEIGHT;
  return {
    cellSize: {
      cellWidth: cellW,
      cellHeight: cellH,
      ...(asset.sheetGrid ? { sheetGrid: asset.sheetGrid } : {}),
    },
    fit: Math.min(1, CHARSET_FRAME_WIDTH / cellW, CHARSET_FRAME_HEIGHT / cellH),
  };
}

function applyPreviewStyle(target: HTMLElement, selection: NpcGraphicSelection, scale: number): void {
  const { cellSize, fit } = assetCellOptions(selection.asset);
  applyFrameDataset(target, selection);
  applyCharsetFrameCrop(target, selection.asset.path, selection, scale * fit, cellSize);
}

function applyWalkPreviewStyle(target: HTMLElement, selection: NpcGraphicSelection): void {
  const { cellSize, fit } = assetCellOptions(selection.asset);
  applyPreviewStyle(target, selection, WALK_PREVIEW_SCALE);
  for (const pattern of WALK_PATTERNS) {
    target.style.setProperty(
      `--npc-walk-frame-${pattern}`,
      charsetFrameCropPosition({ ...selection, pattern }, WALK_PREVIEW_SCALE * fit, cellSize)
    );
  }
}

function applyFrameDataset(target: HTMLElement, selection: NpcGraphicSelection): void {
  target.dataset.slot = String(selection.characterIndex);
  target.dataset.direction = selection.direction;
  target.dataset.pattern = String(selection.pattern);
}

function graphicForConfirmedSelection(
  graphic: EventPageGraphic,
  selection: NpcGraphicSelection,
  spriteId: string
): { status: "matched"; graphic: EventPageGraphic } | { status: "no-match" } {
  const id = spriteId.trim();
  if (!id) return { status: "matched", graphic: graphicWithoutSprite(graphic) };
  const interactiveProp = interactivePropFromSpriteId(id, store.getCurrent());
  if (interactiveProp) {
    const nextGraphic: EventPageGraphic = {
      ...graphic,
      sprite: { type: "bundled", id },
      pattern: interactivePropFrameIndex(interactiveProp, graphic.pattern),
    };
    delete nextGraphic.appearanceId;
    return { status: "matched", graphic: nextGraphic };
  }
  const vehicle = transitVehicleFromSpriteId(id);
  if (vehicle) {
    const dir = pickVehicleDirection(vehicle, graphic.direction);
    const nextGraphic: EventPageGraphic = {
      ...graphic,
      sprite: { type: "bundled", id },
      direction: dir,
    };
    delete nextGraphic.appearanceId;
    delete nextGraphic.pattern;
    return { status: "matched", graphic: nextGraphic };
  }
  const project = store.getCurrent();
  if (resolveTilesetTileSprite(project, id) || resolveTilesetKitSprite(project, id) || beodeulPlaceableObjectForTexture(id)) {
    const nextGraphic: EventPageGraphic = {
      ...graphic,
      sprite: { type: "bundled", id },
    };
    delete nextGraphic.appearanceId;
    delete nextGraphic.pattern;
    return { status: "matched", graphic: nextGraphic };
  }
  const crop = FARMING_CROP_SPRITE_ASSETS.find((c) => c.id === id);
  if (crop) {
    const nextGraphic: EventPageGraphic = {
      ...graphic,
      sprite: { type: "bundled", id },
      pattern: Math.max(0, Math.min(crop.frameCount - 1, Math.trunc(graphic.pattern ?? 0))),
    };
    delete nextGraphic.appearanceId;
    return { status: "matched", graphic: nextGraphic };
  }
  if (resolveCc0IconAssetUrl(id)) {
    const nextGraphic: EventPageGraphic = {
      ...graphic,
      sprite: { type: "bundled", id },
    };
    delete nextGraphic.appearanceId;
    delete nextGraphic.pattern;
    return { status: "matched", graphic: nextGraphic };
  }
  const uploaded = project.assets.uploaded[id];
  if (uploaded?.kind === "sprite") {
    const nextGraphic: EventPageGraphic = {
      ...graphic,
      sprite: { type: "uploaded", id },
      pattern: Math.max(0, Math.trunc(graphic.pattern ?? 0)),
    };
    delete nextGraphic.appearanceId;
    return { status: "matched", graphic: nextGraphic };
  }
  const assets = currentCharsetAssets();
  if (!assets.some((a) => a.textureKey === id)) return { status: "no-match" };
  const indices = occupiedSlotsFor(id);
  const characterIndex = indices && !indices.includes(selection.characterIndex)
    ? (indices[0] ?? 0)
    : selection.characterIndex;
  const nextGraphic: EventPageGraphic = {
    ...graphic,
    sprite: { type: store.getCurrent().assets.uploaded[id] || id.startsWith(HARNESS_CHARACTER_PREFIX) ? "uploaded" : "bundled", id },
    direction: selection.direction,
    pattern: charsetFrameIndex({ ...selection, characterIndex }),
  };
  delete nextGraphic.appearanceId;
  return { status: "matched", graphic: nextGraphic };
}

function graphicWithoutSprite(graphic: EventPageGraphic): EventPageGraphic {
  return graphic.transparent === undefined ? {} : { transparent: graphic.transparent };
}

function slotTeachState(textureKey: string, characterIndex: number): { label: string; tags: string; taught: boolean } {
  const override = store.getCurrent().charsetLabels?.find(
    (entry) => entry.textureKey === textureKey && entry.characterIndex === characterIndex,
  );
  if (override?.label.trim()) {
    return {
      label: override.label.trim(),
      tags: (override.tags ?? []).join(", "),
      taught: true,
    };
  }
  const bundled = findCharsetSemantic(textureKey, characterIndex)
    ?? findGiantBossCharsetSemantic(textureKey, characterIndex)
    ?? findGiantAirshipCharsetSemantic(textureKey, characterIndex);
  return {
    label: bundled?.label ?? `칸 ${characterIndex}`,
    tags: (bundled?.tags ?? []).filter((tag) => tag !== bundled?.label).join(", "),
    taught: false,
  };
}

let charsetTeachFormCount = 0;

function charsetTeachField(caption: string, input: HTMLInputElement): HTMLLabelElement {
  const field = document.createElement("label");
  field.className = "npc-charset-teach-field";
  const text = document.createElement("span");
  text.textContent = caption;
  field.append(text, input);
  return field;
}

function renderCharsetTeachForm(
  current: () => NpcGraphicSelection,
  onSaved: () => void,
): { readonly root: HTMLElement; readonly sync: () => void } {
  let syncedKey = "";
  const root = document.createElement("div");
  root.className = "npc-charset-teach";
  root.dataset.testid = "npc-charset-teach";
  const heading = document.createElement("p");
  heading.className = "npc-charset-teach-heading";
  heading.textContent = "이 칸 이름 (AI가 이 이름으로 찾습니다)";
  heading.id = `npc-charset-teach-heading-${++charsetTeachFormCount}`;
  const labelInput = document.createElement("input");
  labelInput.type = "text";
  labelInput.dataset.testid = "npc-charset-label-input";
  labelInput.placeholder = "예: 우리 마을 촌장";
  labelInput.setAttribute("aria-describedby", heading.id);
  const tagsInput = document.createElement("input");
  tagsInput.type = "text";
  tagsInput.dataset.testid = "npc-charset-tags-input";
  tagsInput.placeholder = "태그, 쉼표로 구분";
  tagsInput.setAttribute("aria-describedby", heading.id);
  const status = document.createElement("p");
  status.className = "npc-charset-teach-status";
  status.dataset.testid = "npc-charset-teach-status";
  const save = document.createElement("button");
  save.type = "button";
  save.className = "btn";
  save.dataset.testid = "npc-charset-teach-save";
  save.textContent = "이름 가르치기";
  save.addEventListener("click", () => {
    const selection = current();
    store.update((project) => {
      project.charsetLabels = upsertCharsetLabelOverride(project.charsetLabels, {
        textureKey: selection.asset.textureKey,
        characterIndex: selection.characterIndex,
        label: labelInput.value,
        tags: tagsInput.value.split(/[,，]/u).map((tag) => tag.trim()).filter((tag) => tag.length > 0),
        origin: "user",
      });
    }, { scope: "project", label: "캐릭터 칩 이름" });
    syncedKey = "";
    onSaved();
  });
  // 값이 차면 placeholder 가 사라져 무엇을 적는 칸인지 안 보였다(UI 감사 06-eventwin-06) — 칸마다 보이는 라벨을 붙인다.
  root.append(heading, charsetTeachField("이름", labelInput), charsetTeachField("태그", tagsInput), save, status);
  return {
    root,
    sync: () => {
      const selection = current();
      const key = `${selection.asset.textureKey}#${selection.characterIndex}`;
      if (key === syncedKey) return;
      syncedKey = key;
      const taught = slotTeachState(selection.asset.textureKey, selection.characterIndex);
      labelInput.value = taught.label;
      tagsInput.value = taught.tags;
      status.textContent = taught.taught ? "가르친 이름 · 저장됨" : "번들 기본 이름";
    },
  };
}
