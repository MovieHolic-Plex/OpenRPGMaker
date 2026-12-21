import { actor1PoseSheetsForIndex } from "@/assets/actorPosesCharsets";
import { charsetFrameIndex, decodeCharsetFrameIndex } from "@/assets/easyrpgRtp";
import { syncLiftRide } from "@/player/playSceneLiftRide";
import { characterBaseOrigin } from "./characterOrigin";
// 타입만 가져온다. 값 import 는 phaser.esm.js 를 끌어와 모듈 평가 때 `window` 를 읽는다 —
// 노드 vitest 에서 이 파일을 거치는 테스트 약 200개가 「window is not defined」로 수집조차 안 됐다(ci-full 40165485978).
// 런타임에는 phaserRuntime 이 window.Phaser 를 꽂으므로 값은 전역 이름공간으로 읽는다(playSceneActionCombat 과 같다).
import type Phaser from "phaser";
import { ensureM2Runtime } from "@/player/interpreter/m2RuntimeState";
import type { StepResult } from "@/player/interpreter/types";
import { characterDepth, characterSpriteY, MAP_UPPER_LAYER_DEPTH } from "@/player/characterDepth";
import { runtimeMapWorldScale } from "@/player/runtimeViewScale";
import { screenOverlayHost } from "@/player/playSceneScreenEffects";
import { syncDoors } from "@/player/playSceneDoors";
import { syncFreezeFrame } from "@/player/playSceneFreezeFrame";
import type { PlaySceneContext } from "@/player/playSceneTypes";
import {
  isEmptySpriteLook,
  nextSpriteLook,
  normalizeLetterboxPercent,
  normalizeSpriteLook,
  spriteLookKey,
  type ParticlePreset,
  type SpriteLook,
} from "@/project/eventCommands/cinematicStaging";
import { mapTileSize } from "@/project/tileGeometry";
import { store } from "@/project/store";
import { isEmeraldMonsterStyle } from "@/project/emeraldMonsterStyle";
import { runtimeEventViewById, runtimeEventViewsForMap } from "@/project/runtimeEventState";
import { fieldGuidesOn, objectiveTargetViews } from "@/player/objectiveTarget";
import { objectiveArrowAim, objectiveRoute, type ObjectiveRoute } from "@/player/objectiveRoute";
import { currentObjective } from "@/player/zoneFeedback";
import { spentPage, storyPerson, STORY_PERSON_RADIUS } from "@/player/examineTargets";
import { paperPose, paperSheetDone, seededRandom, spawnPaperSheets, stepPaperSheet } from "@/player/paperFlutter";

/** Phaser.TintModes.FILL (Phaser 4). 값 import 없이 쓰려고 숫자로 둔다. */
const TINT_MODE_FILL = 1;

/**
 * 필드 연출 렌더러 — 파티클 · 캐릭터 모습 효과 · 레터박스.
 *
 * - 파티클: Phaser 파티클 이미터. 대상 캐릭터를 따라다닌다(startFollow). 그림은 장면마다 한 번 만든
 *   작은 캔버스 텍스처(점·별·연기·십자·물방울)라 에셋이 필요 없다.
 * - 모습 효과: 세션(`m2Runtime.screen.spriteLooks`)을 매 프레임 스프라이트에 입힌다. 이벤트 스프라이트는
 *   맵 동기화가 다시 만들거나 원점·배율을 되돌리므로, «한 번 적용» 이 아니라 매 프레임 덮어쓴다.
 *   포즈의 위치 이동은 원점(origin)으로 낸다 — y 를 건드리면 걷기 트윈과 다툰다.
 * - 레터박스: DOM 띠 두 장. 캔버스에 그리면 화면 기울기·물결이 띠까지 비튼다. z 28 = 그림(26)·화면 효과(27)
 *   위, 타이머(29)·HUD(30)·대사창(39) 아래 — 대사는 띠 위에 자막처럼 뜬다.
 */

const PARTICLE_DEPTH = 350_000;
const LETTERBOX_Z_INDEX = 28;

// ── 텍스처 ─────────────────────────────────────────────────────────

const TEX = {
  dot: "oprn-fx-dot",
  star: "oprn-fx-star",
  puff: "oprn-fx-puff",
  plus: "oprn-fx-plus",
  drop: "oprn-fx-drop",
  paper: "oprn-fx-paper",
  paperBack: "oprn-fx-paper-back",
  petal: "oprn-fx-petal",
} as const;

/**
 * 떼어낸 캔버스에 다 그린 뒤 `addCanvas` 로 넘긴다. `createCanvas` 후 그리고 `refresh()` 하면
 * 이 런타임에서 픽셀이 안 나온다(characterShadow.ts 의 2026-08-29 실측).
 */
function canvasTexture(scene: PlaySceneContext, key: string, size: number, draw: (ctx: CanvasRenderingContext2D, size: number) => void): void {
  if (scene.textures.exists(key) || typeof document === "undefined") return;
  const canvas = document.createElement("canvas");
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext("2d");
  if (!ctx) return;
  draw(ctx, size);
  scene.textures.addCanvas(key, canvas);
}

function softCircle(ctx: CanvasRenderingContext2D, size: number, inner: number): void {
  const r = size / 2;
  const gradient = ctx.createRadialGradient(r, r, 0, r, r, r);
  gradient.addColorStop(0, "rgba(255,255,255,1)");
  gradient.addColorStop(inner, "rgba(255,255,255,0.85)");
  gradient.addColorStop(1, "rgba(255,255,255,0)");
  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, size, size);
}

function ensureFxTextures(scene: PlaySceneContext): void {
  canvasTexture(scene, TEX.dot, 8, (ctx, size) => softCircle(ctx, size, 0.35));
  canvasTexture(scene, TEX.puff, 24, (ctx, size) => softCircle(ctx, size, 0.2));
  canvasTexture(scene, TEX.drop, 4, (ctx) => {
    ctx.fillStyle = "#fff";
    ctx.fillRect(1, 0, 2, 4);
    ctx.fillRect(0, 1, 4, 2);
  });
  // 도트 화풍에 맞춰 별·십자는 픽셀로 찍는다(흐린 원은 연기·불티만).
  canvasTexture(scene, TEX.star, 7, (ctx) => {
    ctx.fillStyle = "#fff";
    ctx.fillRect(3, 0, 1, 7);
    ctx.fillRect(0, 3, 7, 1);
    ctx.fillRect(2, 2, 3, 3);
  });
  // 종이 한 장(도트): 흰 면·아래 그늘·글줄 셋. 꽃잎: 연분홍 둥근 조각 + 짙은 끝.
  // A4 낱장(가로 7 · 세로 9): 앞면은 흰 바탕에 글줄, 뒷면은 글줄 없이 그늘진 회청색(뒤집힐 때 면이 바뀌어 보인다).
  canvasTexture(scene, TEX.paper, 9, (ctx) => {
    ctx.fillStyle = "#aab1be"; ctx.fillRect(1, 0, 7, 9);
    ctx.fillStyle = "#ffffff"; ctx.fillRect(1, 0, 6, 8);
    ctx.fillStyle = "#8e96a4"; ctx.fillRect(2, 1, 4, 1); ctx.fillRect(2, 3, 4, 1); ctx.fillRect(2, 5, 3, 1);
  });
  canvasTexture(scene, TEX.paperBack, 9, (ctx) => {
    ctx.fillStyle = "#9ca4b3"; ctx.fillRect(1, 0, 7, 9);
    ctx.fillStyle = "#dfe4ec"; ctx.fillRect(1, 0, 6, 8);
  });
  canvasTexture(scene, TEX.petal, 4, (ctx) => {
    ctx.fillStyle = "#ffd1df"; ctx.fillRect(1, 0, 2, 1); ctx.fillRect(0, 1, 4, 2);
    ctx.fillStyle = "#e88aa8"; ctx.fillRect(1, 3, 2, 1); ctx.fillRect(3, 2, 1, 1);
  });
  canvasTexture(scene, TEX.plus, 5, (ctx) => {
    ctx.fillStyle = "#fff";
    ctx.fillRect(2, 0, 1, 5);
    ctx.fillRect(0, 2, 5, 1);
  });
}

// ── 파티클 ─────────────────────────────────────────────────────────

type ParticleRecipe = {
  readonly texture: string;
  /** true 면 한 번에 터뜨린다(explode). false 면 시간 동안 뿜는다. */
  readonly burst: boolean;
  readonly count: number;
  readonly config: (s: number) => Phaser.Types.GameObjects.Particles.ParticleEmitterConfig;
};

/** 수치는 16px 칸 기준 월드 px. s = 맵 세계 배율(칸이 큰 맵에서 같은 비율로 보이게). */
const RECIPES: Record<Exclude<ParticlePreset, "paper">, ParticleRecipe> = {
  sparkle: {
    texture: TEX.star, burst: false, count: 1,
    config: (s) => ({
      x: { min: -9 * s, max: 9 * s }, y: { min: -28 * s, max: -2 * s },
      speed: { min: 2 * s, max: 10 * s }, lifespan: 700, frequency: 70, quantity: 1,
      scale: { start: s, end: 0 }, alpha: { start: 1, end: 0 },
      tint: [0xfff6a0, 0xffffff, 0xffd860], blendMode: "ADD",
    }),
  },
  magic: {
    texture: TEX.dot, burst: false, count: 1,
    config: (s) => ({
      x: { min: -10 * s, max: 10 * s }, y: { min: -6 * s, max: 0 },
      speedX: { min: -6 * s, max: 6 * s }, speedY: { min: -34 * s, max: -14 * s },
      lifespan: 950, frequency: 45, quantity: 1,
      scale: { start: 0.9 * s, end: 0 }, alpha: { start: 0.95, end: 0 },
      tint: [0xb070ff, 0x7090ff, 0xe0b0ff], blendMode: "ADD",
    }),
  },
  heal: {
    texture: TEX.plus, burst: false, count: 1,
    config: (s) => ({
      x: { min: -9 * s, max: 9 * s }, y: { min: -20 * s, max: 0 },
      speedY: { min: -20 * s, max: -9 * s }, lifespan: 1000, frequency: 90, quantity: 1,
      scale: { start: s, end: 0.6 * s }, alpha: { start: 1, end: 0 },
      tint: [0x80ff90, 0xc0ffc0, 0x60e0a0], blendMode: "ADD",
    }),
  },
  fire: {
    texture: TEX.dot, burst: false, count: 2,
    config: (s) => ({
      x: { min: -6 * s, max: 6 * s }, y: { min: -4 * s, max: 0 },
      speedX: { min: -5 * s, max: 5 * s }, speedY: { min: -42 * s, max: -16 * s },
      lifespan: 620, frequency: 30, quantity: 2,
      scale: { start: 1.1 * s, end: 0.1 * s }, alpha: { start: 1, end: 0 },
      tint: [0xffe060, 0xff9a30, 0xff4a18], blendMode: "ADD",
    }),
  },
  smoke: {
    texture: TEX.puff, burst: false, count: 1,
    config: (s) => ({
      x: { min: -5 * s, max: 5 * s }, y: { min: -10 * s, max: -2 * s },
      speedX: { min: -5 * s, max: 5 * s }, speedY: { min: -22 * s, max: -8 * s },
      lifespan: 1500, frequency: 110, quantity: 1,
      scale: { start: 0.35 * s, end: 1.3 * s }, alpha: { start: 0.55, end: 0 },
      tint: [0x8a8a8a, 0xa0a0a0, 0x707070],
    }),
  },
  dust: {
    texture: TEX.puff, burst: true, count: 12,
    config: (s) => ({
      x: { min: -8 * s, max: 8 * s }, y: { min: -3 * s, max: 0 },
      speed: { min: 12 * s, max: 34 * s }, angle: { min: 190, max: 350 },
      gravityY: 30 * s, lifespan: 520,
      scale: { start: 0.25 * s, end: 0.75 * s }, alpha: { start: 0.65, end: 0 },
      tint: [0xb59670, 0xc8ad86, 0x9a7e5c], emitting: false,
    }),
  },
  explosion: {
    texture: TEX.dot, burst: true, count: 44,
    config: (s) => ({
      y: { min: -14 * s, max: -6 * s },
      speed: { min: 30 * s, max: 120 * s }, angle: { min: 0, max: 360 },
      lifespan: { min: 380, max: 720 },
      scale: { start: 1.6 * s, end: 0 }, alpha: { start: 1, end: 0 },
      tint: [0xffffff, 0xffe060, 0xff8a30, 0xff3a18], blendMode: "ADD", emitting: false,
    }),
  },
  // paper(떨군 서류)는 이미터가 아니다 — playPaperFlutter(paperFlutter.ts).
  // 바람에 흩날리는 꽃잎 — 대상 위쪽에서 비스듬히 흘러내린다.
  petals: {
    texture: TEX.petal, burst: false, count: 1,
    config: (s) => ({
      x: { min: -40 * s, max: 40 * s }, y: { min: -48 * s, max: -30 * s },
      speedX: { min: 6 * s, max: 22 * s }, speedY: { min: 8 * s, max: 20 * s },
      lifespan: 2200, frequency: 120, quantity: 1,
      rotate: { start: 0, end: 360 }, scale: { start: s, end: 0.8 * s }, alpha: { start: 1, end: 0 },
    }),
  },
  splash: {
    texture: TEX.drop, burst: true, count: 26,
    config: (s) => ({
      x: { min: -6 * s, max: 6 * s }, y: { min: -2 * s, max: 0 },
      speed: { min: 34 * s, max: 78 * s }, angle: { min: 230, max: 310 },
      gravityY: 240 * s, lifespan: 720,
      scale: { start: s, end: 0.5 * s }, alpha: { start: 1, end: 0.2 },
      tint: [0xa8dcff, 0xffffff, 0x6aaee8], emitting: false,
    }),
  },
};

type ParticleStep = Extract<StepResult, { kind: "particleEffect" }>;

function targetSprite(scene: PlaySceneContext, target: ParticleStep["target"], currentEventId: string | undefined): Phaser.GameObjects.Sprite | undefined {
  if (target.kind === "player") return scene.player;
  if (target.kind === "event") return scene.eventSprites.get(target.eventId || currentEventId || "");
  return undefined;
}

/** 파티클 한 번. 다 사라지면(뿜기 시간 + 수명) 이행되는 약속을 돌려준다 — wait 면 흐름이 기다린다. */
export function playParticleEffect(scene: PlaySceneContext, step: ParticleStep, currentEventId?: string, depth: number = PARTICLE_DEPTH): Promise<void> {
  ensureFxTextures(scene);
  // 크기(%)는 입자 그림과 퍼지는 거리를 함께 키운다(레시피 수치가 모두 s 배) — 1배 화면에서 서류·불티가 점으로 보이던 것을 키운다.
  const scale = runtimeMapWorldScale(scene) * ((step.sizePercent ?? 100) / 100);
  const sprite = targetSprite(scene, step.target, currentEventId);
  const size = mapTileSize(scene.map);
  // 칸 대상은 칸 발밑 중앙(캐릭터 원점과 같은 기준)에 둔다.
  const x = sprite ? sprite.x : step.target.kind === "tile" ? (step.target.x + 0.5) * size : scene.player?.x ?? 0;
  const y = sprite ? sprite.y : step.target.kind === "tile" ? characterSpriteY(step.target.y, size) : scene.player?.y ?? 0;
  // 서류는 이미터가 아니라 낱장 시뮬레이션이다 — 튀어 오르고, 흔들리며 내려와, 바닥에 눕는다(paperFlutter.ts).
  if (step.preset === "paper") return playPaperFlutter(scene, x, y, scale, step.durationMs, depth);
  const recipe = RECIPES[step.preset];
  // 따라가는 이미터는 원점(0,0)에 만든다. startFollow 는 입자를 대상의 월드 좌표에 뿌리는데 이미터 위치도
  // 그리기 변환에 더해져, 대상 자리에 만들면 좌표가 두 번 더해져 화면 밖에 그려졌다(2026-10-02 실측).
  const emitter = scene.add.particles(sprite ? 0 : x, sprite ? 0 : y, recipe.texture, recipe.config(scale));
  emitter.setDepth(depth);
  if (sprite) emitter.startFollow(sprite);
  const longestLife = step.preset === "petals" ? 2400 : 1500;
  return new Promise((resolve) => {
    const finish = (): void => {
      emitter.destroy();
      resolve();
    };
    if (recipe.burst) {
      emitter.explode(recipe.count);
      // 긴 시간을 주면 그동안 몇 번 더 터뜨린다(연쇄 폭발·계속 튀는 물보라).
      const repeats = Math.max(0, Math.floor(step.durationMs / 700) - 1);
      for (let index = 1; index <= repeats; index += 1) {
        scene.time.delayedCall(index * 700, () => emitter.explode(Math.ceil(recipe.count * 0.6)));
      }
      scene.time.delayedCall(Math.max(step.durationMs, 400) + longestLife, finish);
      return;
    }
    scene.time.delayedCall(step.durationMs, () => emitter.stop());
    scene.time.delayedCall(step.durationMs + longestLife, finish);
  });
}

/** 떨군 서류 낱장들. 바닥에 내려앉아 잠시 남았다가 사라지면 약속이 이행된다. 공중에서는 인물 위, 바닥에서는 인물 아래. */
function playPaperFlutter(scene: PlaySceneContext, x: number, y: number, s: number, durationMs: number, depth: number): Promise<void> {
  // 시간이 길면 더 많이 흩어진다(1.8초 = 9장).
  const count = Math.max(4, Math.min(14, Math.round(durationMs / 200)));
  const sheets = spawnPaperSheets(x, y, count, s, seededRandom(Math.round(x * 31 + y * 17 + scene.time.now)));
  const images = sheets.map(() => scene.add.image(0, 0, TEX.paper).setDepth(depth));
  return new Promise((resolve) => {
    let done = false;
    const finish = (): void => {
      if (done) return;
      done = true;
      scene.events.off("update", tick);
      scene.events.off("shutdown", finish);
      for (const image of images) image.destroy();
      resolve();
    };
    const tick = (_time: number, deltaMs: number): void => {
      const dt = Math.min(0.05, Math.max(0, deltaMs) / 1000);
      let alive = 0;
      sheets.forEach((sheet, index) => {
        stepPaperSheet(sheet, dt, s);
        const image = images[index]!;
        if (paperSheetDone(sheet)) { image.setVisible(false); return; }
        alive += 1;
        const pose = paperPose(sheet, s);
        const key = pose.back ? TEX.paperBack : TEX.paper;
        if (image.texture.key !== key) image.setTexture(key);
        image.setPosition(Math.round(pose.x), Math.round(pose.y)).setAngle(pose.angle).setScale(pose.scaleX, pose.scaleY).setAlpha(pose.alpha);
        // 내려앉은 종이는 바닥 그림이다 — 서 있는 인물 발밑에 깔린다.
        if (pose.landed) image.setDepth(characterDepth("below", pose.y));
      });
      if (alive === 0) finish();
    };
    scene.events.on("update", tick);
    scene.events.once("shutdown", finish);
    // 장면이 멈춰 update 가 안 와도(창이 숨겨짐) 약속은 끝난다.
    scene.time.delayedCall(12_000, finish);
  });
}

// ── 캐릭터 모습 효과 ─────────────────────────────────────────────────

type SpriteLookStep = Extract<StepResult, { kind: "spriteLook" }>;

function lookKeyFor(scene: PlaySceneContext, target: SpriteLookStep["target"], currentEventId: string | undefined): string {
  if (target.kind === "player") return spriteLookKey({ kind: "player" });
  return spriteLookKey({ kind: "event", mapId: scene.session.currentMapId, eventId: target.eventId || currentEventId || "" });
}

/** 「모습 효과」 명령을 세션에 적는다. 그리기는 매 프레임 `updateFieldStaging`. */
export function applySpriteLookStep(scene: PlaySceneContext, step: SpriteLookStep, currentEventId?: string): void {
  const screen = ensureM2Runtime(scene.session).screen;
  const key = lookKeyFor(scene, step.target, currentEventId);
  const looks = { ...(screen.spriteLooks ?? {}) };
  const next = nextSpriteLook(looks[key], step.fields);
  if (isEmptySpriteLook(next)) delete looks[key];
  else looks[key] = next;
  if (Object.keys(looks).length > 0) screen.spriteLooks = looks;
  else delete screen.spriteLooks;
}

/** 효과를 입히기 전 값. 효과가 풀리면 이것으로 돌려놓는다(이동 경로가 준 불투명도 등을 지키려고). */
type AppliedLook = {
  readonly alpha: number;
  readonly baseScaleX: number;
  baseTextureKey: string | undefined;
  baseFrameName: string | number | undefined;
  poseTextureActive: boolean;
  poseFrameOverride: boolean;
  poseStartedAt: number;
  activeActionPose: ActionPoseKind | undefined;
  curOffsetX: number;
  curOffsetY: number;
  curAngle: number;
  curSquash: number;
  lastFrameAt: number;
  lastGhostAt: number;
  lastX: number;
  lastY: number;
};

type ActionPoseKind = "slash" | "guard" | "hurt" | "push";
const ACTOR1_BASE_TEXTURE = "tex_easyrpg_charset_actor1";

const applied = new WeakMap<object, AppliedLook>();

const POSE_ORIGIN: Record<NonNullable<SpriteLook["pose"]>, { x: number; y: number; angle: number }> = {
  // 원점을 바꿔 회전 뒤에도 몸이 발밑 줄 위에 눕게 한다.
  // angle 90: 로컬 (u,v) → 화면 (-v, u). 바닥 = (1-ox)·w = 0 → ox = 1, 가로 가운데 → oy = 0.5.
  // angle -90 은 거울상이라 ox = 0.
  fallen: { x: 1, y: 0.5, angle: 90 },
  fallenLeft: { x: 0, y: 0.5, angle: -90 },
  crouch: { x: 0.5, y: 1, angle: 0 },
  float: { x: 0.5, y: 1, angle: 0 },
  slash: { x: 0.5, y: 1, angle: 0 },
  guard: { x: 0.5, y: 1, angle: 0 },
  hurt: { x: 0.5, y: 1, angle: 0 },
  push: { x: 0.5, y: 1, angle: 0 },
};

function isActionPose(pose: SpriteLook["pose"]): pose is ActionPoseKind {
  return pose === "slash" || pose === "guard" || pose === "hurt" || pose === "push";
}

function numericFrame(frameName: string | number | undefined): number | undefined {
  if (typeof frameName === "number" && Number.isFinite(frameName)) return frameName;
  if (typeof frameName === "string" && /^\d+$/u.test(frameName)) return Number(frameName);
  return undefined;
}

/**
 * Tier 1: Actor1(0~7) 스프라이트에 액션 포즈(slash/guard/hurt/push)가 걸리면 이미 구워진 ActorPoses 시트를 자동 적용한다.
 * 시트가 없거나 Actor1이 아닌 일반 NPC면 false를 반환해 Tier 0 프로시저럴(기울기·스쿼시)로 폴백한다.
 */
function applyActor1ActionPoseTexture(
  scene: PlaySceneContext,
  sprite: Phaser.GameObjects.Sprite,
  state: AppliedLook,
  pose: ActionPoseKind,
  now: number,
): boolean {
  if (state.baseTextureKey !== ACTOR1_BASE_TEXTURE) return false;
  const baseFrame = numericFrame(state.baseFrameName);
  if (baseFrame === undefined) return false;
  if (typeof sprite.setTexture !== "function" || typeof sprite.setFrame !== "function") return false;
  const decoded = decodeCharsetFrameIndex(baseFrame);
  const sheets = actor1PoseSheetsForIndex(decoded.characterIndex);
  if (!sheets) return false;
  const textureKey = pose === "push" ? sheets.minigameTextureKey : sheets.combatTextureKey;
  if (typeof scene.textures?.exists !== "function" || !scene.textures.exists(textureKey)) return false;
  const slot = pose === "slash" ? 2 : pose === "guard" ? 5 : pose === "hurt" ? 7 : 6;
  if (state.activeActionPose !== pose) {
    state.activeActionPose = pose;
    state.poseStartedAt = now;
  }
  const elapsed = Math.max(0, now - state.poseStartedAt);
  // 0 → 1 → 2 액션 3프레임 전개(80ms 간격, 가드/피격은 1↔2 유지)
  const pattern = pose === "guard" || pose === "hurt"
    ? (elapsed < 90 ? 1 : 2)
    : Math.min(2, Math.floor(elapsed / 75));
  if (sprite.texture?.key !== textureKey) sprite.setTexture(textureKey);
  sprite.setFrame(charsetFrameIndex({ characterIndex: slot, direction: decoded.direction, pattern }));
  state.poseTextureActive = true;
  return true;
}

function restoreBasePoseTexture(sprite: Phaser.GameObjects.Sprite, state: AppliedLook): void {
  if (!state.poseTextureActive && !state.poseFrameOverride) return;
  const hadTextureSwap = state.poseTextureActive;
  state.poseTextureActive = false;
  state.poseFrameOverride = false;
  state.activeActionPose = undefined;
  if (hadTextureSwap && state.baseTextureKey && typeof sprite.setTexture === "function" && sprite.texture?.key !== state.baseTextureKey) {
    sprite.setTexture(state.baseTextureKey);
  }
  if (state.baseFrameName !== undefined && typeof sprite.setFrame === "function") {
    sprite.setFrame(state.baseFrameName);
  }
}

/**
 * Tier 0: 포즈 시트가 없는 일반 NPC용 프로시저럴 모션 폴백.
 * 걷기 칩셋의 팔다리 전개 프레임(pattern 0 ↔ 2) + 상체 기울임 + 짧은 포물선 홉(liftPx)으로 몸동작을 살린다.
 */
function proceduralActionPose(
  sprite: Phaser.GameObjects.Sprite,
  state: AppliedLook,
  pose: ActionPoseKind,
  now: number,
): { angle: number; squash: number; liftPx: number } {
  if (state.activeActionPose !== pose) {
    state.activeActionPose = pose;
    state.poseStartedAt = now;
  }
  const elapsed = Math.max(0, now - state.poseStartedAt);
  const frameNum = numericFrame(state.baseFrameName);
  const decoded = frameNum !== undefined ? decodeCharsetFrameIndex(frameNum) : undefined;
  const dir = decoded?.direction ?? "right";
  const sign = dir === "left" ? -1 : 1;

  // 팔다리가 앞으로 뻗는 걷기 프레임(0 ↔ 2)을 빠르게 교차해 "휘두름/밀침/비틀거림" 느낌을 부여
  if (decoded && typeof sprite.setFrame === "function") {
    const stride = (pose === "slash" || pose === "push")
      ? (Math.floor(elapsed / 65) % 2 === 0 ? 0 : 2)
      : pose === "hurt" ? 2 : 1;
    sprite.setFrame(charsetFrameIndex({ characterIndex: decoded.characterIndex, direction: decoded.direction, pattern: stride }));
    state.poseFrameOverride = true;
  }

  switch (pose) {
    case "slash": {
      // 돌진 순간 살짝 3.5px 공중 홉 + 앞으로 숙임
      const hop = Math.sin(Math.min(1, elapsed / 170) * Math.PI) * 3.8;
      return { angle: sign * 12, squash: 1.06, liftPx: hop };
    }
    case "push": {
      const hop = Math.sin(Math.min(1, elapsed / 150) * Math.PI) * 2.4;
      return { angle: sign * 14, squash: 0.93, liftPx: hop };
    }
    case "guard":
      return { angle: -sign * 6, squash: 0.88, liftPx: 0 };
    case "hurt": {
      // 맞는 순간 살짝 위로 2.5px 들렸다가 내려앉는 피격 반동
      const recoilHop = Math.sin(Math.min(1, elapsed / 160) * Math.PI) * 2.8;
      return { angle: -sign * 14, squash: 0.82, liftPx: recoilHop };
    }
  }
}

function hexToInt(hex: string): number {
  return Number.parseInt(hex.slice(1), 16);
}

function lookTargets(scene: PlaySceneContext): Array<[Phaser.GameObjects.Sprite, SpriteLook | undefined]> {
  const looks = scene.session.m2Runtime?.screen.spriteLooks;
  const result: Array<[Phaser.GameObjects.Sprite, SpriteLook | undefined]> = [];
  if (scene.player) result.push([scene.player, looks?.player]);
  for (const [eventId, sprite] of scene.eventSprites) {
    result.push([sprite, looks?.[spriteLookKey({ kind: "event", mapId: scene.session.currentMapId, eventId })]]);
  }
  return result;
}

function applyLook(scene: PlaySceneContext, sprite: Phaser.GameObjects.Sprite, raw: SpriteLook | undefined, now: number): void {
  const look = raw ? normalizeSpriteLook(raw) : undefined;
  const state = applied.get(sprite);
  const baseOrigin = characterBaseOrigin(sprite);
  if (isEmptySpriteLook(look)) {
    if (!state) return;
    // 풀기 — 맵 동기화가 쓰는 기본값(저작 발 기준점 · 정비율 · 회전 0 · 원래 텍스처)으로 되돌린다.
    restoreBasePoseTexture(sprite, state);
    sprite.clearTint();
    sprite.setFlipX(false);
    sprite.setAngle(0);
    sprite.setOrigin(baseOrigin.x, baseOrigin.y);
    sprite.setScale(state.baseScaleX);
    sprite.setAlpha(state.alpha);
    applied.delete(sprite);
    return;
  }
  const current: AppliedLook = state ?? {
    alpha: sprite.alpha,
    baseScaleX: sprite.scaleX || 1,
    baseTextureKey: sprite.texture?.key,
    baseFrameName: sprite.frame?.name,
    poseTextureActive: false,
    poseFrameOverride: false,
    poseStartedAt: now,
    activeActionPose: undefined,
    curOffsetX: 0,
    curOffsetY: 0,
    curAngle: 0,
    curSquash: 1,
    lastFrameAt: now,
    lastGhostAt: now,
    lastX: sprite.x,
    lastY: sprite.y,
  };
  if (!state) applied.set(sprite, current);
  const definite = look as SpriteLook;

  if (definite.tint) {
    if (definite.tintFill) sprite.setTint(hexToInt(definite.tint)).setTintMode(TINT_MODE_FILL);
    else sprite.setTint(hexToInt(definite.tint));
  } else sprite.clearTint();
  sprite.setFlipX(definite.flip === true);

  if (!current.poseTextureActive && !current.poseFrameOverride) {
    current.baseTextureKey = sprite.texture?.key;
    current.baseFrameName = sprite.frame?.name;
  }

  let actionFallback: { angle: number; squash: number; liftPx: number } | undefined;
  if (isActionPose(definite.pose)) {
    const appliedSheet = applyActor1ActionPoseTexture(scene, sprite, current, definite.pose, now);
    if (!appliedSheet) {
      if (current.poseTextureActive) restoreBasePoseTexture(sprite, current);
      actionFallback = proceduralActionPose(sprite, current, definite.pose, now);
    }
  } else {
    restoreBasePoseTexture(sprite, current);
  }

  const pose = definite.pose ? POSE_ORIGIN[definite.pose] : { x: 0.5, y: 1, angle: 0 };
  const fallen = definite.pose === "fallen" || definite.pose === "fallenLeft";
  const worldScale = runtimeMapWorldScale(scene);
  const width = Math.max(1, sprite.width);
  const height = Math.max(1, sprite.height);
  const effScaleX = Math.max(0.0001, current.baseScaleX);

  // 부드러운 탄력 보간(τ ≈ 28ms): 뚝뚝 순간이동하지 않고 훅 달려들고 튕겨나가는 감속 모션
  const dt = Math.max(0, Math.min(80, now - current.lastFrameAt));
  current.lastFrameAt = now;
  const k = dt === 0 ? 1 : 1 - Math.exp(-dt / 28);
  const targetOx = definite.offsetX ?? 0;
  const targetOy = (definite.offsetY ?? 0) - (actionFallback?.liftPx ?? 0);
  const targetAngle = pose.angle + (actionFallback?.angle ?? 0) + (definite.angle ?? 0);
  const targetSquash = definite.squash ?? (definite.pose === "crouch" ? 0.75 : actionFallback?.squash ?? 1);

  current.curOffsetX += (targetOx - current.curOffsetX) * k;
  current.curOffsetY += (targetOy - current.curOffsetY) * k;
  // fallen(±90°)은 즉시 눕히고, 작은 기울기만 보간
  current.curAngle = fallen ? targetAngle : current.curAngle + (targetAngle - current.curAngle) * k;
  current.curSquash += (targetSquash - current.curSquash) * k;

  let originX = fallen ? pose.x : baseOrigin.x;
  let originY = fallen ? pose.y : baseOrigin.y;
  if (definite.pose === "float") {
    // 위로 3~7px 오르내림. 원점으로 올리므로 걷기 트윈의 y 와 다투지 않는다.
    const lift = (5 + 2 * Math.sin(now / 420)) * worldScale / effScaleX;
    originY = baseOrigin.y + lift / height;
  }
  const shiverPx = definite.shiver ? Math.sin(now / 22) * 2.4 : 0;
  const dx = current.curOffsetX + shiverPx;
  const dy = current.curOffsetY;
  if (Math.abs(dx) > 0.05) originX -= (dx * worldScale) / (effScaleX * width);
  if (Math.abs(dy) > 0.05) originY -= (dy * worldScale) / (effScaleX * height);

  sprite.setOrigin(originX, originY);
  sprite.setAngle(current.curAngle);

  const squashY = current.curSquash;
  const squashX = Math.abs(squashY - 1) < 0.005 ? 1 : 1 + (1 - squashY) * 0.42;
  sprite.setScale(current.baseScaleX * squashX, current.baseScaleX * squashY);
  sprite.setAlpha(definite.alpha ?? current.alpha);

  if (definite.afterimage) spawnAfterimage(scene, sprite, current, now);
}

/** 잔상 — 움직였을 때만 50ms 마다 한 장. 서 있을 때 잔상이 겹겹이 쌓이면 그냥 진한 그림자다. */
function spawnAfterimage(scene: PlaySceneContext, sprite: Phaser.GameObjects.Sprite, state: AppliedLook, now: number): void {
  const moved = Math.abs(sprite.x - state.lastX) + Math.abs(sprite.y - state.lastY);
  if (moved < 0.5 || now - state.lastGhostAt < 50) return;
  state.lastGhostAt = now;
  state.lastX = sprite.x;
  state.lastY = sprite.y;
  const ghost = scene.add.image(sprite.x, sprite.y, sprite.texture.key, sprite.frame.name);
  ghost.setOrigin(sprite.originX, sprite.originY);
  ghost.setScale(sprite.scaleX, sprite.scaleY);
  ghost.setAngle(sprite.angle);
  ghost.setFlipX(sprite.flipX);
  ghost.setTint(0x9ec8ff).setTintMode(TINT_MODE_FILL);
  ghost.setAlpha(0.45);
  ghost.setDepth(sprite.depth - 1);
  scene.tweens.add({ targets: ghost, alpha: 0, duration: 300, onComplete: () => ghost.destroy() });
}

// ── 레터박스 ────────────────────────────────────────────────────────

const letterboxShown = new WeakMap<HTMLElement, number>();

function letterboxBar(host: HTMLElement, edge: "top" | "bottom"): HTMLElement {
  const testid = `runtime-letterbox-${edge}`;
  const existing = host.querySelector<HTMLElement>(`[data-testid='${testid}']`);
  if (existing) return existing;
  const bar = document.createElement("div");
  bar.className = `runtime-letterbox runtime-letterbox-${edge}`;
  bar.dataset.testid = testid;
  bar.setAttribute("aria-hidden", "true");
  Object.assign(bar.style, {
    position: "absolute",
    left: "0",
    right: "0",
    [edge]: "0",
    height: "0",
    background: "#000",
    pointerEvents: "none",
    zIndex: String(LETTERBOX_Z_INDEX),
    transitionProperty: "height",
    transitionTimingFunction: "ease-in-out",
  });
  host.append(bar);
  return bar;
}

/**
 * 대사창이 레터박스 띠 안쪽(보이는 그림 위)에 서도록 띠의 논리 px 높이를 무대에 알린다.
 * CSS(playSurface.css 「레터박스 안쪽」)가 `--runtime-letterbox-px` 에서 크롭 여백을 뺀 만큼만 창을 띠 밖으로 민다.
 * 무대 크기가 바뀌어도 맞도록 퍼센트가 같아도 높이를 다시 잰다(값이 같으면 쓰지 않는다).
 */
function syncLetterboxInset(host: HTMLElement, percent: number): void {
  if (percent <= 0) {
    if (host.dataset.letterbox === undefined) return;
    delete host.dataset.letterbox;
    host.style.setProperty("--runtime-letterbox-px", "0px");
    return;
  }
  const px = `${Math.round((host.clientHeight * percent) / 100)}px`;
  if (host.dataset.letterbox === String(percent) && host.style.getPropertyValue("--runtime-letterbox-px") === px) return;
  host.dataset.letterbox = String(percent);
  host.style.setProperty("--runtime-letterbox-px", px);
}

function syncLetterbox(scene: PlaySceneContext): void {
  const screen = scene.session.m2Runtime?.screen;
  // 전투가 열린 동안에는 필드 컷신 레터박스가 전투 창(.battle-stage) 위/아래를 자르지 않게 즉시 걷는다(jrpg1-02·03).
  const percent = scene.battleAbortController ? 0 : normalizeLetterboxPercent(screen?.letterbox);
  const host = screenOverlayHost(scene);
  if (!host) return;
  syncLetterboxInset(host, percent);
  if (letterboxShown.get(host) === percent) return;
  if (percent === 0 && !host.querySelector("[data-testid='runtime-letterbox-top']")) {
    letterboxShown.set(host, 0);
    return;
  }
  // 처음 보는 상태(새 게임·불러오기)는 전환 없이 그 상태로 선다.
  const first = !letterboxShown.has(host);
  const durationMs = first ? 0 : Math.max(0, screen?.letterboxDurationMs ?? 0);
  letterboxShown.set(host, percent);
  for (const edge of ["top", "bottom"] as const) {
    const bar = letterboxBar(host, edge);
    bar.style.transitionDuration = `${durationMs}ms`;
    bar.style.height = `${percent}%`;
    bar.dataset.percent = String(percent);
  }
}

// ── 매 프레임 ───────────────────────────────────────────────────────

export function updateFieldStaging(scene: PlaySceneContext): void {
  const now = scene.time?.now ?? 0;
  for (const [sprite, look] of lookTargets(scene)) applyLook(scene, sprite, look, now);
  syncLetterbox(scene);
  syncDoors(scene);
  syncFreezeFrame(scene);
  syncNearSparkles(scene, now);
  syncEventGlows(scene, now);
  // 저자가 안내 표시를 껐으면(system.fieldGuides "off"·"arrows") 목표 빛무리·화살표와 자동 조사 ▼ 를 그리지 않는다.
  // 저자가 단 page.glow·nearSparkle 은 그대로 둔다(위 두 줄). 출구 앞 「→ 목적지」 글자·화살표는 2026-11-01 사용자 요청
  // (폴른 스타 1.26 「문앞이나 이동하는 곳 앞에서 다음 위치뜨는거 … 진짜 별로다. 삭제해줘」)으로 기능째 지웠다 — "arrows" 는 저장본 호환용으로 "off" 와 같다.
  if (!fieldGuidesOn(store.getCurrent())) clearFieldGuides(scene);
  else {
    syncObjectiveMarkers(scene, now);
    syncExamineMarkers(scene, now);
  }
  syncLiftRide(scene);
}

/** 안내 표시(목표 빛무리·화살표, 조사 ▼)를 모두 걷는다 — system.fieldGuides "off". 왜(마왕 편의점 2026-10-30
 *  「너무 친절함 … 너무 많은 화살표도 짜증남」): 장면이 스스로 갈 곳을 보여 주는 이야기 게임에서는 자동 안내가 화면을 덮고 발견을 빼앗는다. */
function clearFieldGuides(scene: PlaySceneContext): void {
  const objective = objectiveMarkerStates.get(scene);
  if (objective) {
    for (const parts of objective.parts.values()) destroyObjectiveMarker(parts);
    objective.arrow?.destroy();
    objectiveMarkerStates.delete(scene);
  }
  const examine = examineMarkerStates.get(scene);
  if (examine) {
    for (const marker of examine.markers.values()) marker.destroy();
    examineMarkerStates.delete(scene);
  }
}

// ── 늘 빛나는 표지(page.glow) ────────────────────────────────────────────

const GLOW_TEX = { halo: "oprn-fx-glow-halo", ring: "oprn-fx-glow-ring" } as const;
const GLOW_HALO_DEPTH = 150_000;
const DEFAULT_GLOW_COLOR = 0x8fd8ff;

type GlowParts = {
  readonly halo: Phaser.GameObjects.Image;
  readonly core: Phaser.GameObjects.Image;
  readonly twinkles: Phaser.GameObjects.Particles.ParticleEmitter;
  readonly motes: Phaser.GameObjects.Particles.ParticleEmitter;
  readonly ring: Phaser.GameObjects.Image;
  readonly radiusPx: number;
  readonly phase: number;
  x: number;
  y: number;
};
type GlowState = { mapId: string; ids: readonly string[]; parts: Map<string, GlowParts>; nextCheck: number };
const glowStates = new WeakMap<PlaySceneContext, GlowState>();

function ensureGlowTextures(scene: PlaySceneContext): void {
  canvasTexture(scene, GLOW_TEX.halo, 64, (ctx, size) => softCircle(ctx, size, 0.05));
  canvasTexture(scene, GLOW_TEX.ring, 64, (ctx, size) => {
    ctx.strokeStyle = "#fff";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.arc(size / 2, size / 2, size / 2 - 3, 0, Math.PI * 2);
    ctx.stroke();
  });
}

function destroyGlow(parts: GlowParts): void {
  parts.halo.destroy();
  parts.core.destroy();
  parts.ring.destroy();
  parts.twinkles.destroy();
  parts.motes.destroy();
}

function glowColor(hex: string | undefined): number {
  return typeof hex === "string" && /^#[0-9a-f]{6}$/i.test(hex) ? Number.parseInt(hex.slice(1), 16) : DEFAULT_GLOW_COLOR;
}

/** 세이브 포인트처럼 page.glow 가 있는 이벤트 — 거리와 무관하게 늘 숨 쉬는 빛무리·반짝임·오르는 빛 알갱이·퍼지는 고리. */
function syncEventGlows(scene: PlaySceneContext, now: number): void {
  const map = scene.map;
  if (!map || !scene.session || !scene.add) return;
  let state = glowStates.get(scene);
  if (!state || state.mapId !== map.id) {
    for (const parts of state?.parts.values() ?? []) destroyGlow(parts);
    state = { mapId: map.id, ids: map.events.filter((event) => event.pages?.some((page) => page.glow)).map((event) => event.id), parts: new Map(), nextCheck: 0 };
    glowStates.set(scene, state);
  }
  if (state.ids.length === 0) return;
  if (now >= state.nextCheck) {
    state.nextCheck = now + 300;
    const project = store.getCurrent();
    const size = mapTileSize(map);
    const s = runtimeMapWorldScale(scene);
    for (const id of state.ids) {
      const view = runtimeEventViewById(project, map, scene.session, scene.eventPositions, id);
      const glow = view?.page?.glow;
      const existing = state.parts.get(id);
      if (!view || !glow) {
        if (existing) { destroyGlow(existing); state.parts.delete(id); }
        continue;
      }
      const x = (view.x + 0.5 + (glow.offsetX ?? 0)) * size;
      const y = (view.y + 0.35 + (glow.offsetY ?? 0)) * size;
      if (existing) { existing.x = x; existing.y = y; continue; }
      ensureFxTextures(scene);
      ensureGlowTextures(scene);
      const color = glowColor(glow.color);
      const radiusPx = Math.max(1, Math.min(3, glow.radius ?? 2)) * size;
      const halo = scene.add.image(x, y, GLOW_TEX.halo).setBlendMode("ADD").setTint(color).setDepth(GLOW_HALO_DEPTH);
      const core = scene.add.image(x, y, GLOW_TEX.halo).setBlendMode("ADD").setTint(0xffffff).setDepth(GLOW_HALO_DEPTH + 1);
      const ring = scene.add.image(x, y, GLOW_TEX.ring).setBlendMode("ADD").setTint(color).setDepth(GLOW_HALO_DEPTH + 2);
      const twinkles = scene.add.particles(x, y, TEX.star, {
        x: { min: -radiusPx * 0.75, max: radiusPx * 0.75 }, y: { min: -radiusPx * 0.9, max: radiusPx * 0.35 },
        lifespan: 650, frequency: 170, quantity: 1, speed: 0,
        scale: { start: 1.2 * s, end: 0 }, alpha: { start: 1, end: 0 },
        tint: [0xffffff, color, 0xfff6c0], blendMode: "ADD",
      });
      twinkles.setDepth(PARTICLE_DEPTH);
      const motes = scene.add.particles(x, y, TEX.dot, {
        x: { min: -size * 0.55, max: size * 0.55 }, y: { min: -size * 0.1, max: size * 0.3 },
        speedX: { min: -3 * s, max: 3 * s }, speedY: { min: -30 * s, max: -16 * s },
        lifespan: 1500, frequency: 110, quantity: 1,
        scale: { start: 0.8 * s, end: 0.1 * s }, alpha: { start: 0.95, end: 0 },
        tint: [color, 0xffffff], blendMode: "ADD",
      });
      motes.setDepth(PARTICLE_DEPTH);
      state.parts.set(id, { halo, core, ring, twinkles, motes, radiusPx, phase: (state.parts.size * 0.37) % 1, x, y });
    }
  }
  // 숨 쉬는 빛: 1.8초 주기로 빛무리가 커졌다 작아지고, 2.4초마다 고리가 퍼진다.
  // 더하기(ADD) 섞기라 밝은 돌바닥 위에서는 흰 덩이로 번져 바닥·석판 형태를 지웠다(2026-10-28 지하묘지 쉼터 결정, 적대 VQA).
  // 빛무리·흰 심지·고리를 예전의 절반 남짓으로 낮춰 표지로만 읽히게 한다.
  for (const parts of state.parts.values()) {
    const breath = 0.5 + 0.5 * Math.sin((now / 1800 + parts.phase) * Math.PI * 2);
    const haloSize = parts.radiusPx * 2 * (0.85 + 0.25 * breath);
    parts.halo.setPosition(parts.x, parts.y).setDisplaySize(haloSize, haloSize * 0.8).setAlpha(0.18 + 0.2 * breath);
    const coreSize = parts.radiusPx * (0.55 + 0.2 * (1 - breath));
    parts.core.setPosition(parts.x, parts.y).setDisplaySize(coreSize, coreSize).setAlpha(0.1 + 0.15 * breath);
    const ringT = ((now / 2400 + parts.phase) % 1);
    const ringSize = parts.radiusPx * (0.4 + 1.9 * ringT);
    parts.ring.setPosition(parts.x, parts.y + parts.radiusPx * 0.2).setDisplaySize(ringSize, ringSize * 0.5).setAlpha(0.45 * (1 - ringT));
    parts.twinkles.setPosition(parts.x, parts.y);
    parts.motes.setPosition(parts.x, parts.y);
  }
}

// ── 현재 목표의 다음 대상(목표 글이 가리키는 이벤트) — 거리와 무관하게 은은한 표시 ─────────────────
// 2026-10-29 VM 측정 판 5개(deepseek·terra escape, terra·flash·deepseek mystery) 판정자가 모두 「조사 위치가 눈에 안 띈다」:
// 조사 이벤트는 대개 투명이고 가까이 반짝임은 2칸 안에서 한 번뿐이다. 목표 글의 대상(objectiveTargetViews)에 숨 쉬는 금빛 빛무리와
// 바닥 고리를 늘 둔다 — 늘 빛나는 표지(page.glow)보다 옅게. 깊이는 그 칸 사물 줄(앞 줄 사람이 가린다, 주인공 얼굴을 덮지 않는다).

type ObjectiveMarkerParts = { readonly halo: Phaser.GameObjects.Image; readonly ring: Phaser.GameObjects.Image; readonly radiusPx: number; x: number; y: number };
type ObjectiveMarkerState = {
  mapId: string; text: string | null; parts: Map<string, ObjectiveMarkerParts>; nextCheck: number;
  /** 대상 칸 중심(월드 좌표) — 화면 밖이면 가장자리 화살표가 가리킨다. 늘 빛나는 표지가 붙은 대상도 포함. */
  points: { x: number; y: number }[];
  /** 대상 칸(points 와 같은 순서)과 그 칸들까지의 걸음 수 지도(objectiveRoute) — 화살표가 걸어갈 길을 따라 가리킨다. */
  tiles: { x: number; y: number }[];
  route: { key: string; route: ObjectiveRoute } | null;
  arrow: Phaser.GameObjects.Image | null;
};
const objectiveMarkerStates = new WeakMap<PlaySceneContext, ObjectiveMarkerState>();
const OBJECTIVE_MARKER_COLOR = 0xffe08a;

function destroyObjectiveMarker(parts: ObjectiveMarkerParts): void {
  parts.halo.destroy();
  parts.ring.destroy();
}

function syncObjectiveMarkers(scene: PlaySceneContext, now: number): void {
  const map = scene.map;
  if (!map || !scene.session || !scene.add) return;
  let state = objectiveMarkerStates.get(scene);
  if (!state || state.mapId !== map.id) {
    for (const parts of state?.parts.values() ?? []) destroyObjectiveMarker(parts);
    state?.arrow?.destroy();
    state = { mapId: map.id, text: null, parts: new Map(), nextCheck: 0, points: [], tiles: [], route: null, arrow: null };
    objectiveMarkerStates.set(scene, state);
  }
  if (now >= state.nextCheck) {
    state.nextCheck = now + 400;
    const project = store.getCurrent();
    const objective = currentObjective(scene.session.m2Runtime?.ui);
    const text = objective?.text ?? null;
    state.text = text;
    const views = text ? runtimeEventViewsForMap(project, map, scene.session, scene.eventPositions) : [];
    // 목표가 대상 이벤트를 들고 왔으면 그것이 먼저다(글의 이름 찾기는 그다음) — 잠긴 출구를 여는 이벤트는 지금 스위치·소지품에서 읽는다.
    const all = objectiveTargetViews(project, map, views, text, { target: objective?.target, session: scene.session });
    const size0 = mapTileSize(map);
    state.points = all.map((view) => ({ x: (view.x + 0.5) * size0, y: (view.y + 0.5) * size0 }));
    state.tiles = all.map((view) => ({ x: view.x, y: view.y }));
    // 길은 막는 이벤트(사람·잠긴 문)를 돌아간다 — 대상 자신은 뺀다. 사람이 걸어 자리를 옮기면 다시 잰다.
    const targetIds = new Set(all.map((view) => view.event.id));
    const blocked = new Set<number>();
    for (const view of views) {
      if (view.priority !== "same" || !view.overlapForbidden || targetIds.has(view.event.id)) continue;
      for (let y = view.passRect.top; y <= view.passRect.bottom; y += 1) for (let x = view.passRect.left; x <= view.passRect.right; x += 1) blocked.add(y * map.width + x);
    }
    const routeKey = state.tiles.length ? `${state.tiles.map((t) => `${t.x},${t.y}`).join(";")}|${[...blocked].sort((a, b) => a - b).join(",")}` : "";
    if (!routeKey) state.route = null;
    else if (state.route?.key !== routeKey) {
      try { state.route = { key: routeKey, route: objectiveRoute(project, map, state.tiles, blocked) }; } catch { state.route = null; }
    }
    // 늘 빛나는 표지가 이미 있는 대상은 겹쳐 그리지 않는다.
    const targets = all.filter((view) => !view.page?.glow);
    const keep = new Set(targets.map((view) => view.event.id));
    for (const [id, parts] of state.parts) if (!keep.has(id)) { destroyObjectiveMarker(parts); state.parts.delete(id); }
    const size = mapTileSize(map);
    for (const view of targets) {
      const x = (view.x + 0.5) * size;
      const y = (view.y + 0.55) * size;
      const depth = characterDepth("same", characterSpriteY(view.y, size)) + 0.4;
      const existing = state.parts.get(view.event.id);
      if (existing) { existing.x = x; existing.y = y; existing.halo.setDepth(depth); existing.ring.setDepth(depth); continue; }
      ensureGlowTextures(scene);
      const radiusPx = size * 0.9;
      const halo = scene.add.image(x, y, GLOW_TEX.halo).setBlendMode("ADD").setTint(OBJECTIVE_MARKER_COLOR).setDepth(depth);
      const ring = scene.add.image(x, y, GLOW_TEX.ring).setBlendMode("ADD").setTint(OBJECTIVE_MARKER_COLOR).setDepth(depth);
      state.parts.set(view.event.id, { halo, ring, radiusPx, x, y });
    }
  }
  // 2.2초 숨: 빛무리(0.3~0.55)와 바닥 고리(칸 안에서 한 번 퍼졌다 사라짐). 밝은 나무 바닥에서도 읽히는 세기 — 첫 판(0.16~0.34)은
  // 여관 바닥에서 거의 안 보였다(2026-10-29 terra mystery 1배 화면). 늘 빛나는 표지(page.glow: 알갱이·별 반짝임)보다는 조용하다.
  for (const parts of state.parts.values()) {
    const breath = 0.5 + 0.5 * Math.sin((now / 2200) * Math.PI * 2);
    const haloSize = parts.radiusPx * 2 * (0.95 + 0.15 * breath);
    parts.halo.setPosition(parts.x, parts.y - parts.radiusPx * 0.3).setDisplaySize(haloSize, haloSize * 0.9).setAlpha(0.3 + 0.25 * breath);
    const ringT = (now / 2200) % 1;
    const ringSize = parts.radiusPx * (0.5 + 1.2 * ringT);
    parts.ring.setPosition(parts.x, parts.y).setDisplaySize(ringSize, ringSize * 0.5).setAlpha(0.9 * (1 - ringT));
  }
  syncObjectiveArrow(scene, state, now);
}

// 대상이 화면 밖이면 주인공 곁에 그쪽을 가리키는 작은 금빛 화살표 하나(가장 가까운 대상).
// 왜(2026-10-29 vm2 terra jrpg): 동굴 문은 시작 자리에서 26칸 남쪽이라 첫 화면에 없었고, 목표 꼬리 방위만으로는 맵 끝에서 헤맸다.
// 표시는 화면 안 대상의 빛무리와 같은 색이고, 대상이 화면에 들어오면 사라진다.
const OBJECTIVE_ARROW_TEX = "oprn-fx-objective-arrow-v3";
function syncObjectiveArrow(scene: PlaySceneContext, state: ObjectiveMarkerState, now: number): void {
  const camera = scene.cameras?.main;
  const map = scene.map;
  if (!camera || !map) return;
  const view = camera.worldView;
  const size = mapTileSize(map);
  const margin = size * 0.9;
  const px = scene.player?.x ?? view.centerX, py = scene.player?.y ?? view.centerY;
  // 걸어갈 길(objectiveRoute): 주인공 칸에서 곧게 걸어 닿는 가장 먼 길목(성문·모퉁이)을 가리킨다 — 세 걸음 앞 칸을 가리키던 때는
  // 벽면을 향하다 꺾였다(2026-11-11 fun-x1). 대상이 화면 안에 보여도 곧게 걸어 닿지 못하면 화살표를 띄운다 —
  // 보이는 쪽으로 곧장 가면 막다른 벽이다(2026-10-29 vm4 terra jrpg 동굴).
  const here = { x: scene.tileX ?? Math.floor(px / size), y: scene.tileY ?? Math.floor(py / size) };
  const aim = view.width <= margin * 2 || view.height <= margin * 2 ? undefined
    : objectiveArrowAim(store.getCurrent(), map, state.route?.route ?? null, state.tiles, here, { x: view.x / size, y: view.y / size, right: view.right / size, bottom: view.bottom / size });
  if (!aim) { state.arrow?.setVisible(false); return; }
  if (!state.arrow) {
    // ▼ 조사 표식과 같은 처리 — 굵은 진한 테두리 + 진한 금빛 속. 금빛은 텍스처에 직접 칠한다(캔버스 렌더러는 setTint 를 무시해 흰 화살표로 보였다). 가는 테두리·옅은 금빛은 석순·밝은 바닥에 묻혔다(2026-10-29 vm4 terra 동굴 확대).
    canvasTexture(scene, OBJECTIVE_ARROW_TEX, 32, (ctx, s) => {
      ctx.lineJoin = "round";
      ctx.beginPath();
      ctx.moveTo(s - 4, s / 2);
      ctx.lineTo(6, 5);
      ctx.lineTo(12, s / 2);
      ctx.lineTo(6, s - 5);
      ctx.closePath();
      ctx.lineWidth = 6;
      ctx.strokeStyle = "rgba(34,20,0,0.95)";
      ctx.stroke();
      ctx.fillStyle = "#ffd23a";
      ctx.fill();
    });
    state.arrow = scene.add.image(0, 0, OBJECTIVE_ARROW_TEX)
      // 높이 지형(relief, ~200k)·상층 ★(250k) 위 — 안내 표시라 수관·들린 땅에 가리면 안 된다(flash jrpg: relief 맵에서 화살표가 땅 밑에 묻혔다).
      .setDepth(MAP_UPPER_LAYER_DEPTH + 1000);
  }
  // 주인공 둘레 1.7칸에 대상 쪽을 가리켜 둔다 — 화면 가장자리에 두면 오른쪽 위 「현재 목표」 칩이 위쪽 화살표를 덮었다
  // (2026-10-29 flash jrpg: 숲 문은 북북동, 가장자리 자리가 칩 밑). 주인공 곁이면 HUD 와 겹치지 않고 눈이 가는 자리다.
  const breath = 0.5 + 0.5 * Math.sin((now / 1100) * Math.PI * 2);
  const angle = aim.angle;
  const reach = size * (1.7 + 0.2 * breath);
  const ax = Math.min(view.right - margin / 2, Math.max(view.x + margin / 2, px + Math.cos(angle) * reach));
  const ay = Math.min(view.bottom - margin / 2, Math.max(view.y + margin / 2, py - size * 0.4 + Math.sin(angle) * reach));
  state.arrow
    .setVisible(true)
    .setPosition(ax, ay)
    .setRotation(angle)
    .setDisplaySize(size * 0.95, size * 0.95)
    .setAlpha(0.92 + 0.08 * breath);
}

/** QA: 목표 화살표가 떠 있나(대상이 화면 밖). */
export function objectiveArrowVisible(scene: PlaySceneContext): boolean {
  return objectiveMarkerStates.get(scene)?.arrow?.visible === true;
}

/** QA: 지금 목표 표시가 붙은 이벤트 id. */
export function objectiveMarkerIds(scene: PlaySceneContext): string[] {
  return [...(objectiveMarkerStates.get(scene)?.parts.keys() ?? [])];
}

/** QA: 지금 빛나는 표지 수. */
export function eventGlowCount(scene: PlaySceneContext): number {
  return glowStates.get(scene)?.parts.size ?? 0;
}

// ── 가까이 오면 반짝임(page.nearSparkle) ────────────────────────────────

type NearSparkleState = { mapId: string; ids: readonly string[]; inside: Set<string>; nextCheck: number };
const nearSparkleStates = new WeakMap<PlaySceneContext, NearSparkleState>();

/** 세이브 포인트처럼 page.nearSparkle 이 있는 이벤트 — 플레이어가 반경 안으로 들어오는 순간 그 칸에 반짝임 한 번. */
function syncNearSparkles(scene: PlaySceneContext, now: number): void {
  const map = scene.map;
  if (!map || !scene.session) return;
  let state = nearSparkleStates.get(scene);
  if (!state || state.mapId !== map.id) {
    state = { mapId: map.id, ids: map.events.filter((event) => event.pages?.some((page) => page.nearSparkle)).map((event) => event.id), inside: new Set(), nextCheck: 0 };
    nearSparkleStates.set(scene, state);
  }
  if (state.ids.length === 0 || now < state.nextCheck) return;
  state.nextCheck = now + 150;
  const project = store.getCurrent();
  for (const id of state.ids) {
    const view = runtimeEventViewById(project, map, scene.session, scene.eventPositions, id);
    const near = view?.page?.nearSparkle;
    if (!view || !near) { state.inside.delete(id); continue; }
    const distance = Math.max(Math.abs(view.x - scene.tileX), Math.abs(view.y - scene.tileY));
    if (distance > near.radius) { state.inside.delete(id); continue; }
    if (state.inside.has(id)) continue;
    state.inside.add(id);
    // 표지 반짝임은 그 칸의 사물과 같은 줄 깊이에 둔다 — 맨 위(PARTICLE_DEPTH)에 두면 바로 아래 칸에 선 주인공의 얼굴을 덮었다
    // (2026-10-29 VQA mt3 argon·flash: 책상 표지 반짝이가 주인공 머리 위로 쏟아져 「얼굴이 가려진다·어디가 대상인지 모른다」). 앞 줄 사람은 반짝이를 가린다.
    const markerDepth = characterDepth("same", characterSpriteY(view.y, mapTileSize(map))) + 0.5;
    void playParticleEffect(scene, { kind: "particleEffect", preset: near.preset ?? "sparkle", target: { kind: "tile", x: view.x, y: view.y }, durationMs: 900, wait: false }, undefined, markerDepth);
  }
}

// ── 조사 표식(진한 테두리 금빛 꺾쇠) ─────────────────────────────────────────
// 2026-10-29 vm3 terra escape 판정 «하이라이트가 흐려 어디를 조사할지 찾기 어렵다», terra jrpg «조사 가능한 물체와 아닌 물체가 구분 안 됨»:
// 가까이 반짝임은 2칸 안에 들어설 때 한 번(0.9초)이고, 목표 빛무리·반짝임은 더하기(ADD) 섞기라 밝은 바닥·가구 위에서 흰 번짐으로 사라졌다.
// 조사 대상(가까이 반짝임이 있는 이벤트가 반경 안일 때 + 지금 목표 대상)의 몸 사각 위쪽에 진한 테두리 금빛 꺾쇠를 보통 섞기로 띄운다 —
// 어느 바닥에서도 테두리가 대비를 만든다. 몸 사각(가구 전체) 가운데 위라 주인공 얼굴을 덮지 않는다. 조사가 끝나 표식 페이지가 없어지면 사라진다.

// 금빛은 텍스처에 직접 칠한다 — 캔버스 렌더러는 setTint 를 무시해 흰 표식으로 보였다.
const EXAMINE_MARKER_TEX = "oprn-fx-examine-marker-v2";
type ExamineMarkerState = { mapId: string; markers: Map<string, Phaser.GameObjects.Image>; nextCheck: number; want: Map<string, { x: number; y: number; person: boolean }> };
const examineMarkerStates = new WeakMap<PlaySceneContext, ExamineMarkerState>();

export function syncExamineMarkers(scene: PlaySceneContext, now: number): void {
  const map = scene.map;
  if (!map || !scene.session || !scene.add) return;
  let state = examineMarkerStates.get(scene);
  // GBA 에메랄드 몬스터 수집 스타일은 NPC·사물 머리 위에 모바일 RPG 식 노란 ▼ 표식을 띄우지 않는다.
  if (isEmeraldMonsterStyle(store.getCurrent())) {
    if (state) {
      for (const m of state.markers.values()) m.destroy();
      state.markers.clear();
      state.want.clear();
    }
    return;
  }
  if (!state || state.mapId !== map.id) {
    for (const m of state?.markers.values() ?? []) m.destroy();
    state = { mapId: map.id, markers: new Map(), nextCheck: 0, want: new Map() };
    examineMarkerStates.set(scene, state);
  }
  const size = mapTileSize(map);
  if (now >= state.nextCheck) {
    state.nextCheck = now + 200;
    const project = store.getCurrent();
    const objective = new Set(objectiveMarkerStates.get(scene)?.parts.keys() ?? []);
    const want = new Map<string, { x: number; y: number; person: boolean }>();
    for (const view of runtimeEventViewsForMap(project, map, scene.session, scene.eventPositions)) {
      // 이동 문·엘리베이터·발판(playerTouch·eventTouch·autorun·parallel)은 조사(action) 대상이 아니므로 머리 위 ▼ 표식을 절대 띄우지 않는다.
      const triggerKind = typeof view.trigger === "string" ? view.trigger : view.trigger?.kind;
      if (triggerKind && triggerKind !== "action") continue;
      // 다 본 대상(「더는 볼 것이 없다」 페이지)은 띄우지 않는다 — 목표가 가리켜도.
      if (spentPage(view.event, view.page)) continue;
      const near = view.page?.nearSparkle;
      // 이야기에 필요한 사람(상태를 바꾸는 페이지가 있는 NPC)은 반짝임이 없어도 같은 규칙(가까이 가면)으로 띄운다.
      const radius = near ? Math.max(1, near.radius) : storyPerson(view.event) ? STORY_PERSON_RADIUS : -1;
      const rect = view.bodyRect;
      const dx = Math.max(rect.left - scene.tileX, 0, scene.tileX - rect.right);
      const dy = Math.max(rect.top - scene.tileY, 0, scene.tileY - rect.bottom);
      const inRadius = radius >= 0 && Math.max(dx, dy) <= radius;
      if (!inRadius && !objective.has(view.event.id)) continue;
      // 늘 빛나는 표지(세이브 포인트)는 따로 보인다.
      if (view.page?.glow) continue;
      // 주인공이 바로 위 칸에 서 있으면 표식이 발을 덮는다 — 그때는 화면 아래 「Z 조사 · 이름」 안내가 대신한다.
      if (scene.tileY === rect.top - 1 && scene.tileX >= rect.left && scene.tileX <= rect.right) continue;
      want.set(view.event.id, { x: ((rect.left + rect.right + 1) / 2) * size, y: rect.top * size, person: !!view.sprite });
    }
    state.want = want;
    for (const [id, m] of state.markers) if (!want.has(id)) { m.destroy(); state.markers.delete(id); }
    for (const id of want.keys()) {
      if (state.markers.has(id)) continue;
      canvasTexture(scene, EXAMINE_MARKER_TEX, 32, (ctx, s) => {
        // 아래를 가리키는 꺾쇠(▼) — 금빛 채움 + 진한 갈색 테두리.
        ctx.lineJoin = "round";
        ctx.beginPath();
        ctx.moveTo(4, 7);
        ctx.lineTo(s - 4, 7);
        ctx.lineTo(s / 2, s - 6);
        ctx.closePath();
        ctx.lineWidth = 6;
        ctx.strokeStyle = "rgba(34,20,0,0.95)";
        ctx.stroke();
        ctx.fillStyle = "#ffd23a";
        ctx.fill();
      });
      state.markers.set(id, scene.add.image(0, 0, EXAMINE_MARKER_TEX).setDepth(MAP_UPPER_LAYER_DEPTH + 900));
    }
  }
  // 장면(컷신·대화)이 도는 동안은 숨긴다 — 재회 컷신 내내 팀장·민호 머리 위에 노란 표식이 떠 있었다
  // (첫사랑 처음 하는 사람 검수 2026-10-30, #4002). #4001 이 옛 기준에서 머지되며 이 줄을 지워 다시 떴다(r7) —
  // test/examineMarkersHideDuringScenes.test.ts 가 지킨다. 끝나면 다음 프레임에 다시 보인다.
  const hidden = scene.running === true;
  for (const marker of state.markers.values()) if (marker.visible === hidden) marker.setVisible(!hidden);
  if (hidden) return;
  const bob = Math.sin((now / 520) * Math.PI);
  for (const [id, marker] of state.markers) {
    const at = state.want.get(id);
    if (!at) continue;
    // 걷는 NPC 는 논리 칸이 걸음 시작에 도착 칸으로 넘어간다 — 표식은 그림을 따라 보간한다.
    const move = scene.autonomousNPCs?.get(id)?.activeMove;
    const mover = scene.autonomousNPCs?.get(id);
    const t = move && mover ? Math.min(1, move.elapsedMs / Math.max(1, move.durationMs ?? mover.moveDurationMs)) : 1;
    const ox = move ? (move.fromX - move.toX) * (1 - t) * size : 0;
    const oy = move ? (move.fromY - move.toY) * (1 - t) * size : 0;
    // 가구는 몸 사각 맨 윗줄 안쪽 — 위로 띄우면 북벽에 붙은 책장 표식이 방 밖 천장 위에 떴다.
    // 사람은 머리 위 — 캐릭터 그림이 칸 위로 반 칸쯤 솟아 칸 안에 두면 얼굴을 덮는다.
    const lift = at.person ? -size * 0.75 : size * 0.22;
    marker.setPosition(at.x + ox, at.y + oy + lift + bob * size * 0.08).setDisplaySize(size * 0.62, size * 0.62).setAlpha(0.92);
  }
}

/** QA: 지금 조사 표식이 붙은 이벤트 id. */
export function examineMarkerIds(scene: PlaySceneContext): string[] {
  return [...(examineMarkerStates.get(scene)?.markers.keys() ?? [])];
}

/** 테스트·QA 가 파티클 그림 없이 레시피를 대조할 수 있게 내보낸다. */
export function particleRecipeFor(preset: ParticlePreset): { readonly burst: boolean; readonly count: number; readonly texture: string } {
  // paper 는 낱장 시뮬레이션(한 번에 흩어진다) — 이미터 레시피가 없다.
  if (preset === "paper") return { burst: true, count: 9, texture: TEX.paper };
  const recipe = RECIPES[preset];
  return { burst: recipe.burst, count: recipe.count, texture: recipe.texture };
}
