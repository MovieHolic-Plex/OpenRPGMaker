import { parseOpeningStill } from "@/project/openingStill";
import { openingStillReady, prepareOpeningStill } from "./openingStill";
import { resolveAssetResourceUrl } from "@/assets/generatedAssetResourceResolver";
import { applySystemWindowSkinVariable, applyTitleScreenBackground, markClassicWindowSkin } from "@/player/systemGraphics";
import { createTitleRunnersCanvas } from "@/player/titleRunners";
import { createTitleParticlesCanvas } from "@/player/titleParticles";
import { createTitleEffectsCanvas, titleEffectsSignature, updateTitleEffectsCanvas } from "@/player/titleEffects/renderer";
import {
  activeTitleEffects,
  normalizeTitleLogoShine,
  resolveTitleOpeningSequence,
  TITLE_LOGO_SHINE_PERIOD_MS,
  titleTransitionDurationMs,
} from "@/project/titleEffects";
import { defaultTitleScreenSettings } from "@/project/defaults/defaultDatabase";
import type {
  Project,
  TitleBackgroundLayer,
  TitleIntroSettings,
  TitleLogoShine,
  TitleScreenSettings,
} from "@/project/types";
import { el } from "@/util/dom";
import { isEmeraldMonsterStyle } from '@/project/emeraldMonsterStyle';
import { fitTitleSubtitle, fitTitleText, type TitleFit } from "@/player/titleTextFit";
import { pickUiLook, uiLookById } from "@/project/uiLook";
import type { SupportedLocale } from "@/i18n/locale";
import { runtimeUiLocale, runtimeUiText, runtimeUiTextForLocale, type RuntimeUiKey } from "@/player/runtimeUiStrings";
import { auditProjectAssetLicenses } from "@/project/assetLicenseAudit";

const TITLE_SCREEN_LOGICAL_WIDTH = 320;
const TITLE_SCREEN_LOGICAL_HEIGHT = 240;

/**
 * 타이틀 메뉴는 키보드(↑↓ / Z·Enter·Space / X·Esc)와 항목 클릭으로 확정한다.
 */
export type TitleScreenActions = {
  readonly onNewGame: () => void;
  readonly onNewGamePlus?: () => void;
  readonly onResume: () => void;
  readonly onContinue: () => void;
  /** 크레딧(에셋 저작자 표기) 창을 연다. 확정 연출·BGM 정지 없이 타이틀 위에 뜬다. */
  readonly onCredits: () => void;
  readonly onQuit: () => void;
};

export type TitleMenuOptionId = "newGame" | "newGamePlus" | "resume" | "continueGame" | "credits" | "quit";

export type TitleMenuOption = {
  readonly id: TitleMenuOptionId;
  readonly testId: "title-new-game" | "title-new-game-plus" | "title-resume-game" | "title-load-game" | "title-credits" | "title-quit-game";
  readonly elementId:
    | "title-option-new-game"
    | "title-option-new-game-plus"
    | "title-option-resume-game"
    | "title-option-load-game"
    | "title-option-credits"
    | "title-option-quit-game";
  readonly label: string;
};

/** 오토세이브 유무 등 세션 밖 상태. 순수 함수 유지를 위해 호출자가 주입한다. */
export type TitleMenuContext = {
  readonly autosaveAvailable?: boolean;
  /** 클리어 기록이 있고 강하게 다시 하기가 켜졌을 때만 주는 항목 이름. 생략 = 항목 없음. */
  readonly newGamePlusLabel?: string;
  /** intro 등장 연출 재생 여부 — 최초 진입만 true. 생략 = true. 방향키 재렌더는 false 로 넘긴다. */
  readonly playIntro?: boolean;
  /** 설정 서명이 같으면 재사용할 기존 fx 스택(파티클 canvas 상태/rAF 보존). */
  readonly reuseFx?: HTMLElement | null;
  /** 서명이 같으면 재사용할 기존 영역 효과 canvas(WebGL 컨텍스트·rAF 보존). */
  readonly reuseEffects?: HTMLElement | null;
  /** 프로젝트 컨텍스트(런타임 UI 언어·법적 저작자 표기 의무 판정용). 생략 시 한국어 기본·표기 의무 있음(기존 동작 유지). */
  readonly project?: Project;
  /** 명시 로캘(테스트/오버라이드용). */
  readonly locale?: SupportedLocale;
  /** 법적 저작자 표기 의무 명시 오버라이드. 생략 시 project 감사 결과(project 없으면 true). */
  readonly requiresAttribution?: boolean;
};

const DEFAULT_NEW_GAME_LABEL = "새 게임";
const DEFAULT_RESUME_LABEL = "이어하기";
const DEFAULT_CONTINUE_LABEL = "불러오기";
export const DEFAULT_CREDITS_LABEL = "크레딧";
const DEFAULT_QUIT_LABEL = "종료";

function resolveTitleMenuLabel(
  authored: string | undefined,
  koreanFactoryDefault: string,
  locale: SupportedLocale,
  key: RuntimeUiKey,
): string {
  const trimmed = authored?.trim();
  if (!trimmed) return runtimeUiTextForLocale(locale, key);
  if (locale !== "ko" && trimmed === koreanFactoryDefault) {
    return runtimeUiTextForLocale(locale, key);
  }
  return trimmed;
}

/**
 * Visible title options in fixed order New → New Game+ → Resume → Continue → Credits → Quit. newGame is always present.
 * 크레딧은 법적 표기 의무(requiresAttribution)가 있는 에셋을 하나라도 쓰면 숨길 수 없다.
 * 100% 자체 에셋 게임(requiresAttribution === false)에서 제작자가 menuVisibility.credits === false 로 설정한 경우에만 숨김을 허용한다.
 * "이어하기"(resume)는 오토세이브가 실제로 존재하고 menuVisibility.resume !== false 일 때만 노출된다.
 */
export function listTitleMenuOptions(settings: TitleScreenSettings, context?: TitleMenuContext): TitleMenuOption[] {
  const visibility = settings.menuVisibility;
  const locale = context?.locale ?? (context?.project ? runtimeUiLocale(context.project) : "ko");
  const continueLabel = resolveTitleMenuLabel(settings.menuLabels.continueGame, DEFAULT_CONTINUE_LABEL, locale, "title.continueGame");
  const options: TitleMenuOption[] = [
    {
      id: "newGame",
      testId: "title-new-game",
      elementId: "title-option-new-game",
      label: resolveTitleMenuLabel(settings.menuLabels.newGame, DEFAULT_NEW_GAME_LABEL, locale, "title.newGame"),
    },
  ];
  if (context?.newGamePlusLabel) {
    options.push({
      id: "newGamePlus",
      testId: "title-new-game-plus",
      elementId: "title-option-new-game-plus",
      label: context.newGamePlusLabel,
    });
  }
  if (context?.autosaveAvailable === true && visibility?.resume !== false) {
    const resumeAuthored = settings.menuLabels.resume?.trim();
    const resumeFallback = locale === "ko" && /이어/u.test(continueLabel)
      ? runtimeUiTextForLocale(locale, "title.resumeRecent")
      : runtimeUiTextForLocale(locale, "title.resume");
    options.push({
      id: "resume",
      testId: "title-resume-game",
      elementId: "title-option-resume-game",
      // 저자가 불러오기만 「…이어하기」로 바꾼 옛 프로젝트도 두 줄이 같은 말로 뜨지 않게(J34).
      label: resumeAuthored && (locale === "ko" || resumeAuthored !== DEFAULT_RESUME_LABEL)
        ? resumeAuthored
        : resumeFallback,
    });
  }
  if (visibility?.continueGame !== false) {
    options.push({
      id: "continueGame",
      testId: "title-load-game",
      elementId: "title-option-load-game",
      label: continueLabel,
    });
  }
  const requiresAttribution = context?.requiresAttribution
    ?? (context?.project ? auditProjectAssetLicenses(context.project).requiresAttribution : true);
  if (requiresAttribution || visibility?.credits !== false) {
    options.push({
      id: "credits",
      testId: "title-credits",
      elementId: "title-option-credits",
      label: resolveTitleMenuLabel(settings.menuLabels.credits, DEFAULT_CREDITS_LABEL, locale, "title.credits"),
    });
  }
  if (visibility?.quit !== false) {
    options.push({
      id: "quit",
      testId: "title-quit-game",
      elementId: "title-option-quit-game",
      label: resolveTitleMenuLabel(settings.menuLabels.quit, DEFAULT_QUIT_LABEL, locale, "title.quit"),
    });
  }
  return options;
}

/** Clamp selection into the visible list; count is coerced to ≥1. */
export function clampTitleMenuIndex(index: number, count: number): number {
  const safeCount = Math.max(1, count | 0);
  if (!Number.isFinite(index) || index < 0) return 0;
  return Math.min(Math.trunc(index), safeCount - 1);
}

export function focusSelectedTitleOption(title: HTMLElement): void {
  const option = Array.from(title.querySelectorAll<HTMLElement>(".rm-title-menu-button"))
    .find((candidate) => candidate.getAttribute("tabindex") === "0");
  option?.focus({ preventScroll: true });
}

/** Move only the cursor; rebuilding the stage resets background/intro animations and audio. */
export function updateTitleSelection(title: HTMLElement, selectedIndex: number): void {
  const options = Array.from(title.querySelectorAll<HTMLElement>(".rm-title-menu-button"));
  const index = clampTitleMenuIndex(selectedIndex, options.length);
  options.forEach((option, i) => {
    const selected = i === index;
    option.classList.toggle("primary", selected);
    option.classList.toggle("selected", selected);
    option.setAttribute("aria-selected", String(selected));
    option.setAttribute("tabindex", selected ? "0" : "-1");
    if (selected) option.setAttribute("aria-current", "true");
    else option.removeAttribute("aria-current");
  });
  const debug = title.querySelector("[data-testid='title-selection-json']");
  if (debug) debug.textContent = JSON.stringify({ selectedIndex: index });
  focusSelectedTitleOption(title);
}

type TitleLayoutPreset =
  | "crest-center"
  | "parchment-left"
  | "filigree-center"
  | "hanji-right"
  | "brass-right"
  | "terminal-left";

interface TitleLookTheme {
  readonly layout: TitleLayoutPreset;
  readonly defaultLogo: NonNullable<TitleScreenSettings["logoStyle"]>;
  readonly vars: Readonly<Record<string, string>>;
}

/**
 * 장르별 시작(타이틀) UI 테마 — 모든 게임이 같은 좌상단 제목·남색 박스 시작 화면으로 보이지 않도록
 * UI Look 세트마다 레이아웃(중앙 문장·좌측 양피지·우측 한지 인장·우측 황동 계기판·좌측 네온 단말기),
 * 창 재질, 테두리, 선택 커서, 강조색을 구분한다. CSS 예산 래칫 준수를 위해 변수는 TS에서 주입한다.
 */
const TITLE_LOOK_THEMES: Readonly<Record<string, TitleLookTheme>> = {
  kingdom: {
    layout: "crest-center",
    defaultLogo: "metal",
    vars: {
      "--oprn-title-menu-bg": "linear-gradient(180deg, rgba(28, 56, 132, 0.94), rgba(12, 26, 74, 0.96))",
      "--oprn-title-menu-border": "rgba(232, 198, 118, 0.88)",
      "--oprn-title-menu-inner": "rgba(255, 240, 190, 0.28)",
      "--oprn-title-menu-radius": "2px",
      "--oprn-title-menu-ink": "#fff8e4",
      "--oprn-title-menu-muted": "#cfdcf8",
      "--oprn-title-menu-sel-bg": "rgba(242, 200, 96, 0.24)",
      "--oprn-title-menu-sel-ink": "#fff4cc",
      "--oprn-title-menu-accent": "#f6d272",
      "--oprn-title-menu-shadow": "0 4px 16px rgba(4, 10, 32, 0.72)",
      "--oprn-title-menu-text-shadow": "1px 1px 0 rgba(6, 12, 34, 0.92)",
    },
  },
  storybook: {
    layout: "parchment-left",
    defaultLogo: "gold",
    vars: {
      "--oprn-title-menu-bg": "linear-gradient(180deg, rgba(244, 234, 206, 0.96), rgba(226, 208, 168, 0.96))",
      "--oprn-title-menu-border": "rgba(120, 74, 34, 0.92)",
      "--oprn-title-menu-inner": "rgba(168, 116, 56, 0.36)",
      "--oprn-title-menu-radius": "4px",
      "--oprn-title-menu-ink": "#2b1b0e",
      "--oprn-title-menu-muted": "#5a3f26",
      "--oprn-title-menu-sel-bg": "rgba(178, 56, 36, 0.16)",
      "--oprn-title-menu-sel-ink": "#7e1e12",
      "--oprn-title-menu-accent": "#b83a24",
      "--oprn-title-menu-shadow": "0 4px 14px rgba(24, 14, 6, 0.52)",
      "--oprn-title-menu-text-shadow": "none",
    },
  },
  gilded: {
    layout: "filigree-center",
    defaultLogo: "gold",
    vars: {
      "--oprn-title-menu-bg": "linear-gradient(180deg, rgba(20, 18, 28, 0.94), rgba(10, 10, 18, 0.96))",
      "--oprn-title-menu-border": "rgba(232, 194, 108, 0.86)",
      "--oprn-title-menu-inner": "rgba(160, 212, 255, 0.22)",
      "--oprn-title-menu-radius": "0px",
      "--oprn-title-menu-ink": "#fbf2dc",
      "--oprn-title-menu-muted": "#c6c0d4",
      "--oprn-title-menu-sel-bg": "rgba(232, 194, 108, 0.22)",
      "--oprn-title-menu-sel-ink": "#fff5d2",
      "--oprn-title-menu-accent": "#f0c86a",
      "--oprn-title-menu-shadow": "0 4px 18px rgba(0, 0, 0, 0.78)",
      "--oprn-title-menu-text-shadow": "1px 1px 0 rgba(0, 0, 0, 0.9)",
    },
  },
  hanji: {
    layout: "hanji-right",
    defaultLogo: "stone",
    vars: {
      "--oprn-title-menu-bg": "linear-gradient(180deg, rgba(242, 234, 214, 0.96), rgba(228, 216, 188, 0.96))",
      "--oprn-title-menu-border": "rgba(52, 38, 26, 0.92)",
      "--oprn-title-menu-inner": "rgba(180, 52, 36, 0.45)",
      "--oprn-title-menu-radius": "1px",
      "--oprn-title-menu-ink": "#221810",
      "--oprn-title-menu-muted": "#584432",
      "--oprn-title-menu-sel-bg": "rgba(180, 52, 36, 0.15)",
      "--oprn-title-menu-sel-ink": "#942218",
      "--oprn-title-menu-accent": "#b83424",
      "--oprn-title-menu-shadow": "0 4px 14px rgba(18, 12, 8, 0.56)",
      "--oprn-title-menu-text-shadow": "none",
    },
  },
  "ink-night": {
    layout: "hanji-right",
    defaultLogo: "stone",
    vars: {
      "--oprn-title-menu-bg": "linear-gradient(180deg, rgba(22, 20, 26, 0.95), rgba(12, 11, 16, 0.97))",
      "--oprn-title-menu-border": "rgba(210, 174, 108, 0.78)",
      "--oprn-title-menu-inner": "rgba(196, 62, 46, 0.35)",
      "--oprn-title-menu-radius": "1px",
      "--oprn-title-menu-ink": "#f5ecd8",
      "--oprn-title-menu-muted": "#bfb4a0",
      "--oprn-title-menu-sel-bg": "rgba(196, 62, 46, 0.24)",
      "--oprn-title-menu-sel-ink": "#ffe6be",
      "--oprn-title-menu-accent": "#d95b43",
      "--oprn-title-menu-shadow": "0 4px 18px rgba(0, 0, 0, 0.78)",
      "--oprn-title-menu-text-shadow": "1px 1px 0 rgba(0, 0, 0, 0.9)",
    },
  },
  rm2003: {
    layout: "brass-right",
    defaultLogo: "metal",
    vars: {
      "--oprn-title-menu-bg": "linear-gradient(180deg, rgba(16, 56, 66, 0.95), rgba(8, 32, 40, 0.97))",
      "--oprn-title-menu-border": "rgba(218, 162, 86, 0.92)",
      "--oprn-title-menu-inner": "rgba(124, 232, 240, 0.3)",
      "--oprn-title-menu-radius": "2px",
      "--oprn-title-menu-ink": "#f4efe2",
      "--oprn-title-menu-muted": "#b2d6dc",
      "--oprn-title-menu-sel-bg": "rgba(218, 162, 86, 0.24)",
      "--oprn-title-menu-sel-ink": "#ffecc4",
      "--oprn-title-menu-accent": "#eab25e",
      "--oprn-title-menu-shadow": "0 4px 16px rgba(4, 14, 18, 0.76)",
      "--oprn-title-menu-text-shadow": "1px 1px 0 rgba(4, 16, 20, 0.92)",
    },
  },
  terminal: {
    layout: "terminal-left",
    defaultLogo: "glow",
    vars: {
      "--oprn-title-menu-bg": "linear-gradient(180deg, rgba(6, 18, 22, 0.94), rgba(4, 10, 14, 0.97))",
      "--oprn-title-menu-border": "rgba(68, 242, 176, 0.86)",
      "--oprn-title-menu-inner": "rgba(56, 216, 255, 0.28)",
      "--oprn-title-menu-radius": "0px",
      "--oprn-title-menu-ink": "#e4fff4",
      "--oprn-title-menu-muted": "#7fd4b8",
      "--oprn-title-menu-sel-bg": "rgba(68, 242, 176, 0.2)",
      "--oprn-title-menu-sel-ink": "#9cffda",
      "--oprn-title-menu-accent": "#46f0a8",
      "--oprn-title-menu-shadow": "0 0 18px rgba(42, 220, 170, 0.28)",
      "--oprn-title-menu-text-shadow": "0 0 6px rgba(68, 242, 176, 0.55)",
    },
  },
  haunted: {
    layout: "filigree-center",
    defaultLogo: "stone",
    vars: {
      "--oprn-title-menu-bg": "linear-gradient(180deg, rgba(24, 18, 28, 0.94), rgba(12, 9, 16, 0.96))",
      "--oprn-title-menu-border": "rgba(182, 148, 176, 0.7)",
      "--oprn-title-menu-inner": "rgba(168, 62, 72, 0.32)",
      "--oprn-title-menu-radius": "2px",
      "--oprn-title-menu-ink": "#f2ebf4",
      "--oprn-title-menu-muted": "#b4a6bc",
      "--oprn-title-menu-sel-bg": "rgba(176, 62, 78, 0.24)",
      "--oprn-title-menu-sel-ink": "#ffdede",
      "--oprn-title-menu-accent": "#d96b78",
      "--oprn-title-menu-shadow": "0 4px 18px rgba(0, 0, 0, 0.82)",
      "--oprn-title-menu-text-shadow": "1px 1px 0 rgba(0, 0, 0, 0.92)",
    },
  },
  soft: {
    layout: "parchment-left",
    defaultLogo: "plain",
    vars: {
      "--oprn-title-menu-bg": "rgba(250, 252, 255, 0.94)",
      "--oprn-title-menu-border": "rgba(128, 154, 198, 0.72)",
      "--oprn-title-menu-inner": "rgba(255, 255, 255, 0.6)",
      "--oprn-title-menu-radius": "8px",
      "--oprn-title-menu-ink": "#1c2840",
      "--oprn-title-menu-muted": "#566886",
      "--oprn-title-menu-sel-bg": "rgba(72, 128, 224, 0.14)",
      "--oprn-title-menu-sel-ink": "#184ca8",
      "--oprn-title-menu-accent": "#3e7ce0",
      "--oprn-title-menu-shadow": "0 6px 18px rgba(20, 32, 58, 0.24)",
      "--oprn-title-menu-text-shadow": "none",
    },
  },
  cozy: {
    layout: "parchment-left",
    defaultLogo: "plain",
    vars: {
      "--oprn-title-menu-bg": "rgba(254, 248, 236, 0.95)",
      "--oprn-title-menu-border": "rgba(188, 146, 98, 0.78)",
      "--oprn-title-menu-inner": "rgba(255, 255, 255, 0.55)",
      "--oprn-title-menu-radius": "8px",
      "--oprn-title-menu-ink": "#38281c",
      "--oprn-title-menu-muted": "#765d48",
      "--oprn-title-menu-sel-bg": "rgba(218, 134, 72, 0.18)",
      "--oprn-title-menu-sel-ink": "#8c3d16",
      "--oprn-title-menu-accent": "#d47a38",
      "--oprn-title-menu-shadow": "0 5px 16px rgba(48, 30, 14, 0.28)",
      "--oprn-title-menu-text-shadow": "none",
    },
  },
  handheld: {
    layout: "crest-center",
    defaultLogo: "plain",
    vars: {
      "--oprn-title-menu-bg": "rgba(246, 250, 254, 0.96)",
      "--oprn-title-menu-border": "rgba(48, 68, 102, 0.92)",
      "--oprn-title-menu-inner": "rgba(120, 152, 198, 0.35)",
      "--oprn-title-menu-radius": "4px",
      "--oprn-title-menu-ink": "#1a2438",
      "--oprn-title-menu-muted": "#50607c",
      "--oprn-title-menu-sel-bg": "rgba(28, 132, 98, 0.16)",
      "--oprn-title-menu-sel-ink": "#106246",
      "--oprn-title-menu-accent": "#1c8c64",
      "--oprn-title-menu-shadow": "0 4px 14px rgba(10, 18, 34, 0.38)",
      "--oprn-title-menu-text-shadow": "none",
    },
  },
};

function resolveTitleLook(project: Project): { readonly lookId: string; readonly theme?: TitleLookTheme } {
  const explicit = uiLookById(project.system.uiLook)?.id;
  const lookId = explicit ?? pickUiLook(project, project.meta.title || "").look.id;
  return { lookId, theme: TITLE_LOOK_THEMES[lookId] };
}

function usesFactoryTitleLayout(layout: TitleScreenSettings["layout"]): boolean {
  const def = defaultTitleScreenSettings().layout;
  return layout.titleX === def.titleX
    && layout.titleY === def.titleY
    && layout.menuX === def.menuX
    && layout.menuY === def.menuY;
}

function projectHasSnowAtmosphere(project: Project): boolean {
  for (const map of Object.values(project.maps ?? {})) {
    const tileset = map.tilesetId ?? "";
    if (/snow/iu.test(tileset)) return true;
    const climate = map.climate;
    if (climate && climate.mode === "fixed" && climate.weather === "snow") return true;
  }
  return false;
}

export function renderTitleScreen(
  project: Project,
  actions: TitleScreenActions,
  selectedIndex = 0,
  context?: TitleMenuContext,
): HTMLElement {
  const settings = project.system.titleScreen ?? defaultTitleScreenSettings();
  const backgroundResourceId = settings.backgroundResourceId ?? project.system.titleResourceId;
  const options = listTitleMenuOptions(settings, { ...context, project });
  const clampedIndex = clampTitleMenuIndex(selectedIndex, options.length);
  const { lookId, theme } = resolveTitleLook(project);
  const hasExplicitOrSpecializedLook = Boolean(project.system.uiLook)
    || Object.values(project.maps ?? {}).some((m) => Boolean(m.tilesetId && !m.tilesetId.startsWith("beodeul") && m.tilesetId !== "tileset_default"));
  const effectiveLogoStyle = settings.logoStyle ?? (hasExplicitOrSpecializedLook ? theme?.defaultLogo : undefined);
  const layoutPreset = theme && usesFactoryTitleLayout(settings.layout) ? theme.layout : undefined;
  const centeredTitle = layoutPreset === "crest-center" || layoutPreset === "filigree-center";
  // 설원 타일셋/눈 날씨 게임에서 타이틀 파티클이 미설정이면 은은한 눈 파티클을 기본 활성화한다(JRPG R6 03 P1).
  // 저자가 명시적으로 density: 0 을 둔 경우는 끄기 의도로 존중한다.
  const autoSnowParticles = !settings.particles && projectHasSnowAtmosphere(project)
    ? ({ preset: "snow", density: 35 } as const)
    : undefined;
  const effectiveSettings: TitleScreenSettings = effectiveLogoStyle !== settings.logoStyle || autoSnowParticles
    ? {
        ...settings,
        ...(effectiveLogoStyle !== settings.logoStyle ? { logoStyle: effectiveLogoStyle } : {}),
        ...(autoSnowParticles ? { particles: autoSnowParticles } : {}),
      }
    : settings;
  const title = el("div", {
    class: "title-screen rm-title-screen rm-title-screen-editorial",
    dataset: { testid: "title-screen", uiLook: lookId, ...(layoutPreset ? { titleLayout: layoutPreset } : {}) },
  });
  if (theme) {
    for (const [k, v] of Object.entries(theme.vars)) title.style.setProperty(k, v);
  }
  if (isEmeraldMonsterStyle(project)) title.dataset.monsterStyle = 'emerald';
  applyTitleScreenBackground(title, backgroundResourceId, project, {
    fit: effectiveSettings.backgroundFit,
    rendering: effectiveSettings.backgroundRendering,
  });
  // 영역 효과(빛내림·물결·안개…)는 배경 그림을 직접 다시 그리는 WebGL canvas 다.
  // 어두운 막(::before, z1)보다 아래(z0)여야 하므로 fx 스택과 분리해 루트 첫 자식으로 둔다.
  const effects = renderTitleEffectsLayer(effectiveSettings, backgroundResourceId, project, context?.reuseEffects ?? null);
  if (effects) title.append(effects);
  // opening-still:<컷>@<ms> 배경은 그 컷을 한 번 그려야 주소가 생긴다. 아직이면 그린 뒤 배경·효과 층을 다시 단다.
  if (parseOpeningStill(backgroundResourceId) && !openingStillReady(project, backgroundResourceId!)) {
    void prepareOpeningStill(project, backgroundResourceId).then((url) => {
      if (!url || !title.isConnected) return;
      applyTitleScreenBackground(title, backgroundResourceId, project, { fit: effectiveSettings.backgroundFit, rendering: effectiveSettings.backgroundRendering });
      const late = renderTitleEffectsLayer(effectiveSettings, backgroundResourceId, project, title.querySelector<HTMLElement>("[data-testid='title-effects']"));
      if (late && !late.isConnected) title.prepend(late);
    });
  }
  // The full-screen title root owns the key art. Menu chrome consumes the runtime
  // windowskin CSS variable without applying the 9-slice fill over the artwork.
  applyTitleMenuGraphic(title, project);
  // 배경 레이어 + 파티클 fx 스택 — 서명이 같은 재렌더에서는 기존 노드를 그대로 옮겨
  // canvas 상태(rAF/프레임)를 보존한다(방향키 전체 re-render 대응).
  const fx = renderTitleFxStack(effectiveSettings, project, context?.reuseFx ?? null);
  if (fx) title.append(fx);
  const firstEntry = context?.playIntro ?? true;
  // 입장 시퀀스가 있으면 레거시 intro 를 대신한다(둘을 겹치면 등장이 두 번 일어난다).
  const playSequence = firstEntry && effectiveSettings.sequence !== undefined;
  const playIntro = firstEntry && !playSequence && effectiveSettings.intro !== undefined;
  const titleNodes = renderTitleNodes(effectiveSettings, project, centeredTitle);
  if (effectiveSettings.logoStyle) {
    for (const node of titleNodes) node.dataset.logoStyle = effectiveSettings.logoStyle;
    title.dataset.logoStyle = effectiveSettings.logoStyle;
  }
  const titleFit = fitTitleTextNodes(titleNodes, effectiveSettings, centeredTitle);
  if (playIntro) applyTitleIntroToLogoNodes(titleNodes, effectiveSettings.intro);
  title.append(...titleNodes);
  // 조작 안내 줄은 그리지 않는다 — 키아트 하단을 가리고, 메뉴 커서가 이미 선택을 보여 준다.
  // 메뉴 위끝은 로고·부제 아래 — 항목이 늘면(이어하기) 메뉴를 위로 끌어올려 부제를 덮었다(2026-10-25 J28).
  // 부제는 로고 질감이 없어도 제목 아래에 그린다. 그때도 메뉴가 그 줄을 덮지 않게 같은 아래끝을 쓴다.
  const authoredSubtitle = (effectiveSettings.logoSubtitle ?? "").trim().length > 0;
  const authoredTitle = effectiveSettings.title.trim().length > 0 && effectiveSettings.title !== defaultTitleScreenSettings().title;
  const logoBottom = effectiveSettings.logoStyle || authoredSubtitle ? titleBlockBottom(effectiveSettings, titleFit) : undefined;
  const menu = renderMenu(effectiveSettings, options, clampedIndex, false, logoBottom, project, layoutPreset);
  wireTitleOptionClicks(menu, options, actions);
  if (playIntro) applyTitleIntroToMenu(menu, effectiveSettings.intro);
  title.append(menu);
  // 저자가 부제를 적었거나 로고 질감을 고르면, 키아트와 부딪히는 기본 문구 대신 그 부제만 쓴다.
  // 질감을 「기본」으로 둔 채 부제만 적어도 저장은 됐는데 화면에는 「A NEW ADVENTURE」가 남아 있었다.
  if (effectiveSettings.logoStyle || authoredSubtitle) {
    if (authoredSubtitle) title.append(renderTitleLogoSubtitle(effectiveSettings, titleFit, centeredTitle));
  } else if (!authoredTitle) {
    title.append(renderTitleEditorialCopy(project));
  }
  title.append(titleSelectionDebug(clampedIndex));
  const logoAtMs = playSequence ? resolveTitleOpeningSequence(effectiveSettings.sequence ?? {}).logoAtMs : 0;
  applyTitleLogoShine(title, titleNodes, effectiveSettings.logoShine, firstEntry, playSequence ? logoAtMs : 0);
  if (playSequence) applyTitleOpeningSequence(title, titleNodes, menu, effectiveSettings);
  // PRESS START 관문은 처음 들어올 때만. 입장 시퀀스가 있으면 메뉴가 나올 때(menuAtMs) 글자가 뜬다.
  if (effectiveSettings.pressStart && firstEntry) {
    applyTitlePressStart(title, menu, effectiveSettings, playSequence ? resolveTitleOpeningSequence(effectiveSettings.sequence ?? {}).menuAtMs : 0);
  }
  return title;
}

/**
 * 「PRESS START」 관문. 메뉴를 숨기고 글자를 깜빡인다. 첫 키·탭은 메뉴를 고르지 않고 관문만 연다 —
 * 창(capture) 단계에서 받아 멈추므로 플레이어의 타이틀 키 처리(문서 bubble)까지 가지 않는다.
 * 입장 시퀀스가 아직 도는 동안의 키는 시퀀스 건너뛰기 처리가 먼저 먹는다(그 처리기가 먼저 걸려 있다).
 */
function applyTitlePressStart(title: HTMLElement, menu: HTMLElement, settings: TitleScreenSettings, appearAtMs: number): void {
  const gate = settings.pressStart ?? {};
  const blinkMs = gate.blinkMs ?? 1000;
  const prompt = el("div", {
    class: "rm-title-press-start",
    text: gate.text ?? "PRESS START",
    dataset: { testid: "title-press-start" },
    attrs: { "aria-live": "polite" },
  });
  prompt.style.top = logicalY(gate.y ?? Math.min(228, settings.layout.menuY + 18));
  prompt.style.setProperty("--title-press-start-blink", `${blinkMs}ms`);
  if (appearAtMs > 0) prompt.style.animationDelay = `${appearAtMs}ms, ${appearAtMs}ms`;
  title.dataset.pressStart = "waiting";
  menu.classList.add("rm-title-menu-gated");
  title.append(prompt);
  let swallowClick = false;
  const open = (): void => {
    if (title.dataset.pressStart !== "waiting") return;
    title.dataset.pressStart = "open";
    prompt.classList.add("rm-title-press-start-go");
    menu.classList.remove("rm-title-menu-gated");
    menu.classList.add("rm-title-menu-reveal");
    title.dispatchEvent(new CustomEvent("oprn:title-press-start", { bubbles: true }));
    setTimeout(() => prompt.remove(), 420);
    cleanup();
  };
  const sequencePlaying = (): boolean => title.dataset.seqState === "playing";
  const onKey = (event: KeyboardEvent): void => {
    if (!title.isConnected) { cleanup(); return; }
    if (sequencePlaying() || event.repeat || ["Shift", "Control", "Alt", "Meta", "Tab"].includes(event.key)) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    open();
  };
  const onPointer = (event: Event): void => {
    if (sequencePlaying()) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    swallowClick = true;
    open();
  };
  const onClick = (event: Event): void => {
    if (!swallowClick) return;
    swallowClick = false;
    event.preventDefault();
    event.stopImmediatePropagation();
  };
  function cleanup(): void {
    window.removeEventListener("keydown", onKey, true);
    title.removeEventListener("pointerdown", onPointer, true);
    setTimeout(() => title.removeEventListener("click", onClick, true), 800);
  }
  window.addEventListener("keydown", onKey, true);
  title.addEventListener("pointerdown", onPointer, true);
  title.addEventListener("click", onClick, true);
}

const SEQ_ANIMATION_PREFIX = "rm-title-seq";

function seqAnimation(name: string, durationMs: number, delayMs: number, easing = "cubic-bezier(.2,.7,.2,1)"): string {
  return `${SEQ_ANIMATION_PREFIX}-${name} ${Math.max(1, Math.round(durationMs))}ms ${easing} ${Math.max(0, Math.round(delayMs))}ms both`;
}

function appendAnimation(node: HTMLElement, animation: string): void {
  node.style.animation = node.style.animation ? `${node.style.animation}, ${animation}` : animation;
}

/**
 * 입장 시퀀스: 검은 막 → 배경 페이드 + 카메라 밀기 → 빛 쓸기 → 로고 등장 → 메뉴.
 * 모두 CSS 애니메이션이고 이름이 rm-title-seq- 로 시작한다 — 건너뛰기는 그 이름만 finish() 한다.
 * 로고 그래픽은 이미 transform(translate -50%) 을 쓰므로 개별 속성(scale·translate)만 움직인다.
 */
function applyTitleOpeningSequence(
  title: HTMLElement,
  logoNodes: readonly HTMLElement[],
  menu: HTMLElement,
  settings: TitleScreenSettings,
): void {
  const seq = resolveTitleOpeningSequence(settings.sequence ?? {});
  title.classList.add("rm-title-seq");
  title.dataset.seqState = "playing";
  // 카메라 밀기 대상: 효과 canvas·fx 스택. 둘 다 없으면 루트 배경을 복제한 층을 깐다.
  const pushTargets = Array.from(title.querySelectorAll<HTMLElement>(":scope > .rm-title-effects, :scope > .rm-title-fx"));
  if (pushTargets.length === 0 && title.style.backgroundImage) {
    const bg = el("div", { class: "rm-title-seq-bg" });
    for (const prop of ["backgroundImage", "backgroundSize", "backgroundPosition", "backgroundRepeat", "imageRendering"] as const) {
      bg.style[prop] = title.style[prop];
    }
    title.prepend(bg);
    pushTargets.push(bg);
  }
  if (seq.push > 0) {
    for (const node of pushTargets) {
      node.style.setProperty("--seq-push", String(round3(1 + seq.push)));
      appendAnimation(node, seqAnimation("push", seq.fadeMs + seq.logoAtMs, 0, "cubic-bezier(.16,.8,.24,1)"));
    }
  }
  const veil = el("div", { class: "rm-title-seq-veil", attrs: { "aria-hidden": "true" } });
  veil.style.animation = seqAnimation("veil", seq.fadeMs, 0, "ease-out");
  if (seq.sweep) {
    const sweep = el("div", { class: "rm-title-seq-sweep", attrs: { "aria-hidden": "true" } });
    sweep.style.animation = seqAnimation("sweep", 1200, Math.max(0, seq.logoAtMs - 300), "cubic-bezier(.4,0,.2,1)");
    title.append(sweep);
  }
  const revealMs = seq.logoReveal === "wipe" ? 900 : 1000;
  for (const node of logoNodes) {
    appendAnimation(node, seqAnimation(`logo-${seq.logoReveal}`, revealMs, seq.logoAtMs));
  }
  const options = Array.from(menu.querySelectorAll<HTMLElement>(".rm-title-menu-button"));
  menu.style.animation = seqAnimation("fade", 500, seq.menuAtMs, "ease-out");
  for (const [index, option] of options.entries()) {
    option.style.animation = seqAnimation("item", 420, seq.menuAtMs + index * 90);
  }
  for (const extra of title.querySelectorAll<HTMLElement>(":scope > .rm-title-logo-subtitle, :scope > .rm-title-editorial-copy")) {
    extra.style.animation = seqAnimation("fade", 700, seq.logoAtMs + 400, "ease-out");
  }
  title.append(veil);
  wireTitleSequenceSkip(title, seq.menuAtMs + 90 * options.length + 500);
}

/** 첫 입력(키·클릭)은 메뉴를 확정하지 않고 시퀀스만 끝낸다. */
function wireTitleSequenceSkip(title: HTMLElement, totalMs: number): void {
  let done = false;
  let swallowClick = false;
  const finish = (): void => {
    if (done) return;
    done = true;
    title.classList.add("rm-title-seq-skipped");
    for (const animation of title.getAnimations?.({ subtree: true }) ?? []) {
      const name = (animation as CSSAnimation).animationName;
      if (typeof name === "string" && name.startsWith(SEQ_ANIMATION_PREFIX)) {
        try { animation.finish(); } catch { /* 무한 반복은 finish 불가 — 클래스가 대신 멈춘다 */ }
      }
    }
    cleanup();
  };
  const onKey = (event: KeyboardEvent): void => {
    if (!title.isConnected) { cleanup(); return; }
    if (event.repeat || ["Shift", "Control", "Alt", "Meta"].includes(event.key)) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    finish();
  };
  const isVisibleMenuClick = (event: Event): boolean => {
    if (title.dataset.pressStart === "waiting") return false;
    const target = event.target;
    if (!(target instanceof Element)) return false;
    const btn = target.closest(".rm-title-menu-button");
    if (!btn) return false;
    const view = title.ownerDocument?.defaultView;
    const op = view ? parseFloat(view.getComputedStyle(btn).opacity) : NaN;
    return Number.isFinite(op) && op > 0.01;
  };
  const onPointer = (event: Event): void => {
    if (isVisibleMenuClick(event)) {
      finish();
      return;
    }
    event.preventDefault();
    event.stopImmediatePropagation();
    swallowClick = true;
    finish();
  };
  const onClick = (event: Event): void => {
    if (!swallowClick && done) return;
    swallowClick = false;
    event.preventDefault();
    event.stopImmediatePropagation();
    finish();
  };
  const timer = setTimeout(() => {
    done = true;
    cleanup();
  }, totalMs);
  function cleanup(): void {
    clearTimeout(timer);
    window.removeEventListener("keydown", onKey, true);
    title.removeEventListener("pointerdown", onPointer, true);
    // pointerdown 뒤따르는 click 은 pointerup 이후에 오므로 잠시 더 붙여 두고 삼킨다.
    setTimeout(() => title.removeEventListener("click", onClick, true), 800);
    title.dataset.seqState = "done";
  }
  window.addEventListener("keydown", onKey, true);
  title.addEventListener("pointerdown", onPointer, true);
  title.addEventListener("click", onClick, true);
}

/**
 * 로고 반짝임. 생략 = 기존 CSS 반복(하위 호환). none 은 끈다. once 는 최초 진입에만 한 번,
 * loop 는 6초마다. 글자 로고는 배경 그라디언트를, 그림 로고는 로고 모양으로 가린 자식 띠를 움직인다.
 */
function applyTitleLogoShine(
  title: HTMLElement,
  nodes: readonly HTMLElement[],
  shine: TitleLogoShine | undefined,
  firstEntry: boolean,
  delayMs: number,
): void {
  if (shine === undefined) return;
  title.dataset.logoShine = shine;
  if (shine === "none") return;
  const mode = normalizeTitleLogoShine(shine);
  if (mode === "once" && !firstEntry) return;
  const start = firstEntry ? delayMs + 900 : 0;
  const shineAnimation = mode === "once"
    ? `rm-title-logo-shine-once 1400ms ease-in-out ${start}ms 1 both`
    : `rm-title-logo-shine ${TITLE_LOGO_SHINE_PERIOD_MS}ms ease-in-out ${start}ms infinite`;
  for (const node of nodes) {
    if (node.classList.contains("rm-title-screen-logo")) {
      const match = /url\(["']?(.*?)["']?\)/.exec(node.style.backgroundImage);
      if (!match) continue;
      const band = el("span", { class: "rm-title-shine", attrs: { "aria-hidden": "true" } });
      band.style.setProperty("--logo-mask", `url("${match[1]}")`);
      band.style.animation = mode === "once"
        ? `rm-title-shine-band-once 1400ms ease-in-out ${start}ms 1 both`
        : `rm-title-shine-band ${TITLE_LOGO_SHINE_PERIOD_MS}ms ease-in-out ${start}ms infinite`;
      node.append(band);
    } else {
      node.dataset.logoShine = mode;
      appendAnimation(node, shineAnimation);
    }
  }
}

/**
 * 「새 게임」 확정 전환. 루트에 전환 막을 얹고 재생 시간(ms)을 돌려준다.
 * 설정이 없으면 null — 호출자는 기존 짧은 확정 연출을 쓴다.
 */
export function playTitleTransition(title: HTMLElement | null, settings: TitleScreenSettings | undefined): number | null {
  const transition = settings?.transition;
  if (!title || !transition) return null;
  const duration = titleTransitionDurationMs(transition);
  const reduced = typeof window.matchMedia === "function" && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const ms = reduced ? Math.min(duration, 300) : duration;
  title.classList.add("rm-title-transitioning");
  title.dataset.transition = transition.kind;
  title.style.setProperty("--transition-ms", `${ms}ms`);
  const overlay = el("div", {
    class: "rm-title-transition",
    dataset: { kind: transition.kind, testid: "title-transition" },
    attrs: { "aria-hidden": "true" },
  });
  title.append(overlay);
  return ms;
}

/** 영역 효과 canvas. 켜진 효과나 배경 그림이 없으면 null(레거시 DOM 불변). */
export function renderTitleEffectsLayer(
  settings: TitleScreenSettings,
  backgroundResourceId: string | undefined,
  project: Project,
  reuse: HTMLElement | null,
): HTMLElement | null {
  const effects = activeTitleEffects(settings.effects);
  if (!effects.length || !backgroundResourceId) return null;
  const imageUrl = resolveAssetResourceUrl(backgroundResourceId, { project });
  if (!imageUrl) return null;
  const depthResourceId = effects.find((effect) => effect.kind === "parallax")?.depthResourceId;
  const depthUrl = depthResourceId ? resolveAssetResourceUrl(depthResourceId, { project }) ?? undefined : undefined;
  const options = { effects, imageUrl, fit: settings.backgroundFit ?? "stretch", rendering: settings.backgroundRendering ?? 'pixelated', depthUrl };
  const signature = titleEffectsSignature(options);
  if (reuse && reuse.dataset.titleEffectsSignature === signature) return reuse;
  // 같은 그림·맞춤에서 효과 값만 바뀌면 WebGL 문맥을 새로 만들지 않고 값만 바꾼다(편집기 드래그·슬라이더).
  if (
    reuse instanceof HTMLCanvasElement &&
    reuse.dataset.titleEffectsImage === imageUrl &&
    reuse.dataset.titleEffectsFit === options.fit &&
    reuse.dataset.titleEffectsRendering === options.rendering &&
    (reuse.dataset.titleEffectsDepthUrl ?? "") === (depthUrl ?? "") &&
    updateTitleEffectsCanvas(reuse, effects)
  ) {
    reuse.dataset.titleEffectsSignature = signature;
    return reuse;
  }
  const canvas = createTitleEffectsCanvas(options);
  canvas.dataset.titleEffectsSignature = signature;
  canvas.dataset.titleEffectsImage = imageUrl;
  canvas.dataset.titleEffectsFit = options.fit;
  canvas.dataset.titleEffectsRendering = options.rendering;
  if (depthUrl) canvas.dataset.titleEffectsDepthUrl = depthUrl;
  return canvas;
}

/** 제목 글자 크기·줄 수를 화면 폭에 맞춘다(J05 · JRPG R5). 로고 질감 유무와 관계없이 긴 제목이 오른쪽 밖으로 잘리지 않게 한다. */
function fitTitleTextNodes(nodes: readonly HTMLElement[], settings: TitleScreenSettings, centered = false): TitleFit | null {
  const node = nodes.find((candidate) => candidate.dataset.testid === "title-text");
  if (!node) return null;
  const basePx = settings.logoStyle ? 25 : 22;
  const fit = fitTitleText(settings.title, { left: centered ? 16 : settings.layout.titleX, basePx, letterSpacingEm: 0.05, centered });
  node.style.fontSize = `${fit.fontPx}px`;
  // 부제 위치는 제목 높이 = 줄 수 × 글자 크기 × 1.15 로 계산한다 — 다른 규칙이 줄 높이를 1.5 로 덮으면 두 줄 제목이 부제를 덮는다.
  node.style.lineHeight = "1.15";
  // 긴 한글 제목은 white-space: nowrap + width: max-content 에서 오른쪽 끝이 잘렸다(JRPG R5 03·04).
  // 항상 안전한 maxWidth(% 기준) 안에서만 그리고, 두 줄 이상이면 keep-all 줄바꿈을 켠다.
  node.style.whiteSpace = fit.lines > 1 ? "normal" : "nowrap";
  node.style.maxWidth = centered ? "90%" : `min(${fit.availablePx}px, calc(100% - var(--title-left, 0%) - 14px))`;
  node.style.width = fit.lines > 1 ? (centered ? "90%" : `${fit.availablePx}px`) : "auto";
  node.style.textWrap = fit.lines > 1 ? "balance" : "nowrap";
  node.style.wordBreak = "keep-all";
  node.style.overflowWrap = "break-word";
  node.dataset.titleLines = String(fit.lines);
  // 「제목 — 부제」가 두 줄로 접히면 둘째 줄이 「—」로 시작했다(2026-10-25 J28). 줄을 대시 자리에서 끊고 대시는 뺀다.
  const dash = /\s+[—–―-]\s+/u;
  if (fit.lines === 2 && dash.test(settings.title)) {
    const [head, ...rest] = settings.title.split(dash);
    node.textContent = "";
    node.append(head ?? "", node.ownerDocument.createElement("br"), rest.join(" "));
  }
  return fit;
}

function renderTitleLogoSubtitle(settings: TitleScreenSettings, titleFit: TitleFit | null, centered = false): HTMLElement {
  const node = el("div", {
    class: "rm-title-logo-subtitle",
    text: settings.logoSubtitle ?? "",
    dataset: { testid: "title-logo-subtitle", logoStyle: settings.logoStyle ?? "plain" },
  });
  if (centered) {
    node.style.left = "50%";
    node.style.transform = "translateX(-50%)";
    node.style.textAlign = "center";
  } else {
    node.style.left = logicalX(settings.layout.titleX);
  }
  // 제목이 몇 줄이든 그 바로 아래 — 고정 3.4em 은 두 줄 제목과 겹친다. 제목 박스 높이 = 줄 수 × 글자 크기 × 1.15.
  const lines = titleFit?.lines ?? 1;
  const titleHeightPx = titleFit ? Math.round(titleFit.fontPx * 1.15 * lines) : 26;
  node.style.top = `calc(${logicalY(settings.layout.titleY)} + ${titleHeightPx + 4}px)`;
  const fit = fitTitleSubtitle(settings.logoSubtitle ?? "", { left: centered ? 16 : settings.layout.titleX, basePx: 8, baseSpacingEm: 0.32 });
  // 한글 부제에 영문 대문자용 넓은 자간(0.32em)을 주면 가는 획이 흩어져 배경에 묻혔다(장부 assembly #11·#28) — 한글은 0.06em 까지.
  node.style.letterSpacing = `${/[\uac00-\ud7a3]/u.test(settings.logoSubtitle ?? "") ? Math.min(fit.letterSpacingEm, 0.06) : fit.letterSpacingEm}em`;
  node.style.maxWidth = centered ? "88%" : `${fit.availablePx}px`;
  if (fit.lines > 1) {
    node.style.whiteSpace = "normal";
    node.style.lineHeight = "1.35";
  }
  return node;
}

/** fx 스택 재사용 판별용 서명 — 레이어/파티클 저작값이 같으면 DOM 을 다시 만들지 않는다. */
export function titleFxSignature(settings: TitleScreenSettings): string {
  return JSON.stringify({
    layers: settings.backgroundLayers ?? [],
    particles: settings.particles ?? null,
    runners: settings.runners ?? [],
  });
}

/**
 * 배경 레이어 + 파티클 canvas 를 담는 fx 컨테이너. 연출이 하나도 없으면 null
 * (레거시 타이틀 DOM 불변). `reuse` 의 서명이 같으면 그 노드를 그대로 돌려준다.
 */
export function renderTitleFxStack(
  settings: TitleScreenSettings,
  project: Project,
  reuse: HTMLElement | null,
): HTMLElement | null {
  const layers = settings.backgroundLayers ?? [];
  const particles = settings.particles;
  const runners = settings.runners ?? [];
  if (layers.length === 0 && !particles && runners.length === 0) return null;
  const signature = titleFxSignature(settings);
  if (reuse && reuse.dataset?.titleFxSignature === signature) return reuse;
  const fx = el("div", { class: "rm-title-fx", dataset: { testid: "title-fx" } });
  fx.dataset.titleFxSignature = signature;
  fx.append(...renderTitleBackgroundLayers(layers, project));
  if (particles) fx.append(createTitleParticlesCanvas(particles));
  if (runners.length > 0) fx.append(createTitleRunnersCanvas(runners, project));
  return fx;
}

/** 레이어 스택 렌더 — 순서 보존, 속도는 인라인 CSS 변수/애니메이션으로 주입. */
export function renderTitleBackgroundLayers(
  layers: readonly TitleBackgroundLayer[],
  project: Project,
): HTMLElement[] {
  return layers.map((layer, index) => {
    const node = el("div", {
      class: "rm-title-bg-layer",
      dataset: {
        testid: "title-bg-layer",
        titleLayerResource: layer.resourceId,
        titleLayerIndex: String(index),
      },
    });
    const url = resolveAssetResourceUrl(layer.resourceId, { project });
    if (url) node.style.backgroundImage = `url("${url}")`;
    if (layer.opacity !== undefined) node.style.opacity = String(layer.opacity);
    if (layer.fit === "cover") {
      // 한 장 전경: 화면을 덮고 아래에 붙인다. 스크롤은 하지 않는다.
      node.classList.add("rm-title-bg-layer-cover");
      node.dataset.titleLayerFit = "cover";
      return node;
    }
    // parallax 는 스크롤 속도 배율(깊이감) — 정지 레이어에는 아무 효과가 없다.
    const factor = layer.parallax ?? 1;
    const vx = (layer.scrollXPerSec ?? 0) * factor;
    const vy = (layer.scrollYPerSec ?? 0) * factor;
    node.style.setProperty("--title-layer-scroll-x", String(round3(vx)));
    node.style.setProperty("--title-layer-scroll-y", String(round3(vy)));
    const animations: string[] = [];
    // 한 타일(320/240 논리 px)을 |v| px/s 로 지나는 시간 = 무한 스크롤 주기.
    if (vx !== 0) animations.push(`rm-title-layer-scroll-x ${round3(320 / Math.abs(vx))}s linear infinite${vx < 0 ? " reverse" : ""}`);
    if (vy !== 0) animations.push(`rm-title-layer-scroll-y ${round3(240 / Math.abs(vy))}s linear infinite${vy < 0 ? " reverse" : ""}`);
    if (animations.length > 0) node.style.animation = animations.join(", ");
    return node;
  });
}

const DEFAULT_TITLE_INTRO_STAGGER_MS = 90;

/** intro 설정 → 등장 애니메이션 CSS 클래스. 미설정/none 은 null. */
export function titleIntroClass(part: "logo" | "menu", intro: TitleIntroSettings | undefined): string | null {
  if (!intro) return null;
  if (part === "logo") {
    if (intro.logo === "fadeIn") return "rm-title-intro-fade-in";
    if (intro.logo === "riseIn") return "rm-title-intro-rise-in";
    return null;
  }
  if (intro.menu === "fadeIn") return "rm-title-intro-fade-in";
  if (intro.menu === "slideUp") return "rm-title-intro-slide-up";
  return null;
}

function applyTitleIntroToLogoNodes(nodes: readonly HTMLElement[], intro: TitleIntroSettings | undefined): void {
  const className = titleIntroClass("logo", intro);
  if (!className) return;
  const delayMs = intro?.delayMs ?? 0;
  for (const node of nodes) {
    node.classList.add(className);
    if (delayMs > 0) node.style.animationDelay = `${delayMs}ms`;
  }
}

function applyTitleIntroToMenu(menu: HTMLElement, intro: TitleIntroSettings | undefined): void {
  const className = titleIntroClass("menu", intro);
  if (!className) return;
  const delayMs = intro?.delayMs ?? 0;
  const staggerMs = intro?.staggerMs ?? DEFAULT_TITLE_INTRO_STAGGER_MS;
  const options = Array.from(menu.querySelectorAll<HTMLElement>(".rm-title-menu-button"));
  for (const [index, option] of options.entries()) {
    option.classList.add(className);
    const delay = delayMs + index * staggerMs;
    if (delay > 0) option.style.animationDelay = `${delay}ms`;
  }
}

function round3(value: number): number {
  return Math.round(value * 1000) / 1000;
}

function applyTitleMenuGraphic(node: HTMLElement, project: Project): void {
  // 윈도스킨 정본 파이프를 그대로 쓴다 — 이전에는 이 함수가 `systemResourceId ||
  // "windowskin-default"` 로 자기만의 정관화를 해서, 자료집이 셀정한 윈도스킨 id 가
  // 필드 메뉴·전투·상점(normalizeSystemWindowSkinId 경로)와 타이틀에서 어긍날 수 있었다.
  // 변수만 심는다: 전면 루트에 9-slice fill 을 컬면 타이틀 키아트를 덮는다.
  applySystemWindowSkinVariable(node, project);
  // 고전 윈도스킨 게임은 타이틀 명령 창만 9칸 그림으로 그린다(루트·키아트는 그대로 — windowSkinSurfaces.css).
  markClassicWindowSkin(node, project);
}

function renderTitleNodes(settings: TitleScreenSettings, project: Project, centered = false): HTMLElement[] {
  const graphic = settings.titleGraphic;
  const mode = graphic?.mode ?? "text";
  const nodes: HTMLElement[] = [];

  if (mode === "text" || mode === "both" || !graphic) {
    const node = el("h1", {
      class: "rm-title-screen-title",
      text: settings.title,
      dataset: { testid: "title-text" },
    });
    if (centered) {
      node.style.left = "50%";
      node.style.transform = "translateX(-50%)";
      node.style.textAlign = "center";
      node.style.setProperty("--title-left", "5%");
    } else {
      node.style.left = logicalX(settings.layout.titleX);
      node.style.setProperty("--title-left", logicalX(settings.layout.titleX));
    }
    node.style.top = logicalY(settings.layout.titleY);
    nodes.push(node);
  }

  if ((mode === "graphic" || mode === "both") && graphic?.resourceId) {
    nodes.push(renderTitleLogo(graphic, project));
  }

  // graphic mode without a resolvable logo still needs a stable title node for layout tests.
  if (nodes.length === 0) {
    const fallback = el("h1", {
      class: "rm-title-screen-title",
      text: settings.title,
      dataset: { testid: "title-text" },
    });
    if (centered) {
      fallback.style.left = "50%";
      fallback.style.transform = "translateX(-50%)";
      fallback.style.textAlign = "center";
      fallback.style.setProperty("--title-left", "5%");
    } else {
      fallback.style.left = logicalX(settings.layout.titleX);
      fallback.style.setProperty("--title-left", logicalX(settings.layout.titleX));
    }
    fallback.style.top = logicalY(settings.layout.titleY);
    nodes.push(fallback);
  }

  return nodes;
}

function renderTitleEditorialCopy(project?: Project): HTMLElement {
  return el("div", {
    class: "rm-title-editorial-copy",
    children: [
      el("span", {
        class: "rm-title-kicker",
        text: runtimeUiText(project, "title.editorialKicker"),
        dataset: { testid: "title-kicker" },
      }),
      el("span", {
        class: "rm-title-subtitle",
        text: runtimeUiText(project, "title.editorialSubtitle"),
        dataset: { testid: "title-subtitle" },
      }),
    ],
  });
}

function renderTitleLogo(
  graphic: NonNullable<TitleScreenSettings["titleGraphic"]>,
  project: Project,
): HTMLElement {
  const node = el("div", {
    class: "rm-title-screen-logo",
    dataset: {
      testid: "title-logo",
      ...(graphic.resourceId ? { titleLogoResource: graphic.resourceId } : {}),
    },
  });
  node.style.left = logicalX(graphic.x);
  node.style.top = logicalY(graphic.y);
  // Logo uses titleGraphic.resourceId only — never applyTitleGraphic (system title bg).
  const url = resolveAssetResourceUrl(graphic.resourceId, { project });
  if (url) {
    node.style.backgroundImage = `url("${url}")`;
    node.style.backgroundSize = "contain";
    node.style.backgroundRepeat = "no-repeat";
    node.style.backgroundPosition = "center";
    node.style.imageRendering = "pixelated";
    // 그림이 무대 밖으로 반쯤 나가면(x 가 가장자리) 안쪽으로 당긴다 — 회중시계가 오른쪽 끝에서 반으로 잘렸다(2026-10-25 J28).
    // 상자는 300×70 contain 이라 실제로 보이는 폭은 그림 비율로 정해진다.
    const probe = new Image();
    probe.onload = () => {
      if (!probe.naturalWidth || !probe.naturalHeight) return;
      const shown = Math.min(300, 70 * probe.naturalWidth / probe.naturalHeight);
      const half = shown / 2 + 4;
      const x = Math.min(TITLE_SCREEN_LOGICAL_WIDTH - half, Math.max(half, graphic.x));
      if (x !== graphic.x) node.style.left = logicalX(x);
    };
    probe.src = url;
  }
  return node;
}

// 조작 안내 창은 화면 하단에 고정 배치(bottom 8px + 높이 약 29px)라 아래쪽 영역을 쓴다.
// 기본 menuY(148)는 항목 2개 기준이어서, "종료"까지 3개가 되면 마지막 항목이
// 안내 창에 **완전히 가려져 보이지도 선택 상태도 확인되지 않았다**(실측: 항목 629~669, 안내 631~689).
// 그래서 안내 창을 띄울 때는 메뉴 아래끝이 안내 영역 위에서 끝나도록 menuY 를 끌어올린다.
// 항목이 적어 원래 위치에 들어가면 프로젝트 설정값을 그대로 존중한다.
const TITLE_MENU_ROW_HEIGHT = 20;
const TITLE_MENU_ROW_GAP = 4;
const TITLE_MENU_PADDING_Y = 4;
// 창 테두리(border-image)가 위아래로 각 6px 를 더 차지한다 — 빼먹으면 4px 가 여전히 겹친다.
const TITLE_MENU_BORDER_Y = 12;
// 안내 창 자리(하단 여백 8 + 높이 29) + 숨 쉴 틈 3.
const TITLE_INPUT_HINT_RESERVE = 40;
const TITLE_MENU_BOTTOM_MARGIN = 8;

export function titleMenuHeight(optionCount: number): number {
  if (optionCount <= 0) return 0;
  return (
    optionCount * TITLE_MENU_ROW_HEIGHT
    + (optionCount - 1) * TITLE_MENU_ROW_GAP
    + TITLE_MENU_PADDING_Y
    + TITLE_MENU_BORDER_Y
  );
}

export function titleMenuTop(menuY: number, optionCount: number, hintVisible: boolean): number {
  if (optionCount <= 0) return menuY;
  // 안내 창이 없어도 크레딧까지 4~5 항목이면 기본 menuY(148)에서 무대 밖으로 나간다 — 아래 여백만 남긴다.
  const reserve = hintVisible ? TITLE_INPUT_HINT_RESERVE : TITLE_MENU_BOTTOM_MARGIN;
  const maxTop = TITLE_SCREEN_LOGICAL_HEIGHT - reserve - titleMenuHeight(optionCount);
  return Math.max(0, Math.min(menuY, maxTop));
}

/** 로고(제목 줄 수 × 크기)와 저자 부제 아래끝(논리 px). 제목이 왼쪽 메뉴와 같은 세로 띠를 쓸 때 메뉴가 이 위로 올라가면 겹친다. */
function titleBlockBottom(settings: TitleScreenSettings, titleFit: TitleFit | null): number {
  const lines = titleFit?.lines ?? 1;
  const titleHeightPx = titleFit ? Math.round(titleFit.fontPx * 1.1 * lines) : 27;
  let bottom = settings.layout.titleY + titleHeightPx + 3;
  if (settings.logoSubtitle) {
    const fit = fitTitleSubtitle(settings.logoSubtitle, { left: settings.layout.titleX, basePx: 8, baseSpacingEm: 0.32 });
    bottom += Math.ceil(fit.fontPx * (fit.lines > 1 ? 1.35 : 1.2) * fit.lines);
  }
  return bottom + 4;
}

function renderMenu(
  settings: TitleScreenSettings,
  options: readonly TitleMenuOption[],
  selectedIndex: number,
  hintVisible: boolean,
  minTop?: number,
  project?: Project,
  layoutPreset?: TitleLayoutPreset,
): HTMLElement {
  const menu = el("div", {
    class: "rm-title-menu rm-title-menu-open",
    attrs: { "aria-label": runtimeUiText(project, "title.menuAriaLabel"), role: "listbox" },
  });
  if (settings.menuStyle) menu.dataset.menuStyle = settings.menuStyle;
  if (layoutPreset) menu.dataset.titleLayout = layoutPreset;
  if (settings.menuFontPx) menu.style.setProperty("--rm-title-menu-font", `${settings.menuFontPx}px`);
  if (layoutPreset === "crest-center" || layoutPreset === "filigree-center") {
    menu.style.left = "50%";
    menu.style.transform = "translateX(-50%)";
  } else if (layoutPreset === "hanji-right" || layoutPreset === "brass-right") {
    menu.style.left = "auto";
    menu.style.right = "7%";
  } else {
    menu.style.left = logicalX(settings.layout.menuX);
  }
  let top = titleMenuTop(settings.layout.menuY, options.length, hintVisible);
  if (minTop !== undefined && top < minTop) {
    top = Math.min(minTop, TITLE_SCREEN_LOGICAL_HEIGHT - TITLE_MENU_BOTTOM_MARGIN - 40);
    // 로고 아래로 내리면 넘칠 때 — 줄 높이를 줄여(글자 크기 비례) 무대 안에 넣는다.
    const room = TITLE_SCREEN_LOGICAL_HEIGHT - TITLE_MENU_BOTTOM_MARGIN - top;
    const need = titleMenuHeight(options.length);
    if (need > room) {
      const scale = Math.max(0.6, room / need);
      menu.style.setProperty("--rm-title-menu-font", `${Math.max(7, Math.floor((settings.menuFontPx ?? 11) * scale))}px`);
      menu.dataset.compact = "true";
    }
    menu.dataset.belowLogo = "true";
  }
  menu.style.top = logicalY(top);
  for (const [index, option] of options.entries()) {
    menu.append(
      titleOption(
        option.label,
        option.testId,
        option.elementId,
        index === selectedIndex,
      ),
    );
  }
  return menu;
}

function wireTitleOptionClicks(
  menu: HTMLElement,
  options: readonly TitleMenuOption[],
  actions: TitleScreenActions,
): void {
  const buttons = Array.from(menu.querySelectorAll<HTMLElement>(".rm-title-menu-button"));
  const run: Record<TitleMenuOptionId, () => void> = {
    newGame: actions.onNewGame,
    newGamePlus: actions.onNewGamePlus ?? actions.onNewGame,
    resume: actions.onResume,
    continueGame: actions.onContinue,
    credits: actions.onCredits,
    quit: actions.onQuit,
  };
  buttons.forEach((button, index) => {
    const option = options[index];
    if (!option) return;
    button.setAttribute("data-play-input-owner", "play-ui");
    button.addEventListener("click", () => run[option.id]());
  });
}

function titleOption(
  label: string,
  testId: string,
  elementId: string,
  selected: boolean,
): HTMLElement {
  const attrs: Record<string, string> = {
    role: "option",
    "aria-selected": selected ? "true" : "false",
    id: elementId,
    // div+role 유지: 키보드 네비는 player.ts 가 담당, 클릭만 여기서 연결.
    tabindex: selected ? "0" : "-1",
  };
  if (selected) attrs["aria-current"] = "true";
  return el("div", {
    class: `rm-title-menu-button ${selected ? "primary selected" : ""}`.trim(),
    text: label,
    attrs,
    dataset: { testid: testId },
  });
}

function titleSelectionDebug(selectedIndex: number): HTMLElement {
  return el("script", {
    text: JSON.stringify({ selectedIndex }),
    attrs: { type: "application/json" },
    dataset: { testid: "title-selection-json" },
  });
}

function logicalX(value: number): string {
  return `${formatPercent(value / TITLE_SCREEN_LOGICAL_WIDTH)}%`;
}

function logicalY(value: number): string {
  return `${formatPercent(value / TITLE_SCREEN_LOGICAL_HEIGHT)}%`;
}

function formatPercent(ratio: number): number {
  return Number.parseFloat((ratio * 100).toFixed(4));
}
