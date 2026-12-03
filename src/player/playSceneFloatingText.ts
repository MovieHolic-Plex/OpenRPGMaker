import { TILE_SIZE } from "@/assets/bundled";
import { prefersReducedMotion } from "@/player/characterLanding";
import { spriteReliefLiftPx } from "@/player/playSceneRelief";
import type { PlaySceneContext } from "@/player/playSceneTypes";
import { runtimeMapWorldScale } from "@/player/runtimeViewScale";
import {
  clampFloatingTextDurationMs,
  FLOATING_TEXT_TONE_COLORS,
  type FloatingTextTone,
} from "@/project/floatingText";
import type { ShowAnimationTarget } from "@/project/types";

const FLOATING_TEXT_DEPTH = 405_000;
const FLOATING_TEXT_HEAD_GAP_PX = 6;
const FLOATING_TEXT_RISE_PX = 14;
const FLOATING_TEXT_POP_MS = 120;
const FLOATING_TEXT_FADE_MS = 220;

export type FloatingTextStepInput = {
  readonly text: string;
  readonly target: ShowAnimationTarget;
  readonly tone?: FloatingTextTone;
  readonly durationMs?: number;
  readonly wait?: boolean;
};

function resolveWorldAnchor(
  scene: PlaySceneContext,
  target: ShowAnimationTarget,
  currentEventId?: string
): { readonly x: number; readonly y: number } {
  const tileSize = scene.map.tileSize || TILE_SIZE;
  if (target === "player") {
    const sprite = scene.player;
    const height = sprite.displayHeight > 0 ? sprite.displayHeight : tileSize;
    return {
      x: sprite.x,
      y: sprite.y - height * sprite.originY - FLOATING_TEXT_HEAD_GAP_PX - spriteReliefLiftPx(scene.map, sprite),
    };
  }
  if ("eventId" in target) {
    const eventId = target.eventId || currentEventId || "";
    const sprite = eventId ? scene.eventSprites.get(eventId) : undefined;
    if (sprite) {
      const height = sprite.displayHeight > 0 ? sprite.displayHeight : tileSize;
      return {
        x: sprite.x,
        y: sprite.y - height * sprite.originY - FLOATING_TEXT_HEAD_GAP_PX - spriteReliefLiftPx(scene.map, sprite),
      };
    }
    return {
      x: scene.player.x,
      y: scene.player.y - tileSize - FLOATING_TEXT_HEAD_GAP_PX,
    };
  }
  return {
    x: (target.x + 0.5) * tileSize,
    y: target.y * tileSize - FLOATING_TEXT_HEAD_GAP_PX,
  };
}

export function showSceneFloatingText(
  scene: PlaySceneContext,
  step: FloatingTextStepInput,
  currentEventId?: string
): Promise<void> {
  const body = step.text.trim();
  if (!body) return Promise.resolve();

  const lifetime = clampFloatingTextDurationMs(step.durationMs);
  const anchor = resolveWorldAnchor(scene, step.target, currentEventId);
  const worldScale = runtimeMapWorldScale(scene);
  const color = FLOATING_TEXT_TONE_COLORS[step.tone ?? "info"];
  const reducedMotion =
    typeof window !== "undefined" && typeof window.matchMedia === "function" && prefersReducedMotion();

  const label = scene.add.text(anchor.x, anchor.y, body, {
    fontFamily: '"Pretendard Variable", "Noto Sans KR", monospace, sans-serif',
    fontSize: `${Math.max(10, Math.round(11 * worldScale))}px`,
    fontStyle: "bold",
    color,
    stroke: "#0f172a",
    strokeThickness: Math.max(2, Math.round(3 * worldScale)),
    align: "center",
  });
  label.setOrigin(0.5, 1);
  label.setDepth(FLOATING_TEXT_DEPTH);
  label.setScrollFactor(1);

  if (!reducedMotion) {
    label.setAlpha(0);
    label.setScale(0.85);
    scene.tweens.add({
      targets: label,
      alpha: 1,
      scale: 1,
      duration: FLOATING_TEXT_POP_MS,
      ease: "Back.easeOut",
    });
    scene.tweens.add({
      targets: label,
      y: anchor.y - FLOATING_TEXT_RISE_PX * worldScale,
      duration: lifetime,
      ease: "Sine.easeOut",
    });
    scene.tweens.add({
      targets: label,
      alpha: 0,
      delay: Math.max(FLOATING_TEXT_POP_MS, lifetime - FLOATING_TEXT_FADE_MS),
      duration: FLOATING_TEXT_FADE_MS,
    });
  }

  return new Promise<void>((resolve) => {
    let settled = false;
    const finish = (): void => {
      if (settled) return;
      settled = true;
      scene.tweens.killTweensOf(label);
      if (label.active) label.destroy();
      resolve();
    };
    const timer = scene.time.delayedCall(lifetime, finish);
    scene.events.once("shutdown", () => {
      timer.remove(false);
      finish();
    });
  });
}
