import {
  CHARSET_CHARACTER_COUNT,
  CHARSET_FRAME_HEIGHT,
  CHARSET_FRAME_WIDTH,
  CHARSET_SHEET_COLUMNS,
  CHARSET_SHEET_ROWS,
  charsetFrameSource,
} from "@/assets/easyrpgRtp";
// 이 모달은 자료집 모달 청크(databaseModal.ts → database/index.css) 밖에서도 열린다
// (맵 설정 BGM·전투 배경 등). 표면 시트를 여기서 가져온다 — CSS import 는 모듈당 한
// 번만 평가되므로 자료집 경로와 겹쳐도 중복 주입이 아니고, 늦은 표면이라 승자도 같다.
import { charsetBattler } from "@/assets/charsetBattlers";
import { partyPixelSheet } from "@/assets/partyPixelSheets";
import { EMERALD_SPECIES_V4_ASSETS } from "@/assets/emeraldSpeciesV4Art";
import "@/styles/database/index.css";
import { bgmNeedsDownload, listAudioResources } from "@/assets/audioResourceCatalog";
import { t } from "@/i18n";
import { audioPlayback } from "./audioResourcePresentation";
import { createAudioResourcePreview, releaseAudioPreviewOnRemoval } from "./audioResourcePreview";
import { bgmInstallBanner } from "./bgmInstallBanner";
import { monsterResourceSummary } from "./monsterResourcePresentation";
import { resolveAssetResourceUrl } from "@/assets/generatedAssetResourceResolver";
import { transparentColorKeyDataUrl } from "@/assets/transparentColorKeyBackground";
import { openDialog } from "@/editor/panels/databaseEnemyRecordSupport";
import { aiImageGenerateField } from "@/editor/panels/aiImageGenerateField";
import { store } from "@/project/store";
import type { Project } from "@/project/types";
import { el } from "@/util/dom";
import { createVirtualList } from "@/editor/panels/databaseListVirtualizer";
import {
  databaseImageFailurePlaceholder,
  markDatabaseImageFailed,
} from "@/editor/panels/databaseRecordThumbnails";

import {
  listDatabaseResourceOptions,
  prettyId,
  type DatabaseResourceOption,
  type DatabaseResourcePickerKind,
} from "@/editor/resourceOptions";

export type { DatabaseResourceOption, DatabaseResourcePickerKind } from "@/editor/resourceOptions";
export { listDatabaseResourceOptions } from "@/editor/resourceOptions";


export type DatabaseResourcePickerResult = {
  readonly resourceId: string;
  readonly characterIndex?: number;
};

export type OpenDatabaseResourcePickerOptions = {
  readonly kind: DatabaseResourcePickerKind;
  readonly title: string;
  readonly currentId?: string;
  readonly currentCharacterIndex?: number;
  readonly allowClear?: boolean;
  readonly testidPrefix?: string;
  /** "collect" = 몬스터 수집 종족 고르기: 에메랄드 v4 종 그림 묶음을 목록 맨 앞에 붙인다(JRPG 적 고르기에는 없다). */
  readonly monsterCatalog?: "collect";
  readonly onConfirm: (result: DatabaseResourcePickerResult) => void;
};

const EMERALD_V4_GROUP = "에메랄드 v4";

/** 몬스터 수집 종족 고르기의 목록: 에메랄드 v4 묶음(60종 앞·뒤) → 나머지 몬스터 그림. */
function pickerCatalog(options: OpenDatabaseResourcePickerOptions, project: Project): readonly DatabaseResourceOption[] {
  const base = listDatabaseResourceOptions(options.kind, project);
  if (options.kind !== "monster" || options.monsterCatalog !== "collect") return base;
  const emerald = EMERALD_SPECIES_V4_ASSETS.map((asset): DatabaseResourceOption => ({ id: asset.id, name: asset.name, group: EMERALD_V4_GROUP, searchTerms: [EMERALD_V4_GROUP, "에메랄드"] }));
  const ids = new Set(emerald.map((entry) => entry.id));
  return [...emerald, ...base.filter((entry) => !ids.has(entry.id))];
}

const GENERATED_BATTLE_CHARSET_FRAME_WIDTH = 48;
const GENERATED_BATTLE_CHARSET_FRAME_HEIGHT = 64;
const GENERATED_BATTLE_CHARSET_SHEET_WIDTH = 144;
const GENERATED_BATTLE_CHARSET_SHEET_HEIGHT = 384;
const GENERATED_BATTLE_CHARSET_PREVIEW_SCALE = 0.75;

export function openDatabaseResourcePickerDialog(options: OpenDatabaseResourcePickerOptions): void {
  const project = store.getCurrent();
  const prefix = options.testidPrefix ?? "db-resource-picker";
  const catalog = pickerCatalog(options, project);
  let selectedId = options.currentId && catalog.some((entry) => entry.id === options.currentId)
    ? options.currentId
    : catalog[0]?.id ?? options.currentId ?? "";
  let characterIndex = clampIndex(options.currentCharacterIndex ?? 0, CHARSET_CHARACTER_COUNT - 1);
  let confirmButton: HTMLButtonElement | null = null;
  const isUnsupportedAudio = (id: string): boolean =>
    (options.kind === "music" || options.kind === "sound") && audioPlayback(id, store.getCurrent()).midi;

  const search = el("input", {
    class: "db-resource-picker-search",
    attrs: { type: "search", placeholder: "검색 (이름 또는 ID)", autocomplete: "off" },
    dataset: { testid: `${prefix}-search` },
  }) as HTMLInputElement;
  const iconGrid = options.kind === "icon" || options.kind === "image" || options.kind === "faceset";
  const list = el("div", {
    class: iconGrid
      ? options.kind === "faceset"
        ? "db-resource-picker-list db-resource-picker-list-icons db-resource-picker-list-faces is-windowed"
        : "db-resource-picker-list db-resource-picker-list-icons is-windowed"
      : "db-resource-picker-list",
    dataset: { testid: `${prefix}-list` },
  });
  const preview = el("div", { class: "db-resource-picker-preview", dataset: { testid: `${prefix}-preview` } });
  const indexPanel = el("div", { class: "db-resource-picker-index-panel" });
  const audioPreview = options.kind === "music" || options.kind === "sound" ? createAudioResourcePreview() : undefined;
  if (audioPreview) {
    preview.classList.add("db-resource-picker-audio-detail");
    preview.append(audioPreview.element);
  }

  let closeDialogRef: (() => void) | undefined;
  const confirmSelection = (): void => {
    if (!selectedId || isUnsupportedAudio(selectedId)) return;
    options.onConfirm({
      resourceId: selectedId,
      characterIndex: options.kind === "charset" ? characterIndex : undefined,
    });
  };
  const markSelected = (): void => {
    for (const node of list.querySelectorAll<HTMLElement>("button[data-resource-id]")) {
      node.classList.toggle("active", node.dataset.resourceId === selectedId);
    }
  };
  const selectEntry = (entry: DatabaseResourceOption): void => {
    if (isUnsupportedAudio(entry.id)) return;
    selectedId = entry.id;
    markSelected();
    refreshPreview();
    refreshIndexPanel();
  };
  const confirmEntry = (entry: DatabaseResourceOption): void => {
    if (isUnsupportedAudio(entry.id)) return;
    selectedId = entry.id;
    confirmSelection();
    closeDialogRef?.();
  };
  const renderOption = (entry: DatabaseResourceOption): HTMLElement =>
    resourceButton(
      entry,
      selectedId,
      options.kind,
      store.getCurrent(),
      characterIndex,
      () => selectEntry(entry),
      () => confirmEntry(entry),
      prefix
    );
  // 얼굴·아이콘은 칸 높이를 고정해 같은 창으로 그린다. 이름표는 두 줄에서 잘린다.
  const ICON_CELL_PX = 96;
  const ICON_GAP_PX = 6;
  const ICON_VIEWPORT_PX = 360;
  const virtualList = createVirtualList<DatabaseResourceOption>({
    items: [],
    container: list,
    measureRows: !iconGrid,
    rowHeight: iconGrid ? ICON_CELL_PX + ICON_GAP_PX : 48,
    fallbackViewportHeight: iconGrid ? ICON_VIEWPORT_PX : undefined,
    columns: iconGrid
      ? (host) => Math.max(1, Math.floor(((host.clientWidth || 360) - 12) / 90))
      : 1,
    renderRow: renderOption,
  });
  const emptyHint = el("div", { class: "db-resource-picker-empty", text: "일치하는 리소스가 없습니다." });
  // 묶음이 있는 목록(몬스터 수집 종족)만 「모두 · 에메랄드 v4」 칩을 단다.
  let groupFilter: string | undefined;
  const groups = [...new Set(catalog.map((entry) => entry.group).filter((group): group is string => Boolean(group)))];
  const groupBar = groups.length ? el("div", { class: "db-resource-picker-groups", attrs: { role: "group", "aria-label": "그림 묶음" }, dataset: { testid: `${prefix}-groups` } }) : null;
  const paintGroups = (): void => {
    if (!groupBar) return;
    const chip = (label: string, value: string | undefined, count: number): HTMLElement => {
      const button = el("button", { class: `db-resource-picker-group${groupFilter === value ? " active" : ""}`, text: `${label} ${count}`, attrs: { type: "button", "aria-pressed": String(groupFilter === value) }, dataset: { testid: `${prefix}-group-${value ?? "all"}` } });
      button.addEventListener("click", () => { groupFilter = value; paintGroups(); refreshList(); });
      return button;
    };
    groupBar.replaceChildren(chip("모두", undefined, catalog.length), ...groups.map((group) => chip(group, group, catalog.filter((entry) => entry.group === group).length)));
  };
  let filteredEntries: readonly DatabaseResourceOption[] = [];

  const refreshList = (): void => {
    const project = store.getCurrent();
    const catalog = pickerCatalog(options, project);
    if ((options.kind === "music" || options.kind === "sound")
      && selectedId && !catalog.some(entry => entry.id === selectedId)) selectedId = "";
    const query = search.value.trim().toLowerCase();
    const filtered = catalog.filter((entry) => {
      if (groupFilter && entry.group !== groupFilter) return false;
      if (!query) return true;
      if (entry.name.toLowerCase().includes(query) || entry.id.toLowerCase().includes(query)) return true;
      return entry.searchTerms?.some((term) => term.toLowerCase().includes(query)) ?? false;
    });
    filteredEntries = filtered;
    const hadFocus = list.contains(document.activeElement);
    virtualList.setItems(filtered);
    if (filtered.length === 0) list.append(emptyHint);
    else emptyHint.remove();
    // 행을 다시 그리면 누른 버튼이 사라진다 — 키보드 사용자가 목록 밖으로 튕기지 않게 선택 행에 초점을 되돌린다.
    if (hadFocus && !list.contains(document.activeElement)) {
      list.querySelector<HTMLElement>("button.active")?.focus({ preventScroll: true });
    }
  };
  const revealSelected = (): void => {
    const index = filteredEntries.findIndex((entry) => entry.id === selectedId);
    if (index >= 0) virtualList.scrollToIndex(index);
    else virtualList.render();
  };

  const refreshPreview = (): void => {
    const project = store.getCurrent();
    if (confirmButton) confirmButton.disabled = !selectedId || isUnsupportedAudio(selectedId);
    if (audioPreview && (options.kind === "music" || options.kind === "sound")) {
      audioPreview.update(listAudioResources(options.kind, project).find(entry => entry.id === selectedId));
      return;
    }
    preview.replaceChildren(
      resourceVisual(selectedId, options.kind, project, "선택 리소스", "db-resource-picker-preview-visual", { characterIndex })
    );
    if (options.kind === "monster" && selectedId) preview.append(monsterResourceSummary(project, selectedId));
  };

  const refreshIndexPanel = (): void => {
    indexPanel.replaceChildren();
    if (options.kind === "charset") {
      indexPanel.append(
        numberControl("캐릭터 인덱스", `${prefix}-character-index`, characterIndex, 0, CHARSET_CHARACTER_COUNT - 1, (value) => {
          characterIndex = value;
          refreshList();
          refreshPreview();
        })
      );
    }
    // 적 색조 슬라이더는 전투가 색조를 읽지 않아(2026-10-02) 지웠다.
  };

  let searchTimer: ReturnType<typeof setTimeout> | null = null;
  search.addEventListener("input", () => {
    const run = (): void => {
      refreshList();
      refreshPreview();
    };
    if (!iconGrid) {
      run();
      return;
    }
    if (searchTimer !== null) clearTimeout(searchTimer);
    searchTimer = setTimeout(() => {
      searchTimer = null;
      run();
    }, 100);
  });
  refreshPreview();
  refreshIndexPanel();

  const actions: Parameters<typeof openDialog>[3][number][] = [
    {
      // 한국어 UI 안에서 이 대화상자만 OK/Cancel 였다("지우기" 만 한글이라 더 어긋났다).
      label: "선택",
      testid: `${prefix}-ok`,
      primary: true,
      action: confirmSelection,
    },
    { label: "취소", testid: `${prefix}-cancel` },
  ];
  if (options.allowClear) {
    actions.unshift({
      label: "지우기",
      testid: `${prefix}-clear`,
      action: () => {
        options.onConfirm({
          resourceId: "",
          characterIndex: options.kind === "charset" ? 0 : undefined,
        });
      },
    });
  }

  // 설치가 끝나면 배지만 갱신해서는 안 된다. audioResourceCatalog 가 미설치 곡을 목록에서
  // 아예 빼므로, refreshList 로 카탈로그를 다시 읽어야 항목 수가 3 → 281 로 바뀐다.
  const installBanner = bgmInstallBanner({ kind: options.kind, onInstalled: () => { refreshList(); } });

  let unsubscribe: (() => void) | undefined;
  paintGroups();
  const closeDialog = openDialog(prefix, options.title, [
    search,
    ...(groupBar ? [groupBar] : []),
    ...(installBanner ? [installBanner] : []),
    el("div", { class: "db-resource-picker-grid", children: [list, preview] }),
    indexPanel,
  ], actions, undefined, () => {
    if (searchTimer !== null) clearTimeout(searchTimer);
    unsubscribe?.();
    audioPreview?.dispose();
  });
  closeDialogRef = closeDialog;
  if (virtualList) {
    refreshList();
    // 첫 창은 추정 행 높이로 그렸다. 실측 피치로 다시 재고 현재 선택이 보이게 한다.
    revealSelected();
  }
  const dialog = preview.closest<HTMLElement>('[role="dialog"]');
  if (dialog) {
    // L3-11: Prevent wide audio/resource pickers from stretching across 99% of desktop viewports.
    const cap = options.kind === "music" || options.kind === "sound"
      ? "min(860px, calc(100vw - 48px))"
      : "min(960px, calc(100vw - 48px))";
    dialog.style.maxWidth = cap;
    if (options.kind === "music" || options.kind === "sound") dialog.style.width = cap;
  }
  confirmButton = dialog?.querySelector<HTMLButtonElement>(`[data-testid="${prefix}-ok"]`) ?? null;
  if (confirmButton) confirmButton.disabled = !selectedId || isUnsupportedAudio(selectedId);
  if (options.kind === "music" || options.kind === "sound" || options.kind === "monster") {
    unsubscribe = store.subscribe((_project, change) => {
      if (change.projectSwitch) {
        closeDialog();
        return;
      }
      if (change.scope !== "project" && change.scope !== "assets") return;
      refreshList();
      refreshPreview();
    });
  }
}

const AI_GENERATABLE_PICKER_KINDS: Readonly<Record<string, "title" | "backdrop">> = {
  title: "title",
  backdrop: "backdrop",
  // 몬스터 생성은 2026-10-02 뺐다(도트 측면 시트만).
  // 시네마틱 스틸(오프닝·게임 오버 배경)도 전체화면 아트라 배경화 생성기를 그대로 쓴다.
  still: "backdrop",
};

/** 상세 헤더의 큰 아이콘. 외형 카드가 접혀 있어도 이 그림에서 바로 아이콘을 고른다. */
export function iconChangeButton(input: {
  readonly className: string;
  readonly name: string;
  readonly url: string | null;
  readonly testid: string;
  readonly onClick: () => void;
}): HTMLElement {
  const icon = el("button", {
    class: `${input.className}${input.url ? "" : " db-image-placeholder"}`,
    attrs: {
      type: "button",
      "aria-label": input.url ? `${input.name} 아이콘. 눌러서 바꿉니다` : `${input.name} 이미지 없음`,
      title: "아이콘 바꾸기",
    },
    dataset: { testid: input.testid },
    text: input.url ? undefined : "이미지 없음",
    on: { click: input.onClick },
  });
  if (input.url) icon.style.backgroundImage = `url("${input.url}")`;
  return icon;
}

export function resourcePickerControl(input: {
  readonly label: string;
  readonly resourceId: string | undefined;
  readonly kind: DatabaseResourcePickerKind;
  readonly testid: string;
  readonly dialogTitle?: string;
  readonly allowClear?: boolean;
  readonly currentCharacterIndex?: number;
  readonly onChange: (result: DatabaseResourcePickerResult) => void;
  readonly rerender: () => void;
  /** AI 큐 공유 키. 레코드별(record.id)로 주면 레코드 전환 시 오적용을 막는다.
   *  없으면 testid+kind(싱글턴 시스템 행용) 으로 공유한다. */
  readonly queueKey?: string;
  /** Preview-first animation editor only; other picker presentation stays unchanged. */
  readonly presentation?: "graphic";
  readonly monsterCatalog?: "collect";
}): HTMLElement {
  const project = store.getCurrent();
  // 비어 있는 음악·효과음은 그림이 없어 40px 썸네일 칸에 "(없음)" 글자만 갇힌다 — 이름 칸의 "(미설정)" 이 대신한다.
  const preview = !input.resourceId && (input.kind === "music" || input.kind === "sound")
    ? null
    : resourceVisual(
      input.resourceId ?? "",
      input.kind,
      project,
      input.label,
      "db-resource-picker-inline-thumb",
      { characterIndex: input.currentCharacterIndex ?? 0 }
    );
  const optionName = listDatabaseResourceOptions(input.kind, project).find((option) => option.id === input.resourceId)?.name;
  const rawName = optionName ?? (input.resourceId ? prettyId(input.resourceId) : "");
  const graphic = input.presentation === "graphic";
  // 아이콘·이미지는 이름 없이 "설정됨"만 보이면 무엇을 골랐는지 목록을 다시 열기 전에는 알 수 없다.
  const showsName = graphic || input.kind === "music" || input.kind === "sound" || input.kind === "icon" || input.kind === "image";
  const displayName = showsName
    ? rawName || (graphic ? "선택한 그래픽이 없습니다" : "(미설정)")
    : input.resourceId ? "설정됨" : "(미설정)";
  // Keep a real text input with the historical testid so e2e/unit fill() paths stay compatible.
  const idInput = el("input", {
    class: "db-resource-picker-inline-id db-authoring-id",
    attrs: { type: "text", spellcheck: "false", "aria-hidden": "true", tabindex: "-1" },
    value: input.resourceId ?? "",
    dataset: { testid: input.testid },
  }) as HTMLInputElement;
  const commitText = (): boolean => {
    const resourceId = idInput.value.trim();
    if ((input.kind === "music" || input.kind === "sound") && audioPlayback(resourceId, store.getCurrent()).midi) return false;
    input.onChange({
      resourceId,
      characterIndex: input.currentCharacterIndex,
    });
    return true;
  };
  idInput.addEventListener("input", commitText);
  idInput.addEventListener("change", () => {
    if (!commitText()) {
      idInput.value = input.resourceId ?? "";
      return;
    }
    input.rerender();
  });
  const pick = (): void => {
    openDatabaseResourcePickerDialog({
      kind: input.kind,
      title: input.dialogTitle ?? `${input.label} 리소스`,
      currentId: input.resourceId,
      currentCharacterIndex: input.currentCharacterIndex,
      allowClear: input.allowClear,
      testidPrefix: `${input.testid}-dialog`,
      monsterCatalog: input.monsterCatalog,
      onConfirm: (result) => {
        input.onChange(result);
        input.rerender();
      },
    });
  };
  const aiKind = AI_GENERATABLE_PICKER_KINDS[input.kind];
  const metaChildren: HTMLElement[] = [
    el("span", {
      class: "db-resource-picker-inline-name",
      text: displayName,
      attrs: { title: rawName || input.resourceId || "" },
    }),
    idInput,
    el("button", {
      class: "btn small",
      text: graphic ? input.resourceId ? "그래픽 변경" : "그래픽 선택" : "설정...",
      attrs: { type: "button", "aria-label": `${input.label} 리소스 선택` },
      dataset: { testid: `${input.testid}-set` },
      on: { click: pick },
    }),
  ];
  if (aiKind) {
    metaChildren.push(
      aiImageGenerateField({
        kind: aiKind,
        testidPrefix: `${input.testid}-ai`,
        queueKey: input.queueKey ?? `resource-picker:${input.testid}:${aiKind}`,
        onInserted: (resourceId) => {
          input.onChange({ resourceId });
          input.rerender();
        },
      }),
    );
  }
  return el("div", {
    class: `db-resource-picker-control${graphic ? " db-animation-graphic-control" : ""}`,
    children: [
      el("span", { class: "db-resource-picker-control-label", text: input.label }),
      el("div", {
        class: "db-resource-picker-control-body",
        children: [
          ...(preview ? [preview] : []),
          el("div", {
            class: "db-resource-picker-control-meta",
            children: metaChildren,
          }),
        ],
      }),
    ],
  });
}

function resourceButton(
  option: DatabaseResourceOption,
  selectedId: string,
  kind: DatabaseResourcePickerKind,
  project: Project,
  characterIndex: number,
  onSelect: () => void,
  onConfirm: () => void,
  prefix: string
): HTMLElement {
  return el("button", {
    class: option.id === selectedId ? "active" : "",
    attrs: {
      type: "button", title: `${option.name} (${option.id}) · 더블클릭으로 바로 선택`,
      ...((kind === "music" || kind === "sound") && audioPlayback(option.id, project).midi ? { disabled: "" } : {}),
    },
    dataset: { resourceId: option.id, testid: `${prefix}-option-${option.id}` },
    children: [
      resourceVisual(option.id, kind, project, option.name, "db-resource-picker-option-thumb", { characterIndex }),
      kind === "music" && bgmNeedsDownload(option.id)
        ? el("span", { class: "db-resource-picker-option-label", children: [
          el("span", { text: studioResourceLabel(option.name, option.id) }),
          el("small", { class: "db-resource-picker-option-badge", text: t("받기 필요"), dataset: { testid: `${prefix}-needs-download` } }),
        ] })
        : el("span", { text: studioResourceLabel(option.name, option.id) }),
    ],
    on: { click: onSelect, dblclick: onConfirm },
  });
}

function resourceVisual(
  resourceId: string,
  kind: DatabaseResourcePickerKind,
  project: Project,
  label: string,
  className: string,
  crop: { readonly characterIndex: number }
): HTMLElement {
  if (!resourceId) return el("span", { class: `${className} db-resource-picker-empty`, text: "(없음)" });
  // Selection is not playback. The cinematic sequence preview owns the player.
  // Handle movie identities before the image URL/failure path, including profiles
  // whose source is currently unavailable.
  if (kind === "movie") {
    return el("span", {
      class: className,
      text: "동영상",
      attrs: { "aria-label": `${label} 동영상`, title: resourceId },
    });
  }
  const url = resolveAssetResourceUrl(resourceId, { project });

  if (kind === "music" || kind === "sound") {
    if (className.includes("option-thumb")) {
      const badge = el("span", { class: className, text: kind === "music" ? "BGM" : "SE", attrs: { "aria-hidden": "true" } });
      badge.style.display = "inline-flex";
      badge.style.alignItems = "center";
      badge.style.justifyContent = "center";
      badge.style.fontSize = "11px";
      badge.style.fontWeight = "700";
      badge.style.borderRadius = "6px";
      return badge;
    }
    const view = createAudioResourcePreview();
    view.update(listAudioResources(kind, project).find(entry => entry.id === resourceId));
    releaseAudioPreviewOnRemoval(view);
    return view.element;
  }

  if (!url) return resourceFailureVisual(className, label);

  if (kind === "charset") {
    const source = charsetFrameSource({ characterIndex: crop.characterIndex, direction: "down", pattern: 1 });
    return cropVisual(className, label, url, {
      ...source,
      sheetWidth: CHARSET_SHEET_COLUMNS * CHARSET_FRAME_WIDTH,
      sheetHeight: CHARSET_SHEET_ROWS * CHARSET_FRAME_HEIGHT,
      scale: 1.5,
      // 캐릭셋 원본은 배경이 단색(RTP 는 청록)이고 알파가 없다 — 키아웃하지 않으면
      // 목록 썸네일마다 스프라이트 뒤에 배경 사각형이 그대로 보인다.
      colorKey: true,
    });
  }
  if (kind === "battleCharset") {
    if (charsetBattler(resourceId)) {
      return cropVisual(className, label, url, {
        x: 0,
        y: 0,
        width: 48,
        height: 48,
        sheetWidth: 144,
        sheetHeight: 384,
        scale: className.includes("preview-visual") ? 1.5 : 0.75,
      });
    }
    const partySheet = partyPixelSheet(resourceId);
    if (partySheet) {
      const target = className.includes("preview-visual") ? 72 : 36;
      const scale = target / Math.max(1, partySheet.cell);
      return cropVisual(className, label, url, {
        x: 0,
        y: 0,
        width: partySheet.cell,
        height: partySheet.cell,
        sheetWidth: partySheet.cell * 3,
        sheetHeight: partySheet.cell * partySheet.rows,
        scale,
      });
    }
    if (resourceId === "hero" || isGeneratedBattleActorResource(resourceId)) {
      return cropVisual(className, label, url, {
        x: 0,
        y: 0,
        width: GENERATED_BATTLE_CHARSET_FRAME_WIDTH,
        height: GENERATED_BATTLE_CHARSET_FRAME_HEIGHT,
        sheetWidth: GENERATED_BATTLE_CHARSET_SHEET_WIDTH,
        sheetHeight: GENERATED_BATTLE_CHARSET_SHEET_HEIGHT,
        scale: GENERATED_BATTLE_CHARSET_PREVIEW_SCALE,
      });
    }
  }

  const dimensions = resourceVisualDimensions(className);
  const image = el("img", {
    class: className,
    attrs: {
      alt: `${label} 미리보기`,
      src: url,
      width: String(dimensions.width),
      height: String(dimensions.height),
    },
  });
  image.style.minWidth = `${dimensions.width}px`;
  image.style.minHeight = `${dimensions.height}px`;
  image.addEventListener(
    "error",
    () => {
      image.replaceWith?.(resourceFailureVisual(className, label));
    },
    { once: true }
  );
  return image;
}

function cropVisual(
  className: string,
  label: string,
  url: string,
  source: {
    readonly x: number;
    readonly y: number;
    readonly width: number;
    readonly height: number;
    readonly sheetWidth: number;
    readonly sheetHeight: number;
    readonly scale: number;
    /** 단색 배경 시트(캐릭셋)는 색상 키를 뺀 데이터 URL 로 바꿔 끼운다. */
    readonly colorKey?: boolean;
  }
): HTMLElement {
  const style = [
    `--db-resource-url:url("${url}")`,
    `--db-resource-width:${source.width * source.scale}px`,
    `--db-resource-height:${source.height * source.scale}px`,
    `--db-resource-sheet-width:${source.sheetWidth * source.scale}px`,
    `--db-resource-sheet-height:${source.sheetHeight * source.scale}px`,
    `--db-resource-x:-${source.x * source.scale}px`,
    `--db-resource-y:-${source.y * source.scale}px`,
  ];
  const visual = el("span", {
    class: `${className} db-resource-picker-crop`,
    attrs: {
      "aria-label": `${label} 미리보기`,
      role: "img",
      style: style.join(";"),
    },
  });
  visual.style.minWidth = `${Math.max(1, source.width * source.scale)}px`;
  visual.style.minHeight = `${Math.max(1, source.height * source.scale)}px`;
  const probe = el("img", {
    class: "db-resource-picker-load-probe",
    attrs: { alt: "", "aria-hidden": "true", src: url, width: "1", height: "1" },
  });
  probe.addEventListener("error", () => markDatabaseImageFailed(visual, label), { once: true });
  visual.append(probe);
  if (source.colorKey) applyCropColorKey(visual, url);
  return visual;
}

/**
 * 원본 URL 로 먼저 그리고, 색상 키를 뺀 데이터 URL 이 준비되면 CSS 변수만 갈아 끼운다.
 * 변환 결과는 `transparentColorKeyDataUrl` 이 경로별로 캐시하므로 시트당 한 번만 돈다.
 */
function applyCropColorKey(visual: HTMLElement, url: string): void {
  void transparentColorKeyDataUrl(url)
    .then((dataUrl) => visual.style.setProperty("--db-resource-url", `url("${dataUrl}")`))
    .catch(() => {
      /* 변환 실패는 원본 표시 그대로 둔다 — 미리보기가 사라지는 쪽이 더 나쁘다. */
    });
}

function resourceFailureVisual(className: string, label: string): HTMLElement {
  const dimensions = resourceVisualDimensions(className);
  return databaseImageFailurePlaceholder(className, label, dimensions.width, dimensions.height);
}

function resourceVisualDimensions(className: string): { readonly width: number; readonly height: number } {
  if (className.includes("preview-visual")) return { width: 140, height: 120 };
  return { width: 40, height: 40 };
}

function numberControl(
  label: string,
  testid: string,
  value: number,
  min: number,
  max: number,
  onChange: (value: number) => void
): HTMLElement {
  const input = el("input", {
    attrs: { type: "number", min: String(min), max: String(max) },
    value: String(value),
    dataset: { testid },
  }) as HTMLInputElement;
  input.addEventListener("input", () => onChange(clampIndex(Number(input.value), max)));
  return el("label", { class: "db-resource-picker-index", children: [el("span", { text: label }), input] });
}

function isGeneratedBattleActorResource(resourceId: string): boolean {
  return resourceId.startsWith("generated-actor-") && resourceId.endsWith("-battle");
}

function studioResourceLabel(name: string, id: string): string {
  const raw = (name || id).trim();
  if (/[가-힣]/u.test(raw)) return raw;
  return raw
    .replace(/^generated-[a-z]+-/u, "")
    .replace(/^easyrpg-[a-z]+-/u, "")
    .replaceAll(/[_-]+/gu, " ")
    .replaceAll(/\s+/gu, " ")
    .trim() || raw;
}

function clampIndex(value: number, max: number): number {
  if (!Number.isFinite(value)) return 0;
  return Math.min(max, Math.max(0, Math.trunc(value)));
}

/** Exported for unit tests and list thumbnail reuse. */
export function listDatabaseResourceOptionsForTest(
  kind: DatabaseResourcePickerKind,
  project: Project
): readonly DatabaseResourceOption[] {
  return listDatabaseResourceOptions(kind, project);
}
