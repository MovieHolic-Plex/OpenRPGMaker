import { CHARACTER_SHADOW_DEPTH_BASE } from "@/player/characterShadow";
import { playMonsterSfx } from "@/player/monsterSfx";
import { dialogueHost } from "@/player/playSceneDom";
import type { PlaySceneContext } from "@/player/playSceneTypes";
import { isEmeraldMonsterStyle } from "@/project/emeraldMonsterStyle";
import { readTileset } from "@/project/lazyTilesetRead";
import { monsterCampaign } from "@/project/monsterJournal";
import { store } from "@/project/store";
import { terrainRecordAt } from "@/project/terrainAt";
import { mapTileSize } from "@/project/tileGeometry";
import type { GameMap, Project } from "@/project/types";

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

export type TallGrassBiome = "grass" | "autumn" | "ash" | "swamp" | "snow";

interface TallGrassBiomePalette {
  readonly specks: readonly [number, number, number, number];
  readonly outline: number;
  readonly mid: number;
  readonly highlight: number;
  readonly base: number;
}

export const TALL_GRASS_BIOME_PALETTES: Readonly<Record<TallGrassBiome, TallGrassBiomePalette>> = {
  grass: {
    specks: [0x266238, 0x429c4a, 0x6cd058, 0x9ce878],
    outline: 0x1e4c30,
    mid: 0x3a9444,
    highlight: 0x7cd45c,
    base: 0x28663a,
  },
  autumn: {
    specks: [0x7c2d18, 0xc84e22, 0xe88a2a, 0xf8c654],
    outline: 0x5c2012,
    mid: 0xc24c22,
    highlight: 0xf4ae3e,
    base: 0x863518,
  },
  ash: {
    specks: [0x464852, 0x767a84, 0xa8aeb8, 0xd8b478],
    outline: 0x32343c,
    mid: 0x6c707a,
    highlight: 0xc8b288,
    base: 0x4b4e58,
  },
  swamp: {
    specks: [0x1b4642, 0x2d6e5e, 0x4c9678, 0x7ec296],
    outline: 0x143634,
    mid: 0x2c6858,
    highlight: 0x62ae86,
    base: 0x1e4e44,
  },
  snow: {
    specks: [0x4f7b9e, 0x86b4d6, 0xc4e2f5, 0xf0faff],
    outline: 0x3a5e7c,
    mid: 0x7ba8cc,
    highlight: 0xdcf2ff,
    base: 0x5682a4,
  },
};

const ASH_BIOME_RE = /(?:화산|화산재|용암|협곡|재풀|(?<![a-z])(?:ash|volcano|canyon|magma|cinder)(?![a-z]))/i;
const SWAMP_BIOME_RE = /(?:늪|습지|습초원|사파리|진흙|(?<![a-z])(?:swamp|marsh|bog|safari|mire)(?![a-z]))/i;
const AUTUMN_BIOME_RE = /(?:단풍|가을|낙엽|신사|전통|(?<![a-z])(?:autumn|maple|fall|crimson|shrine)(?![a-z]))/i;
const SNOW_BIOME_RE = /(?:설원|눈밭|빙하|얼음|겨울|(?<![a-z])(?:snow|ice|frost|winter|glacier|tundra)(?![a-z]))/i;
const MUD_TILE_RE = /(?:진흙|갯벌|뻘|질퍽|(?<![a-z])(?:mud|mire|marsh-mud|sludge)(?![a-z]))/i;

function classifyBiomeText(text: string): TallGrassBiome | null {
  if (!text) return null;
  if (ASH_BIOME_RE.test(text)) return "ash";
  if (SWAMP_BIOME_RE.test(text)) return "swamp";
  if (AUTUMN_BIOME_RE.test(text)) return "autumn";
  if (SNOW_BIOME_RE.test(text)) return "snow";
  return null;
}

/**
 * Infer tall-grass biome palette (`grass`, `autumn`, `ash`, `swamp`, `snow`) from
 * the cell's tileMeta tags, terrain record, tileset theme, or map metadata.
 */
export function resolveTallGrassBiome(
  project: Project,
  map: GameMap,
  tileX: number,
  tileY: number,
): TallGrassBiome {
  const tx = Math.trunc(tileX);
  const ty = Math.trunc(tileY);
  const tileset = readTileset(project.tilesets, map.tilesetId);
  if (tx >= 0 && ty >= 0 && tx < map.width && ty < map.height) {
    const idx = ty * map.width + tx;
    const lower = map.lowerTiles[idx] ?? -1;
    const upper = map.upperTiles[idx] ?? -1;
    const tileParts: string[] = [];
    for (const tid of [upper, lower]) {
      if (tid < 0) continue;
      const meta = tileset?.tileMeta?.[tid];
      if (!meta) continue;
      if (meta.label) tileParts.push(meta.label);
      if (meta.tags?.length) tileParts.push(meta.tags.join(" "));
    }
    const fromTile = classifyBiomeText(tileParts.join(" "));
    if (fromTile) return fromTile;

    const terrain = terrainRecordAt(project, { mapId: map.id, x: tx, y: ty });
    const fromTerrain = classifyBiomeText(terrain?.record.name ?? "");
    if (fromTerrain) return fromTerrain;
  }

  const fromMapAndTileset = classifyBiomeText(
    `${map.name ?? ""} ${map.id} ${map.tilesetId} ${tileset?.name ?? ""} ${tileset?.image.id ?? ""} ${map.tilesetLook?.surface ?? ""} ${map.tilesetLook?.trees ?? ""}`,
  );
  return fromMapAndTileset ?? "grass";
}

/** Returns true when `(tileX, tileY)` is tall grass (encounter terrain OR `"tall-grass"` tileMeta). */
export function isTallGrassCell(
  project: Project,
  map: GameMap,
  tileX: number,
  tileY: number,
): boolean {
  const tx = Math.trunc(tileX);
  const ty = Math.trunc(tileY);
  if (tx < 0 || ty < 0 || tx >= map.width || ty >= map.height) return false;
  const terrain = terrainRecordAt(project, { mapId: map.id, x: tx, y: ty });
  if ((terrain?.record.encounterRatePercent ?? 0) > 0) return true;
  const tileset = readTileset(project.tilesets, map.tilesetId);
  if (!tileset) return false;
  const idx = ty * map.width + tx;
  for (const tid of [map.upperTiles[idx] ?? -1, map.lowerTiles[idx] ?? -1]) {
    if (tid < 0) continue;
    const tags = tileset.tileMeta?.[tid]?.tags;
    if (tags?.includes("tall-grass")) return true;
  }
  return false;
}

/** Returns true when `(tileX, tileY)` is muddy/marsh terrain (triggers 0.75x slowdown + brown splash). */
export function isMudCell(
  project: Project,
  map: GameMap,
  tileX: number,
  tileY: number,
): boolean {
  const tx = Math.trunc(tileX);
  const ty = Math.trunc(tileY);
  if (tx < 0 || ty < 0 || tx >= map.width || ty >= map.height) return false;
  const idx = ty * map.width + tx;
  const tileset = readTileset(project.tilesets, map.tilesetId);
  const lower = map.lowerTiles[idx] ?? -1;
  if (tileset && lower >= 0) {
    const meta = tileset.tileMeta?.[lower];
    if (meta) {
      if (meta.tags?.includes("mud")) return true;
      if (MUD_TILE_RE.test(`${meta.label ?? ""} ${(meta.tags ?? []).join(" ")}`)) return true;
    }
  }
  const terrain = terrainRecordAt(project, { mapId: map.id, x: tx, y: ty });
  if (terrain?.record.name && MUD_TILE_RE.test(terrain.record.name)) return true;
  return false;
}

export interface TallGrassRustleOptions {
  /** Play `"walk-grass"` monster SFX cleanly on rustle (default true). */
  readonly playSfx?: boolean;
  /** Override auto-inferred biome palette. */
  readonly biome?: TallGrassBiome;
}

/**
 * 풀숲(조우 지형)을 밟았을 때 플레이어 발밑 칸에서 바이옴 팔레트에 맞춘 GBA 포켓몬 스타일 픽셀 잎사귀가 바스락 튀어 오르는 연출.
 */
export function spawnTallGrassRustle(
  scene: PlaySceneContext,
  tileX: number,
  tileY: number,
  options?: TallGrassRustleOptions,
): void {
  const project = store.getCurrent();
  const enabled = project.system.tallGrassRustle ?? (project.system.monsterCollection === true);
  if (!enabled) return;

  if (options?.playSfx !== false) {
    playMonsterSfx(project, "walk-grass");
  }

  if (!scene.add?.rectangle || !scene.tweens?.add) return;

  const biome = options?.biome ?? resolveTallGrassBiome(project, scene.map, tileX, tileY);
  const colors = TALL_GRASS_BIOME_PALETTES[biome].specks;
  const tileSize = mapTileSize(scene.map);
  const baseX = (tileX + 0.5) * tileSize;
  const baseY = (tileY + 0.78) * tileSize;
  const baseDepth = (scene.player?.depth ?? 1000) + 14;

  const specks = [
    { ox: -5, oy: 0, dx: -8, dy: -8, w: 3, h: 2, color: colors[1] },
    { ox: 5, oy: 0, dx: 8, dy: -9, w: 3, h: 2, color: colors[2] },
    { ox: -3, oy: 2, dx: -6, dy: -5, w: 2, h: 2, color: colors[0] },
    { ox: 3, oy: 2, dx: 6, dy: -6, w: 2, h: 2, color: colors[3] },
    { ox: 0, oy: -1, dx: -2, dy: -10, w: 2, h: 2, color: colors[2] },
    { ox: 1, oy: -1, dx: 3, dy: -10, w: 2, h: 2, color: colors[3] },
    { ox: -6, oy: 2, dx: -9, dy: -3, w: 2, h: 2, color: colors[1] },
    { ox: 6, oy: 2, dx: 9, dy: -3, w: 2, h: 2, color: colors[0] },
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

/**
 * Crisp 6px pixel dust puff burst spawned when landing from a ledge hop.
 */
export function spawnLedgeLandingDust(
  scene: PlaySceneContext,
  tileX: number,
  tileY: number,
): void {
  if (!scene.add?.rectangle || !scene.tweens?.add) return;
  const tileSize = mapTileSize(scene.map);
  const baseX = (tileX + 0.5) * tileSize;
  const baseY = (tileY + 0.88) * tileSize;
  const depth = (scene.player?.depth ?? 1000) + 12;

  const puffs = [
    { ox: -5, oy: 0, dx: -7, dy: -3, w: 6, h: 3, color: 0xeee6d0 },
    { ox: 5, oy: 0, dx: 7, dy: -3, w: 6, h: 3, color: 0xeee6d0 },
    { ox: -2, oy: 1, dx: -5, dy: -5, w: 4, h: 3, color: 0xd6c7a6 },
    { ox: 2, oy: 1, dx: 5, dy: -5, w: 4, h: 3, color: 0xd6c7a6 },
    { ox: 0, oy: 1, dx: 0, dy: 2, w: 6, h: 2, color: 0xc2b08d },
  ] as const;

  for (const puff of puffs) {
    const rect = scene.add.rectangle(baseX + puff.ox, baseY + puff.oy, puff.w, puff.h, puff.color, 0.92);
    rect.setDepth(depth);
    scene.tweens.add({
      targets: rect,
      x: baseX + puff.ox + puff.dx,
      y: baseY + puff.oy + puff.dy,
      alpha: 0,
      duration: 210,
      ease: "Quad.easeOut",
      onComplete: () => rect.destroy(),
    });
  }
}

/**
 * Brown pixel splash droplets emitted when stepping through marsh/mud tiles.
 */
export function spawnMudSplash(
  scene: PlaySceneContext,
  tileX: number,
  tileY: number,
): void {
  if (!scene.add?.rectangle || !scene.tweens?.add) return;
  const tileSize = mapTileSize(scene.map);
  const baseX = (tileX + 0.5) * tileSize;
  const baseY = (tileY + 0.86) * tileSize;
  const depth = (scene.player?.depth ?? 1000) + 11;

  const drops = [
    { ox: -4, oy: 0, dx: -6, dy: -6, w: 2, h: 2, color: 0x5c3c24 },
    { ox: 4, oy: 0, dx: 6, dy: -6, w: 2, h: 2, color: 0x7a5230 },
    { ox: -2, oy: 1, dx: -4, dy: -8, w: 2, h: 2, color: 0x9c6d42 },
    { ox: 2, oy: 1, dx: 4, dy: -7, w: 2, h: 2, color: 0x6b472a },
    { ox: 0, oy: 1, dx: 1, dy: -5, w: 3, h: 2, color: 0x855a36 },
  ] as const;

  for (const drop of drops) {
    const rect = scene.add.rectangle(baseX + drop.ox, baseY + drop.oy, drop.w, drop.h, drop.color, 0.95);
    rect.setDepth(depth);
    scene.tweens.add({
      targets: rect,
      x: baseX + drop.ox + drop.dx,
      y: baseY + drop.oy + drop.dy,
      alpha: 0,
      duration: 220,
      ease: "Quad.easeOut",
      onComplete: () => rect.destroy(),
    });
  }
}

// ---------------------------------------------------------------------------
// Independent Elliptical Ground Shadow for Ledge Hops
// ---------------------------------------------------------------------------

const ledgeShadows = new WeakMap<PlaySceneContext, Phaser.GameObjects.Graphics>();

/**
 * Render an independent elliptical ground shadow linearly on `(groundX, groundY)`
 * while the player sprite arcs vertically over a one-way ledge.
 */
export function syncLedgeGroundShadow(
  scene: PlaySceneContext,
  groundX: number,
  groundY: number,
  progress: number,
  tileSize: number,
): void {
  if (!scene.add?.graphics) return;
  let shadow = ledgeShadows.get(scene);
  if (!shadow) {
    shadow = scene.add.graphics();
    ledgeShadows.set(scene, shadow);
    scene.events?.once?.("shutdown", () => {
      shadow?.destroy();
      ledgeShadows.delete(scene);
    });
  }
  const arc = Math.sin(Math.max(0, Math.min(1, progress)) * Math.PI);
  const rx = Math.max(4, Math.round(tileSize * (0.42 - 0.1 * arc)));
  const ry = Math.max(2, Math.round(tileSize * (0.18 - 0.04 * arc)));
  const alpha = 0.42 - 0.14 * arc;
  shadow.clear();
  shadow.fillStyle(0x0c141c, alpha);
  shadow.fillEllipse(0, 0, rx * 2, ry * 2);
  shadow.setPosition(Math.round(groundX), Math.round(groundY - 2));
  shadow.setDepth(CHARACTER_SHADOW_DEPTH_BASE + Math.round(groundY));
  shadow.setVisible(true);
}

/** Hide the independent ledge ground shadow upon landing or hop cancellation. */
export function clearLedgeGroundShadow(scene: PlaySceneContext): void {
  const shadow = ledgeShadows.get(scene);
  if (shadow) shadow.setVisible(false);
}

// ---------------------------------------------------------------------------
// Biome-Aware Foreground Tall Grass Foot Overlay
// ---------------------------------------------------------------------------

type GrassTuftEntry = {
  readonly graphics: Phaser.GameObjects.Graphics;
  biome: TallGrassBiome;
  tileSize: number;
};

const grassFootTufts = new WeakMap<PlaySceneContext, Map<string, GrassTuftEntry>>();

function drawPixelGrassTuft(
  g: Phaser.GameObjects.Graphics,
  tileSize: number,
  biome: TallGrassBiome,
): void {
  const s = Math.max(1, Math.round(tileSize / 16));
  const palette = TALL_GRASS_BIOME_PALETTES[biome];
  g.clear();
  // 정통 GBA 포켓몬 에메랄드 풀숲 발밑 전경(캐릭터 발/다리 하단 6px 를 자연스럽게 가리는 4갈래 풀잎)
  const drawBlade = (ox: number, h: number): void => {
    const x = ox * s;
    g.fillStyle(palette.outline, 1);
    g.fillRect(x - s, -h * s, 4 * s, h * s);
    g.fillStyle(palette.mid, 1);
    g.fillRect(x, -(h - 1) * s, 2 * s, (h - 1) * s);
    g.fillStyle(palette.highlight, 1);
    g.fillRect(x, -(h - 1) * s, s, 2 * s);
  };
  drawBlade(-6, 5);
  drawBlade(-2, 6);
  drawBlade(2, 6);
  drawBlade(5, 5);
  g.fillStyle(palette.base, 0.92);
  g.fillRect(-7 * s, -2 * s, 14 * s, 2 * s);
}

/**
 * 플레이어와 팔로워가 풀숲(조우 지형) 위에 서 있을 때 발밑을 덮는 바이옴별 전경 풀잎을 동기화한다.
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
      for (const entry of pool!.values()) entry.graphics.destroy();
      pool!.clear();
      grassFootTufts.delete(scene);
    });
  }

  const tileSize = mapTileSize(scene.map);
  const activeKeys = new Set<string>();

  const syncSprite = (key: string, sprite: Phaser.GameObjects.Sprite | undefined): void => {
    if (!sprite || !sprite.visible || sprite.alpha <= 0.05) {
      const prev = pool!.get(key);
      if (prev) prev.graphics.setVisible(false);
      return;
    }
    const tx = Math.floor(sprite.x / tileSize);
    const ty = Math.floor((sprite.y - 2) / tileSize);
    const inGrass = isTallGrassCell(project, scene.map, tx, ty);
    let entry = pool!.get(key);
    if (!inGrass) {
      if (entry) entry.graphics.setVisible(false);
      return;
    }
    const biome = resolveTallGrassBiome(project, scene.map, tx, ty);
    if (!entry) {
      const g = scene.add.graphics();
      drawPixelGrassTuft(g, tileSize, biome);
      entry = { graphics: g, biome, tileSize };
      pool!.set(key, entry);
    } else if (entry.biome !== biome || entry.tileSize !== tileSize) {
      drawPixelGrassTuft(entry.graphics, tileSize, biome);
      entry.biome = biome;
      entry.tileSize = tileSize;
    }
    activeKeys.add(key);
    entry.graphics.setVisible(true);
    entry.graphics.setPosition(Math.round(sprite.x), Math.round((ty + 1) * tileSize));
    entry.graphics.setDepth(sprite.depth + 2);
  };

  syncSprite("__player__", scene.player);
  if (scene.followerSprites) {
    for (const [fKey, fSprite] of scene.followerSprites.entries()) {
      syncSprite(`__follower_${fKey}`, fSprite);
    }
  }
  for (const [k, entry] of pool.entries()) {
    if (!activeKeys.has(k)) entry.graphics.setVisible(false);
  }
}
