import { el } from "@/util/dom";
import { DISPLAY_FILTER_TESTID, syncDisplayFilter } from "@/player/displayFilterDom";
import {
  calculateAdaptiveViewport,
  calculatePlaySurfaceCropMetrics,
  calculatePlaySurfacePlacement,
  calculatePlaySurfaceScale,
  type PlaySurfaceScaleMode,
} from "@/player/playSurfaceScale";
import { PLAY_RESOLUTION } from "@/player/playResolution";
import type { PortraitLayoutMode } from "@/project/playSurfaceScaleMode";
import { getPlayerPreferences } from "@/player/playerPreferences";
import type { PlayResolution } from "@/project/types";

export type PlaySurface = {
  readonly viewport: HTMLElement;
  readonly stage: HTMLElement;
  readonly phaserContainer: HTMLElement;
  /** 현재 활성 논리 해상도(고정 모드는 프로젝트 해상도 그대로, adaptive 모드는 뷰포트에 맞춘 동적 크기). */
  readonly logicalResolution: () => Readonly<PlayResolution>;
  readonly sync: () => void;
  readonly cleanup: () => void;
};

export type CreatePlaySurfaceOptions = {
  readonly topAlignPortrait?: boolean;
  readonly touchUi?: boolean;
  /** 모바일 세로 배치 방식(adaptive 모드). 생략 = `ds`(상단 55% + 하단 전용 덱). */
  readonly portraitLayout?: PortraitLayoutMode;
  /** adaptive 모드에서 논리 카메라 크기가 바뀔 때 호출된다(Phaser 실시간 리사이즈 연동). */
  readonly onLogicalResize?: (resolution: Readonly<PlayResolution>) => void;
};

export function createPlaySurface(
  resolution: Readonly<PlayResolution> = PLAY_RESOLUTION,
  scaleMode: PlaySurfaceScaleMode = "integer",
  displayFilter?: unknown,
  options: CreatePlaySurfaceOptions = {},
): PlaySurface {
  const topAlignPortrait = options.topAlignPortrait === true;
  const touchUi = options.touchUi === true;
  const portraitLayout: PortraitLayoutMode = options.portraitLayout === "fullbleed" ? "fullbleed" : "ds";
  let activeLogical: Readonly<PlayResolution> = { width: resolution.width, height: resolution.height };
  const effectiveScaleMode = (): PlaySurfaceScaleMode => getPlayerPreferences().displayScaleMode ?? scaleMode;
  const viewport = el("div", {
    class: "play-viewport",
    dataset: { testid: "play-viewport", scaleMode: effectiveScaleMode() },
  });
  if (scaleMode === "adaptive") {
    viewport.dataset.adaptive = "true";
    viewport.dataset.portraitLayout = portraitLayout;
  }
  const stage = el("div", {
    class: "play-stage",
    dataset: { testid: "play-stage" },
  });
  const phaserContainer = el("div", {
    class: "phaser-container",
    dataset: { testid: "play-canvas" },
  });
  applyPlaySurfaceResolution(viewport, stage, phaserContainer, activeLogical);
  if (topAlignPortrait || touchUi) viewport.dataset.rotateHint = rotateHintText();
  if (touchUi) viewport.dataset.touchUi = "true";
  stage.append(phaserContainer);
  viewport.append(stage);
  syncDisplayFilter(stage, displayFilter);
  // 전투·메뉴 층이 나중에 붙어도 필터가 맨 위에 남도록 — 무대의 직계 자식이 바뀔 때 다시 끝으로 옮긴다.
  const filterObserver = displayFilter
    ? new MutationObserver(() => {
        const last = stage.lastElementChild;
        if (last instanceof HTMLElement && last.dataset.testid !== DISPLAY_FILTER_TESTID) syncDisplayFilter(stage, displayFilter);
      })
    : null;
  filterObserver?.observe(stage, { childList: true });

  let lastPanelKey = "";
  const updateLogical = (next: Readonly<PlayResolution>): void => {
    const panelKey = viewport.dataset.windowPanel === "true"
      ? `${viewport.style.getPropertyValue("--panel-w")}x${viewport.style.getPropertyValue("--panel-h")}`
      : "";
    const logicalChanged = next.width !== activeLogical.width || next.height !== activeLogical.height;
    const panelChanged = panelKey !== lastPanelKey;
    if (!logicalChanged && !panelChanged) return;
    lastPanelKey = panelKey;
    if (logicalChanged) {
      activeLogical = { width: next.width, height: next.height };
      applyPlaySurfaceResolution(viewport, stage, phaserContainer, activeLogical);
    }
    options.onLogicalResize?.(activeLogical);
  };

  const syncCurrent = (): void => {
    const mode = effectiveScaleMode();
    viewport.dataset.scaleMode = mode;
    if (mode === "adaptive") {
      viewport.dataset.adaptive = "true";
      viewport.dataset.portraitLayout = portraitLayout;
    } else {
      delete viewport.dataset.adaptive;
      delete viewport.dataset.portraitLayout;
    }
    syncPlaySurfaceMetrics(viewport, resolution, mode, topAlignPortrait, touchUi, portraitLayout, updateLogical);
  };

  const resizeObserver = new ResizeObserver(syncCurrent);
  resizeObserver.observe(viewport);
  const animationFrameId = requestAnimationFrame(syncCurrent);
  const onPreferencesChanged = (): void => syncCurrent();
  if (typeof window !== "undefined") {
    window.addEventListener("oprn:player-preferences", onPreferencesChanged);
  }

  return {
    viewport,
    stage,
    phaserContainer,
    logicalResolution: () => activeLogical,
    sync: syncCurrent,
    cleanup: () => {
      cancelAnimationFrame(animationFrameId);
      resizeObserver.disconnect();
      filterObserver?.disconnect();
      if (typeof window !== "undefined") {
        window.removeEventListener("oprn:player-preferences", onPreferencesChanged);
      }
    },
  };
}

/**
 * 상점 배치를 논리 해상도(게임 px)로 고른다. 예전 화면 px 문턱(460/860)은 글자가 배율만큼 커지던 시절 값이라,
 * 게임 px 12px 글자 기준으로 다시 잡았다: 320 급(창 칸·320×240 게임) = 작은 배치, 480×270·640×360 = 압축, 그보다 크면 넓은 배치.
 */
function shopFitFor(resolution: Readonly<PlayResolution>): "tiny" | "compact" | "full" {
  return resolution.width <= 360 || resolution.height <= 200 ? "tiny" : resolution.width <= 640 || resolution.height <= 360 ? "compact" : "full";
}

/** 320×240 기준 UI 를 이 무대에서 몇 배로 키울지. 가로·세로 모두 1.5배 이상(1024×768 등)일 때만 키운다 — 세로 풀블리드(195×422)는 좁은 모바일이라 제외. */
export function hiresUiZoom(resolution: Readonly<PlayResolution>): number {
  const ratio = Math.min(resolution.width / 320, resolution.height / 240);
  return ratio >= 1.5 ? Math.round(ratio * 1000) / 1000 : 1;
}

function applyPlaySurfaceResolution(
  viewport: HTMLElement,
  stage: HTMLElement,
  phaserContainer: HTMLElement,
  resolution: Readonly<PlayResolution>,
): void {
  const width = `${resolution.width}px`;
  const height = `${resolution.height}px`;
  viewport.style.setProperty("--play-logical-width", width);
  viewport.style.setProperty("--play-logical-height", height);
  viewport.style.setProperty("--play-logical-half-width", `${resolution.width / 2}px`);
  viewport.style.setProperty("--play-logical-half-height", `${resolution.height / 2}px`);
  // 상점 창의 배치(넓은·압축·작은)는 화면 크기가 아니라 논리 해상도로 고른다 — 기기·방향이 달라도 같은 배치(shop.css).
  viewport.dataset.shopFit = shopFitFor(resolution);
  // 초광폭(32:9 → 640×180)이나 상단 바가 있는 극장 모드(3440×1395 → 574×233)처럼 논리 높이가 240px 미만인 무대는 타이틀 메뉴 세로 밀도를 줄인다.
  if (resolution.height < 240) {
    viewport.dataset.stageShort = "true";
  } else {
    delete viewport.dataset.stageShort;
  }
  // 고해상도 무대(1024×768 등)에서는 320×240 기준으로 만든 글자 UI(타이틀 글·대사창·오프닝 내레이션·건너뛰기 안내)가
  // 3분의 1 크기로 보였다(장부 hud #98·#101·#106, assembly #19·#21·#22). 높이/240 이 1.5 이상이면 그 UI 를 CSS zoom 으로 키운다
  // (playSurface.css [data-hires-ui]). 480×270·480×320 같은 보통 무대는 손대지 않는다 — 도트 글꼴 격자가 깨진다.
  const hiresZoom = hiresUiZoom(resolution);
  if (hiresZoom > 1) {
    viewport.dataset.hiresUi = "true";
    viewport.style.setProperty("--hires-ui-zoom", String(hiresZoom));
  } else {
    delete viewport.dataset.hiresUi;
    viewport.style.removeProperty("--hires-ui-zoom");
  }
  stage.style.width = width;
  stage.style.height = height;
  phaserContainer.style.width = width;
  phaserContainer.style.height = height;
}

function syncPlaySurfaceMetrics(
  viewport: HTMLElement,
  resolution: Readonly<PlayResolution>,
  scaleMode: PlaySurfaceScaleMode,
  topAlignPortrait: boolean,
  touchUi = false,
  portraitLayout: PortraitLayoutMode = "ds",
  onLogicalUpdate?: (next: Readonly<PlayResolution>) => void,
): void {
  const bounds = viewport.getBoundingClientRect();
  if (touchUi) {
    syncTouchLayout(viewport, bounds.width, bounds.height, resolution, scaleMode, portraitLayout, onLogicalUpdate);
    return;
  }
  const dpr = typeof window === "undefined" ? 1 : window.devicePixelRatio || 1;
  if (scaleMode === "adaptive" && bounds.width > 0 && bounds.height > 0) {
    const portrait = bounds.height > bounds.width;
    const adaptive = calculateAdaptiveViewport(bounds.width, bounds.height, resolution.width, resolution.height, {
      portrait,
      fullbleed: portrait && portraitLayout === "fullbleed",
      devicePixelRatio: dpr,
    });
    const nextLogical: Readonly<PlayResolution> = { width: adaptive.logicalWidth, height: adaptive.logicalHeight };
    const scale = adaptive.scale;
    const crop = calculatePlaySurfaceCropMetrics(bounds.width, bounds.height, scale, nextLogical.width, nextLogical.height);
    const left = Math.floor((bounds.width - adaptive.stageWidth) / 2);
    const top = Math.floor((bounds.height - adaptive.stageHeight) / 2);
    viewport.dataset.layout = portrait ? "portrait" : "landscape";
    viewport.style.setProperty("--play-scale", String(scale));
    viewport.style.setProperty("--play-scale-x", String(scale));
    viewport.style.setProperty("--play-scale-y", String(scale));
    viewport.style.setProperty("--play-crop-top", cssPx(crop.top));
    viewport.style.setProperty("--play-crop-right", cssPx(crop.right));
    viewport.style.setProperty("--play-crop-bottom", cssPx(crop.bottom));
    viewport.style.setProperty("--play-crop-left", cssPx(crop.left));
    viewport.style.setProperty("--play-visible-width", cssPx(crop.visibleWidth));
    viewport.style.setProperty("--play-visible-height", cssPx(crop.visibleHeight));
    viewport.style.setProperty("--play-stage-left", cssPx(left));
    viewport.style.setProperty("--play-stage-top", cssPx(top));
    viewport.style.setProperty("--play-stage-width", cssPx(adaptive.stageWidth));
    viewport.style.setProperty("--play-stage-height", cssPx(adaptive.stageHeight));
    viewport.dataset.scale = scale.toFixed(3);
    syncMobileUiMetrics(viewport, bounds.width, bounds.height, scale);
    onLogicalUpdate?.(nextLogical);
    return;
  }
  const scale = calculatePlaySurfaceScale(bounds.width, bounds.height, resolution.width, resolution.height, scaleMode, dpr);
  const crop = calculatePlaySurfaceCropMetrics(bounds.width, bounds.height, scale, resolution.width, resolution.height);
  const placement = calculatePlaySurfacePlacement(bounds.width, bounds.height, scale, resolution.width, resolution.height, dpr);
  let stageTop = placement.top;
  // 세로로 긴 화면(폰 세로): 무대를 위쪽에 붙이고 아래 띠는 터치 패드·여백에 남긴다. 가운데 두면 위아래 검은 띠 둘로 갈라져 둘 다 못 쓴다(D16).
  if (topAlignPortrait) {
    const portrait = isPortraitViewport(bounds.width, bounds.height, resolution.width, resolution.height, scale);
    viewport.dataset.layout = portrait ? "portrait" : "landscape";
    if (portrait) stageTop = Math.min(stageTop, PORTRAIT_TOP_MARGIN);
  }
  viewport.style.setProperty("--play-scale", String(scale));
  viewport.style.setProperty("--play-scale-x", String(scale));
  viewport.style.setProperty("--play-scale-y", String(scale));
  viewport.style.setProperty("--play-crop-top", cssPx(crop.top));
  viewport.style.setProperty("--play-crop-right", cssPx(crop.right));
  viewport.style.setProperty("--play-crop-bottom", cssPx(crop.bottom));
  viewport.style.setProperty("--play-crop-left", cssPx(crop.left));
  viewport.style.setProperty("--play-visible-width", cssPx(crop.visibleWidth));
  viewport.style.setProperty("--play-visible-height", cssPx(crop.visibleHeight));
  viewport.style.setProperty("--play-stage-left", cssPx(placement.left));
  viewport.style.setProperty("--play-stage-top", cssPx(stageTop));
  viewport.style.setProperty("--play-stage-width", cssPx(resolution.width * scale));
  viewport.style.setProperty("--play-stage-height", cssPx(resolution.height * scale));
  viewport.dataset.scale = scale.toFixed(3);
  syncMobileUiMetrics(viewport, bounds.width, bounds.height, scale);
}

/**
 * 폰(거친 포인터 + 짧은 변 900px 미만)이면 `data-mobile-ui` 를 켠다. 무대가 작게 줄어 UI 글자가 6px 로 보이는 문제를
 * CSS(mobileUi.css)가 `--mobile-ui-z`(UI 확대 배율)로 겹침 층을 화면 px 좌표계로 다시 깔아 푼다(무대 배율 `--play-scale` 로 나눠 상쇄).
 * 데스크톱(마우스)은 속성 자체가 없어 모양이 그대로다.
 */
function syncMobileUiMetrics(viewport: HTMLElement, width: number, height: number, scale: number, touchUi = false): void {
  viewport.style.setProperty("--play-viewport-width", cssPx(width));
  viewport.style.setProperty("--play-viewport-height", cssPx(height));
  const coarse = typeof window !== "undefined" && typeof window.matchMedia === "function" && window.matchMedia("(pointer: coarse)").matches;
  // 터치 UI 는 기기 판정(isTouchDevice)을 이미 통과했다 — 폴드처럼 짧은 변이 900px 를 넘는 접는 폰·태블릿도 휴대폰 UI 를 쓴다.
  const phone = touchUi ? Math.min(width, height) < 1400 : coarse && Math.min(width, height) < 900;
  if (!phone) {
    delete viewport.dataset.mobileUi;
    viewport.style.removeProperty("--mobile-ui-z");
    viewport.style.removeProperty("--mobile-ui-k");
    return;
  }
  const portrait = touchUi ? viewport.dataset.touchLayout === "portrait" : width < height;
  viewport.dataset.mobileUi = portrait ? "portrait" : "landscape";
  // 노치·다이내믹 아일랜드: 세로에서는 무대를 위쪽 안전 영역 아래로 내린다(무대 위 12px 여백만으로는 노치에 가린다).
  if (!touchUi && portrait && viewport.dataset.layout === "portrait" && viewport.dataset.adaptive !== "true") {
    const stageTop = Number.parseFloat(viewport.style.getPropertyValue("--play-stage-top")) || PORTRAIT_TOP_MARGIN;
    viewport.style.setProperty("--play-stage-top", `max(${stageTop}px, env(safe-area-inset-top, 0px))`);
  }
  // UI 확대 배율 z: 겹침 층을 "화면 px × z" 좌표계로 다시 깔아, 논리 6.5px 글자가 화면에서 읽히는 크기(약 12~13px)가 되게 한다.
  const z = Math.min(2.4, Math.max(1.5, Math.min(width, height) / (portrait ? 195 : 215)));
  viewport.style.setProperty("--mobile-ui-z", String(Math.round(z * 1000) / 1000));
  // k 는 화면 px 를 논리 px 로 바꾼다 — 도트 글꼴을 화면 12px 에 정확히 맞추려고 소수 여섯 자리까지 둔다.
  viewport.style.setProperty("--mobile-ui-k", String(Math.round((1 / Math.max(scale, 0.01)) * 1e6) / 1e6));
}

const PORTRAIT_TOP_MARGIN = 12;

/** 안전 영역(노치·홈 막대). iframe 안에서는 늘 0 이다 — 품는 페이지가 비켜 준다. */
function readSafeAreaInsets(viewport: HTMLElement): { top: number; right: number; bottom: number; left: number } {
  const zero = { top: 0, right: 0, bottom: 0, left: 0 };
  if (typeof document === "undefined" || typeof getComputedStyle !== "function") return zero;
  let probe = viewport.querySelector<HTMLElement>(":scope > .play-safe-area-probe");
  if (!probe) {
    probe = document.createElement("div");
    probe.className = "play-safe-area-probe";
    probe.setAttribute("aria-hidden", "true");
    probe.style.cssText = "position:absolute;visibility:hidden;pointer-events:none;width:0;height:0;padding:env(safe-area-inset-top,0px) env(safe-area-inset-right,0px) env(safe-area-inset-bottom,0px) env(safe-area-inset-left,0px);";
    viewport.append(probe);
  }
  const style = getComputedStyle(probe);
  const read = (value: string): number => { const n = Number.parseFloat(value); return Number.isFinite(n) ? n : 0; };
  return { top: read(style.paddingTop), right: read(style.paddingRight), bottom: read(style.paddingBottom), left: read(style.paddingLeft) };
}

/** 터치 조작 크기(css px). 조이스틱은 120~140, 화면이 작으면 줄인다. */
export function touchStickSize(width: number, height: number): number {
  return Math.round(Math.min(136, Math.max(112, Math.min(width, height) * 0.32)));
}

export type TouchLayout = {
  readonly mode: "portrait" | "landscape";
  readonly scale: number;
  readonly stageLeft: number;
  readonly stageTop: number;
  /** adaptive 모드에서 동적으로 계산된 논리 가로·세로(고정 모드는 호출자가 넘긴 값 그대로). */
  readonly logicalWidth: number;
  readonly logicalHeight: number;
  /** 조작이 앉는 띠(세로: 무대 아래, 가로: 화면 전체 높이). 뷰포트 위에서 잰 px. */
  readonly bandTop: number;
  readonly bandBottom: number;
  /** 조작 중심선 y(뷰포트 위에서 잰 px). */
  readonly controlsY: number;
  /** 가로: 좌우 조작 칸 폭(안전 영역 포함). 세로는 0. */
  readonly gutter: number;
  readonly stick: number;
  /** 세로 풀블리드처럼 조작이 무대 위에 반투명으로 얹히는 배치인가. */
  readonly overlayControls?: boolean;
  /**
   * 세로 대사 독: 무대 아래 빈 띠(또는 풀블리드 하단)에 대사·선택지 창을 배치한다.
   * 뷰포트 위에서 잰 px. 독이 없으면 null.
   */
  readonly dock: { readonly top: number; readonly left: number; readonly width: number; readonly height: number; /** 독 안 창의 화면 배율. */ readonly scale: number } | null;
  /**
   * 세로 창 칸(2026-10-24): 무대가 1배 미만이거나 adaptive 세로처럼 논리 폭이 좁을 때 ESC 메뉴·상점·전투 HUD 를
   * 고정 논리 크기 칸(WINDOW_PANEL_WIDTH×HEIGHT)에 1배로 그린다.
   */
  readonly panel: {
    readonly top: number; readonly left: number; readonly scale: number; readonly height: number;
    /** 칸이 들어갈 수 있는 세로 방 전체(화면 px) — 노치 아래~메뉴 단추 줄 위, 안전 영역 폭. */
    readonly room: { readonly top: number; readonly left: number; readonly width: number; readonly height: number };
  } | null;
  /**
   * 터치 메뉴 한 줄의 최소 높이(게임 px) — 화면에서 44px 가 되게(2026-10-25).
   */
  readonly menuRow: number;
};

/** 터치 대상 최소 높이(화면 px) — Apple HIG 44pt, Material 48dp 의 아래쪽. */
export const TOUCH_TARGET_MIN = 44;
/** 가로 조작 칸 폭(화면 px) — A·B 묶음 120 + 양옆 숨 쉴 틈. 무대는 이 두 칸 사이에만 그린다. */
export const LANDSCAPE_GUTTER = 128;
/** 가로 조이스틱 지름 — 칸 안에 들어가게. 누르는 칸은 왼쪽 칸 전체라 지름보다 넓다. */
export const LANDSCAPE_STICK = 108;
/** 세로 창 칸의 최대 논리 높이 — 남는 높이가 있으면 칸을 늘려 메뉴 줄을 44px 로 벌릴 자리를 만든다. */
export const WINDOW_PANEL_MAX_HEIGHT = 400;

/** 세로 창 칸의 논리 크기(게임 px). 도트 메뉴의 원래 설계 폭(320)이고, 375~430px 폭 폰 세로에 1배로 들어간다. */
export const WINDOW_PANEL_WIDTH = 320;
export const WINDOW_PANEL_HEIGHT = 300;

/** 대사 독의 최소 높이(화면 px = 게임 px) — 대사 상자(무대 높이의 27%, 480×270 에서 73px) + 위아래 숨 쉴 틈. */
export const DIALOGUE_DOCK_MIN_HEIGHT = 96;

export type TouchLayoutOptions = {
  /** 프로젝트의 배율 정책(system.playSurfaceScale). */
  readonly scaleMode?: PlaySurfaceScaleMode;
  /** 모바일 세로 배치(adaptive 모드): `ds`(상단 55% + 하단 덱) 또는 `fullbleed`(100% 월드 + 플로팅 UI). */
  readonly portraitLayout?: PortraitLayoutMode;
  /** 기기 화소 비율(소수 DPR 보정). */
  readonly devicePixelRatio?: number;
  /** 세로 대사 독을 쓸지(기본 켬). */
  readonly dialogueDock?: boolean;
  /** 세로 창 칸(메뉴·상점)을 쓸지(기본 켬). */
  readonly windowPanel?: boolean;
};

/**
 * 터치 기기의 무대·조작 배치.
 * - `adaptive` 세로 `ds`(2026-11-26 추천 기본): 상단 ~55% 를 정수 2x 세로 카메라로 채우고, 하단 ~45% 에 1x 대사/전투/패드 덱을 둔다.
 * - `adaptive` 세로 `fullbleed`: 화면 100% 를 정수 2x 세로 월드로 채우고, 반투명 패드와 1x 대사창을 하단에 띄운다.
 * - `integer`/`fit`: 기존 고정 해상도 무대 배치 유지.
 */
export function calculateTouchLayout(
  width: number,
  height: number,
  logicalW: number,
  logicalH: number,
  safe: { top: number; right: number; bottom: number; left: number },
  options: TouchLayoutOptions = {},
): TouchLayout {
  const scaleMode = options.scaleMode ?? "fit";
  const portraitLayout: PortraitLayoutMode = options.portraitLayout === "fullbleed" ? "fullbleed" : "ds";
  const dpr = options.devicePixelRatio ?? 1;
  const stick = touchStickSize(width, height);
  // 정사각에 가까운 화면(폴드 펼침 가로 1040×930)은 좌우 칸을 떼면 무대가 작아지고 위아래가 빈다 — 아래 띠 배치가 낫다.
  const portrait = height >= width * 0.75;

  if (scaleMode === "adaptive") {
    if (portrait) {
      const controlsBlock = stick + 88;
      const topPad = Math.max(8, safe.top + 4);
      const availW = Math.max(40, width - safe.left - safe.right);
      const bandBottom = height - safe.bottom;

      if (portraitLayout === "fullbleed") {
        // 100% 전체화면 풀블리드 세로: 맵이 화면 끝까지 꽉 차고, 하단에 반투명 패드 + 1x 플로팅 대사창.
        const adaptive = calculateAdaptiveViewport(width, height, logicalW, logicalH, {
          portrait: true,
          fullbleed: true,
          devicePixelRatio: dpr,
        });
        const scale = adaptive.scale;
        const stageLeft = Math.floor((width - adaptive.stageWidth) / 2);
        const stageTop = Math.floor((height - adaptive.stageHeight) / 2);
        const controlsY = bandBottom - stick / 2 - 22;
        const menuRowTop = controlsY - stick / 2 - 52;
        const dockH = Math.min(132, Math.max(DIALOGUE_DOCK_MIN_HEIGHT, Math.round(height * 0.16)));
        const dock: TouchLayout["dock"] = options.dialogueDock !== false
          ? {
              top: Math.max(topPad + 8, Math.round(menuRowTop - dockH - 8)),
              left: Math.round(safe.left + 8),
              width: Math.max(160, Math.floor(availW - 16)),
              height: dockH,
              scale: 1,
            }
          : null;
        let panel: TouchLayout["panel"] = null;
        if (options.windowPanel !== false) {
          const roomTop = topPad;
          const roomH = Math.max(200, menuRowTop - 4 - roomTop);
          const roomW = Math.max(160, availW - 8);
          const panelScale = Math.min(1, roomW / WINDOW_PANEL_WIDTH, roomH / WINDOW_PANEL_HEIGHT);
          const panelLogicalH = Math.max(WINDOW_PANEL_HEIGHT, Math.min(WINDOW_PANEL_MAX_HEIGHT, Math.floor(roomH / panelScale)));
          const h = panelLogicalH * panelScale;
          panel = {
            top: Math.round(Math.max(roomTop, menuRowTop - 4 - h)),
            left: Math.round(safe.left + (availW - WINDOW_PANEL_WIDTH * panelScale) / 2),
            scale: panelScale,
            height: panelLogicalH,
            room: { top: Math.round(roomTop), left: Math.round(safe.left + 4), width: Math.floor(roomW), height: Math.floor(roomH) },
          };
        }
        return {
          mode: "portrait",
          scale,
          stageLeft,
          stageTop,
          logicalWidth: adaptive.logicalWidth,
          logicalHeight: adaptive.logicalHeight,
          bandTop: Math.round(menuRowTop),
          bandBottom,
          controlsY,
          gutter: 0,
          stick,
          overlayControls: true,
          dock,
          panel,
          menuRow: Math.ceil(TOUCH_TARGET_MIN / (panel ? panel.scale : 1)),
        };
      }

      // DS식 세로(기본 추천): 상단 ~55%(태블릿은 ~66%) 세로 카메라 + 하단 전용 대사/전투/패드 덱.
      const usableH = Math.max(200, bandBottom - topPad);
      const minDeckH = controlsBlock + DIALOGUE_DOCK_MIN_HEIGHT + 16;
      const stageRatio = availW >= 600 ? 0.66 : 0.55;
      const stageAvailH = Math.max(180, Math.min(Math.round(usableH * stageRatio), Math.max(180, usableH - minDeckH)));
      const adaptive = calculateAdaptiveViewport(availW, stageAvailH, logicalW, logicalH, {
        portrait: true,
        devicePixelRatio: dpr,
      });
      const scale = adaptive.scale;
      const stageW = adaptive.stageWidth;
      const stageH = adaptive.stageHeight;
      const stageTop = Math.round(topPad);
      const stageLeft = Math.floor(safe.left + (availW - stageW) / 2);
      const bandTop = stageTop + stageH;
      let free = Math.max(0, bandBottom - bandTop - controlsBlock);
      let dock: TouchLayout["dock"] = null;
      // DS식 하단 덱의 대사창은 항상 화면 1x(글자 선명·크기 일정)로 놓는다. 화자 이름표가 상단 무대 경계를 넘지 않게 14px 여백을 둔다.
      if (options.dialogueDock !== false && free >= DIALOGUE_DOCK_MIN_HEIGHT + 16) {
        const dockH = Math.floor(Math.min(free - 16, Math.max(DIALOGUE_DOCK_MIN_HEIGHT, 128)));
        dock = { top: Math.round(bandTop + 14), left: Math.round(safe.left + 6), width: Math.max(160, Math.floor(availW - 12)), height: dockH, scale: 1 };
        free = Math.max(0, free - dockH - 18);
      }
      const controlsTop = dock ? dock.top + dock.height + 4 : bandTop;
      const controlsY = controlsTop + free * 0.45 + 52 + stick / 2;
      let panel: TouchLayout["panel"] = null;
      if (options.windowPanel !== false) {
        const menuRowTop = controlsY - stick / 2 - 52;
        const roomW = Math.max(160, availW - 8);
        const roomH = Math.max(200, menuRowTop - 4 - stageTop);
        const panelScale = Math.min(1, roomW / WINDOW_PANEL_WIDTH, roomH / WINDOW_PANEL_HEIGHT);
        const panelLogicalH = Math.max(WINDOW_PANEL_HEIGHT, Math.min(WINDOW_PANEL_MAX_HEIGHT, Math.floor(roomH / panelScale)));
        const h = panelLogicalH * panelScale;
        panel = {
          top: Math.round(Math.max(stageTop, menuRowTop - 4 - h)),
          left: Math.round(safe.left + (availW - WINDOW_PANEL_WIDTH * panelScale) / 2),
          scale: panelScale,
          height: panelLogicalH,
          room: { top: Math.round(stageTop), left: Math.round(safe.left + 4), width: Math.floor(roomW), height: Math.floor(roomH) },
        };
      }
      return {
        mode: "portrait",
        scale,
        stageLeft,
        stageTop,
        logicalWidth: adaptive.logicalWidth,
        logicalHeight: adaptive.logicalHeight,
        bandTop,
        bandBottom,
        controlsY,
        gutter: 0,
        stick,
        dock,
        panel,
        menuRow: Math.ceil(TOUCH_TARGET_MIN / (panel ? panel.scale : 1)),
      };
    }

    // adaptive 가로: 좌우 조작 칸 사이에 정수 배율 카메라를 여백 없이 채운다.
    const stickL = LANDSCAPE_STICK;
    const availH = Math.max(40, height - safe.top - safe.bottom);
    const gutterL = Math.round(LANDSCAPE_GUTTER + safe.left * 0.6);
    const gutterR = Math.round(LANDSCAPE_GUTTER + safe.right * 0.6);
    const availW = Math.max(40, width - gutterL - gutterR);
    const adaptive = calculateAdaptiveViewport(availW, availH, logicalW, logicalH, {
      portrait: false,
      devicePixelRatio: dpr,
    });
    const scale = adaptive.scale;
    const stageLeft = Math.floor(gutterL + (availW - adaptive.stageWidth) / 2);
    const stageTop = Math.floor(safe.top + (availH - adaptive.stageHeight) / 2);
    const controlsY = safe.top + availH * 0.62;
    return {
      mode: "landscape",
      scale,
      stageLeft,
      stageTop,
      logicalWidth: adaptive.logicalWidth,
      logicalHeight: adaptive.logicalHeight,
      bandTop: safe.top,
      bandBottom: height - safe.bottom,
      controlsY,
      gutter: Math.max(gutterL, gutterR),
      stick: stickL,
      dock: null,
      panel: null,
      menuRow: Math.ceil(TOUCH_TARGET_MIN / scale),
    };
  }

  if (portrait) {
    const controlsBlock = stick + 88; // 메뉴 줄(44 단추 + 8 틈) + 조이스틱 + 아래 숨 쉴 틈
    const reserve = controlsBlock + safe.bottom + 16;
    const topPad = Math.max(8, safe.top + 4);
    const availW = width - safe.left - safe.right;
    const availH = Math.max(40, height - reserve - topPad);
    const scale = calculatePlaySurfaceScale(availW, availH, logicalW, logicalH, scaleMode);
    const stageH = logicalH * scale;
    const stageW = logicalW * scale;
    const stageTop = Math.round(topPad);
    const stageLeft = Math.round(Math.max(safe.left, safe.left + (availW - stageW) / 2));
    const bandTop = stageTop + stageH;
    const bandBottom = height - safe.bottom;
    let free = Math.max(0, bandBottom - bandTop - controlsBlock);
    let dock: TouchLayout["dock"] = null;
    // 독 배율: 무대가 1배 미만이면 1배(글자를 키운다), 1배 이상이면 무대와 같은 배율(글자 크기는 그대로).
    // 4:3 무대(320×240)는 폰 세로에서 1.2배쯤이라 예전엔 독이 꺼지고 무대 아래 540px 가 비었다 — 대사가 지도를 덮은 채
    // 빈 띠만 남았다(2026-10-25 심판 J33). 띠가 남으면 배율과 상관없이 대사 창을 그 띠로 내린다.
    const dockScale = Math.max(1, scale);
    if (options.dialogueDock !== false && free >= (DIALOGUE_DOCK_MIN_HEIGHT + 8) * dockScale) {
      // 독 높이: 남는 띠에서 조작 자리를 뺀 만큼(선택지까지 들어가게), 단 화면 절반을 넘기지 않는다.
      const dockH = Math.floor(Math.min(free - 8, Math.max(DIALOGUE_DOCK_MIN_HEIGHT * dockScale, logicalH * 0.6 * dockScale)));
      dock = { top: Math.round(bandTop + 4), left: Math.round(safe.left), width: Math.floor(availW), height: dockH, scale: dockScale };
      free = Math.max(0, free - dockH - 8);
    }
    const controlsTop = dock ? dock.top + dock.height + 4 : bandTop;
    const controlsY = controlsTop + free * 0.4 + 52 + stick / 2;
    let panel: TouchLayout["panel"] = null;
    if (options.windowPanel !== false && scale < 1) {
      // 칸은 무대 위쪽부터 메뉴 단추 줄 바로 위까지에 들어간다. 아래(메뉴 단추 쪽)에 붙여 무대 위쪽이 되도록 많이 보이게 한다.
      const menuRowTop = controlsY - stick / 2 - 52;
      const room = { w: availW - 8, h: menuRowTop - 4 - stageTop };
      const panelScale = Math.min(1, room.w / WINDOW_PANEL_WIDTH, room.h / WINDOW_PANEL_HEIGHT);
      if (panelScale > scale) {
        // 높이가 남으면 칸을 아래로 늘린다(최대 400) — 메뉴 명령 줄을 44px 로 벌리고 돈·시간 창까지 들어가게.
        const panelLogicalH = Math.max(WINDOW_PANEL_HEIGHT, Math.min(WINDOW_PANEL_MAX_HEIGHT, Math.floor(room.h / panelScale)));
        const h = panelLogicalH * panelScale;
        panel = {
          top: Math.round(Math.max(stageTop, menuRowTop - 4 - h)),
          left: Math.round(safe.left + (availW - WINDOW_PANEL_WIDTH * panelScale) / 2),
          scale: panelScale,
          height: panelLogicalH,
          room: { top: Math.round(stageTop), left: Math.round(safe.left + 4), width: Math.floor(room.w), height: Math.floor(room.h) },
        };
      }
    }
    const menuRow = Math.ceil(TOUCH_TARGET_MIN / (panel ? panel.scale : scale));
    return { mode: "portrait", scale, stageLeft, stageTop, logicalWidth: logicalW, logicalHeight: logicalH, bandTop, bandBottom, controlsY, gutter: 0, stick, dock, panel, menuRow };
  }
  // 가로(2026-10-25 2판, 사용자 「가로에서 버튼도 잘 안 눌리고 경험도 구림 — 데스크톱과 같은 경험」):
  const stickL = LANDSCAPE_STICK;
  const availH = Math.max(40, height - safe.top - safe.bottom);
  const gutterL = Math.round(LANDSCAPE_GUTTER + safe.left * 0.6);
  const gutterR = Math.round(LANDSCAPE_GUTTER + safe.right * 0.6);
  const availW = Math.max(40, width - gutterL - gutterR);
  const scale = landscapeTouchScale(availW, availH, logicalW, logicalH, scaleMode);
  const stageW = logicalW * scale;
  const stageH = logicalH * scale;
  const stageLeft = Math.round(gutterL + (availW - stageW) / 2);
  const stageTop = Math.round(safe.top + (availH - stageH) / 2);
  const controlsY = safe.top + availH * 0.62;
  return { mode: "landscape", scale, stageLeft, stageTop, logicalWidth: logicalW, logicalHeight: logicalH, bandTop: safe.top, bandBottom: height - safe.bottom, controlsY, gutter: Math.max(gutterL, gutterR), stick: stickL, dock: null, panel: null, menuRow: Math.ceil(TOUCH_TARGET_MIN / scale) };
}

/**
 * 터치 가로 배율: 화면을 채운다. 정수 배율이 채움 배율의 90% 이상이면 정수(도트가 고르다), 아니면 채움 배율 그대로.
 * 폰은 기기 화소가 3배 안팎이라 비정수 배율의 도트 굵기 차이는 기기 화소 1개(3~4 중 1)로 눈에 거의 안 띈다 —
 * 정수 1배로 화면 3분의 1을 비우는 것보다 낫다. fit 정책 프로젝트는 원래대로 채움 배율.
 */
export function landscapeTouchScale(width: number, height: number, logicalW: number, logicalH: number, scaleMode: PlaySurfaceScaleMode): number {
  const contain = Math.min(width / logicalW, height / logicalH);
  if (!(contain > 0)) return 1;
  if (scaleMode === "fit") return contain;
  const whole = Math.floor(contain + 1e-6);
  return whole >= 1 && whole >= contain * 0.9 ? whole : contain;
}

/** 대사 독 끄기(비교·디버그): localStorage 「oprn-dialogue-dock」=0. */
function dialogueDockEnabled(): boolean {
  try { return window.localStorage.getItem("oprn-dialogue-dock") !== "0"; } catch { return true; }
}

/** 세로 창 칸 끄기(비교·디버그): localStorage 「oprn-window-panel」=0. */
function windowPanelEnabled(): boolean {
  try { return window.localStorage.getItem("oprn-window-panel") !== "0"; } catch { return true; }
}

function syncTouchLayout(
  viewport: HTMLElement,
  width: number,
  height: number,
  resolution: Readonly<PlayResolution>,
  scaleMode: PlaySurfaceScaleMode,
  portraitLayout: PortraitLayoutMode = "ds",
  onLogicalUpdate?: (next: Readonly<PlayResolution>) => void,
): void {
  const safe = readSafeAreaInsets(viewport);
  const dpr = typeof window === "undefined" ? 1 : window.devicePixelRatio || 1;
  const layout = calculateTouchLayout(width, height, resolution.width, resolution.height, safe, {
    scaleMode,
    portraitLayout,
    devicePixelRatio: dpr,
    dialogueDock: dialogueDockEnabled(),
    windowPanel: windowPanelEnabled(),
  });
  const activeLogical: Readonly<PlayResolution> = { width: layout.logicalWidth, height: layout.logicalHeight };
  const scale = layout.scale;
  viewport.dataset.layout = layout.mode;
  viewport.dataset.touchLayout = layout.mode;
  viewport.style.setProperty("--play-scale", String(scale));
  viewport.style.setProperty("--play-scale-x", String(scale));
  viewport.style.setProperty("--play-scale-y", String(scale));
  for (const side of ["top", "right", "bottom", "left"]) viewport.style.setProperty(`--play-crop-${side}`, "0px");
  viewport.style.setProperty("--play-visible-width", cssPx(activeLogical.width));
  viewport.style.setProperty("--play-visible-height", cssPx(activeLogical.height));
  viewport.style.setProperty("--play-stage-left", cssPx(layout.stageLeft));
  viewport.style.setProperty("--play-stage-top", cssPx(layout.stageTop));
  viewport.style.setProperty("--play-stage-width", cssPx(activeLogical.width * scale));
  viewport.style.setProperty("--play-stage-height", cssPx(activeLogical.height * scale));
  viewport.style.setProperty("--touch-band-top", cssPx(layout.bandTop));
  viewport.style.setProperty("--touch-band-bottom", cssPx(height - layout.bandBottom));
  viewport.style.setProperty("--touch-controls-y", cssPx(layout.controlsY));
  viewport.style.setProperty("--touch-gutter", cssPx(layout.gutter));
  viewport.style.setProperty("--touch-stick", cssPx(layout.stick));
  viewport.style.setProperty("--touch-menu-row", cssPx(layout.menuRow));
  viewport.style.setProperty("--touch-safe-left", cssPx(safe.left));
  viewport.style.setProperty("--touch-safe-right", cssPx(safe.right));
  if (layout.dock) {
    // 독은 무대의 자식(대사 창)을 무대 좌표로 옮기고 배율을 되돌려(dock.scale/scale) 원하는 화면 배율로 그린다.
    viewport.dataset.dialogueDock = "true";
    viewport.style.setProperty("--dock-top", cssPx((layout.dock.top - layout.stageTop) / scale));
    viewport.style.setProperty("--dock-left", cssPx((layout.dock.left - layout.stageLeft) / scale));
    viewport.style.setProperty("--dock-width", cssPx(layout.dock.width / layout.dock.scale));
    viewport.style.setProperty("--dock-height", cssPx(layout.dock.height / layout.dock.scale));
    viewport.style.setProperty("--dock-unscale", String(layout.dock.scale / scale));
    viewport.style.setProperty("--touch-controls-top", cssPx(layout.overlayControls ? layout.bandTop : layout.dock.top + layout.dock.height + 4));
  } else {
    delete viewport.dataset.dialogueDock;
    for (const name of ["--dock-top", "--dock-left", "--dock-width", "--dock-height", "--dock-unscale"]) viewport.style.removeProperty(name);
    viewport.style.setProperty("--touch-controls-top", cssPx(layout.bandTop));
  }
  if (layout.panel) {
    // 창 칸: 무대 자식(ESC 메뉴)은 무대 좌표·배율 되돌림으로, 뷰포트 자식(상점)은 화면 좌표·칸 배율로 옮긴다.
    const p = layout.panel;
    viewport.dataset.windowPanel = "true";
    viewport.style.setProperty("--panel-w", cssPx(WINDOW_PANEL_WIDTH));
    viewport.style.setProperty("--panel-h", cssPx(p.height));
    viewport.style.setProperty("--panel-top", cssPx((p.top - layout.stageTop) / scale));
    viewport.style.setProperty("--panel-left", cssPx((p.left - layout.stageLeft) / scale));
    viewport.style.setProperty("--panel-unscale", String(p.scale / scale));
    viewport.style.setProperty("--panel-scale", String(p.scale));
    viewport.style.setProperty("--panel-cx", cssPx(p.left + (WINDOW_PANEL_WIDTH * p.scale) / 2));
    viewport.style.setProperty("--panel-cy", cssPx(p.top + (p.height * p.scale) / 2));
    viewport.style.setProperty("--panel-room-top", cssPx(p.room.top));
    viewport.style.setProperty("--panel-room-left", cssPx(p.room.left));
    viewport.style.setProperty("--panel-room-w", cssPx(p.room.width));
    viewport.style.setProperty("--panel-room-h", cssPx(p.room.height));
  } else {
    delete viewport.dataset.windowPanel;
    for (const name of ["--panel-w", "--panel-h", "--panel-top", "--panel-left", "--panel-unscale", "--panel-scale", "--panel-cx", "--panel-cy", "--panel-room-top", "--panel-room-left", "--panel-room-w", "--panel-room-h"]) viewport.style.removeProperty(name);
  }
  onLogicalUpdate?.(activeLogical);
  // 상점 배치: 창 칸 안이면 칸 크기(320×300 = 작은 배치), 아니면 논리 해상도로 고른다.
  viewport.dataset.shopFit = layout.panel ? "tiny" : shopFitFor(activeLogical);
  // 세로 풀블리드 또는 가로에서 무대가 조작 칸까지 넓어지면 조작은 무대 위에 반투명하게 얹힌다(mobileUi.css).
  const overlay = layout.overlayControls === true
    || (layout.mode === "landscape" && (layout.stageLeft < layout.gutter - 1 || layout.stageLeft + activeLogical.width * scale > width - layout.gutter + 1));
  if (overlay) viewport.dataset.touchOverlay = "true";
  else delete viewport.dataset.touchOverlay;
  viewport.dataset.scale = scale.toFixed(3);
  syncMobileUiMetrics(viewport, width, height, scale, true);
}

/** 세로 화면 안내문 — 브라우저 언어(ko/ja/zh/그 외 en)로. 게임 글자는 아니므로 프로젝트 언어와 무관하다. */
function rotateHintText(): string {
  const lang = (typeof navigator !== "undefined" ? navigator.language : "en").toLowerCase();
  if (lang.startsWith("ko")) return "가로로 돌리면 화면이 커져요";
  if (lang.startsWith("ja")) return "横向きにすると大きく表示されます";
  if (lang.startsWith("zh")) return "横屏显示画面更大";
  return "Rotate your phone for a bigger screen";
}

/** 가로 폭이 무대를 겨우 덮고 세로가 한참 남을 때만 세로 배치(남는 높이가 무대의 절반 이상). */
function isPortraitViewport(w: number, h: number, logicalW: number, logicalH: number, scale: number): boolean {
  return h - logicalH * scale >= logicalH * scale * 0.5 && w < logicalW * scale * 1.5 + 1;
}

function cssPx(value: number): string {
  return `${Math.round(value * 1000) / 1000}px`;
}
