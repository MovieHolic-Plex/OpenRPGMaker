// Runtime Pokemon Field Skills / HM Obstacles interaction hook & GBA VFX/SFX layer.
//
// Provides:
//   - Crisp GBA-style monster cut-in banner (180ms slide-in) with pixelated sprite
//   - Monster SFX playback (`hm-cut`, `hm-rock-smash`, `hm-surf`)
//   - Pixel particle bursts for Cut (slash + leaf chips), Rock Smash (shatter debris),
//     Strength (boulder dust ring + pit-slot snap celebration), and Surf (water splash)
//   - Strength boulder push gating & pit-slot snap switch triggering
//   - Surf runtime state toggle & water tile traversal + automatic shore dismount

import { resolveAssetResourceUrl } from "@/assets/generatedAssetResourceResolver";
import { playMonsterSfx } from "@/player/monsterSfx";
import { dialogueHost } from "@/player/playSceneDom";
import type { PlaySceneContext } from "@/player/playSceneTypes";
import { inBounds, isPassable } from "@/project/collision";
import {
  checkPartyFieldSkillCapability,
  FIELD_OBSTACLE_DEFAULTS,
  HM_SURFING_SWITCH_ID,
  parseFieldObstacleMeta,
  type FieldObstacleKind,
  type FieldObstacleOptions,
  type FieldObstaclePitTarget,
} from "@/project/fieldObstacles";
import { readTileset } from "@/project/lazyTilesetRead";
import type { RuntimeEventView } from "@/project/runtimeEventState";
import type { PlaySession } from "@/project/session";
import { store } from "@/project/store";
import { mapTileSize } from "@/project/tileGeometry";
import { tileCategoriesForTile } from "@/project/tilesetPalette";
import type { GameMap, Project, SelfSwitchKey } from "@/project/types";
import { isWaterTagged } from "@/project/vehicles";

const CUT_IN_SLIDE_MS = 180;
const CUT_IN_HOLD_MS = 440;
const CUT_IN_OUT_MS = 160;

export interface FieldHmCutInOptions {
  readonly kind: FieldObstacleKind;
  readonly monsterName: string;
  readonly moveName?: string;
  readonly spriteUrl?: string | null;
  readonly accentColor?: string;
}

/**
 * Display a crisp GBA Pokemon-style monster cut-in banner across the stage
 * (180ms slide-in -> 440ms hold -> 160ms slide-out). Non-blocking on headless/no-DOM hosts.
 */
export function showFieldHmCutIn(
  scene: PlaySceneContext,
  opts: FieldHmCutInOptions,
): Promise<void> {
  if (typeof document === "undefined") return Promise.resolve();
  const host = dialogueHost(scene);
  if (!host) return Promise.resolve();

  const spec = FIELD_OBSTACLE_DEFAULTS[opts.kind];
  const accent = opts.accentColor ?? spec.accentColor;
  const moveName = opts.moveName ?? spec.moveLabel;

  host.querySelectorAll('[data-testid="field-hm-cutin"]').forEach((el) => el.remove());

  const banner = document.createElement("div");
  banner.dataset.testid = "field-hm-cutin";
  banner.dataset.hmKind = opts.kind;
  banner.setAttribute("role", "status");
  banner.setAttribute("aria-live", "polite");
  banner.style.cssText = [
    "position:absolute",
    "left:0",
    "right:0",
    "top:34%",
    "height:56px",
    "display:flex",
    "align-items:center",
    "justify-content:center",
    "gap:12px",
    "padding:0 18px",
    `background:linear-gradient(90deg, rgba(12,18,28,0.92) 0%, ${accent}ee 22%, ${accent}dd 78%, rgba(12,18,28,0.92) 100%)`,
    "border-top:2px solid #f8fafc",
    "border-bottom:2px solid #0f172a",
    "box-shadow:0 4px 16px rgba(0,0,0,0.45)",
    "color:#ffffff",
    "font-family:var(--font-sans, monospace)",
    "font-weight:800",
    "letter-spacing:0.03em",
    "text-shadow:1px 1px 0 #0f172a, -1px -1px 0 #0f172a",
    "pointer-events:none",
    "z-index:85",
    "transform:translateX(-100%)",
    `transition:transform ${CUT_IN_SLIDE_MS}ms cubic-bezier(0.16, 1, 0.3, 1)`,
  ].join(";");

  if (opts.spriteUrl) {
    const img = document.createElement("img");
    img.src = opts.spriteUrl;
    img.alt = opts.monsterName;
    img.style.cssText = [
      "width:44px",
      "height:44px",
      "object-fit:contain",
      "image-rendering:pixelated",
      "filter:drop-shadow(0 2px 0 rgba(0,0,0,0.55))",
    ].join(";");
    banner.append(img);
  }

  const label = document.createElement("span");
  label.style.cssText = "font-size:15px;line-height:1.1;white-space:nowrap;";
  label.textContent = `${opts.monsterName}의 ${moveName}!`;
  banner.append(label);

  host.append(banner);
  // Force layout before triggering the 180ms slide-in transition.
  void banner.offsetWidth;
  banner.style.transform = "translateX(0%)";

  return new Promise<void>((resolve) => {
    let settled = false;
    const cleanup = (): void => {
      if (settled) return;
      settled = true;
      banner.remove();
      resolve();
    };

    const startExit = (): void => {
      if (settled) return;
      banner.style.transition = `transform ${CUT_IN_OUT_MS}ms ease-in`;
      banner.style.transform = "translateX(100%)";
      if (scene.time?.delayedCall) {
        scene.time.delayedCall(CUT_IN_OUT_MS, cleanup);
      } else {
        setTimeout(cleanup, CUT_IN_OUT_MS);
      }
    };

    if (scene.time?.delayedCall) {
      scene.time.delayedCall(CUT_IN_SLIDE_MS + CUT_IN_HOLD_MS, startExit);
    } else {
      setTimeout(startExit, CUT_IN_SLIDE_MS + CUT_IN_HOLD_MS);
    }
    scene.events?.once?.("shutdown", cleanup);
  });
}

/**
 * Spawn crisp GBA-style pixel particle burst for Cut, Rock Smash, Strength, or Surf.
 */
export function spawnFieldHmParticles(
  scene: PlaySceneContext,
  kind: FieldObstacleKind,
  tileX: number,
  tileY: number,
): void {
  if (!scene.add?.rectangle || !scene.tweens?.add) return;
  const tileSize = mapTileSize(scene.map);
  const cx = (tileX + 0.5) * tileSize;
  const cy = (tileY + 0.5) * tileSize;
  const depth = (scene.player?.depth ?? 1000) + 28;

  if (kind === "cut") {
    // Crisp diagonal slash streak across the bush/tree
    const slash = scene.add.rectangle(cx, cy, tileSize * 1.15, 2, 0xf4fff4, 0.95);
    slash.setDepth(depth + 2);
    slash.setAngle(-38);
    scene.tweens.add({
      targets: slash,
      scaleX: 1.35,
      alpha: 0,
      duration: 180,
      ease: "Quad.easeOut",
      onComplete: () => slash.destroy(),
    });
    const colors = [0x1e5c34, 0x3da852, 0x74d862, 0xc8f498] as const;
    const chips = [
      { ox: -4, oy: -4, dx: -11, dy: -9 },
      { ox: 4, oy: -3, dx: 10, dy: -8 },
      { ox: -3, oy: 2, dx: -9, dy: 6 },
      { ox: 3, oy: 3, dx: 11, dy: 5 },
      { ox: 0, oy: -5, dx: -3, dy: -12 },
      { ox: 2, oy: -2, dx: 7, dy: -11 },
      { ox: -5, oy: 0, dx: -12, dy: -2 },
      { ox: 5, oy: 1, dx: 12, dy: 1 },
    ];
    for (let i = 0; i < chips.length; i += 1) {
      const c = chips[i]!;
      const rect = scene.add.rectangle(cx + c.ox, cy + c.oy, 3, 2, colors[i % colors.length]!, 1);
      rect.setDepth(depth);
      scene.tweens.add({
        targets: rect,
        x: cx + c.ox + c.dx,
        y: cy + c.oy + c.dy,
        alpha: 0,
        duration: 280,
        ease: "Quad.easeOut",
        onComplete: () => rect.destroy(),
      });
    }
    return;
  }

  if (kind === "rockSmash") {
    const colors = [0x6e5442, 0x9b795c, 0xc4a482, 0x4b3b30] as const;
    const chunks = [
      { ox: -3, oy: -3, dx: -12, dy: -11, w: 4, h: 3 },
      { ox: 3, oy: -3, dx: 12, dy: -10, w: 4, h: 3 },
      { ox: -4, oy: 1, dx: -13, dy: 4, w: 3, h: 3 },
      { ox: 4, oy: 1, dx: 13, dy: 5, w: 3, h: 3 },
      { ox: 0, oy: -4, dx: -2, dy: -14, w: 3, h: 3 },
      { ox: 1, oy: -2, dx: 5, dy: -13, w: 3, h: 2 },
      { ox: -2, oy: 3, dx: -7, dy: 8, w: 2, h: 2 },
      { ox: 2, oy: 3, dx: 8, dy: 7, w: 2, h: 2 },
      { ox: -5, oy: -1, dx: -9, dy: -5, w: 2, h: 2 },
      { ox: 5, oy: -1, dx: 9, dy: -4, w: 2, h: 2 },
    ];
    for (let i = 0; i < chunks.length; i += 1) {
      const ch = chunks[i]!;
      const rect = scene.add.rectangle(cx + ch.ox, cy + ch.oy, ch.w, ch.h, colors[i % colors.length]!, 1);
      rect.setDepth(depth);
      scene.tweens.add({
        targets: rect,
        x: cx + ch.ox + ch.dx,
        y: cy + ch.oy + ch.dy,
        alpha: 0,
        duration: 320,
        ease: "Cubic.easeOut",
        onComplete: () => rect.destroy(),
      });
    }
    return;
  }

  if (kind === "strength") {
    const dustColors = [0xd8c9a8, 0xb8a382, 0xefe6cf] as const;
    const puffs = [
      { ox: -6, oy: 4, dx: -6, dy: -2 },
      { ox: 6, oy: 4, dx: 6, dy: -2 },
      { ox: -3, oy: 5, dx: -4, dy: -5 },
      { ox: 3, oy: 5, dx: 4, dy: -5 },
      { ox: 0, oy: 6, dx: 0, dy: 3 },
      { ox: 0, oy: 3, dx: 0, dy: -4 },
    ];
    for (let i = 0; i < puffs.length; i += 1) {
      const p = puffs[i]!;
      const rect = scene.add.rectangle(cx + p.ox, cy + p.oy, 3, 3, dustColors[i % dustColors.length]!, 0.9);
      rect.setDepth(depth);
      scene.tweens.add({
        targets: rect,
        x: cx + p.ox + p.dx,
        y: cy + p.oy + p.dy,
        alpha: 0,
        duration: 240,
        ease: "Quad.easeOut",
        onComplete: () => rect.destroy(),
      });
    }
    return;
  }

  // surf water splash
  const waterColors = [0x48b8f0, 0x8ce0ff, 0xecfbff, 0x2a88cc] as const;
  const drops = [
    { ox: -5, oy: 1, dx: -10, dy: -9 },
    { ox: 5, oy: 1, dx: 10, dy: -9 },
    { ox: -3, oy: -1, dx: -6, dy: -12 },
    { ox: 3, oy: -1, dx: 6, dy: -12 },
    { ox: 0, oy: -2, dx: 0, dy: -13 },
    { ox: -6, oy: 3, dx: -11, dy: -3 },
    { ox: 6, oy: 3, dx: 11, dy: -3 },
    { ox: 0, oy: 4, dx: 2, dy: -6 },
  ];
  for (let i = 0; i < drops.length; i += 1) {
    const d = drops[i]!;
    const rect = scene.add.rectangle(cx + d.ox, cy + d.oy, 2, 2, waterColors[i % waterColors.length]!, 0.95);
    rect.setDepth(depth);
    scene.tweens.add({
      targets: rect,
      x: cx + d.ox + d.dx,
      y: cy + d.oy + d.dy,
      alpha: 0,
      duration: 260,
      ease: "Quad.easeOut",
      onComplete: () => rect.destroy(),
    });
  }
}

// ---------------------------------------------------------------------------
// Strength Boulder Pit-Slot Registry & Snap Handler
// ---------------------------------------------------------------------------

const strengthPitRegistry = new Map<string, FieldObstaclePitTarget>();

function pitKey(mapId: string, eventId: string): string {
  return `${mapId}::${eventId}`;
}

/** Programmatically register a Strength boulder pit-slot snap target for a map event. */
export function registerStrengthPitTarget(
  mapId: string,
  eventId: string,
  target: FieldObstaclePitTarget,
): void {
  strengthPitRegistry.set(pitKey(mapId, eventId), target);
}

/** Resolve pit-slot target from either explicit registry or declarative `[hm:strength;pit=x,y;pitsw=id]` event name. */
export function strengthPitTargetForEvent(
  mapId: string,
  event: RuntimeEventView,
): FieldObstaclePitTarget | null {
  const registered = strengthPitRegistry.get(pitKey(mapId, event.event.id));
  if (registered) return registered;
  const meta = parseFieldObstacleMeta(event.event);
  if (meta?.kind === "strength" && meta.pitX !== undefined && meta.pitY !== undefined && meta.pitSwitchId) {
    return { x: meta.pitX, y: meta.pitY, switchId: meta.pitSwitchId };
  }
  return null;
}

/**
 * Gate check before pushing a `[hm:strength]` boulder via `tryStartFurniturePush`.
 * Non-HM pushable furniture returns `true` immediately so horror/puzzle pushes remain untouched.
 */
export function canPushStrengthBoulder(
  scene: PlaySceneContext,
  event: RuntimeEventView,
): boolean {
  const meta = parseFieldObstacleMeta(event.event);
  if (meta?.kind !== "strength") return true;
  const project = store.getCurrent();
  const check = checkPartyFieldSkillCapability(project, scene.session, "strength", {
    requiredSwitchId: meta.requiredSwitchId,
  });
  return check.ok;
}

/**
 * Called right when a furniture/boulder push finishes landing on `(landedX, landedY)`.
 * If the pushed boulder matches a Strength pit-slot target, flips its target switch,
 * spawns heavy dust particles + SFX, and refreshes runtime entities.
 */
export function checkStrengthBoulderPitSnap(
  scene: PlaySceneContext,
  event: RuntimeEventView,
  landedX: number,
  landedY: number,
): boolean {
  const meta = parseFieldObstacleMeta(event.event);
  if (meta?.kind === "strength") {
    spawnFieldHmParticles(scene, "strength", landedX, landedY);
  }
  const pit = strengthPitTargetForEvent(scene.map.id, event);
  if (!pit) return false;
  if (Math.trunc(landedX) !== Math.trunc(pit.x) || Math.trunc(landedY) !== Math.trunc(pit.y)) {
    return false;
  }
  const project = store.getCurrent();
  scene.session.switches[pit.switchId] = true;
  if (pit.selfSwitch) {
    scene.session.selfSwitches[event.event.id] ??= {};
    scene.session.selfSwitches[event.event.id]![pit.selfSwitch] = true;
  }
  playMonsterSfx(project, "hm-rock-smash");
  spawnFieldHmParticles(scene, "rockSmash", landedX, landedY);
  scene.cameras?.main?.shake?.(110, 0.005);
  scene.refreshRuntimeEntities?.();
  return true;
}

// ---------------------------------------------------------------------------
// Surf Runtime State & Water Traversal
// ---------------------------------------------------------------------------

const NON_SURFABLE_WATER_RE = /(?:용암|마그마|폭포|독늪|산성|lava|magma|waterfall|cascade|toxic|acid|poison)/i;

/** Returns true if the player is currently riding Surf over water. */
export function isPlayerSurfing(session: Pick<PlaySession, "switches"> | undefined): boolean {
  return Boolean(session?.switches?.[HM_SURFING_SWITCH_ID]);
}

/** Returns true if `(x, y)` is a surfable water tile (water-tagged, excluding lava/waterfalls/toxic). */
export function isSurfableWaterTile(
  project: Project,
  map: GameMap,
  x: number,
  y: number,
): boolean {
  if (!inBounds(map, x, y)) return false;
  const idx = y * map.width + x;
  const tileset = readTileset(project.tilesets, map.tilesetId);
  const lower = map.lowerTiles[idx] ?? -1;
  const upper = map.upperTiles[idx] ?? -1;
  const lowerMeta = lower >= 0 ? tileset?.tileMeta?.[lower] : undefined;
  const upperMeta = upper >= 0 ? tileset?.tileMeta?.[upper] : undefined;
  const metaText = `${lowerMeta?.label ?? ""} ${(lowerMeta?.tags ?? []).join(" ")} ${upperMeta?.label ?? ""} ${(upperMeta?.tags ?? []).join(" ")}`;
  if (NON_SURFABLE_WATER_RE.test(metaText)) return false;
  // Solid upper prop/bridge cover makes tile non-surfable water
  if (upper >= 0 && tileset && tileset.priority[upper] !== "upper") {
    const upPass = tileset.passability[upper];
    if (upPass && !upPass.up && !upPass.down && !upPass.left && !upPass.right) return false;
  }
  if (isWaterTagged(project, map, x, y)) return true;
  if (lowerMeta?.role === "water" || lowerMeta?.tags?.includes("surf") || lowerMeta?.tags?.includes("water")) {
    return true;
  }
  if (tileset && lower >= 0 && tileCategoriesForTile(tileset, lower).includes("water")) {
    return true;
  }
  return false;
}

/** Toggle Surf state, play `hm-surf` SFX, and emit splash droplets. */
export function setPlayerSurfing(
  scene: PlaySceneContext,
  active: boolean,
  splashTile?: { readonly x: number; readonly y: number },
): void {
  const wasActive = isPlayerSurfing(scene.session);
  scene.session.switches[HM_SURFING_SWITCH_ID] = active;
  const tx = splashTile?.x ?? scene.tileX;
  const ty = splashTile?.y ?? scene.tileY;
  if (active !== wasActive) {
    playMonsterSfx(store.getCurrent(), "hm-surf");
    spawnFieldHmParticles(scene, "surf", tx, ty);
  }
}

/**
 * Check if the player can step onto `(toX, toY)` while Surf is active:
 * allows gliding across surfable water tiles OR stepping onto adjacent passable dry land to dismount.
 */
export function canStepWhileSurfing(
  project: Project,
  map: GameMap,
  session: PlaySession | undefined,
  toX: number,
  toY: number,
): boolean {
  if (!isPlayerSurfing(session)) return false;
  if (!inBounds(map, toX, toY)) return false;
  return isSurfableWaterTile(project, map, toX, toY) || isPassable(project, map, toX, toY);
}

/**
 * Sync Surf state after the player completes a step:
 * - Stepping onto dry passable land automatically dismounts Surf with a splash.
 * - Gliding across water emits light splash droplets.
 */
export function onPlayerStepLandedSurfSync(scene: PlaySceneContext): void {
  if (!isPlayerSurfing(scene.session)) return;
  const project = store.getCurrent();
  if (isSurfableWaterTile(project, scene.map, scene.tileX, scene.tileY)) {
    spawnFieldHmParticles(scene, "surf", scene.tileX, scene.tileY);
    return;
  }
  // Landed back on dry shore -> dismount Surf cleanly.
  setPlayerSurfing(scene, false, { x: scene.tileX, y: scene.tileY });
}

// ---------------------------------------------------------------------------
// Direct Runtime HM Execution & Action Interaction Hook
// ---------------------------------------------------------------------------

export interface ExecuteFieldHmOptions extends FieldObstacleOptions {
  readonly targetX: number;
  readonly targetY: number;
  readonly eventId?: string;
}

/**
 * Execute an HM field skill directly in the active `PlayScene`:
 * checks party capability -> plays 180ms GBA cut-in banner + monster SFX ->
 * spawns pixel particle burst -> updates target switch / self-switch / surf state.
 */
export async function executeFieldHmObstacle(
  scene: PlaySceneContext,
  kind: FieldObstacleKind,
  opts: ExecuteFieldHmOptions,
): Promise<boolean> {
  const project = store.getCurrent();
  const check = checkPartyFieldSkillCapability(project, scene.session, kind, opts);
  if (!check.ok) return false;

  const spec = FIELD_OBSTACLE_DEFAULTS[kind];
  const spriteUrl = check.performerSpriteResourceId
    ? resolveAssetResourceUrl(check.performerSpriteResourceId, { project })
    : null;

  const prevRunning = scene.running;
  scene.running = true;
  try {
    playMonsterSfx(project, spec.sfxCue);
    await showFieldHmCutIn(scene, {
      kind,
      monsterName: check.performerName ?? "파트너",
      moveName: check.moveName,
      spriteUrl,
      accentColor: spec.accentColor,
    });

    spawnFieldHmParticles(scene, kind, opts.targetX, opts.targetY);
    if (kind === "rockSmash" || kind === "strength") {
      scene.cameras?.main?.shake?.(120, 0.006);
    }

    if (kind === "cut" || kind === "rockSmash") {
      if (opts.targetSwitchId) {
        scene.session.switches[opts.targetSwitchId] = true;
      }
      if (opts.eventId) {
        const key: SelfSwitchKey = opts.targetSelfSwitch ?? "A";
        scene.session.selfSwitches[opts.eventId] ??= {};
        scene.session.selfSwitches[opts.eventId]![key] = true;
      }
      scene.refreshRuntimeEntities?.();
    } else if (kind === "surf") {
      setPlayerSurfing(scene, true, { x: opts.targetX, y: opts.targetY });
      if (inBounds(scene.map, opts.targetX, opts.targetY) && isSurfableWaterTile(project, scene.map, opts.targetX, opts.targetY)) {
        scene.tileX = opts.targetX;
        scene.tileY = opts.targetY;
        scene.session.x = opts.targetX;
        scene.session.y = opts.targetY;
        const tileSize = mapTileSize(scene.map);
        scene.player.x = (opts.targetX + 0.5) * tileSize;
        scene.player.y = (opts.targetY + 1) * tileSize;
      }
    }
    scene.syncRuntimeState?.();
    return true;
  } finally {
    scene.running = prevRunning;
  }
}

/**
 * Runtime Action-key hook invoked from `playSceneMovement.ts`:
 * - Pressing Action facing a `[hm:cut]` or `[hm:rockSmash]` event executes the full
 *   GBA cut-in + SFX + particle shatter + switch/self-switch clear if the party is capable.
 * - Pressing Action facing surfable water (when not surfing) checks Surf capability,
 *   plays the GBA cut-in + splash, and mounts Surf onto the water tile.
 */
export function tryInteractFieldHm(
  scene: PlaySceneContext,
  frontX: number,
  frontY: number,
  frontEvent?: RuntimeEventView,
): boolean {
  if (scene.running) return false;
  const project = store.getCurrent();

  if (frontEvent) {
    const meta = parseFieldObstacleMeta(frontEvent.event);
    if (meta && (meta.kind === "cut" || meta.kind === "rockSmash")) {
      const check = checkPartyFieldSkillCapability(project, scene.session, meta.kind, {
        requiredSwitchId: meta.requiredSwitchId,
      });
      if (!check.ok) return false; // Fall through to event's locked dialogue message
      void executeFieldHmObstacle(scene, meta.kind, {
        targetX: frontEvent.x,
        targetY: frontEvent.y,
        eventId: frontEvent.event.id,
        requiredSwitchId: meta.requiredSwitchId,
        targetSwitchId: meta.targetSwitchId,
      });
      return true;
    }
    return false;
  }

  // No front event: check if facing surfable water while on land (monster collection / surf-capable party)
  if (!isPlayerSurfing(scene.session) && isSurfableWaterTile(project, scene.map, frontX, frontY)) {
    const check = checkPartyFieldSkillCapability(project, scene.session, "surf");
    if (!check.ok) return false;
    void executeFieldHmObstacle(scene, "surf", {
      targetX: frontX,
      targetY: frontY,
    });
    return true;
  }

  return false;
}
