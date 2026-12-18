import {
  ACTION_DEFAULT_RIG_TEXTURE_KEYS,
  ACTION_FALLBACK_SHIELD_ICON,
  ACTION_FALLBACK_WEAPON_ICONS,
  inferWeaponArchetype,
  type ActionWeaponArchetype,
  type ComboStepSpec,
} from "@/battle/action/weaponArchetypes";
import { activePlayerRunStep, currentPlayerSpritePixelDy } from "@/player/characterLocomotion";
import { characterBaseOrigin } from "@/player/characterOrigin";
import { playerCharacterScale } from "@/player/playerCharacterScale";
import { reliefFieldOf } from "@/player/reliefStrips";
import { effectiveActorEquipment } from "@/project/equipmentRules";
import { footLift } from "@/project/relief/screen";
import { effectiveActorClassId } from "@/project/sessionClass";
import { store } from "@/project/store";
import { mapTileSize } from "@/project/tileGeometry";
import type { Dir, Project } from "@/project/types";
import type { PlaySceneContext } from "./playSceneTypes";

export {
  ACTION_DEFAULT_RIG_TEXTURE_KEYS,
  ACTION_FALLBACK_SHIELD_ICON,
  ACTION_FALLBACK_WEAPON_ICONS,
};

interface HiltGeometry {
  readonly originX: number;
  readonly originY: number;
  readonly baseTipAngleDeg: number;
  readonly bladeEdgeSign: 1 | -1;
}

const DEFAULT_HILT: HiltGeometry = { originX: 0.26, originY: 0.74, baseTipAngleDeg: -45, bladeEdgeSign: 1 };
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
          resolved = { originX: 0.74, originY: 0.74, baseTipAngleDeg: -135, bladeEdgeSign: -1 };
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
    const weapon = equip.weapon ? project.database.equipment.find((entry) => entry.id === equip.weapon) : undefined;
    const archetype = inferWeaponArchetype(weapon?.id, weapon?.name, weapon?.actionWeapon?.archetype);
    // 양손 무기(대형도끼·장창·활) 장착 중에는 가짜 소형 방패를 띄우지 않고 실제 장착 무기로 크로스가드(무기 막기) 자세를 취한다.
    if (weapon?.twoHanded || archetype === "heavy" || archetype === "spear" || archetype === "ranged") {
      return null;
    }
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
  const spriteH = typeof rawH === "number" && Number.isFinite(rawH) && rawW !== undefined && rawH >= 8 ? rawH : 32 * charScale;
  const unitScale = Math.max(0.5, Math.min(2.5, charScale));
  return { spriteW, spriteH, unitScale };
}

function visualFootCenter(
  scene: PlaySceneContext,
  charScale: number,
): { readonly px: number; readonly py: number; readonly baseDepth: number; readonly spriteW: number; readonly spriteH: number; readonly unitScale: number } {
  const { spriteW, spriteH, unitScale } = effectiveRigMetrics(scene, charScale);
  const baseOrigin = scene.player ? characterBaseOrigin(scene.player) : { x: 0.5, y: 1 };
  const curOriginX = typeof scene.player?.originX === "number" ? scene.player.originX : baseOrigin.x;
  const curOriginY = typeof scene.player?.originY === "number" ? scene.player.originY : baseOrigin.y;
  const visualDx = (baseOrigin.x - curOriginX) * spriteW;
  const visualDy = (baseOrigin.y - curOriginY) * spriteH + currentPlayerSpritePixelDy(scene) * charScale;
  const rawX = scene.player.x ?? 0;
  const rawY = scene.player.y ?? 0;
  const tileSize = Math.max(1, mapTileSize(scene.map));
  const reliefField = scene.map ? reliefFieldOf(scene.map.relief) : null;
  const reliefLift = reliefField ? footLift(reliefField, rawX / tileSize, rawY / tileSize) * tileSize : 0;
  const px = Math.round(rawX + visualDx);
  const py = Math.round(rawY - reliefLift + visualDy);
  const baseDepth = typeof scene.player.depth === "number" ? scene.player.depth : 10;
  return { px, py, baseDepth, spriteW, spriteH, unitScale };
}

/** 스윙·방패 발동 시 전방 손 위치(허리~가슴 사이 타격 중심점). */
function swingHandAnchor(
  scene: PlaySceneContext,
  facing: Dir,
  charScale: number,
): { readonly x: number; readonly y: number; readonly depth: number; readonly unitScale: number } {
  const { px, py, baseDepth, spriteW, spriteH, unitScale } = visualFootCenter(scene, charScale);
  switch (facing) {
    case "up":
      return { x: px + spriteW * 0.16, y: py - spriteH * 0.36, depth: Math.max(0, baseDepth - 0.5), unitScale };
    case "down":
      return { x: px - spriteW * 0.16, y: py - spriteH * 0.32, depth: baseDepth + 0.5, unitScale };
    case "right":
      return { x: px + spriteW * 0.14, y: py - spriteH * 0.34, depth: baseDepth + 0.5, unitScale };
    case "left":
      return { x: px - spriteW * 0.14, y: py - spriteH * 0.34, depth: baseDepth + 0.5, unitScale };
  }
}

const activeSwingCount = new WeakMap<PlaySceneContext, number>();
const activeIdleWeapons = new WeakMap<PlaySceneContext, { sprite: Phaser.GameObjects.Sprite; key: string }>();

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
  const charScale = scene.map ? playerCharacterScale(scene) : 1;
  const { unitScale } = effectiveRigMetrics(scene, charScale);
  const weaponVisualMult = resolveLeadWeaponRecord(scene, project)?.actionWeapon?.visualScale ?? 1;
  const baseArchetypeScale =
    resolvedArchetype === "heavy"
      ? 0.68
      : resolvedArchetype === "spear"
        ? 0.68
        : resolvedArchetype === "dagger"
          ? 0.46
          : resolvedArchetype === "ranged"
            ? 0.54
            : 0.56;
  const sizeScale = baseArchetypeScale * (step.finisher ? 1.14 : 1) * unitScale * weaponVisualMult;

  const sprite = scene.add.sprite(0, 0, textureKey);
  sprite.setOrigin?.(hilt.originX, hilt.originY);
  const canFlipBlade = resolvedArchetype !== "spear" && resolvedArchetype !== "ranged";
  const flippedY = canFlipBlade && (hilt.bladeEdgeSign < 0 ? !step.reverseSweep : Boolean(step.reverseSweep));
  sprite.setScale?.(sizeScale, flippedY ? -sizeScale : sizeScale);

  const aimDeg = AIM_DEG[facing];
  const aimRad = (aimDeg * Math.PI) / 180;
  const tipOffsetDeg = flippedY ? -hilt.baseTipAngleDeg : hilt.baseTipAngleDeg;
  const halfSweep = Math.min(54, Math.max(34, step.sweepDeg * 0.4));
  const dirSign = step.reverseSweep ? -1 : 1;

  const updateTransform = (t: number): void => {
    const anchor = swingHandAnchor(scene, facing, charScale);
    sprite.setDepth?.(anchor.depth);
    if (resolvedArchetype === "spear") {
      let thrustT = 0;
      if (t < 0.12) thrustT = -0.18 * (t / 0.12);
      else if (t < 0.38) {
        const u = (t - 0.12) / 0.26;
        thrustT = -0.18 + 1.18 * (1 - Math.pow(1 - u, 2.5));
      } else if (t < 0.56) thrustT = 1;
      else thrustT = 1 - ((t - 0.56) / 0.44) * 0.85;
      const reachPx = (step.finisher ? 15.5 : 11.5) * charScale * thrustT;
      sprite.setPosition?.(anchor.x + Math.cos(aimRad) * reachPx, anchor.y + Math.sin(aimRad) * reachPx);
      if ("angle" in sprite) (sprite as { angle: number }).angle = aimDeg - tipOffsetDeg;
    } else if (resolvedArchetype === "ranged") {
      const recoil = t < 0.22 ? -3.2 * charScale * (t / 0.22) : -3.2 * charScale * (1 - (t - 0.22) / 0.78);
      const holdPx = 4.5 * charScale + recoil;
      sprite.setPosition?.(anchor.x + Math.cos(aimRad) * holdPx, anchor.y + Math.sin(aimRad) * holdPx);
      if ("angle" in sprite) (sprite as { angle: number }).angle = aimDeg - tipOffsetDeg;
    } else {
      let sweepFactor = 0;
      if (t < 0.14) sweepFactor = -0.82 - 0.23 * (t / 0.14);
      else if (t < 0.52) {
        const u = (t - 0.14) / 0.38;
        sweepFactor = -1.05 + 1.93 * (1 - Math.pow(1 - u, 2.2));
      } else {
        sweepFactor = 0.88 - 0.16 * ((t - 0.52) / 0.48);
      }
      const deg = aimDeg + dirSign * halfSweep * sweepFactor;
      const reachBell = t < 0.14 ? -1.0 * (t / 0.14) : Math.sin(Math.min(1, (t - 0.14) / 0.68) * Math.PI);
      const reachPx = (step.finisher ? 5.6 : 3.8) * charScale * reachBell;
      const sweepRad = (deg * Math.PI) / 180;
      sprite.setPosition?.(
        anchor.x + Math.cos(aimRad) * reachPx * 0.65 + Math.cos(sweepRad) * Math.max(0, reachPx) * 0.45,
        anchor.y + Math.sin(aimRad) * reachPx * 0.65 + Math.sin(sweepRad) * Math.max(0, reachPx) * 0.45,
      );
      if ("angle" in sprite) (sprite as { angle: number }).angle = deg - tipOffsetDeg;
    }
    sprite.setAlpha?.(t > 0.76 ? Math.max(0, 1 - (t - 0.76) / 0.24) : 1);
  };

  activeSwingCount.set(scene, (activeSwingCount.get(scene) ?? 0) + 1);
  const idleEntry = activeIdleWeapons.get(scene);
  if (idleEntry) idleEntry.sprite.setAlpha?.(0);

  updateTransform(0);
  const progress = { t: 0 };
  scene.tweens.add({
    targets: progress,
    t: 1,
    duration: Math.max(115, durationMs),
    ease: "Linear",
    onUpdate: () => updateTransform(progress.t),
    onComplete: () => {
      sprite.destroy?.();
      const next = Math.max(0, (activeSwingCount.get(scene) ?? 1) - 1);
      activeSwingCount.set(scene, next);
    },
  });
}

/**
 * 평시·보행·질주 시 허리 손 위치(y = 발끝 위 9px)에 무기를 고정 파지한다.
 * - 질주 중에는 칼끝을 허리 뒤쪽 아래(후방 사선)로 흘려 쥐어 얼굴·이마를 찌르거나 가리지 않는다.
 * - `currentPlayerSpritePixelDy` 로 4보폭 질주 시트의 정수 1px 체공 리프트와 손 높이가 1:1 로 맞물린다.
 */
const CARRY_CANVAS_SIZE = 48;
const CARRY_CANVAS_CENTER = CARRY_CANVAS_SIZE / 2;
const SUBPIXEL_OFFSETS: readonly (readonly [number, number])[] = [
  [-0.25, -0.25],
  [0.25, -0.25],
  [-0.25, 0.25],
  [0.25, 0.25],
];
const failedCarryWeaponKeys = new Set<string>();

/**
 * Phaser 4 WebGL 의 비정방 origin + 회전 쿼드 클리핑 버그와 최근접 축소 시 1~2px 손잡이 소실을 동시에 원천 차단하기 위해,
 * 이산 휴대 각도(4방향 × 평시/질주 = 무기당 최대 8종)를 48×48 팔레트 보존 이진 알파 캔버스 텍스처로 구워 캐시한다.
 * 런타임 스프라이트는 항상 `origin=(0.5, 0.5), scale=(1, 1), angle=0` 정수 좌표로만 그려진다.
 */
function ensureCarryWeaponTexture(
  scene: PlaySceneContext,
  textureKey: string,
  hilt: HiltGeometry,
  sizeScale: number,
  targetTipDeg: number,
  flipY: boolean,
): string | null {
  const textures = scene.textures as unknown as {
    exists?: (key: string) => boolean;
    get?: (key: string) => { getSourceImage?: () => unknown } | undefined;
    addCanvas?: (key: string, canvas: HTMLCanvasElement) => { setFilter?: (mode: number) => void } | null;
  };
  if (
    typeof document === "undefined" ||
    !textures ||
    typeof textures.exists !== "function" ||
    typeof textures.get !== "function" ||
    typeof textures.addCanvas !== "function"
  ) {
    return null;
  }
  const qScale = Math.max(20, Math.round(sizeScale * 100));
  const qDeg = Math.round(targetTipDeg);
  const bakedKey = `__oprn_carry_weapon:${textureKey}:${qScale}:${qDeg}:${flipY ? 1 : 0}`;
  if (textures.exists(bakedKey)) return bakedKey;
  if (failedCarryWeaponKeys.has(bakedKey)) return null;

  try {
    const source = textures.get(textureKey)?.getSourceImage?.() as HTMLImageElement | HTMLCanvasElement | undefined;
    if (!source || !("width" in source) || source.width <= 0 || source.height <= 0) return null;
    const w = source.width;
    const h = source.height;
    const srcCanvas = document.createElement("canvas");
    srcCanvas.width = w;
    srcCanvas.height = h;
    const srcCtx = srcCanvas.getContext("2d");
    if (!srcCtx) return null;
    srcCtx.drawImage(source, 0, 0);
    const srcData = srcCtx.getImageData(0, 0, w, h).data;

    const outCanvas = document.createElement("canvas");
    outCanvas.width = CARRY_CANVAS_SIZE;
    outCanvas.height = CARRY_CANVAS_SIZE;
    const outCtx = outCanvas.getContext("2d");
    if (!outCtx) return null;
    const outImg = outCtx.createImageData(CARRY_CANVAS_SIZE, CARRY_CANVAS_SIZE);
    const dst = outImg.data;

    const tipOffsetDeg = flipY ? -hilt.baseTipAngleDeg : hilt.baseTipAngleDeg;
    const rad = ((targetTipDeg - tipOffsetDeg) * Math.PI) / 180;
    const cosA = Math.cos(rad);
    const sinA = Math.sin(rad);
    const invScaleX = qScale / 100;
    const invScaleY = flipY ? -invScaleX : invScaleX;

    const hitR = [0, 0, 0, 0];
    const hitG = [0, 0, 0, 0];
    const hitB = [0, 0, 0, 0];

    for (let dy = 0; dy < CARRY_CANVAS_SIZE; dy += 1) {
      for (let dx = 0; dx < CARRY_CANVAS_SIZE; dx += 1) {
        let hitCount = 0;
        let sumR = 0;
        let sumG = 0;
        let sumB = 0;
        for (let s = 0; s < SUBPIXEL_OFFSETS.length; s += 1) {
          const [oxOff, oyOff] = SUBPIXEL_OFFSETS[s]!;
          const wx = dx + 0.5 + oxOff - CARRY_CANVAS_CENTER;
          const wy = dy + 0.5 + oyOff - CARRY_CANVAS_CENTER;
          const rx = wx * cosA + wy * sinA;
          const ry = -wx * sinA + wy * cosA;
          const tx = Math.floor(rx / invScaleX + hilt.originX * w);
          const ty = Math.floor(ry / invScaleY + hilt.originY * h);
          if (tx >= 0 && tx < w && ty >= 0 && ty < h) {
            const idx = (ty * w + tx) * 4;
            if ((srcData[idx + 3] ?? 0) > 96) {
              const r = srcData[idx]!;
              const g = srcData[idx + 1]!;
              const b = srcData[idx + 2]!;
              hitR[hitCount] = r;
              hitG[hitCount] = g;
              hitB[hitCount] = b;
              sumR += r;
              sumG += g;
              sumB += b;
              hitCount += 1;
            }
          }
        }
        if (hitCount >= 2) {
          const meanR = sumR / hitCount;
          const meanG = sumG / hitCount;
          const meanB = sumB / hitCount;
          let bestIdx = 0;
          let bestDist = Infinity;
          for (let i = 0; i < hitCount; i += 1) {
            const dr = hitR[i]! - meanR;
            const dg = hitG[i]! - meanG;
            const db = hitB[i]! - meanB;
            const d2 = dr * dr + dg * dg + db * db;
            if (d2 < bestDist) {
              bestDist = d2;
              bestIdx = i;
            }
          }
          const di = (dy * CARRY_CANVAS_SIZE + dx) * 4;
          dst[di] = hitR[bestIdx]!;
          dst[di + 1] = hitG[bestIdx]!;
          dst[di + 2] = hitB[bestIdx]!;
          dst[di + 3] = 255;
        }
      }
    }

    outCtx.putImageData(outImg, 0, 0);
    const registered = textures.addCanvas(bakedKey, outCanvas);
    if (!registered) {
      failedCarryWeaponKeys.add(bakedKey);
      return null;
    }
    registered.setFilter?.(0);
    return bakedKey;
  } catch {
    failedCarryWeaponKeys.add(bakedKey);
    return null;
  }
}

export function syncDetachedIdleWeapon(scene: PlaySceneContext, visible: boolean, _deltaMs = 16.67): void {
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

  const hilt = detectHiltGeometry(scene, textureKey);
  const charScale = scene.map ? playerCharacterScale(scene) : 1;
  const { px, py, baseDepth, unitScale } = visualFootCenter(scene, charScale);
  const weaponVisualMult = weapon?.actionWeapon?.visualScale ?? 1;
  const baseCarryScale =
    archetype === "heavy"
      ? 0.6
      : archetype === "spear"
        ? 0.62
        : archetype === "dagger"
          ? 0.48
          : archetype === "ranged"
            ? 0.54
            : 0.56;
  const sizeScale = baseCarryScale * unitScale * weaponVisualMult;

  const runStep = activePlayerRunStep(scene);
  const isSprinting = runStep !== null;
  const isGuarding = Boolean(scene.actionCombatState?.guarding);
  const parryFlash = (scene.actionCombatState?.parryFlashMs ?? 0) > 0;
  // 보폭에 따른 앞뒤 손 스윙(정수 ±1px — 각도 흔들림을 빼서 픽셀 칼날이 부르르 떨리지 않게 고정!)
  const handStrideShift = isGuarding
    ? 0
    : isSprinting
      ? (runStep === 0 || runStep === 1 ? 1 : -1) * Math.round(charScale)
      : scene.moving
        ? (scene.walkFrame === 0 ? 1 : scene.walkFrame === 2 ? -1 : 0) * Math.round(charScale)
        : 0;

  const parryPush = (parryFlash ? 2 : 0) * Math.round(charScale);
  let hx = px;
  let hy = Math.round(py - 8 * charScale);
  let targetTipDeg = 0;
  let depth = baseDepth + 0.4;
  let flipY = hilt.bladeEdgeSign < 0;

  if (isGuarding) {
    const hasShield = resolveLeadShieldVisual(scene, project) !== null;
    if (hasShield) {
      // 한손 무기 + 방패 가드: 전방에는 방패를 세우고 한손 무기는 뒷손 허리춤에 반격 준비 자세로 빼서 겹침을 완전히 없앤다.
      switch (scene.facing) {
        case "up":
          hx = Math.round(px + 6 * charScale);
          hy = Math.round(py - 9 * charScale);
          targetTipDeg = -34;
          depth = Math.max(0, baseDepth - 0.45);
          flipY = hilt.bladeEdgeSign < 0;
          break;
        case "down":
          hx = Math.round(px - 6 * charScale);
          hy = Math.round(py - 8 * charScale);
          targetTipDeg = 128;
          depth = baseDepth + 0.45;
          flipY = hilt.bladeEdgeSign < 0;
          break;
        case "right":
          hx = Math.round(px - 3 * charScale);
          hy = Math.round(py - 7 * charScale);
          targetTipDeg = 34;
          depth = Math.max(0, baseDepth - 0.25);
          flipY = hilt.bladeEdgeSign < 0;
          break;
        case "left":
          hx = Math.round(px + 3 * charScale);
          hy = Math.round(py - 7 * charScale);
          targetTipDeg = 146;
          depth = Math.max(0, baseDepth - 0.25);
          flipY = hilt.bladeEdgeSign > 0;
          break;
      }
    } else {
      // 양손 무기(대형도끼·장창·활) 4방향 크로스가드: 장착 무기를 시선 전방 어깨/가슴 앞에 사선으로 굳건히 가로막아 세운다!
      switch (scene.facing) {
        case "up":
          hx = Math.round(px + 4 * charScale);
          hy = Math.round(py - 14 * charScale - parryPush);
          targetTipDeg = -150;
          depth = Math.max(0, baseDepth - 0.6);
          flipY = hilt.bladeEdgeSign < 0;
          break;
        case "down":
          hx = Math.round(px - 4 * charScale);
          hy = Math.round(py - 8 * charScale + parryPush);
          targetTipDeg = 30;
          depth = baseDepth + 0.6;
          flipY = hilt.bladeEdgeSign < 0;
          break;
        case "right":
          hx = Math.round(px + 6 * charScale + parryPush);
          hy = Math.round(py - 9 * charScale);
          targetTipDeg = -62;
          depth = baseDepth + 0.55;
          flipY = hilt.bladeEdgeSign < 0;
          break;
        case "left":
          hx = Math.round(px - 6 * charScale - parryPush);
          hy = Math.round(py - 9 * charScale);
          targetTipDeg = -118;
          depth = baseDepth + 0.55;
          flipY = hilt.bladeEdgeSign > 0;
          break;
      }
    }
  } else {
    switch (scene.facing) {
      case "right":
        if (isSprinting) {
          // 우향 질주: 허리 뒤쪽으로 낮게 흘려 쥔 전술 질주 파지 (+150° 후방 하단 — 얼굴 간섭 0%)
          hx = Math.round(px - 2 * charScale - handStrideShift);
          targetTipDeg = 150;
          depth = Math.max(0, baseDepth - 0.3);
          flipY = hilt.bladeEdgeSign > 0;
        } else {
          hx = Math.round(px + 2 * charScale + handStrideShift);
          targetTipDeg = 20;
          depth = baseDepth + 0.4;
          flipY = hilt.bladeEdgeSign < 0;
        }
        break;
      case "left":
        if (isSprinting) {
          // 좌향 질주: 우측 허리 뒤쪽으로 낮게 흘려 쥔 전술 질주 파지 (+30° 후방 하단 — 안면 관통 0%)
          hx = Math.round(px + 2 * charScale + handStrideShift);
          targetTipDeg = 30;
          depth = Math.max(0, baseDepth - 0.3);
          flipY = hilt.bladeEdgeSign < 0;
        } else {
          hx = Math.round(px - 2 * charScale - handStrideShift);
          targetTipDeg = 160;
          depth = baseDepth + 0.4;
          flipY = hilt.bladeEdgeSign > 0;
        }
        break;
      case "down":
        hx = Math.round(px - 5 * charScale);
        hy = Math.round(py - 8 * charScale + handStrideShift * 0.5);
        targetTipDeg = isSprinting ? 134 : 122;
        depth = baseDepth + 0.5;
        flipY = hilt.bladeEdgeSign < 0;
        break;
      case "up":
        hx = Math.round(px + 5 * charScale);
        hy = Math.round(py - 9 * charScale - handStrideShift * 0.5);
        targetTipDeg = isSprinting ? 48 : -38;
        depth = Math.max(0, baseDepth - 0.5);
        flipY = hilt.bladeEdgeSign < 0;
        break;
    }
  }

  const bakedKey = ensureCarryWeaponTexture(scene, textureKey, hilt, sizeScale, targetTipDeg, flipY);
  const effectiveKey = bakedKey ?? textureKey;

  let entry = existing;
  if (entry && entry.key !== effectiveKey) {
    if (typeof entry.sprite.setTexture === "function") {
      entry.sprite.setTexture(effectiveKey);
      entry.key = effectiveKey;
    } else {
      entry.sprite.destroy?.();
      activeIdleWeapons.delete(scene);
      entry = undefined;
    }
  }
  if (!entry) {
    const sprite = scene.add.sprite(0, 0, effectiveKey);
    entry = { sprite, key: effectiveKey };
    activeIdleWeapons.set(scene, entry);
  }

  if (bakedKey) {
    entry.sprite.setOrigin?.(0.5, 0.5);
    entry.sprite.setScale?.(1, 1);
    if ("angle" in entry.sprite) {
      (entry.sprite as { angle: number }).angle = 0;
    }
  } else {
    const tipOffsetDeg = flipY ? -hilt.baseTipAngleDeg : hilt.baseTipAngleDeg;
    entry.sprite.setOrigin?.(hilt.originX, hilt.originY);
    entry.sprite.setScale?.(sizeScale, flipY ? -sizeScale : sizeScale);
    if ("angle" in entry.sprite) {
      (entry.sprite as { angle: number }).angle = targetTipDeg - tipOffsetDeg;
    }
  }
  entry.sprite.setPosition?.(hx, hy);
  entry.sprite.setDepth?.(depth);
  entry.sprite.setAlpha?.(1);
  if (parryFlash && isGuarding) {
    entry.sprite.setTint?.(0xfff1a8)?.setTintMode?.(Phaser.TintModes.FILL);
  } else {
    entry.sprite.clearTint?.();
  }
}

const activeGuardShields = new WeakMap<PlaySceneContext, Phaser.GameObjects.Sprite>();
const activeGuardArcs = new WeakMap<PlaySceneContext, Phaser.GameObjects.Graphics>();

export function syncDetachedGuardShield(
  scene: PlaySceneContext,
  visible: boolean,
  parryFlash = false,
): void {
  const existing = activeGuardShields.get(scene);
  const existingArc = activeGuardArcs.get(scene);
  if (!visible) {
    if (existing) {
      existing.destroy?.();
      activeGuardShields.delete(scene);
    }
    if (existingArc) {
      existingArc.destroy?.();
      activeGuardArcs.delete(scene);
    }
    return;
  }
  const charScale = scene.map ? playerCharacterScale(scene) : 1;
  const { px, py, baseDepth } = visualFootCenter(scene, charScale);
  const aimRad = (AIM_DEG[scene.facing] * Math.PI) / 180;

  // 도트 외곽선 보존: 상시 벡터 원호(g.arc)는 띄우지 않고, 패링/가드 히트 순간(parryFlash)에만 전방 임팩트 호를 짧게 번쩍인다.
  if (parryFlash && typeof scene.add?.graphics === "function") {
    const g = existingArc ?? scene.add.graphics();
    if (!existingArc) activeGuardArcs.set(scene, g);
    g.clear();
    const arcRadius = 13 * charScale;
    const centerY = Math.round(py - 9 * charScale);
    const halfCone = (44 * Math.PI) / 180;
    g.setDepth?.(scene.facing === "up" ? Math.max(0, baseDepth - 0.65) : baseDepth + 0.65);
    g.lineStyle(Math.max(1.5, 2 * charScale), 0xffe066, 0.92);
    g.beginPath();
    g.arc(Math.round(px), centerY, arcRadius, aimRad - halfCone, aimRad + halfCone, false);
    g.strokePath();
  } else if (existingArc) {
    existingArc.clear();
  }

  if (typeof scene.add?.sprite !== "function") return;
  const project = store.getCurrent();
  const textureKey = resolveLeadShieldVisual(scene, project);
  if (!textureKey) {
    if (existing) {
      existing.destroy?.();
      activeGuardShields.delete(scene);
    }
    return;
  }

  const shield = existing ?? scene.add.sprite(0, 0, textureKey);
  if (!existing) activeGuardShields.set(scene, shield);

  const pushPx = (parryFlash ? 2 : 0) * Math.round(charScale);
  let sx = Math.round(px);
  let sy = Math.round(py - 9 * charScale);
  let sDepth = baseDepth + 0.6;
  switch (scene.facing) {
    case "up":
      sx = Math.round(px - 2 * charScale);
      sy = Math.round(py - 14 * charScale - pushPx);
      sDepth = Math.max(0, baseDepth - 0.55);
      break;
    case "down":
      sx = Math.round(px + 3 * charScale);
      sy = Math.round(py - 8 * charScale + pushPx);
      sDepth = baseDepth + 0.65;
      break;
    case "right":
      sx = Math.round(px + 6 * charScale + pushPx);
      sy = Math.round(py - 9 * charScale);
      sDepth = baseDepth + 0.6;
      break;
    case "left":
      sx = Math.round(px - 6 * charScale - pushPx);
      sy = Math.round(py - 9 * charScale);
      sDepth = baseDepth + 0.6;
      break;
  }
  shield.setOrigin?.(0.5, 0.5);
  shield.setScale?.(0.48 * charScale, 0.48 * charScale);
  shield.setPosition?.(sx, sy);
  shield.setDepth?.(sDepth);
  if (parryFlash) {
    shield.setTint?.(0xfff1a8)?.setTintMode?.(Phaser.TintModes.FILL);
  } else {
    shield.clearTint?.();
  }
}

/**
 * 전용 순간 회피(B/Ctrl/더블탭 Shift) 발동 시 과장된 청록 얼룩 대신 절제된 2겹 도트 실루엣 잔상만 짧게 남긴다.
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

  [0, 50].forEach((delayMs, idx) => {
    const spawnOne = (): void => {
      if (!scene.actionCombatState || !scene.player) return;
      const curKey = scene.player.texture?.key ?? texKey;
      if (!hasUsableTexture(scene, curKey)) return;
      const curFrame = scene.player.frame?.name ?? frameName;
      const ghost = scene.add.sprite(Math.round(scene.player.x), Math.round(scene.player.y), curKey, curFrame);
      ghost.setOrigin?.(scene.player.originX ?? originX, scene.player.originY ?? originY);
      ghost.setScale?.(scene.player.scaleX ?? baseScaleX, scene.player.scaleY ?? baseScaleY);
      ghost.setDepth?.(Math.max(0, (scene.player.depth ?? 10) - 0.2));
      ghost.setTint?.(0x7fd8ff)?.setTintMode?.(Phaser.TintModes.FILL);
      ghost.setAlpha?.(0.28 - idx * 0.11);
      scene.tweens.add({
        targets: ghost,
        alpha: 0,
        duration: 115,
        ease: "Linear",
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
