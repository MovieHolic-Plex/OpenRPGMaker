import { projectCharsetAssets, type CharsetPickerAsset } from "@/assets/charsetCatalog";
import { applyCharsetFrameCrop, charsetFrameCropPosition, type CharsetCellDimensions } from "@/assets/charsetFrameCrop";
import { findCharsetSemantic, upsertCharsetLabelOverride } from "@/assets/charsetSemantics";
import { findGiantBossCharsetAsset, findGiantBossCharsetSemantic, giantBossOccupiedSlots } from "@/assets/giantBossCharsets";
import { findGiantAirshipCharsetAsset, findGiantAirshipCharsetSemantic, giantAirshipOccupiedSlots } from "@/assets/giantAirshipCharsets";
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
import { interactivePropFrameIndex, interactivePropFromSpriteId } from "@/project/interactiveProps";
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
  let selection = initialSelection(page, assets, first);
  let directSpriteId = page.graphic.sprite?.id ?? selection.asset.textureKey;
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

  const footer = renderNpcGraphicPickerFooter(commitSelection, close);
  footer.append(placeholder);
  root.append(pickerFrame, footer);
  refresh();
  return root;

  function applySelection(next: NpcGraphicSelection): void {
    const indices = sharedCharacterIndices(next.asset.textureKey) ?? giantBossOccupiedSlots(next.asset.textureKey);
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
    const result = graphicForConfirmedSelection(page.graphic, selection, directSpriteId);
    if (result.status === "no-match") {
      recovery.dataset.code = "graphic-not-found";
      recovery.textContent = "기본·업로드 캐릭터 목록에 입력한 ID의 그림이 없습니다. 목록에서 직접 고르거나, 그림 없이 계속 또는 취소를 선택하세요. 기존 이벤트 내용은 유지됩니다.";
      advancedDetails.open = true;
      directInput.setAttribute("aria-invalid", "true");
      directInput.focus();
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
      const indices = sharedCharacterIndices(selection.asset.textureKey)
        ?? giantBossOccupiedSlots(selection.asset.textureKey)
        ?? giantAirshipOccupiedSlots(selection.asset.textureKey);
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

function initialSelection(page: EventPage, assets: readonly CharsetPickerAsset[], first: CharsetPickerAsset): NpcGraphicSelection {
  const asset = page.graphic.sprite ? assets.find((a) => a.textureKey === page.graphic.sprite?.id) : undefined;
  if (!asset) {
    return { asset: first, ...DEFAULT_SELECTION };
  }
  const decoded = decodeCharsetFrameIndex(page.graphic.pattern ?? charsetFrameIndex(DEFAULT_SELECTION));
  const indices = sharedCharacterIndices(asset.textureKey) ?? giantBossOccupiedSlots(asset.textureKey);
  const characterIndex = indices && !indices.includes(decoded.characterIndex) ? (indices[0] ?? 0) : decoded.characterIndex;
  return { asset, ...decoded, characterIndex };
}

function assetCellOptions(asset: CharsetPickerAsset): { readonly cellSize?: CharsetCellDimensions; readonly fit: number } {
  if (!asset.cellWidth && !asset.cellHeight) return { fit: 1 };
  const cellW = asset.cellWidth ?? CHARSET_FRAME_WIDTH;
  const cellH = asset.cellHeight ?? CHARSET_FRAME_HEIGHT;
  return {
    cellSize: { cellWidth: cellW, cellHeight: cellH },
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
  const assets = currentCharsetAssets();
  if (!assets.some((a) => a.textureKey === id)) return { status: "no-match" };
  const indices = sharedCharacterIndices(id) ?? giantBossOccupiedSlots(id);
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
