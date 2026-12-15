import { dialogueHost } from "@/player/playSceneDom";
import type { PlaySceneContext } from "@/player/playSceneTypes";
import { isEmeraldMonsterStyle } from "@/project/emeraldMonsterStyle";
import { monsterCampaign } from "@/project/monsterJournal";
import { store } from "@/project/store";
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

const LEAF_COLORS = [0x48a848, 0x68c858, 0x2e7838, 0x90e068] as const;

/**
 * 풀숲(조우 지형)을 밟았을 때 플레이어 발밑 칸에서 픽셀 잎사귀가 바스락 튀어 오르는 연출.
 * 외부 텍스처 의존 없이 Phaser 사각형 픽셀로 그려 어느 칩셋·해상도에서도 깨끗하게 동작한다.
 */
export function spawnTallGrassRustle(scene: PlaySceneContext, tileX: number, tileY: number): void {
  const project = store.getCurrent();
  const enabled = project.system.tallGrassRustle ?? (project.system.monsterCollection === true);
  if (!enabled) return;
  if (!scene.add?.rectangle || !scene.tweens?.add) return;

  const tileSize = mapTileSize(scene.map);
  const baseX = (tileX + 0.5) * tileSize;
  const baseY = (tileY + 0.82) * tileSize;
  const baseDepth = (scene.player?.depth ?? 1000) + 12;

  const specks = [
    { ox: -5, oy: -1, dx: -7, dy: -7, w: 3, h: 2, color: LEAF_COLORS[0] },
    { ox: 4, oy: -1, dx: 7, dy: -8, w: 3, h: 2, color: LEAF_COLORS[1] },
    { ox: -2, oy: 1, dx: -5, dy: -5, w: 2, h: 2, color: LEAF_COLORS[2] },
    { ox: 2, oy: 1, dx: 5, dy: -5, w: 2, h: 2, color: LEAF_COLORS[3] },
    { ox: 0, oy: -2, dx: 1, dy: -9, w: 2, h: 2, color: LEAF_COLORS[1] },
  ] as const;

  for (const speck of specks) {
    const rect = scene.add.rectangle(baseX + speck.ox, baseY + speck.oy, speck.w, speck.h, speck.color, 0.95);
    rect.setDepth(baseDepth);
    scene.tweens.add({
      targets: rect,
      x: baseX + speck.ox + speck.dx,
      y: baseY + speck.oy + speck.dy,
      alpha: 0,
      duration: 240,
      ease: "Quad.easeOut",
      onComplete: () => {
        rect.destroy();
      },
    });
  }
}
