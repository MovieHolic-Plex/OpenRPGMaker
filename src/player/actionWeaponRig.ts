import { inferWeaponArchetype, type ActionWeaponArchetype, type ComboStepSpec } from "@/battle/action/weaponArchetypes";
import { playerCharacterScale } from "@/player/playerCharacterScale";
import { effectiveActorEquipment } from "@/project/equipmentRules";
import { effectiveActorClassId } from "@/project/sessionClass";
import { store } from "@/project/store";
import type { Dir, Project } from "@/project/types";
import type { PlaySceneContext } from "./playSceneTypes";

export const ACTION_FALLBACK_WEAPON_ICONS: Readonly<Record<ActionWeaponArchetype, string>> = {
  sword: "cc0-jetrel-steel-sword",
  spear: "cc0-jetrel-gen-spear-iron",
  dagger: "cc0-jetrel-scout-dagger",
  heavy: "cc0-jetrel-gen-axe-battle",
  ranged: "cc0-jetrel-gen-bow-short",
};

export const ACTION_FALLBACK_SHIELD_ICON = "cc0-jetrel-iron-shield";

export const ACTION_DEFAULT_RIG_TEXTURE_KEYS: readonly string[] = [
  ...Object.values(ACTION_FALLBACK_WEAPON_ICONS),
  ACTION_FALLBACK_SHIELD_ICON,
  "cc0-jetrel-oak-shield",
  "cc0-jetrel-iron-sword",
];

interface HiltGeometry {
  readonly originX: number;
  readonly originY: number;
  /** 아이콘 원본에서 무기 끝(칼끝/창끝)이 향하는 각도(도, 우측=0, 하단=90). */
  readonly baseTipAngleDeg: number;
}

const DEFAULT_HILT: HiltGeometry = { originX: 0.18, originY: 0.82, baseTipAngleDeg: -45 };
const hiltCache = new Map<string, HiltGeometry>();

function detectHiltGeometry(scene: PlaySceneContext, textureKey: string): HiltGeometry {
  const cached = hiltCache.get(textureKey);
  if (cached) return cached;
  let resolved = DEFAULT_HILT;
  try {
    const tex = scene.textures?.get?.(textureKey);
    const source = tex?.getSourceImage?.() as HTMLImageElement | HTMLCanvasElement | undefined;
    if (source && typeof document !== "undefined" && "width" in source && source.width > 0 && source.height > 0) {
      const w = source.width;
      const h = source.height;
      const canvas = document.createElement("canvas");
      canvas.width = w;
      canvas.height = h;
      const ctx = canvas.getContext("2d");
      if (ctx) {
        ctx.drawImage(source, 0, 0);
        const data = ctx.getImageData(0, 0, w, h).data;
        let tl = 0;
        let tr = 0;
        let bl = 0;
        let br = 0;
        const xLow = Math.floor(w * 0.38);
        const xHigh = Math.ceil(w * 0.62);
        const yLow = Math.floor(h * 0.38);
        const yHigh = Math.ceil(h * 0.62);
        for (let y = 0; y < h; y += 1) {
          for (let x = 0; x < w; x += 1) {
            const alpha = data[(y * w + x) * 4 + 3] ?? 0;
            if (alpha <= 96) continue;
            if (x < xLow && y < yLow) tl += 1;
            else if (x >= xHigh && y < yLow) tr += 1;
            else if (x < xLow && y >= yHigh) bl += 1;
            else if (x >= xHigh && y >= yHigh) br += 1;
          }
        }
        if (tl + br > tr + bl + 4) {
          resolved = { originX: 0.82, originY: 0.82, baseTipAngleDeg: -135 };
        }
      }
    }
  } catch {
    resolved = DEFAULT_HILT;
  }
  hiltCache.set(textureKey, resolved);
  return resolved;
}

function hasUsableTexture(scene: PlaySceneContext, key: string | undefined): key is string {
  return Boolean(key && typeof scene.textures?.exists === "function" && scene.textures.exists(key));
}

function resolveLeadWeaponRecord(scene: PlaySceneContext, project: Project) {
  const leadId = scene.session?.partyActorIds?.[0];
  const actor = leadId ? project.database.actors.find((entry) => entry.id === leadId) : undefined;
  if (!actor) return undefined;
  const classId = effectiveActorClassId(project, scene.session, actor.id);
  const equip = effectiveActorEquipment(project, actor, scene.session.actorEquipment?.[actor.id], classId);
  return equip.weapon ? project.database.equipment.find((entry) => entry.id === equip.weapon) : undefined;
}

function resolveLeadWeaponVisual(
  scene: PlaySceneContext,
  project: Project,
  archetype: ActionWeaponArchetype,
): string | null {
  const weapon = resolveLeadWeaponRecord(scene, project);
  if (weapon) {
    if (hasUsableTexture(scene, weapon.imageResourceId)) return weapon.imageResourceId!;
    if (hasUsableTexture(scene, weapon.iconResourceId)) return weapon.iconResourceId!;
  }
  const fallback = ACTION_FALLBACK_WEAPON_ICONS[archetype];
  return hasUsableTexture(scene, fallback) ? fallback : null;
}

function resolveLeadShieldVisual(scene: PlaySceneContext, project: Project): string | null {
  const leadId = scene.session?.partyActorIds?.[0];
  const actor = leadId ? project.database.actors.find((entry) => entry.id === leadId) : undefined;
  if (actor) {
    const classId = effectiveActorClassId(project, scene.session, actor.id);
    const equip = effectiveActorEquipment(project, actor, scene.session.actorEquipment?.[actor.id], classId);
    const shield = equip.shield ? project.database.equipment.find((entry) => entry.id === equip.shield) : undefined;
    if (hasUsableTexture(scene, shield?.imageResourceId)) return shield!.imageResourceId!;
    if (hasUsableTexture(scene, shield?.iconResourceId)) return shield!.iconResourceId!;
  }
  if (hasUsableTexture(scene, ACTION_FALLBACK_SHIELD_ICON)) return ACTION_FALLBACK_SHIELD_ICON;
  if (hasUsableTexture(scene, "cc0-jetrel-oak-shield")) return "cc0-jetrel-oak-shield";
  return null;
}

const AIM_DEG: Readonly<Record<Dir, number>> = {
  right: 0,
  down: 90,
  left: 180,
  up: -90,
};

function effectiveRigMetrics(
  scene: PlaySceneContext,
  charScale: number,
): { readonly spriteW: number; readonly spriteH: number; readonly unitScale: number } {
  const rawW = (scene.player as unknown as { displayWidth?: number })?.displayWidth;
  const rawH = (scene.player as unknown as { displayHeight?: number })?.displayHeight;
  const spriteW = typeof rawW === "number" && Number.isFinite(rawW) && rawW >= 8 ? rawW : 24 * charScale;
  const spriteH = typeof rawH === "number" && Number.isFinite(rawH) && rawH >= 8 ? rawH : 32 * charScale;
  const unitScale = Math.max(0.5, Math.min(2.5, spriteH / 32));
  return { spriteW, spriteH, unitScale };
}

function handAnchor(
  scene: PlaySceneContext,
  facing: Dir,
  charScale: number,
): { readonly x: number; readonly y: number; readonly depth: number; readonly unitScale: number } {
  const px = scene.player.x ?? 0;
  const py = scene.player.y ?? 0;
  const baseDepth = typeof scene.player.depth === "number" ? scene.player.depth : 10;
  const { spriteW, spriteH, unitScale } = effectiveRigMetrics(scene, charScale);
  switch (facing) {
    case "up":
      return { x: px + spriteW * 0.13, y: py - spriteH * 0.44, depth: Math.max(0, baseDepth - 0.5), unitScale };
    case "down":
      return { x: px - spriteW * 0.13, y: py - spriteH * 0.34, depth: baseDepth + 0.5, unitScale };
    case "right":
      return { x: px + spriteW * 0.17, y: py - spriteH * 0.38, depth: baseDepth + 0.5, unitScale };
    case "left":
      return { x: px - spriteW * 0.17, y: py - spriteH * 0.38, depth: baseDepth + 0.5, unitScale };
  }
}

const activeSwingCount = new WeakMap<PlaySceneContext, number>();
const activeIdleWeapons = new WeakMap<PlaySceneContext, { sprite: Phaser.GameObjects.Sprite; key: string }>();

/**
 * 비-Actor1 캐릭터(FantasyPeople 200종·커스텀 칩) 전용 분리형 무기 피벗 스윙 연출.
 * 장착 무기의 실제 32×32 도트 아이콘을 손 위치에 고정해 4방향 + Z-Order(상단 등 뒤 / 하·좌·우 몸 앞)로 구동한다.
 */
export function playDetachedWeaponSwing(
  scene: PlaySceneContext,
  facing: Dir,
  archetype: ActionWeaponArchetype,
  step: ComboStepSpec,
  durationMs: number,
): void {
  if (typeof scene.add?.sprite !== "function") return;
  const project = store.getCurrent();
  const resolvedArchetype = archetype ?? inferWeaponArchetype();
  const textureKey = resolveLeadWeaponVisual(scene, project, resolvedArchetype);
  if (!textureKey) return;

  const hilt = detectHiltGeometry(scene, textureKey);
  const charScale = playerCharacterScale(scene);
  const { unitScale } = effectiveRigMetrics(scene, charScale);
  const weaponVisualMult = resolveLeadWeaponRecord(scene, project)?.actionWeapon?.visualScale ?? 1;
  const sizeScale = (resolvedArchetype === "heavy" ? 0.92 : resolvedArchetype === "spear" ? 0.86 : resolvedArchetype === "dagger" ? 0.62 : 0.78)
    * (step.finisher ? 1.22 : 1)
    * unitScale
    * weaponVisualMult;

  const sprite = scene.add.sprite(0, 0, textureKey);
  sprite.setOrigin?.(hilt.originX, hilt.originY);
  sprite.setScale?.(sizeScale, step.reverseSweep && resolvedArchetype !== "spear" ? -sizeScale : sizeScale);

  const aimDeg = AIM_DEG[facing];
  const aimRad = (aimDeg * Math.PI) / 180;
  // flipY 상태면 기준 각도 부호가 뒤집힌다.
  const flippedY = step.reverseSweep && resolvedArchetype !== "spear";
  const tipOffsetDeg = flippedY ? -hilt.baseTipAngleDeg : hilt.baseTipAngleDeg;
  const halfSweep = Math.min(86, Math.max(34, step.sweepDeg * 0.5));
  const startOffset = step.reverseSweep ? halfSweep : -halfSweep;
  const endOffset = step.reverseSweep ? -halfSweep : halfSweep;

  const updateTransform = (t: number): void => {
    const anchor = handAnchor(scene, facing, charScale);
    sprite.setDepth?.(anchor.depth);
    if (resolvedArchetype === "spear") {
      // 초반 24% 구간에 폭발적으로 찔러 넣고 끝점에서 잠시 머문 뒤 회수(타격 절도감 강화).
      const thrustCurve = t < 0.24 ? Math.pow(t / 0.24, 0.5) : t < 0.46 ? 1 : 1 - ((t - 0.46) / 0.54) * 0.82;
      const reachPx = (step.finisher ? 19 : 14) * charScale * thrustCurve;
      sprite.setPosition?.(anchor.x + Math.cos(aimRad) * reachPx, anchor.y + Math.sin(aimRad) * reachPx);
      if ("angle" in sprite) (sprite as { angle: number }).angle = aimDeg - tipOffsetDeg;
    } else if (resolvedArchetype === "ranged") {
      const recoil = t < 0.22 ? -4 * charScale * (t / 0.22) : -4 * charScale * (1 - (t - 0.22) / 0.78);
      const holdPx = 5.5 * charScale + recoil;
      sprite.setPosition?.(anchor.x + Math.cos(aimRad) * holdPx, anchor.y + Math.sin(aimRad) * holdPx);
      if ("angle" in sprite) (sprite as { angle: number }).angle = aimDeg - tipOffsetDeg;
    } else {
      // 등속 회전 대신 초반 30% 구간에 호의 88%를 빠르게 베어 넘기고 잔심(Follow-through)을 남긴다.
      const cleaveT = t < 0.3 ? Math.pow(t / 0.3, 0.52) * 0.88 : 0.88 + ((t - 0.3) / 0.7) * 0.12;
      const deg = aimDeg + startOffset + (endOffset - startOffset) * cleaveT;
      const reachPx = (step.finisher ? 6.5 : 4.2) * charScale * Math.sin(Math.min(1, t * 1.45) * Math.PI);
      sprite.setPosition?.(anchor.x + Math.cos(aimRad) * reachPx, anchor.y + Math.sin(aimRad) * reachPx);
      if ("angle" in sprite) (sprite as { angle: number }).angle = deg - tipOffsetDeg;
    }
    sprite.setAlpha?.(t > 0.8 ? Math.max(0, 1 - (t - 0.8) / 0.2) : 1);
  };

  activeSwingCount.set(scene, (activeSwingCount.get(scene) ?? 0) + 1);
  const idleEntry = activeIdleWeapons.get(scene);
  if (idleEntry) idleEntry.sprite.setAlpha?.(0);

  updateTransform(0);
  const progress = { t: 0 };
  scene.tweens.add({
    targets: progress,
    t: 1,
    duration: Math.max(95, durationMs),
    ease: "Cubic.easeOut",
    onUpdate: () => updateTransform(progress.t),
    onComplete: () => {
      sprite.destroy?.();
      const next = Math.max(0, (activeSwingCount.get(scene) ?? 1) - 1);
      activeSwingCount.set(scene, next);
    },
  });
}

/**
 * 비-Actor1 캐릭터가 액션 맵에서 이동·대기할 때 손에 장착 무기를 4방향 전투 파지 각도로 유지한다.
 * 스윙 중이거나 방패 가드 중일 때는 숨겨 스윙/가드 연출과 겹치지 않는다.
 */
export function syncDetachedIdleWeapon(scene: PlaySceneContext, visible: boolean): void {
  const existing = activeIdleWeapons.get(scene);
  if (!visible || (activeSwingCount.get(scene) ?? 0) > 0) {
    if (!visible && existing) {
      existing.sprite.destroy?.();
      activeIdleWeapons.delete(scene);
    } else if (existing) {
      existing.sprite.setAlpha?.(0);
    }
    return;
  }
  if (typeof scene.add?.sprite !== "function") return;
  const project = store.getCurrent();
  const leadId = scene.session?.partyActorIds?.[0];
  const actor = leadId ? project.database.actors.find((entry) => entry.id === leadId) : undefined;
  const classId = actor ? effectiveActorClassId(project, scene.session, actor.id) : undefined;
  const equip = actor && classId ? effectiveActorEquipment(project, actor, scene.session.actorEquipment?.[actor.id], classId) : undefined;
  const weapon = equip?.weapon ? project.database.equipment.find((entry) => entry.id === equip.weapon) : undefined;
  const archetype = inferWeaponArchetype(weapon?.id, weapon?.name, weapon?.actionWeapon?.archetype);
  const textureKey = resolveLeadWeaponVisual(scene, project, archetype);
  if (!textureKey) return;

  let entry = existing;
  if (entry && entry.key !== textureKey) {
    entry.sprite.destroy?.();
    activeIdleWeapons.delete(scene);
    entry = undefined;
  }
  if (!entry) {
    const sprite = scene.add.sprite(0, 0, textureKey);
    entry = { sprite, key: textureKey };
    activeIdleWeapons.set(scene, entry);
  }

  const hilt = detectHiltGeometry(scene, textureKey);
  const charScale = playerCharacterScale(scene);
  const anchor = handAnchor(scene, scene.facing, charScale);
  const weaponVisualMult = weapon?.actionWeapon?.visualScale ?? 1;
  const sizeScale = (archetype === "heavy" ? 0.62 : archetype === "dagger" ? 0.44 : 0.52) * anchor.unitScale * weaponVisualMult;
  const restTilt = scene.facing === "left" ? 32 : -32;
  entry.sprite.setOrigin?.(hilt.originX, hilt.originY);
  entry.sprite.setScale?.(sizeScale, sizeScale);
  entry.sprite.setPosition?.(anchor.x, anchor.y);
  entry.sprite.setDepth?.(anchor.depth);
  entry.sprite.setAlpha?.(0.96);
  if ("angle" in entry.sprite) {
    (entry.sprite as { angle: number }).angle = AIM_DEG[scene.facing] + restTilt - hilt.baseTipAngleDeg;
  }
}

const activeGuardShields = new WeakMap<PlaySceneContext, Phaser.GameObjects.Sprite>();

/**
 * 비-Actor1 캐릭터가 홀드 가드(C) 중일 때 장착 방패 아이콘을 전방에 전개한다.
 */
export function syncDetachedGuardShield(
  scene: PlaySceneContext,
  visible: boolean,
  parryFlash = false,
): void {
  const existing = activeGuardShields.get(scene);
  if (!visible) {
    if (existing) {
      existing.destroy?.();
      activeGuardShields.delete(scene);
    }
    return;
  }
  if (typeof scene.add?.sprite !== "function") return;
  const project = store.getCurrent();
  const textureKey = resolveLeadShieldVisual(scene, project);
  if (!textureKey) return;

  const shield = existing ?? scene.add.sprite(0, 0, textureKey);
  if (!existing) activeGuardShields.set(scene, shield);

  const charScale = playerCharacterScale(scene);
  const anchor = handAnchor(scene, scene.facing, charScale);
  const aimRad = (AIM_DEG[scene.facing] * Math.PI) / 180;
  const dist = 6 * charScale;
  shield.setOrigin?.(0.5, 0.5);
  shield.setScale?.(0.48 * charScale, 0.48 * charScale);
  shield.setPosition?.(anchor.x + Math.cos(aimRad) * dist, anchor.y + Math.sin(aimRad) * dist);
  shield.setDepth?.(anchor.depth);
  if (parryFlash) {
    shield.setTint?.(0xfff1a8)?.setTintMode?.(Phaser.TintModes.FILL);
  } else {
    shield.clearTint?.();
  }
}

/**
 * 구르기(버스트 회피) 발동 시 캐릭터 잔상(Ghost Afterimage) 3겹을 남긴다.
 */
export function spawnDodgeAfterimages(scene: PlaySceneContext): void {
  if (typeof scene.add?.sprite !== "function" || !scene.player?.texture?.key) return;
  const texKey = scene.player.texture.key;
  if (!hasUsableTexture(scene, texKey)) return;
  const frameName = scene.player.frame?.name;
  const baseScaleX = scene.player.scaleX ?? 1;
  const baseScaleY = scene.player.scaleY ?? 1;
  const originX = scene.player.originX ?? 0.5;
  const originY = scene.player.originY ?? 1;

  [0, 55, 110].forEach((delayMs, idx) => {
    const spawnOne = (): void => {
      if (!scene.actionCombatState || !scene.player) return;
      const ghost = scene.add.sprite(scene.player.x, scene.player.y, texKey, frameName);
      ghost.setOrigin?.(originX, originY);
      ghost.setScale?.(baseScaleX, baseScaleY);
      ghost.setDepth?.(Math.max(0, (scene.player.depth ?? 10) - 0.2));
      ghost.setTint?.(idx === 0 ? 0x9be7ff : 0x66c2ff)?.setTintMode?.(Phaser.TintModes.FILL);
      ghost.setAlpha?.(0.46 - idx * 0.1);
      scene.tweens.add({
        targets: ghost,
        alpha: 0,
        duration: 165,
        ease: "Quad.easeOut",
        onComplete: () => ghost.destroy?.(),
      });
    };
    if (delayMs === 0 || !scene.time?.delayedCall) {
      spawnOne();
    } else {
      scene.time.delayedCall(delayMs, spawnOne);
    }
  });
}
