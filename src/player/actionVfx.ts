import { MAP_UPPER_LAYER_DEPTH, characterSpriteX, characterSpriteY } from "@/player/characterDepth";
import type { ActionProjectile } from "@/player/actionCombatTypes";
import type { PlaySceneContext } from "@/player/playSceneTypes";
import { mapTileSize } from "@/project/tileGeometry";

const VFX_DEPTH = MAP_UPPER_LAYER_DEPTH + 2;

export function spawnHitSparks(
  scene: PlaySceneContext,
  worldX: number,
  worldY: number,
  color = 0xffe680,
  count = 6,
): void {
  if (typeof scene.add?.graphics !== "function") return;
  const g = scene.add.graphics();
  g.setDepth(VFX_DEPTH);
  const angles = Array.from({ length: count }, (_, i) => ((Math.PI * 2 * i) / count) + (i % 2 === 0 ? 0.18 : -0.18));
  const progress = { t: 0 };
  scene.tweens.add({
    targets: progress,
    t: 1,
    duration: 185,
    ease: "Cubic.easeOut",
    onUpdate: () => {
      const t = progress.t;
      const fade = 1 - t;
      g.clear();
      g.fillStyle(0xffffff, 0.9 * fade);
      g.fillRect(worldX - 2 * fade, worldY - 2 * fade, 4 * fade, 4 * fade);
      g.fillStyle(color, 0.95 * fade);
      for (let i = 0; i < angles.length; i += 1) {
        const ang = angles[i]!;
        const dist = (4 + (i % 2) * 3) + 13 * t;
        const size = Math.max(1.2, 3.2 * (1 - t * 0.65));
        const px = worldX + Math.cos(ang) * dist;
        const py = worldY + Math.sin(ang) * dist;
        g.fillRect(px - size / 2, py - size / 2, size, size);
      }
    },
    onComplete: () => g.destroy(),
  });
}

export function spawnShockwaveRing(
  scene: PlaySceneContext,
  worldX: number,
  worldY: number,
  options: { readonly color: number; readonly maxRadiusPx: number; readonly durationMs?: number },
): void {
  if (typeof scene.add?.graphics !== "function") return;
  const g = scene.add.graphics();
  g.setDepth(VFX_DEPTH);
  const progress = { t: 0 };
  const segments = 16;
  scene.tweens.add({
    targets: progress,
    t: 1,
    duration: options.durationMs ?? 280,
    ease: "Cubic.easeOut",
    onUpdate: () => {
      const t = progress.t;
      const fade = 1 - t;
      const outer = 4 + options.maxRadiusPx * t;
      const inner = Math.max(1, outer - (4.5 * (1 - t * 0.5)));
      const pts: Phaser.Types.Math.Vector2Like[] = [];
      for (let i = 0; i <= segments; i += 1) {
        const rad = (Math.PI * 2 * i) / segments;
        pts.push({ x: worldX + Math.cos(rad) * outer, y: worldY + Math.sin(rad) * outer });
      }
      for (let i = segments; i >= 0; i -= 1) {
        const rad = (Math.PI * 2 * i) / segments;
        pts.push({ x: worldX + Math.cos(rad) * inner, y: worldY + Math.sin(rad) * inner });
      }
      g.clear();
      g.fillStyle(options.color, 0.72 * fade);
      g.fillPoints(pts as Phaser.Math.Vector2[], true, true);
    },
    onComplete: () => g.destroy(),
  });
}

/**
 * 매 프레임 활성 투사체의 방향성 픽셀 화살촉·에너지 코어·잔상 꼬리를 공용 그래픽 레이어에 그린다.
 * (기존 3px 단색 원 대신 비행 방향과 속성이 한눈에 읽히는 도트 탄환을 합성한다.)
 */
export function redrawProjectileTrails(
  scene: PlaySceneContext,
  graphics: Phaser.GameObjects.Graphics | undefined,
  projectiles: readonly ActionProjectile[],
): void {
  if (!graphics) return;
  graphics.clear();
  if (projectiles.length === 0) return;
  const tile = mapTileSize(scene.map);
  const eyeHeight = scene.map.terrainDesign?.gameplay?.eyeHeight ?? 1;
  const useHeight = Boolean(scene.map.terrainDesign?.gameplay?.projectileHeight);

  for (const p of projectiles) {
    const wx = characterSpriteX(p.x, tile);
    const wy = characterSpriteY(p.y, tile) - tile / 2 - (useHeight ? (p.flightHeight - eyeHeight) * tile : 0);
    const len = Math.max(0.001, Math.hypot(p.dirX, p.dirY));
    const nx = p.dirX / len;
    const ny = p.dirY / len;
    const px = -ny;
    const py = nx;

    // 1) 뒤쪽 잔상 꼬리 2단
    const tailColor = p.faction === "player" ? p.color : 0xff5522;
    graphics.fillStyle(tailColor, 0.32);
    graphics.fillRect(wx - nx * 9 - 2, wy - ny * 9 - 2, 4, 4);
    graphics.fillStyle(tailColor, 0.58);
    graphics.fillRect(wx - nx * 5 - 2.5, wy - ny * 5 - 2.5, 5, 5);

    // 2) 방향성 다이아몬드 탄두 + 밝은 코어
    const tipX = wx + nx * 5.5;
    const tipY = wy + ny * 5.5;
    const backX = wx - nx * 3.5;
    const backY = wy - ny * 3.5;
    graphics.fillStyle(p.color, 0.96);
    graphics.fillPoints(
      [
        { x: tipX, y: tipY },
        { x: wx + px * 3.2, y: wy + py * 3.2 },
        { x: backX, y: backY },
        { x: wx - px * 3.2, y: wy - py * 3.2 },
      ] as Phaser.Types.Math.Vector2Like[] as Phaser.Math.Vector2[],
      true,
      true,
    );
    graphics.fillStyle(0xffffff, 0.92);
    graphics.fillRect(wx - 1.5, wy - 1.5, 3, 3);
  }
}
