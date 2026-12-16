import { dialogueHost } from "@/player/playSceneDom";
import type { PlaySceneContext } from "@/player/playSceneTypes";
import { isEmeraldMonsterStyle } from "@/project/emeraldMonsterStyle";
import { monsterCampaign } from "@/project/monsterJournal";
import { store } from "@/project/store";
import { terrainRecordAt } from "@/project/terrainAt";
import { mapTileSize } from "@/project/tileGeometry";

const AUTO_BANNER_DURATION_MS = 2350;
const AUTO_BANNER_FADE_MS = 280;

const KIND_LABELS: Record<"town" | "route" | "dungeon" | "league", string> = {
  town: "TOWN",
  route: "ROUTE",
  dungeon: "AREA",
  league: "SANCTUM",
};

/**
 * 맵 전환 직후 좌상단에 포켓몬(에메랄드/파이어레드)식 지역명 표지판을 비차단으로 띄운다.
 * - `system.autoLocationBanner` 가 명시적으로 `false` 이면 띄우지 않는다.
 * - 생략(undefined)일 때는 몬스터 수집(`system.monsterCollection === true`) 프로젝트에서만 자동 동작한다.
 * - 같은 맵 재진입 또는 같은 이름 맵 간 이동은 중복 표시하지 않는다.
 */
export function showAutoLocationBanner(scene: PlaySceneContext, fromMapId: string): void {
  const project = store.getCurrent();
  const enabled = project.system.autoLocationBanner ?? (project.system.monsterCollection === true);
  if (!enabled) return;
  if (!scene.map || scene.map.id === fromMapId) return;
  const title = scene.map.name?.trim();
  if (!title) return;
  const fromName = project.maps[fromMapId]?.name?.trim();
  if (fromName && fromName === title) return;

  const host = dialogueHost(scene);
  if (!host) return;
  // 전투·시네마틱 오버레이가 떠 있으면 지역명 표지판을 띄우지 않는다.
  if (document.querySelector('[data-testid="battle-scene"], [data-testid="cinematic-sequence"]')) return;
  // 기존 자동 표지판이나 수동 배너가 있으면 즉시 교체한다.
  host.querySelectorAll('[data-testid="auto-location-banner"]').forEach((node) => node.remove());

  const campaign = monsterCampaign(project);
  const location = campaign?.locations.find((entry) => entry.mapId === scene.map.id);
  const kind = location?.kind ?? ((scene.map.encounterTable?.length ?? 0) > 0 ? "route" : "town");
  const emerald = isEmeraldMonsterStyle(project);

  const banner = document.createElement("div");
  banner.className = "oprn-auto-loc-banner";
  banner.dataset.testid = "auto-location-banner";
  banner.dataset.locationKind = kind;
  if (emerald) banner.dataset.monsterStyle = "emerald";
  banner.setAttribute("role", "status");
  banner.setAttribute("aria-live", "polite");

  const accent = document.createElement("span");
  accent.className = "oprn-auto-loc-accent";
  accent.setAttribute("aria-hidden", "true");

  const body = document.createElement("div");
  body.className = "oprn-auto-loc-body";

  if (campaign?.name || location) {
    const sub = document.createElement("div");
    sub.className = "oprn-auto-loc-kicker";
    sub.textContent = location ? KIND_LABELS[location.kind] : campaign?.name ?? "";
    body.append(sub);
  }

  const nameNode = document.createElement("div");
  nameNode.className = "oprn-auto-loc-title";
  nameNode.dataset.testid = "auto-location-banner-title";
  nameNode.textContent = location?.name?.trim() || title;
  body.append(nameNode);

  banner.append(accent, body);
  host.append(banner);

  let cleaned = false;
  const fadeTimer = scene.time.delayedCall(Math.max(400, AUTO_BANNER_DURATION_MS - AUTO_BANNER_FADE_MS), () => {
    if (!cleaned) banner.classList.add("is-leaving");
  });
  const finish = (): void => {
    if (cleaned) return;
    cleaned = true;
    fadeTimer.remove(false);
    endTimer.remove(false);
    banner.remove();
  };
  const endTimer = scene.time.delayedCall(AUTO_BANNER_DURATION_MS, finish);
  scene.events.once("shutdown", finish);
}

const LEAF_COLORS = [0x266238, 0x429c4a, 0x6cd058, 0x9ce878] as const;

/**
 * 풀숲(조우 지형)을 밟았을 때 플레이어 발밑 칸에서 GBA 포켓몬 스타일 픽셀 잎사귀가 바스락 튀어 오르는 연출.
 */
export function spawnTallGrassRustle(scene: PlaySceneContext, tileX: number, tileY: number): void {
  const project = store.getCurrent();
  const enabled = project.system.tallGrassRustle ?? (project.system.monsterCollection === true);
  if (!enabled) return;
  if (!scene.add?.rectangle || !scene.tweens?.add) return;

  const tileSize = mapTileSize(scene.map);
  const baseX = (tileX + 0.5) * tileSize;
  const baseY = (tileY + 0.78) * tileSize;
  const baseDepth = (scene.player?.depth ?? 1000) + 14;

  const specks = [
    { ox: -5, oy: 0, dx: -8, dy: -8, w: 3, h: 2, color: LEAF_COLORS[1] },
    { ox: 5, oy: 0, dx: 8, dy: -9, w: 3, h: 2, color: LEAF_COLORS[2] },
    { ox: -3, oy: 2, dx: -6, dy: -5, w: 2, h: 2, color: LEAF_COLORS[0] },
    { ox: 3, oy: 2, dx: 6, dy: -6, w: 2, h: 2, color: LEAF_COLORS[3] },
    { ox: 0, oy: -1, dx: -2, dy: -10, w: 2, h: 2, color: LEAF_COLORS[2] },
    { ox: 1, oy: -1, dx: 3, dy: -10, w: 2, h: 2, color: LEAF_COLORS[3] },
    { ox: -6, oy: 2, dx: -9, dy: -3, w: 2, h: 2, color: LEAF_COLORS[1] },
    { ox: 6, oy: 2, dx: 9, dy: -3, w: 2, h: 2, color: LEAF_COLORS[0] },
  ] as const;

  for (const speck of specks) {
    const rect = scene.add.rectangle(baseX + speck.ox, baseY + speck.oy, speck.w, speck.h, speck.color, 1);
    rect.setDepth(baseDepth);
    scene.tweens.add({
      targets: rect,
      x: baseX + speck.ox + speck.dx,
      y: baseY + speck.oy + speck.dy,
      alpha: 0,
      duration: 260,
      ease: "Quad.easeOut",
      onComplete: () => {
        rect.destroy();
      },
    });
  }
}

const grassFootTufts = new WeakMap<PlaySceneContext, Map<string, Phaser.GameObjects.Graphics>>();

function drawPixelGrassTuft(g: Phaser.GameObjects.Graphics, tileSize: number): void {
  const s = Math.max(1, Math.round(tileSize / 16));
  g.clear();
  // 정통 GBA 포켓몬 에메랄드 풀숲 발밑 전경(캐릭터 발/다리 하단 6px 를 자연스럽게 가리는 3갈래 풀잎)
  const drawBlade = (ox: number, h: number): void => {
    const x = ox * s;
    // 어두운 윤곽 + 짙은 그늘
    g.fillStyle(0x1e4c30, 1);
    g.fillRect(x - s, -h * s, 4 * s, h * s);
    // 중간 에메랄드
    g.fillStyle(0x3a9444, 1);
    g.fillRect(x, -(h - 1) * s, 2 * s, (h - 1) * s);
    // 햇빛 라임 끝부분
    g.fillStyle(0x7cd45c, 1);
    g.fillRect(x, -(h - 1) * s, s, 2 * s);
  };
  drawBlade(-6, 5);
  drawBlade(-2, 6);
  drawBlade(2, 6);
  drawBlade(5, 5);
  // 하단 땅 이음 띠
  g.fillStyle(0x28663a, 0.92);
  g.fillRect(-7 * s, -2 * s, 14 * s, 2 * s);
}

/**
 * 플레이어와 팔로워가 풀숲(조우 지형) 위에 서 있을 때 발밑을 덮는 전경 풀잎을 동기화한다.
 * 캐릭터가 풀 위에 둥둥 떠 보이지 않고 진짜 풀숲 속을 헤치고 걷는 포켓몬 감각을 만든다.
 */
export function syncTallGrassFootOverlay(scene: PlaySceneContext): void {
  const project = store.getCurrent();
  const enabled = project.system.tallGrassRustle ?? (project.system.monsterCollection === true);
  if (!enabled || !scene.map || !scene.add?.graphics) return;

  let pool = grassFootTufts.get(scene);
  if (!pool) {
    pool = new Map();
    grassFootTufts.set(scene, pool);
    scene.events.once("shutdown", () => {
      for (const g of pool!.values()) g.destroy();
      pool!.clear();
      grassFootTufts.delete(scene);
    });
  }

  const tileSize = mapTileSize(scene.map);
  const activeKeys = new Set<string>();

  const syncSprite = (key: string, sprite: Phaser.GameObjects.Sprite | undefined): void => {
    if (!sprite || !sprite.visible || sprite.alpha <= 0.05) {
      const prev = pool!.get(key);
      if (prev) prev.setVisible(false);
      return;
    }
    const tx = Math.floor(sprite.x / tileSize);
    const ty = Math.floor((sprite.y - 2) / tileSize);
    const terrain = terrainRecordAt(project, { mapId: scene.map.id, x: tx, y: ty });
    const inGrass = (terrain?.record.encounterRatePercent ?? 0) > 0;
    let tuft = pool!.get(key);
    if (!inGrass) {
      if (tuft) tuft.setVisible(false);
      return;
    }
    if (!tuft) {
      tuft = scene.add.graphics();
      drawPixelGrassTuft(tuft, tileSize);
      pool!.set(key, tuft);
    }
    activeKeys.add(key);
    tuft.setVisible(true);
    tuft.setPosition(Math.round(sprite.x), Math.round((ty + 1) * tileSize));
    tuft.setDepth(sprite.depth + 2);
  };

  syncSprite("__player__", scene.player);
  if (scene.followerSprites) {
    for (const [fKey, fSprite] of scene.followerSprites.entries()) {
      syncSprite(`__follower_${fKey}`, fSprite);
    }
  }
  for (const [k, g] of pool.entries()) {
    if (!activeKeys.has(k)) g.setVisible(false);
  }
}
