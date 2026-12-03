// AI 설정 전용 모달 — 핵심만 남긴 2탭 구조(AI 연결 · 작업·표시).
// loadAiConfig/saveAiConfig 자동 저장 계약을 유지한다.
import { DEFAULT_BASE_URL, AI_CONFIG_CHANGED_EVENT, loadAiConfig, saveAiConfig, type AiConfig } from "@/ai/llmClient";
import type { RoleModel } from "@/ai/modelRoles";
import { parseOhMyPiProvider } from "@/ai/ohMyPiProviders";
import { DEFAULT_PI_APPLY } from "@/ai/piAgent/executionRoute";
import { isLiveApplyMode, normalizePiApplyMode } from "@/ai/piAgent/applyMode";
import { saveProviderPin } from "@/ai/providerPin";
import { setStoreAutoSearch, storeAutoSearchEnabled } from "@/editor/assetStore/storeHint";
import { formatEditorDate } from "@/i18n";
import { saveEngineChoice } from "@/start/settings/localAgents";
import {
  applyAiFontSize,
  loadAiFontSize,
  saveAiFontSize,
  type AiFontSize,
} from "@/editor/panels/aiPanelLayout";
import { modalCloseButton } from "@/editor/ui/modal";
import { isTopModal, registerModal } from "@/editor/ui/modalStack";
import { el } from "@/util/dom";
import { renderAiAuthSettings } from "./aiAuthSettings";
import { refreshAiConnectionStatus, resetAiConnectionStatusCache } from "./aiConnectionStatus";
import { deckIcon } from "./aiDeckIcons";
import { installAiModalFocus } from "./aiModalFocus";
import { renderAiQuickConnect } from "./aiQuickConnect";
import { AI_SETTINGS_CLOSED_EVENT } from "./aiSettingsEvents";
import { renderAiThreeProviders } from "./aiThreeProviders";
import { installEventEditorCustomSelects } from "./eventEditor/customSelect";

export { AI_SETTINGS_CLOSED_EVENT } from "./aiSettingsEvents";

export type AiSettingsFocus = "first" | "apiKey";

/** 패널이 소유하는 컨트롤을 설정 모달의 한 절로 싣는다. */
export type AiSettingsExtraSection = {
  readonly id: string;
  readonly title: string;
  readonly description: string;
  readonly content: HTMLElement;
};

export type OpenAiSettingsModalOptions = {
  readonly focusTarget?: AiSettingsFocus;
  readonly nativeSelects?: boolean;
  readonly onSaved?: (config: AiConfig) => void;
  readonly onFontSizeChange?: (size: AiFontSize) => void;
  /** 패널 루트 — 글자 크기 즉시 반영용(선택). */
  readonly fontRoot?: HTMLElement | null;
  readonly extraSections?: readonly AiSettingsExtraSection[];
};

let activeAiSettingsClose: (() => void) | null = null;
let panelSettings: (() => OpenAiSettingsModalOptions) | null = null;

/** The single mounted chat panel supplies the same settings context to every entry. */
export function registerAiSettingsPanel(getOptions: () => OpenAiSettingsModalOptions): () => void {
  panelSettings = getOptions;
  return () => {
    if (panelSettings !== getOptions) return;
    closeAiSettingsModal();
    panelSettings = null;
  };
}

export function closeAiSettingsModal(): void {
  if (activeAiSettingsClose) {
    activeAiSettingsClose();
    return;
  }
  document.querySelector("[data-testid='ai-settings-modal']")?.remove();
  notifyAiSettingsClosed();
}

export function notifyAiSettingsClosed(): void {
  if (typeof window === "undefined") return;
  window.dispatchEvent(new CustomEvent(AI_SETTINGS_CLOSED_EVENT));
}

export function openAiSettingsModal(options: OpenAiSettingsModalOptions = {}): HTMLElement {
  closeAiSettingsModal();
  const panelOptions = panelSettings?.();
  const extraSections = options.extraSections ?? panelOptions?.extraSections;
  const form = renderAiSettingsForm({
    onSaved: (config) => {
      panelOptions?.onSaved?.(config);
      options.onSaved?.(config);
    },
    onFontSizeChange: (size) => {
      panelOptions?.onFontSizeChange?.(size);
      options.onFontSizeChange?.(size);
      if (panelOptions?.fontRoot) applyAiFontSize(panelOptions.fontRoot, size);
      if (options.fontRoot) applyAiFontSize(options.fontRoot, size);
    },
    extraSections,
  });

  const closeButton = modalCloseButton("ai-settings-close", () => close(), {
    label: "설정 닫기", testid: "ai-settings-close", icon: deckIcon("x"),
  });

  const titlebar = el("header", {
    class: "ai-settings-titlebar",
    children: [closeButton, el("h2", { text: "AI 설정" })],
  });
  const backdrop = el("div", {
    class: "ai-settings-modal-backdrop",
    attrs: { role: "presentation" },
    dataset: { testid: "ai-settings-modal" },
    children: [
      el("section", {
        class: "ai-settings-window",
        attrs: { role: "dialog", "aria-modal": "true", "aria-label": "AI 설정" },
        children: [
          titlebar,
          el("div", {
            class: "ai-settings-body",
            dataset: { testid: "ai-settings-body" },
            children: [form.element],
          }),
        ],
      }),
    ],
  });

  const customSelects = options.nativeSelects ? undefined : installEventEditorCustomSelects(backdrop);
  const restoreFocus = installAiModalFocus(backdrop);

  const close = registerModal(backdrop, () => {
    customSelects?.dispose();
    form.dispose();
    backdrop.remove();
    if (activeAiSettingsClose === close) activeAiSettingsClose = null;
    restoreFocus();
    notifyAiSettingsClosed();
  });
  activeAiSettingsClose = close;
  backdrop.addEventListener("mousedown", (event) => {
    if (event.target === backdrop && isTopModal(backdrop)) close();
  });
  document.body.append(backdrop);

  if (options.focusTarget === "apiKey") form.focusApiKey();
  else form.focusFirstInput();

  return backdrop;
}

export function renderAiSettingsForm(options: {
  readonly onContinue?: () => void;
  readonly onAdvancedChange?: (open: boolean) => void;
  readonly onSaved?: (config: AiConfig) => void;
  readonly onBackgroundOpacityChange?: (value: number) => void;
  readonly onFontSizeChange?: (size: AiFontSize) => void;
  readonly extraSections?: readonly AiSettingsExtraSection[];
}): {
  element: HTMLElement;
  focusFirstInput: () => void;
  focusApiKey: () => void;
  dispose: () => void;
} {
  const onSaved = options.onSaved ?? (() => undefined);
  const onFontSizeChange = options.onFontSizeChange ?? (() => undefined);

  const savedHint = el("span", {
    class: "ai-config-saved-hint",
    text: "자동 저장",
    attrs: { role: "status", "aria-live": "polite" },
    dataset: { testid: "ai-config-saved-hint" },
  });
  const savedAtText = (): string => `자동 저장됨 · ${formatEditorDate(new Date(), {
    hour: "2-digit",
    minute: "2-digit",
  })}`;

  const patchConfig = (patch: Partial<AiConfig>): void => {
    const next: AiConfig = {
      ...loadAiConfig(),
      ...patch,
      baseUrl: DEFAULT_BASE_URL,
      apiKey: "",
    };
    saveAiConfig(next);
    onSaved(loadAiConfig());
    savedHint.textContent = savedAtText();
  };

  const applySingleModel = (targetProviderId: string, selectedModel: string, effort: RoleModel["thinkingLevel"]): void => {
    const current = loadAiConfig();
    const roleSpec: RoleModel = { provider: targetProviderId, model: selectedModel, thinkingLevel: effort };
    patchConfig({
      providerId: targetProviderId,
      model: selectedModel,
      liteModel: selectedModel,
      ultrabrainProviderId: targetProviderId,
      ultrabrainModel: selectedModel,
      ultrabrainReasoningEffort: effort,
      roleModels: {
        ...current.roleModels,
        vision: roleSpec,
        writer: roleSpec,
        deep: roleSpec,
        build: roleSpec,
      },
      modelSelectionOverrides: {
        ...current.modelSelectionOverrides,
        ultrabrain: true,
        vision: true,
        writer: true,
        deep: true,
        build: true,
      },
    });
  };

  // OAuth 기기 로그인·연결 해제 상태 머신만 재사용하고, 레거시 17개 계정 목록 DOM은 붙이지 않는다.
  const primaryFeedback = el("div", { class: "ai-settings-primary-feedback", attrs: { hidden: "" } });
  const disconnectError = el("p", { class: "ai-auth-error", attrs: { hidden: "", role: "alert" } });
  const authSettings = renderAiAuthSettings(loadAiConfig(), () => undefined, undefined, {
    feedback: primaryFeedback,
    disconnectError,
    onAccount: () => undefined,
  });

  let disposed = false;

  const applyCompatConnection = (endpointId: string, selectedModel: string): void => {
    if (disposed) return;
    saveEngineChoice(null);
    saveProviderPin(endpointId);
    authSettings.selectProvider(endpointId, { focus: false, notify: false });
    applySingleModel(endpointId, selectedModel, "medium");
    resetAiConnectionStatusCache();
    void refreshAiConnectionStatus();
  };

  const threeProviders = renderAiThreeProviders({
    onStartOAuth: (targetId) => authSettings.startProviderLogin(targetId),
    onDisconnectOAuth: (targetId) => authSettings.disconnectProvider(targetId),
    onSelectOAuthProvider: (targetId, selectedModel, effort) => {
      const nextProvider = parseOhMyPiProvider(targetId);
      authSettings.selectProvider(nextProvider, { focus: false, notify: false });
      applySingleModel(nextProvider, selectedModel, effort);
    },
    onConnectedCompat: (endpoint, selectedModel) => {
      applyCompatConnection(endpoint.id, selectedModel);
    },
  });

  const quickConnect = renderAiQuickConnect({
    onConnected: (endpoint, selectedModel) => {
      applyCompatConnection(endpoint.id, selectedModel);
    },
  });

  const customConnect = el("details", {
    class: "ai-settings-alternatives",
    dataset: { testid: "ai-settings-add-account" },
    children: [
      el("summary", {
        class: "ai-settings-row",
        dataset: { testid: "ai-settings-add-account-toggle" },
        children: [rowCopy("API 키 · 커스텀 서버", "OpenRouter 키 또는 OpenAI 호환 서버 연결"), chevron()],
      }),
      el("div", {
        class: "ai-settings-alternative-body",
        children: [quickConnect.element],
      }),
    ],
  }) as HTMLDetailsElement;

  // ── 작업 · 표시 탭 컨트롤 ─────────────────────────────────────────────────
  const initialConfig = loadAiConfig();
  const initialApply = normalizePiApplyMode(initialConfig.piApply ?? DEFAULT_PI_APPLY);
  const initiallyLive = isLiveApplyMode(initialApply);
  let liveApply = initiallyLive ? initialApply : DEFAULT_PI_APPLY;
  let stagedApply = initiallyLive ? "review" : initialApply;

  const applySwitch = settingsSwitch(
    "ai-config-apply-immediately",
    "변경 바로 적용",
    "큰 삭제는 확인한 뒤에 반영해요.",
    initiallyLive,
    (checked) => {
      patchConfig({ piApply: checked ? liveApply : stagedApply });
    },
  );
  const dialoguePolish = settingsSwitch(
    "ai-config-dialogue-polish",
    "완성 후 대사 다듬기",
    "새로 쓴 대사와 설명을 한 번 더 살펴요.",
    initialConfig.dialoguePolishAfterBuild !== false,
    (checked) => {
      patchConfig({ dialoguePolishAfterBuild: checked ? undefined : false });
    },
  );
  const imagePlan = settingsSwitch(
    "ai-config-image-plan",
    "이미지 콘셉트부터 시작",
    "그림을 그리기 전에 콘셉트를 먼저 정해요.",
    initialConfig.imagePlanBuild !== false,
    (checked) => {
      patchConfig({ imagePlanBuild: checked ? undefined : false });
    },
  );
  const storeAutoSearch = settingsSwitch(
    "ai-config-store-auto-search",
    "스토어 에셋 자동 검색",
    "프로젝트에 맞는 캐릭터·오브젝트·타일셋이 없으면 에셋 스토어에서 자동으로 찾아봐요.",
    storeAutoSearchEnabled(),
    (checked) => {
      setStoreAutoSearch(checked);
      savedHint.textContent = savedAtText();
    },
  );

  const fontSizeSelect = el("select", {
    class: "ai-config-select",
    dataset: { testid: "ai-font-size" },
    children: [
      el("option", { attrs: { value: "small" }, text: "작게" }),
      el("option", { attrs: { value: "normal" }, text: "보통" }),
      el("option", { attrs: { value: "large" }, text: "크게" }),
    ],
  }) as HTMLSelectElement;
  fontSizeSelect.value = loadAiFontSize();
  const fontSizeDescription = "채팅 로그, 제안 카드, 도구 로그의 글자 크기입니다. 바꾸면 즉시 적용되고 저장됩니다.";
  const fontSizeRow = settingsRow("글자 크기", fontSizeDescription, fontSizeSelect);
  fontSizeSelect.addEventListener("change", () => {
    const raw = fontSizeSelect.value;
    const size: AiFontSize = raw === "small" || raw === "large" ? raw : "normal";
    saveAiFontSize(size);
    onFontSizeChange(size);
    savedHint.textContent = savedAtText();
  });

  const syncBehaviorFromConfig = (): void => {
    const latest = loadAiConfig();
    const mode = normalizePiApplyMode(latest.piApply ?? DEFAULT_PI_APPLY);
    const live = isLiveApplyMode(mode);
    if (live) liveApply = mode;
    else stagedApply = mode;
    applySwitch.row.setAttribute("aria-checked", String(live));
    dialoguePolish.row.setAttribute("aria-checked", String(latest.dialoguePolishAfterBuild !== false));
    imagePlan.row.setAttribute("aria-checked", String(latest.imagePlanBuild !== false));
    storeAutoSearch.row.setAttribute("aria-checked", String(storeAutoSearchEnabled()));
  };
  const win = typeof window === "undefined" ? undefined : window;
  win?.addEventListener?.(AI_CONFIG_CHANGED_EVENT, syncBehaviorFromConfig);

  // ── 2탭 레이아웃: AI 연결 · 작업/표시 ─────────────────────────────────────
  const panes = {
    account: settingsPane("account", [threeProviders.element, primaryFeedback, disconnectError, customConnect]),
    work: settingsPane("work", [
      settingsSection("behavior", "작업 방식", "", [applySwitch.row, dialoguePolish.row, imagePlan.row, storeAutoSearch.row]),
      settingsSection("display", "표시", "", [fontSizeRow]),
      ...(options.extraSections ?? []).map(section => settingsSection(section.id, section.title, section.description, [section.content])),
    ]),
  };
  type PaneId = keyof typeof panes;
  const tabs: Record<PaneId, HTMLButtonElement> = {
    account: settingsTab("account", "AI 연결", "spark", () => activatePane("account")),
    work: settingsTab("work", "작업 · 표시", "gear", () => activatePane("work")),
  };
  const rail = el("nav", {
    class: "ai-settings-rail",
    attrs: { "aria-label": "AI 설정 메뉴" },
    dataset: { testid: "ai-settings-rail" },
    children: Object.values(tabs),
  });
  const content = el("div", { class: "ai-settings-content", children: [...Object.values(panes), savedHint] });
  let activePane: PaneId = "account";
  function activatePane(id: PaneId): void {
    activePane = id;
    for (const key of Object.keys(panes) as PaneId[]) {
      panes[key].hidden = key !== id;
      if (key === id) tabs[key].setAttribute("aria-current", "page");
      else tabs[key].removeAttribute("aria-current");
    }
    content.scrollTop = 0;
  }
  const form = el("div", {
    class: "ai-config-form ai-settings-form",
    dataset: { testid: "ai-config" },
    children: [rail, content],
  });
  activatePane("account");

  return {
    element: form,
    dispose: () => {
      disposed = true;
      threeProviders.dispose();
      authSettings.dispose();
      win?.removeEventListener?.(AI_CONFIG_CHANGED_EVENT, syncBehaviorFromConfig);
    },
    focusFirstInput: () => tabs[activePane].focus(),
    focusApiKey: () => {
      activatePane("account");
      customConnect.setAttribute("open", "");
      quickConnect.focus();
    },
  };
}

function rowCopy(title: string, description = ""): HTMLElement {
  return el("span", {
    class: "ai-settings-row-copy",
    children: [
      el("span", { text: title }),
      ...(description ? [el("small", { text: description })] : []),
    ],
  });
}

function chevron(): HTMLElement {
  return el("span", { class: "ai-settings-chevron", attrs: { "aria-hidden": "true" } });
}

function settingsSwitch(testid: string, title: string, description: string, initial: boolean, onChange: (checked: boolean) => void) {
  const descriptionId = `${testid}-help`;
  const copy = rowCopy(title, description);
  copy.querySelector("small")?.setAttribute("id", descriptionId);
  const button = el("button", {
    class: "ai-settings-row ai-settings-row-button ai-settings-switch-row",
    attrs: { type: "button", role: "switch", "aria-checked": String(initial), "aria-label": title, "aria-describedby": descriptionId },
    dataset: { testid },
    children: [copy, el("span", { class: "ai-settings-switch", attrs: { "aria-hidden": "true" } })],
  });
  const checked = (): boolean => button.getAttribute("aria-checked") === "true";
  button.addEventListener("click", () => {
    const next = !checked();
    button.setAttribute("aria-checked", String(next));
    onChange(next);
  });
  return { row: button, checked };
}

function settingsTab(id: string, label: string, icon: Parameters<typeof deckIcon>[0], onClick: () => void): HTMLButtonElement {
  return el("button", {
    class: "ai-settings-tab",
    attrs: { type: "button", id: `ai-settings-tab-${id}`, "aria-controls": `ai-settings-pane-${id}` },
    dataset: { testid: `ai-settings-tab-${id}`, pane: id },
    children: [el("span", { class: "ai-settings-nav-icon", children: [deckIcon(icon, { size: 15 })] }), el("span", { text: label })],
    on: { click: onClick },
  });
}

function settingsPane(id: string, children: readonly HTMLElement[]): HTMLElement {
  return el("div", {
    class: "ai-settings-pane",
    attrs: { role: "region", id: `ai-settings-pane-${id}`, "aria-labelledby": `ai-settings-tab-${id}` },
    dataset: { testid: `ai-settings-pane-${id}`, pane: id },
    children,
  });
}

function settingsSection(
  id: string,
  title: string,
  description: string,
  children: readonly HTMLElement[],
): HTMLElement {
  return el("section", {
    class: `ai-settings-section ai-settings-section-${id}`,
    attrs: { "aria-labelledby": `ai-settings-${id}-title` },
    dataset: { testid: `ai-settings-section-${id}`, section: id },
    children: [
      el("header", {
        class: "ai-settings-section-header",
        children: [
          el("h3", { text: title, attrs: { id: `ai-settings-${id}-title` } }),
          ...(description ? [el("p", { text: description })] : []),
        ],
      }),
      el("div", { class: "ai-settings-section-body", children }),
    ],
  });
}

function settingsRow(label: string, description: string, control: HTMLElement): HTMLElement {
  return el("label", {
    class: "ai-config-row",
    children: [
      el("span", { class: "ai-config-row-copy", children: [
        el("span", { class: "ai-config-label", text: label }),
        ...(description ? [el("span", { class: "ai-config-help", text: description })] : []),
      ] }),
      el("span", { class: "ai-config-control", children: [control] }),
    ],
  });
}
