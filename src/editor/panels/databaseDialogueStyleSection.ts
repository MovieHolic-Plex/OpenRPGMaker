// 자료집 시스템 「대화창」 — 프로젝트 기본 대화창 스타일 고르기.
//
// 카드마다 게임과 같은 규칙(dialogue.css + dialogueStyles.css)으로 그린 견본 창을 싣는다.
// 기본값(glass)은 저장에서 지운다 — normalizeSystemRecords 와 같은 계약.
// 화자별 모양·목소리는 캐릭터 탭 「대화」 카드, 한 줄 단위는 대사 명령의 「대사 종류」가 맡는다.

import { field, numberField, sliderStepperField, toggleSwitch } from "@/editor/panels/databaseControls";
import { renderDialogueLookSample } from "@/editor/panels/eventEditor/commandPreview";
import {
  BUST_PORTRAIT_PARTNER_SAMPLE_RESOURCE_ID,
  BUST_PORTRAIT_SAMPLE_RESOURCE_ID,
  FULL_PORTRAIT_PARTNER_SAMPLE_RESOURCE_ID,
  FULL_PORTRAIT_SAMPLE_RESOURCE_ID,
  renderFullPortraitStage,
} from "@/editor/panels/fullPortraitStagePreview";
import {
  DEFAULT_DIALOGUE_STYLE_ID,
  DIALOGUE_CONTAINER_DESCRIPTIONS,
  DIALOGUE_CONTAINER_IDS,
  DIALOGUE_CONTAINER_LABELS,
  DIALOGUE_CONTEXTS,
  DIALOGUE_FULL_PORTRAIT_DEFAULTS,
  DIALOGUE_FULL_PORTRAIT_LIMITS,
  DIALOGUE_INLINE_TAGS,
  DIALOGUE_PROJECT_SPEED_LIMITS,
  DIALOGUE_STYLE_IDS,
  DIALOGUE_STYLES,
  normalizeDialogueFullPortraitSettings,
  recommendedDialogueStyleForPreset,
  resolveDialogueFullPortraitLayout,
  resolveDialogueLook,
  resolveDialogueStyleId,
  type DialogueContextId,
  type DialogueStyleId,
} from "@/project/dialogueStyles";
import { FONT_REGISTRY, isFontFamilyId } from "@/project/fontRegistry";
import { CINEMATIC_BUST_PORTRAIT_DEFAULTS, resolveDialogueSystem } from "@/project/dialogueSystem";
import { ensureHighResCinematicBustPlayResolution, ensureHighResFullbodyPlayResolution } from "@/project/playResolution";
import { VN_PRESETS, resolveVnLook } from "@/project/vnLook";
import type { Project } from "@/project/types";
import { el } from "@/util/dom";

export const DIALOGUE_STYLE_SAMPLE_SPEAKER = "마을 사람";
export const DIALOGUE_STYLE_SAMPLE_BODY = "어서 오게, 여행자.\n오늘은 바람이 참 좋구먼.";

const CONTEXT_SAMPLES: readonly { readonly context: DialogueContextId; readonly body: string }[] = [
  { context: "speech", body: "같이 가 줄 거지?" },
  { context: "narration", body: "그날 밤, 마을의 종이 울리지 않았다." },
  { context: "thought", body: "뭔가 숨기고 있어…" },
  { context: "shout", body: "모두 엎드려!" },
  { context: "radio", body: "여기는 본부, 응답하라." },
  { context: "sign", body: "← 북쪽 숲  ·  남쪽 항구 →" },
  { context: "letter", body: "사랑하는 딸에게. 이 편지를 읽을 즈음이면…" },
  { context: "system", body: "자동 저장되었습니다." },
];

export interface DialogueStyleSectionDeps {
  readonly updateSystem: (mutator: (draft: Project) => void) => void;
  readonly fieldset: (title: string, children: readonly HTMLElement[]) => HTMLElement;
  readonly help: (text: string) => HTMLElement;
}

export function dialogueStyleSection(project: Project, deps: DialogueStyleSectionDeps): HTMLElement[] {
  let current = project;
  let showcase = dialogueContextShowcase(project, deps);
  let extras = dialogueExtrasShowcase(project, deps);
  let fullPortrait = dialogueFullPortraitSettings(project, deps);
  const refresh = (patch: Partial<Project["system"]>) => {
    current = { ...current, system: { ...current.system, ...patch } };
    const nextFullPortrait = dialogueFullPortraitSettings(current, deps);
    fullPortrait.replaceWith(nextFullPortrait);
    fullPortrait = nextFullPortrait;
    const nextShowcase = dialogueContextShowcase(current, deps);
    showcase.replaceWith(nextShowcase);
    showcase = nextShowcase;
    const nextExtras = dialogueExtrasShowcase(current, deps);
    extras.replaceWith(nextExtras);
    extras = nextExtras;
  };
  let settings = dialogueTextSettings(project, deps, refresh);
  const gallery = dialogueStyleGallery(project, deps, (style) => {
    const nextPatch: Partial<Project["system"]> = {
      dialogueStyle: style,
      ...(style === "cinematic-bust-veil" ? { portraitStyle: "smooth" as const } : {}),
    };
    refresh(nextPatch);
    if (style === "cinematic-bust-veil") {
      const nextSettings = dialogueTextSettings(current, deps, refresh);
      settings.replaceWith(nextSettings);
      settings = nextSettings;
    }
  });
  const readingToolsLink = dialogueReadingToolsBridge(project, deps);
  return [readingToolsLink, gallery, settings, fullPortrait, showcase, extras];
}

/** 「메뉴·시스템」 탭의 읽기 보조 도구(백로그·오토·스킵·숨기기)와 VN 룩 상태를 요약하고 한 번에 이동한다. */
function dialogueReadingToolsBridge(project: Project, deps: DialogueStyleSectionDeps): HTMLElement {
  const sys = resolveDialogueSystem(project);
  const look = resolveVnLook(project);
  const activeTools = sys
    ? [
        sys.backlog.enabled ? "백로그" : "",
        sys.auto.enabled ? "오토" : "",
        sys.skip.enabled ? "스킵" : "",
        sys.hideButton.enabled ? "숨기기" : "",
      ].filter(Boolean)
    : [];
  const toolsSummary = activeTools.length > 0 ? activeTools.join(" · ") : "사용 안 함";
  const lookSummary = look ? `VN 룩: ${VN_PRESETS[look.preset].label}` : "VN 룩: 꺼짐(아래 기본 스타일 사용)";
  return deps.fieldset("읽기 도구 · VN 룩 연동", [
    el("div", {
      class: "db-system-dialogue-bridge",
      dataset: { testid: "db-system-dialogue-reading-bridge" },
      children: [
        el("span", { text: `대사창 단추: ${toolsSummary} · ${lookSummary}` }),
        el("button", {
          class: "btn small",
          text: "읽기 도구·VN 룩 편집(메뉴·시스템) →",
          attrs: { type: "button" },
          dataset: { testid: "db-system-dialogue-open-menu-system" },
          on: {
            click: () => {
              document.querySelector<HTMLElement>('[data-testid="db-tab-menu-system"]')?.click();
              document.querySelector<HTMLElement>('[data-testid="db-menu-subtab-dialogue"]')?.click();
            },
          },
        }),
      ],
    }),
  ]);
}

/** 글꼴·기본 말 빠르기·구두점 쉼 — 스타일과 따로 정하는 프로젝트 기본. 인물 프로필이 다시 덮을 수 있다. */
function dialogueTextSettings(
  project: Project,
  deps: DialogueStyleSectionDeps,
  refresh: (patch: Partial<Project["system"]>) => void,
): HTMLElement {
  const system = project.system;
  const font = el("select", { dataset: { testid: "db-system-dialogue-font" } }) as HTMLSelectElement;
  font.append(el("option", { text: "대화창 스타일 기본", attrs: { value: "" } }));
  for (const entry of FONT_REGISTRY) font.append(el("option", { text: entry.label, attrs: { value: entry.id } }));
  font.value = system.dialogueFont ?? "";
  font.addEventListener("change", () => {
    const value = font.value;
    deps.updateSystem((draft) => {
      if (isFontFamilyId(value)) draft.system.dialogueFont = value;
      else delete draft.system.dialogueFont;
    });
    refresh({ dialogueFont: isFontFamilyId(value) ? value : undefined });
  });
  const container = el("select", { dataset: { testid: "db-system-dialogue-container" } }) as HTMLSelectElement;
  container.append(
    el("option", { text: "하단 대사 상자 (기본)", attrs: { value: "" } }),
    el("option", { text: "캐릭터 머리 위 말풍선 (게임 전체 통일)", attrs: { value: "balloon" } }),
  );
  container.value = system.dialogueContainer === "balloon" ? "balloon" : "";
  container.addEventListener("change", () => {
    const next = container.value === "balloon" ? "balloon" : undefined;
    deps.updateSystem((draft) => {
      if (next) draft.system.dialogueContainer = next;
      else {
        delete draft.system.dialogueContainer;
        if (draft.gameBlueprint) delete draft.gameBlueprint.dialogueContainer;
      }
    });
    refresh({ dialogueContainer: next });
  });
  const portraitStyle = el("select", { dataset: { testid: "db-system-portrait-style" } }) as HTMLSelectElement;
  portraitStyle.append(
    el("option", { text: "144px 고밀도 도트 (추천 · 기본)", attrs: { value: "pixel-hd" } }),
    el("option", { text: "256px Smooth 일러스트", attrs: { value: "smooth" } }),
  );
  portraitStyle.value = system.portraitStyle === "smooth" ? "smooth" : "pixel-hd";
  portraitStyle.addEventListener("change", () => {
    const next = portraitStyle.value === "smooth" ? "smooth" : undefined;
    deps.updateSystem((draft) => {
      if (next) draft.system.portraitStyle = next;
      else delete draft.system.portraitStyle;
    });
    refresh({ portraitStyle: next });
  });
  return deps.fieldset("대사 글자", [
    deps.help("대사창 글꼴은 편집기 글꼴과 따로입니다. 초상화 화풍을 바꾸면 공용 흉상·전신과 AI 기본 생성이 144px 고밀도 도트 또는 256px Smooth 일러스트로 일괄 전환됩니다."),
    field("기본 대화 방식", container),
    field("초상화 화풍", portraitStyle),
    field("대화창 글꼴", font),
    numberField(
      "기본 말 빠르기 (배)",
      "db-system-dialogue-speed",
      system.dialogueSpeed ?? 1,
      (value) => {
        deps.updateSystem((draft) => {
          if (value === 1) delete draft.system.dialogueSpeed;
          else draft.system.dialogueSpeed = value;
        });
        refresh({ dialogueSpeed: value });
      },
      { min: DIALOGUE_PROJECT_SPEED_LIMITS.min, max: DIALOGUE_PROJECT_SPEED_LIMITS.max, step: 0.1 },
    ),
    toggleSwitch("쉼표·마침표에서 잠깐 쉬기", "db-system-dialogue-punctuation", system.dialoguePunctuationPause !== false, (on) => {
      deps.updateSystem((draft) => {
        if (on) delete draft.system.dialoguePunctuationPause;
        else draft.system.dialoguePunctuationPause = false;
      });
      refresh({ dialoguePunctuationPause: on ? undefined : false });
    }),
  ]);
}

/**
 * 하단 대사창 뒤에 서는 전신 초상의 크기·내림. 슬라이더를 움직이면 견본 화면이 바로 따라온다.
 * 얼굴 표시 명령의 「장면 크기」가 장면마다 이 값에 한 번 더 곱해진다.
 */
function dialogueFullPortraitSettings(project: Project, deps: DialogueStyleSectionDeps): HTMLElement {
  let settings = normalizeDialogueFullPortraitSettings(project.system.dialogueFullPortrait) ?? {};
  const stageHost = el("div", { class: "db-system-dialogue-full-stage", dataset: { testid: "db-system-dialogue-full-stage" } });
  const redraw = (): void => {
    const styleId = resolveDialogueStyleId(project.system.dialogueStyle);
    const isCinematicBust = styleId === "cinematic-bust-veil";
    const isDualVeil = styleId === "dual-fullbody-veil";
    const layoutSource = Object.keys(settings).length > 0
      ? settings
      : isCinematicBust
        ? CINEMATIC_BUST_PORTRAIT_DEFAULTS
        : settings;
    stageHost.replaceChildren(renderFullPortraitStage({
      resourceId: isCinematicBust
        ? BUST_PORTRAIT_SAMPLE_RESOURCE_ID
        : isDualVeil
          ? FULL_PORTRAIT_SAMPLE_RESOURCE_ID
          : "shared-people1-girl-expressions-full-base",
      ...(isCinematicBust
        ? { partnerResourceId: BUST_PORTRAIT_PARTNER_SAMPLE_RESOURCE_ID, cinematicBust: true, position: "right" as const }
        : isDualVeil
          ? { partnerResourceId: FULL_PORTRAIT_PARTNER_SAMPLE_RESOURCE_ID, veil: true }
          : {}),
      layout: resolveDialogueFullPortraitLayout(layoutSource),
      width: 320,
    }));
  };
  const save = (patch: { readonly height?: number; readonly drop?: number }): void => {
    settings = normalizeDialogueFullPortraitSettings({ ...DIALOGUE_FULL_PORTRAIT_DEFAULTS, ...settings, ...patch }) ?? {};
    const next = settings;
    deps.updateSystem((draft) => {
      if (Object.keys(next).length > 0) draft.system.dialogueFullPortrait = { ...next };
      else delete draft.system.dialogueFullPortrait;
    });
    redraw();
  };
  redraw();
  return deps.fieldset("전신 초상", [
    deps.help(
      "얼굴 표시를 전신으로 하면 하단 대사창 뒤에 인물이 크게 섭니다. 크기는 게임 화면 높이 기준이고, "
        + "「아래로 내리기」는 초상 아래쪽을 화면 밖으로 얼마나 내려 자를지입니다. 장면마다 얼굴 표시 명령의 「장면 크기」로 더 키우거나 줄일 수 있습니다.",
    ),
    sliderStepperField(
      "크기 (화면 높이 %)",
      "db-system-dialogue-full-height",
      settings.height ?? DIALOGUE_FULL_PORTRAIT_DEFAULTS.height,
      (height) => save({ height }),
      { ...DIALOGUE_FULL_PORTRAIT_LIMITS.height, step: 5, unit: "%" },
    ),
    sliderStepperField(
      "아래로 내리기 (%)",
      "db-system-dialogue-full-drop",
      settings.drop ?? DIALOGUE_FULL_PORTRAIT_DEFAULTS.drop,
      (drop) => save({ drop }),
      { ...DIALOGUE_FULL_PORTRAIT_LIMITS.drop, step: 1, unit: "%" },
    ),
    stageHost,
  ]);
}

/** 대사 그릇(상자·말풍선·흘림·코너)과 본문 태그 — 고르는 설정이 아니라 대사마다 쓰는 것, 견본만 보인다. */
function dialogueExtrasShowcase(project: Project, deps: DialogueStyleSectionDeps): HTMLElement {
  const containers = el("div", {
    class: "db-system-dialogue-context-grid",
    dataset: { testid: "db-system-dialogue-containers" },
  });
  for (const id of DIALOGUE_CONTAINER_IDS) {
    const look = resolveDialogueLook(project, { container: id });
    containers.append(el("figure", {
      class: "db-system-dialogue-context-card",
      dataset: { testid: `db-system-dialogue-container-${id}` },
      children: [
        renderDialogueLookSample("아린", id === "box" ? "여기서 기다릴게." : "저기 좀 봐!", look),
        el("figcaption", { children: [el("strong", { text: DIALOGUE_CONTAINER_LABELS[id] }), el("span", { text: DIALOGUE_CONTAINER_DESCRIPTIONS[id] })] }),
      ],
    }));
  }
  const tags = el("div", {
    class: "db-system-dialogue-context-grid",
    dataset: { testid: "db-system-dialogue-tags" },
  });
  for (const tag of DIALOGUE_INLINE_TAGS) {
    const visual = tag.id === "shake" || tag.id === "wave" || tag.id === "big" || tag.id === "small" || tag.id === "color";
    tags.append(el("figure", {
      class: "db-system-dialogue-context-card db-system-dialogue-tag-card",
      dataset: { testid: `db-system-dialogue-tag-${tag.id}` },
      children: [
        ...(visual ? [renderDialogueLookSample("아린", tag.sample, resolveDialogueLook(project, {}))] : []),
        el("figcaption", { children: [el("strong", { text: tag.sample }), el("span", { text: tag.description })] }),
      ],
    }));
  }
  return deps.fieldset("대사 그릇 · 본문 태그", [
    deps.help("대사 명령의 「대화창」으로 그릇을 고릅니다. 본문에 [흔들]…[/] 처럼 태그를 쓰면 그 구간만 효과가 붙습니다. 표정 태그 [표정:기쁨] 은 인물 「대화」의 표정 얼굴·음높이·이모트를 부릅니다."),
    containers,
    tags,
  ]);
}

function stateText(id: DialogueStyleId, selected: DialogueStyleId, recommended: DialogueStyleId): string {
  if (id === selected) return "✓ 선택됨";
  return id === recommended ? "장르 추천 · 선택하기" : "선택하기";
}

function statusText(selected: DialogueStyleId, recommended: DialogueStyleId, hasBrief: boolean): string {
  const current = `현재 대화창 · ${DIALOGUE_STYLES[selected].label}`;
  if (!hasBrief) return current;
  if (selected === recommended) return `${current} (기획 장르 추천과 같습니다)`;
  return `${current} · 기획 장르 추천은 「${DIALOGUE_STYLES[recommended].label}」`;
}

function dialogueStyleGallery(
  project: Project,
  deps: DialogueStyleSectionDeps,
  onSelect: (style: DialogueStyleId) => void,
): HTMLElement {
  const saved = resolveDialogueStyleId(project.system.dialogueStyle);
  const presetId = project.gameDesignBrief?.presetId;
  const recommended = recommendedDialogueStyleForPreset(presetId);
  let selected = saved;
  const cards = new Map<DialogueStyleId, HTMLButtonElement>();
  const status = el("p", {
    class: "db-system-menu-skin-description",
    attrs: { role: "status" },
    text: statusText(saved, recommended, Boolean(presetId)),
    dataset: { testid: "db-system-dialogue-style-status" },
  });
  const gallery = el("div", {
    class: "db-system-menu-skin-gallery db-system-dialogue-style-gallery",
    attrs: { role: "group", "aria-label": "대화창 스타일" },
    dataset: { testid: "db-field-system-dialogue-style" },
  });
  for (const id of DIALOGUE_STYLE_IDS) {
    const style = DIALOGUE_STYLES[id];
    const look = resolveDialogueLook(project, { style: id });
    const card = el("button", {
      class: "db-system-menu-skin-card db-system-dialogue-style-card",
      attrs: { type: "button", "aria-pressed": String(id === saved), "aria-label": style.label },
      dataset: { testid: `db-system-dialogue-style-${id}`, recommended: String(id === recommended && Boolean(presetId)) },
      children: [
        renderDialogueLookSample(DIALOGUE_STYLE_SAMPLE_SPEAKER, DIALOGUE_STYLE_SAMPLE_BODY, look),
        el("strong", { text: style.label }),
        el("span", { class: "db-system-menu-skin-card-description", text: `${style.description} ${style.fit}` }),
        el("span", { class: "db-system-menu-skin-card-state", text: stateText(id, saved, presetId ? recommended : saved) }),
      ],
    });
    card.addEventListener("click", () => {
      if (selected === id) return;
      deps.updateSystem((draft) => {
        if (id === DEFAULT_DIALOGUE_STYLE_ID) delete draft.system.dialogueStyle;
        else {
          draft.system.dialogueStyle = id;
          if (id === "dual-fullbody-veil") ensureHighResFullbodyPlayResolution(draft.system);
          else if (id === "cinematic-bust-veil") ensureHighResCinematicBustPlayResolution(draft.system);
        }
      });
      selected = id;
      for (const [key, button] of cards) {
        button.setAttribute("aria-pressed", String(key === id));
        const badge = button.querySelector(".db-system-menu-skin-card-state");
        if (badge) badge.textContent = stateText(key, id, presetId ? recommended : id);
      }
      status.textContent = statusText(id, recommended, Boolean(presetId));
      onSelect(id);
    });
    cards.set(id, card);
    gallery.append(card);
  }
  return deps.fieldset("대화창 스타일", [
    deps.help(
      "게임 전체 대사창의 기본 모양입니다. 스타일마다 어울리는 글꼴과 글자 소리가 함께 정해지며, "
        + "인물마다 다른 이름 색·목소리는 캐릭터 탭의 「대화」에서 덮어쓸 수 있습니다. 다음 테스트 플레이부터 적용됩니다.",
    ),
    status,
    gallery,
  ]);
}

/** 대사 종류는 고르는 설정이 아니라 대사 명령마다 쓰는 것이다 — 여기서는 현재 스타일 위에서 보여만 준다. */
function dialogueContextShowcase(project: Project, deps: DialogueStyleSectionDeps): HTMLElement {
  const grid = el("div", {
    class: "db-system-dialogue-context-grid",
    dataset: { testid: "db-system-dialogue-contexts" },
  });
  for (const sample of CONTEXT_SAMPLES) {
    const context = DIALOGUE_CONTEXTS[sample.context];
    const look = resolveDialogueLook(project, { context: sample.context });
    grid.append(el("figure", {
      class: "db-system-dialogue-context-card",
      dataset: { testid: `db-system-dialogue-context-${sample.context}` },
      children: [
        renderDialogueLookSample("아린", sample.body, look),
        el("figcaption", { children: [el("strong", { text: context.label }), el("span", { text: context.description })] }),
      ],
    }));
  }
  return deps.fieldset("대사 종류", [
    deps.help("대사 명령의 「대사 종류」로 한 줄씩 고릅니다. 내레이션·표지판·편지·안내는 이름과 얼굴을 숨기고, 외침은 창을 흔듭니다. 아래는 지금 고른 스타일 위에서의 모양입니다."),
    grid,
  ]);
}
