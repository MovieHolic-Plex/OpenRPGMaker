// 3차 확장 이벤트 커맨드 10종 런타임 실행기 (PlayScene DOM 오버레이 + Phaser 월드 연출).
import { TILE_SIZE } from "@/assets/bundled";
import { prefersReducedMotion } from "@/player/characterLanding";
import { characterSpriteY, footprintSpriteX, updateCharacterDepth } from "@/player/characterDepth";
import { dialogueHost } from "@/player/playSceneDom";
import { spriteReliefLiftPx } from "@/player/playSceneRelief";
import type { PlaySceneContext } from "@/player/playSceneTypes";
import { inBounds, isPassable } from "@/project/collision";
import {
  BOSS_INTRO_THEME_LABELS,
  clampBossIntroDurationMs,
  clampCrisisDurationSec,
  clampHotspotCoord,
  clampLeapDurationMs,
  clampLeapHeightPx,
  clampLeapOffset,
  clampProjectileArcPx,
  clampProjectileDurationMs,
  clampScrollSpeed,
  clampToastDurationMs,
  clampVisionAngle,
  clampVisionRange,
  LOCK_PUZZLE_ALPHABETS,
  normalizeLockAnswer,
  TOAST_TONE_LABELS,
  type BossIntroTheme,
  type CrisisCountdownMode,
  type CrisisCountdownStyle,
  type InspectHotspotItem,
  type LockPuzzleMode,
  type ProjectileStyle,
  type ScrollBackdropStyle,
  type ToastTone,
  type VisionConeColor,
  type VisionConeMode,
} from "@/project/expansionCommandsV3";
import { runtimeEventViewById } from "@/project/runtimeEventState";
import { store } from "@/project/store";
import { mapTileSize } from "@/project/tileGeometry";
import type { Dir, EmoteTarget, ShowAnimationTarget } from "@/project/types";
import { el } from "@/util/dom";

function isEventRemoved(scene: PlaySceneContext, eventId: string): boolean {
  const rem = scene.session.removedEventIds;
  return Boolean(rem?.[scene.map.id]?.includes(eventId));
}

// ============================================================================
// 1. 장면 포인트 조사 (inspectHotspot)
// ============================================================================
export type InspectHotspotRuntimeStep = {
  readonly title: string;
  readonly subtitle?: string;
  readonly hotspots: readonly InspectHotspotItem[];
  readonly allowCancel: boolean;
};

export function playInspectHotspotOverlay(
  scene: PlaySceneContext,
  step: InspectHotspotRuntimeStep,
  signal?: AbortSignal
): Promise<boolean> {
  const host = dialogueHost(scene);
  if (!host || step.hotspots.length === 0) return Promise.resolve(true);

  return new Promise<boolean>((resolve) => {
    const inspected = new Set<number>();
    const overlay = el("div", {
      class: "oprn-exp-modal-backdrop oprn-exp3-hotspot-backdrop",
      dataset: { testid: "runtime-inspect-hotspot", playInputOwner: "play-ui" },
    });
    const board = el("div", {
      class: "oprn-exp3-hotspot-board",
      dataset: { testid: "runtime-inspect-hotspot-board" },
    });

    const titleEl = el("div", {
      class: "oprn-exp3-hotspot-title",
      text: step.title || "현장 조사",
    });
    const progressEl = el("span", {
      class: "oprn-exp3-hotspot-progress",
      text: `0 / ${step.hotspots.length}`,
      dataset: { testid: "runtime-inspect-hotspot-progress" },
    });
    const head = el("div", {
      class: "oprn-exp3-hotspot-head",
      children: [titleEl, progressEl],
    });

    const stage = el("div", {
      class: "oprn-exp3-hotspot-stage",
      dataset: { testid: "runtime-inspect-hotspot-stage" },
    });

    const clueBox = el("div", {
      class: "oprn-exp3-hotspot-clue",
      text: step.subtitle || "반짝이는 조사 지점을 눌러 단서를 확인하세요.",
      dataset: { testid: "runtime-inspect-hotspot-clue" },
    });

    const doneBtn = el("button", {
      class: "oprn-exp-btn primary",
      text: "조사 완료",
      attrs: { type: "button" },
      dataset: { testid: "runtime-inspect-hotspot-done" },
    }) as HTMLButtonElement;

    const pinButtons: HTMLButtonElement[] = [];
    const syncState = (): void => {
      progressEl.textContent = `${inspected.size} / ${step.hotspots.length}`;
      const allDone = inspected.size >= step.hotspots.length;
      doneBtn.disabled = !allDone && !step.allowCancel;
      doneBtn.textContent = allDone ? "조사 완료" : "그만 보기";
      doneBtn.className = allDone ? "oprn-exp-btn primary" : "oprn-exp-btn";
    };

    step.hotspots.forEach((hs, idx) => {
      const pin = el("button", {
        class: "oprn-exp3-hotspot-pin",
        text: `${idx + 1}`,
        attrs: {
          type: "button",
          title: hs.label,
          style: `left:${clampHotspotCoord(hs.x)}%;top:${clampHotspotCoord(hs.y)}%;`,
        },
        dataset: { testid: `runtime-hotspot-pin-${idx}` },
      }) as HTMLButtonElement;
      const badge = el("span", { class: "oprn-exp3-hotspot-pin-label", text: hs.label });
      pin.append(badge);
      pin.addEventListener("click", () => {
        inspected.add(idx);
        pin.classList.add("is-inspected");
        clueBox.textContent = `[${hs.label}] ${hs.clueText}`;
        if (hs.switchId?.trim()) {
          scene.session.switches[hs.switchId.trim()] = true;
          scene.syncRuntimeState();
        }
        syncState();
      });
      pinButtons.push(pin);
      stage.append(pin);
    });

    const foot = el("div", {
      class: "oprn-exp3-hotspot-foot",
      children: [clueBox, doneBtn],
    });
    board.append(head, stage, foot);
    overlay.append(board);
    syncState();
    host.append(overlay);

    let finished = false;
    const finish = (completedAll: boolean): void => {
      if (finished) return;
      finished = true;
      document.removeEventListener("keydown", onKey, true);
      signal?.removeEventListener("abort", onAbort);
      overlay.remove();
      resolve(completedAll);
    };
    const onAbort = (): void => finish(false);
    const onKey = (ev: KeyboardEvent): void => {
      if (ev.key >= "1" && ev.key <= "9") {
        const idx = Number(ev.key) - 1;
        if (pinButtons[idx]) {
          ev.preventDefault();
          ev.stopImmediatePropagation();
          pinButtons[idx]!.click();
        }
      } else if (ev.key === "Escape" && (step.allowCancel || inspected.size >= step.hotspots.length)) {
        ev.preventDefault();
        ev.stopImmediatePropagation();
        finish(inspected.size >= step.hotspots.length);
      } else if (ev.key === "Enter" && inspected.size >= step.hotspots.length) {
        ev.preventDefault();
        ev.stopImmediatePropagation();
        finish(true);
      }
    };

    doneBtn.addEventListener("click", () => finish(inspected.size >= step.hotspots.length));
    document.addEventListener("keydown", onKey, true);
    signal?.addEventListener("abort", onAbort, { once: true });
    scene.events.once("shutdown", () => finish(false));
  });
}

// ============================================================================
// 2. 다이얼 · 자물쇠 퍼즐 (combinationLock)
// ============================================================================
export type CombinationLockRuntimeStep = {
  readonly prompt: string;
  readonly mode: LockPuzzleMode;
  readonly answer: string;
  readonly allowCancel: boolean;
};

export function playCombinationLockOverlay(
  scene: PlaySceneContext,
  step: CombinationLockRuntimeStep,
  signal?: AbortSignal
): Promise<boolean> {
  const host = dialogueHost(scene);
  if (!host) return Promise.resolve(false);
  const alphabet = LOCK_PUZZLE_ALPHABETS[step.mode];
  const targetAnswer = normalizeLockAnswer(step.answer, step.mode);
  const answerChars = [...targetAnswer];
  const slotIndices = answerChars.map(() => 0);

  return new Promise<boolean>((resolve) => {
    const overlay = el("div", {
      class: "oprn-exp-modal-backdrop",
      dataset: { testid: "runtime-combination-lock", lockMode: step.mode, playInputOwner: "play-ui" },
    });
    const card = el("div", { class: "oprn-exp3-lock-card" });
    const title = el("div", {
      class: "oprn-exp-input-prompt",
      text: step.prompt || "다이얼을 돌려 자물쇠를 여세요",
      dataset: { testid: "runtime-lock-prompt" },
    });
    const drumsRow = el("div", { class: "oprn-exp3-lock-drums" });
    const statusText = el("div", {
      class: "oprn-exp3-lock-status",
      text: `${answerChars.length}자리 조합`,
      dataset: { testid: "runtime-lock-status" },
    });

    const drumValueEls: HTMLElement[] = [];
    const renderDrums = (): void => {
      slotIndices.forEach((alphaIdx, slotIdx) => {
        const node = drumValueEls[slotIdx];
        if (node) node.textContent = alphabet[alphaIdx] ?? alphabet[0]!;
      });
    };

    const stepSlot = (slotIdx: number, delta: number): void => {
      const len = alphabet.length;
      slotIndices[slotIdx] = ((slotIndices[slotIdx] ?? 0) + delta + len) % len;
      card.classList.remove("is-wrong");
      renderDrums();
    };

    slotIndices.forEach((_, idx) => {
      const upBtn = el("button", {
        class: "oprn-exp3-lock-step",
        text: "▲",
        attrs: { type: "button", "aria-label": `${idx + 1}번 칸 위로` },
        dataset: { testid: `runtime-lock-up-${idx}` },
      });
      const valEl = el("div", {
        class: "oprn-exp3-lock-drum-val",
        text: alphabet[0]!,
        dataset: { testid: `runtime-lock-slot-${idx}` },
      });
      const downBtn = el("button", {
        class: "oprn-exp3-lock-step",
        text: "▼",
        attrs: { type: "button", "aria-label": `${idx + 1}번 칸 아래로` },
        dataset: { testid: `runtime-lock-down-${idx}` },
      });
      upBtn.addEventListener("click", () => stepSlot(idx, 1));
      downBtn.addEventListener("click", () => stepSlot(idx, -1));
      drumValueEls.push(valEl);
      drumsRow.append(el("div", { class: "oprn-exp3-lock-col", children: [upBtn, valEl, downBtn] }));
    });

    const submitBtn = el("button", {
      class: "oprn-exp-btn primary",
      text: "잠금 해제",
      attrs: { type: "button" },
      dataset: { testid: "runtime-lock-submit" },
    });
    const actionsChildren: HTMLElement[] = [];
    if (step.allowCancel) {
      const cancelBtn = el("button", {
        class: "oprn-exp-btn",
        text: "취소",
        attrs: { type: "button" },
        dataset: { testid: "runtime-lock-cancel" },
      });
      cancelBtn.addEventListener("click", () => finish(false));
      actionsChildren.push(cancelBtn);
    }
    actionsChildren.push(submitBtn);

    const foot = el("div", {
      class: "oprn-exp-input-foot",
      children: [statusText, el("div", { class: "oprn-exp-actions", children: actionsChildren })],
    });
    card.append(title, drumsRow, foot);
    overlay.append(card);
    renderDrums();
    host.append(overlay);

    let done = false;
    const finish = (unlocked: boolean): void => {
      if (done) return;
      done = true;
      document.removeEventListener("keydown", onKey, true);
      signal?.removeEventListener("abort", onAbort);
      overlay.remove();
      resolve(unlocked);
    };
    const onAbort = (): void => finish(false);

    const tryUnlock = (): void => {
      const attempt = slotIndices.map((i) => alphabet[i] ?? "").join("");
      if (attempt === targetAnswer) {
        finish(true);
      } else {
        statusText.textContent = "딸깍... 맞지 않는다!";
        card.classList.remove("is-wrong");
        void card.offsetWidth;
        card.classList.add("is-wrong");
      }
    };

    let focusSlot = 0;
    const onKey = (ev: KeyboardEvent): void => {
      if (ev.key === "ArrowLeft") {
        ev.preventDefault();
        ev.stopImmediatePropagation();
        focusSlot = (focusSlot - 1 + slotIndices.length) % slotIndices.length;
      } else if (ev.key === "ArrowRight") {
        ev.preventDefault();
        ev.stopImmediatePropagation();
        focusSlot = (focusSlot + 1) % slotIndices.length;
      } else if (ev.key === "ArrowUp") {
        ev.preventDefault();
        ev.stopImmediatePropagation();
        stepSlot(focusSlot, 1);
      } else if (ev.key === "ArrowDown") {
        ev.preventDefault();
        ev.stopImmediatePropagation();
        stepSlot(focusSlot, -1);
      } else if (ev.key === "Enter") {
        ev.preventDefault();
        ev.stopImmediatePropagation();
        tryUnlock();
      } else if (ev.key === "Escape" && step.allowCancel) {
        ev.preventDefault();
        ev.stopImmediatePropagation();
        finish(false);
      }
    };

    submitBtn.addEventListener("click", tryUnlock);
    document.addEventListener("keydown", onKey, true);
    signal?.addEventListener("abort", onAbort, { once: true });
    scene.events.once("shutdown", () => finish(false));
  });
}

// ============================================================================
// 3. 점프 · 포물선 도약 (characterLeap)
// ============================================================================
export type CharacterLeapRuntimeStep = {
  readonly target: EmoteTarget;
  readonly dx: number;
  readonly dy: number;
  readonly heightPx: number;
  readonly durationMs: number;
  readonly passabilityCheck: boolean;
  readonly dustEffect: boolean;
};

export async function playCharacterLeap(
  scene: PlaySceneContext,
  step: CharacterLeapRuntimeStep,
  currentEventId?: string
): Promise<void> {
  const project = store.getCurrent();
  const tileSize = mapTileSize(scene.map) || TILE_SIZE;
  const dx = clampLeapOffset(step.dx);
  const dy = clampLeapOffset(step.dy);
  const arcH = clampLeapHeightPx(step.heightPx);
  const duration = clampLeapDurationMs(step.durationMs);

  const isPlayer = step.target === "player";
  const eventId = !isPlayer ? (step.target.eventId || currentEventId || "") : "";
  const view = !isPlayer && eventId
    ? runtimeEventViewById(project, scene.map, scene.session, scene.eventPositions, eventId)
    : undefined;

  if (!isPlayer && !view) return;

  const startTileX = isPlayer ? scene.tileX : view!.x;
  const startTileY = isPlayer ? scene.tileY : view!.y;
  let endTileX = startTileX + dx;
  let endTileY = startTileY + dy;

  if (!inBounds(scene.map, endTileX, endTileY)) {
    endTileX = Math.max(0, Math.min(scene.map.width - 1, endTileX));
    endTileY = Math.max(0, Math.min(scene.map.height - 1, endTileY));
  }
  if (step.passabilityCheck && (endTileX !== startTileX || endTileY !== startTileY)) {
    if (!isPassable(project, scene.map, endTileX, endTileY)) {
      endTileX = startTileX;
      endTileY = startTileY;
    }
  }

  const sprite = isPlayer ? scene.player : (eventId ? scene.eventSprites.get(eventId) : undefined);
  const footprint = isPlayer ? { width: 1, height: 1 } : view!.footprint;
  const startX = sprite ? sprite.x : footprintSpriteX(startTileX, footprint, tileSize);
  const startY = sprite ? sprite.y : characterSpriteY(startTileY, tileSize);
  const endX = footprintSpriteX(endTileX, footprint, tileSize);
  const endY = characterSpriteY(endTileY, tileSize);

  const commitLanding = (): void => {
    if (isPlayer) {
      scene.tileX = endTileX;
      scene.tileY = endTileY;
      scene.session.x = endTileX;
      scene.session.y = endTileY;
      if (sprite) sprite.setPosition(endX, endY);
      scene.centerCamera();
    } else if (eventId && view) {
      scene.eventPositions[eventId] = { x: endTileX, y: endTileY };
      scene.session.eventLocations ??= {};
      scene.session.eventLocations[eventId] = {
        mapId: scene.map.id,
        x: endTileX,
        y: endTileY,
        direction: view.direction,
      };
      if (sprite) {
        sprite.setPosition(endX, endY);
        updateCharacterDepth(sprite, view.priority);
      }
    }
    scene.refreshRuntimeSurfaces();
    scene.syncRuntimeState();
  };

  if (!sprite) {
    commitLanding();
    return;
  }

  const shadow = scene.add.ellipse(startX, startY - 2, tileSize * 0.78, tileSize * 0.34, 0x0f172a, 0.48);
  shadow.setDepth(Math.max(1, sprite.depth - 1));
  const arcTrail = scene.add.graphics();
  arcTrail.setDepth(Math.max(1, sprite.depth - 0.5));

  await new Promise<void>((resolve) => {
    const progress = { t: 0 };
    const applyPose = (): void => {
      const t = progress.t;
      const groundX = startX + (endX - startX) * t;
      const groundY = startY + (endY - startY) * t;
      const lift = 4 * arcH * t * (1 - t);
      sprite.setPosition(groundX, groundY - lift);
      shadow.setPosition(groundX, groundY - 2);
      shadow.setScale(1 - 0.38 * (lift / Math.max(1, arcH)));

      arcTrail.clear();
      const steps = 10;
      for (let i = 0; i <= steps; i++) {
        const u = t * (i / steps);
        const px = startX + (endX - startX) * u;
        const py = startY + (endY - startY) * u - 4 * arcH * u * (1 - u) - tileSize * 0.35;
        arcTrail.fillStyle(0xbae6fd, 0.12 + 0.42 * (i / steps));
        arcTrail.fillCircle(px, py, 1.2 + 1.4 * (i / steps));
      }
    };
    scene.events.on("postupdate", applyPose);

    scene.tweens.add({
      targets: progress,
      t: 1,
      duration,
      ease: "Linear",
      onUpdate: applyPose,
      onComplete: () => {
        scene.events.off("postupdate", applyPose);
        arcTrail.destroy();
        shadow.destroy();
        commitLanding();
        if (step.dustEffect) {
          spawnLandingDust(scene, endX, endY - 2);
        }
        resolve();
      },
    });
  });
}

function spawnLandingDust(scene: PlaySceneContext, x: number, y: number): void {
  for (const side of [-1, 1]) {
    const puff = scene.add.circle(x + side * 4, y, 3, 0xe2e8f0, 0.85);
    puff.setDepth(404_000);
    scene.tweens.add({
      targets: puff,
      x: x + side * 12,
      y: y - 4,
      alpha: 0,
      scale: 1.6,
      duration: 240,
      ease: "Quad.easeOut",
      onComplete: () => puff.destroy(),
    });
  }
}

// ============================================================================
// 4. 투사체 · 원거리 투척 (throwProjectile)
// ============================================================================
export type ThrowProjectileRuntimeStep = {
  readonly from: EmoteTarget;
  readonly to: ShowAnimationTarget;
  readonly style: ProjectileStyle;
  readonly arcHeightPx: number;
  readonly durationMs: number;
  readonly hitSwitchId?: string;
};

const PROJECTILE_COLORS: Record<ProjectileStyle, { readonly core: number; readonly glow: number }> = {
  arrow: { core: 0xfef08a, glow: 0xf59e0b },
  stone: { core: 0xcbd5e1, glow: 0x64748b },
  fireball: { core: 0xfde047, glow: 0xef4444 },
  magic: { core: 0xe0f2fe, glow: 0x38bdf8 },
  gift: { core: 0xfce7f3, glow: 0xec4899 },
};

export async function playThrowProjectile(
  scene: PlaySceneContext,
  step: ThrowProjectileRuntimeStep,
  currentEventId?: string
): Promise<void> {
  const tileSize = mapTileSize(scene.map) || TILE_SIZE;
  const project = store.getCurrent();

  const resolveEmoteWorld = (target: EmoteTarget): { x: number; y: number; tileX: number; tileY: number } => {
    if (target === "player") {
      return {
        x: scene.player.x,
        y: scene.player.y - tileSize * 0.5,
        tileX: scene.tileX,
        tileY: scene.tileY,
      };
    }
    const id = target.eventId || currentEventId || "";
    const view = id ? runtimeEventViewById(project, scene.map, scene.session, scene.eventPositions, id) : undefined;
    const sp = id ? scene.eventSprites.get(id) : undefined;
    if (sp && view) {
      return { x: sp.x, y: sp.y - tileSize * 0.5 - spriteReliefLiftPx(scene.map, sp), tileX: view.x, tileY: view.y };
    }
    return { x: scene.player.x, y: scene.player.y - tileSize * 0.5, tileX: scene.tileX, tileY: scene.tileY };
  };

  const resolveTargetWorld = (
    target: ShowAnimationTarget
  ): { x: number; y: number; tileX: number; tileY: number; hit: boolean } => {
    if (target === "player") {
      return {
        x: scene.player.x,
        y: scene.player.y - tileSize * 0.5,
        tileX: scene.tileX,
        tileY: scene.tileY,
        hit: true,
      };
    }
    if (typeof target === "object" && target !== null && "x" in target && typeof target.x === "number") {
      const tx = Math.trunc(target.x);
      const ty = Math.trunc(target.y);
      const hitEvent = scene.map.events.some((ev) => {
        const pos = scene.eventPositions[ev.id] ?? { x: ev.x, y: ev.y };
        return pos.x === tx && pos.y === ty && !isEventRemoved(scene, ev.id);
      });
      const hitPlayer = scene.tileX === tx && scene.tileY === ty;
      return {
        x: (tx + 0.5) * tileSize,
        y: (ty + 0.5) * tileSize,
        tileX: tx,
        tileY: ty,
        hit: hitEvent || hitPlayer,
      };
    }
    const id = (typeof target === "object" && target !== null && "eventId" in target && target.eventId)
      ? target.eventId
      : (currentEventId || "");
    const view = id ? runtimeEventViewById(project, scene.map, scene.session, scene.eventPositions, id) : undefined;
    const sp = id ? scene.eventSprites.get(id) : undefined;
    if (view) {
      return {
        x: sp ? sp.x : (view.x + 0.5) * tileSize,
        y: sp ? sp.y - tileSize * 0.5 : (view.y + 0.5) * tileSize,
        tileX: view.x,
        tileY: view.y,
        hit: true,
      };
    }
    return { x: scene.player.x + tileSize * 2, y: scene.player.y - tileSize * 0.5, tileX: scene.tileX + 2, tileY: scene.tileY, hit: false };
  };

  const origin = resolveEmoteWorld(step.from);
  const dest = resolveTargetWorld(step.to);
  const palette = PROJECTILE_COLORS[step.style];
  const arc = clampProjectileArcPx(step.arcHeightPx);
  const duration = clampProjectileDurationMs(step.durationMs);

  const glow = scene.add.circle(origin.x, origin.y, 5.5, palette.glow, 0.55);
  const core = scene.add.circle(origin.x, origin.y, 3, palette.core, 1);
  const proj = scene.add.container(origin.x, origin.y, [glow, core]);
  glow.setPosition(0, 0);
  core.setPosition(0, 0);
  proj.setDepth(406_500);

  await new Promise<void>((resolve) => {
    const state = { t: 0 };
    scene.tweens.add({
      targets: state,
      t: 1,
      duration,
      ease: "Linear",
      onUpdate: () => {
        const t = state.t;
        const x = origin.x + (dest.x - origin.x) * t;
        const y = origin.y + (dest.y - origin.y) * t - 4 * arc * t * (1 - t);
        proj.setPosition(x, y);
      },
      onComplete: () => {
        proj.destroy(true);
        const burst = scene.add.circle(dest.x, dest.y, 4, palette.core, 0.9);
        burst.setStrokeStyle(2, palette.glow, 1);
        burst.setDepth(406_600);
        scene.tweens.add({
          targets: burst,
          scale: 2.4,
          alpha: 0,
          duration: 210,
          ease: "Quad.easeOut",
          onComplete: () => burst.destroy(),
        });
        if (step.hitSwitchId?.trim()) {
          scene.session.switches[step.hitSwitchId.trim()] = dest.hit;
          scene.syncRuntimeState();
        }
        resolve();
      },
    });
  });
}

// ============================================================================
// 5. 획득 · 알림 토스트 (toastNotification)
// ============================================================================
export type ToastNotificationRuntimeStep = {
  readonly title: string;
  readonly subtitle?: string;
  readonly tone: ToastTone;
  readonly durationMs: number;
};

const TOAST_ICONS: Record<ToastTone, string> = {
  item: "✦",
  gold: "◈",
  quest: "⚑",
  unlock: "★",
  warning: "!",
};

export function playToastNotificationOverlay(
  scene: PlaySceneContext,
  step: ToastNotificationRuntimeStep
): Promise<void> {
  const host = dialogueHost(scene);
  const duration = clampToastDurationMs(step.durationMs);
  if (!host) return Promise.resolve();

  let stack = host.querySelector<HTMLElement>('[data-testid="runtime-toast-stack"]');
  if (!stack) {
    stack = el("div", {
      class: "oprn-exp3-toast-stack",
      dataset: { testid: "runtime-toast-stack" },
    });
    host.append(stack);
  }

  const card = el("div", {
    class: `oprn-exp3-toast-card oprn-exp3-toast-${step.tone}`,
    dataset: { testid: "runtime-toast-notification", toastTone: step.tone },
    children: [
      el("span", { class: "oprn-exp3-toast-icon", text: TOAST_ICONS[step.tone] }),
      el("div", {
        class: "oprn-exp3-toast-copy",
        children: [
          el("div", {
            class: "oprn-exp3-toast-kicker",
            text: TOAST_TONE_LABELS[step.tone],
          }),
          el("div", {
            class: "oprn-exp3-toast-title",
            text: step.title,
            dataset: { testid: "runtime-toast-title" },
          }),
          ...(step.subtitle ? [el("div", { class: "oprn-exp3-toast-sub", text: step.subtitle })] : []),
        ],
      }),
    ],
  });
  stack.append(card);

  return new Promise<void>((resolve) => {
    let settled = false;
    const finish = (): void => {
      if (settled) return;
      settled = true;
      card.remove();
      resolve();
    };
    const fadeTimer = scene.time.delayedCall(Math.max(200, duration - 220), () => {
      card.classList.add("is-fading");
    });
    const endTimer = scene.time.delayedCall(duration, finish);
    scene.events.once("shutdown", () => {
      fadeTimer.remove(false);
      endTimer.remove(false);
      finish();
    });
  });
}

// ============================================================================
// 6. 보스 · 강적 등장 컷인 (bossIntroCard)
// ============================================================================
export type BossIntroRuntimeStep = {
  readonly title: string;
  readonly epithet?: string;
  readonly subtitle?: string;
  readonly theme: BossIntroTheme;
  readonly durationMs: number;
};

export function playBossIntroOverlay(
  scene: PlaySceneContext,
  step: BossIntroRuntimeStep
): Promise<void> {
  const host = dialogueHost(scene);
  const duration = clampBossIntroDurationMs(step.durationMs);
  if (!host) return Promise.resolve();

  host.querySelectorAll('[data-testid="runtime-boss-intro"]').forEach((n) => n.remove());
  const overlay = el("div", {
    class: `oprn-exp3-boss-intro oprn-exp3-boss-${step.theme}`,
    dataset: { testid: "runtime-boss-intro", bossTheme: step.theme },
    children: [
      el("div", {
        class: "oprn-exp3-boss-band",
        children: [
          el("div", {
            class: "oprn-exp3-boss-epithet",
            text: step.epithet || BOSS_INTRO_THEME_LABELS[step.theme],
          }),
          el("div", {
            class: "oprn-exp3-boss-title",
            text: step.title,
            dataset: { testid: "runtime-boss-intro-title" },
          }),
          ...(step.subtitle ? [el("div", { class: "oprn-exp3-boss-sub", text: step.subtitle })] : []),
        ],
      }),
    ],
  });
  host.append(overlay);

  const reduced = typeof window !== "undefined" && typeof window.matchMedia === "function" && prefersReducedMotion();
  if (!reduced) {
    scene.cameras.main.shake(220, 0.01);
  }

  return new Promise<void>((resolve) => {
    let settled = false;
    const finish = (): void => {
      if (settled) return;
      settled = true;
      overlay.remove();
      resolve();
    };
    const fadeTimer = scene.time.delayedCall(Math.max(300, duration - 260), () => {
      overlay.classList.add("is-fading");
    });
    const doneTimer = scene.time.delayedCall(duration, finish);
    scene.events.once("shutdown", () => {
      fadeTimer.remove(false);
      doneTimer.remove(false);
      finish();
    });
  });
}

// ============================================================================
// 7. 4방향 행동 선택 휠 (radialChoiceWheel)
// ============================================================================
export type RadialChoiceWheelRuntimeStep = {
  readonly prompt?: string;
  readonly upLabel: string;
  readonly rightLabel: string;
  readonly downLabel?: string;
  readonly leftLabel?: string;
  readonly allowCancel: boolean;
};

export function playRadialChoiceWheelOverlay(
  scene: PlaySceneContext,
  step: RadialChoiceWheelRuntimeStep,
  signal?: AbortSignal
): Promise<number> {
  const host = dialogueHost(scene);
  if (!host) return Promise.resolve(0);

  return new Promise<number>((resolve) => {
    const overlay = el("div", {
      class: "oprn-exp-modal-backdrop",
      dataset: { testid: "runtime-radial-wheel", playInputOwner: "play-ui" },
    });
    const wrap = el("div", { class: "oprn-exp3-wheel-wrap" });
    if (step.prompt?.trim()) {
      wrap.append(el("div", { class: "oprn-exp3-wheel-prompt", text: step.prompt.trim() }));
    }

    const cross = el("div", { class: "oprn-exp3-wheel-cross" });
    const makeSpoke = (dirClass: string, arrow: string, label: string | undefined, code: number, testid: string): HTMLElement => {
      if (!label?.trim()) {
        return el("div", { class: `oprn-exp3-wheel-spoke ${dirClass} is-empty` });
      }
      const btn = el("button", {
        class: `oprn-exp3-wheel-spoke ${dirClass}`,
        attrs: { type: "button" },
        dataset: { testid },
        children: [
          el("span", { class: "oprn-exp3-wheel-key", text: arrow }),
          el("span", { class: "oprn-exp3-wheel-label", text: label.trim() }),
        ],
      });
      btn.addEventListener("click", () => finish(code));
      return btn;
    };

    cross.append(
      makeSpoke("is-up", "▲", step.upLabel, 1, "runtime-wheel-up"),
      makeSpoke("is-left", "◀", step.leftLabel, 4, "runtime-wheel-left"),
      el("div", { class: "oprn-exp3-wheel-hub", text: step.allowCancel ? "Esc" : "◆" }),
      makeSpoke("is-right", "▶", step.rightLabel, 2, "runtime-wheel-right"),
      makeSpoke("is-down", "▼", step.downLabel, 3, "runtime-wheel-down")
    );
    wrap.append(cross);
    overlay.append(wrap);
    host.append(overlay);

    let done = false;
    const finish = (choice: number): void => {
      if (done) return;
      done = true;
      document.removeEventListener("keydown", onKey, true);
      signal?.removeEventListener("abort", onAbort);
      overlay.remove();
      resolve(choice);
    };
    const onAbort = (): void => finish(0);
    const onKey = (ev: KeyboardEvent): void => {
      if (ev.key === "ArrowUp" && step.upLabel.trim()) {
        ev.preventDefault();
        ev.stopImmediatePropagation();
        finish(1);
      } else if (ev.key === "ArrowRight" && step.rightLabel.trim()) {
        ev.preventDefault();
        ev.stopImmediatePropagation();
        finish(2);
      } else if (ev.key === "ArrowDown" && step.downLabel?.trim()) {
        ev.preventDefault();
        ev.stopImmediatePropagation();
        finish(3);
      } else if (ev.key === "ArrowLeft" && step.leftLabel?.trim()) {
        ev.preventDefault();
        ev.stopImmediatePropagation();
        finish(4);
      } else if (ev.key === "Escape" && step.allowCancel) {
        ev.preventDefault();
        ev.stopImmediatePropagation();
        finish(0);
      }
    };

    document.addEventListener("keydown", onKey, true);
    signal?.addEventListener("abort", onAbort, { once: true });
    scene.events.once("shutdown", () => finish(0));
  });
}

// ============================================================================
// 8. 서사 · 스태프롤 스크롤 (scrollingText)
// ============================================================================
export type ScrollingTextRuntimeStep = {
  readonly heading?: string;
  readonly body: string;
  readonly backdrop: ScrollBackdropStyle;
  readonly speedPxPerSec: number;
  readonly skippable: boolean;
};

export function playScrollingTextOverlay(
  scene: PlaySceneContext,
  step: ScrollingTextRuntimeStep,
  signal?: AbortSignal
): Promise<void> {
  const host = dialogueHost(scene);
  if (!host) return Promise.resolve();
  const baseSpeed = clampScrollSpeed(step.speedPxPerSec);

  return new Promise<void>((resolve) => {
    const overlay = el("div", {
      class: `oprn-exp3-scroll-overlay oprn-exp3-scroll-${step.backdrop}`,
      dataset: { testid: "runtime-scrolling-text", scrollBackdrop: step.backdrop, playInputOwner: "play-ui" },
    });
    const viewport = el("div", { class: "oprn-exp3-scroll-viewport" });
    const roll = el("div", {
      class: "oprn-exp3-scroll-roll",
      dataset: { testid: "runtime-scrolling-text-roll" },
      children: [
        ...(step.heading?.trim() ? [el("div", { class: "oprn-exp3-scroll-heading", text: step.heading.trim() })] : []),
        el("div", { class: "oprn-exp3-scroll-body", text: step.body }),
      ],
    });
    viewport.append(roll);
    overlay.append(viewport);

    if (step.skippable) {
      const skipBtn = el("button", {
        class: "oprn-exp3-scroll-skip",
        text: "건너뛰기 (Esc)",
        attrs: { type: "button" },
        dataset: { testid: "runtime-scrolling-text-skip" },
      });
      skipBtn.addEventListener("click", () => finish());
      overlay.append(skipBtn);
    }
    host.append(overlay);

    let y = 190;
    roll.style.transform = `translateY(${y}px)`;
    let fast = false;
    let rafId = 0;
    let lastTs = performance.now();
    let done = false;

    const finish = (): void => {
      if (done) return;
      done = true;
      cancelAnimationFrame(rafId);
      document.removeEventListener("keydown", onKeyDown, true);
      document.removeEventListener("keyup", onKeyUp, true);
      signal?.removeEventListener("abort", finish);
      overlay.remove();
      resolve();
    };

    const tick = (now: number): void => {
      if (done) return;
      const dt = Math.min(0.1, Math.max(0, (now - lastTs) / 1000));
      lastTs = now;
      y -= baseSpeed * (fast ? 3.5 : 1) * dt;
      roll.style.transform = `translateY(${Math.round(y)}px)`;
      const rollH = Math.max(60, roll.offsetHeight);
      if (y < -(rollH + 24)) {
        finish();
        return;
      }
      rafId = requestAnimationFrame(tick);
    };
    rafId = requestAnimationFrame(tick);

    const onKeyDown = (ev: KeyboardEvent): void => {
      if (step.skippable && ev.key === "Escape") {
        ev.preventDefault();
        ev.stopImmediatePropagation();
        finish();
      } else if (ev.key === "Enter" || ev.key === " " || ev.key === "Shift") {
        fast = true;
      }
    };
    const onKeyUp = (ev: KeyboardEvent): void => {
      if (ev.key === "Enter" || ev.key === " " || ev.key === "Shift") {
        fast = false;
      }
    };

    document.addEventListener("keydown", onKeyDown, true);
    document.addEventListener("keyup", onKeyUp, true);
    signal?.addEventListener("abort", finish, { once: true });
    scene.events.once("shutdown", finish);
  });
}

// ============================================================================
// 9. 경비 시야각 콘 표시 (visionCone)
// ============================================================================
export type VisionConeRuntimeStep = {
  readonly targetEventId: string;
  readonly mode: VisionConeMode;
  readonly rangeTiles: number;
  readonly angleDeg: number;
  readonly color: VisionConeColor;
  readonly detectedSwitchId?: string;
};

type ActiveVisionCone = {
  readonly gfx: Phaser.GameObjects.Graphics;
  readonly detach: () => void;
};

const activeConesByScene = new WeakMap<object, Map<string, ActiveVisionCone>>();

const VISION_HEX: Record<VisionConeColor, { fill: number; stroke: number }> = {
  amber: { fill: 0xf59e0b, stroke: 0xfbbf24 },
  red: { fill: 0xef4444, stroke: 0xf87171 },
  cyan: { fill: 0x06b6d4, stroke: 0x22d3ee },
};

function dirAngleRad(dir: Dir | undefined): number {
  switch (dir) {
    case "right":
      return 0;
    case "left":
      return Math.PI;
    case "up":
      return -Math.PI / 2;
    case "down":
    default:
      return Math.PI / 2;
  }
}

export function applyVisionConeStep(
  scene: PlaySceneContext,
  step: VisionConeRuntimeStep,
  currentEventId?: string
): void {
  const eventId = step.targetEventId || currentEventId || "";
  if (!eventId) return;

  let sceneMap = activeConesByScene.get(scene);
  if (!sceneMap) {
    sceneMap = new Map<string, ActiveVisionCone>();
    activeConesByScene.set(scene, sceneMap);
    scene.events.once("shutdown", () => {
      for (const item of sceneMap!.values()) item.detach();
      sceneMap!.clear();
    });
  }

  const existing = sceneMap.get(eventId);
  if (existing) {
    existing.detach();
    sceneMap.delete(eventId);
  }
  if (step.mode === "disable") return;

  const range = clampVisionRange(step.rangeTiles);
  const halfAngleRad = ((clampVisionAngle(step.angleDeg) * Math.PI) / 180) * 0.5;
  const baseCol = VISION_HEX[step.color];
  const gfx = scene.add.graphics();
  gfx.setDepth(190_000);
  let alerted = false;

  const updateCone = (): void => {
    if (!gfx.active) return;
    const project = store.getCurrent();
    const view = runtimeEventViewById(project, scene.map, scene.session, scene.eventPositions, eventId);
    if (!view || isEventRemoved(scene, eventId)) {
      gfx.clear();
      return;
    }
    const tileSize = mapTileSize(scene.map) || TILE_SIZE;
    const sp = scene.eventSprites.get(eventId);
    const ox = sp ? sp.x : (view.x + 0.5) * tileSize;
    const oy = sp ? sp.y - tileSize * 0.35 : (view.y + 0.5) * tileSize;
    const centerRad = dirAngleRad(view.direction);
    const radiusPx = range * tileSize;

    const dx = scene.tileX - view.x;
    const dy = scene.tileY - view.y;
    const distTiles = Math.hypot(dx, dy);
    let inside = false;
    if (distTiles > 0.1 && distTiles <= range + 0.35) {
      const toPlayer = Math.atan2(dy, dx);
      const diff = Math.atan2(Math.sin(toPlayer - centerRad), Math.cos(toPlayer - centerRad));
      inside = Math.abs(diff) <= halfAngleRad + 0.08;
    }

    if (inside && !alerted) {
      alerted = true;
      if (step.detectedSwitchId?.trim()) {
        scene.session.switches[step.detectedSwitchId.trim()] = true;
        scene.syncRuntimeState();
      }
    } else if (!inside) {
      alerted = false;
    }

    const col = inside ? VISION_HEX.red : baseCol;
    const startRad = centerRad - halfAngleRad;
    const endRad = centerRad + halfAngleRad;
    const segs = 18;
    const sectorPoints: Phaser.Types.Math.Vector2Like[] = [{ x: ox, y: oy }];
    for (let i = 0; i <= segs; i += 1) {
      const r = startRad + ((endRad - startRad) * i) / segs;
      sectorPoints.push({ x: ox + Math.cos(r) * radiusPx, y: oy + Math.sin(r) * radiusPx });
    }
    const rimOuter = radiusPx + 1.1;
    const rimInner = Math.max(1, radiusPx - 1.1);
    const rimPoints: Phaser.Types.Math.Vector2Like[] = [];
    for (let i = 0; i <= segs; i += 1) {
      const r = startRad + ((endRad - startRad) * i) / segs;
      rimPoints.push({ x: ox + Math.cos(r) * rimOuter, y: oy + Math.sin(r) * rimOuter });
    }
    for (let i = segs; i >= 0; i -= 1) {
      const r = startRad + ((endRad - startRad) * i) / segs;
      rimPoints.push({ x: ox + Math.cos(r) * rimInner, y: oy + Math.sin(r) * rimInner });
    }

    gfx.clear();
    gfx.fillStyle(col.fill, inside ? 0.38 : 0.25);
    gfx.fillPoints(sectorPoints as Phaser.Math.Vector2[], true, true);
    gfx.fillStyle(col.stroke, inside ? 0.92 : 0.78);
    gfx.fillPoints(rimPoints as Phaser.Math.Vector2[], true, true);
  };

  updateCone();
  scene.events.on("postupdate", updateCone);
  const detach = (): void => {
    scene.events.off("postupdate", updateCone);
    if (gfx.active) gfx.destroy();
  };
  sceneMap.set(eventId, { gfx, detach });
}

// ============================================================================
// 10. 위기 탈출 카운트다운 (crisisCountdown)
// ============================================================================
export type CrisisCountdownRuntimeStep = {
  readonly mode: CrisisCountdownMode;
  readonly label: string;
  readonly durationSec: number;
  readonly style: CrisisCountdownStyle;
  readonly expireSwitchId?: string;
};

const activeCountdownsByScene = new WeakMap<object, () => void>();

export function applyCrisisCountdownStep(
  scene: PlaySceneContext,
  step: CrisisCountdownRuntimeStep
): void {
  const prevStop = activeCountdownsByScene.get(scene);
  if (prevStop) {
    prevStop();
    activeCountdownsByScene.delete(scene);
  }
  if (step.mode === "stop") return;

  const host = dialogueHost(scene);
  if (!host) return;

  const totalMs = clampCrisisDurationSec(step.durationSec) * 1000;
  let remainingMs = totalMs;

  const hud = el("div", {
    class: `oprn-exp3-crisis-hud oprn-exp3-crisis-${step.style}`,
    dataset: { testid: "runtime-crisis-countdown", crisisStyle: step.style },
  });
  const labelEl = el("span", {
    class: "oprn-exp3-crisis-label",
    text: step.label || "제한 시간",
    dataset: { testid: "runtime-crisis-label" },
  });
  const clockEl = el("span", {
    class: "oprn-exp3-crisis-clock",
    dataset: { testid: "runtime-crisis-clock" },
  });
  const head = el("div", { class: "oprn-exp3-crisis-head", children: [labelEl, clockEl] });
  const fill = el("div", { class: "oprn-exp3-crisis-fill" });
  const track = el("div", { class: "oprn-exp3-crisis-track", children: [fill] });
  hud.append(head, track);
  host.append(hud);

  const formatMs = (ms: number): string => {
    const clamped = Math.max(0, ms);
    const totalSec = Math.floor(clamped / 1000);
    const mins = String(Math.floor(totalSec / 60)).padStart(2, "0");
    const secs = String(totalSec % 60).padStart(2, "0");
    const tenths = Math.floor((clamped % 1000) / 100);
    return `${mins}:${secs}.${tenths}`;
  };

  const renderHud = (): void => {
    clockEl.textContent = formatMs(remainingMs);
    const pct = Math.max(0, Math.min(100, (remainingMs / totalMs) * 100));
    fill.style.width = `${pct.toFixed(1)}%`;
    hud.classList.toggle("is-critical", remainingMs <= 10_000);
  };
  renderHud();

  let lastTs = performance.now();
  let stopped = false;

  const stop = (): void => {
    if (stopped) return;
    stopped = true;
    scene.events.off("postupdate", onTick);
    hud.remove();
  };

  const onTick = (): void => {
    if (stopped) return;
    const now = performance.now();
    const dt = Math.min(100, Math.max(0, now - lastTs));
    lastTs = now;
    remainingMs = Math.max(0, remainingMs - dt);
    renderHud();
    if (remainingMs <= 0) {
      if (step.expireSwitchId?.trim()) {
        scene.session.switches[step.expireSwitchId.trim()] = true;
        scene.syncRuntimeState();
      }
      stop();
      activeCountdownsByScene.delete(scene);
    }
  };

  scene.events.on("postupdate", onTick);
  scene.events.once("shutdown", stop);
  activeCountdownsByScene.set(scene, stop);
}
