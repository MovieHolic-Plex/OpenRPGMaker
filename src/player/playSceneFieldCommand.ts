// player/playSceneFieldCommand.ts
// 현장 커맨드 전투(Field Command Battle) — Phaser PlayScene 라이브 맵 위에서 전환 없이
// 프리셋 ①(정통 합체기) · ②(턴 내 반경 이동) · ③(기둥 엄폐·벽 격돌·수면 감전·용암 반응·폭뢰석 유폭) 및
// 3×3 · 3×9 · 10×10 초대형 다중 포즈 보스전을 구동하는 독립 런타임.

import Phaser from "phaser";
import { findCharsetAsset } from "@/assets/charsetCatalog";
import { charsetFrameIndex, decodeCharsetFrameIndex, type CharsetDirection } from "@/assets/easyrpgRtp";
import type { BattleResult } from "@/battle/runtime";
import {
  buildFieldGrid,
  colossalAimPoint,
  computeReachableMoveTiles,
  computeSkillDisplacements,
  distanceToUnitBody,
  evaluateFieldSkillTargets,
  evaluateHitColossalParts,
  evaluatePositionalAdvantage,
  findFlankTileForLineOfSight,
  raycastWallBlock,
  type ColossalPartSpec,
  type FacingCardinal,
  type FieldGrid,
  type SpatialPoint,
  type SpatialUnit,
} from "@/battle/fieldCommandPhysics";
import { resolveActorAppearance } from "@/project/characterAppearances";
import { mapCharacterSizeFactor } from "@/project/characterScale";
import { normalizeCharacterFootprint } from "@/project/footprint";
import {
  FIELD_COMMAND_PRESETS,
  FIELD_COMMAND_PRESET_LABELS,
  defaultFieldBossParts,
  inferOrdinaryMonsterBossProfile,
  resolveFieldCommandConfig,
  resolveFieldSkillProfile,
  type ResolvedFieldCommandConfig,
} from "@/project/fieldCommandCombat";
import { store } from "@/project/store";
import { mapTileSize } from "@/project/tileGeometry";
import type {
  ActorRecord,
  EnemyRecord,
  FieldBossBreakEffect,
  FieldSkillElement,
  FieldSkillProfile,
  ItemRecord,
  Project,
  SkillRecord,
} from "@/project/types";
import { battleStepCanLose } from "@/player/battleDuel";
import { characterDepth, characterSpriteY } from "@/player/characterDepth";
import {
  ensureOrdinaryBattleTexturesLoaded,
  isOrdinaryRangedEnemy,
  resolveEnemyFieldCharsetBinding,
  synthesizeOrdinaryActorSkills,
  synthesizeOrdinaryComboSkills,
  type EnemyFieldCharsetBinding,
} from "@/player/fieldCommand/fieldCommandOrdinaryKit";
import {
  computeFieldActorStats,
  consumeFieldBattleItem,
  createFieldVictoryCard,
  listUsableFieldBattleItems,
  settleFieldCommandBattle,
  startFieldBattleAudio,
  type UsableFieldItemEntry,
} from "@/player/fieldCommand/fieldCommandSettlement";
import { dialogueHost } from "@/player/playSceneDom";
import { syncFollowerSprites } from "@/player/playSceneFollowers";
import { directionForKey, isCancelKey, isConfirmKey, keyboardEventKey } from "@/player/keyBindings";
import { playBattleSample, preloadBattleSamples } from "@/player/battleSeSamples";
import type { PlaySceneContext } from "@/player/playSceneTypes";
import { getSessionPluginHost } from "@/player/plugins/pluginHost";
import type { StepResult } from "@/player/interpreter";
import { el } from "@/util/dom";

interface CharsetVisualBinding {
  readonly textureKey: string;
  readonly characterIndex: number;
}

interface PartyCombatant {
  readonly id: string;
  readonly record: ActorRecord;
  name: string;
  x: number;
  y: number;
  hp: number;
  maxHp: number;
  mp: number;
  maxMp: number;
  atk: number;
  mag: number;
  def: number;
  agi: number;
  atb: number;
  movedThisTurn: boolean;
  defending: boolean;
  stateIds: string[];
  sprite: Phaser.GameObjects.Sprite;
  charset?: CharsetVisualBinding;
}

type ColossalPoseKey = "idle_a" | "idle_b" | "charge" | "attack" | "hit" | "groggy";

interface ColossalPartRuntime extends ColossalPartSpec {
  hp: number;
  maxHp: number;
  broken: boolean;
  readonly isCore?: boolean;
  readonly breakEffect: FieldBossBreakEffect;
}

interface ChargeLockSlot {
  readonly element: FieldSkillElement;
  broken: boolean;
}

interface EnemyCombatant {
  readonly id: string;
  readonly record: EnemyRecord;
  name: string;
  x: number;
  y: number;
  widthTiles: number;
  heightTiles: number;
  hp: number;
  maxHp: number;
  atk: number;
  def: number;
  agi: number;
  atb: number;
  turnCount: number;
  roamCooldownMs: number;
  groggyTurns: number;
  facing: FacingCardinal;
  intentTargetId?: string;
  breathNarrowed?: boolean;
  /** 마사&무네·니즈벨식 반격 태세: 활성 중 물리 공격 피격 시 즉시 반격하며, 지정 속성(또는 합체기) 피격 시 파훼·경직된다. */
  counterStanceElement?: FieldSkillElement;
  parts: ColossalPartRuntime[];
  charging?: {
    readonly title: string;
    readonly kind: "cone" | "slam";
    readonly targetPoint: SpatialPoint;
    readonly powerMultiplier: number;
    readonly locks: ChargeLockSlot[];
  };
  sprite: Phaser.GameObjects.Sprite;
  tempSprite: boolean;
  charset?: CharsetVisualBinding;
  fieldCharset?: EnemyFieldCharsetBinding;
  baseTint?: number;
  colossalFrames?: Readonly<Record<ColossalPoseKey, string>>;
  currentPose: ColossalPoseKey;
}

interface FieldManaOrb {
  id: string;
  x: number;
  y: number;
  mpAmount: number;
  pulsePhase: number;
}

interface MagmaCrystalHazard {
  id: string;
  x: number;
  y: number;
  exploded: boolean;
  pulsePhase: number;
}

interface TimingRingPrompt {
  readonly mode: "offense" | "parry";
  readonly targetX: number;
  readonly targetY: number;
  readonly startedAt: number;
  readonly durationMs: number;
  resolved?: "perfect" | "miss";
  onTrigger?: () => void;
}

interface FloatingPopup {
  x: number;
  y: number;
  text: string;
  color: string;
  ageMs: number;
  durationMs: number;
}

interface SlashTrailFx {
  x0: number;
  y0: number;
  x1: number;
  y1: number;
  color: string;
  ageMs: number;
  durationMs: number;
}

interface ShockRingFx {
  x: number;
  y: number;
  maxRadiusTiles: number;
  color: string;
  ageMs: number;
  durationMs: number;
}

type UiPhase =
  | { kind: "waiting" }
  | { kind: "rootCommand"; actorIdx: number; cursor: number }
  | { kind: "skillMenu"; actorIdx: number; skills: readonly SkillRecord[]; cursor: number; isCombo: boolean }
  | { kind: "itemMenu"; actorIdx: number; items: readonly UsableFieldItemEntry[]; cursor: number }
  | { kind: "moveSelect"; actorIdx: number; tiles: readonly SpatialPoint[]; cursorTile: SpatialPoint }
  | { kind: "targetSelect"; actorIdx: number; skill: SkillRecord; profile: FieldSkillProfile; targetIdx: number }
  | { kind: "busy" }
  | { kind: "finished"; result: BattleResult };

const POSE_INDICES: Readonly<Record<ColossalPoseKey, number>> = {
  idle_a: 0,
  idle_b: 1,
  charge: 2,
  attack: 3,
  hit: 4,
  groggy: 5,
};

const WALK_PATTERNS = [0, 1, 2, 1] as const;

function footprintCenterPixelX(anchorX: number, widthTiles: number, tileSize: number): number {
  const left = anchorX - Math.floor((Math.max(1, widthTiles) - 1) / 2);
  return (left + Math.max(1, widthTiles) * 0.5) * tileSize;
}

function cardinalDirectionBetween(fromX: number, fromY: number, toX: number, toY: number, fallback: CharsetDirection): CharsetDirection {
  const dx = toX - fromX;
  const dy = toY - fromY;
  if (Math.abs(dx) < 0.01 && Math.abs(dy) < 0.01) return fallback;
  if (Math.abs(dx) > Math.abs(dy)) return dx >= 0 ? "right" : "left";
  return dy >= 0 ? "down" : "up";
}

function resolveActorCharsetBinding(project: Project, actor: ActorRecord, fallbackTex: string): CharsetVisualBinding | undefined {
  const phaserTex = store.getCurrent();
  void phaserTex;
  const effective = resolveActorAppearance(project, actor);
  const rid = effective.characterResourceId ?? actor.characterResourceId;
  const characterIndex = effective.characterIndex ?? actor.characterIndex ?? 0;
  if (rid && project.assets.uploaded[rid]?.kind === "charset") {
    return { textureKey: rid, characterIndex };
  }
  const bundled = rid ? findCharsetAsset(rid) : undefined;
  if (bundled) {
    return { textureKey: bundled.textureKey, characterIndex };
  }
  if (fallbackTex) {
    return { textureKey: fallbackTex, characterIndex: 0 };
  }
  return undefined;
}

function applyCharsetStandingFrame(
  sprite: Phaser.GameObjects.Sprite,
  binding: CharsetVisualBinding | undefined,
  direction: CharsetDirection,
  pattern: 0 | 1 | 2 = 1,
): void {
  if (!binding || !sprite.active) return;
  const frameIdx = charsetFrameIndex({ characterIndex: binding.characterIndex, direction, pattern });
  // 파생 필드 걷기 칩(`fieldFoeSprite`, 12프레임)은 frameTotal 이 13이지만 인덱스 0~38을 정식 프레임 키로 보유한다.
  if (sprite.texture.has(String(frameIdx)) || sprite.texture.frameTotal > frameIdx) {
    sprite.setFrame(frameIdx);
  }
}

async function animateUnitMove(
  scene: PlaySceneContext,
  sprite: Phaser.GameObjects.Sprite,
  binding: CharsetVisualBinding | undefined,
  toPxX: number,
  toPxY: number,
  durationMs: number,
  finalDirection: CharsetDirection,
): Promise<void> {
  if (!sprite.active) return;
  const moveDir = cardinalDirectionBetween(sprite.x, sprite.y, toPxX, toPxY, finalDirection);
  let stepIdx = 0;
  const stepTimer = binding
    ? window.setInterval(() => {
        if (!sprite.active) return;
        const pat = WALK_PATTERNS[stepIdx % WALK_PATTERNS.length]!;
        stepIdx += 1;
        applyCharsetStandingFrame(sprite, binding, moveDir, pat);
      }, 52)
    : undefined;
  if (binding) applyCharsetStandingFrame(sprite, binding, moveDir, 0);

  await new Promise<void>((res) => {
    scene.tweens.add({
      targets: sprite,
      x: toPxX,
      y: toPxY,
      duration: durationMs,
      ease: "Sine.easeInOut",
      onComplete: () => res(),
    });
  });

  if (stepTimer !== undefined) window.clearInterval(stepTimer);
  applyCharsetStandingFrame(sprite, binding, finalDirection, 1);
}

function setupColossalPoseFrames(
  sprite: Phaser.GameObjects.Sprite,
  wTiles: number,
  hTiles: number,
  tileSize: number,
): Readonly<Record<ColossalPoseKey, string>> | undefined {
  const tex = sprite.texture;
  const src = tex?.source?.[0];
  const srcFrameW = wTiles * 16;
  const srcFrameH = hTiles * 16;
  if (!tex || !src || src.width < srcFrameW * 5 || src.height < srcFrameH) return undefined;
  const map: Record<string, string> = {};
  (Object.keys(POSE_INDICES) as ColossalPoseKey[]).forEach((pose) => {
    const idx = POSE_INDICES[pose];
    if ((idx + 1) * srcFrameW <= src.width) {
      const fname = `__fc_${srcFrameW}x${srcFrameH}_${pose}`;
      if (!tex.has(fname)) tex.add(fname, 0, idx * srcFrameW, 0, srcFrameW, srcFrameH);
      map[pose] = fname;
    }
  });
  if (!map.idle_a) return undefined;
  sprite.setFrame(map.idle_a);
  sprite.setOrigin(0.5, 1);
  sprite.setDisplaySize(wTiles * tileSize, hTiles * tileSize);
  return map as Readonly<Record<ColossalPoseKey, string>>;
}

function restoreEnemySpriteTint(foe: EnemyCombatant): void {
  if (!foe.sprite.active) return;
  if (foe.groggyTurns > 0 || foe.currentPose === "groggy") {
    foe.sprite.setTint(0x93c5fd);
  } else if (foe.charging || foe.currentPose === "charge") {
    foe.sprite.setTint(0xfef08a);
  } else if (foe.counterStanceElement) {
    foe.sprite.setTint(0xfdba74);
  } else if (foe.baseTint !== undefined) {
    foe.sprite.setTint(foe.baseTint);
  } else {
    foe.sprite.clearTint();
  }
}

function setEnemyPose(foe: EnemyCombatant, pose: ColossalPoseKey): void {
  foe.currentPose = pose;
  if (!foe.sprite.active) return;
  const f = foe.colossalFrames?.[pose] ?? foe.colossalFrames?.idle_a;
  if (f) {
    foe.sprite.setFrame(f);
    restoreEnemySpriteTint(foe);
    return;
  }
  if (foe.charset) {
    const dir: CharsetDirection = pose === "groggy" ? "down" : foe.facing;
    const pat: 0 | 1 | 2 =
      pose === "idle_a"
        ? 1
        : pose === "idle_b"
          ? (foe.atb >= 60 || foe.counterStanceElement ? 2 : 0)
          : pose === "charge" || pose === "hit"
            ? 2
            : 0;
    applyCharsetStandingFrame(foe.sprite, foe.charset, dir, pat);
    restoreEnemySpriteTint(foe);
  }
}

function actorStats(project: Project, session: PlaySceneContext["session"], actor: ActorRecord) {
  return computeFieldActorStats(project, session, actor);
}

function basicAttackSkill(actor: Pick<PartyCombatant, "atk" | "mag">, learnedSkills: readonly SkillRecord[]): SkillRecord {
  const isArcaneRanged = actor.mag > actor.atk + 6;
  const hasLongRangeKit = !isArcaneRanged && learnedSkills.length > 0 && learnedSkills.every((sk) => {
    const fs = sk.fieldSkill;
    return Boolean(fs && (fs.rangeTiles ?? 0) >= 8 && fs.moveUser !== "leapAdjacent" && fs.moveUser !== "dashThrough");
  });
  const isRanged = isArcaneRanged || hasLongRangeKit;
  return {
    id: "__fc_basic_attack",
    name: isArcaneRanged ? "원거리 마탄" : hasLongRangeKit ? "견제 사격" : "근접 베기",
    description: isArcaneRanged
      ? "진형을 유지한 채 원거리 마력탄을 쏘아 타격하고 MP 기력을 +5 수급합니다."
      : hasLongRangeKit
        ? "진형을 유지한 채 원거리 사격으로 타격하고 MP 기력을 +5 수급합니다."
        : "적 코앞으로 돌격해 무기로 베고 MP 기력을 +5 수급합니다.",
    type: "normal",
    scope: "enemy",
    mpCost: { flat: 0, percentMax: 0 },
    power: 20,
    hitRate: 100,
    successRate: 100,
    variance: 10,
    effect: { kind: "damage", statistic: isArcaneRanged ? "mind" : "attack", affects: "hp" },
    stateEffects: [],
    fieldSkill: {
      shape: "single",
      rangeTiles: isRanged ? 8.5 : 4.8,
      radiusTiles: 1.0,
      moveUser: isRanged ? "none" : "leapAdjacent",
      lineOfSight: "wallBlocks",
      element: isArcaneRanged ? "arcane" : "physical",
    },
  };
}

export async function playFieldCommandBattle(
  scene: PlaySceneContext,
  step: Extract<StepResult, { kind: "battleProcessing" }>,
  isCurrent: () => boolean = () => true,
): Promise<BattleResult | null> {
  const project = store.getCurrent();
  const troop = project.database.troops.find((t) => t.id === step.troopId);
  const members = troop?.members ?? [];
  const host = dialogueHost(scene);
  if (!troop || members.length === 0 || !host) return null;

  preloadBattleSamples([
    "easyrpg-sound-sword1",
    "easyrpg-sound-fire1",
    "easyrpg-sound-thunder2",
    "easyrpg-sound-ice1",
    "easyrpg-sound-blow3",
    "easyrpg-sound-wall1",
    "easyrpg-sound-wind8",
    "easyrpg-sound-flash1",
  ]);

  const partyIds = scene.session.partyActorIds.length > 0
    ? scene.session.partyActorIds.slice(0, 3)
    : project.system.startActorIds.slice(0, 3);
  const actorCharsetIds = partyIds
    .map((aid) => project.database.actors.find((a) => a.id === aid))
    .filter((a): a is ActorRecord => Boolean(a))
    .map((a) => resolveActorAppearance(project, a).characterResourceId ?? a.characterResourceId)
    .filter((id): id is string => Boolean(id));

  const enemyRecords = members
    .map((m) => project.database.enemies.find((e) => e.id === m.enemyId))
    .filter((e): e is EnemyRecord => Boolean(e));
  const enemyWalkCharsetIds = enemyRecords
    .map((e) => e.walkChip?.characterResourceId)
    .filter((id): id is string => Boolean(id));

  await ensureOrdinaryBattleTexturesLoaded(
    scene,
    project,
    [
      ...actorCharsetIds,
      ...enemyWalkCharsetIds,
      "oprn-charset-heroes1",
      "oprn-charset-undead2",
      "easyrpg-charset-monster1",
      "easyrpg-charset-actor1",
    ],
    enemyRecords,
  );
  if (!isCurrent()) return null;

  const canLose = battleStepCanLose(project, step);
  const canEscape = step.canEscape !== false && scene.session.m2Runtime?.access?.escape !== false;
  const savedAudio = startFieldBattleAudio(project, scene.session);
  getSessionPluginHost(scene.session)?.dispatchHook("onBattleStart", { troopId: step.troopId }, 100);

  const tileSize = mapTileSize(scene.map);
  const characterSpriteDepth = (ty: number): number => characterDepth("same", characterSpriteY(ty, tileSize));
  const grid: FieldGrid = buildFieldGrid(project, scene.map);
  let config: ResolvedFieldCommandConfig = resolveFieldCommandConfig(project, scene.map, scene.session.variables);

  const session = scene.session;
  const savedPlayerPos = { x: scene.player.x, y: scene.player.y, tileX: scene.tileX, tileY: scene.tileY };
  const prevSceneRunning = scene.running;
  scene.running = true;
  scene.setInputEnabled(false);

  // Hide overworld player, follower sprites, and uninvolved field event sprites during combat
  // (enforced every frame in `suppressOverworldDuplicates` because PlayScene.update resets player.visible!)
  const followerEntries = [...scene.followerSprites.values()];
  const wasPlayerVisible = scene.player.visible;
  const ownerEvent = step.ownerEventId ? scene.map.events.find((e) => e.id === step.ownerEventId) : undefined;
  const ownerSprite = step.ownerEventId ? scene.eventSprites.get(step.ownerEventId) : undefined;
  const hiddenBgEventSprites: Array<{ sp: Phaser.GameObjects.Sprite; vis: boolean; alpha: number }> = [];
  for (const [, esp] of scene.eventSprites) {
    if (esp && esp !== ownerSprite && esp.visible) {
      hiddenBgEventSprites.push({ sp: esp, vis: esp.visible, alpha: esp.alpha });
    }
  }
  const suppressOverworldDuplicates = (): void => {
    scene.player.setVisible(false);
    scene.player.setAlpha(0);
    for (const fsp of scene.followerSprites.values()) {
      fsp.setVisible(false);
      fsp.setAlpha(0);
    }
    for (const item of hiddenBgEventSprites) {
      if (item.sp.active) {
        item.sp.setVisible(false);
        item.sp.setAlpha(0);
      }
    }
  };
  suppressOverworldDuplicates();

  const baseHeroScaleX = scene.player.scaleX || 1;
  const baseHeroScaleY = scene.player.scaleY || 1;

  // ── 1. Spawn Dedicated Battle Party Sprites with Authentic Charsets & Smooth Fan-Out Walk! ──
  const party: PartyCombatant[] = [];
  const occupiedInit: SpatialPoint[] = [];

  const baseEnemyTileX = ownerEvent?.x ?? scene.tileX;
  const baseEnemyTileY = ownerEvent?.y ?? Math.max(2, scene.tileY - 4);

  // Ensure party fans out cleanly 3~4 tiles below/away from enemy so melee & AoEs have room to breathe!
  const partyAnchorY = Math.min(scene.map.height - 2, Math.max(scene.tileY, baseEnemyTileY + 3));
  const partyAnchorX = scene.tileX;

  partyIds.forEach((actorId, idx) => {
    const record = project.database.actors.find((a) => a.id === actorId) ?? project.database.actors[0];
    if (!record) return;
    const stats = actorStats(project, session, record);

    const candidateOffsets: Array<readonly [number, number]> = idx === 0
      ? [[0, 0], [0, 1], [-1, 0], [1, 0], [0, 2]]
      : idx === 1
        ? [[-2, 1], [-2, 0], [-1, 1], [-3, 1], [0, 1]]
        : [[2, 1], [2, 0], [1, 1], [3, 1], [0, 2]];

    let tx = partyAnchorX;
    let ty = partyAnchorY;
    const open = candidateOffsets.find(([dx, dy]) =>
      grid.canStand(partyAnchorX + dx, partyAnchorY + dy)
      && !occupiedInit.some((p) => p.x === partyAnchorX + dx && p.y === partyAnchorY + dy));
    if (open) {
      tx = partyAnchorX + open[0];
      ty = partyAnchorY + open[1];
    }
    occupiedInit.push({ x: tx, y: ty });

    const binding = resolveActorCharsetBinding(project, record, scene.player.texture.key);
    const texKey = binding && (scene as unknown as Phaser.Scene).textures.exists(binding.textureKey)
      ? binding.textureKey
      : scene.player.texture.key;
    const validBinding = binding && texKey === binding.textureKey ? binding : { textureKey: texKey, characterIndex: 0 };

    const startFromSprite = idx === 0 ? scene.player : followerEntries[idx - 1];
    const startPxX = startFromSprite ? startFromSprite.x : (scene.tileX + 0.5) * tileSize;
    const startPxY = startFromSprite ? startFromSprite.y : (scene.tileY + 1) * tileSize;

    const initFrame = charsetFrameIndex({ characterIndex: validBinding.characterIndex, direction: "up", pattern: 1 });
    const sp = scene.add.sprite(startPxX, startPxY, texKey, initFrame);
    sp.setOrigin(0.5, 1);
    sp.setScale(baseHeroScaleX, baseHeroScaleY);
    sp.setDepth(characterSpriteDepth(ty));

    const destPxX = (tx + 0.5) * tileSize;
    const destPxY = (ty + 1) * tileSize;
    void animateUnitMove(scene, sp, validBinding, destPxX, destPxY, 270, "up");

    party.push({
      id: record.id,
      record,
      name: session.actorNames?.[record.id] ?? record.name,
      x: tx,
      y: ty,
      ...stats,
      // Interleaved Initiative: Hero 1 acts at ~0.3s, then Enemy 1 immediately strikes back!
      atb: idx === 0 ? 88 : idx === 1 ? 60 : 42,
      movedThisTurn: false,
      defending: false,
      sprite: sp,
      charset: validBinding,
    });
  });

  // ── 2. Spawn / Bind Enemy Combatants (Colossal Multi-Pose Bosses + Authentic Undead2 Guard Sprites!) ──
  const ownerFp = normalizeCharacterFootprint(ownerEvent?.pages?.[0]?.footprint);
  const phaserTextures = (scene as unknown as Phaser.Scene).textures;
  const undead2Tex = phaserTextures.exists("tex_oprn_charset_undead2")
    ? "tex_oprn_charset_undead2"
    : phaserTextures.exists("tex_easyrpg_charset_monster1")
      ? "tex_easyrpg_charset_monster1"
      : scene.player.texture.key;

  const enemies: EnemyCombatant[] = [];
  members.forEach((member, mIdx) => {
    const record = project.database.enemies.find((e) => e.id === member.enemyId);
    if (!record) return;
    let ex = baseEnemyTileX;
    let ey = baseEnemyTileY;
    if (mIdx > 0) {
      const side = mIdx % 2 === 1 ? -1 : 1;
      const spread = Math.max(3, Math.ceil((ownerFp.width ?? 1) * 0.5) + 2);
      // Place flanking guards along the SAME row (`dy = 0`, e.g. inside the water trench!) first before stepping forward!
      const candidates = [
        [side * spread, 0],
        [side * (spread - 1), 0],
        [side * spread, 1],
        [side * (spread - 1), 1],
        [side * 2, 0],
        [0, -1],
      ] as const;
      for (const [dx, dy] of candidates) {
        if (
          grid.canStand(baseEnemyTileX + dx, baseEnemyTileY + dy)
          && !occupiedInit.some((p) => p.x === baseEnemyTileX + dx && p.y === baseEnemyTileY + dy)
          && !enemies.some((e) => e.x === baseEnemyTileX + dx && e.y === baseEnemyTileY + dy)
        ) {
          ex = baseEnemyTileX + dx;
          ey = baseEnemyTileY + dy;
          break;
        }
      }
    }

    const isOwner = mIdx === 0 && Boolean(ownerSprite);
    const enemyMaxHp = record.stats?.maxHp ?? 260;
    const isBossCtx = members.length === 1 || mIdx === 0;
    const bossProfile = inferOrdinaryMonsterBossProfile(record, isBossCtx);
    const mapCharFactor = mapCharacterSizeFactor(scene.map);

    const ownerTexKey = ownerSprite?.texture?.key ?? "";
    const ownerIsMonsterFieldCharset = Boolean(
      isOwner
      && ownerSprite
      && (
        /^tex_easyrpg_charset_(?:monster\d+|animal)$/.test(ownerTexKey)
        || /^tex_oprn_(?:boss_)?charset_/.test(ownerTexKey)
        || ownerTexKey.startsWith("__oprn_field_foe:")
        || project.assets.uploaded[ownerTexKey]?.kind === "charset"
      ),
    );
    const ownerCharsetHint = ownerIsMonsterFieldCharset && ownerSprite
      ? {
          textureKey: ownerTexKey,
          characterIndex: ownerTexKey.startsWith("__oprn_field_foe:")
            ? 0
            : decodeCharsetFrameIndex(Number(ownerSprite.frame?.name) || 0).characterIndex,
        }
      : undefined;

    const rawOwnerColossalW = bossProfile?.widthTiles ?? (isOwner ? ownerFp.width : 1);
    const rawOwnerColossalH = bossProfile?.heightTiles ?? (isOwner ? ownerFp.height : 1);
    const tryOwnerColossal =
      isOwner
      && Boolean(ownerSprite)
      && !ownerIsMonsterFieldCharset
      && rawOwnerColossalW >= 3
      && rawOwnerColossalH >= 6;

    let sp: Phaser.GameObjects.Sprite | undefined;
    let tempSprite = false;
    let enemyCharset: CharsetVisualBinding | undefined;
    let activeFieldCharset: EnemyFieldCharsetBinding | undefined;
    let colossalFrames: Readonly<Record<ColossalPoseKey, string>> | undefined;
    let wTiles = bossProfile?.widthTiles ?? 1;
    let hTiles = bossProfile?.heightTiles ?? 1;

    if (tryOwnerColossal && ownerSprite) {
      wTiles = rawOwnerColossalW;
      hTiles = rawOwnerColossalH;
      colossalFrames = setupColossalPoseFrames(ownerSprite, wTiles, hTiles, tileSize);
      if (colossalFrames) {
        sp = ownerSprite;
        sp.setVisible(true);
        sp.setAlpha(1);
      }
    }

    if (!sp) {
      if (isOwner && ownerSprite) {
        hiddenBgEventSprites.push({ sp: ownerSprite, vis: ownerSprite.visible, alpha: ownerSprite.alpha });
        ownerSprite.setVisible(false);
        ownerSprite.setAlpha(0);
      }
      const fieldBinding = resolveEnemyFieldCharsetBinding(scene, project, record, {
        isBossContext: Boolean(bossProfile) || isBossCtx,
        ...(ownerCharsetHint ? { ownerCharset: ownerCharsetHint } : {}),
        fallbackUndeadTex: undead2Tex,
        memberIndex: mIdx,
      });
      activeFieldCharset = fieldBinding;
      enemyCharset = { textureKey: fieldBinding.textureKey, characterIndex: fieldBinding.characterIndex };
      if (fieldBinding.giantTileScale) {
        wTiles = Math.max(3, wTiles);
        hTiles = Math.max(3, hTiles);
      }
      const initFrame = charsetFrameIndex({ characterIndex: fieldBinding.characterIndex, direction: "down", pattern: 1 });
      sp = scene.add.sprite(footprintCenterPixelX(ex, wTiles, tileSize), (ey + 1) * tileSize, fieldBinding.textureKey, initFrame);
      sp.setOrigin(0.5, 1);
      if (fieldBinding.giantTileScale) {
        const gs = (tileSize / 16) * mapCharFactor;
        sp.setScale(gs, gs);
      } else if (fieldBinding.tier === "derived-field") {
        sp.setScale(baseHeroScaleX, baseHeroScaleY);
      } else {
        const bossMult = bossProfile && wTiles >= 2 ? 2 : 1;
        sp.setScale(baseHeroScaleX * bossMult, baseHeroScaleY * bossMult);
      }
      if (fieldBinding.baseTint !== undefined) {
        sp.setTint(fieldBinding.baseTint);
      }
      sp.setData("fcFieldCharset", fieldBinding);
      tempSprite = true;
    }

    sp.x = footprintCenterPixelX(ex, wTiles, tileSize);
    sp.y = (ey + 1) * tileSize;
    sp.setDepth(characterSpriteDepth(ey));

    const partSpecs = bossProfile?.parts ?? defaultFieldBossParts(wTiles, hTiles);
    const parts: ColossalPartRuntime[] = partSpecs.map((spec) => {
      const partMaxHp = spec.isCore ? 99999 : Math.max(40, Math.round(enemyMaxHp * ((spec.hpPercent ?? 22) / 100)));
      return {
        partId: spec.partId,
        label: spec.label,
        offsetX: spec.offsetX,
        offsetY: spec.offsetY,
        hp: partMaxHp,
        maxHp: partMaxHp,
        broken: false,
        ...(spec.isCore ? { isCore: true } : {}),
        breakEffect: spec.breakEffect,
      };
    });

    enemies.push({
      id: `foe_${mIdx}_${record.id}`,
      record,
      name: members.length > 1 && mIdx > 0 ? `${record.name} ${String.fromCharCode(65 + mIdx - 1)}` : record.name,
      x: ex,
      y: ey,
      widthTiles: wTiles,
      heightTiles: hTiles,
      hp: enemyMaxHp,
      maxHp: enemyMaxHp,
      atk: record.stats?.attack ?? 82,
      def: record.stats?.defense ?? 20,
      agi: Math.max(20, record.stats?.agility ?? 30),
      // Interleaved Enemy ATB: Enemy #1 starts at 84% so it counterattacks right after Hero #1's opening turn!
      atb: mIdx === 0 ? 84 : mIdx === 1 ? 62 : 46,
      turnCount: 0,
      roamCooldownMs: 1700 + mIdx * 650,
      groggyTurns: 0,
      facing: "down",
      parts,
      sprite: sp,
      tempSprite,
      charset: enemyCharset,
      ...(activeFieldCharset ? { fieldCharset: activeFieldCharset } : {}),
      ...(activeFieldCharset?.baseTint !== undefined ? { baseTint: activeFieldCharset.baseTint } : {}),
      colossalFrames,
      currentPose: "idle_a",
    });
  });

  // Smooth camera framing (`stopFollow` + dynamic zoom-out on colossal 3×9 / 10×10 bosses so crown/horns never clip!)
  const cam = scene.cameras?.main;
  const savedCameraZoom = cam?.zoom ?? 1;
  const maxBossHeight = Math.max(...enemies.map((e) => e.heightTiles), 1);
  if (cam) {
    cam.stopFollow();
    if (maxBossHeight >= 6) {
      const targetZoom = savedCameraZoom * (maxBossHeight >= 9 ? 0.80 : 0.88);
      cam.zoomTo(targetZoom, 320, "Sine.easeOut", true);
    }
    const bossTopTile = enemies[0]!.y - maxBossHeight - (maxBossHeight >= 6 ? 1.4 : 0.2);
    const partyBottomTile = Math.max(...party.map((p) => p.y)) + 1.6;
    const midY = ((bossTopTile + partyBottomTile) * 0.5) * tileSize;
    const midX = ((enemies[0]!.x + partyAnchorX) * 0.5 + 0.5) * tileSize;
    cam.pan(midX, midY, 320, "Sine.easeOut", true);
  }
  playBattleSample("easyrpg-sound-flash1", 0.25);

  // ── 3. Mount 1:1 Viewport Tactical Canvas + Non-Intrusive Tactical HUD ──
  const viewportHost = host.closest<HTMLElement>(".play-viewport") ?? host.parentElement ?? host;
  const overlayRoot = el("div", {
    class: "fc-overlay",
    dataset: {
      testid: "field-command-overlay",
      playInputOwner: "play-ui",
    },
  });

  function syncOverlayToCanvas(): void {
    const gameCanvas = scene.game?.canvas;
    if (!gameCanvas || viewportHost === host) return;
    const vRect = viewportHost.getBoundingClientRect();
    const cRect = gameCanvas.getBoundingClientRect();
    if (vRect.width <= 0 || cRect.width <= 0) return;
    const lx = `${Math.round(cRect.left - vRect.left)}px`;
    const ty = `${Math.round(cRect.top - vRect.top)}px`;
    const cw = `${Math.round(cRect.width)}px`;
    const ch = `${Math.round(cRect.height)}px`;
    if (overlayRoot.style.left !== lx) overlayRoot.style.left = lx;
    if (overlayRoot.style.top !== ty) overlayRoot.style.top = ty;
    if (overlayRoot.style.width !== cw) overlayRoot.style.width = cw;
    if (overlayRoot.style.height !== ch) overlayRoot.style.height = ch;
  }

  const tacCanvas = document.createElement("canvas");
  tacCanvas.className = "fc-tactical-canvas";
  overlayRoot.append(tacCanvas);

  const bossPlate = el("div", { class: "fc-boss-plate", dataset: { testid: "fc-boss-plate" } });
  const topBanner = el("div", { class: "fc-top-banner", dataset: { testid: "fc-top-banner" } });
  topBanner.textContent = `⚔ 현장 개전! ${troop.name} (${FIELD_COMMAND_PRESET_LABELS[config.preset]})`;
  const presetBar = el("div", { class: "fc-preset-bar", dataset: { testid: "fc-preset-switcher" } });

  const cmdBox = el("div", { class: "fc-command-box", dataset: { testid: "fc-command-box" } });
  const partyBox = el("div", { class: "fc-party-box", dataset: { testid: "fc-party-box" } });

  // 모바일·패드 터치 패드(포인터가 coarse 이거나 좁은 화면, 혹은 우상단 '터치' 토글 시 활성화)
  const touchPad = el("div", { class: "fc-touch-pad", dataset: { testid: "fc-touch-pad" } });
  const dispatchVirtualKey = (vKey: string): void => {
    onKeyDown(new KeyboardEvent("keydown", { key: vKey, cancelable: true }));
  };
  for (const [lbl, vKey, accent] of [
    ["◀", "ArrowLeft", false],
    ["▲", "ArrowUp", false],
    ["▼", "ArrowDown", false],
    ["▶", "ArrowRight", false],
    ["⚡확인·패링", "z", true],
    ["✕취소", "x", false],
  ] as const) {
    const tBtn = el("button", {
      class: "fc-touch-btn",
      text: lbl,
      attrs: { type: "button" },
      ...(accent ? { dataset: { accent: "true" } } : {}),
    });
    tBtn.addEventListener("click", (ev) => {
      ev.stopPropagation();
      dispatchVirtualKey(vKey);
    });
    touchPad.append(tBtn);
  }

  overlayRoot.append(bossPlate, topBanner, presetBar, cmdBox, partyBox, touchPad);
  viewportHost.append(overlayRoot);
  syncOverlayToCanvas();

  let uiPhase: UiPhase = { kind: "waiting" };
  let atbMode: "wait" | "active" = "wait";
  let finishBattleRef: ((res: BattleResult | null) => void) | undefined;
  const popups: FloatingPopup[] = [];
  const trails: SlashTrailFx[] = [];
  const shockRings: ShockRingFx[] = [];
  const manaOrbs: FieldManaOrb[] = [];
  const magmaCrystals: MagmaCrystalHazard[] = [];
  let activeTimingPrompt: TimingRingPrompt | undefined;
  let hitstopRemainingMs = 0;
  let idleAnimClock = 0;
  let orbCounter = 0;

  function pushPopup(tileX: number, tileY: number, text: string, color = "#ffe878"): void {
    const recentNearby = popups.filter((p) => p.ageMs < 420 && Math.hypot(p.x - tileX, p.y - tileY) <= 2.4).length;
    const staggerY = -(recentNearby % 5) * 0.52;
    const staggerX = ((recentNearby % 3) - 1) * 0.25;
    popups.push({ x: tileX + staggerX, y: tileY + staggerY, text, color, ageMs: 0, durationMs: 1220 });
  }

  function flashSpriteTint(sp: Phaser.GameObjects.Sprite, tint = 0xff6666, ms = 160): void {
    if (!sp.active) return;
    sp.setTint(tint);
    window.setTimeout(() => {
      if (!sp.active) return;
      const matchingFoe = enemies.find((e) => e.sprite === sp);
      if (matchingFoe) {
        restoreEnemySpriteTint(matchingFoe);
      } else {
        sp.clearTint();
      }
    }, ms);
  }

  function elementBadgeIcon(elKind: FieldSkillElement): string {
    switch (elKind) {
      case "physical": return "⚔물리";
      case "fire": return "🔥화염";
      case "ice": return "❄빙결";
      case "lightning": return "⚡번개";
      case "arcane": return "✦비전";
    }
  }

  function spawnManaOrbNear(originX: number, originY: number, count = 1): void {
    const offsets = [[-3, 0], [3, 0], [-2, -1], [2, -1], [0, -1], [-3, 1], [3, 1], [-1, 2], [1, 2]] as const;
    let made = 0;
    for (const [dx, dy] of offsets) {
      if (made >= count || manaOrbs.length >= 6) break;
      const ox = Math.round(originX) + dx;
      const oy = Math.round(originY) + dy;
      if (!grid.canStand(ox, oy)) continue;
      if (manaOrbs.some((o) => o.x === ox && o.y === oy)) continue;
      if (magmaCrystals.some((c) => !c.exploded && c.x === ox && c.y === oy)) continue;
      // Never overlap party or enemy sprites so hats/bodies stay 100% clean!
      if (party.some((p) => p.hp > 0 && Math.hypot(p.x - ox, p.y - oy) <= 1.05)) continue;
      if (enemies.some((e) => e.hp > 0 && Math.hypot(e.x - ox, e.y - oy) <= 1.05)) continue;
      orbCounter += 1;
      manaOrbs.push({ id: `orb_${orbCounter}`, x: ox, y: oy, mpAmount: 14, pulsePhase: Math.random() * 6.28 });
      made += 1;
    }
  }

  // Spawn Volatile Magma Crystals on the battlefield (respecting EnemyFieldBossProfile.magmaCrystals if authored)
  function spawnBattlefieldCrystals(): void {
    const desiredCount = enemies[0]?.record.fieldBoss?.magmaCrystals ?? (config.terrainPhysics ? 2 : 0);
    if (desiredCount <= 0) return;
    const crystalOffsets = [[-2, 1], [2, 1], [-3, 2], [3, 2], [0, 1]] as const;
    let idx = 0;
    for (const [dx, dy] of crystalOffsets) {
      if (magmaCrystals.length >= desiredCount) break;
      const cx = baseEnemyTileX + dx;
      const cy = baseEnemyTileY + dy;
      if (!grid.canStand(cx, cy)) continue;
      if (party.some((p) => p.x === cx && p.y === cy)) continue;
      if (enemies.some((e) => e.x === cx && e.y === cy)) continue;
      idx += 1;
      magmaCrystals.push({ id: `crystal_${idx}`, x: cx, y: cy, exploded: false, pulsePhase: idx * 2.1 });
    }
  }

  function collectNearbyManaOrbs(actor: PartyCombatant): void {
    for (let i = manaOrbs.length - 1; i >= 0; i -= 1) {
      const orb = manaOrbs[i]!;
      if (Math.hypot(orb.x - actor.x, orb.y - actor.y) <= 1.35) {
        manaOrbs.splice(i, 1);
        actor.mp = Math.min(actor.maxMp, actor.mp + orb.mpAmount);
        actor.atb = Math.min(100, actor.atb + 24);
        playBattleSample("easyrpg-sound-flash1", 0.24);
        pushPopup(actor.x, actor.y - 0.8, `✦기력 +${orb.mpAmount}MP · ATB↑`, "#67e8f9");
      }
    }
  }

  for (const p of party) {
    p.mp = Math.max(18, Math.round(p.maxMp * 0.68));
  }
  spawnBattlefieldCrystals();
  spawnManaOrbNear(partyAnchorX, partyAnchorY - 1, 2);

  async function runTimingWindow(mode: "offense" | "parry", targetX: number, targetY: number, durationMs = 390): Promise<boolean> {
    return await new Promise<boolean>((res) => {
      let settled = false;
      const finishPrompt = (ok: boolean): void => {
        if (settled) return;
        settled = true;
        if (activeTimingPrompt) activeTimingPrompt.resolved = ok ? "perfect" : "miss";
        if (ok) {
          hitstopRemainingMs = 85;
          playBattleSample("easyrpg-sound-flash1", 0.28);
        }
        window.setTimeout(() => {
          activeTimingPrompt = undefined;
          res(ok);
        }, ok ? 95 : 25);
      };
      activeTimingPrompt = {
        mode,
        targetX,
        targetY,
        startedAt: performance.now(),
        durationMs,
        onTrigger: () => {
          const elapsed = performance.now() - (activeTimingPrompt?.startedAt ?? 0);
          const ratio = elapsed / durationMs;
          finishPrompt(ratio >= 0.24 && ratio <= 1.05);
        },
      };
      window.setTimeout(() => finishPrompt(false), durationMs);
    });
  }

  function renderPresetButtons(): void {
    const touchActive = overlayRoot.dataset.touchControls === "true";
    presetBar.replaceChildren(
      ...FIELD_COMMAND_PRESETS.map((p) => {
        const active = config.preset === p;
        const btn = el("button", {
          class: "fc-preset-btn",
          text: p === "classic" ? "①정통" : p === "tacticalMove" ? "②이동" : "③지형",
          attrs: { type: "button", title: FIELD_COMMAND_PRESET_LABELS[p] },
          ...(active ? { dataset: { active: "true" } } : {}),
        });
        btn.addEventListener("click", (ev) => {
          ev.stopPropagation();
          session.variables["fc_preset"] = p === "classic" ? 1 : p === "tacticalMove" ? 2 : 3;
          config = resolveFieldCommandConfig(project, scene.map, session.variables);
          topBanner.textContent = `규칙 전환 ▶ ${FIELD_COMMAND_PRESET_LABELS[config.preset]}`;
          renderPresetButtons();
          renderCommandBox();
        });
        return btn;
      }),
      (() => {
        const atbBtn = el("button", {
          class: "fc-preset-btn",
          text: atbMode === "active" ? "ATB:능동" : "ATB:대기",
          attrs: { type: "button", title: "크로노식 ATB 시간 흐름 전환 (능동: 조준 중에도 적 이동 / 대기: 조준 중 정지)" },
          dataset: { testid: "fc-toggle-atb-mode", ...(atbMode === "active" ? { active: "true" } : {}) },
        });
        atbBtn.addEventListener("click", (ev) => {
          ev.stopPropagation();
          atbMode = atbMode === "active" ? "wait" : "active";
          topBanner.textContent = atbMode === "active"
            ? "⏱ ATB 능동(ACTIVE): 조준 중에도 적이 움직입니다 — 일직선 교차 순간을 노리세요!"
            : "⏸ ATB 대기(WAIT): 기술·부위 조준 중 적 시간이 멈춰 정밀 설계가 가능합니다.";
          renderPresetButtons();
        });
        return atbBtn;
      })(),
      (() => {
        const padBtn = el("button", {
          class: "fc-preset-btn",
          text: "패드",
          attrs: { type: "button", title: "모바일·터치 가상 패드 표시 전환" },
          dataset: { testid: "fc-toggle-touch", ...(touchActive ? { active: "true" } : {}) },
        });
        padBtn.addEventListener("click", (ev) => {
          ev.stopPropagation();
          overlayRoot.dataset.touchControls = overlayRoot.dataset.touchControls === "true" ? "false" : "true";
          renderPresetButtons();
        });
        return padBtn;
      })(),
    );
  }
  renderPresetButtons();

  interface AimChoice {
    readonly foe: EnemyCombatant;
    readonly part?: ColossalPartRuntime;
    readonly aimPt: SpatialPoint;
    readonly label: string;
  }

  function buildAimChoices(): AimChoice[] {
    const out: AimChoice[] = [];
    for (const foe of livingEnemies()) {
      const aliveParts = foe.parts.filter((pt) => !pt.broken);
      if (aliveParts.length > 0) {
        for (const pt of aliveParts) {
          out.push({
            foe,
            part: pt,
            aimPt: { x: foe.x + pt.offsetX, y: foe.y + pt.offsetY },
            label: `${foe.name} › ${pt.label}`,
          });
        }
      } else {
        out.push({
          foe,
          aimPt: colossalAimPoint(foe),
          label: foe.name,
        });
      }
    }
    return out;
  }

  function swapReadyActor(targetActorIdx?: number): boolean {
    if (uiPhase.kind !== "rootCommand" && uiPhase.kind !== "skillMenu" && uiPhase.kind !== "targetSelect") return false;
    const curIdx = uiPhase.actorIdx;
    const readyIndices = party
      .map((p, i) => (p.hp > 0 && p.atb >= 85 ? i : -1))
      .filter((i) => i >= 0);
    if (readyIndices.length <= 1) return false;
    const nextIdx =
      targetActorIdx !== undefined && readyIndices.includes(targetActorIdx) && targetActorIdx !== curIdx
        ? targetActorIdx
        : readyIndices[(readyIndices.indexOf(curIdx) + 1) % readyIndices.length]!;
    if (nextIdx === curIdx) return false;
    uiPhase = { kind: "rootCommand", actorIdx: nextIdx, cursor: 0 };
    topBanner.textContent = `⇄ 턴 교대 ▶ ${party[nextIdx]!.name} 먼저 행동! (Tab/클릭으로 대기 동료 전환)`;
    renderPartyBox();
    renderCommandBox();
    return true;
  }

  function actorSkills(actor: PartyCombatant, comboOnly: boolean): SkillRecord[] {
    const level = Math.max(1, session.actorLevels[actor.id] ?? actor.record.initialLevel ?? 1);
    const cls = project.database.classes.find((c) => c.id === actor.record.classId);
    const learned = new Set([
      ...(session.actorSkillIds[actor.id] ?? []),
      ...(actor.record.learnedSkills ?? []).filter((l) => l.level <= level).map((l) => l.skillId),
      ...(cls?.skillIds ?? []),
      ...(cls?.learnedSkills ?? []).filter((l) => l.level <= level).map((l) => l.skillId),
    ]);
    if (comboOnly) {
      const explicitCombos = project.database.skills.filter((sk) => {
        const isCombo = (sk.comboActorIds?.length ?? 0) >= 2;
        if (!isCombo || !sk.comboActorIds?.includes(actor.id)) return false;
        return sk.comboActorIds.every((pid) => {
          const mate = party.find((p) => p.id === pid);
          return Boolean(mate && mate.hp > 0 && mate.atb >= 85);
        });
      });
      const readyMates = party
        .filter((p) => p.id !== actor.id && p.hp > 0 && p.atb >= 85)
        .map((p) => p.record);
      return synthesizeOrdinaryComboSkills(project, actor.record, readyMates, explicitCombos);
    }
    const rawNonCombo = project.database.skills.filter((sk) => (sk.comboActorIds?.length ?? 0) < 2 && learned.has(sk.id));
    return synthesizeOrdinaryActorSkills(project, actor.record, rawNonCombo);
  }

  function livingEnemies(): EnemyCombatant[] {
    return enemies.filter((e) => e.hp > 0);
  }

  // Expand colossal boss base footprints + unexploded Magma Crystals so units never walk inside boss claws or onto crystals!
  function occupiedBattleTiles(excludeActor?: PartyCombatant): SpatialPoint[] {
    const pts: SpatialPoint[] = [];
    for (const p of party) {
      if (p.hp > 0 && p !== excludeActor) pts.push({ x: p.x, y: p.y });
    }
    for (const cry of magmaCrystals) {
      if (!cry.exploded) pts.push({ x: cry.x, y: cry.y });
    }
    for (const e of livingEnemies()) {
      const left = e.x - Math.floor((Math.max(1, e.widthTiles) - 1) / 2);
      const right = left + Math.max(1, e.widthTiles) - 1;
      const blockRows = Math.min(e.heightTiles, e.heightTiles >= 6 ? 3 : e.heightTiles);
      for (let ty = e.y - blockRows + 1; ty <= e.y; ty += 1) {
        for (let tx = left; tx <= right; tx += 1) {
          pts.push({ x: tx, y: ty });
        }
      }
    }
    return pts;
  }

  function spatialEnemies(): SpatialUnit[] {
    return enemies.map((e) => ({
      id: e.id,
      x: e.x,
      y: e.y,
      widthTiles: e.widthTiles,
      heightTiles: e.heightTiles,
      alive: e.hp > 0,
    }));
  }

  function renderBossPlate(): void {
    const foes = livingEnemies();
    if (foes.length === 0) {
      bossPlate.style.display = "none";
      return;
    }
    bossPlate.style.display = "flex";
    const choices = buildAimChoices();
    const aimedChoice = uiPhase.kind === "targetSelect" ? (choices[uiPhase.targetIdx] ?? choices[0]) : undefined;
    const focused = aimedChoice?.foe ?? foes[0]!;
    const pct = Math.max(0, Math.min(100, (focused.hp / Math.max(1, focused.maxHp)) * 100));
    const foeAtbPct = Math.max(0, Math.min(100, focused.atb));

    const headRow = el("div", { class: "fc-boss-row" });
    const titleSpan = el("span", { text: foes.length > 1 ? `${focused.name} 외 ${foes.length - 1}` : focused.name });
    Object.assign(titleSpan.style, {
      fontWeight: "700",
      overflow: "hidden",
      textOverflow: "ellipsis",
      whiteSpace: "nowrap",
    });
    const hpSpan = el("span", { text: `HP ${Math.max(0, focused.hp)}/${focused.maxHp}` });
    Object.assign(hpSpan.style, {
      fontSize: "10.5px",
      fontFamily: "monospace",
      color: "rgb(252, 165, 165)",
      flexShrink: "0",
    });
    headRow.append(titleSpan, hpSpan);

    const barBg = el("div", { class: "fc-boss-bar-track" });
    const barFill = el("div", { class: "fc-boss-bar-fill" });
    barFill.style.width = `${pct}%`;
    if (focused.groggyTurns > 0) {
      barFill.style.background = "linear-gradient(90deg, rgb(56, 189, 248), rgb(165, 243, 252))";
    }
    barBg.append(barFill);

    const atbRow = el("div", { class: "fc-boss-atb-row" });
    const atbLbl = el("span", { text: foeAtbPct >= 82 ? "⚠ 공격 임박!" : "적 행동" });
    Object.assign(atbLbl.style, {
      fontSize: "9.5px",
      color: foeAtbPct >= 82 ? "rgb(253, 224, 71)" : "rgb(148, 163, 184)",
      fontWeight: foeAtbPct >= 82 ? "700" : "600",
      flexShrink: "0",
    });
    const atbTrack = el("div", { class: "fc-boss-atb-track" });
    const atbFill = el("div", { class: "fc-boss-atb-fill" });
    Object.assign(atbFill.style, {
      width: `${foeAtbPct}%`,
      background: foeAtbPct >= 82 ? "linear-gradient(90deg, rgb(249, 115, 22), rgb(253, 224, 71))" : "rgb(249, 115, 22)",
    });
    atbTrack.append(atbFill);
    atbRow.append(atbLbl, atbTrack);

    const children: HTMLElement[] = [headRow, barBg, atbRow];
    if (focused.parts.length > 0) {
      const partRow = el("div", { class: "fc-boss-parts" });
      for (const pt of focused.parts) {
        const isAimed = aimedChoice?.part?.partId === pt.partId;
        const roleTag = !pt.broken && pt.breakEffect === "stopRepair" ? "[수리]" : !pt.broken && pt.breakEffect === "shatterShield" ? "[실드]" : "";
        const chip = el("span", {
          class: "fc-boss-part-chip",
          text: pt.isCore ? `${isAimed ? "🎯" : "◈"}${pt.label}(코어)` : pt.broken ? `✕${pt.label}` : `${isAimed ? "🎯" : "◆"}${pt.label}${roleTag} ${pt.hp}`,
        });
        Object.assign(chip.style, {
          background: isAimed ? "rgba(250, 204, 21, 0.35)" : pt.broken ? "rgba(51,65,85,0.6)" : pt.isCore ? "rgba(180,83,9,0.45)" : "rgba(30,58,138,0.55)",
          color: isAimed ? "rgb(254, 249, 195)" : pt.broken ? "rgb(100, 116, 139)" : pt.isCore ? "rgb(253, 224, 71)" : "rgb(186, 230, 253)",
          outline: isAimed ? "1px solid rgb(250, 204, 21)" : "none",
          textDecoration: pt.broken ? "line-through" : "none",
        });
        partRow.append(chip);
      }
      children.push(partRow);
    }
    if (focused.counterStanceElement) {
      const cntRow = el("div", {
        text: `⚡ 반격 태세 활성 (물리 피격 시 즉시 반격 · ${elementBadgeIcon(focused.counterStanceElement)}/합체기로 파훼!)`,
      });
      Object.assign(cntRow.style, { fontSize: "10px", fontWeight: "700", color: "rgb(251, 146, 60)" });
      children.push(cntRow);
    }
    if (focused.charging) {
      const lockRow = el("div", { class: "fc-boss-locks" });
      const lbl = el("span", { text: `🔒 ${focused.charging.title}:` });
      Object.assign(lbl.style, { fontSize: "10px", fontWeight: "700", color: "rgb(253, 224, 71)" });
      lockRow.append(lbl);
      for (const lk of focused.charging.locks) {
        const pill = el("span", { class: "fc-boss-lock-chip", text: lk.broken ? "🔓" : elementBadgeIcon(lk.element) });
        Object.assign(pill.style, {
          background: lk.broken ? "rgba(34,197,94,0.28)" : "rgba(220,38,38,0.45)",
          border: lk.broken ? "1px solid rgb(74, 222, 128)" : "1px solid rgb(252, 165, 165)",
          color: lk.broken ? "rgb(134, 239, 172)" : "rgb(254, 242, 242)",
        });
        lockRow.append(pill);
      }
      children.push(lockRow);
    } else if (focused.groggyTurns > 0) {
      const grog = el("div", { text: "💫 GROGGY! 받는 피해 1.6배 · 행동 둔화" });
      Object.assign(grog.style, { fontSize: "10px", fontWeight: "700", color: "rgb(103, 232, 249)" });
      children.push(grog);
    }
    bossPlate.replaceChildren(...children);
  }

  function renderPartyBox(): void {
    renderBossPlate();
    const activeIdx =
      uiPhase.kind === "rootCommand"
      || uiPhase.kind === "skillMenu"
      || uiPhase.kind === "itemMenu"
      || uiPhase.kind === "moveSelect"
      || uiPhase.kind === "targetSelect"
        ? uiPhase.actorIdx
        : -1;
    partyBox.replaceChildren(
      ...party.map((p, idx) => {
        const isTurn = idx === activeIdx;
        const isReady = p.atb >= 85 && p.hp > 0;
        const row = el("div", {
          class: "fc-party-row",
          dataset: {
            testid: `fc-party-row-${p.id}`,
            ...(isTurn ? { active: "true" } : {}),
            ...(isReady && !isTurn ? { readySwap: "true" } : {}),
          },
        });
        if (isReady && !isTurn) {
          row.style.cursor = "pointer";
          row.title = "클릭 또는 Tab 키로 이 동료부터 행동합니다";
          row.addEventListener("click", (ev) => {
            ev.stopPropagation();
            swapReadyActor(idx);
          });
        }

        const nm = el("span", { text: `${isTurn ? "▸" : isReady ? "★" : "·"} ${p.name}` });
        Object.assign(nm.style, {
          fontWeight: "700",
          color: p.hp <= 0 ? "#64748b" : isTurn ? "#fef08a" : isReady ? "#7dd3fc" : "#f1f5f9",
          whiteSpace: "nowrap",
        });

        const hpPct = Math.max(0, Math.min(100, (p.hp / Math.max(1, p.maxHp)) * 100));
        const hpWrap = el("div", {});
        Object.assign(hpWrap.style, { display: "flex", flexDirection: "column", gap: "2px" });
        const hpTxt = el("div", { text: `HP ${Math.max(0, p.hp)}/${p.maxHp}` });
        Object.assign(hpTxt.style, {
          fontSize: "9.5px",
          fontFamily: "monospace",
          fontWeight: "700",
          color: hpPct <= 35 ? "#fca5a5" : hpPct <= 70 ? "#fde047" : "#86efac",
          lineHeight: "1",
        });
        const hpTrack = el("div", {});
        Object.assign(hpTrack.style, { height: "4px", borderRadius: "99px", background: "rgba(30,41,59,0.9)", overflow: "hidden" });
        const hpFill = el("div", {});
        Object.assign(hpFill.style, {
          width: `${hpPct}%`,
          height: "100%",
          background: hpPct <= 35 ? "#ef4444" : hpPct <= 70 ? "#f59e0b" : "#22c55e",
        });
        hpTrack.append(hpFill);
        hpWrap.append(hpTxt, hpTrack);

        const mp = el("span", { text: `MP ${p.mp}` });
        Object.assign(mp.style, {
          fontSize: "10.5px",
          fontFamily: "monospace",
          color: "#93c5fd",
          textAlign: "right",
        });

        const barWrap = el("div", {});
        Object.assign(barWrap.style, {
          height: "6px",
          background: "rgba(15, 23, 42, 0.95)",
          border: "1px solid rgba(148, 163, 184, 0.45)",
          borderRadius: "999px",
          overflow: "hidden",
        });
        const barFill = el("div", {});
        const pct = Math.max(0, Math.min(100, p.atb));
        Object.assign(barFill.style, {
          width: `${pct}%`,
          height: "100%",
          background: pct >= 100
            ? "linear-gradient(90deg, #facc15, #fef08a)"
            : "linear-gradient(90deg, #38bdf8, #818cf8)",
        });
        barWrap.append(barFill);

        row.append(nm, hpWrap, mp, barWrap);
        return row;
      }),
    );
  }

  function rootCommandsFor(actor: PartyCombatant): Array<{ id: string; icon: string; label: string; sub: string; enabled: boolean }> {
    const learned = actorSkills(actor, false);
    const combos = actorSkills(actor, true);
    const usableItems = listUsableFieldBattleItems(project, session, actor.record);
    const basic = basicAttackSkill(actor, learned);
    const atkSub = basic.name === "원거리 마탄" ? "마탄+MP5" : basic.name === "견제 사격" ? "사격+MP5" : "돌격+MP5";
    const canMove = config.moveRadiusTiles > 0 && !actor.movedThisTurn;
    return [
      { id: "attack", icon: "⚔", label: "공격", sub: atkSub, enabled: true },
      { id: "skill", icon: "✦", label: "현장 기술", sub: `${learned.length}종`, enabled: learned.length > 0 },
      { id: "combo", icon: "★", label: "연계 합체기", sub: combos.length > 0 ? `${combos.length}종 가능!` : "대기 중", enabled: combos.length > 0 },
      ...(config.moveRadiusTiles > 0
        ? [{ id: "move", icon: "◈", label: actor.movedThisTurn ? "이동 완료" : "위치 이동", sub: `${config.moveRadiusTiles}칸 반경`, enabled: canMove }]
        : []),
      { id: "item", icon: "🧪", label: "아이템", sub: usableItems.length > 0 ? `${usableItems.length}종` : "없음", enabled: usableItems.length > 0 },
      { id: "defend", icon: "⛨", label: "방어·대기", sub: "합체+22ATB", enabled: true },
      ...(canEscape ? [{ id: "escape", icon: "🏃", label: "도주", sub: "이탈", enabled: true }] : []),
    ];
  }

  function renderCommandBox(): void {
    if (uiPhase.kind === "waiting" || uiPhase.kind === "busy" || uiPhase.kind === "finished") {
      cmdBox.style.display = "none";
      return;
    }
    cmdBox.style.display = "flex";
    const actor = party[uiPhase.actorIdx]!;

    if (uiPhase.kind === "moveSelect") {
      cmdBox.style.width = "auto";
      const row = el("div", { class: "fc-target-bar" });
      const txt = el("span", { text: `◈ ${actor.name} 이동: 파란 칸 클릭 / 방향키+Z` });
      txt.style.color = "rgb(125, 211, 252)";
      txt.style.fontWeight = "600";
      const cancelBtn = el("button", { class: "fc-action-btn", text: "취소(X)", attrs: { type: "button" } });
      const aIdx = uiPhase.actorIdx;
      cancelBtn.addEventListener("click", (ev) => {
        ev.stopPropagation();
        uiPhase = { kind: "rootCommand", actorIdx: aIdx, cursor: 0 };
        renderCommandBox();
      });
      row.append(txt, cancelBtn);
      cmdBox.replaceChildren(row);
      return;
    }

    if (uiPhase.kind === "targetSelect") {
      cmdBox.style.width = "auto";
      const choices = buildAimChoices();
      const chosen = choices[uiPhase.targetIdx] ?? choices[0];
      const row = el("div", { class: "fc-target-bar" });
      const hint = choices.length > 1 ? " [←→ 전환]" : "";
      const txt = el("span", { text: `🎯 ${uiPhase.skill.name} → ${chosen?.label ?? ""}${hint}` });
      txt.style.color = "rgb(254, 240, 138)";
      txt.style.fontWeight = "700";
      const fireBtn = el("button", { class: "fc-action-btn", text: "발동(Z)", attrs: { type: "button" }, dataset: { primary: "true" } });
      const cancelBtn = el("button", { class: "fc-action-btn", text: "취소(X)", attrs: { type: "button" } });
      const snapPhase = uiPhase;
      fireBtn.addEventListener("click", (ev) => {
        ev.stopPropagation();
        void executeActorSkill(snapPhase.actorIdx, snapPhase.skill, snapPhase.profile, snapPhase.targetIdx);
      });
      cancelBtn.addEventListener("click", (ev) => {
        ev.stopPropagation();
        uiPhase = { kind: "rootCommand", actorIdx: snapPhase.actorIdx, cursor: 0 };
        renderCommandBox();
      });
      row.append(txt, fireBtn, cancelBtn);
      cmdBox.replaceChildren(row);
      return;
    }

    cmdBox.style.width = "224px";
    const readyAllyCount = party.filter((p) => p.hp > 0 && p.atb >= 85).length;
    const header = el("div", { class: "fc-cmd-header" });
    header.append(
      el("span", { text: `▸ ${actor.name} 커맨드` }),
      el("span", {
        text: readyAllyCount > 1 ? "Tab교대 · Z" : "↑↓ · Z",
        attrs: { style: "font-size:10px;color:rgb(148,163,184);font-weight:500;" },
      }),
    );

    if (uiPhase.kind === "rootCommand") {
      const cmds = rootCommandsFor(actor);
      const phaseCursor = uiPhase.cursor;
      const actorIdx = uiPhase.actorIdx;
      cmdBox.replaceChildren(
        header,
        ...cmds.map((c, idx) => {
          const active = idx === phaseCursor;
          const btn = el("button", {
            class: "fc-cmd-btn",
            attrs: { type: "button" },
            ...(active ? { dataset: { active: "true" } } : {}),
          });
          if (!c.enabled) btn.disabled = true;
          const left = el("span", { text: `${c.icon} ${c.label}` });
          left.style.fontWeight = active ? "700" : "600";
          const right = el("span", { text: c.sub });
          Object.assign(right.style, {
            fontSize: "10px",
            color: !c.enabled ? "rgb(100,116,139)" : c.id === "combo" && c.enabled ? "rgb(253,224,71)" : "rgb(148,163,184)",
          });
          btn.append(left, right);
          btn.addEventListener("click", (ev) => {
            ev.stopPropagation();
            if (!c.enabled) return;
            uiPhase = { kind: "rootCommand", actorIdx, cursor: idx };
            triggerRootCommand(actorIdx, c.id);
          });
          return btn;
        }),
      );
      return;
    }

    if (uiPhase.kind === "itemMenu") {
      const { items, cursor, actorIdx } = uiPhase;
      const subHead = el("div", { class: "fc-cmd-header" });
      const backBtn = el("button", { class: "fc-action-btn", text: "← 뒤로", attrs: { type: "button" } });
      backBtn.addEventListener("click", (ev) => {
        ev.stopPropagation();
        uiPhase = { kind: "rootCommand", actorIdx, cursor: 0 };
        renderCommandBox();
      });
      subHead.append(el("span", { text: "🧪 전술 아이템" }), backBtn);
      const curItem = items[cursor]?.item;
      if (curItem) topBanner.textContent = `${curItem.name} · ${curItem.description || "전투 소모품 사용"}`;

      cmdBox.replaceChildren(
        subHead,
        ...items.map((entry, idx) => {
          const active = idx === cursor;
          const btn = el("button", {
            class: "fc-cmd-btn",
            attrs: { type: "button" },
            ...(active ? { dataset: { active: "true" } } : {}),
          });
          btn.append(
            el("span", { text: entry.item.name }),
            el("span", { text: `×${entry.count}`, attrs: { style: "font-size:10px;font-family:monospace;color:rgb(147,197,253);" } }),
          );
          btn.addEventListener("mouseenter", () => {
            if (uiPhase.kind === "itemMenu" && uiPhase.cursor !== idx) {
              uiPhase = { ...uiPhase, cursor: idx };
              renderCommandBox();
            }
          });
          btn.addEventListener("click", (ev) => {
            ev.stopPropagation();
            void executeFieldItemUse(actorIdx, entry.item);
          });
          return btn;
        }),
      );
      return;
    }

    if (uiPhase.kind === "skillMenu") {
      const { skills, cursor, actorIdx, isCombo } = uiPhase;
      const subHead = el("div", {});
      Object.assign(subHead.style, {
        display: "flex",
        alignItems: "center",
        justifyContent: "space-between",
        fontSize: "11px",
        fontWeight: "700",
        color: isCombo ? "#fde047" : "#7dd3fc",
        borderBottom: "1px solid rgba(148,163,184,0.25)",
        padding: "0 4px 4px 4px",
      });
      const backBtn = el("button", { text: "← 뒤로", attrs: { type: "button" } });
      Object.assign(backBtn.style, {
        fontSize: "10px",
        padding: "1px 6px",
        borderRadius: "4px",
        border: "1px solid rgba(148,163,184,0.35)",
        background: "rgba(30,41,59,0.7)",
        color: "#cbd5e1",
        cursor: "pointer",
      });
      backBtn.addEventListener("click", (ev) => {
        ev.stopPropagation();
        uiPhase = { kind: "rootCommand", actorIdx, cursor: isCombo ? 2 : 1 };
        renderCommandBox();
      });
      subHead.append(el("span", { text: isCombo ? "★ 연계 합체기" : "✦ 현장 기술" }), backBtn);

      const curSk = skills[cursor] ?? skills[0];
      if (curSk) topBanner.textContent = `${curSk.name} · ${curSk.description}`;

      cmdBox.replaceChildren(
        subHead,
        ...skills.map((sk, idx) => {
          const prof = resolveFieldSkillProfile(sk);
          const shapeTag = sk.effect.kind === "healing" ? "치유"
            : prof.comboZone === "triangle" ? "삼각"
            : prof.comboZone === "betweenLine" ? "교차선"
            : prof.displace === "pullCenter" ? "몰이"
            : prof.displace === "knockback" ? "넉백"
            : prof.moveUser === "leapAdjacent" ? "도약"
            : prof.shape === "ray" ? "직선"
            : prof.shape === "targetCircle" ? "원형" : "단일";
          const enoughMp = actor.mp >= sk.mpCost.flat;
          const active = idx === cursor;
          const btn = el("button", { attrs: { type: "button" } });
          Object.assign(btn.style, {
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            gap: "6px",
            padding: "5px 7px",
            fontSize: "11.5px",
            borderRadius: "6px",
            border: active ? "1px solid rgba(147, 197, 253, 0.55)" : "1px solid transparent",
            cursor: enoughMp ? "pointer" : "not-allowed",
            background: active ? "rgba(59, 130, 246, 0.34)" : "transparent",
            color: !enoughMp ? "#475569" : active ? "#fef08a" : "#e2e8f0",
            fontFamily: "inherit",
          });
          const nm = el("span", { text: sk.name });
          nm.style.fontWeight = active ? "700" : "500";
          const meta = el("span", { text: `${shapeTag} · ${sk.mpCost.flat}` });
          Object.assign(meta.style, { fontSize: "10px", fontFamily: "monospace", color: enoughMp ? "#93c5fd" : "#475569" });
          btn.append(nm, meta);
          btn.addEventListener("mouseenter", () => {
            if (uiPhase.kind === "skillMenu" && uiPhase.cursor !== idx) {
              uiPhase = { ...uiPhase, cursor: idx };
              renderCommandBox();
            }
          });
          btn.addEventListener("click", (ev) => {
            ev.stopPropagation();
            if (!enoughMp) return;
            openTargetSelect(actorIdx, sk);
          });
          return btn;
        }),
      );
    }
  }

  async function executePartyHealSkill(actorIdx: number, skill: SkillRecord): Promise<void> {
    const actor = party[actorIdx]!;
    uiPhase = { kind: "busy" };
    renderCommandBox();
    actor.mp = Math.max(0, actor.mp - skill.mpCost.flat);
    actor.atb = 0;
    actor.movedThisTurn = false;
    actor.defending = false;

    playBattleSample("easyrpg-sound-flash1", 0.3);
    shockRings.push({ x: actor.x, y: actor.y, maxRadiusTiles: 4.2, color: "#4ade80", ageMs: 0, durationMs: 520 });
    const healBase = Math.max(60, Math.round(skill.power * 2.1 + actor.mag * 1.45));
    for (const mate of party) {
      if (mate.hp <= 0) continue;
      mate.hp = Math.min(mate.maxHp, mate.hp + healBase);
      mate.atb = Math.min(100, mate.atb + 16);
      flashSpriteTint(mate.sprite, 0x86efac, 200);
      pushPopup(mate.x, mate.y - 0.8, `💚 +${healBase} HP`, "#86efac");
    }
    topBanner.textContent = `✦ ${actor.name} 『${skill.name}』 발동! 전원 HP +${healBase} 회복!`;
    await new Promise<void>((res) => window.setTimeout(res, 380));
    uiPhase = { kind: "waiting" };
    renderPartyBox();
    renderCommandBox();
  }

  function openTargetSelect(actorIdx: number, skill: SkillRecord): void {
    if (skill.effect.kind === "healing" || skill.scope === "allAllies" || skill.scope === "ally") {
      void executePartyHealSkill(actorIdx, skill);
      return;
    }
    const prof = resolveFieldSkillProfile(skill);
    uiPhase = { kind: "targetSelect", actorIdx, skill, profile: prof, targetIdx: 0 };
    topBanner.textContent = `${skill.name} ▶ ${skill.description || "조준 대상을 선택하세요"}`;
    renderCommandBox();
  }

  async function executeFieldItemUse(actorIdx: number, item: ItemRecord): Promise<void> {
    const actor = party[actorIdx]!;
    const linkedSkillId = item.activateSkillId || item.skillId;
    if (linkedSkillId) {
      const linkedSkill = project.database.skills.find((s) => s.id === linkedSkillId);
      if (linkedSkill && linkedSkill.scope !== "ally" && linkedSkill.scope !== "allAllies" && linkedSkill.effect.kind !== "healing") {
        consumeFieldBattleItem(project, session, item);
        const freeCopy: SkillRecord = { ...linkedSkill, mpCost: { flat: 0, percentMax: 0 } };
        await executeActorSkill(actorIdx, freeCopy, resolveFieldSkillProfile(freeCopy), 0);
        return;
      }
    }

    uiPhase = { kind: "busy" };
    renderCommandBox();
    consumeFieldBattleItem(project, session, item);
    actor.atb = 0;
    actor.movedThisTurn = false;
    actor.defending = false;

    playBattleSample("easyrpg-sound-flash1", 0.3);
    const targets = item.scope === "allAllies"
      ? party.filter((p) => (item.onlyEffectiveOnDeadActors ? p.hp <= 0 : p.hp > 0))
      : [
          ...(item.onlyEffectiveOnDeadActors
            ? [party.find((p) => p.hp <= 0) ?? actor]
            : [[...party].filter((p) => p.hp > 0).sort((a, b) => a.hp / a.maxHp - b.hp / b.maxHp)[0] ?? actor]),
        ];

    for (const tgt of targets) {
      if (item.onlyEffectiveOnDeadActors && tgt.hp <= 0) {
        const revHp = Math.max(1, Math.round(tgt.maxHp * ((item.hpRecovery.percentMax || 35) / 100) + item.hpRecovery.flat));
        tgt.hp = Math.min(tgt.maxHp, revHp);
        tgt.sprite.setAlpha(1);
        pushPopup(tgt.x, tgt.y - 0.8, `✦ 부활 +${tgt.hp} HP`, "#fde047");
      } else {
        const hpGain = Math.round(tgt.maxHp * (item.hpRecovery.percentMax / 100) + item.hpRecovery.flat);
        const mpGain = Math.round(tgt.maxMp * (item.mpRecovery.percentMax / 100) + item.mpRecovery.flat);
        if (hpGain > 0) {
          tgt.hp = Math.min(tgt.maxHp, tgt.hp + hpGain);
          pushPopup(tgt.x, tgt.y - 0.8, `💚 +${hpGain} HP`, "#86efac");
        }
        if (mpGain > 0) {
          tgt.mp = Math.min(tgt.maxMp, tgt.mp + mpGain);
          pushPopup(tgt.x, tgt.y - 1.2, `✦ +${mpGain} MP`, "#67e8f9");
        }
      }
      if (item.healStateIds.length > 0) {
        tgt.stateIds = tgt.stateIds.filter((sid) => !item.healStateIds.includes(sid));
      }
      shockRings.push({ x: tgt.x, y: tgt.y, maxRadiusTiles: 1.4, color: "#4ade80", ageMs: 0, durationMs: 420 });
      flashSpriteTint(tgt.sprite, 0x86efac, 200);
    }

    topBanner.textContent = `🧪 ${actor.name} 『${item.name}』 사용 완료!`;
    await new Promise<void>((res) => window.setTimeout(res, 380));
    uiPhase = { kind: "waiting" };
    renderPartyBox();
    renderCommandBox();
  }

  function triggerRootCommand(actorIdx: number, cmdId: string): void {
    const actor = party[actorIdx]!;
    if (cmdId === "attack") {
      openTargetSelect(actorIdx, basicAttackSkill(actor, actorSkills(actor, false)));
    } else if (cmdId === "skill") {
      const skills = actorSkills(actor, false);
      if (skills.length > 0) {
        uiPhase = { kind: "skillMenu", actorIdx, skills, cursor: 0, isCombo: false };
        renderCommandBox();
      }
    } else if (cmdId === "combo") {
      const combos = actorSkills(actor, true);
      if (combos.length > 0) {
        uiPhase = { kind: "skillMenu", actorIdx, skills: combos, cursor: 0, isCombo: true };
        renderCommandBox();
      }
    } else if (cmdId === "item") {
      const items = listUsableFieldBattleItems(project, session, actor.record);
      if (items.length > 0) {
        uiPhase = { kind: "itemMenu", actorIdx, items, cursor: 0 };
        renderCommandBox();
      }
    } else if (cmdId === "move") {
      const occ = occupiedBattleTiles(actor);
      const tiles = computeReachableMoveTiles(grid, { x: actor.x, y: actor.y }, config.moveRadiusTiles, occ);
      uiPhase = { kind: "moveSelect", actorIdx, tiles, cursorTile: { x: actor.x, y: actor.y } };
      topBanner.textContent = `${actor.name} 위치 이동 ▶ 일직선 각도·백어택 확보 및 장판 회피!`;
      renderCommandBox();
    } else if (cmdId === "defend") {
      actor.defending = true;
      actor.mp = Math.min(actor.maxMp, actor.mp + 6);
      actor.atb = 86;
      actor.movedThisTurn = false;
      for (const mate of party) {
        if (mate !== actor && mate.hp > 0 && !mate.defending) {
          mate.atb = Math.min(96, mate.atb + 22);
        }
      }
      pushPopup(actor.x, actor.y, "⌛ 합체 대기·방어 (+6MP)", "#8de4ff");
      uiPhase = { kind: "waiting" };
      renderCommandBox();
    } else if (cmdId === "escape" && canEscape) {
      playBattleSample("easyrpg-sound-wind8", 0.28);
      topBanner.textContent = `🏃 ${actor.name} 파티가 전장에서 안전하게 이탈했습니다!`;
      uiPhase = { kind: "finished", result: "escape" };
      renderCommandBox();
      window.setTimeout(() => finishBattleRef?.("escape"), 480);
    }
  }

  async function executeMoveStep(actorIdx: number, dest: SpatialPoint): Promise<void> {
    const actor = party[actorIdx]!;
    uiPhase = { kind: "busy" };
    renderCommandBox();
    actor.x = dest.x;
    actor.y = dest.y;
    actor.movedThisTurn = true;
    playBattleSample("easyrpg-sound-wind8", 0.22);
    const faceFoe = livingEnemies()[0];
    const finalDir = faceFoe ? cardinalDirectionBetween(dest.x, dest.y, faceFoe.x, faceFoe.y, "up") : "up";
    await animateUnitMove(scene, actor.sprite, actor.charset, (dest.x + 0.5) * tileSize, (dest.y + 1) * tileSize, 210, finalDir);
    actor.sprite.setDepth(characterSpriteDepth(actor.y));
    collectNearbyManaOrbs(actor);
    uiPhase = { kind: "rootCommand", actorIdx, cursor: 0 };
    topBanner.textContent = `${actor.name} 위치 선점 완료! 백어택·동료 협공·폭뢰석 연쇄 각도를 확인하세요.`;
    renderPartyBox();
    renderCommandBox();
  }

  function shatterEnemyLocks(foe: EnemyCombatant, skillElement: FieldSkillElement, count: number, allowAnyElement: boolean): boolean {
    if (!foe.charging || count <= 0) return false;
    let remaining = count;
    for (const lk of foe.charging.locks) {
      if (remaining <= 0) break;
      if (!lk.broken && (allowAnyElement || lk.element === skillElement || skillElement === "arcane")) {
        lk.broken = true;
        remaining -= 1;
        pushPopup(foe.x, foe.y - 1.6, `🔓 ${elementBadgeIcon(lk.element)} 파괴!`, "#fde047");
      }
    }
    if (remaining > 0 && allowAnyElement) {
      for (const lk of foe.charging.locks) {
        if (remaining <= 0) break;
        if (!lk.broken) {
          lk.broken = true;
          remaining -= 1;
        }
      }
    }
    if (foe.charging.locks.every((l) => l.broken)) {
      foe.charging = undefined;
      foe.groggyTurns = 2;
      foe.atb = 6;
      setEnemyPose(foe, "groggy");
      playBattleSample("easyrpg-sound-flash1", 0.34);
      pushPopup(foe.x, foe.y - 2.4, "★ ALL BREAK!! 대그로기!", "#67e8f9");
      spawnManaOrbNear(foe.x, foe.y + 1, 2);
      for (const p of party) {
        if (p.hp > 0) p.mp = Math.min(p.maxMp, p.mp + 10);
      }
      return true;
    }
    return false;
  }

  function segDist(px: number, py: number, x0: number, y0: number, x1: number, y1: number): number {
    const dx = x1 - x0;
    const dy = y1 - y0;
    const lenSq = dx * dx + dy * dy;
    if (lenSq < 1e-6) return Math.hypot(px - x0, py - y0);
    const t = Math.max(0, Math.min(1, ((px - x0) * dx + (py - y0) * dy) / lenSq));
    return Math.hypot(px - (x0 + t * dx), py - (y0 + t * dy));
  }

  function wouldSkillHitCrystal(
    crystal: MagmaCrystalHazard,
    caster: SpatialPoint,
    targetUnit: Pick<EnemyCombatant, "x" | "y" | "heightTiles">,
    profile: FieldSkillProfile,
    partners: readonly PartyCombatant[] = [],
    blockedAtTile?: SpatialPoint,
  ): boolean {
    if (crystal.exploded) return false;
    const aim = colossalAimPoint(targetUnit);
    if (profile.comboZone === "triangle" && partners.length >= 2) {
      return Math.hypot(crystal.x - aim.x, crystal.y - aim.y) <= profile.radiusTiles + 0.6;
    }
    if (profile.comboZone === "betweenLine" && partners.length >= 1) {
      const mate = partners[0]!;
      const bandHalfW = Math.max(0.75, profile.radiusTiles * 0.55);
      const d1 = segDist(crystal.x, crystal.y, caster.x, caster.y, aim.x, aim.y);
      const d2 = segDist(crystal.x, crystal.y, mate.x, mate.y, aim.x, aim.y);
      const d3 = segDist(crystal.x, crystal.y, caster.x, caster.y, mate.x, mate.y);
      return Math.min(d1, d2, d3) <= bandHalfW;
    }
    if (profile.shape === "targetCircle" || profile.shape === "single") {
      if (blockedAtTile) return false;
      return Math.hypot(crystal.x - aim.x, crystal.y - aim.y) <= Math.max(1.15, profile.radiusTiles + 0.25);
    }
    if (profile.shape === "selfCircle") {
      return Math.hypot(crystal.x - caster.x, crystal.y - caster.y) <= profile.radiusTiles;
    }
    if (profile.shape === "ray") {
      const dx = aim.x - caster.x, dy = aim.y - caster.y;
      const len = Math.max(0.5, Math.hypot(dx, dy));
      const ux = dx / len, uy = dy / len;
      const endX = blockedAtTile ? blockedAtTile.x - ux * 0.4 : caster.x + ux * profile.rangeTiles;
      const endY = blockedAtTile ? blockedAtTile.y - uy * 0.4 : caster.y + uy * profile.rangeTiles;
      const halfW = Math.max(0.68, profile.radiusTiles * 0.58);
      return segDist(crystal.x, crystal.y, caster.x, caster.y, endX, endY) <= halfW;
    }
    return false;
  }

  function detonateMagmaCrystal(crystal: MagmaCrystalHazard): void {
    if (crystal.exploded) return;
    crystal.exploded = true;
    playBattleSample("easyrpg-sound-fire1", 0.36);
    void scene.shakeScreen({ intensity: 6, durationMs: 230 });
    shockRings.push({ x: crystal.x, y: crystal.y, maxRadiusTiles: 2.7, color: "#fb923c", ageMs: 0, durationMs: 480 });
    pushPopup(crystal.x, crystal.y - 1.1, "💥 화염 폭뢰석 대유폭!!", "#fb923c");
    spawnManaOrbNear(crystal.x, crystal.y, 1);

    for (const foe of livingEnemies()) {
      const d = distanceToUnitBody(
        { id: foe.id, x: foe.x, y: foe.y, widthTiles: foe.widthTiles, heightTiles: foe.heightTiles, alive: true },
        crystal.x,
        crystal.y,
      );
      if (d <= 2.6) {
        const blastDmg = 155;
        foe.hp = Math.max(0, foe.hp - blastDmg);
        flashSpriteTint(foe.sprite, 0xff8844, 200);
        shatterEnemyLocks(foe, "fire", 1, true);
        pushPopup(foe.x, foe.y - 1.5, `🔥유폭 -${blastDmg}!`, "#fdba74");
        if (foe.hp <= 0) scene.tweens.add({ targets: foe.sprite, alpha: 0, duration: 360 });
      }
    }
  }

  async function executeActorSkill(actorIdx: number, skill: SkillRecord, profile: FieldSkillProfile, targetIdx: number): Promise<void> {
    const actor = party[actorIdx]!;
    const choices = buildAimChoices();
    const chosenAim = choices[targetIdx] ?? choices[0];
    const primary = chosenAim?.foe;
    if (!primary) return;

    const comboIds = (skill.comboActorIds?.length ?? 0) >= 2 ? skill.comboActorIds! : [actor.id];
    const partners = comboIds
      .filter((id) => id !== actor.id)
      .map((id) => party.find((p) => p.id === id))
      .filter((p): p is PartyCombatant => Boolean(p && p.hp > 0));

    const outcome = evaluateFieldSkillTargets({
      grid,
      config,
      profile,
      caster: { x: actor.x, y: actor.y },
      primaryTarget: {
        id: primary.id,
        x: primary.x,
        y: primary.y,
        widthTiles: primary.widthTiles,
        heightTiles: primary.heightTiles,
        alive: true,
      },
      enemies: spatialEnemies(),
      comboPartners: partners.map((p) => ({ x: p.x, y: p.y })),
      aimOverride: chosenAim.aimPt,
    });

    if (outcome.blockedAtTile && outcome.hitIds.length === 0) {
      playBattleSample("easyrpg-sound-wall1", 0.28);
      pushPopup(outcome.blockedAtTile.x, outcome.blockedAtTile.y, "기둥 차폐됨!", "#ffb86c");
      topBanner.textContent = "사선이 기둥에 막혔습니다! 옆으로 이동해 각도를 확보하세요.";
      return;
    }

    const preCasterTile = { x: actor.x, y: actor.y };
    const prePosAdv = evaluatePositionalAdvantage({
      casterId: actor.id,
      caster: preCasterTile,
      target: { x: primary.x, y: primary.y },
      targetFacing: primary.facing,
      allies: party.map((p) => ({ id: p.id, x: p.x, y: p.y, alive: p.hp > 0 })),
    });

    uiPhase = { kind: "busy" };
    renderCommandBox();

    // Basic attack recovers +5 MP; skills spend MP
    if (skill.id === "__fc_basic_attack") {
      actor.mp = Math.min(actor.maxMp, actor.mp + 5);
    } else {
      actor.mp = Math.max(0, actor.mp - skill.mpCost.flat);
    }
    actor.atb = 0;
    actor.movedThisTurn = false;
    actor.defending = false;
    for (const mate of partners) {
      mate.mp = Math.max(0, mate.mp - Math.max(2, Math.floor(skill.mpCost.flat * 0.6)));
      mate.atb = 0;
      mate.movedThisTurn = false;
    }

    const faceDir = cardinalDirectionBetween(actor.x, actor.y, primary.x, primary.y, "up");
    applyCharsetStandingFrame(actor.sprite, actor.charset, faceDir, 1);
    for (const mate of partners) {
      const mDir = cardinalDirectionBetween(mate.x, mate.y, primary.x, primary.y, "up");
      applyCharsetStandingFrame(mate.sprite, mate.charset, mDir, 1);
      flashSpriteTint(mate.sprite, 0xfde047, 260);
      shockRings.push({ x: mate.x, y: mate.y, maxRadiusTiles: 1.15, color: "#67e8f9", ageMs: 0, durationMs: 360 });
    }
    if (partners.length > 0) {
      flashSpriteTint(actor.sprite, 0xfde047, 260);
      shockRings.push({ x: actor.x, y: actor.y, maxRadiusTiles: 1.25, color: "#fde047", ageMs: 0, durationMs: 360 });
      pushPopup(actor.x, actor.y - 1.0, `★ ${partners.length + 1}인 합체 공명!`, "#fde047");
    }

    const cleanSkillTitle = skill.name.replace(/^합체기:\s*/, "");
    topBanner.textContent = partners.length > 0
      ? `★ 합체기 『${cleanSkillTitle}』! 임팩트 순간 [Z/클릭] 저스트 히트!`
      : `${actor.name} 『${skill.name}』! 수축 링 타이밍에 [Z/클릭]!`;

    const aimWorld = chosenAim.aimPt;
    let restoreTwinCrossPositions: (() => Promise<void>) | undefined;

    // 1) Synchronized Combo Choreography (X-Strike · Falcon Hit · Delta Force) OR Caster Leap / Ranged Cast Step!
    if (profile.comboZone === "cross" && partners[0]) {
      const mate = partners[0];
      const aHomeX = (actor.x + 0.5) * tileSize, aHomeY = (actor.y + 1) * tileSize;
      const mHomeX = (mate.x + 0.5) * tileSize, mHomeY = (mate.y + 1) * tileSize;
      const span = 1.65;
      playBattleSample("easyrpg-sound-wind8", 0.3);
      // Pre-position to opposite bottom corners of the X, then slice diagonally across!
      await Promise.all([
        animateUnitMove(scene, actor.sprite, actor.charset, (aimWorld.x - span + 0.5) * tileSize, (aimWorld.y + span + 1) * tileSize, 130, "up"),
        animateUnitMove(scene, mate.sprite, mate.charset, (aimWorld.x + span + 0.5) * tileSize, (aimWorld.y + span + 1) * tileSize, 130, "up"),
      ]);
      trails.push({ x0: aimWorld.x - span, y0: aimWorld.y + span, x1: aimWorld.x + span, y1: aimWorld.y - span, color: "#fde047", ageMs: 0, durationMs: 520 });
      trails.push({ x0: aimWorld.x + span, y0: aimWorld.y + span, x1: aimWorld.x - span, y1: aimWorld.y - span, color: "#67e8f9", ageMs: 0, durationMs: 520 });
      await Promise.all([
        animateUnitMove(scene, actor.sprite, actor.charset, (aimWorld.x + span + 0.5) * tileSize, (aimWorld.y - span + 1) * tileSize, 165, "right"),
        animateUnitMove(scene, mate.sprite, mate.charset, (aimWorld.x - span + 0.5) * tileSize, (aimWorld.y - span + 1) * tileSize, 165, "left"),
      ]);
      restoreTwinCrossPositions = async () => {
        await Promise.all([
          animateUnitMove(scene, actor.sprite, actor.charset, aHomeX, aHomeY, 175, faceDir),
          animateUnitMove(scene, mate.sprite, mate.charset, mHomeX, mHomeY, 175, cardinalDirectionBetween(mate.x, mate.y, primary.x, primary.y, "up")),
        ]);
        actor.sprite.setDepth(characterSpriteDepth(actor.y));
        mate.sprite.setDepth(characterSpriteDepth(mate.y));
      };
    } else if (profile.comboZone === "betweenLine" && partners[0]) {
      const mate = partners[0];
      const aHomeX = (actor.x + 0.5) * tileSize, aHomeY = (actor.y + 1) * tileSize;
      const mHomeX = (mate.x + 0.5) * tileSize, mHomeY = (mate.y + 1) * tileSize;
      const rushAX = (aimWorld.x - 0.85 + 0.5) * tileSize;
      const rushAY = (Math.min(actor.y, primary.y + 1) + 0.8) * tileSize;
      const rushMX = (aimWorld.x + 0.85 + 0.5) * tileSize;
      const rushMY = (Math.min(mate.y, primary.y + 1) + 0.8) * tileSize;
      playBattleSample("easyrpg-sound-wind8", 0.28);
      trails.push({ x0: actor.x, y0: actor.y, x1: aimWorld.x - 0.8, y1: primary.y + 0.6, color: "#fde047", ageMs: 0, durationMs: 420 });
      trails.push({ x0: mate.x, y0: mate.y, x1: aimWorld.x + 0.8, y1: primary.y + 0.6, color: "#67e8f9", ageMs: 0, durationMs: 420 });
      await Promise.all([
        animateUnitMove(scene, actor.sprite, actor.charset, rushAX, rushAY, 195, "up"),
        animateUnitMove(scene, mate.sprite, mate.charset, rushMX, rushMY, 195, "up"),
      ]);
      restoreTwinCrossPositions = async () => {
        await Promise.all([
          animateUnitMove(scene, actor.sprite, actor.charset, aHomeX, aHomeY, 175, faceDir),
          animateUnitMove(scene, mate.sprite, mate.charset, mHomeX, mHomeY, 175, cardinalDirectionBetween(mate.x, mate.y, primary.x, primary.y, "up")),
        ]);
        actor.sprite.setDepth(characterSpriteDepth(actor.y));
        mate.sprite.setDepth(characterSpriteDepth(mate.y));
      };
    } else if (profile.comboZone === "triangle" && partners.length >= 2) {
      const trio = [actor, partners[0]!, partners[1]!];
      playBattleSample("easyrpg-sound-flash1", 0.28);
      trails.push({ x0: trio[0]!.x, y0: trio[0]!.y, x1: trio[1]!.x, y1: trio[1]!.y, color: "#67e8f9", ageMs: 0, durationMs: 620 });
      trails.push({ x0: trio[1]!.x, y0: trio[1]!.y, x1: trio[2]!.x, y1: trio[2]!.y, color: "#67e8f9", ageMs: 0, durationMs: 620 });
      trails.push({ x0: trio[2]!.x, y0: trio[2]!.y, x1: trio[0]!.x, y1: trio[0]!.y, color: "#67e8f9", ageMs: 0, durationMs: 620 });
      await Promise.all(
        trio.map((u) =>
          new Promise<void>((res) => {
            scene.tweens.add({
              targets: u.sprite,
              y: u.sprite.y - 10,
              duration: 150,
              yoyo: true,
              ease: "Sine.easeOut",
              onComplete: () => res(),
            });
          }),
        ),
      );
    } else if (profile.moveUser === "leapAdjacent" || profile.moveUser === "dashThrough") {
      const adjOffsets = [[0, 1], [-1, 1], [1, 1], [-1, 0], [1, 0], [0, 2]] as const;
      const occ = new Set(occupiedBattleTiles(actor).map((p) => `${p.x},${p.y}`));
      const landing = adjOffsets
        .map(([dx, dy]) => ({ x: Math.round(primary.x) + dx, y: Math.round(primary.y) + dy }))
        .find((pt) => grid.canStand(pt.x, pt.y) && !occ.has(`${pt.x},${pt.y}`));
      if (landing) {
        trails.push({ x0: actor.x, y0: actor.y, x1: landing.x, y1: landing.y, color: "#79e2ff", ageMs: 0, durationMs: 360 });
        actor.x = landing.x;
        actor.y = landing.y;
        playBattleSample("easyrpg-sound-wind8", 0.25);
        const strikeDir = cardinalDirectionBetween(landing.x, landing.y, primary.x, primary.y, "up");
        await animateUnitMove(scene, actor.sprite, actor.charset, (landing.x + 0.5) * tileSize, (landing.y + 1) * tileSize, 185, strikeDir);
        actor.sprite.setDepth(characterSpriteDepth(actor.y));
        collectNearbyManaOrbs(actor);
      }
    } else {
      // Ranged Cast Step-Forward & Aura!
      const dx = aimWorld.x - actor.x, dy = aimWorld.y - actor.y;
      const dLen = Math.max(1, Math.hypot(dx, dy));
      const homeX = (actor.x + 0.5) * tileSize, homeY = (actor.y + 1) * tileSize;
      const stepX = homeX + (dx / dLen) * 9, stepY = homeY + (dy / dLen) * 9;
      shockRings.push({ x: actor.x, y: actor.y, maxRadiusTiles: 0.95, color: "#93c5fd", ageMs: 0, durationMs: 280 });
      await animateUnitMove(scene, actor.sprite, actor.charset, stepX, stepY, 115, faceDir);
      restoreTwinCrossPositions = async () => {
        await animateUnitMove(scene, actor.sprite, actor.charset, homeX, homeY, 110, faceDir);
      };
    }

    // Shrinking Just-Timing Strike Ring right before impact!
    const isPerfect = await runTimingWindow("offense", aimWorld.x, aimWorld.y, 370);
    if (isPerfect) {
      pushPopup(actor.x, actor.y - 1.1, "★ PERFECT! ×1.3", "#fef08a");
      spawnManaOrbNear(primary.x, primary.y + 1, 1);
    }

    if (profile.comboZone === "triangle" && partners.length >= 2) {
      for (const u of [actor, partners[0]!, partners[1]!]) {
        trails.push({ x0: u.x, y0: u.y, x1: aimWorld.x, y1: aimWorld.y, color: "#fde047", ageMs: 0, durationMs: 520 });
      }
      shockRings.push({ x: aimWorld.x, y: aimWorld.y, maxRadiusTiles: 3.2, color: "#67e8f9", ageMs: 0, durationMs: 480 });
      shockRings.push({ x: aimWorld.x, y: aimWorld.y, maxRadiusTiles: 2.0, color: "#fde047", ageMs: 0, durationMs: 400 });
    } else if (profile.comboZone === "betweenLine" && partners[0]) {
      trails.push({ x0: actor.x, y0: actor.y, x1: aimWorld.x, y1: aimWorld.y, color: "#ffd866", ageMs: 0, durationMs: 460 });
      trails.push({ x0: partners[0].x, y0: partners[0].y, x1: aimWorld.x, y1: aimWorld.y, color: "#79e2ff", ageMs: 0, durationMs: 460 });
      trails.push({ x0: actor.x, y0: actor.y, x1: partners[0].x, y1: partners[0].y, color: "#fde047", ageMs: 0, durationMs: 460 });
      shockRings.push({ x: aimWorld.x, y: aimWorld.y, maxRadiusTiles: 2.3, color: "#fde047", ageMs: 0, durationMs: 420 });
    } else if (profile.shape === "ray") {
      trails.push({ x0: preCasterTile.x, y0: preCasterTile.y, x1: aimWorld.x, y1: aimWorld.y, color: profile.element === "ice" ? "#8de4ff" : "#ffd866", ageMs: 0, durationMs: 420 });
    } else if (skill.id === "__fc_basic_attack" && profile.moveUser === "none") {
      trails.push({ x0: preCasterTile.x, y0: preCasterTile.y, x1: aimWorld.x, y1: aimWorld.y, color: "#a5f3fc", ageMs: 0, durationMs: 340 });
      shockRings.push({ x: aimWorld.x, y: aimWorld.y, maxRadiusTiles: 1.05, color: "#67e8f9", ageMs: 0, durationMs: 280 });
    } else {
      if (profile.moveUser === "none") {
        trails.push({
          x0: preCasterTile.x,
          y0: preCasterTile.y,
          x1: aimWorld.x,
          y1: aimWorld.y,
          color: profile.element === "lightning" ? "#67e8f9" : profile.element === "fire" ? "#fb923c" : "#c084fc",
          ageMs: 0,
          durationMs: 360,
        });
      }
      shockRings.push({
        x: aimWorld.x,
        y: aimWorld.y,
        maxRadiusTiles: Math.max(1.2, profile.radiusTiles),
        color: profile.element === "lightning" ? "#67e8f9" : profile.element === "fire" ? "#fb923c" : "#fde047",
        ageMs: 0,
        durationMs: 360,
      });
    }

    const elem = profile.element ?? "physical";
    playBattleSample(elem === "lightning" ? "easyrpg-sound-thunder2" : elem === "ice" ? "easyrpg-sound-ice1" : elem === "fire" ? "easyrpg-sound-fire1" : "easyrpg-sound-sword1", 0.3);

    // 2) Resolve Damage + Multi-Part Piercing + Lock Shatter + Bowling + Magma Crystal Chain!
    const statPower = skill.effect.kind === "damage" && skill.effect.statistic === "mind" ? actor.mag : actor.atk;
    const comboMult = partners.length >= 2 ? 2.25 : partners.length === 1 ? 1.7 : 1.0;
    const perfectMult = isPerfect ? 1.3 : 1.0;
    const allHitIds = [...outcome.hitIds, ...outcome.waterChainIds];
    const hitEnemyObjs = enemies.filter((e) => outcome.hitIds.includes(e.id) && e.hp > 0);

    const displacements = computeSkillDisplacements({
      grid,
      config,
      profile,
      caster: { x: actor.x, y: actor.y },
      center: { x: primary.x, y: primary.y },
      hitUnits: hitEnemyObjs.map((e) => ({
        id: e.id,
        x: e.x,
        y: e.y,
        widthTiles: e.widthTiles,
        heightTiles: e.heightTiles,
        alive: true,
      })),
      allOccupied: [
        ...party.filter((p) => p.hp > 0).map((p) => ({ x: p.x, y: p.y })),
        ...livingEnemies().map((e) => ({ x: e.x, y: e.y })),
      ],
      allEnemies: spatialEnemies(),
    });

    for (const foeId of allHitIds) {
      const foe = enemies.find((e) => e.id === foeId);
      if (!foe || foe.hp <= 0) continue;
      const isWaterChained = outcome.waterChainIds.includes(foeId);
      const disp = displacements.find((d) => d.unitId === foeId);
      const posAdv = evaluatePositionalAdvantage({
        casterId: actor.id,
        caster: preCasterTile,
        target: { x: foe.x, y: foe.y },
        targetFacing: foe.facing,
        allies: [],
      });

      let baseDmg = Math.max(16, Math.round((skill.power * 1.85 + statPower * 1.25 - foe.def * 0.45) * comboMult * perfectMult * posAdv.damageMultiplier));
      if (foe.groggyTurns > 0) baseDmg = Math.round(baseDmg * 1.6);
      if (isWaterChained) baseDmg = Math.round(baseDmg * 0.85);
      if (disp?.wallSlam) baseDmg = Math.round(baseDmg * (1 + config.wallSlamBonusPercent / 100));
      if (disp?.lavaBurn) baseDmg += Math.max(45, Math.round(foe.maxHp * (config.lavaHazardPercent / 100)));

      if (posAdv.isBackstab) {
        pushPopup(foe.x, foe.y - 1.5, "🗡 BACK ATTACK! ×1.5", "#fde047");
      }

      flashSpriteTint(foe.sprite, 0xffffff, 140);

      if (foe.parts.length > 0 && !isWaterChained) {
        const hitPartIds = evaluateHitColossalParts({
          profile,
          caster: preCasterTile,
          primaryTarget: { id: primary.id, x: primary.x, y: primary.y, widthTiles: primary.widthTiles, heightTiles: primary.heightTiles, alive: true },
          boss: { id: foe.id, x: foe.x, y: foe.y, widthTiles: foe.widthTiles, heightTiles: foe.heightTiles, alive: true },
          parts: foe.parts,
          comboPartners: partners.map((p) => ({ x: p.x, y: p.y })),
          ...(outcome.blockedAtTile ? { blockedAtTile: outcome.blockedAtTile } : {}),
          ...(foe.id === primary.id ? { aimOverride: chosenAim.aimPt, ...(chosenAim.part ? { aimedPartId: chosenAim.part.partId } : {}) } : {}),
        });
        const hasActiveCoreShield = foe.parts.some((pt) => !pt.isCore && !pt.broken && pt.breakEffect === "shatterShield");
        const hadAnyShieldSpec = foe.parts.some((pt) => pt.breakEffect === "shatterShield");
        if (hitPartIds.length >= 2) {
          pushPopup(foe.x, foe.y - 3.2, `★ ${hitPartIds.length}부위 동시 관통!`, "#38bdf8");
        }
        let hullDmg = 0;
        hitPartIds.forEach((pid, pIdx) => {
          const part = foe.parts.find((pt) => pt.partId === pid);
          if (!part) return;
          if (part.isCore) {
            const coreMult = hasActiveCoreShield ? 0.3 : hadAnyShieldSpec ? 2.0 : 1.25;
            const coreDmg = Math.max(8, Math.round(baseDmg * coreMult));
            hullDmg += coreDmg;
            pushPopup(
              foe.x + part.offsetX,
              foe.y + part.offsetY,
              hasActiveCoreShield ? `🛡실드보호 -${coreDmg}` : `${part.label} -${coreDmg}`,
              hasActiveCoreShield ? "#94a3b8" : "#fde047",
            );
          } else {
            const snipeBonus = chosenAim.part?.partId === part.partId && profile.shape === "single" ? 1.35 : 0.92;
            const partDmg = Math.max(12, Math.round(baseDmg * snipeBonus));
            hullDmg += Math.round(partDmg * (hasActiveCoreShield ? 0.35 : 0.65));
            pushPopup(foe.x + part.offsetX, foe.y + part.offsetY, `${part.label} -${partDmg}`, "#bae6fd");
            if (!part.broken) {
              part.hp = Math.max(0, part.hp - partDmg);
              if (part.hp === 0) {
                part.broken = true;
                playBattleSample("easyrpg-sound-blow3", 0.34);
                spawnManaOrbNear(foe.x + Math.sign(part.offsetX) * 2, foe.y + 1, 1);
                if (part.breakEffect === "atkDown") {
                  foe.atk = Math.max(30, Math.round(foe.atk * 0.72));
                  pushPopup(foe.x + part.offsetX, foe.y + part.offsetY - 0.9, `💥 ${part.label} 파괴! (공격력↓)`, "#fb923c");
                } else if (part.breakEffect === "breathNarrow") {
                  foe.breathNarrowed = true;
                  pushPopup(foe.x + part.offsetX, foe.y + part.offsetY - 0.9, `💥 ${part.label} 파괴! (브레스 반감!)`, "#38bdf8");
                } else if (part.breakEffect === "stopRepair") {
                  pushPopup(foe.x + part.offsetX, foe.y + part.offsetY - 0.9, `💥 ${part.label} 파괴! (자가수리 영구 정지!)`, "#4ade80");
                } else if (part.breakEffect === "shatterShield") {
                  foe.def = Math.max(4, Math.round(foe.def * 0.45));
                  foe.groggyTurns = Math.max(foe.groggyTurns, 1);
                  setEnemyPose(foe, "groggy");
                  pushPopup(foe.x + part.offsetX, foe.y + part.offsetY - 0.9, `💥 ${part.label} 붕괴! (외장실드 해제·피해×2.0!)`, "#fde047");
                } else {
                  foe.groggyTurns = Math.max(foe.groggyTurns, 1);
                  foe.atb = Math.min(foe.atb, 18);
                  setEnemyPose(foe, "groggy");
                  pushPopup(foe.x + part.offsetX, foe.y + part.offsetY - 0.9, `💥 ${part.label} 파괴! (경직!)`, "#67e8f9");
                }
              }
            }
          }
          if (pIdx > 0) void scene.shakeScreen({ intensity: 4, durationMs: 100 });
        });
        foe.hp = Math.max(0, foe.hp - hullDmg);
      } else {
        foe.hp = Math.max(0, foe.hp - baseDmg);
        if (isWaterChained) {
          trails.push({ x0: primary.x, y0: primary.y, x1: foe.x, y1: foe.y, color: "#67e8f9", ageMs: 0, durationMs: 420 });
          pushPopup(foe.x, foe.y - 1.2, `⚡수면 감전 -${baseDmg}`, "#79e2ff");
        } else {
          pushPopup(foe.x, foe.y - 0.6, `-${baseDmg}`, partners.length > 0 || isPerfect ? "#ffe878" : "#ffffff");
        }
      }

      // Chrono-style Counter Stance Resolution (Masa & Mune / Nizbel):
      if (foe.hp > 0 && foe.counterStanceElement) {
        if (elem === foe.counterStanceElement || partners.length > 0) {
          foe.counterStanceElement = undefined;
          foe.groggyTurns = Math.max(foe.groggyTurns, 2);
          foe.atb = 10;
          setEnemyPose(foe, "groggy");
          playBattleSample("easyrpg-sound-flash1", 0.34);
          pushPopup(foe.x, foe.y - 2.0, "💥 반격 태세 파훼!! 대그로기!", "#67e8f9");
        } else if (elem === "physical") {
          const counterRaw = Math.max(26, Math.round(foe.atk * 0.92 - actor.def * 0.45));
          actor.hp = Math.max(1, actor.hp - counterRaw);
          playBattleSample("easyrpg-sound-blow3", 0.3);
          trails.push({ x0: foe.x, y0: foe.y, x1: actor.x, y1: actor.y, color: "#fb923c", ageMs: 0, durationMs: 420 });
          flashSpriteTint(actor.sprite, 0xff5555, 220);
          pushPopup(actor.x, actor.y - 1.0, `⚡반격 피격 -${counterRaw}!`, "#fb923c");
        }
      }

      setEnemyPose(foe, "hit");

      const lockBreakCount = 1 + posAdv.bonusLockBreaks + (isPerfect ? 1 : 0) + (profile.breaksCharge ? 1 : 0) + (partners.length > 0 ? 2 : 0);
      shatterEnemyLocks(foe, elem, lockBreakCount, Boolean(profile.breaksCharge || partners.length > 0 || posAdv.isBackstab || isPerfect));

      if (disp) {
        foe.x = disp.to.x;
        foe.y = disp.to.y;
        scene.tweens.add({
          targets: foe.sprite,
          x: footprintCenterPixelX(foe.x, foe.widthTiles, tileSize),
          y: (foe.y + 1) * tileSize,
          duration: 200,
          ease: "Quad.easeOut",
        });
        foe.sprite.setDepth(characterSpriteDepth(foe.y));
        if (disp.wallSlam) pushPopup(foe.x, foe.y - 1.2, `벽 격돌 +${config.wallSlamBonusPercent}%!`, "#ff9b72");
        if (disp.lavaBurn) pushPopup(foe.x, foe.y - 1.5, "🔥용암 화상!", "#ff6b4a");

        // Check if knocked enemy slammed into a Magma Crystal!
        for (const cry of magmaCrystals) {
          if (!cry.exploded && Math.hypot(foe.x - cry.x, foe.y - cry.y) <= 1.5) {
            detonateMagmaCrystal(cry);
          }
        }

        if (disp.collidedWithUnitId) {
          const victim = enemies.find((e) => e.id === disp.collidedWithUnitId && e.hp > 0);
          if (victim) {
            const bowlDmg = Math.max(32, Math.round(baseDmg * 0.58));
            foe.hp = Math.max(0, foe.hp - bowlDmg);
            victim.hp = Math.max(0, victim.hp - bowlDmg);
            foe.intentTargetId = undefined;
            victim.intentTargetId = undefined;
            foe.atb = Math.max(0, foe.atb - 35);
            victim.atb = Math.max(0, victim.atb - 35);
            playBattleSample("easyrpg-sound-blow3", 0.32);
            pushPopup((foe.x + victim.x) * 0.5, Math.min(foe.y, victim.y) - 1.4, `💥 당구 충돌! -${bowlDmg} (조준 캔슬!)`, "#facc15");
            spawnManaOrbNear(victim.x, victim.y + 1, 1);
            if (victim.hp <= 0) scene.tweens.add({ targets: victim.sprite, alpha: 0, duration: 360 });
          }
        }
      }

      if (foe.hp <= 0) {
        scene.tweens.add({ targets: foe.sprite, alpha: 0, duration: 360 });
      }
    }

    // Check if skill's direct AoE / Ray / Combo hit any Magma Crystal!
    for (const cry of magmaCrystals) {
      if (!cry.exploded && wouldSkillHitCrystal(cry, preCasterTile, primary, profile, partners, outcome.blockedAtTile)) {
        detonateMagmaCrystal(cry);
      }
    }

    void scene.shakeScreen({ intensity: partners.length > 0 || isPerfect ? 6 : 3, durationMs: 190 });

    if (restoreTwinCrossPositions) {
      await restoreTwinCrossPositions();
    }

    // Ally Resonance Link Follow-Up Strike (Physical Lunge + Slash)!
    if (partners.length === 0 && prePosAdv.linkedAllyIds.length > 0 && primary.hp > 0) {
      const linkAlly = party.find((p) => p.id === prePosAdv.linkedAllyIds[0] && p.hp > 0);
      if (linkAlly) {
        await new Promise<void>((res) => window.setTimeout(res, 140));
        const lDir = cardinalDirectionBetween(linkAlly.x, linkAlly.y, primary.x, primary.y, "up");
        const lHomeX = (linkAlly.x + 0.5) * tileSize, lHomeY = (linkAlly.y + 1) * tileSize;
        const lDx = aimWorld.x - linkAlly.x, lDy = aimWorld.y - linkAlly.y;
        const lLen = Math.max(1, Math.hypot(lDx, lDy));
        await animateUnitMove(scene, linkAlly.sprite, linkAlly.charset, lHomeX + (lDx / lLen) * 12, lHomeY + (lDy / lLen) * 12, 115, lDir);
        trails.push({ x0: linkAlly.x, y0: linkAlly.y, x1: aimWorld.x, y1: aimWorld.y, color: "#38bdf8", ageMs: 0, durationMs: 360 });
        playBattleSample("easyrpg-sound-sword1", 0.25);
        const linkDmg = Math.max(20, Math.round((linkAlly.atk + linkAlly.mag) * 0.78));
        primary.hp = Math.max(0, primary.hp - linkDmg);
        shatterEnemyLocks(primary, "arcane", 1, true);
        pushPopup(aimWorld.x, aimWorld.y - 0.8, `⚡${linkAlly.name} 협공! -${linkDmg}`, "#38bdf8");
        if (primary.hp <= 0) scene.tweens.add({ targets: primary.sprite, alpha: 0, duration: 360 });
        await animateUnitMove(scene, linkAlly.sprite, linkAlly.charset, lHomeX, lHomeY, 110, lDir);
      }
    }

    await new Promise<void>((res) => window.setTimeout(res, 310));

    for (const foe of livingEnemies()) {
      setEnemyPose(foe, foe.groggyTurns > 0 ? "groggy" : foe.charging ? "charge" : "idle_a");
    }

    uiPhase = { kind: "waiting" };
    renderPartyBox();
    renderCommandBox();
  }

  async function executeEnemyTurn(foe: EnemyCombatant): Promise<void> {
    if (foe.hp <= 0) return;
    uiPhase = { kind: "busy" };
    renderCommandBox();

    if (foe.groggyTurns > 0) {
      foe.groggyTurns -= 1;
      foe.atb = 0;
      pushPopup(foe.x, foe.y - 1, foe.groggyTurns === 0 ? "그로기 회복!" : "💫 그로기 행동불능!", "#a5d6ff");
      if (foe.groggyTurns === 0) setEnemyPose(foe, "idle_a");
      await new Promise<void>((res) => window.setTimeout(res, 280));
      uiPhase = { kind: "waiting" };
      return;
    }

    const aliveParty = party.filter((p) => p.hp > 0);
    if (aliveParty.length === 0) return;
    const target = aliveParty.find((p) => p.id === foe.intentTargetId) ?? aliveParty[Math.floor(Math.random() * aliveParty.length)]!;
    foe.intentTargetId = undefined;

    const fdx = target.x - foe.x, fdy = target.y - foe.y;
    foe.facing = Math.abs(fdx) > Math.abs(fdy) ? (fdx >= 0 ? "right" : "left") : (fdy >= 0 ? "down" : "up");

    const isColossal = foe.heightTiles >= 6 || foe.maxHp >= 900 || foe.parts.length > 0;
    foe.turnCount += 1;

    // ── 0) Dragon Tank Repair Module: Unbroken 'stopRepair' part heals Boss & Parts on its turn! ──
    const repairPart = foe.parts.find((pt) => !pt.isCore && !pt.broken && pt.breakEffect === "stopRepair");
    if (repairPart && foe.hp < foe.maxHp) {
      const healAmt = Math.max(45, Math.round(foe.maxHp * 0.12));
      foe.hp = Math.min(foe.maxHp, foe.hp + healAmt);
      for (const pt of foe.parts) {
        if (!pt.isCore && !pt.broken && pt.hp < pt.maxHp) {
          pt.hp = Math.min(pt.maxHp, pt.hp + Math.round(pt.maxHp * 0.25));
        }
      }
      shockRings.push({ x: foe.x + repairPart.offsetX, y: foe.y + repairPart.offsetY, maxRadiusTiles: 1.6, color: "#4ade80", ageMs: 0, durationMs: 420 });
      pushPopup(foe.x + repairPart.offsetX, foe.y + repairPart.offsetY - 0.7, `🔧 ${repairPart.label} 수리 가동! +${healAmt} HP`, "#4ade80");
    }

    // Also check inferred boss profile for charge/counter on ordinary bosses (e.g. enemy_dragon, enemy_stone_golem, enemy_slime_king)!
    const inferredBoss = inferOrdinaryMonsterBossProfile(foe.record, enemies.length === 1 || foe === enemies[0]);
    const breakerElem = inferredBoss?.counterBreakerElement;
    if (breakerElem && !foe.counterStanceElement && foe.turnCount % 2 === 1) {
      foe.counterStanceElement = breakerElem;
      setEnemyPose(foe, "idle_a");
      pushPopup(foe.x, foe.y - 1.8, `⚡ 반격 태세! (${elementBadgeIcon(breakerElem)} 약점)`, "#fb923c");
    }

    // ── A) Release Charged Boss Ultimate if Already Charging! ──
    if (foe.charging) {
      const ch = foe.charging;
      const brokenCount = ch.locks.filter((l) => l.broken).length;
      const weakenScale = Math.max(0.35, 1 - brokenCount * 0.22);
      foe.charging = undefined;
      foe.atb = 0;
      setEnemyPose(foe, "attack");
      topBanner.textContent = `💥 ${foe.name} 필살 『${ch.title}』 발동! [Z/클릭] 저스트 패링!`;
      const parried = await runTimingWindow("parry", target.x, target.y, 410);
      playBattleSample("easyrpg-sound-fire1", 0.36);
      void scene.shakeScreen({ intensity: 7, durationMs: 280 });
      shockRings.push({ x: ch.targetPoint.x, y: ch.targetPoint.y, maxRadiusTiles: 2.9, color: "#ef4444", ageMs: 0, durationMs: 460 });

      const coneHalfW = foe.breathNarrowed ? 1.3 : 2.5;
      for (const hero of aliveParty) {
        const blocked = config.terrainPhysics && Boolean(raycastWallBlock(grid, { x: foe.x, y: foe.y }, { x: hero.x, y: hero.y }));
        const inZone = ch.kind === "cone"
          ? Math.abs(hero.x - ch.targetPoint.x) <= coneHalfW && hero.y >= foe.y
          : Math.hypot(hero.x - ch.targetPoint.x, hero.y - ch.targetPoint.y) <= 2.6;
        if (blocked) {
          pushPopup(hero.x, hero.y - 0.6, "기둥 엄폐 회피!", "#7ee787");
          continue;
        }
        if (!inZone) {
          pushPopup(hero.x, hero.y - 0.6, "장판 이탈 회피!", "#8de4ff");
          continue;
        }
        const rawDmg = Math.max(36, Math.round(foe.atk * ch.powerMultiplier * weakenScale - hero.def * 0.55));
        const dmg = parried ? Math.max(12, Math.round(rawDmg * 0.28)) : hero.defending ? Math.round(rawDmg * 0.5) : rawDmg;
        hero.hp = Math.max(0, hero.hp - dmg);
        flashSpriteTint(hero.sprite, parried ? 0x67e8f9 : 0xff5555, 220);
        pushPopup(hero.x, hero.y - 0.6, parried ? `⚡PARRY! -${dmg}` : `-${dmg}!`, parried ? "#67e8f9" : "#ff7b72");
      }
      await new Promise<void>((res) => window.setTimeout(res, 420));
      setEnemyPose(foe, "idle_a");
      uiPhase = { kind: "waiting" };
      renderPartyBox();
      return;
    }

    // ── B) Colossal / Ordinary Boss Even Turns (Turn 2, 4...): Enter High-Stakes Elemental Lock Charge! ──
    if (isColossal && foe.turnCount % 2 === 0) {
      const authoredBoss = inferredBoss;
      const chargeTitle =
        authoredBoss?.chargeTitle
        ?? (foe.widthTiles >= 8 ? "심연 용암 브레스" : foe.heightTiles >= 6 ? "대지 분쇄 강타" : "암흑 파동 응축");
      const lockPool: FieldSkillElement[] =
        authoredBoss?.chargeLocks && authoredBoss.chargeLocks.length > 0
          ? authoredBoss.chargeLocks
          : foe.widthTiles >= 8
            ? ["physical", "ice", "lightning", "arcane"]
            : ["physical", "ice", "lightning"];
      foe.charging = {
        title: chargeTitle,
        kind: authoredBoss?.chargeKind ?? (foe.widthTiles >= 8 ? "cone" : "slam"),
        targetPoint: { x: target.x, y: target.y },
        powerMultiplier: 1.8,
        locks: lockPool.map((element) => ({ element, broken: false })),
      };
      // Set ATB to 54 so boss fires ~2 hero turns later unless broken or dodged!
      foe.atb = 54;
      setEnemyPose(foe, "charge");
      playBattleSample("easyrpg-sound-flash1", 0.26);
      topBanner.textContent = `⚠ ${foe.name} 『${chargeTitle}』 차징! 약점 자물쇠(🔒)를 깨거나 장판 밖으로 이동하세요!`;
      pushPopup(foe.x, foe.y - 2, `🔒 약점 락 ${lockPool.length}개 생성!`, "#fde047");
      renderBossPlate();
      await new Promise<void>((res) => window.setTimeout(res, 380));
      uiPhase = { kind: "waiting" };
      return;
    }

    // ── C) Colossal Boss Odd Turns (Turn 1, 3...): Immediate Aggressive Heavy Sweep (+ Fast Follow-Up Lock Charge at ATB 44!) ──
    if (isColossal) {
      foe.atb = 44;
      const sweepName = foe.widthTiles >= 8 ? "화염 발톱 휩쓸기" : foe.heightTiles >= 6 ? "거석 철퇴 횡타" : "사령 대검 참격";
      setEnemyPose(foe, "attack");
      const bossHomeX = footprintCenterPixelX(foe.x, foe.widthTiles, tileSize);
      const bossHomeY = (foe.y + 1) * tileSize;
      if (foe.charset && !foe.colossalFrames) {
        const stepDx = Math.max(-1.2, Math.min(1.2, (target.x - foe.x) * 0.45));
        const stepDy = Math.max(-1.2, Math.min(1.2, (target.y - foe.y) * 0.45));
        await animateUnitMove(
          scene,
          foe.sprite,
          foe.charset,
          bossHomeX + stepDx * tileSize,
          bossHomeY + stepDy * tileSize,
          175,
          foe.facing,
        );
      } else {
        const origY = foe.sprite.y;
        scene.tweens.add({ targets: foe.sprite, y: origY + 14, yoyo: true, duration: 190, ease: "Quad.easeOut" });
      }
      topBanner.textContent = `⚔ ${foe.name} 『${sweepName}』 기습! [Z/클릭] 저스트 패링!`;
      const parried = await runTimingWindow("parry", target.x, target.y, 400);

      playBattleSample("easyrpg-sound-blow3", 0.34);
      void scene.shakeScreen({ intensity: 5, durationMs: 220 });
      shockRings.push({ x: target.x, y: target.y, maxRadiusTiles: 2.2, color: "#f87171", ageMs: 0, durationMs: 380 });

      for (const hero of aliveParty) {
        if (Math.hypot(hero.x - target.x, hero.y - target.y) > 2.3) continue;
        trails.push({ x0: foe.x, y0: foe.y, x1: hero.x, y1: hero.y, color: "#fb7185", ageMs: 0, durationMs: 360 });
        const raw = Math.max(28, Math.round(foe.atk * 1.12 - hero.def * 0.55));
        if (parried) {
          const chip = Math.max(8, Math.round(raw * 0.25));
          hero.hp = Math.max(0, hero.hp - chip);
          hero.atb = Math.min(100, hero.atb + 24);
          flashSpriteTint(hero.sprite, 0x67e8f9, 180);
          pushPopup(hero.x, hero.y - 0.7, `⚡PARRY! -${chip}`, "#67e8f9");
        } else {
          const dmg = hero.defending ? Math.round(raw * 0.5) : raw;
          hero.hp = Math.max(0, hero.hp - dmg);
          flashSpriteTint(hero.sprite, 0xff5555, 220);
          pushPopup(hero.x, hero.y - 0.7, `-${dmg}!`, "#ff7b72");
        }
      }
      if (parried) {
        const counterDmg = Math.max(36, Math.round(target.atk * 1.15));
        foe.hp = Math.max(0, foe.hp - counterDmg);
        pushPopup(foe.x, foe.y - 1.5, `⚡반격 -${counterDmg}!`, "#fde047");
        if (foe.hp <= 0) scene.tweens.add({ targets: foe.sprite, alpha: 0, duration: 360 });
      }
      if (foe.hp > 0 && foe.charset && !foe.colossalFrames) {
        await animateUnitMove(scene, foe.sprite, foe.charset, bossHomeX, bossHomeY, 165, foe.facing);
        foe.sprite.setDepth(characterSpriteDepth(foe.y));
      } else {
        await new Promise<void>((res) => window.setTimeout(res, 360));
      }
      if (foe.hp > 0) setEnemyPose(foe, "idle_a");
      uiPhase = { kind: "waiting" };
      renderPartyBox();
      return;
    }

    // ── D) Standard / Agile Monster Full Melee Dash-In + Slash + Parry + Leap-Back! ──
    if (config.terrainPhysics) {
      const occ = occupiedBattleTiles();
      const flank = findFlankTileForLineOfSight(
        grid,
        { id: foe.id, x: foe.x, y: foe.y, widthTiles: foe.widthTiles, heightTiles: foe.heightTiles, alive: true },
        { x: target.x, y: target.y },
        occ,
      );
      if (flank) {
        foe.x = flank.x;
        foe.y = flank.y;
        foe.facing = cardinalDirectionBetween(flank.x, flank.y, target.x, target.y, "down");
        await animateUnitMove(scene, foe.sprite, foe.charset, footprintCenterPixelX(flank.x, foe.widthTiles, tileSize), (flank.y + 1) * tileSize, 170, foe.facing);
        foe.sprite.setDepth(characterSpriteDepth(foe.y));
      }
    }

    foe.atb = 0;
    foe.facing = cardinalDirectionBetween(foe.x, foe.y, target.x, target.y, foe.facing);
    const homePxX = footprintCenterPixelX(foe.x, foe.widthTiles, tileSize);
    const homePxY = (foe.y + 1) * tileSize;
    const blocked = config.terrainPhysics && Boolean(raycastWallBlock(grid, { x: foe.x, y: foe.y }, { x: target.x, y: target.y }));

    if (blocked) {
      playBattleSample("easyrpg-sound-wall1", 0.25);
      trails.push({ x0: foe.x, y0: foe.y, x1: target.x, y1: target.y, color: "#94a3b8", ageMs: 0, durationMs: 300 });
      pushPopup(target.x, target.y - 0.6, "기둥 엄폐 방어!", "#7ee787");
      await new Promise<void>((res) => window.setTimeout(res, 260));
      uiPhase = { kind: "waiting" };
      renderPartyBox();
      return;
    }

    const rangedSpec = isOrdinaryRangedEnemy(project, foe.record);
    if (rangedSpec.ranged) {
      setEnemyPose(foe, "attack");
      playBattleSample("easyrpg-sound-wind8", 0.26);
      trails.push({ x0: foe.x, y0: foe.y, x1: target.x, y1: target.y, color: rangedSpec.color, ageMs: 0, durationMs: 440 });
      topBanner.textContent = `🏹 ${foe.name} 『${rangedSpec.label}』 조준 사격 ➔ ${target.name}! [Z/클릭] 저스트 패링!`;
    } else {
      // Physically sprint right up to the hero's face with 4-way field chipset walk cycle!
      setEnemyPose(foe, "attack");
      const rushPxX = (target.x + 0.5) * tileSize;
      const rushPxY = (target.y + 0.35) * tileSize;
      trails.push({ x0: foe.x, y0: foe.y, x1: target.x, y1: target.y - 0.6, color: "#fb7185", ageMs: 0, durationMs: 380 });
      playBattleSample("easyrpg-sound-wind8", 0.24);
      await animateUnitMove(scene, foe.sprite, foe.charset, rushPxX, rushPxY, 210, foe.facing);
      foe.sprite.setDepth(characterSpriteDepth(target.y) + 1);
      topBanner.textContent = `⚔ ${foe.name} 돌격 ➔ ${target.name}! 지금 [Z/클릭] 저스트 패링!`;
    }
    const parried = await runTimingWindow("parry", target.x, target.y, 390);

    playBattleSample("easyrpg-sound-blow3", 0.3);
    void scene.shakeScreen({ intensity: 4, durationMs: 170 });
    shockRings.push({ x: target.x, y: target.y, maxRadiusTiles: 1.35, color: parried ? "#67e8f9" : "#ef4444", ageMs: 0, durationMs: 300 });

    if (parried) {
      const chipDmg = Math.max(6, Math.round((foe.atk * 1.12 - target.def * 0.55) * 0.24));
      target.hp = Math.max(0, target.hp - chipDmg);
      target.atb = Math.min(100, target.atb + 28);
      const counterDmg = Math.max(34, Math.round(target.atk * 1.15));
      foe.hp = Math.max(0, foe.hp - counterDmg);
      flashSpriteTint(target.sprite, 0x67e8f9, 170);
      flashSpriteTint(foe.sprite, 0xfde047, 200);
      trails.push({ x0: target.x, y0: target.y, x1: foe.x, y1: foe.y, color: "#67e8f9", ageMs: 0, durationMs: 340 });
      pushPopup(target.x, target.y - 0.8, `⚡JUST PARRY! (-${chipDmg})`, "#67e8f9");
      pushPopup(foe.x, foe.y - 0.8, `카운터 -${counterDmg}!`, "#fde047");
      if (foe.hp <= 0) scene.tweens.add({ targets: foe.sprite, alpha: 0, duration: 360 });
    } else {
      const raw = Math.max(24, Math.round(foe.atk * 1.15 - target.def * 0.55));
      const dmg = target.defending ? Math.round(raw * 0.5) : raw;
      target.hp = Math.max(0, target.hp - dmg);
      flashSpriteTint(target.sprite, 0xff5555, 220);
      pushPopup(target.x, target.y - 0.6, `-${dmg}!`, "#ff7b72");
    }

    // Leap back to monster's tactical tile if still alive!
    if (foe.hp > 0) {
      if (!rangedSpec.ranged) {
        await animateUnitMove(scene, foe.sprite, foe.charset, homePxX, homePxY, 175, foe.facing);
        foe.sprite.setDepth(characterSpriteDepth(foe.y));
      }
      setEnemyPose(foe, "idle_a");
    } else {
      await new Promise<void>((res) => window.setTimeout(res, 220));
    }

    uiPhase = { kind: "waiting" };
    renderPartyBox();
  }

  // ── 4. Tactical Canvas Renderer (Synced to Live Phaser Camera!) ──
  function tileToOverlayPx(tx: number, ty: number): { sx: number; sy: number; scaleX: number; scaleY: number } | undefined {
    const view = scene.cameras?.main?.worldView;
    const gameCanvas = scene.game.canvas;
    if (!view || !gameCanvas || view.width <= 0 || view.height <= 0) return undefined;
    const hostRect = overlayRoot.getBoundingClientRect();
    const cRect = gameCanvas.getBoundingClientRect();
    if (hostRect.width <= 0 || cRect.width <= 0) return undefined;
    const wx = (tx + 0.5) * tileSize;
    const wy = (ty + 0.5) * tileSize;
    const fx = (wx - view.x) / view.width;
    const fy = (wy - view.y) / view.height;
    return {
      sx: (cRect.left - hostRect.left) + fx * cRect.width,
      sy: (cRect.top - hostRect.top) + fy * cRect.height,
      scaleX: (tileSize / view.width) * cRect.width,
      scaleY: (tileSize / view.height) * cRect.height,
    };
  }

  function renderTacticalCanvas(): void {
    syncOverlayToCanvas();
    const rect = overlayRoot.getBoundingClientRect();
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    const cssW = Math.max(1, Math.round(rect.width));
    const cssH = Math.max(1, Math.round(rect.height));
    const bufW = Math.round(cssW * dpr);
    const bufH = Math.round(cssH * dpr);
    if (tacCanvas.width !== bufW || tacCanvas.height !== bufH) {
      tacCanvas.width = bufW;
      tacCanvas.height = bufH;
    }
    const ctx = tacCanvas.getContext("2d");
    if (!ctx) return;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, cssW, cssH);

    // 0-A) Volatile Magma Crystals (`🔥폭뢰` — Explodes when hit by AoE/Ray/Knockback!)
    for (const cry of magmaCrystals) {
      if (cry.exploded) continue;
      const cPt = tileToOverlayPx(cry.x, cry.y);
      if (!cPt) continue;
      const pulse = 0.9 + 0.16 * Math.sin(performance.now() * 0.008 + cry.pulsePhase);
      ctx.save();
      ctx.fillStyle = "rgba(249, 115, 22, 0.28)";
      ctx.beginPath();
      ctx.arc(cPt.sx, cPt.sy, 13 * pulse, 0, Math.PI * 2);
      ctx.fill();

      // Faceted crimson crystal polygon
      ctx.fillStyle = "#ef4444";
      ctx.strokeStyle = "#fde047";
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.moveTo(cPt.sx, cPt.sy - 10);
      ctx.lineTo(cPt.sx + 7, cPt.sy - 2);
      ctx.lineTo(cPt.sx + 4, cPt.sy + 7);
      ctx.lineTo(cPt.sx - 4, cPt.sy + 7);
      ctx.lineTo(cPt.sx - 7, cPt.sy - 2);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();

      ctx.font = "bold 9px sans-serif";
      ctx.fillStyle = "#fed7aa";
      ctx.fillText("🔥폭뢰", cPt.sx - 13, cPt.sy - 13);
      ctx.restore();
    }

    // 0-B) Field Mana Orbs
    for (const orb of manaOrbs) {
      const oPt = tileToOverlayPx(orb.x, orb.y);
      if (!oPt) continue;
      const bob = Math.sin(performance.now() * 0.006 + orb.pulsePhase) * 3.5;
      ctx.save();
      ctx.fillStyle = "rgba(56, 189, 248, 0.25)";
      ctx.beginPath();
      ctx.arc(oPt.sx, oPt.sy + bob, 11, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "#67e8f9";
      ctx.strokeStyle = "#e0f2fe";
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.arc(oPt.sx, oPt.sy + bob, 6, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.font = "bold 9px sans-serif";
      ctx.fillStyle = "#bae6fd";
      ctx.fillText("✦MP", oPt.sx - 10, oPt.sy + bob - 9);
      ctx.restore();
    }

    // 0-C) Active Turn Hero Pulsing Ground Ring + Ally Resonance Link Tethers + Party Name Micro-Tags
    for (let idx = 0; idx < party.length; idx += 1) {
      const p = party[idx]!;
      if (p.hp <= 0) continue;
      const isAct = (uiPhase.kind === "rootCommand" || uiPhase.kind === "skillMenu" || uiPhase.kind === "moveSelect" || uiPhase.kind === "targetSelect")
        && uiPhase.actorIdx === idx;
      const drawPos = isAct && uiPhase.kind === "moveSelect" ? uiPhase.cursorTile : { x: p.x, y: p.y };
      const pPt = tileToOverlayPx(drawPos.x, drawPos.y);
      if (!pPt) continue;

      if (isAct) {
        const pulse = 0.88 + 0.14 * Math.sin(performance.now() * 0.007);
        ctx.save();
        ctx.strokeStyle = "rgba(250, 204, 21, 0.92)";
        ctx.fillStyle = "rgba(250, 204, 21, 0.18)";
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.ellipse(pPt.sx, pPt.sy + pPt.scaleY * 0.25, pPt.scaleX * 0.62 * pulse, pPt.scaleY * 0.36 * pulse, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();

        for (const ally of party) {
          if (ally.id === p.id || ally.hp <= 0) continue;
          if (Math.hypot(ally.x - drawPos.x, ally.y - drawPos.y) <= 1.75) {
            const alPt = tileToOverlayPx(ally.x, ally.y);
            if (alPt) {
              ctx.strokeStyle = "rgba(56, 189, 248, 0.88)";
              ctx.lineWidth = 2.2;
              ctx.setLineDash([4, 3]);
              ctx.beginPath();
              ctx.moveTo(pPt.sx, pPt.sy);
              ctx.lineTo(alPt.sx, alPt.sy);
              ctx.stroke();
            }
          }
        }
        ctx.restore();
      }
    }

    // 0-D) Enemy Intent Sniper Lines & Colossal Multi-Part Weakpoints
    for (const foe of livingEnemies()) {
      const fPt = tileToOverlayPx(foe.x, foe.y);
      if (!fPt) continue;
      if (foe.intentTargetId && !foe.charging && foe.groggyTurns === 0) {
        const tgtHero = party.find((p) => p.id === foe.intentTargetId && p.hp > 0);
        const hPt = tgtHero ? tileToOverlayPx(tgtHero.x, tgtHero.y) : undefined;
        if (hPt) {
          ctx.save();
          ctx.strokeStyle = foe.atb >= 80 ? "rgba(251, 146, 60, 0.85)" : "rgba(248, 113, 113, 0.58)";
          ctx.lineWidth = foe.atb >= 80 ? 2.2 : 1.5;
          ctx.setLineDash([4, 4]);
          ctx.beginPath();
          ctx.moveTo(fPt.sx, fPt.sy);
          ctx.lineTo(hPt.sx, hPt.sy);
          ctx.stroke();
          ctx.restore();
        }
      }

      for (const pt of foe.parts) {
        if (pt.broken) continue;
        const pScreen = tileToOverlayPx(foe.x + pt.offsetX, foe.y + pt.offsetY);
        if (!pScreen) continue;
        ctx.save();
        ctx.translate(pScreen.sx, pScreen.sy);
        ctx.rotate(Math.PI / 4);
        ctx.fillStyle = pt.isCore ? "rgba(250, 204, 21, 0.35)" : "rgba(56, 189, 248, 0.28)";
        ctx.strokeStyle = pt.isCore ? "#fde047" : "#7dd3fc";
        ctx.lineWidth = 1.8;
        ctx.fillRect(-6, -6, 12, 12);
        ctx.strokeRect(-6, -6, 12, 12);
        ctx.restore();
      }
    }

    // 1) Boss Telegraph Red Danger Zone
    for (const foe of livingEnemies()) {
      if (!foe.charging) continue;
      const fPt = tileToOverlayPx(foe.x, foe.y);
      const tPt = tileToOverlayPx(foe.charging.targetPoint.x, foe.charging.targetPoint.y);
      if (!fPt || !tPt) continue;
      ctx.save();
      ctx.fillStyle = "rgba(239, 68, 68, 0.24)";
      ctx.strokeStyle = "rgba(253, 186, 116, 0.9)";
      ctx.lineWidth = 2;
      ctx.setLineDash([6, 4]);
      if (foe.charging.kind === "cone") {
        ctx.beginPath();
        ctx.moveTo(fPt.sx, fPt.sy);
        ctx.lineTo(tPt.sx - fPt.scaleX * 2.5, tPt.sy + fPt.scaleY * 1.6);
        ctx.lineTo(tPt.sx + fPt.scaleX * 2.5, tPt.sy + fPt.scaleY * 1.6);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
      } else {
        ctx.beginPath();
        ctx.ellipse(tPt.sx, tPt.sy, fPt.scaleX * 2.6, fPt.scaleY * 2.1, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      }
      ctx.restore();
    }

    // 2) Non-Colossal Enemy Overhead HP + Live ATB Micro-Bars (Bound to LIVE Sprite World Coordinates so dashes stay synced!)
    for (const foe of livingEnemies()) {
      if (foe.heightTiles >= 6) continue;
      const liveTileX = foe.sprite.active ? foe.sprite.x / tileSize - 0.5 : foe.x;
      const liveTileY = foe.sprite.active ? foe.sprite.y / tileSize - 1 : foe.y;
      const topTileY = liveTileY - Math.max(1.25, foe.heightTiles * 0.85);
      const pt = tileToOverlayPx(liveTileX, topTileY);
      if (!pt) continue;
      const bw = 46;
      ctx.fillStyle = "rgba(10, 15, 30, 0.88)";
      ctx.fillRect(pt.sx - bw / 2 - 1, pt.sy - 11, bw + 2, 10);
      ctx.fillStyle = foe.groggyTurns > 0 ? "#38bdf8" : "#ef4444";
      ctx.fillRect(pt.sx - bw / 2, pt.sy - 10, Math.max(0, (foe.hp / foe.maxHp) * bw), 4.5);
      ctx.fillStyle = foe.atb >= 80 ? "#fde047" : "#fb923c";
      ctx.fillRect(pt.sx - bw / 2, pt.sy - 4.5, Math.max(0, (Math.min(100, foe.atb) / 100) * bw), 2.5);
    }

    // 3) Move Selection Reachable Blue Tiles (Preset ② & ③)
    if (uiPhase.kind === "moveSelect") {
      for (const tile of uiPhase.tiles) {
        const pt = tileToOverlayPx(tile.x, tile.y);
        if (!pt) continue;
        const isCur = tile.x === uiPhase.cursorTile.x && tile.y === uiPhase.cursorTile.y;
        ctx.fillStyle = isCur ? "rgba(255, 232, 112, 0.45)" : "rgba(72, 184, 255, 0.26)";
        ctx.strokeStyle = isCur ? "#ffe878" : "rgba(130, 220, 255, 0.85)";
        ctx.lineWidth = isCur ? 2.5 : 1.2;
        ctx.fillRect(pt.sx - pt.scaleX * 0.46, pt.sy - pt.scaleY * 0.46, pt.scaleX * 0.92, pt.scaleY * 0.92);
        ctx.strokeRect(pt.sx - pt.scaleX * 0.46, pt.sy - pt.scaleY * 0.46, pt.scaleX * 0.92, pt.scaleY * 0.92);
      }
    }

    // 4) Live Skill AoE Geometry Preview + Crystal Detonation Preview!
    if (uiPhase.kind === "targetSelect") {
      const actor = party[uiPhase.actorIdx]!;
      const choices = buildAimChoices();
      const chosenAim = choices[uiPhase.targetIdx] ?? choices[0];
      const target = chosenAim?.foe;
      if (target && chosenAim) {
        const comboIds = (uiPhase.skill.comboActorIds?.length ?? 0) >= 2 ? uiPhase.skill.comboActorIds! : [actor.id];
        const partners = comboIds
          .filter((id) => id !== actor.id)
          .map((id) => party.find((p) => p.id === id))
          .filter((p): p is PartyCombatant => Boolean(p && p.hp > 0));
        const preview = evaluateFieldSkillTargets({
          grid,
          config,
          profile: uiPhase.profile,
          caster: { x: actor.x, y: actor.y },
          primaryTarget: { id: target.id, x: target.x, y: target.y, widthTiles: target.widthTiles, heightTiles: target.heightTiles, alive: true },
          enemies: spatialEnemies(),
          comboPartners: partners.map((p) => ({ x: p.x, y: p.y })),
          aimOverride: chosenAim.aimPt,
        });
        const aimTile = chosenAim.aimPt;
        const cPt = tileToOverlayPx(actor.x, actor.y);
        const tPt = tileToOverlayPx(aimTile.x, aimTile.y);
        if (cPt && tPt) {
          ctx.save();
          ctx.setLineDash([6, 4]);
          if (uiPhase.profile.comboZone === "triangle" && partners.length >= 2) {
            const p1 = tileToOverlayPx(partners[0]!.x, partners[0]!.y);
            const p2 = tileToOverlayPx(partners[1]!.x, partners[1]!.y);
            if (p1 && p2) {
              ctx.fillStyle = "rgba(88, 224, 255, 0.24)";
              ctx.strokeStyle = "#9ef0ff";
              ctx.lineWidth = 2.5;
              ctx.beginPath();
              ctx.moveTo(cPt.sx, cPt.sy);
              ctx.lineTo(p1.sx, p1.sy);
              ctx.lineTo(p2.sx, p2.sy);
              ctx.closePath();
              ctx.fill();
              ctx.stroke();
            }
          } else if (uiPhase.profile.comboZone === "cross" && partners.length >= 1) {
            const spanPxX = Math.max(1.85, uiPhase.profile.radiusTiles * 1.15) * cPt.scaleX;
            const spanPxY = Math.max(1.85, uiPhase.profile.radiusTiles * 1.15) * cPt.scaleY;
            ctx.setLineDash([]);
            ctx.strokeStyle = "rgba(250, 204, 21, 0.32)";
            ctx.lineWidth = Math.max(14, uiPhase.profile.radiusTiles * cPt.scaleX * 0.72);
            ctx.beginPath();
            ctx.moveTo(tPt.sx - spanPxX, tPt.sy + spanPxY);
            ctx.lineTo(tPt.sx + spanPxX, tPt.sy - spanPxY);
            ctx.moveTo(tPt.sx + spanPxX, tPt.sy + spanPxY);
            ctx.lineTo(tPt.sx - spanPxX, tPt.sy - spanPxY);
            ctx.stroke();
            ctx.setLineDash([6, 4]);
            ctx.strokeStyle = "#fef08a";
            ctx.lineWidth = 2.6;
            ctx.beginPath();
            ctx.moveTo(tPt.sx - spanPxX, tPt.sy + spanPxY);
            ctx.lineTo(tPt.sx + spanPxX, tPt.sy - spanPxY);
            ctx.stroke();
            ctx.strokeStyle = "#67e8f9";
            ctx.beginPath();
            ctx.moveTo(tPt.sx + spanPxX, tPt.sy + spanPxY);
            ctx.lineTo(tPt.sx - spanPxX, tPt.sy - spanPxY);
            ctx.stroke();
          } else if (uiPhase.profile.comboZone === "betweenLine" && partners.length >= 1) {
            const p1 = tileToOverlayPx(partners[0]!.x, partners[0]!.y);
            if (p1) {
              // Draw glowing Twin-Cross Laser Band (caster <-> partner & converging on target)!
              ctx.setLineDash([]);
              ctx.strokeStyle = "rgba(250, 204, 21, 0.34)";
              ctx.lineWidth = Math.max(14, uiPhase.profile.radiusTiles * cPt.scaleX * 0.8);
              ctx.beginPath();
              ctx.moveTo(cPt.sx, cPt.sy);
              ctx.lineTo(tPt.sx, tPt.sy);
              ctx.moveTo(p1.sx, p1.sy);
              ctx.lineTo(tPt.sx, tPt.sy);
              ctx.moveTo(cPt.sx, cPt.sy);
              ctx.lineTo(p1.sx, p1.sy);
              ctx.stroke();

              ctx.setLineDash([6, 4]);
              ctx.strokeStyle = "#fef08a";
              ctx.lineWidth = 2.4;
              ctx.beginPath();
              ctx.moveTo(cPt.sx, cPt.sy);
              ctx.lineTo(tPt.sx, tPt.sy);
              ctx.moveTo(p1.sx, p1.sy);
              ctx.lineTo(tPt.sx, tPt.sy);
              ctx.moveTo(cPt.sx, cPt.sy);
              ctx.lineTo(p1.sx, p1.sy);
              ctx.stroke();
            }
          } else if (uiPhase.profile.shape === "ray") {
            const dx = tPt.sx - cPt.sx, dy = tPt.sy - cPt.sy;
            const len = Math.max(1, Math.hypot(dx, dy));
            const endPt = preview.blockedAtTile ? tileToOverlayPx(preview.blockedAtTile.x, preview.blockedAtTile.y) : undefined;
            const ex = endPt ? endPt.sx : cPt.sx + (dx / len) * cPt.scaleX * uiPhase.profile.rangeTiles;
            const ey = endPt ? endPt.sy : cPt.sy + (dy / len) * cPt.scaleY * uiPhase.profile.rangeTiles;
            ctx.strokeStyle = "rgba(124, 236, 255, 0.9)";
            ctx.lineWidth = Math.max(14, uiPhase.profile.radiusTiles * 1.16 * cPt.scaleX);
            ctx.globalAlpha = 0.32;
            ctx.setLineDash([]);
            ctx.beginPath();
            ctx.moveTo(cPt.sx, cPt.sy);
            ctx.lineTo(ex, ey);
            ctx.stroke();
            ctx.globalAlpha = 1.0;
            ctx.lineWidth = 2;
            ctx.setLineDash([5, 4]);
            ctx.beginPath();
            ctx.moveTo(cPt.sx, cPt.sy);
            ctx.lineTo(ex, ey);
            ctx.stroke();
          } else if (uiPhase.profile.shape === "targetCircle" || uiPhase.profile.shape === "selfCircle") {
            const center = uiPhase.profile.shape === "selfCircle" ? cPt : tPt;
            ctx.fillStyle = "rgba(255, 168, 56, 0.24)";
            ctx.strokeStyle = "#ffd066";
            ctx.lineWidth = 2;
            ctx.beginPath();
            ctx.ellipse(center.sx, center.sy, cPt.scaleX * uiPhase.profile.radiusTiles, cPt.scaleY * uiPhase.profile.radiusTiles * 0.82, 0, 0, Math.PI * 2);
            ctx.fill();
            ctx.stroke();
          }

          // Highlight ⚡Water-Chained Lightning Targets across Conductive Water!
          if (preview.waterChainIds.length > 0) {
            ctx.setLineDash([4, 3]);
            ctx.strokeStyle = "#67e8f9";
            ctx.lineWidth = 2.4;
            for (const cid of preview.waterChainIds) {
              const cFoe = enemies.find((e) => e.id === cid && e.hp > 0);
              const chPt = cFoe ? tileToOverlayPx(cFoe.x, cFoe.y) : undefined;
              if (chPt) {
                ctx.beginPath();
                ctx.moveTo(tPt.sx, tPt.sy);
                ctx.lineTo(chPt.sx, chPt.sy);
                ctx.stroke();

                ctx.setLineDash([]);
                ctx.fillStyle = "rgba(103, 232, 249, 0.24)";
                ctx.beginPath();
                ctx.ellipse(chPt.sx, chPt.sy, chPt.scaleX * 0.85, chPt.scaleY * 0.72, 0, 0, Math.PI * 2);
                ctx.fill();
                ctx.stroke();
                ctx.setLineDash([4, 3]);
              }
            }
            ctx.setLineDash([]);
          }

          // Highlight triggered Magma Crystal Blast Zone!
          let hitsCrystal = false;
          for (const cry of magmaCrystals) {
            if (!cry.exploded && wouldSkillHitCrystal(cry, { x: actor.x, y: actor.y }, target, uiPhase.profile, partners, preview.blockedAtTile)) {
              hitsCrystal = true;
              const crPt = tileToOverlayPx(cry.x, cry.y);
              if (crPt) {
                ctx.strokeStyle = "#fb923c";
                ctx.fillStyle = "rgba(249, 115, 22, 0.22)";
                ctx.lineWidth = 2;
                ctx.beginPath();
                ctx.ellipse(crPt.sx, crPt.sy, crPt.scaleX * 2.5, crPt.scaleY * 2.1, 0, 0, Math.PI * 2);
                ctx.fill();
                ctx.stroke();
              }
            }
          }

          const posAdv = evaluatePositionalAdvantage({
            casterId: actor.id,
            caster: { x: actor.x, y: actor.y },
            target: { x: target.x, y: target.y },
            targetFacing: target.facing,
            allies: party.map((p) => ({ id: p.id, x: p.x, y: p.y, alive: p.hp > 0 })),
          });
          const hitParts = target.parts.length > 0
            ? evaluateHitColossalParts({
                profile: uiPhase.profile,
                caster: { x: actor.x, y: actor.y },
                primaryTarget: { id: target.id, x: target.x, y: target.y, widthTiles: target.widthTiles, heightTiles: target.heightTiles, alive: true },
                boss: { id: target.id, x: target.x, y: target.y, widthTiles: target.widthTiles, heightTiles: target.heightTiles, alive: true },
                parts: target.parts,
                comboPartners: partners.map((p) => ({ x: p.x, y: p.y })),
                ...(preview.blockedAtTile ? { blockedAtTile: preview.blockedAtTile } : {}),
                aimOverride: chosenAim.aimPt,
                ...(chosenAim.part ? { aimedPartId: chosenAim.part.partId } : {}),
              })
            : [];

          for (const pid of hitParts) {
            const part = target.parts.find((pt) => pt.partId === pid);
            const pScreen = part ? tileToOverlayPx(target.x + part.offsetX, target.y + part.offsetY) : undefined;
            if (pScreen) {
              ctx.setLineDash([]);
              ctx.strokeStyle = "#fef08a";
              ctx.lineWidth = 2.5;
              ctx.beginPath();
              ctx.arc(pScreen.sx, pScreen.sy, 13, 0, Math.PI * 2);
              ctx.stroke();
            }
          }

          const totalHits = preview.hitIds.length + preview.waterChainIds.length;
          const bonusTags: string[] = [];
          if (hitParts.length >= 2) bonusTags.push(`★${hitParts.length}부위 관통`);
          if (hitsCrystal) bonusTags.push("💥폭뢰유폭");
          if (posAdv.isBackstab) bonusTags.push("🗡백어택×1.5");
          if (posAdv.linkedAllyIds.length > 0 && partners.length === 0) bonusTags.push("🔗협공");
          if (preview.waterChainIds.length > 0) bonusTags.push("⚡수면감전");

          const badgeTxt = preview.blockedAtTile && totalHits === 0
            ? "✖ 기둥 차폐됨!"
            : `${totalHits} HIT${bonusTags.length > 0 ? " · " + bonusTags.join(" · ") : ""}`;
          ctx.setLineDash([]);
          ctx.font = "bold 11.5px sans-serif";
          const tw = ctx.measureText(badgeTxt).width;
          ctx.fillStyle = "rgba(9, 14, 32, 0.92)";
          ctx.fillRect(tPt.sx - tw / 2 - 8, tPt.sy - 42, tw + 16, 20);
          ctx.strokeStyle = totalHits > 0 ? "#fde047" : "#f87171";
          ctx.lineWidth = 1.4;
          ctx.strokeRect(tPt.sx - tw / 2 - 8, tPt.sy - 42, tw + 16, 20);
          ctx.fillStyle = totalHits > 0 ? "#fef08a" : "#fca5a5";
          ctx.fillText(badgeTxt, tPt.sx - tw / 2, tPt.sy - 28);
          ctx.restore();
        }
      }
    }

    // 4-B) Interactive Shrinking Just-Timing / Parry Ring
    if (activeTimingPrompt) {
      const rPt = tileToOverlayPx(activeTimingPrompt.targetX, activeTimingPrompt.targetY);
      if (rPt) {
        const elapsed = performance.now() - activeTimingPrompt.startedAt;
        const progress = Math.max(0, Math.min(1, elapsed / activeTimingPrompt.durationMs));
        const outerR = 46 - progress * 30;
        const isSweet = progress >= 0.24;
        ctx.save();
        ctx.strokeStyle = activeTimingPrompt.mode === "parry" ? "rgba(103, 232, 249, 0.92)" : "rgba(250, 204, 21, 0.92)";
        ctx.lineWidth = 2.5;
        ctx.beginPath();
        ctx.arc(rPt.sx, rPt.sy, 16, 0, Math.PI * 2);
        ctx.stroke();

        ctx.strokeStyle = activeTimingPrompt.resolved === "perfect"
          ? "#4ade80"
          : isSweet
            ? "#fef08a"
            : "#cbd5e1";
        ctx.lineWidth = isSweet ? 3.5 : 2;
        ctx.beginPath();
        ctx.arc(rPt.sx, rPt.sy, Math.max(12, outerR), 0, Math.PI * 2);
        ctx.stroke();

        const lbl = activeTimingPrompt.mode === "parry" ? "⚡ 패링 [Z/클릭!]" : "★ 타이밍 [Z/클릭!]";
        ctx.font = "bold 11px sans-serif";
        const w = ctx.measureText(lbl).width;
        ctx.fillStyle = "rgba(9, 14, 32, 0.92)";
        ctx.fillRect(rPt.sx - w / 2 - 6, rPt.sy + 22, w + 12, 18);
        ctx.fillStyle = activeTimingPrompt.mode === "parry" ? "#67e8f9" : "#fef08a";
        ctx.fillText(lbl, rPt.sx - w / 2, rPt.sy + 35);
        ctx.restore();
      }
    }

    // 5) Expanding Impact Shockwave Rings, Slash Trails & Floating Popups
    for (const sr of shockRings) {
      const pt = tileToOverlayPx(sr.x, sr.y);
      if (!pt) continue;
      const t = Math.max(0, Math.min(1, sr.ageMs / sr.durationMs));
      ctx.save();
      ctx.strokeStyle = sr.color;
      ctx.globalAlpha = 1 - t;
      ctx.lineWidth = 4 * (1 - t * 0.6);
      ctx.beginPath();
      ctx.ellipse(pt.sx, pt.sy, pt.scaleX * sr.maxRadiusTiles * t, pt.scaleY * sr.maxRadiusTiles * 0.8 * t, 0, 0, Math.PI * 2);
      ctx.stroke();
      ctx.restore();
    }

    for (const tr of trails) {
      const p0 = tileToOverlayPx(tr.x0, tr.y0);
      const p1 = tileToOverlayPx(tr.x1, tr.y1);
      if (!p0 || !p1) continue;
      const alpha = Math.max(0, 1 - tr.ageMs / tr.durationMs);
      ctx.save();
      ctx.strokeStyle = tr.color;
      ctx.globalAlpha = alpha;
      ctx.lineWidth = 5;
      ctx.beginPath();
      ctx.moveTo(p0.sx, p0.sy);
      ctx.lineTo(p1.sx, p1.sy);
      ctx.stroke();
      ctx.restore();
    }

    for (const pop of popups) {
      const pt = tileToOverlayPx(pop.x, pop.y);
      if (!pt) continue;
      const lift = (pop.ageMs / pop.durationMs) * 26;
      const alpha = Math.min(1, 2.2 * (1 - pop.ageMs / pop.durationMs));
      ctx.save();
      ctx.globalAlpha = Math.max(0, alpha);
      ctx.font = "bold 12.5px 'Pretendard', sans-serif";
      const tw = ctx.measureText(pop.text).width;
      ctx.fillStyle = "rgba(7, 11, 24, 0.92)";
      ctx.fillRect(pt.sx - tw / 2 - 6, pt.sy - 24 - lift, tw + 12, 18);
      ctx.strokeStyle = "rgba(0, 0, 0, 0.9)";
      ctx.lineWidth = 2.5;
      ctx.strokeText(pop.text, pt.sx - tw / 2, pt.sy - 10 - lift);
      ctx.fillStyle = pop.color;
      ctx.fillText(pop.text, pt.sx - tw / 2, pt.sy - 10 - lift);
      ctx.restore();
    }
  }

  // ── 5. Keyboard + Pointer Click Handlers ──
  const onKeyUp = (event: KeyboardEvent): void => {
    const key = keyboardEventKey(event);
    if (isConfirmKey(key) || isCancelKey(key) || Boolean(directionForKey(key)) || key === "Tab" || key === " ") {
      event.preventDefault();
      event.stopImmediatePropagation();
    }
  };

  const onKeyDown = (event: KeyboardEvent): void => {
    const key = keyboardEventKey(event);
    const confirm = isConfirmKey(key) || key === " ";
    const cancel = isCancelKey(key);
    const dir = directionForKey(key);
    if (confirm || cancel || Boolean(dir) || key === "Tab" || key === "q" || key === "Q") {
      event.preventDefault();
      event.stopImmediatePropagation();
    }
    if (activeTimingPrompt && !activeTimingPrompt.resolved && confirm) {
      activeTimingPrompt.onTrigger?.();
      return;
    }
    if (uiPhase.kind === "waiting" || uiPhase.kind === "busy" || uiPhase.kind === "finished") return;
    if (key === "Tab" || key === "q" || key === "Q") {
      swapReadyActor();
      return;
    }

    if (uiPhase.kind === "rootCommand") {
      const cmds = rootCommandsFor(party[uiPhase.actorIdx]!);
      if (dir === "up" || dir === "down") {
        event.preventDefault();
        const delta = dir === "up" ? -1 : 1;
        uiPhase = { ...uiPhase, cursor: (uiPhase.cursor + delta + cmds.length) % cmds.length };
        renderCommandBox();
      } else if (confirm) {
        event.preventDefault();
        const chosen = cmds[uiPhase.cursor];
        if (chosen?.enabled) triggerRootCommand(uiPhase.actorIdx, chosen.id);
      }
      return;
    }

    if (uiPhase.kind === "itemMenu") {
      if (dir === "up" || dir === "down") {
        event.preventDefault();
        const delta = dir === "up" ? -1 : 1;
        uiPhase = { ...uiPhase, cursor: (uiPhase.cursor + delta + uiPhase.items.length) % uiPhase.items.length };
        renderCommandBox();
      } else if (confirm) {
        event.preventDefault();
        const entry = uiPhase.items[uiPhase.cursor];
        if (entry) void executeFieldItemUse(uiPhase.actorIdx, entry.item);
      } else if (cancel) {
        event.preventDefault();
        uiPhase = { kind: "rootCommand", actorIdx: uiPhase.actorIdx, cursor: 0 };
        renderCommandBox();
      }
      return;
    }

    if (uiPhase.kind === "skillMenu") {
      if (dir === "up" || dir === "down") {
        event.preventDefault();
        const delta = dir === "up" ? -1 : 1;
        uiPhase = { ...uiPhase, cursor: (uiPhase.cursor + delta + uiPhase.skills.length) % uiPhase.skills.length };
        renderCommandBox();
      } else if (confirm) {
        event.preventDefault();
        const sk = uiPhase.skills[uiPhase.cursor];
        if (sk && party[uiPhase.actorIdx]!.mp >= sk.mpCost.flat) openTargetSelect(uiPhase.actorIdx, sk);
      } else if (cancel) {
        event.preventDefault();
        uiPhase = { kind: "rootCommand", actorIdx: uiPhase.actorIdx, cursor: uiPhase.isCombo ? 2 : 1 };
        renderCommandBox();
      }
      return;
    }

    if (uiPhase.kind === "moveSelect") {
      if (dir) {
        event.preventDefault();
        const stepVec = dir === "up" ? [0, -1] : dir === "down" ? [0, 1] : dir === "left" ? [-1, 0] : [1, 0];
        const nx = uiPhase.cursorTile.x + stepVec[0]!;
        const ny = uiPhase.cursorTile.y + stepVec[1]!;
        if (uiPhase.tiles.some((t) => t.x === nx && t.y === ny)) {
          uiPhase = { ...uiPhase, cursorTile: { x: nx, y: ny } };
        }
      } else if (confirm) {
        event.preventDefault();
        void executeMoveStep(uiPhase.actorIdx, uiPhase.cursorTile);
      } else if (cancel) {
        event.preventDefault();
        uiPhase = { kind: "rootCommand", actorIdx: uiPhase.actorIdx, cursor: 0 };
        renderCommandBox();
      }
      return;
    }

    if (uiPhase.kind === "targetSelect") {
      const choices = buildAimChoices();
      if (dir === "left" || dir === "up" || dir === "right" || dir === "down") {
        event.preventDefault();
        const delta = dir === "left" || dir === "up" ? -1 : 1;
        uiPhase = { ...uiPhase, targetIdx: (uiPhase.targetIdx + delta + choices.length) % Math.max(1, choices.length) };
        renderCommandBox();
        renderBossPlate();
      } else if (confirm) {
        event.preventDefault();
        void executeActorSkill(uiPhase.actorIdx, uiPhase.skill, uiPhase.profile, uiPhase.targetIdx);
      } else if (cancel) {
        event.preventDefault();
        uiPhase = { kind: "rootCommand", actorIdx: uiPhase.actorIdx, cursor: 0 };
        renderCommandBox();
      }
    }
  };

  const findHoveredAimChoiceIndex = (wxTiles: number, wyTiles: number): number => {
    const choices = buildAimChoices();
    let bestIdx = -1;
    let bestDist = 1.65;
    for (let i = 0; i < choices.length; i += 1) {
      const ch = choices[i]!;
      const d = ch.part
        ? Math.hypot(ch.aimPt.x - wxTiles, ch.aimPt.y - wyTiles)
        : distanceToUnitBody({ id: ch.foe.id, x: ch.foe.x, y: ch.foe.y, widthTiles: ch.foe.widthTiles, heightTiles: ch.foe.heightTiles, alive: true }, wxTiles, wyTiles);
      if (d < bestDist) {
        bestDist = d;
        bestIdx = i;
      }
    }
    return bestIdx;
  };

  const onOverlayMove = (ev: MouseEvent): void => {
    if (uiPhase.kind !== "moveSelect" && uiPhase.kind !== "targetSelect") return;
    const view = scene.cameras?.main?.worldView;
    const gameCanvas = scene.game.canvas;
    if (!view || !gameCanvas) return;
    const cRect = gameCanvas.getBoundingClientRect();
    if (ev.clientX < cRect.left || ev.clientX > cRect.right || ev.clientY < cRect.top || ev.clientY > cRect.bottom) return;
    const wx = view.x + ((ev.clientX - cRect.left) / cRect.width) * view.width;
    const wy = view.y + ((ev.clientY - cRect.top) / cRect.height) * view.height;
    const tx = Math.floor(wx / tileSize);
    const ty = Math.floor(wy / tileSize);

    if (uiPhase.kind === "moveSelect") {
      const hit = uiPhase.tiles.find((t) => t.x === tx && t.y === ty);
      if (hit && (hit.x !== uiPhase.cursorTile.x || hit.y !== uiPhase.cursorTile.y)) {
        uiPhase = { ...uiPhase, cursorTile: hit };
      }
    } else if (uiPhase.kind === "targetSelect") {
      const idx = findHoveredAimChoiceIndex(wx / tileSize, wy / tileSize);
      if (idx >= 0 && idx !== uiPhase.targetIdx) {
        uiPhase = { ...uiPhase, targetIdx: idx };
        renderCommandBox();
        renderBossPlate();
      }
    }
  };

  const onOverlayClick = (ev: MouseEvent): void => {
    if (activeTimingPrompt && !activeTimingPrompt.resolved) {
      activeTimingPrompt.onTrigger?.();
      return;
    }
    const view = scene.cameras?.main?.worldView;
    const gameCanvas = scene.game.canvas;
    if (!view || !gameCanvas) return;
    const cRect = gameCanvas.getBoundingClientRect();
    if (ev.clientX < cRect.left || ev.clientX > cRect.right || ev.clientY < cRect.top || ev.clientY > cRect.bottom) return;
    const wx = view.x + ((ev.clientX - cRect.left) / cRect.width) * view.width;
    const wy = view.y + ((ev.clientY - cRect.top) / cRect.height) * view.height;
    const tx = Math.floor(wx / tileSize);
    const ty = Math.floor(wy / tileSize);

    if (uiPhase.kind === "moveSelect") {
      const hit = uiPhase.tiles.find((t) => t.x === tx && t.y === ty);
      if (hit) void executeMoveStep(uiPhase.actorIdx, hit);
    } else if (uiPhase.kind === "targetSelect") {
      const idx = findHoveredAimChoiceIndex(wx / tileSize, wy / tileSize);
      if (idx >= 0) void executeActorSkill(uiPhase.actorIdx, uiPhase.skill, uiPhase.profile, idx);
    }
  };

  window.addEventListener("keydown", onKeyDown, true);
  window.addEventListener("keyup", onKeyUp, true);
  overlayRoot.addEventListener("mousemove", onOverlayMove);
  overlayRoot.addEventListener("click", onOverlayClick);

  // ── 6. Main 60Hz Field Command Battle Tick Loop ──
  return await new Promise<BattleResult | null>((resolve) => {
    let lastTs = performance.now();
    let rafId = 0;
    let cleaned = false;

    let preSettled: ReturnType<typeof settleFieldCommandBattle> | undefined;

    const runSettleOnce = (res: BattleResult | null) => {
      if (!preSettled) {
        preSettled = settleFieldCommandBattle({
          scene,
          project,
          session,
          savedAudio,
          troopId: step.troopId,
          canLose,
          result: res,
          partySnapshots: party.map((p) => ({
            id: p.id,
            name: p.name,
            hp: p.hp,
            maxHp: p.maxHp,
            mp: p.mp,
            maxMp: p.maxMp,
            stateIds: p.stateIds,
          })),
          enemySnapshots: enemies.map((e) => ({ record: e.record, hp: e.hp })),
        });
      }
      return preSettled;
    };

    const finish = (res: BattleResult | null): void => {
      if (cleaned) return;
      cleaned = true;
      window.cancelAnimationFrame(rafId);
      window.removeEventListener("keydown", onKeyDown, true);
      window.removeEventListener("keyup", onKeyUp, true);
      overlayRoot.removeEventListener("mousemove", onOverlayMove);
      overlayRoot.removeEventListener("click", onOverlayClick);
      overlayRoot.remove();

      for (const p of party) {
        p.sprite.destroy();
      }
      for (const e of enemies) {
        if (e.tempSprite) e.sprite.destroy();
        else if (res !== "victory") {
          e.sprite.clearTint();
          e.sprite.setAlpha(1);
        }
      }

      const settled = runSettleOnce(res);

      // Restore overworld hero, companion party train, background events, and camera follow cleanly!
      scene.player.x = (scene.tileX + 0.5) * tileSize;
      scene.player.y = (scene.tileY + 1) * tileSize;
      scene.player.setDepth(characterSpriteDepth(scene.tileY));
      scene.player.setAlpha(1);
      scene.player.setVisible(wasPlayerVisible);
      for (const fsp of scene.followerSprites.values()) {
        fsp.setAlpha(1);
      }
      for (const item of hiddenBgEventSprites) {
        if (item.sp === ownerSprite && res === "victory") continue;
        if (item.sp.active) {
          item.sp.setVisible(item.vis);
          item.sp.setAlpha(item.alpha);
        }
      }
      syncFollowerSprites(scene, { snap: true });
      if (cam) {
        cam.setZoom(savedCameraZoom);
        cam.pan(savedPlayerPos.x, savedPlayerPos.y, 200, "Sine.easeOut", true);
        cam.startFollow(scene.player, true, 0.2, 0.2);
      }

      scene.running = prevSceneRunning;
      if (!prevSceneRunning && (settled.finalResult !== null || res === null)) {
        scene.setInputEnabled(true);
      }
      resolve(settled.finalResult);
    };
    finishBattleRef = finish;

    const tick = (now: number): void => {
      if (cleaned) return;
      if (!isCurrent() || scene.session !== session) {
        finish(null);
        return;
      }
      suppressOverworldDuplicates();
      const rawDt = Math.min(80, Math.max(4, now - lastTs));
      lastTs = now;
      if (hitstopRemainingMs > 0) {
        hitstopRemainingMs = Math.max(0, hitstopRemainingMs - rawDt);
        renderTacticalCanvas();
        rafId = window.requestAnimationFrame(tick);
        return;
      }
      const dt = rawDt;

      for (let i = popups.length - 1; i >= 0; i -= 1) {
        popups[i]!.ageMs += dt;
        if (popups[i]!.ageMs >= popups[i]!.durationMs) popups.splice(i, 1);
      }
      for (let i = trails.length - 1; i >= 0; i -= 1) {
        trails[i]!.ageMs += dt;
        if (trails[i]!.ageMs >= trails[i]!.durationMs) trails.splice(i, 1);
      }
      for (let i = shockRings.length - 1; i >= 0; i -= 1) {
        shockRings[i]!.ageMs += dt;
        if (shockRings[i]!.ageMs >= shockRings[i]!.durationMs) shockRings.splice(i, 1);
      }

      // Colossal Idle Breathing Toggle + Subtle Ready Step on Combo-Ready / Active Party Units
      idleAnimClock += dt;
      if (idleAnimClock >= 420) {
        idleAnimClock = 0;
        const stepBeat = Math.floor(now / 420) % 2;
        for (const foe of livingEnemies()) {
          if (foe.currentPose === "idle_a" || foe.currentPose === "idle_b") {
            setEnemyPose(foe, foe.currentPose === "idle_a" ? "idle_b" : "idle_a");
          }
        }
        if (uiPhase.kind !== "busy" && uiPhase.kind !== "finished") {
          const leadFoe = livingEnemies()[0];
          party.forEach((p, idx) => {
            if (p.hp <= 0) return;
            const isAct = (uiPhase.kind === "rootCommand" || uiPhase.kind === "skillMenu" || uiPhase.kind === "targetSelect") && uiPhase.actorIdx === idx;
            if (isAct || p.atb >= 85) {
              const dir = leadFoe ? cardinalDirectionBetween(p.x, p.y, leadFoe.x, leadFoe.y, "up") : "up";
              applyCharsetStandingFrame(p.sprite, p.charset, dir, stepBeat === 0 ? 1 : 2);
            }
          });
        }
      }

      // Check Victory / Defeat
      if (livingEnemies().length === 0 && uiPhase.kind !== "busy" && uiPhase.kind !== "finished") {
        uiPhase = { kind: "finished", result: "victory" };
        renderCommandBox();
        playBattleSample("easyrpg-sound-flash1", 0.3);
        const settled = runSettleOnce("victory");
        topBanner.textContent = "★ 현장 제압 완료! (무전환 3인 탐험 복귀)";
        if (settled.summary) {
          overlayRoot.append(createFieldVictoryCard(settled.summary));
        }
        window.setTimeout(() => finish("victory"), 1050);
      } else if (party.every((p) => p.hp <= 0) && uiPhase.kind !== "busy" && uiPhase.kind !== "finished") {
        uiPhase = { kind: "finished", result: "defeat" };
        renderCommandBox();
        topBanner.textContent = canLose ? "전열 재정비 후 복귀합니다..." : "파티가 전멸했습니다...";
        window.setTimeout(() => finish("defeat"), 900);
      }

      // Chrono ATB 2.0:
      // - Allies charge all the way to 100 ATB so Dual/Triple Techs & Tab Turn-Swapping unlock naturally!
      // - In 'active' ATB mode, enemies keep roaming & charging even inside skillMenu/targetSelect so live AoE geometry shifts dynamically!
      if (uiPhase.kind === "rootCommand" || uiPhase.kind === "skillMenu" || uiPhase.kind === "itemMenu" || uiPhase.kind === "targetSelect") {
        const isSubMenu = uiPhase.kind !== "rootCommand";
        const allyRate = atbMode === "active" ? 0.65 : isSubMenu ? 0 : 0.52;
        const foeRate = atbMode === "active" ? 0.68 : isSubMenu ? 0 : 0.24;
        const prevComboReady = uiPhase.kind === "rootCommand" ? actorSkills(party[uiPhase.actorIdx]!, true).length : -1;
        const prevReadyCount = party.filter((p) => p.hp > 0 && p.atb >= 85).length;

        if (allyRate > 0) {
          for (let i = 0; i < party.length; i += 1) {
            const mate = party[i]!;
            if (mate.hp <= 0 || i === uiPhase.actorIdx) continue;
            mate.atb = Math.min(100, mate.atb + (dt / 1000) * (25 + mate.agi * 0.46) * allyRate);
          }
        }
        const nextReadyCount = party.filter((p) => p.hp > 0 && p.atb >= 85).length;
        if (uiPhase.kind === "rootCommand" && (actorSkills(party[uiPhase.actorIdx]!, true).length !== prevComboReady || nextReadyCount !== prevReadyCount)) {
          renderCommandBox();
        }
        if (foeRate > 0) {
          for (const foe of livingEnemies()) {
            if (foe.groggyTurns > 0) continue;
            foe.atb = Math.min(atbMode === "active" ? 100 : 97, foe.atb + (dt / 1000) * (28 + foe.agi * 0.48) * foeRate);
            if (foe.atb >= 45 && !foe.intentTargetId && !foe.charging) {
              const aliveHeroes = party.filter((p) => p.hp > 0);
              if (aliveHeroes.length > 0) {
                const picked = aliveHeroes[Math.floor(Math.random() * aliveHeroes.length)]!;
                foe.intentTargetId = picked.id;
              }
            }
            if (atbMode === "active" && config.enemyRoamRadius > 0 && foe.widthTiles < 4 && foe.heightTiles < 6 && !foe.charging) {
              foe.roamCooldownMs -= dt;
              if (foe.roamCooldownMs <= 0) {
                foe.roamCooldownMs = 1350 + Math.random() * 650;
                const dirs = [[1, 0], [-1, 0], [0, 1], [0, -1]] as const;
                const [dx, dy] = dirs[Math.floor(Math.random() * dirs.length)]!;
                const nx = foe.x + dx, ny = foe.y + dy;
                const occupiedNow = occupiedBattleTiles().map((p) => `${p.x},${p.y}`);
                if (grid.canStand(nx, ny) && !occupiedNow.includes(`${nx},${ny}`) && Math.hypot(nx - baseEnemyTileX, ny - baseEnemyTileY) <= config.enemyRoamRadius + 1.5) {
                  foe.x = nx;
                  foe.y = ny;
                  const nearHero = party.find((p) => p.hp > 0 && p.id === foe.intentTargetId) ?? party.find((p) => p.hp > 0);
                  foe.facing = nearHero ? cardinalDirectionBetween(nx, ny, nearHero.x, nearHero.y, "down") : "down";
                  void animateUnitMove(scene, foe.sprite, foe.charset, footprintCenterPixelX(nx, foe.widthTiles, tileSize), (ny + 1) * tileSize, 280, foe.facing);
                  foe.sprite.setDepth(characterSpriteDepth(ny));
                }
              }
            }
          }
          if (atbMode === "active") {
            const readyFoe = livingEnemies().find((e) => e.atb >= 100);
            if (readyFoe && uiPhase.kind === "rootCommand") {
              void executeEnemyTurn(readyFoe);
            }
          }
        }
        renderPartyBox();
      }

      // Full-Speed ATB & Enemy Tactical Roam in 'waiting' phase
      if (uiPhase.kind === "waiting") {
        for (const p of party) {
          if (p.hp <= 0) continue;
          p.atb = Math.min(100, p.atb + (dt / 1000) * (25 + p.agi * 0.46));
        }
        for (const foe of livingEnemies()) {
          const groggyScale = foe.groggyTurns > 0 ? 0.42 : 1.0;
          foe.atb = Math.min(100, foe.atb + (dt / 1000) * (28 + foe.agi * 0.48) * groggyScale);

          if (foe.atb >= 45 && !foe.intentTargetId && !foe.charging && foe.groggyTurns === 0) {
            const aliveHeroes = party.filter((p) => p.hp > 0);
            if (aliveHeroes.length > 0) {
              const picked = aliveHeroes[Math.floor(Math.random() * aliveHeroes.length)]!;
              foe.intentTargetId = picked.id;
              const fdx = picked.x - foe.x, fdy = picked.y - foe.y;
              foe.facing = Math.abs(fdx) > Math.abs(fdy) ? (fdx >= 0 ? "right" : "left") : (fdy >= 0 ? "down" : "up");
            }
          }

          if (config.enemyRoamRadius > 0 && foe.widthTiles < 4 && foe.heightTiles < 6 && !foe.charging && foe.groggyTurns === 0) {
            foe.roamCooldownMs -= dt;
            if (foe.roamCooldownMs <= 0) {
              foe.roamCooldownMs = 2100 + Math.random() * 900;
              const dirs = [[1, 0], [-1, 0], [0, 1], [0, -1]] as const;
              const [dx, dy] = dirs[Math.floor(Math.random() * dirs.length)]!;
              const nx = foe.x + dx, ny = foe.y + dy;
              const occupiedNow = occupiedBattleTiles().map((p) => `${p.x},${p.y}`);
              if (grid.canStand(nx, ny) && !occupiedNow.includes(`${nx},${ny}`) && Math.hypot(nx - baseEnemyTileX, ny - baseEnemyTileY) <= config.enemyRoamRadius + 1.5) {
                foe.x = nx;
                foe.y = ny;
                const nearHero = party.find((p) => p.hp > 0 && p.id === foe.intentTargetId) ?? party.find((p) => p.hp > 0);
                foe.facing = nearHero ? cardinalDirectionBetween(nx, ny, nearHero.x, nearHero.y, "down") : "down";
                void animateUnitMove(scene, foe.sprite, foe.charset, footprintCenterPixelX(nx, foe.widthTiles, tileSize), (ny + 1) * tileSize, 310, foe.facing);
                foe.sprite.setDepth(characterSpriteDepth(ny));
              }
            }
          }
        }

        const readyEnemy = livingEnemies().find((e) => e.atb >= 100);
        const readyActorIdx = party.findIndex((p) => p.hp > 0 && p.atb >= 100);
        if (readyEnemy) {
          void executeEnemyTurn(readyEnemy);
        } else if (readyActorIdx >= 0) {
          party[readyActorIdx]!.defending = false;
          uiPhase = { kind: "rootCommand", actorIdx: readyActorIdx, cursor: 0 };
          topBanner.textContent = `${party[readyActorIdx]!.name}의 커맨드 입력 (${FIELD_COMMAND_PRESET_LABELS[config.preset]})`;
          renderCommandBox();
        }
        renderPartyBox();
      }

      renderTacticalCanvas();
      rafId = window.requestAnimationFrame(tick);
    };

    renderPartyBox();
    rafId = window.requestAnimationFrame(tick);
  });
}
