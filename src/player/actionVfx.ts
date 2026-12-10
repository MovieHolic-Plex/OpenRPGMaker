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
  count = 9,
): void {
  if (typeof scene.add?.graphics !== "function") return;
  const g = scene.add.graphics();
  g.setDepth(VFX_DEPTH);
  const angles = Array.from({ length: count }, (_, i) => ((Math.PI * 2 * i) / count) + (i % 2 === 0 ? 0.22 : -0.16));
  const progress = { t: 0 };
  scene.tweens.add({
    targets: progress,
    t: 1,
    duration: 225,
    ease: "Cubic.easeOut",
    onUpdate: () => {
      const t = progress.t;
      const fade = 1 - t;
      g.clear();
      if (t < 0.35) {
        const coreR = (1 - t / 0.35) * 9;
        g.fillStyle(0xffffff, 0.96);
        g.fillRect(worldX - coreR, worldY - 1.5, coreR * 2, 3);
        g.fillRect(worldX - 1.5, worldY - coreR, 3, coreR * 2);
      }
      g.fillStyle(0xffffff, 0.95 * fade);
      g.fillRect(worldX - 3.5 * fade, worldY - 3.5 * fade, 7 * fade, 7 * fade);
      g.fillStyle(color, 0.98 * fade);
      for (let i = 0; i < angles.length; i += 1) {
        const ang = angles[i]!;
        const speedMult = i % 3 === 0 ? 1.35 : i % 2 === 0 ? 1.05 : 0.8;
        const dist = (4 + (i % 2) * 3) + 24 * speedMult * t;
        const size = Math.max(1.6, 4.6 * (1 - t * 0.62));
        const px = worldX + Math.cos(ang) * dist;
        const py = worldY + Math.sin(ang) * dist;
        g.fillRect(px - size / 2, py - size / 2, size, size);
        if (t < 0.55) {
          g.fillStyle(0xffffff, 0.85 * fade);
          g.fillRect(px - size * 0.25, py - size * 0.25, size * 0.5, size * 0.5);
          g.fillStyle(color, 0.98 * fade);
        }
      }
    },
    onComplete: () => g.destroy(),
  });
}

/**
 * 타격 적중 순간 적의 몸통을 가로지르는 예리한 참격 섬광(Impact Slash Streak).
 * 중무기·막타·카운터일수록 궤적이 길어지고 교차 섬광이 더해져 타격 피드백을 명확히 전달한다.
 */
export function spawnImpactSlash(
  scene: PlaySceneContext,
  worldX: number,
  worldY: number,
  dirX: number,
  dirY: number,
  options?: { readonly color?: number; readonly heavy?: boolean },
): void {
  if (typeof scene.add?.graphics !== "function") return;
  const g = scene.add.graphics();
  g.setDepth(VFX_DEPTH + 1);
  const heavy = options?.heavy === true;
  const color = options?.color ?? (heavy ? 0xff9e44 : 0x8be4ff);
  const baseAng = Math.atan2(dirY || 0, dirX || 1) + (heavy ? 0.62 : -0.58);
  const halfLen = heavy ? 22 : 15;
  const maxThick = heavy ? 5.2 : 3.6;
  const progress = { t: 0 };

  const drawSlashStreak = (ang: number, lenScale: number, thick: number, alpha: number): void => {
    const ca = Math.cos(ang);
    const sa = Math.sin(ang);
    const px = -sa;
    const py = ca;
    const L = halfLen * lenScale;
    const tipA = { x: worldX - ca * L, y: worldY - sa * L };
    const tipB = { x: worldX + ca * L, y: worldY + sa * L };
    const midA = { x: worldX + px * thick, y: worldY + py * thick };
    const midB = { x: worldX - px * thick, y: worldY - py * thick };
    g.fillStyle(color, alpha * 0.85);
    g.fillPoints([tipA, midA, tipB, midB] as Phaser.Math.Vector2[], true, true);
    const innerT = Math.max(0.8, thick * 0.48);
    g.fillStyle(0xffffff, Math.min(1, alpha * 1.1));
    g.fillPoints(
      [
        tipA,
        { x: worldX + px * innerT, y: worldY + py * innerT },
        tipB,
        { x: worldX - px * innerT, y: worldY - py * innerT },
      ] as Phaser.Math.Vector2[],
      true,
      true,
    );
  };

  scene.tweens.add({
    targets: progress,
    t: 1,
    duration: heavy ? 195 : 155,
    ease: "Quad.easeOut",
    onUpdate: () => {
      const t = progress.t;
      const fade = 1 - t;
      const grow = 0.55 + Math.min(1, t * 2.2) * 0.65;
      const thick = Math.max(0.6, maxThick * (1 - t * 0.82));
      g.clear();
      drawSlashStreak(baseAng, grow, thick, fade);
      if (heavy) {
        drawSlashStreak(baseAng + Math.PI * 0.46, grow * 0.76, thick * 0.72, fade * 0.85);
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
