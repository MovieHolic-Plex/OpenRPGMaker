// start/firstRun/promptHome.ts
// 첫 사용자(보이는 게임 0개) 시작 화면 — 절제된 사선 블레이드 5종 + 3키워드(무대·주인공·사건) 자유 조합.
// 재방문자(게임 1개 이상)나 「직접 적기」를 누른 사용자는 같은 한 장 안의 프롬프트·내 게임 뷰로 전환한다.
// 문구는 한국어 원문으로 두고 DOM 번역 계층이 바꾼다.
import "./promptHome.css";
import { el } from "@/util/dom";
import { getLocale, LOCALE_NATIVE_NAMES, t } from "@/i18n";
import { startIcon } from "../icons";
import { BRAND_MARK_SVG } from "../brandMark";
import { FIRST_RUN_TEXT_LIMIT } from "./firstRunBrief";
import {
  BLADE_PLACES,
  BLADE_SLOT_ROLES,
  FIRST_RUN_BLADES,
  composeBladeSentence,
  findPlaceStageImage,
  findPlaceTilesetHint,
  getBladeSlotPool,
  getGenrePlaces,
  pickRandomKeyword,
  rollGenreKeywordSlots,
  rollKeywordSlots,
  type BladeMixMode,
  type FirstRunBlade,
  type FirstRunBladeSelection,
} from "./firstRunBlades";
import { BUILTIN_GAMES, type BuiltinGameId } from "../home/builtinGames";
import { createStartCombatModePicker, startCombatDirectiveFor } from "../combatModePicker";
import { buildBladeScene, createBladeLiveController } from "./bladeScene";
import { createStageDiorama } from "./stageInteract";
import { synthesizeHeroPreviewSprite } from "./photoToHeroSprite";
import type { AiStatusSummary } from "../settings/localAgents";
import { MAX_USER_IMAGES } from "@/ai/piAgent/userImages";
import { shrinkReferenceImage } from "./referenceImage";

export const PROMPT_HOME_TESTIDS = {
  root: "first-run-home",
  input: "first-run-input",
  submit: "first-run-submit",
  chip: "first-run-chip",
  locale: "first-run-locale",
  builtin: "first-run-builtin",
  builtinCard: "first-run-builtin-card",
  openFolder: "first-run-open-folder",
  blank: "first-run-blank",
  attach: "first-run-attach",
  attachInput: "first-run-attach-input",
  attachThumb: "first-run-attach-thumb",
  games: "first-run-my-games",
  game: "first-run-game",
  gamesMore: "first-run-my-games-more",
  gameFile: "first-run-open-game-file",
  aiStatus: "first-run-ai-status",
  error: "first-run-error",
  blades: "first-run-blades",
  blade: "first-run-blade",
  sheet: "first-run-blade-sheet",
  slot: "first-run-slot",
  slotInput: "first-run-slot-input",
  slotRoll: "first-run-slot-roll",
  slotLock: "first-run-slot-lock",
  rerollAll: "first-run-reroll-all",
  rerollWild: "first-run-reroll-wild",
  bladeBack: "first-run-blade-back",
  bladeSubmit: "first-run-blade-submit",
  directToggle: "first-run-direct-toggle",
  bladesToggle: "first-run-blades-toggle",
  topBuiltin: "first-run-top-builtin",
  sheetPreview: "first-run-sheet-preview",
  stageBackdrop: "first-run-stage-backdrop",
  stageStrip: "first-run-stage-strip",
  stageCard: "first-run-stage-card",
  stageScopeGenre: "first-run-stage-scope-genre",
  stageScopeAll: "first-run-stage-scope-all",
  heroPhotoInput: "first-run-hero-photo-input",
  heroPhotoBtn: "first-run-hero-photo-btn",
  heroPhotoRemove: "first-run-hero-photo-remove",
  heroPhotoThumb: "first-run-hero-photo-thumb",
  stagePill: "first-run-stage-pill",
} as const;

/** 홈의 「내 게임」 줄에 놓는 카드 수(마지막 칸은 「빈 프로젝트」). 더 있으면 「모두 보기」. */
export const PROMPT_HOME_GAMES = 3;

/** 「내 게임」 줄 한 칸. 그림은 호출부(startScreen)의 coverArt 가 만든다 — 구운 그림이 data-cover-for 로 이 칸에 들어온다. */
export type PromptHomeGame = {
  readonly key: string;
  readonly title: string;
  readonly titleIsDefault?: boolean;
  readonly meta: string;
  readonly cover: HTMLElement;
};

const PAPERCLIP = '<svg viewBox="0 0 16 16" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M13.2 7.6 8.1 12.7a3.3 3.3 0 0 1-4.7-4.7l5.4-5.4a2.2 2.2 0 0 1 3.1 3.1L6.6 11a1.1 1.1 0 0 1-1.6-1.6l4.8-4.8"/></svg>';

export const FIRST_RUN_EXAMPLES = [
  "조선에 떨어진 서양 마법사의 점집 개업기",
  "첫 파트너와 풀숲에서 몬스터를 모으는 모험",
  "10년 만에 사수로 다시 만난 선배와의 오피스 로맨스",
  "폐교에서 하룻밤을 버티는 공포 탈출",
] as const;

export type PromptHomeActions = {
  /** 자유 프롬프트 제출. images: 참고 그림(축소한 data URL, 최대 2장). */
  readonly submit: (text: string, images: readonly string[]) => Promise<void>;
  /** 사선 블레이드 + 3키워드 조합 즉시 제출(런처 LLM 초안 대기 생략). 없으면 submit 으로 폴백. */
  readonly submitBlade?: (selection: FirstRunBladeSelection) => Promise<void>;
  readonly openLocale: () => void;
  readonly builtin: () => void;
  /** 예제 행 — 그 게임을 편집기에서 연다(실행은 편집기 「테스트 실행」). */
  readonly builtinEdit: (id: BuiltinGameId) => void;
  readonly openFolder: () => void;
  readonly blank: () => void;
  /** 「내 게임」 카드 — 그 게임을 편집기에서 연다. */
  readonly openGame?: (key: string) => void;
  /** 「내 게임」 「모두 보기」 — 전체 목록 칸. */
  readonly allGames?: () => void;
  readonly openGameFile?: () => void;
  /** 오른쪽 위 AI 상태 글자 — 누르면 AI 설정. */
  readonly openAi?: () => void;
  /** 오른쪽 위 「⋯」 — 자주 쓰지 않는 것(새로 만들기 피드·에셋 스토어·설정). */
  readonly more?: readonly { readonly label: string; readonly testid: string; readonly run: () => void }[];
};

export type PromptHome = {
  readonly element: HTMLElement;
  focus(): void;
  syncLocale(): void;
  /** 내 게임 줄을 다시 그린다. 빈 배열이면 첫 실행(사선 블레이드) 화면이 된다. */
  setGames(games: readonly PromptHomeGame[], total: number): void;
  setAiStatus(status: AiStatusSummary): void;
  /** 만들기 실패 문구를 입력칸·시트 바로 아래에 둔다. 빈 문자열이면 감춘다. */
  setError(message: string): void;
  /** 오른쪽 상단 끝에 붙일 보조 컨트롤(예: 앱 업데이트 녹색 아이콘). */
  setTrailing(node: HTMLElement | null): void;
};

const SUBMIT_LABEL = "만들기 시작";
const BLADE_SUBMIT_LABEL = "만들기 →";
const BUSY_LABEL = "만드는 중…";

export function createPromptHome(actions: PromptHomeActions): PromptHome {
  let busy = false;
  let totalGames = 0;
  /** 사용자가 명시적으로 뷰를 바꿨는지 — 게임 목록 비동기 로드가 사용자 클릭을 덮지 않게. */
  let manualMode: "blades" | "direct" | null = null;
  let bladesMode = true;
  let activeBladeIdx = 0;
  let sheetOpen = false;
  let slotMixMode: BladeMixMode = "genre";
  let stageStripScope: "genre" | "all" = "genre";
  let hoveredStageImage: string | null = null;
  let hoveredStageMeta: { readonly label: string; readonly worldTag: string } | null = null;
  let heroPhoto: string | null = null;
  let heroPreviewSprite: string | null = null;
  let heroPreviewSeq = 0;
  let slotValues: [string, string, string] = ["", "", ""];
  let slotLocks: [boolean, boolean, boolean] = [false, false, false];

  const input = el("textarea", {
    class: "fr-input",
    attrs: {
      rows: "3", maxlength: String(FIRST_RUN_TEXT_LIMIT), spellcheck: "false",
      placeholder: "예: 회귀한 용사가 마왕의 비서로 취직하는 코믹 RPG", "aria-label": "만들고 싶은 게임",
    },
    dataset: { testid: PROMPT_HOME_TESTIDS.input },
  });
  const submitLabel = el("span", { text: SUBMIT_LABEL });
  const submit = el("button", {
    class: "fr-submit",
    attrs: { type: "button" },
    dataset: { testid: PROMPT_HOME_TESTIDS.submit },
    children: [submitLabel, startIcon("arrow", "fr-icon")],
  });
  let exampleIndex = 0;
  const chips = [el("button", {
    class: "fr-chip",
    attrs: { type: "button", title: "누를 때마다 다른 예시를 입력창에 넣어요" },
    dataset: { testid: `${PROMPT_HOME_TESTIDS.chip}-0` },
    text: "예시 넣기",
    on: { click: () => {
      if (busy) return;
      input.value = t(FIRST_RUN_EXAMPLES[exampleIndex % FIRST_RUN_EXAMPLES.length]!);
      exampleIndex += 1;
      syncSubmit();
      input.focus();
    } },
  })];
  const syncSubmit = (): void => { submit.disabled = busy || input.value.trim() === ""; };

  let images: string[] = [];
  const fileInput = el("input", {
    class: "fr-attach-input",
    attrs: { type: "file", accept: "image/*", multiple: "", tabindex: "-1", "aria-hidden": "true" },
    dataset: { testid: PROMPT_HOME_TESTIDS.attachInput },
  });
  const attach = el("button", {
    class: "fr-attach",
    attrs: { type: "button", "aria-label": "참고 그림 붙이기" },
    dataset: { testid: PROMPT_HOME_TESTIDS.attach },
    children: [el("span", { class: "fr-icon", html: PAPERCLIP, attrs: { "aria-hidden": "true" } }), el("span", { text: "참고 그림" })],
    on: { click: () => { if (!busy && images.length < MAX_USER_IMAGES) fileInput.click(); } },
  });
  const thumbs = el("div", { class: "fr-thumbs" });
  const renderImages = (): void => {
    thumbs.replaceChildren(...images.map((url, index) => el("span", {
      class: "fr-thumb", dataset: { testid: `${PROMPT_HOME_TESTIDS.attachThumb}-${index}` },
      children: [
        el("img", { class: "fr-thumb-img", attrs: { src: url, alt: "", draggable: "false" } }),
        el("button", {
          class: "fr-thumb-remove", attrs: { type: "button", "aria-label": "참고 그림 빼기" },
          html: '<svg viewBox="0 0 16 16" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="m5 5 6 6M11 5l-6 6"/></svg>',
          on: { click: () => { if (busy) return; images = images.filter((_, i) => i !== index); renderImages(); } },
        }),
      ],
    })));
    attach.disabled = busy || images.length >= MAX_USER_IMAGES;
  };
  const addFiles = async (files: readonly File[]): Promise<void> => {
    for (const file of files) {
      if (images.length >= MAX_USER_IMAGES) break;
      if (!file.type.startsWith("image/")) continue;
      try { images = [...images, await shrinkReferenceImage(file)]; }
      catch (error) { console.warn("[start] 참고 그림을 읽지 못했습니다:", error); }
      renderImages();
    }
  };
  fileInput.addEventListener("change", () => {
    const files = [...(fileInput.files ?? [])];
    fileInput.value = "";
    void addFiles(files);
  });
  input.addEventListener("paste", (event) => {
    const files = [...(event.clipboardData?.files ?? [])].filter((file) => file.type.startsWith("image/"));
    if (!files.length || busy) return;
    event.preventDefault();
    void addFiles(files);
  });

  const errorLine = el("p", { class: "cf-error", attrs: { role: "alert", hidden: "" }, dataset: { testid: PROMPT_HOME_TESTIDS.error } });
  const sheetErrorLine = el("p", { class: "fr-sheet-error", attrs: { role: "alert", hidden: "" } });
  const setError = (message: string): void => {
    errorLine.textContent = message;
    errorLine.hidden = message === "";
    sheetErrorLine.textContent = message;
    sheetErrorLine.hidden = message === "";
  };

  const bladeSubmitBtn = el("button", {
    class: "fr-pick-btn",
    attrs: { type: "button" },
    dataset: { testid: PROMPT_HOME_TESTIDS.bladeSubmit },
    text: BLADE_SUBMIT_LABEL,
  });
  const rerollAllBtn = el("button", {
    class: "fr-ghost-pill",
    attrs: { type: "button", title: "장르 안에서 조합 섞기" },
    dataset: { testid: PROMPT_HOME_TESTIDS.rerollAll },
    text: "↻ 조합 섞기",
  });
  const rerollWildBtn = el("button", {
    class: "fr-ghost-pill",
    attrs: { type: "button", title: "장르 경계를 넘어 뜻밖의 조합 뽑기" },
    dataset: { testid: PROMPT_HOME_TESTIDS.rerollWild },
    text: "엉뚱하게 섞기",
  });
  const bladeBackBtn = el("button", {
    class: "fr-ghost-pill is-back",
    attrs: { type: "button", "aria-label": "다른 장르 고르기" },
    dataset: { testid: PROMPT_HOME_TESTIDS.bladeBack },
    text: "← 장르",
  });

  const setBusy = (next: boolean): void => {
    busy = next;
    input.readOnly = next;
    submitLabel.textContent = next ? BUSY_LABEL : SUBMIT_LABEL;
    bladeSubmitBtn.textContent = next ? BUSY_LABEL : BLADE_SUBMIT_LABEL;
    bladeSubmitBtn.disabled = next;
    rerollAllBtn.disabled = next;
    rerollWildBtn.disabled = next;
    bladeBackBtn.disabled = next;
    stageScopeGenreBtn.disabled = next;
    stageScopeAllBtn.disabled = next;
    for (const card of stageStrip.querySelectorAll<HTMLButtonElement>(".fr-stage-card")) card.disabled = next;
    for (const chip of chips) chip.disabled = next;
    for (const slotInput of slotsHost.querySelectorAll<HTMLInputElement>(".fr-slot-input")) slotInput.readOnly = next;
    root.classList.toggle("is-busy", next);
    syncSubmit();
    renderImages();
  };

  const send = (): void => {
    const text = input.value.trim();
    if (busy || !text) return;
    setError("");
    setBusy(true);
    void actions.submit(text, images).finally(() => setBusy(false));
  };
  input.addEventListener("input", syncSubmit);
  input.addEventListener("keydown", (event) => {
    if (event.key !== "Enter" || event.shiftKey || event.isComposing) return;
    event.preventDefault();
    send();
  });
  submit.addEventListener("click", send);
  syncSubmit();

  const submitCurrentBlade = (): void => {
    if (busy) return;
    const blade: FirstRunBlade = FIRST_RUN_BLADES[activeBladeIdx] ?? FIRST_RUN_BLADES[0]!;
    const cleaned: [string, string, string] = [
      slotValues[0].trim(),
      slotValues[1].trim(),
      slotValues[2].trim(),
    ];
    const tilesetHint = findPlaceTilesetHint(cleaned[0]);
    const battleMethod = blade.presetId === "adventure-jrpg" ? bladeCombatPicker.value() : undefined;
    const selection: FirstRunBladeSelection = {
      blade,
      keywords: cleaned,
      ...(tilesetHint ? { tilesetHint } : {}),
      ...(heroPhoto ? { heroPhoto } : {}),
      ...(battleMethod ? { battleMethod } : {}),
    };
    setError("");
    setBusy(true);
    const baseSentence = composeBladeSentence(blade, cleaned);
    const combatDirective = startCombatDirectiveFor(battleMethod);
    const sentenceWithCombat = combatDirective ? `${baseSentence}. ${combatDirective}` : baseSentence;
    const work = actions.submitBlade
      ? actions.submitBlade(selection)
      : actions.submit(sentenceWithCombat, heroPhoto ? [heroPhoto] : []);
    void work.finally(() => setBusy(false));
  };
  bladeSubmitBtn.addEventListener("click", submitCurrentBlade);

  const link = (text: string, testid: string, run: () => void): HTMLButtonElement => el("button", {
    class: "fr-link", attrs: { type: "button" }, dataset: { testid }, text, on: { click: () => { if (!busy) run(); } },
  });

  // ── 상단 막대 ──────────────────────────────────────────────────────────
  const directToggle = el("button", {
    class: "fr-top-action",
    attrs: { type: "button" },
    dataset: { testid: PROMPT_HOME_TESTIDS.directToggle },
    text: "직접 적기",
    on: { click: () => { if (!busy) { manualMode = "direct"; applyMode(); input.focus(); } } },
  });
  const bladesToggle = el("button", {
    class: "fr-top-action",
    attrs: { type: "button" },
    dataset: { testid: PROMPT_HOME_TESTIDS.bladesToggle },
    text: "장르 고르기",
    on: { click: () => { if (!busy) { manualMode = "blades"; closeSheet(false); applyMode(); } } },
  });
  const topBuiltinBtn = el("button", {
    class: "fr-top-action",
    attrs: { type: "button" },
    dataset: { testid: PROMPT_HOME_TESTIDS.topBuiltin },
    text: "예제 보기",
    on: { click: () => { if (!busy) actions.builtin(); } },
  });
  const topBlankBtn = el("button", {
    class: "fr-top-action",
    attrs: { type: "button" },
    text: "빈 프로젝트",
    on: { click: () => { if (!busy) actions.blank(); } },
  });
  const aiStatus = el("button", {
    class: "fr-ai", attrs: { type: "button", hidden: "" }, dataset: { testid: PROMPT_HOME_TESTIDS.aiStatus },
    on: { click: () => { if (!busy) actions.openAi?.(); } },
  });
  const moreItems = actions.more ?? [];
  const menuItem = (label: string, testid: string, run: () => void): HTMLButtonElement => el("button", {
    class: "fr-more-item", attrs: { type: "button", role: "menuitem" }, dataset: { testid }, text: label,
    on: { click: () => { closeMore(); moreButton.focus(); if (!busy) run(); } },
  });
  const fileItems = el("div", { class: "fr-more-group", attrs: { role: "none" } });
  const moreMenu = el("div", { class: "fr-more-menu", attrs: { role: "menu", hidden: "" }, children: [
    fileItems,
    ...moreItems.map((item) => menuItem(item.label, item.testid, item.run)),
  ] });
  const moreButton = el("button", {
    class: "fr-more", attrs: { type: "button", "aria-label": "더 보기", "aria-haspopup": "menu", "aria-expanded": "false" },
    dataset: { testid: "first-run-more" }, text: "⋯",
    on: { click: () => { if (moreMenu.hidden) openMore(); else closeMore(); } },
  });
  const onOutside = (event: Event): void => { if (!moreWrap.contains(event.target as Node)) closeMore(); };
  const onMoreKey = (event: KeyboardEvent): void => { if (event.key === "Escape") { closeMore(); moreButton.focus(); } };
  function openMore(): void {
    moreMenu.hidden = false; moreButton.setAttribute("aria-expanded", "true");
    document.addEventListener("pointerdown", onOutside); document.addEventListener("keydown", onMoreKey);
  }
  function closeMore(): void {
    moreMenu.hidden = true; moreButton.setAttribute("aria-expanded", "false");
    document.removeEventListener("pointerdown", onOutside); document.removeEventListener("keydown", onMoreKey);
  }
  const moreWrap = el("div", { class: "fr-more-wrap", children: [moreButton, moreMenu] });

  // ── 1단계 사선 블레이드 + 2단계 장르 맞춤 3키워드 조합 시트 ──────────────
  const bladeTrack = el("div", { class: "fr-blades-track" });
  const stageBackdropImgA = el("div", { class: "fr-stage-backdrop-img is-front", attrs: { "aria-hidden": "true" } });
  const stageBackdropImgB = el("div", { class: "fr-stage-backdrop-img", attrs: { "aria-hidden": "true" } });
  const stageBackdropAura = el("div", { class: "fr-stage-backdrop-aura", attrs: { "aria-hidden": "true" } });
  const stagePillTag = el("span", { class: "fr-stage-pill-tag" });
  const stagePillName = el("span", { class: "fr-stage-pill-name" });
  const stagePill = el("div", {
    class: "fr-stage-pill",
    attrs: { "aria-hidden": "true" },
    dataset: { testid: PROMPT_HOME_TESTIDS.stagePill },
    children: [el("span", { class: "fr-stage-pill-dot" }), stagePillTag, stagePillName],
  });
  const stageBackdrop = el("div", {
    class: "fr-stage-backdrop",
    attrs: { "aria-hidden": "true" },
    dataset: { testid: PROMPT_HOME_TESTIDS.stageBackdrop },
  });
  const diorama = createStageDiorama(stageBackdrop, stageBackdropImgA, stageBackdropImgB);
  stageBackdrop.append(
    stageBackdropImgA,
    stageBackdropImgB,
    stageBackdropAura,
    el("div", { class: "fr-stage-backdrop-scrim" }),
    diorama.fxCanvas,
    diorama.actorLayer,
    stagePill,
  );
  let pendingReaction: "open" | "stage" | "shuffle" | "wild" | "photo" | undefined;
  const heroPhotoInput = el("input", {
    class: "fr-attach-input",
    attrs: { type: "file", accept: "image/jpeg,image/png,image/webp", tabindex: "-1", "aria-hidden": "true" },
    dataset: { testid: PROMPT_HOME_TESTIDS.heroPhotoInput },
  });
  const refreshHeroPreviewSprite = (photo: string | null, bladeSprite: string): void => {
    heroPreviewSeq += 1;
    const seq = heroPreviewSeq;
    if (!photo) {
      heroPreviewSprite = null;
      return;
    }
    void synthesizeHeroPreviewSprite(photo, bladeSprite).then((generated) => {
      if (seq !== heroPreviewSeq || heroPhoto !== photo || !generated) return;
      heroPreviewSprite = generated;
      if (sheetOpen) renderSlots([], false);
    });
  };
  const loadHeroPhotoFile = async (file: File | undefined): Promise<void> => {
    if (!file || busy || !file.type.startsWith("image/")) return;
    heroPreviewSeq += 1;
    const seq = heroPreviewSeq;
    try {
      const nextPhoto = await shrinkReferenceImage(file);
      if (seq !== heroPreviewSeq) return;
      const blade = FIRST_RUN_BLADES[activeBladeIdx] ?? FIRST_RUN_BLADES[0]!;
      const nextSprite = await synthesizeHeroPreviewSprite(nextPhoto, blade.heroSprite);
      if (seq !== heroPreviewSeq) return;
      heroPhoto = nextPhoto;
      heroPreviewSprite = nextSprite;
      pendingReaction = "photo";
      renderSlots([], false);
    } catch (error) {
      if (seq !== heroPreviewSeq) return;
      console.warn("[start] 주인공 사진을 읽지 못했습니다:", error);
      setError("사진을 읽지 못했어요. PNG·JPG·WebP 이미지로 다시 시도해 주세요.");
    }
  };
  heroPhotoInput.addEventListener("change", () => {
    const chosen = heroPhotoInput.files?.[0];
    heroPhotoInput.value = "";
    void loadHeroPhotoFile(chosen);
  });
  const sheetKicker = el("span", { class: "fr-dir-kicker" });
  const sheetTitle = el("h2", { class: "fr-sheet-title fr-sr-only" });
  const sheetPreviewText = el("span", { class: "fr-sheet-preview-text" });
  const sheetPreviewPhoto = el("span", { class: "fr-sheet-preview-badge", text: "📷 사진 → 도트 주인공", attrs: { hidden: "" } });
  const sheetPreview = el("div", {
    class: "fr-sheet-preview fr-sr-only",
    dataset: { testid: PROMPT_HOME_TESTIDS.sheetPreview },
    children: [sheetPreviewText, sheetPreviewPhoto],
  });
  const stageScopeGenreBtn = el("button", {
    class: "fr-stage-scope is-active",
    attrs: { type: "button", "aria-pressed": "true" },
    dataset: { testid: PROMPT_HOME_TESTIDS.stageScopeGenre },
    text: "추천",
  });
  const stageScopeAllBtn = el("button", {
    class: "fr-stage-scope",
    attrs: { type: "button", "aria-pressed": "false" },
    dataset: { testid: PROMPT_HOME_TESTIDS.stageScopeAll },
    text: `전체 ${BLADE_PLACES.length}`,
  });
  const stageStrip = el("div", {
    class: "fr-stage-strip is-genre",
    attrs: { role: "group", "aria-label": "무대 선택" },
    dataset: { testid: PROMPT_HOME_TESTIDS.stageStrip },
  });
  const stagePicker = el("div", {
    class: "fr-stage-picker",
    children: [
      el("div", { class: "fr-stage-picker-head", children: [
        el("div", { class: "fr-stage-scopes", children: [stageScopeGenreBtn, stageScopeAllBtn] }),
      ] }),
      stageStrip,
    ],
  });
  const synopsisHost = el("div", { class: "fr-dir-synopsis" });
  const heroPodHost = el("aside", { class: "fr-hero-pod", attrs: { "aria-label": "주인공 설정" } });
  const bladeCombatPicker = createStartCombatModePicker("side");
  const sheetCombatHost = el("div", { children: [bladeCombatPicker.element] });
  const slotsHost = el("div", {
    class: "fr-dir-main",
    children: [
      el("div", {
        class: "fr-dir-left",
        children: [
          el("div", { class: "fr-dir-nav", children: [bladeBackBtn, sheetKicker] }),
          sheetTitle,
          synopsisHost,
          el("div", { class: "fr-sheet-actions", children: [rerollAllBtn, rerollWildBtn] }),
          sheetCombatHost,
          sheetPreview,
          sheetErrorLine,
        ],
      }),
      heroPodHost,
    ],
  });
  const sheet = el("section", {
    class: "fr-sheet",
    attrs: { "aria-label": "키워드 조합", "aria-hidden": "true", inert: "" },
    dataset: { testid: PROMPT_HOME_TESTIDS.sheet },
    children: [
      slotsHost,
      heroPhotoInput,
      el("footer", {
        class: "fr-dir-dock",
        children: [
          stagePicker,
          el("div", { class: "fr-dir-dock-cta", children: [bladeSubmitBtn] }),
        ],
      }),
    ],
  });
  sheet.inert = true;
  let sheetOpener: HTMLElement | null = null;

  const bladeNodes: HTMLElement[] = FIRST_RUN_BLADES.map((blade, idx) => {
    const pickBtn = el("button", {
      class: "fr-pick-btn",
      attrs: { type: "button" },
      text: "선택 →",
      on: { click: (event) => {
        event.stopPropagation();
        if (!busy && !sheetOpen) openSheet(idx);
      } },
    });
    const node = el("div", {
      class: `fr-blade${idx === activeBladeIdx ? " is-active" : ""}`,
      attrs: { role: "button", tabindex: "0", "aria-label": blade.title },
      dataset: { testid: `${PROMPT_HOME_TESTIDS.blade}-${blade.id}`, bladeId: blade.id },
      children: [
        el("div", { class: "fr-blade-inner", children: [
          el("div", { class: `fr-blade-art is-${blade.id}`, attrs: { "aria-hidden": "true" } }),
          el("div", { class: "fr-blade-aura", attrs: { "aria-hidden": "true" } }),
          buildBladeScene(blade.id),
          el("div", {
            class: "fr-blade-live-tag",
            attrs: { "aria-hidden": "true" },
            children: [el("span", { class: "fr-blade-live-dot" }), el("span", { text: blade.liveLabel })],
          }),
          el("div", { class: "fr-blade-vignette", attrs: { "aria-hidden": "true" } }),
          el("div", { class: "fr-blade-line", attrs: { "aria-hidden": "true" } }),
          el("div", { class: "fr-blade-spine", attrs: { "aria-hidden": "true" }, children: [el("span", { text: blade.spine })] }),
          el("div", { class: "fr-blade-copy", children: [
            el("div", { class: "fr-blade-copy-left", children: [
              el("span", { class: "fr-blade-kicker", text: blade.kicker }),
              el("h2", { class: "fr-blade-title", text: blade.title }),
              el("p", { class: "fr-blade-desc", text: blade.desc }),
            ] }),
            pickBtn,
          ] }),
        ] }),
      ],
    });
    node.style.setProperty("--fr-blade-tone", blade.tone);
    const art = node.querySelector<HTMLElement>(".fr-blade-art");
    if (art) art.style.backgroundImage = `url("${blade.image}")`;

    node.addEventListener("mouseenter", () => {
      if (busy || sheetOpen || activeBladeIdx === idx) return;
      activeBladeIdx = idx;
      syncBladeActive();
    });
    node.addEventListener("pointermove", (event) => {
      if (busy || sheetOpen || activeBladeIdx !== idx) return;
      const rect = node.getBoundingClientRect();
      if (rect.width <= 0 || rect.height <= 0) return;
      const nx = Math.max(0, Math.min(1, (event.clientX - rect.left) / rect.width));
      const ny = Math.max(0, Math.min(1, (event.clientY - rect.top) / rect.height));
      node.style.setProperty("--fr-mx", `${(nx * 100).toFixed(1)}%`);
      node.style.setProperty("--fr-my", `${(ny * 100).toFixed(1)}%`);
      bladeLive.setPointer(blade.id, nx, ny);
    });
    node.addEventListener("focus", () => {
      if (busy || sheetOpen || activeBladeIdx === idx) return;
      activeBladeIdx = idx;
      syncBladeActive();
    });
    node.addEventListener("click", () => {
      if (busy || sheetOpen) return;
      if (activeBladeIdx !== idx) {
        activeBladeIdx = idx;
        syncBladeActive();
        return;
      }
      openSheet(idx);
    });
    node.addEventListener("keydown", (event) => {
      if (busy || sheetOpen) return;
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        openSheet(idx);
      } else if (event.key === "ArrowRight") {
        event.preventDefault();
        activeBladeIdx = (idx + 1) % FIRST_RUN_BLADES.length;
        syncBladeActive();
        bladeNodes[activeBladeIdx]?.focus();
      } else if (event.key === "ArrowLeft") {
        event.preventDefault();
        activeBladeIdx = (idx - 1 + FIRST_RUN_BLADES.length) % FIRST_RUN_BLADES.length;
        syncBladeActive();
        bladeNodes[activeBladeIdx]?.focus();
      }
    });
    return node;
  });
  bladeTrack.append(...bladeNodes);
  const bladeLive = createBladeLiveController(bladeTrack);

  function syncBladeLive(): void {
    const active = FIRST_RUN_BLADES[activeBladeIdx];
    bladeLive.setActive(bladesMode && !sheetOpen && active ? active.id : null);
  }

  function syncBladeActive(): void {
    bladeNodes.forEach((node, idx) => {
      node.classList.toggle("is-active", idx === activeBladeIdx);
    });
    syncBladeLive();
  }

  function syncStageBackdrop(): void {
    const blade = FIRST_RUN_BLADES[activeBladeIdx] ?? FIRST_RUN_BLADES[0]!;
    const currentPlace = slotValues[0].trim();
    const matched = BLADE_PLACES.find((p) => p.label === currentPlace || t(p.label) === currentPlace);
    const image = sheetOpen ? (hoveredStageImage ?? matched?.stageImage ?? findPlaceStageImage(slotValues[0])) : undefined;
    const pillMeta = hoveredStageMeta ?? (matched ? { label: matched.label, worldTag: matched.worldTag } : null);
    const reaction = pendingReaction;
    pendingReaction = undefined;
    stageBackdrop.style.setProperty("--fr-blade-tone", blade.tone);
    if (image) {
      stageBackdrop.dataset.blade = blade.id;
      stageBackdrop.dataset.stage = image;
      stageBackdrop.classList.add("is-visible");
      bladeTrack.classList.add("has-stage-backdrop");
      diorama.setActive(true);
      diorama.setScene({
        bladeId: blade.id,
        tone: blade.tone,
        heroSprite: heroPreviewSprite ?? blade.heroSprite,
        heroPhoto,
        stageImage: image,
        placeLabel: pillMeta?.label ?? slotValues[0].trim(),
        eventLabel: slotValues[2].trim(),
        ...(reaction ? { reaction } : {}),
      });
      stagePill.classList.remove("is-visible");
    } else {
      delete stageBackdrop.dataset.stage;
      stageBackdrop.classList.remove("is-visible");
      stagePill.classList.remove("is-visible");
      bladeTrack.classList.remove("has-stage-backdrop");
      diorama.setActive(false);
    }
  }

  function renderStageStrip(scrollToActive = false): void {
    const blade = FIRST_RUN_BLADES[activeBladeIdx] ?? FIRST_RUN_BLADES[0]!;
    const genrePlaces = getGenrePlaces(blade.id);
    const currentPlace = slotValues[0].trim();
    const matchesPlace = (label: string): boolean => label === currentPlace || t(label) === currentPlace;
    if (stageStripScope === "genre" && currentPlace && !genrePlaces.some((p) => matchesPlace(p.label)) && BLADE_PLACES.some((p) => matchesPlace(p.label))) {
      stageStripScope = "all";
    }
    const places = stageStripScope === "all" ? BLADE_PLACES : genrePlaces;
    stageScopeGenreBtn.textContent = `추천 ${genrePlaces.length}`;
    stageScopeGenreBtn.classList.toggle("is-active", stageStripScope === "genre");
    stageScopeGenreBtn.setAttribute("aria-pressed", String(stageStripScope === "genre"));
    stageScopeAllBtn.classList.toggle("is-active", stageStripScope === "all");
    stageScopeAllBtn.setAttribute("aria-pressed", String(stageStripScope === "all"));
    stageStrip.classList.toggle("is-all", stageStripScope === "all");
    stageStrip.classList.toggle("is-genre", stageStripScope === "genre");
    stageStrip.style.setProperty("--fr-blade-tone", blade.tone);

    let activeCard: HTMLButtonElement | null = null;
    stageStrip.replaceChildren(...places.map((place) => {
      const selected = matchesPlace(place.label);
      const card = el("button", {
        class: `fr-stage-card${selected ? " is-selected" : ""}`,
        attrs: { type: "button", "aria-pressed": String(selected), title: place.label },
        dataset: { testid: PROMPT_HOME_TESTIDS.stageCard, stageLabel: place.label },
        children: [
          el("img", { class: "fr-stage-card-img", attrs: { src: place.stageImage, alt: "", draggable: "false", decoding: "async" } }),
          el("span", { class: "fr-stage-card-scrim", attrs: { "aria-hidden": "true" } }),
          el("span", { class: "fr-stage-card-tag", text: place.worldTag }),
          el("span", { class: "fr-stage-card-name", text: place.label }),
        ],
        on: {
          mouseenter: () => {
            if (busy || !sheetOpen) return;
            hoveredStageImage = place.stageImage;
            hoveredStageMeta = { label: place.label, worldTag: place.worldTag };
            syncStageBackdrop();
          },
          focus: () => {
            if (busy || !sheetOpen) return;
            hoveredStageImage = place.stageImage;
            hoveredStageMeta = { label: place.label, worldTag: place.worldTag };
            syncStageBackdrop();
          },
          click: () => {
            if (busy) return;
            hoveredStageImage = null;
            hoveredStageMeta = null;
            slotValues[0] = place.label;
            slotLocks[0] = true;
            pendingReaction = "stage";
            renderSlots([0], false);
          },
        },
      });
      if (selected) activeCard = card;
      return card;
    }));
    if (scrollToActive && activeCard) {
      (activeCard as HTMLButtonElement).scrollIntoView?.({ behavior: "smooth", block: "nearest", inline: "center" });
    }
  }

  stageStrip.addEventListener("mouseleave", () => {
    if (hoveredStageImage === null && hoveredStageMeta === null) return;
    hoveredStageImage = null;
    hoveredStageMeta = null;
    syncStageBackdrop();
  });
  stageStrip.addEventListener("focusout", (event) => {
    if (hoveredStageImage === null && hoveredStageMeta === null) return;
    if (!stageStrip.contains(event.relatedTarget as Node | null)) {
      hoveredStageImage = null;
      hoveredStageMeta = null;
      syncStageBackdrop();
    }
  });
  stageScopeGenreBtn.addEventListener("click", () => {
    if (busy || stageStripScope === "genre") return;
    stageStripScope = "genre";
    renderStageStrip(false);
  });
  stageScopeAllBtn.addEventListener("click", () => {
    if (busy || stageStripScope === "all") return;
    stageStripScope = "all";
    renderStageStrip(true);
  });

  function syncSheetPreview(scrollStage = false): void {
    const blade = FIRST_RUN_BLADES[activeBladeIdx] ?? FIRST_RUN_BLADES[0]!;
    sheet.style.setProperty("--fr-blade-tone", blade.tone);
    sheetKicker.textContent = blade.title;
    sheetTitle.textContent = slotValues[2].trim() || blade.title;
    sheetPreviewText.textContent = composeBladeSentence(blade, slotValues);
    sheetPreviewPhoto.hidden = heroPhoto === null;
    rerollAllBtn.classList.toggle("is-active", slotMixMode === "genre");
    rerollWildBtn.classList.toggle("is-active", slotMixMode === "wild");
    renderStageStrip(scrollStage);
    syncStageBackdrop();
  }

  function renderSlots(rollingIndices: readonly number[] = [], scrollStage = rollingIndices.includes(0)): void {
    const active = document.activeElement;
    const focusedTestId = active instanceof HTMLElement && slotsHost.contains(active) ? (active.dataset.testid ?? null) : null;
    const blade = FIRST_RUN_BLADES[activeBladeIdx] ?? FIRST_RUN_BLADES[0]!;
    sheetCombatHost.hidden = blade.presetId !== "adventure-jrpg";

    const makeSlotControl = (idx: 0 | 1 | 2) => {
      const role = BLADE_SLOT_ROLES[idx]!;
      const locked = slotLocks[idx] === true;
      const slotInput = el("input", {
        class: "fr-slot-input",
        value: t(slotValues[idx] ?? ""),
        attrs: { type: "text", maxlength: "40", placeholder: t(role.label), "aria-label": role.label, spellcheck: "false" },
        dataset: { testid: `${PROMPT_HOME_TESTIDS.slotInput}-${role.id}` },
      });
      slotInput.readOnly = busy;
      const lockBtn = el("button", {
        class: "fr-slot-btn is-lock",
        attrs: { type: "button", "aria-label": locked ? "고정 해제" : "고정", "aria-pressed": String(locked) },
        dataset: { testid: `${PROMPT_HOME_TESTIDS.slotLock}-${role.id}` },
        text: locked ? "🔒" : "🔓",
        on: { click: () => {
          if (busy) return;
          slotLocks[idx] = !slotLocks[idx];
          renderSlots([], false);
        } },
      });
      const rollBtn = el("button", {
        class: "fr-slot-btn is-roll",
        attrs: { type: "button", "aria-label": `${role.label} 다시 뽑기` },
        dataset: { testid: `${PROMPT_HOME_TESTIDS.slotRoll}-${role.id}` },
        text: "↻",
        on: { click: () => {
          if (busy) return;
          slotLocks[idx] = false;
          const pool = getBladeSlotPool(blade.id, idx, slotMixMode);
          slotValues[idx] = pickRandomKeyword(pool, slotValues[idx]);
          pendingReaction = idx === 0 ? "stage" : "shuffle";
          renderSlots([idx], idx === 0);
        } },
      });
      const bindInput = (container: HTMLElement): void => {
        slotInput.addEventListener("input", () => {
          slotValues[idx] = slotInput.value;
          if (!slotLocks[idx] && slotInput.value.trim() !== "") {
            slotLocks[idx] = true;
            container.classList.add("is-locked");
            lockBtn.textContent = "🔒";
            lockBtn.setAttribute("aria-pressed", "true");
          }
          syncSheetPreview(false);
        });
        slotInput.addEventListener("keydown", (event) => {
          if (event.key === "Enter" && !event.isComposing) {
            event.preventDefault();
            submitCurrentBlade();
          }
        });
      };
      return { role, locked, slotInput, lockBtn, rollBtn, bindInput };
    };

    // 좌측: 중복 텍스트 제거 — 사건 입력칸 자체가 대형 헤드라인, 아래 무대 1줄만 배치
    const placeCtrl = makeSlotControl(0);
    const eventCtrl = makeSlotControl(2);
    const makeHeadlineSlot = (ctrl: ReturnType<typeof makeSlotControl>): HTMLElement => {
      const wrap = el("div", {
        class: `fr-headline-slot${ctrl.locked ? " is-locked" : ""}${rollingIndices.includes(2) ? " is-rolling" : ""}`,
        dataset: { testid: `${PROMPT_HOME_TESTIDS.slot}-${ctrl.role.id}` },
        children: [
          ctrl.slotInput,
          el("div", { class: "fr-slot-btns", children: [ctrl.rollBtn, ctrl.lockBtn] }),
        ],
      });
      wrap.style.setProperty("--fr-blade-tone", blade.tone);
      ctrl.bindInput(wrap);
      return wrap;
    };
    const makeToken = (ctrl: ReturnType<typeof makeSlotControl>, idx: 0): HTMLElement => {
      const tok = el("div", {
        class: `fr-token${ctrl.locked ? " is-locked" : ""}${rollingIndices.includes(idx) ? " is-rolling" : ""}`,
        dataset: { testid: `${PROMPT_HOME_TESTIDS.slot}-${ctrl.role.id}` },
        children: [
          el("span", { class: "fr-token-role", text: ctrl.role.label }),
          ctrl.slotInput,
          el("div", { class: "fr-slot-btns", children: [ctrl.rollBtn, ctrl.lockBtn] }),
        ],
      });
      tok.style.setProperty("--fr-blade-tone", blade.tone);
      ctrl.bindInput(tok);
      return tok;
    };
    synopsisHost.replaceChildren(
      makeHeadlineSlot(eventCtrl),
      makeToken(placeCtrl, 0),
    );

    // 우측 상단: 프레임리스 주인공 스트립 (거대 글래스 카드·네온 링·레이저 스캔 제거)
    const heroCtrl = makeSlotControl(1);
    const photoActionBtn = el("button", {
      class: "fr-hero-cam-pill",
      attrs: { type: "button", title: "사진을 올리면 char-gen-v2로 24×32 도트 주인공을 자동 제작해요" },
      dataset: { testid: PROMPT_HOME_TESTIDS.heroPhotoBtn },
      text: heroPhoto ? "사진 변경" : "+ 내 사진",
      on: { click: (event) => {
        event.stopPropagation();
        if (!busy) heroPhotoInput.click();
      } },
    });
    const photoRemoveBtn = heroPhoto
      ? el("button", {
        class: "fr-hero-cam-del",
        attrs: { type: "button", "aria-label": "주인공 사진 빼기" },
        dataset: { testid: PROMPT_HOME_TESTIDS.heroPhotoRemove },
        text: "×",
        on: { click: (event) => {
          event.stopPropagation();
          if (!busy) { heroPhoto = null; heroPreviewSprite = null; heroPreviewSeq += 1; renderSlots([], false); }
        } },
      })
      : null;

    const stageVisual = heroPhoto
      ? el("div", {
        class: "fr-hero-stage is-photo",
        attrs: { role: "button", tabindex: "0", title: "클릭하거나 사진을 끌어다 놓아 변경" },
        on: { click: () => { if (!busy) heroPhotoInput.click(); } },
        children: [
          el("div", { class: "fr-hero-pair", children: [
            el("img", { class: "fr-hero-stage-photo", attrs: { src: heroPhoto, alt: "", draggable: "false" }, dataset: { testid: PROMPT_HOME_TESTIDS.heroPhotoThumb } }),
            el("span", { class: "fr-hero-pair-arrow", text: "→", attrs: { "aria-hidden": "true" } }),
            el("img", { class: "fr-hero-stage-sprite is-transformed", attrs: { src: heroPreviewSprite ?? blade.heroSprite, alt: "", draggable: "false" } }),
          ] }),
        ],
      })
      : el("div", {
        class: "fr-hero-stage",
        attrs: { role: "button", tabindex: "0", title: "클릭하거나 사진을 끌어다 놓으면 도트 주인공으로 변신해요" },
        on: { click: () => { if (!busy) heroPhotoInput.click(); } },
        children: [
          el("img", { class: "fr-hero-stage-sprite", attrs: { src: blade.heroSprite, alt: "", draggable: "false" } }),
        ],
      });

    const heroField = el("div", {
      class: `fr-slot is-hero${heroCtrl.locked ? " is-locked" : ""}${rollingIndices.includes(1) ? " is-rolling" : ""}`,
      dataset: { testid: `${PROMPT_HOME_TESTIDS.slot}-hero` },
      children: [
        el("div", { class: "fr-slot-head", children: [
          el("span", { class: "fr-slot-role", text: "주인공" }),
          el("div", { class: "fr-slot-btns", children: [heroCtrl.rollBtn, heroCtrl.lockBtn] }),
        ] }),
        heroCtrl.slotInput,
        el("div", { class: "fr-hero-cam-actions", children: [photoActionBtn, ...(photoRemoveBtn ? [photoRemoveBtn] : [])] }),
      ],
    });
    heroField.style.setProperty("--fr-blade-tone", blade.tone);
    heroCtrl.bindInput(heroField);

    heroPodHost.replaceChildren(stageVisual, heroField);
    heroPodHost.style.setProperty("--fr-blade-tone", blade.tone);

    syncSheetPreview(scrollStage);
    if (focusedTestId) {
      slotsHost.querySelector<HTMLElement>(`[data-testid="${focusedTestId}"]`)?.focus();
    }
  }

  heroPodHost.addEventListener("dragover", (event) => {
    if (busy) return;
    event.preventDefault();
    heroPodHost.classList.add("is-dragover");
  });
  heroPodHost.addEventListener("dragleave", () => { heroPodHost.classList.remove("is-dragover"); });
  heroPodHost.addEventListener("drop", (event) => {
    event.preventDefault();
    heroPodHost.classList.remove("is-dragover");
    const file = [...(event.dataTransfer?.files ?? [])].find((f) => f.type.startsWith("image/"));
    void loadHeroPhotoFile(file);
  });

  function openSheet(idx: number): void {
    const blade = FIRST_RUN_BLADES[idx] ?? FIRST_RUN_BLADES[0]!;
    sheetOpener = document.activeElement instanceof HTMLElement ? document.activeElement : bladeNodes[idx] ?? null;
    activeBladeIdx = idx;
    sheetOpen = true;
    slotMixMode = "genre";
    stageStripScope = "genre";
    hoveredStageImage = null;
    hoveredStageMeta = null;
    slotLocks = [false, false, false];
    slotValues = rollGenreKeywordSlots(blade.id, slotValues, slotLocks);
    syncBladeActive();
    bladesStage.scrollLeft = 0;
    bladeTrack.classList.add("is-locked");
    sheet.inert = false;
    sheet.removeAttribute("inert");
    sheet.classList.add("is-open");
    sheet.setAttribute("aria-hidden", "false");
    setError("");
    if (heroPhoto) refreshHeroPreviewSprite(heroPhoto, blade.heroSprite);
    pendingReaction = "open";
    renderSlots([0, 1, 2]);
  }

  sheet.addEventListener("pointermove", (event) => {
    if (!sheetOpen || busy) return;
    diorama.handlePointerMove(event.clientX, event.clientY);
  });
  sheet.addEventListener("click", (event) => {
    if (!sheetOpen || busy) return;
    const target = event.target as HTMLElement | null;
    if (!target) return;
    if (target.closest(".fr-dir-left, .fr-hero-pod, .fr-dir-dock, button, input, textarea, a")) return;
    diorama.handleStageClick(event.clientX, event.clientY);
  });

  function closeSheet(restoreFocus = true): void {
    const wasOpen = sheetOpen;
    sheetOpen = false;
    hoveredStageImage = null;
    hoveredStageMeta = null;
    bladeTrack.classList.remove("is-locked");
    syncStageBackdrop();
    syncBladeLive();
    sheet.classList.remove("is-open");
    sheet.setAttribute("aria-hidden", "true");
    sheet.inert = true;
    sheet.setAttribute("inert", "");
    setError("");
    if (wasOpen && restoreFocus) {
      const target = sheetOpener && root.contains(sheetOpener) ? sheetOpener : bladeNodes[activeBladeIdx];
      target?.focus();
    }
    sheetOpener = null;
  }

  const rerollAll = (mode: BladeMixMode): void => {
    if (busy) return;
    slotMixMode = mode;
    const blade = FIRST_RUN_BLADES[activeBladeIdx] ?? FIRST_RUN_BLADES[0]!;
    const rolled: number[] = [];
    for (let i = 0; i < 3; i += 1) if (!slotLocks[i]) rolled.push(i);
    slotValues = mode === "genre"
      ? rollGenreKeywordSlots(blade.id, slotValues, slotLocks)
      : rollKeywordSlots(slotValues, slotLocks);
    pendingReaction = mode === "wild" ? "wild" : "shuffle";
    renderSlots(rolled);
  };
  rerollAllBtn.addEventListener("click", () => rerollAll("genre"));
  rerollWildBtn.addEventListener("click", () => rerollAll("wild"));
  bladeBackBtn.addEventListener("click", () => {
    if (!busy) closeSheet();
  });

  const bladesStage = el("section", {
    class: "fr-blades-stage",
    attrs: { "aria-label": "장르 선택" },
    dataset: { testid: PROMPT_HOME_TESTIDS.blades },
    children: [bladeTrack, stageBackdrop, sheet],
  });

  // ── 「내 게임」 줄 · 예제 줄 (기존 홈 뷰) ─────────────────────────────
  const gamesRow = el("div", { class: "fr-games-row" });
  const gamesMore = link("모두 보기", PROMPT_HOME_TESTIDS.gamesMore, () => actions.allGames?.());
  const gamesSection = el("section", { class: "fr-games", attrs: { "aria-labelledby": "fr-games-h", hidden: "" }, dataset: { testid: PROMPT_HOME_TESTIDS.games }, children: [
    el("div", { class: "fr-builtin-head", children: [el("h2", { class: "fr-builtin-title", attrs: { id: "fr-games-h" }, text: "내 게임" }), gamesMore] }),
    gamesRow,
  ] });
  const blankCard = (): HTMLElement => el("button", {
    class: "fr-gcard fr-gcard-new", attrs: { type: "button" }, dataset: { testid: `${PROMPT_HOME_TESTIDS.game}-new` },
    on: { click: () => { if (!busy) actions.blank(); } },
    children: [el("span", { class: "fr-gcard-cov fr-gcard-plus", attrs: { "aria-hidden": "true" }, text: "+" }), el("span", { class: "fr-gcard-name", text: "빈 프로젝트" }), el("span", { class: "fr-gcard-meta", text: "AI 없이 직접 그리기" })],
  });
  const renderLinks = (hasGames: boolean): void => {
    fileItems.replaceChildren(...(hasGames
      ? [menuItem("폴더 열기", PROMPT_HOME_TESTIDS.openFolder, actions.openFolder), ...(actions.openGameFile ? [menuItem("게임 파일 열기", PROMPT_HOME_TESTIDS.gameFile, actions.openGameFile)] : [])]
      : [menuItem("폴더 열기", PROMPT_HOME_TESTIDS.openFolder, actions.openFolder), menuItem("빈 프로젝트", PROMPT_HOME_TESTIDS.blank, actions.blank)]));
  };
  renderLinks(false);
  const localeLabel = el("span", { attrs: { "data-i18n-skip": "" } });
  const syncLocale = (): void => {
    const locale = getLocale();
    localeLabel.textContent = LOCALE_NATIVE_NAMES[locale];
    localeLabel.lang = locale;
    if (sheetOpen) renderSlots([], false);
  };
  syncLocale();

  const mainView = el("main", { class: "fr-main", children: [
    el("h1", { class: "fr-title", text: "어떤 게임을 만들까요?" }),
    el("p", { class: "fr-sub", text: "한 줄로 적으면 AI가 맵·인물·이야기를 지금 바로 만들어요." }),
    el("div", { class: "fr-composer", children: [input, el("div", { class: "fr-composer-foot", children: [attach, thumbs, fileInput, submit] })] }),
    errorLine,
    el("div", { class: "fr-chips", attrs: { role: "group", "aria-label": "예시" }, children: chips }),
    gamesSection,
    el("details", { class: "fr-builtin cf-browse", attrs: { "aria-labelledby": "fr-builtin-h" }, dataset: { testid: "first-run-builtin-toggle" }, children: [
      el("summary", { class: "fr-builtin-head", children: [
        el("h2", { class: "fr-builtin-title", attrs: { id: "fr-builtin-h" }, children: [
          el("span", { text: "예제 열어 보기" }),
          el("span", { class: "fr-builtin-tag", text: "고쳐 보며 배우기" }),
        ] }),
        link("모두 보기", PROMPT_HOME_TESTIDS.builtin, actions.builtin),
      ] }),
      el("div", { class: "fr-builtin-row", children: BUILTIN_GAMES.map((game) => el("button", {
        class: "fr-bcard", attrs: { type: "button", "aria-label": `${game.title} — 편집기에서 열기` },
        dataset: { testid: `${PROMPT_HOME_TESTIDS.builtinCard}-${game.id}` },
        on: { click: () => { if (!busy) actions.builtinEdit(game.id); } },
        children: [
          el("img", { class: "fr-bcard-img", attrs: { src: game.cover, alt: "", decoding: "async", loading: "lazy", draggable: "false" } }),
          el("span", { class: "fr-bcard-text", children: [
            el("span", { class: "fr-bcard-name", text: game.title.split(":")[0]!.trim() }),
            el("span", { class: "fr-bcard-meta", text: game.genre }),
          ] }),
        ],
      })) }),
    ] }),
  ] });

  const trailingSlot = el("span", { attrs: { style: "display:contents" } });
  const root = el("div", { class: "fr-root is-blades", dataset: { testid: PROMPT_HOME_TESTIDS.root }, children: [
    el("header", { class: "fr-top", children: [
      el("div", { class: "fr-top-left", children: [
        el("span", { class: "fr-brand", attrs: { translate: "no" }, children: [el("span", { class: "fr-brand-mark", html: BRAND_MARK_SVG }), el("span", { text: "OPRN Studio" })] }),
      ] }),
      el("div", { class: "fr-top-right", children: [directToggle, bladesToggle, topBuiltinBtn, topBlankBtn, aiStatus, moreWrap, trailingSlot] }),
    ] }),
    bladesStage,
    mainView,
  ] });

  fileItems.before(el("button", {
    class: "fr-more-item fr-locale", attrs: { type: "button", role: "menuitem", "aria-label": "언어" }, dataset: { testid: PROMPT_HOME_TESTIDS.locale },
    on: { click: () => { closeMore(); moreButton.focus(); if (!busy) actions.openLocale(); } },
    children: [startIcon("globe", "fr-icon"), localeLabel],
  }));

  function applyMode(): void {
    bladesMode = manualMode !== null ? manualMode === "blades" : totalGames === 0;
    root.classList.toggle("is-blades", bladesMode);
    directToggle.hidden = !bladesMode;
    topBuiltinBtn.hidden = !bladesMode;
    topBlankBtn.hidden = !bladesMode;
    bladesToggle.hidden = bladesMode;
    directToggle.textContent = totalGames > 0 ? "내 게임" : "직접 적기";
    syncBladeLive();
  }
  applyMode();

  root.addEventListener("keydown", (event) => {
    if (event.key !== "Escape" || busy || event.defaultPrevented) return;
    if (bladesMode && sheetOpen) {
      event.preventDefault();
      closeSheet();
    } else if (!bladesMode && totalGames === 0 && manualMode === "direct") {
      event.preventDefault();
      manualMode = "blades";
      applyMode();
    }
  });

  const setGames = (games: readonly PromptHomeGame[], total: number): void => {
    totalGames = total;
    const has = games.length > 0;
    gamesSection.hidden = total === 0;
    root.classList.toggle("has-games", has);
    gamesMore.hidden = total === 0;
    gamesMore.textContent = `모두 보기 (${total})`;
    gamesRow.replaceChildren(...games.slice(0, PROMPT_HOME_GAMES).map((game, index) => el("button", {
      class: "fr-gcard", attrs: { type: "button" }, dataset: { testid: `${PROMPT_HOME_TESTIDS.game}-${index}` },
      on: { click: () => { if (!busy) actions.openGame?.(game.key); } },
      children: [game.cover, el("span", {
        class: "fr-gcard-name", text: game.title,
        attrs: { title: game.title, ...(game.titleIsDefault ? {} : { "data-i18n-skip": "" }) },
      }), el("span", { class: "fr-gcard-meta", text: game.meta })],
    })), ...(has ? [blankCard()] : []));
    renderLinks(has);
    applyMode();
  };

  const setAiStatus = (status: AiStatusSummary): void => {
    aiStatus.hidden = false;
    aiStatus.dataset.tone = status.tone;
    const label = el("span", { text: status.tone === "ok" ? status.text : "AI 연결" });
    if (status.tone === "ok" && status.model) {
      label.append(" · ", el("bdi", { attrs: { "data-i18n-skip": "" }, text: status.model }));
    }
    aiStatus.replaceChildren(el("span", { class: "fr-ai-dot", attrs: { "aria-hidden": "true" } }), label);
  };

  return {
    element: root,
    focus: () => { if (!bladesMode) input.focus(); },
    syncLocale,
    setGames,
    setAiStatus,
    setError,
    setTrailing: (node) => { trailingSlot.replaceChildren(...(node ? [node] : [])); },
  };
}
