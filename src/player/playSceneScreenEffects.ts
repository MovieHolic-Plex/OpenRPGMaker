import { dialogueHost } from "@/player/playSceneDom";
import { armDialogueConfirmRelease } from "@/player/confirmMashGuard";
import { el } from "@/util/dom";
import { restoreTintAfterFlash } from "@/player/screen/flashTint";
import { FADE_OUT_TINT } from "@/player/interpreter/screenEffectPlan";
import {
  interpolateRgba,
  isVisibleTint,
  parseTintColor,
  rgbaEqual,
  rgbaToCss,
  TRANSPARENT_TINT,
  type Rgba,
} from "@/player/screen/tintModel";
import { CUTSCENE_HUD_HIDDEN_CLASS, isCutsceneHudHidden } from "@/player/cutsceneControl";
import type { PlaySceneContext } from "@/player/playSceneTypes";
import {
  interpolateScreenFilter,
  isNeutralScreenFilter,
  NEUTRAL_SCREEN_FILTER,
  normalizeScreenFilter,
  screenFilterCss,
  screenFilterEqual,
  type ScreenFilter,
} from "@/project/eventCommands/screenFilter";

// tint/hide screen 같은 "지속형" 화면 효과를 DOM 오버레이로 반영한다.
// 날씨는 Phaser 전용 레이어가 소유하며 이 경로에서는 다루지 않는다.
// 색조는 tintDurationMs 가 있으면 목표 색으로 점진 트윈(requestAnimationFrame)한다.
// 일회형 효과(flash/shake)는 Phaser 카메라 API 로 별도 처리되며 여기서 다루지 않는다.
type FlashHold = { readonly color: Rgba; readonly peakUntil: number; readonly until: number };
const flashHolds = new WeakMap<HTMLElement, FlashHold>();

/** 화면 위 DOM 층(색조·레터박스)이 붙는 무대. */
export function screenOverlayHost(scene: PlaySceneContext): HTMLElement | undefined {
  return overlayHost(scene);
}

function overlayHost(scene: PlaySceneContext): HTMLElement | undefined {
  const canvas = scene.game?.canvas;
  const stage = canvas instanceof HTMLElement ? canvas.closest(".play-stage") : null;
  if (stage instanceof HTMLElement) return stage;
  const fromRegistry = dialogueHost(scene);
  if (fromRegistry) return fromRegistry;
  const parent = canvas?.parentElement;
  return parent instanceof HTMLElement ? parent : undefined;
}

/**
 * 컷신 입력 잠금(또는 `hideHud`)에 맞춰 `.play-stage` 에 HUD 억제 클래스를 켠다/끈다.
 *
 * 대화창이 HUD 를 숨기는 방식(`.play-stage:has(> .dialogue-overlay:not(:empty)) > .hand-slot`)
 * 과 같은 계열로, 실제 `display:none` 규칙은 styles/runtime/playSurface.css 가 소유한다.
 * 대사 없이 픽처·카메라만 흐르는 비트에서는 대화창이 비어 있어 그 `:has()` 규칙이 걸리지
 * 않으므로, 잠금 자체를 보는 이 경로가 따로 필요하다.
 */
export function syncCutsceneHudVisibility(scene: PlaySceneContext): void {
  const host = overlayHost(scene);
  if (!host) return;
  const hidden = scene.session ? isCutsceneHudHidden(scene.session) : false;
  host.classList.toggle(CUTSCENE_HUD_HIDDEN_CLASS, hidden);
}

/** Phaser camera.flash 는 swiftshader Test Play 에서 픽셀이 안 바뀐다. DOM 오버레이로 유지한다. */
export function holdScreenFlash(scene: PlaySceneContext, color: Rgba, durationMs: number): void {
  const host = overlayHost(scene);
  if (!host) return;
  // 플래시는 번쩍이고 걷혀야 한다. 예전에는 전체 시간(호출자가 최소 800ms 로 늘린다) 내내 85% 단색으로 덮었다가
  // 한 번에 꺼져, 300ms 짜리 빨강 플래시가 0.8초 동안 화면 전체를 빨간 판으로 바꿨다(폴른 스타 하늘탑 녹화 2026-11-01).
  // 처음 잠깐(전체의 1/5, 60~160ms) 그 색으로 덮고, 남은 시간 동안 투명해진다. 첫 프레임은 그대로라 Test Play 캡처에도 남는다.
  const total = Math.max(80, durationMs);
  const start = nowMs();
  const hold: FlashHold = { color, peakUntil: start + flashPeakMs(total), until: start + total };
  flashHolds.set(host, hold);
  setImmediateColor(host, color, "screen-flash");
  if (typeof requestAnimationFrame !== "function") return;
  const tick = (): void => {
    if (flashHolds.get(host) !== hold) return;
    const now = nowMs();
    if (now >= hold.until) return;
    setImmediateColor(host, flashColorAt(hold, now), "screen-flash");
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}

/** 플래시가 꽉 찬 색으로 머무는 시간 — 전체의 1/5, 60~160ms. */
export function flashPeakMs(totalMs: number): number {
  return Math.min(totalMs, Math.max(60, Math.min(160, Math.round(totalMs * 0.2))));
}

function flashColorAt(hold: FlashHold, now: number): Rgba {
  if (now <= hold.peakUntil) return hold.color;
  const left = Math.max(0, 1 - (now - hold.peakUntil) / Math.max(1, hold.until - hold.peakUntil));
  return { ...hold.color, a: hold.color.a * left };
}

/**
 * 이벤트가 「화면 효과 fadeOut」으로 화면을 덮은 채 끝나면(맵 이벤트는 장소 이동에서 끝나므로 이동 뒤의 fadeIn 이
 * 돌지 않는다) 조작이 돌아온 주인공이 검은 화면 속을 걷게 된다 — 출하 플레이어 실측(2026-10-29 maou-konbini S1).
 * 잠깐 기다려 다음 자동 장면이 이어받지 않았고(running 아님·입력 켜짐) 여전히 완전 검정 fadeOut 색조뿐이면 걷어 낸다.
 * 「화면 숨기기」(hidden)·다른 색조는 저자의 뜻이라 건드리지 않는다.
 */
export function releaseOrphanedFadeOut(scene: PlaySceneContext, delayMs = 450): void {
  const session = scene.session;
  const check = () => {
    if (scene.session !== session || scene.running || !scene.inputEnabled || scene.sys?.isActive() === false) return;
    const screen = session.m2Runtime?.screen;
    if (!screen || screen.hidden === true || screen.tint !== FADE_OUT_TINT) return;
    armDialogueConfirmRelease();
    screen.tint = "none";
    screen.tintDurationMs = 500;
    syncScreenEffects(scene);
  };
  setTimeout(check, delayMs);
}

export function syncScreenEffects(scene: PlaySceneContext): void {
  const host = overlayHost(scene);
  if (!host) return;

  const flash = flashHolds.get(host);
  if (flash && nowMs() < flash.until) {
    setImmediateColor(host, flashColorAt(flash, nowMs()), "screen-flash");
    return;
  }
  if (flash) flashHolds.delete(host);

  const screen = scene.session.m2Runtime?.screen;
  // 플래시가 색조 칸을 빌린 뒤 기한이 지났으면, 그 전에 있던 색조로 되돌린다.
  // 홀드가 아직 보이면 위에서 이미 돌아갔으므로 여기서는 플래시가 끝난 프레임만 정리한다.
  if (screen && typeof screen.flashUntilMs === "number" && nowMs() >= screen.flashUntilMs) {
    restoreTintAfterFlash(screen);
  }
  // 숨기기/표시가 방금 건 페이드. 한 번 읽고 지워서, 불러온 숨김 화면은 다시 페이드하지 않는다.
  const fadeMs = screen?.hideFadeMs ?? 0;
  if (fadeMs > 0 && screen) delete screen.hideFadeMs;
  const hidden = screen?.hidden === true;
  // 우선순위: 화면 숨김(페이드 또는 즉시 검정) > 색조(트윈 가능).
  if (hidden) {
    applyTintColor(host, { r: 0, g: 0, b: 0, a: 1 }, fadeMs, "screen-hidden");
    return;
  }
  const target = parseTintColor(screen?.tint);
  const durationMs = fadeMs > 0 ? fadeMs : (screen?.tintDurationMs ?? 0);
  applyTintColor(host, target, durationMs, "screen-tint");
  applyScreenFilter(host, screen?.filter ? normalizeScreenFilter(screen.filter) : NEUTRAL_SCREEN_FILTER, durationMs);
}

// ---------------------------------------------------------------------------
// 색 필터(채도·흑백·세피아) — 색조 오버레이와 따로 간다. 오버레이는 색을 얹고, 필터는 아래 그림의 색을 바꾼다.
// `.play-stage` 위의 투명 레이어에 backdrop-filter 를 걸어 맵·캐릭터·픽처를 한꺼번에 거른다(대화창 위는 z 로 비켜 간다).
// 전환 시간은 색조와 같은 tintDurationMs 다.
// ---------------------------------------------------------------------------

type FilterAnim = {
  displayed: ScreenFilter;
  from: ScreenFilter;
  to: ScreenFilter;
  startedAt: number;
  durationMs: number;
  rafId: number;
};

const filterAnimations = new WeakMap<HTMLElement, FilterAnim>();

function filterAnimFor(host: HTMLElement): FilterAnim {
  let anim = filterAnimations.get(host);
  if (!anim) {
    anim = {
      displayed: NEUTRAL_SCREEN_FILTER,
      from: NEUTRAL_SCREEN_FILTER,
      to: NEUTRAL_SCREEN_FILTER,
      startedAt: 0,
      durationMs: 0,
      rafId: 0,
    };
    filterAnimations.set(host, anim);
  }
  return anim;
}

function applyScreenFilter(host: HTMLElement, target: ScreenFilter, durationMs: number): void {
  const anim = filterAnimFor(host);
  // 이미 같은 목표로 트윈 중이면 매 동기화마다 다시 시작하지 않는다.
  if (screenFilterEqual(anim.to, target) && anim.durationMs > 0) return;
  if (durationMs <= 0 || screenFilterEqual(anim.displayed, target)) {
    anim.displayed = target;
    anim.from = target;
    anim.to = target;
    anim.durationMs = 0;
    renderFilter(host, target);
    return;
  }
  anim.from = anim.displayed;
  anim.to = target;
  anim.startedAt = nowMs();
  anim.durationMs = durationMs;
  if (typeof requestAnimationFrame !== "function") {
    anim.displayed = target;
    anim.durationMs = 0;
    renderFilter(host, target);
    return;
  }
  if (anim.rafId !== 0) return;
  const tick = (): void => {
    const t = anim.durationMs <= 0 ? 1 : Math.max(0, Math.min(1, (nowMs() - anim.startedAt) / anim.durationMs));
    anim.displayed = interpolateScreenFilter(anim.from, anim.to, t);
    renderFilter(host, anim.displayed);
    if (t >= 1) {
      anim.displayed = anim.to;
      anim.from = anim.to;
      anim.durationMs = 0;
      anim.rafId = 0;
      return;
    }
    anim.rafId = requestAnimationFrame(tick);
  };
  anim.rafId = requestAnimationFrame(tick);
}

const FILTER_LAYER_TESTID = "runtime-screen-filter";

function renderFilter(host: HTMLElement, filter: ScreenFilter): void {
  const css = screenFilterCss(filter);
  let layer = host.querySelector<HTMLElement>(`[data-testid='${FILTER_LAYER_TESTID}']`);
  if (isNeutralScreenFilter(filter) || !css) {
    layer?.remove();
    return;
  }
  if (!layer) {
    layer = el("div", {
      class: "runtime-screen-filter",
      dataset: { testid: FILTER_LAYER_TESTID },
    });
    host.append(layer);
  }
  layer.style.position = "absolute";
  layer.style.inset = "0";
  // 색조 오버레이(40) 바로 아래 — 필터가 먼저 그림을 거르고 색조가 그 위에 얹힌다. 대화창(39)보다는 위라 대사도 같이 바랜다.
  layer.style.zIndex = "39";
  layer.style.pointerEvents = "none";
  layer.style.setProperty("backdrop-filter", css);
  layer.style.setProperty("-webkit-backdrop-filter", css);
  layer.dataset.filter = css;
}

type TintAnim = {
  displayed: Rgba;
  from: Rgba;
  to: Rgba;
  startedAt: number;
  durationMs: number;
  rafId: number;
  mode: string;
};

const tintAnimations = new WeakMap<HTMLElement, TintAnim>();

function nowMs(): number {
  return typeof performance !== "undefined" && typeof performance.now === "function"
    ? performance.now()
    : 0;
}

function animFor(host: HTMLElement): TintAnim {
  let anim = tintAnimations.get(host);
  if (!anim) {
    anim = {
      displayed: TRANSPARENT_TINT,
      from: TRANSPARENT_TINT,
      to: TRANSPARENT_TINT,
      startedAt: 0,
      durationMs: 0,
      rafId: 0,
      mode: "screen-tint",
    };
    tintAnimations.set(host, anim);
  }
  return anim;
}

/**
 * 화면 효과 층(z 27, 캔버스 위)이 화면을 불투명하게 덮었거나 덮어 가는 중인지.
 * - `null`: 덮지 않는다(투명·반투명 색조, 걷히는 중) — 그 아래 카메라 페이드가 보인다.
 * - `0`: 이미 불투명하게 덮었다 — 그 아래 카메라 페이드는 보이지 않는다.
 * - 양수: 불투명으로 가는 트윈이 이만큼 남았다.
 * 장소 이동(playSceneMapCommands.transferTo)이 「보이지 않는 카메라 페이드」를 건너뛰는 데 쓴다.
 */
export function screenCoverRemainingMs(scene: PlaySceneContext): number | null {
  const host = overlayHost(scene);
  if (!host) return null;
  const anim = tintAnimations.get(host);
  // 플래시는 곧 걷히는 한순간이라 덮개로 치지 않는다.
  if (!anim || anim.mode === "screen-flash") return null;
  const opaque = (color: Rgba): boolean => color.a >= 0.999;
  if (anim.durationMs <= 0 || anim.rafId === 0) return opaque(anim.displayed) ? 0 : null;
  if (!opaque(anim.to)) return null;
  return Math.max(0, anim.startedAt + anim.durationMs - nowMs());
}

function setImmediateColor(host: HTMLElement, color: Rgba, mode: string): void {
  const anim = animFor(host);
  anim.displayed = color;
  anim.from = color;
  anim.to = color;
  anim.durationMs = 0;
  anim.mode = mode;
  renderColor(host, color, mode);
}

function applyTintColor(host: HTMLElement, target: Rgba, durationMs: number, mode: string): void {
  const anim = animFor(host);
  // 화면 숨기기 페이드는 시간을 한 번만 읽는다(hideFadeMs) — 다음 갱신은 0 으로 오므로, 같은 검정으로 가는 중이면 그대로 둔다.
  // (#3743 의 «시간이 바뀐 명령은 새로 시작» 과 #3831 의 «갱신이 숨기기를 끊지 않는다» 를 함께 지킨다. 두 병합이 시간 같음 조건만 남겨 후자가 깨졌다.)
  const sameTween = durationMs === anim.durationMs || (durationMs <= 0 && mode === "screen-hidden");
  if (rgbaEqual(anim.to, target) && anim.durationMs > 0 && anim.mode === mode && sameTween) return;
  if (durationMs <= 0 || rgbaEqual(anim.displayed, target)) {
    anim.displayed = target;
    anim.from = target;
    anim.to = target;
    anim.durationMs = 0;
    anim.mode = mode;
    renderColor(host, target, mode);
    return;
  }
  anim.from = anim.displayed;
  anim.to = target;
  anim.startedAt = nowMs();
  anim.durationMs = durationMs;
  anim.mode = mode;
  ensureTintTicker(host, anim);
}

function ensureTintTicker(host: HTMLElement, anim: TintAnim): void {
  if (typeof requestAnimationFrame !== "function") {
    anim.displayed = anim.to;
    anim.durationMs = 0;
    renderColor(host, anim.to, anim.mode);
    return;
  }
  if (anim.rafId !== 0) return;
  const tick = (): void => {
    const t = anim.durationMs <= 0 ? 1 : Math.max(0, Math.min(1, (nowMs() - anim.startedAt) / anim.durationMs));
    anim.displayed = interpolateRgba(anim.from, anim.to, t);
    renderColor(host, anim.displayed, anim.mode);
    if (t >= 1) {
      anim.displayed = anim.to;
      anim.from = anim.to;
      anim.durationMs = 0;
      anim.rafId = 0;
      return;
    }
    anim.rafId = requestAnimationFrame(tick);
  };
  anim.rafId = requestAnimationFrame(tick);
}

function renderColor(host: HTMLElement, color: Rgba, mode: string): void {
  if (!isVisibleTint(color)) {
    removeScreenLayer(host);
    return;
  }
  upsertScreenLayer(host, rgbaToCss(color), mode);
}

/** 화면 효과 층의 z-index — `.runtime-screen-effect`(tabs-b-status-menu-main.css)와 같은 값. */
export const SCREEN_EFFECT_Z_INDEX = 27;

function upsertScreenLayer(host: HTMLElement, background: string, mode: string): void {
  let layer = host.querySelector<HTMLElement>("[data-testid='runtime-screen-effect']");
  if (!layer) {
    layer = el("div", {
      class: "runtime-screen-effect",
      dataset: { testid: "runtime-screen-effect" },
    });
    host.append(layer);
  }
  layer.style.position = "absolute";
  layer.style.inset = "0";
  // 화면 효과(색조·플래시·페이드·숨기기)는 **그림 위, UI 아래**다(RM 규칙 — 색조는 메시지 창을 물들이지 않는다).
  // 밴드는 dialogue.css 머리 주석: 픽처 26 < 화면 효과 27 < 타이머 29 < 미니맵·HUD 30 < 대사창 39.
  // 예전 인라인 40 은 CSS(30)를 덮어 대사창 위로 올라가, 회상 세피아가 대사까지 뿌옇게 했다(2026-09-27).
  layer.style.zIndex = String(SCREEN_EFFECT_Z_INDEX);
  layer.style.pointerEvents = "none";
  layer.style.background = background;
  layer.dataset.mode = mode;
}

function removeScreenLayer(host: HTMLElement): void {
  host.querySelector("[data-testid='runtime-screen-effect']")?.remove();
}

type PictureShakeState = {
  rafId: number;
  readonly cancel: () => void;
};
const activePictureShakes = new WeakMap<HTMLElement, PictureShakeState>();

/**
 * 픽처 레이어(.picture-layer)도 카메라 흔들림과 함께 흔든다.
 * Phaser `cameras.main.shake` 는 캔버스만 흔들어, 배경 그림이 화면을 덮는 컷신(트럭 충돌 등)이나
 * 맵 위 픽처 배우에서는 흔들림이 0px 로 보이지 않았다.
 */
export function shakePictureLayers(
  scene: PlaySceneContext,
  intensity: number,
  durationMs: number,
  direction: "both" | "horizontal" | "vertical" = "both"
): () => void {
  const host = overlayHost(scene);
  if (!host || durationMs <= 0) return () => undefined;
  activePictureShakes.get(host)?.cancel();
  const layers = (): HTMLElement[] => [...host.querySelectorAll<HTMLElement>(".picture-layer")];
  const clear = (): void => {
    for (const layer of layers()) {
      if (layer.style.transform) layer.style.transform = "";
    }
  };
  const safeIntensity = Number.isFinite(intensity) ? Math.max(1, Math.min(10, intensity)) : 3;
  const amp = Math.max(2, Math.min(14, Math.round(safeIntensity * 1.1)));
  const start = nowMs();
  let stopped = false;
  const state: PictureShakeState = {
    rafId: 0,
    cancel: () => {
      if (stopped) return;
      stopped = true;
      if (state.rafId !== 0 && typeof cancelAnimationFrame === "function") {
        cancelAnimationFrame(state.rafId);
        state.rafId = 0;
      }
      if (activePictureShakes.get(host) === state) activePictureShakes.delete(host);
      clear();
    },
  };
  activePictureShakes.set(host, state);
  const apply = (elapsed: number): void => {
    const t = Math.max(0, Math.min(1, elapsed / durationMs));
    const damp = (1 - t) * (1 - t);
    // 첫 프레임부터 강한 충격이 느껴지도록 코사인(t=0 → +1)으로 시작하고 감쇠시킨다.
    const dx = direction === "vertical" ? 0 : Math.round(Math.cos(elapsed * 0.068) * amp * damp);
    const dy = direction === "horizontal" ? 0 : Math.round(Math.sin(elapsed * 0.089 + 0.7) * amp * 0.75 * damp);
    const value = dx === 0 && dy === 0 ? "" : `translate(${dx}px, ${dy}px)`;
    for (const layer of layers()) {
      if (layer.style.transform !== value) layer.style.transform = value;
    }
  };
  apply(0);
  if (typeof requestAnimationFrame !== "function") {
    state.cancel();
    return () => undefined;
  }
  const tick = (): void => {
    if (stopped || activePictureShakes.get(host) !== state) return;
    const elapsed = nowMs() - start;
    if (elapsed >= durationMs) {
      state.cancel();
      return;
    }
    apply(elapsed);
    state.rafId = requestAnimationFrame(tick);
  };
  state.rafId = requestAnimationFrame(tick);
  return state.cancel;
}
