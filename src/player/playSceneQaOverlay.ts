// player/playSceneQaOverlay.ts
// 테스트 실행 중 캔버스 위에 통행 불가 타일(빨강)과 활성 이벤트 트리거/ID(청록·주황·보라)를 그려 주는 QA 오버레이.
// collisionOverlay 토글이 꺼져 있거나 일반 출하 빌드(qaInstrumentation !== true)에서는 아무 객체도 만들지 않는다.

import type Phaser from "phaser";
import { isPassable } from "@/project/collision";
import { mapTileSize } from "@/project/tileGeometry";
import { store } from "@/project/store";
import type { PlaySceneContext } from "@/player/playSceneTypes";
import type { CullViewport } from "@/player/playSceneTileCulling";
import { qaCollisionOverlayForScene } from "@/player/qaRuntimeControls";
import { runtimeEventViewsForMap } from "@/project/runtimeEventState";

type OverlayState = {
  graphics: Phaser.GameObjects.Graphics;
  labels: Phaser.GameObjects.Text[];
  signature: string;
};

const OVERLAY_DEPTH = 950_000;
const MAX_VISIBLE_LABELS = 36;
const overlays = new WeakMap<Phaser.Scene, OverlayState>();

function triggerColor(kind: string): number {
  if (kind === "auto") return 0xf59e0b;
  if (kind === "parallel") return 0xa855f7;
  if (kind === "playerTouch" || kind === "eventTouch") return 0x22c55e;
  return 0x38bdf8;
}

function triggerShortTag(kind: string): string {
  if (kind === "auto") return "AUTO";
  if (kind === "parallel") return "PAR";
  if (kind === "playerTouch") return "TCH";
  if (kind === "eventTouch") return "ETC";
  return "ACT";
}

function clearLabels(state: OverlayState): void {
  for (const label of state.labels) label.destroy();
  state.labels = [];
}

export function destroyPlaySceneQaOverlay(scene: Phaser.Scene): void {
  const existing = overlays.get(scene);
  if (!existing) return;
  clearLabels(existing);
  existing.graphics.destroy();
  overlays.delete(scene);
}

export function syncPlaySceneQaOverlay(
  scene: PlaySceneContext,
  viewport: CullViewport,
): void {
  if (!qaCollisionOverlayForScene(scene) || !scene.map) {
    if (overlays.has(scene)) destroyPlaySceneQaOverlay(scene);
    return;
  }

  let state = overlays.get(scene);
  if (!state) {
    const graphics = scene.add.graphics();
    graphics.setDepth(OVERLAY_DEPTH);
    state = { graphics, labels: [], signature: "" };
    overlays.set(scene, state);
    scene.events.once("shutdown", () => destroyPlaySceneQaOverlay(scene));
    scene.events.once("destroy", () => destroyPlaySceneQaOverlay(scene));
  }

  const project = store.getCurrent();
  const map = scene.map;
  const tileSize = mapTileSize(map);
  const startX = Math.max(0, Math.floor(viewport.x / tileSize) - 1);
  const endX = Math.min(map.width - 1, Math.ceil((viewport.x + viewport.width) / tileSize) + 1);
  const startY = Math.max(0, Math.floor(viewport.y / tileSize) - 1);
  const endY = Math.min(map.height - 1, Math.ceil((viewport.y + viewport.height) / tileSize) + 1);

  const views = runtimeEventViewsForMap(project, map, scene.session, scene.eventPositions);
  const eventSig = views.map((v) => `${v.event.id}:${v.x},${v.y}:${v.pageId ?? ""}:${v.trigger.kind}`).join("|");
  const signature = `${map.id}|${startX},${startY},${endX},${endY}|${scene.tileX},${scene.tileY}|${eventSig}`;
  if (state.signature === signature) return;
  state.signature = signature;

  const g = state.graphics;
  g.clear();
  clearLabels(state);

  // 1. 통행 불가 타일 표시
  g.fillStyle(0xef4444, 0.28);
  g.lineStyle(1, 0xf87171, 0.45);
  for (let y = startY; y <= endY; y += 1) {
    for (let x = startX; x <= endX; x += 1) {
      if (isPassable(project, map, x, y)) continue;
      const px = x * tileSize;
      const py = y * tileSize;
      g.fillRect(px + 0.5, py + 0.5, tileSize - 1, tileSize - 1);
      g.strokeRect(px + 0.5, py + 0.5, tileSize - 1, tileSize - 1);
    }
  }

  // 2. 플레이어 현재 칸 하이라이트
  g.lineStyle(1.5, 0xfacc15, 0.9);
  g.strokeRect(scene.tileX * tileSize + 0.5, scene.tileY * tileSize + 0.5, tileSize - 1, tileSize - 1);

  // 3. 활성 이벤트 박스 + 라벨
  let labelCount = 0;
  for (const view of views) {
    if (view.x < startX || view.x > endX || view.y < startY || view.y > endY) continue;
    const color = triggerColor(view.trigger.kind);
    const w = (view.footprint?.width ?? 1) * tileSize;
    const h = (view.footprint?.height ?? 1) * tileSize;
    const px = view.x * tileSize;
    const py = view.y * tileSize;
    g.fillStyle(color, 0.24);
    g.lineStyle(1.25, color, 0.92);
    g.fillRect(px + 0.5, py + 0.5, w - 1, h - 1);
    g.strokeRect(px + 0.5, py + 0.5, w - 1, h - 1);

    if (labelCount < MAX_VISIBLE_LABELS) {
      const shortName = view.event.name?.trim() || view.event.id;
      const clipped = shortName.length > 10 ? `${shortName.slice(0, 9)}…` : shortName;
      const text = scene.add.text(
        px + 1,
        Math.max(0, py - 9),
        `${triggerShortTag(view.trigger.kind)} ${clipped}`,
        {
          fontFamily: "monospace",
          fontSize: "7px",
          color: "#ffffff",
          backgroundColor: "rgba(12,14,20,0.82)",
          padding: { left: 2, right: 2, top: 1, bottom: 1 },
        },
      );
      text.setDepth(OVERLAY_DEPTH + 1);
      text.setResolution(2);
      state.labels.push(text);
      labelCount += 1;
    }
  }
}
