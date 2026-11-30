// 2차 확장 이벤트 커맨드 런타임 실행기 (PlayScene DOM 오버레이 + Phaser 월드 연출).
import { TILE_SIZE } from "@/assets/bundled";
import { prefersReducedMotion } from "@/player/characterLanding";
import { characterSpriteY, footprintSpriteX, updateCharacterDepth } from "@/player/characterDepth";
import { dialogueHost } from "@/player/playSceneDom";
import { spriteReliefLiftPx } from "@/player/playSceneRelief";
import type { PlaySceneContext } from "@/player/playSceneTypes";
import { runtimeMapWorldScale } from "@/player/runtimeViewScale";
import { canMove, inBounds } from "@/project/collision";
import {
  ACTION_GAUGE_STYLE_LABELS,
  clampActionGaugeDurationMs,
  clampImpactDurationMs,
  clampImpactHitstopMs,
  clampImpactShakeIntensity,
  clampInputTextMaxLength,
  clampLocationBannerDurationMs,
  clampPushPullSpeed,
  clampPushPullSteps,
  clampSpeechBubbleDurationMs,
  DOCUMENT_STYLE_LABELS,
  type ActionGaugeStyle,
  type DocumentStyle,
  type ImpactFrameFlashColor,
  type ImpactFramePreset,
  type LocationBannerTheme,
  type PushPullDirection,
  type PushPullMode,
  type SpeechBubbleMood,
} from "@/project/expansionCommands";
import { runtimeEventViewById } from "@/project/runtimeEventState";
import { store } from "@/project/store";
import { mapTileSize } from "@/project/tileGeometry";
import type { Dir, ShowAnimationTarget } from "@/project/types";
import { el } from "@/util/dom";

export type InputTextRuntimeStep = {
  readonly stringVariableId: string;
  readonly prompt: string;
  readonly placeholder: string;
  readonly defaultValue: string;
  readonly maxLength: number;
  readonly allowCancel: boolean;
};

export type InputTextRuntimeResult = {
  readonly cancelled: boolean;
  readonly value: string;
};

export function playInputTextOverlay(
  scene: PlaySceneContext,
  step: InputTextRuntimeStep,
  signal?: AbortSignal
): Promise<InputTextRuntimeResult> {
  const host = dialogueHost(scene);
  if (!host) return Promise.resolve({ cancelled: false, value: step.defaultValue });
  const maxLen = clampInputTextMaxLength(step.maxLength);

  return new Promise<InputTextRuntimeResult>((resolve) => {
    const overlay = el("div", {
      class: "oprn-exp-modal-backdrop",
      dataset: { testid: "runtime-input-text", playInputOwner: "play-ui" },
    });
    const card = el("div", { class: "oprn-exp-input-card" });
    const title = el("div", {
      class: "oprn-exp-input-prompt",
      text: step.prompt || "내용을 입력하세요",
      dataset: { testid: "runtime-input-text-prompt" },
    });
    const input = el("input", {
      class: "oprn-exp-input-field",
      attrs: {
        type: "text",
        maxlength: String(maxLen),
        placeholder: step.placeholder || "여기에 입력...",
        autocomplete: "off",
      },
      value: step.defaultValue.slice(0, maxLen),
      dataset: { testid: "runtime-input-text-field" },
    }) as HTMLInputElement;
    const counter = el("div", {
      class: "oprn-exp-input-counter",
      text: `${[...input.value].length} / ${maxLen}`,
      dataset: { testid: "runtime-input-text-counter" },
    });
    const okBtn = el("button", {
      class: "oprn-exp-btn primary",
      text: "확인",
      attrs: { type: "button" },
      dataset: { testid: "runtime-input-text-ok" },
    });
    const actionsChildren: HTMLElement[] = [];
    if (step.allowCancel) {
      actionsChildren.push(
        el("button", {
          class: "oprn-exp-btn",
          text: "취소",
          attrs: { type: "button" },
          dataset: { testid: "runtime-input-text-cancel" },
          on: { click: () => finish(true) },
        })
      );
    }
    actionsChildren.push(okBtn);
    const actions = el("div", { class: "oprn-exp-actions", children: actionsChildren });
    card.append(title, input, el("div", { class: "oprn-exp-input-foot", children: [counter, actions] }));
    overlay.append(card);
    host.append(overlay);

    let done = false;
    const finish = (cancelled: boolean): void => {
      if (done) return;
      done = true;
      document.removeEventListener("keydown", onKey, true);
      signal?.removeEventListener("abort", onAbort);
      overlay.remove();
      resolve({ cancelled, value: cancelled ? "" : input.value.slice(0, maxLen) });
    };
    const onAbort = (): void => finish(true);
    const onKey = (ev: KeyboardEvent): void => {
      if (ev.key === "Enter" && !ev.isComposing) {
        ev.preventDefault();
        ev.stopImmediatePropagation();
        finish(false);
      } else if (ev.key === "Escape" && step.allowCancel) {
        ev.preventDefault();
        ev.stopImmediatePropagation();
        finish(true);
      } else {
        ev.stopPropagation();
      }
    };

    input.addEventListener("input", () => {
      counter.textContent = `${[...input.value].length} / ${maxLen}`;
    });
    okBtn.addEventListener("click", () => finish(false));
    document.addEventListener("keydown", onKey, true);
    signal?.addEventListener("abort", onAbort, { once: true });
    scene.events.once("shutdown", () => finish(true));
    queueMicrotask(() => input.focus());
  });
}

export type ReadDocumentRuntimeStep = {
  readonly title: string;
  readonly subtitle?: string;
  readonly style: DocumentStyle;
  readonly pages: readonly string[];
};

export function playReadDocumentOverlay(
  scene: PlaySceneContext,
  step: ReadDocumentRuntimeStep,
  signal?: AbortSignal
): Promise<void> {
  const host = dialogueHost(scene);
  if (!host) return Promise.resolve();
  const pages = step.pages.length > 0 ? step.pages : [""];

  return new Promise<void>((resolve) => {
    let pageIndex = 0;
    const overlay = el("div", {
      class: "oprn-exp-modal-backdrop",
      dataset: { testid: "runtime-read-document", docStyle: step.style, playInputOwner: "play-ui" },
    });
    const sheet = el("div", {
      class: `oprn-exp-doc-sheet oprn-exp-doc-${step.style}`,
      dataset: { testid: "runtime-read-document-sheet" },
    });
    const badge = el("div", {
      class: "oprn-exp-doc-badge",
      text: DOCUMENT_STYLE_LABELS[step.style],
    });
    const heading = el("div", {
      class: "oprn-exp-doc-title",
      text: step.title || "기록 문서",
      dataset: { testid: "runtime-read-document-title" },
    });
    const sub = step.subtitle
      ? el("div", { class: "oprn-exp-doc-subtitle", text: step.subtitle })
      : null;
    const body = el("div", {
      class: "oprn-exp-doc-body",
      dataset: { testid: "runtime-read-document-body" },
    });
    const pageIndicator = el("span", {
      class: "oprn-exp-doc-page",
      dataset: { testid: "runtime-read-document-page" },
    });
    const prevBtn = el("button", {
      class: "oprn-exp-btn",
      text: "◀ 이전",
      attrs: { type: "button" },
      dataset: { testid: "runtime-read-document-prev" },
    }) as HTMLButtonElement;
    const nextBtn = el("button", {
      class: "oprn-exp-btn primary",
      text: "다음 ▶",
      attrs: { type: "button" },
      dataset: { testid: "runtime-read-document-next" },
    }) as HTMLButtonElement;
    const closeBtn = el("button", {
      class: "oprn-exp-btn",
      text: "닫기",
      attrs: { type: "button" },
      dataset: { testid: "runtime-read-document-close" },
    }) as HTMLButtonElement;

    const syncPage = (): void => {
      body.textContent = pages[pageIndex] ?? "";
      pageIndicator.textContent = `${pageIndex + 1} / ${pages.length}`;
      prevBtn.disabled = pageIndex <= 0;
      prevBtn.hidden = pages.length <= 1;
      const isLast = pageIndex >= pages.length - 1;
      nextBtn.hidden = isLast;
      closeBtn.className = isLast ? "oprn-exp-btn primary" : "oprn-exp-btn";
    };

    let done = false;
    const finish = (): void => {
      if (done) return;
      done = true;
      document.removeEventListener("keydown", onKey, true);
      signal?.removeEventListener("abort", finish);
      overlay.remove();
      resolve();
    };

    prevBtn.addEventListener("click", () => {
      if (pageIndex > 0) {
        pageIndex -= 1;
        syncPage();
      }
    });
    nextBtn.addEventListener("click", () => {
      if (pageIndex < pages.length - 1) {
        pageIndex += 1;
        syncPage();
      } else {
        finish();
      }
    });
    closeBtn.addEventListener("click", finish);

    const onKey = (ev: KeyboardEvent): void => {
      if (ev.key === "ArrowLeft") {
        ev.preventDefault();
        ev.stopImmediatePropagation();
        if (pageIndex > 0) {
          pageIndex -= 1;
          syncPage();
        }
      } else if (ev.key === "ArrowRight" || ev.key === "Enter" || ev.key === " " || ev.key === "z" || ev.key === "Z") {
        ev.preventDefault();
        ev.stopImmediatePropagation();
        if (pageIndex < pages.length - 1) {
          pageIndex += 1;
          syncPage();
        } else {
          finish();
        }
      } else if (ev.key === "Escape" || ev.key === "x" || ev.key === "X") {
        ev.preventDefault();
        ev.stopImmediatePropagation();
        finish();
      }
    };

    const foot = el("div", {
      class: "oprn-exp-doc-foot",
      children: [pageIndicator, el("div", { class: "oprn-exp-actions", children: [prevBtn, nextBtn, closeBtn] })],
    });
    sheet.append(badge, heading, ...(sub ? [sub] : []), body, foot);
    overlay.append(sheet);
    syncPage();
    host.append(overlay);

    document.addEventListener("keydown", onKey, true);
    signal?.addEventListener("abort", finish, { once: true });
    scene.events.once("shutdown", finish);
  });
}

export type ActionGaugeRuntimeStep = {
  readonly label: string;
  readonly durationMs: number;
  readonly style: ActionGaugeStyle;
  readonly allowCancel: boolean;
};

export function playActionGaugeOverlay(
  scene: PlaySceneContext,
  step: ActionGaugeRuntimeStep,
  signal?: AbortSignal
): Promise<boolean> {
  const host = dialogueHost(scene);
  const duration = clampActionGaugeDurationMs(step.durationMs);
  if (!host) return Promise.resolve(true);

  return new Promise<boolean>((resolve) => {
    const overlay = el("div", {
      class: `oprn-exp-gauge-card oprn-exp-gauge-${step.style}`,
      dataset: { testid: "runtime-action-gauge", gaugeStyle: step.style, playInputOwner: "play-ui" },
    });
    const tag = el("span", { class: "oprn-exp-gauge-tag", text: ACTION_GAUGE_STYLE_LABELS[step.style] });
    const title = el("span", {
      class: "oprn-exp-gauge-label",
      text: step.label || `${ACTION_GAUGE_STYLE_LABELS[step.style]} 중...`,
      dataset: { testid: "runtime-action-gauge-label" },
    });
    const pct = el("span", { class: "oprn-exp-gauge-pct", text: "0%" });
    const head = el("div", { class: "oprn-exp-gauge-head", children: [tag, title, pct] });
    const track = el("div", { class: "oprn-exp-gauge-track" });
    const fill = el("div", {
      class: "oprn-exp-gauge-fill",
      dataset: { testid: "runtime-action-gauge-fill" },
    });
    track.append(fill);
    overlay.append(head, track);

    if (step.allowCancel) {
      overlay.append(
        el("button", {
          class: "oprn-exp-gauge-cancel",
          text: "Esc · 취소",
          attrs: { type: "button" },
          dataset: { testid: "runtime-action-gauge-cancel" },
          on: { click: () => finish(false) },
        })
      );
    }
    host.append(overlay);

    const startedAt = performance.now();
    let rafId = 0;
    let done = false;
    const tick = (): void => {
      if (done) return;
      const ratio = Math.min(1, Math.max(0, (performance.now() - startedAt) / duration));
      fill.style.width = `${Math.round(ratio * 100)}%`;
      pct.textContent = `${Math.round(ratio * 100)}%`;
      if (ratio < 1) rafId = requestAnimationFrame(tick);
    };
    rafId = requestAnimationFrame(tick);

    const timer = scene.time.delayedCall(duration, () => finish(true));
    const onKey = (ev: KeyboardEvent): void => {
      if (step.allowCancel && (ev.key === "Escape" || ev.key === "x" || ev.key === "X")) {
        ev.preventDefault();
        ev.stopImmediatePropagation();
        finish(false);
      }
    };
    const onAbort = (): void => finish(false);
    const finish = (completed: boolean): void => {
      if (done) return;
      done = true;
      cancelAnimationFrame(rafId);
      timer.remove(false);
      document.removeEventListener("keydown", onKey, true);
      signal?.removeEventListener("abort", onAbort);
      overlay.remove();
      resolve(completed);
    };

    document.addEventListener("keydown", onKey, true);
    signal?.addEventListener("abort", onAbort, { once: true });
    scene.events.once("shutdown", () => finish(false));
  });
}

export type LocationBannerRuntimeStep = {
  readonly title: string;
  readonly eyebrow?: string;
  readonly subtitle?: string;
  readonly theme: LocationBannerTheme;
  readonly durationMs: number;
};

export function playLocationBannerOverlay(
  scene: PlaySceneContext,
  step: LocationBannerRuntimeStep
): Promise<void> {
  const host = dialogueHost(scene);
  const bodyTitle = step.title.trim();
  if (!host || !bodyTitle) return Promise.resolve();
  const duration = clampLocationBannerDurationMs(step.durationMs);

  // Remove any previous active location banner so rapid map entries cleanly replace
  host.querySelectorAll('[data-testid="runtime-location-banner"]').forEach((n) => n.remove());

  const banner = el("div", {
    class: `oprn-exp-banner oprn-exp-banner-${step.theme}`,
    dataset: { testid: "runtime-location-banner", bannerTheme: step.theme },
    children: [
      ...(step.eyebrow?.trim()
        ? [el("div", { class: "oprn-exp-banner-eyebrow", text: step.eyebrow.trim() })]
        : []),
      el("div", {
        class: "oprn-exp-banner-title",
        text: bodyTitle,
        dataset: { testid: "runtime-location-banner-title" },
      }),
      el("div", { class: "oprn-exp-banner-rule", attrs: { "aria-hidden": "true" } }),
      ...(step.subtitle?.trim()
        ? [el("div", { class: "oprn-exp-banner-sub", text: step.subtitle.trim() })]
        : []),
    ],
  });
  host.append(banner);

  return new Promise<void>((resolve) => {
    let done = false;
    const fadeTimer = scene.time.delayedCall(Math.max(200, duration - 280), () => {
      banner.classList.add("is-fading");
    });
    const finish = (): void => {
      if (done) return;
      done = true;
      fadeTimer.remove(false);
      banner.remove();
      resolve();
    };
    const endTimer = scene.time.delayedCall(duration, finish);
    scene.events.once("shutdown", () => {
      endTimer.remove(false);
      finish();
    });
  });
}

export type SpeechBubbleRuntimeStep = {
  readonly text: string;
  readonly target: ShowAnimationTarget;
  readonly mood: SpeechBubbleMood;
  readonly durationMs: number;
};

const SPEECH_BUBBLE_DEPTH = 406_000;

export function playSpeechBubble(
  scene: PlaySceneContext,
  step: SpeechBubbleRuntimeStep,
  currentEventId?: string
): Promise<void> {
  const message = step.text.trim();
  if (!message) return Promise.resolve();
  const lifetime = clampSpeechBubbleDurationMs(step.durationMs);
  const worldScale = runtimeMapWorldScale(scene);
  const tileSize = scene.map.tileSize || TILE_SIZE;

  const resolveAnchor = (): { readonly x: number; readonly y: number } => {
    if (step.target === "player") {
      const sp = scene.player;
      const h = sp.displayHeight > 0 ? sp.displayHeight : tileSize;
      return { x: sp.x, y: sp.y - h * sp.originY - 8 - spriteReliefLiftPx(scene.map, sp) };
    }
    if (typeof step.target === "object" && step.target !== null && "x" in step.target && typeof step.target.x === "number" && typeof step.target.y === "number") {
      return { x: (step.target.x + 0.5) * tileSize, y: step.target.y * tileSize - 8 };
    }
    const id = (typeof step.target === "object" && step.target !== null && "eventId" in step.target && step.target.eventId)
      ? step.target.eventId
      : (currentEventId || "");
    const sp = id ? scene.eventSprites.get(id) : undefined;
    if (sp) {
      const h = sp.displayHeight > 0 ? sp.displayHeight : tileSize;
      return { x: sp.x, y: sp.y - h * sp.originY - 8 - spriteReliefLiftPx(scene.map, sp) };
    }
    return { x: scene.player.x, y: scene.player.y - tileSize - 8 };
  };

  const initial = resolveAnchor();
  const bgFill = step.mood === "shout" ? 0xfffbeb : step.mood === "thought" ? 0xf1f5f9 : 0xffffff;
  const borderCol = step.mood === "shout" ? 0xd97706 : step.mood === "whisper" ? 0x64748b : 0x1e293b;
  const textCol = step.mood === "whisper" ? "#475569" : step.mood === "shout" ? "#92400e" : "#0f172a";

  const label = scene.add.text(0, 0, message, {
    fontFamily: '"Pretendard Variable", "Noto Sans KR", sans-serif',
    fontSize: `${Math.max(8, Math.round(8.5 * worldScale))}px`,
    fontStyle: step.mood === "shout" ? "bold" : "normal",
    color: textCol,
    align: "center",
    resolution: 3,
    wordWrap: { width: Math.round(136 * worldScale) },
  });
  label.setOrigin(0.5, 1);

  const padX = Math.round(8 * worldScale);
  const padY = Math.round(5 * worldScale);
  const tailH = Math.round(5 * worldScale);
  const bw = Math.max(Math.round(32 * worldScale), label.width + padX * 2);
  const bh = label.height + padY * 2;
  label.setPosition(0, -(tailH + padY));

  const gfx = scene.add.graphics();
  gfx.fillStyle(bgFill, 0.96);
  gfx.lineStyle(Math.max(1.5, 1.5 * worldScale), borderCol, 1);
  gfx.fillRoundedRect(-bw / 2, -(bh + tailH), bw, bh, Math.round(6 * worldScale));
  gfx.strokeRoundedRect(-bw / 2, -(bh + tailH), bw, bh, Math.round(6 * worldScale));
  if (step.mood === "thought") {
    gfx.fillCircle(0, -Math.round(tailH * 0.55), Math.max(2, 2.2 * worldScale));
    gfx.strokeCircle(0, -Math.round(tailH * 0.55), Math.max(2, 2.2 * worldScale));
  } else {
    gfx.fillTriangle(-Math.round(4 * worldScale), -tailH, Math.round(4 * worldScale), -tailH, 0, 0);
  }

  const container = scene.add.container(initial.x, initial.y, [gfx, label]);
  container.setDepth(SPEECH_BUBBLE_DEPTH);
  container.setScrollFactor(1);

  const reduced = typeof window !== "undefined" && typeof window.matchMedia === "function" && prefersReducedMotion();
  if (!reduced) {
    container.setScale(0.8);
    container.setAlpha(0);
    scene.tweens.add({ targets: container, scale: 1, alpha: 1, duration: 130, ease: "Back.easeOut" });
    scene.tweens.add({
      targets: container,
      alpha: 0,
      delay: Math.max(140, lifetime - 220),
      duration: 220,
    });
  }

  const onUpdate = (): void => {
    if (!container.active) return;
    const pos = resolveAnchor();
    container.setPosition(pos.x, pos.y);
  };
  scene.events.on("postupdate", onUpdate);

  return new Promise<void>((resolve) => {
    let settled = false;
    const finish = (): void => {
      if (settled) return;
      settled = true;
      scene.events.off("postupdate", onUpdate);
      scene.tweens.killTweensOf(container);
      if (container.active) container.destroy(true);
      resolve();
    };
    const timer = scene.time.delayedCall(lifetime, finish);
    scene.events.once("shutdown", () => {
      timer.remove(false);
      finish();
    });
  });
}

export type PushPullRuntimeStep = {
  readonly targetEventId: string;
  readonly mode: PushPullMode;
  readonly direction: PushPullDirection;
  readonly steps: number;
  readonly speed: number;
  readonly passabilityCheck: boolean;
  readonly successSwitchId?: string;
  readonly goalX?: number;
  readonly goalY?: number;
  readonly goalSwitchId?: string;
};

function deltaForDir(dir: Dir): { readonly dx: number; readonly dy: number } {
  switch (dir) {
    case "up": return { dx: 0, dy: -1 };
    case "down": return { dx: 0, dy: 1 };
    case "left": return { dx: -1, dy: 0 };
    case "right": return { dx: 1, dy: 0 };
  }
}

function invertDir(dir: Dir): Dir {
  switch (dir) {
    case "up": return "down";
    case "down": return "up";
    case "left": return "right";
    case "right": return "left";
  }
}

export async function playPushPullObject(
  scene: PlaySceneContext,
  step: PushPullRuntimeStep,
  currentEventId?: string
): Promise<void> {
  const project = store.getCurrent();
  const eventId = step.targetEventId.trim() || currentEventId || "";
  const view = eventId ? runtimeEventViewById(project, scene.map, scene.session, scene.eventPositions, eventId) : undefined;
  if (!eventId || !view) {
    if (step.successSwitchId) scene.session.switches[step.successSwitchId] = false;
    return;
  }

  const facing: Dir = scene.session.playerFacing ?? "down";
  const baseDir: Dir = step.direction === "fromPlayer" ? facing : step.direction;
  const moveDir: Dir = step.mode === "pull" ? invertDir(baseDir) : baseDir;
  const { dx, dy } = deltaForDir(moveDir);
  const totalSteps = clampPushPullSteps(step.steps);
  const speed = clampPushPullSpeed(step.speed);
  const stepMs = Math.max(70, Math.round(340 - speed * 42));
  const tileSize = mapTileSize(scene.map);

  let curX = view.x;
  let curY = view.y;
  let movedSteps = 0;

  for (let i = 0; i < totalSteps; i += 1) {
    const nextX = curX + dx;
    const nextY = curY + dy;
    if (!inBounds(scene.map, nextX, nextY)) break;
    if (step.passabilityCheck) {
      if (!canMove(project, scene.map, curX, curY, nextX, nextY)) break;
      const occupiedByPlayer = scene.tileX === nextX && scene.tileY === nextY;
      const occupiedByEvent = scene.map.events.some((ev) => {
        if (ev.id === eventId) return false;
        const evPos = scene.eventPositions[ev.id] ?? scene.session.eventLocations[ev.id] ?? ev;
        return evPos.x === nextX && evPos.y === nextY;
      });
      if (occupiedByPlayer || occupiedByEvent) break;
    }

    curX = nextX;
    curY = nextY;
    movedSteps += 1;
    scene.eventPositions[eventId] = {
      x: curX,
      y: curY,
      direction: scene.eventPositions[eventId]?.direction ?? view.direction,
    };
    scene.session.eventLocations[eventId] = { mapId: scene.map.id, x: curX, y: curY };

    const sprite = scene.eventSprites.get(eventId);
    if (sprite) {
      const targetPxX = footprintSpriteX(curX, view.footprint, tileSize);
      const targetPxY = characterSpriteY(curY, tileSize);
      await new Promise<void>((resolve) => {
        scene.tweens.add({
          targets: sprite,
          x: targetPxX,
          y: targetPxY,
          duration: stepMs,
          ease: "Sine.easeInOut",
          onUpdate: () => updateCharacterDepth(sprite, view.priority),
          onComplete: () => {
            updateCharacterDepth(sprite, view.priority);
            resolve();
          },
        });
      });
    }
  }

  if (step.successSwitchId) {
    scene.session.switches[step.successSwitchId] = movedSteps > 0;
  }
  if (
    step.goalSwitchId &&
    step.goalX !== undefined &&
    step.goalY !== undefined &&
    curX === step.goalX &&
    curY === step.goalY
  ) {
    scene.session.switches[step.goalSwitchId] = true;
  }
}

export type ImpactFrameRuntimeStep = {
  readonly preset: ImpactFramePreset;
  readonly hitstopMs: number;
  readonly flashColor: ImpactFrameFlashColor;
  readonly shakeIntensity: number;
  readonly durationMs: number;
};

export function playImpactFrame(
  scene: PlaySceneContext,
  step: ImpactFrameRuntimeStep
): Promise<void> {
  const host = dialogueHost(scene);
  const hitstop = clampImpactHitstopMs(step.hitstopMs, step.preset);
  const shake = clampImpactShakeIntensity(step.shakeIntensity, step.preset);
  const duration = clampImpactDurationMs(step.durationMs, step.preset);
  const totalMs = Math.max(duration, hitstop + 120);
  const reduced = typeof window !== "undefined" && typeof window.matchMedia === "function" && prefersReducedMotion();

  let flashNode: HTMLElement | undefined;
  if (host && step.flashColor !== "none") {
    flashNode = el("div", {
      class: `oprn-exp-impact-flash oprn-exp-impact-${step.flashColor}`,
      dataset: { testid: "runtime-impact-flash", flashColor: step.flashColor },
    });
    host.append(flashNode);
  }

  if (hitstop > 0 && !reduced) {
    scene.tweens.pauseAll();
    scene.anims.pauseAll();
    setTimeout(() => {
      if (scene.sys?.isActive()) {
        scene.tweens.resumeAll();
        scene.anims.resumeAll();
        if (shake > 0) {
          scene.cameras.main.shake(duration, shake * 0.0022, true);
        }
      }
    }, hitstop);
  } else if (shake > 0 && !reduced) {
    scene.cameras.main.shake(duration, shake * 0.0022, true);
  }

  return new Promise<void>((resolve) => {
    let done = false;
    if (flashNode) {
      setTimeout(() => flashNode?.classList.add("is-fading"), Math.max(50, hitstop));
    }
    const finish = (): void => {
      if (done) return;
      done = true;
      flashNode?.remove();
      resolve();
    };
    const timer = setTimeout(finish, totalMs);
    scene.events.once("shutdown", () => {
      clearTimeout(timer);
      finish();
    });
  });
}
