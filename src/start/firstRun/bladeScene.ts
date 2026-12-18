// start/firstRun/bladeScene.ts
// 1단계 사선 블레이드 5종의 실시간 480×270 오토플레이 픽셀 RPG 캔버스 엔진.
// 모든 배경(480×270)·보스(128×128)·몬스터(48×48)·유령(64×64)·화톳불(32×32)·캐릭터(24×32)를
// 1:1 원본 픽셀 정수 배율로만 그려 찌그러짐을 원천 제거했다.
import { el } from "@/util/dom";
import { t as translate } from "@/i18n";
import type { FirstRunBladeId } from "./firstRunBlades";
import {
  drawHurtVignette,
  drawPixelBall,
  drawPixelBossCleave,
  drawPixelBossSigil,
  drawPixelDangerZone,
  drawPixelFireball,
  drawPixelFirePillar,
  drawPixelFrostShard,
  drawPixelGroundSlam,
  drawPixelHitFlash,
  drawPixelLightningArc,
  drawPixelMagicBolt,
  drawPixelSlash,
  drawPixelStar,
  drawPixelWeaponSwing,
} from "./pixelFx";
import { drawFxStrip, preloadAllSpriteFx } from "./spriteFx";

const GAME_W = 480;
const GAME_H = 270;
const BLADE_ASSET = "/assets/start/blades/";
const CHARSET_URL = "/assets/generated/charsets/FantasyPeople1.png";
const CHEST_URL = "/assets/harnesses/interactive-props/treasure-chest.png";

export const BLADE_SCENE_ASSETS = [
  "bg-rpg.png",
  "bg-monster.png",
  "bg-story.png",
  "bg-souls.png",
  "bg-horror.png",
  "rpg-dragon-idle.png",
  "rpg-dragon-breath.png",
  "rpg-party-1.png",
  "rpg-party-2.png",
  "rpg-party-3.png",
  "monster-emberkit.png",
  "monster-partner.png",
  "monster-trainer.png",
  "story-left.png",
  "story-right.png",
  "souls-campfire-1.png",
  "souls-campfire-2.png",
  "souls-golem-idle.png",
  "souls-golem-punch.png",
  "souls-knight-ready.png",
  "souls-knight-slash.png",
  "horror-ghost-float.png",
  "horror-ghost-lunge.png",
  "horror-survivor.png",
] as const;

type Dir = 0 | 1 | 2 | 3; // 0: Up, 1: Right, 2: Down, 3: Left

const WALK_SEQ = [0, 1, 2, 1] as const;

const imgCache = new Map<string, HTMLImageElement>();
function getImg(src: string): HTMLImageElement | null {
  if (typeof Image === "undefined") return null;
  let img = imgCache.get(src);
  if (!img) {
    img = new Image();
    img.decoding = "async";
    img.src = src;
    imgCache.set(src, img);
  }
  return img.complete && img.naturalWidth > 0 ? img : null;
}

function bladeImg(file: (typeof BLADE_SCENE_ASSETS)[number]): HTMLImageElement | null {
  return getImg(`${BLADE_ASSET}${file}`);
}

function drawGroundedShadow(
  ctx: CanvasRenderingContext2D,
  x: number,
  y: number,
  rx: number,
  ry: number,
  alpha = 1,
): void {
  const ox = Math.round(x);
  const oy = Math.round(y);
  ctx.save();
  ctx.globalAlpha = alpha;
  // 외곽 부드러운 접지 음영
  ctx.fillStyle = "rgba(4, 6, 12, 0.32)";
  ctx.fillRect(ox - rx, oy - ry + 1, rx * 2, Math.max(2, ry * 2 - 2));
  ctx.fillRect(ox - rx + 2, oy - ry, Math.max(2, rx * 2 - 4), ry * 2);
  // 발바닥 밀착 진한 코어 그림자 (공중에 뜬 느낌 제거!)
  const irx = Math.max(3, Math.round(rx * 0.72));
  const iry = Math.max(1, Math.round(ry * 0.65));
  ctx.fillStyle = "rgba(4, 6, 12, 0.56)";
  ctx.fillRect(ox - irx, oy - iry, irx * 2, iry * 2);
  ctx.restore();
}

function drawFootstepDust(
  ctx: CanvasRenderingContext2D,
  x: number,
  y: number,
  t: number,
  colors: readonly string[],
): void {
  const stepPhase = (t * 8.5) % 1;
  if (stepPhase > 0.55) return;
  const p = stepPhase / 0.55;
  ctx.save();
  ctx.globalAlpha = (1 - p) * 0.78;
  for (let i = 0; i < 3; i += 1) {
    const dx = Math.round(x + (i - 1) * (4 + p * 6));
    const dy = Math.round(y - 1 - p * (3 + i));
    ctx.fillStyle = colors[i % colors.length]!;
    ctx.fillRect(dx, dy, 2, 2);
  }
  ctx.restore();
}

function drawTileGlow(
  ctx: CanvasRenderingContext2D,
  x: number,
  y: number,
  radius: number,
  color: string,
): void {
  const g = ctx.createRadialGradient(x, y, 2, x, y, radius);
  g.addColorStop(0, color);
  g.addColorStop(1, "rgba(0, 0, 0, 0)");
  ctx.fillStyle = g;
  ctx.beginPath();
  ctx.arc(x, y, radius, 0, Math.PI * 2);
  ctx.fill();
}

function drawChar(
  ctx: CanvasRenderingContext2D,
  slotIdx: number,
  dir: Dir,
  frameCol: number,
  x: number,
  y: number,
  alpha = 1,
  hitFlash: 0 | 1 | 2 = 0, // 0=none, 1=crimson hurt, 2=white-crimson impact
  tilt = 0,
  lift = 0,
): void {
  const sheet = getImg(CHARSET_URL);
  ctx.save();
  ctx.globalAlpha = alpha;
  drawGroundedShadow(ctx, x, y, 7, 3, alpha);
  if (sheet) {
    if (hitFlash === 2) ctx.filter = "brightness(3.2) saturate(0.2)";
    else if (hitFlash === 1) ctx.filter = "sepia(1) saturate(7.5) hue-rotate(-38deg) brightness(1.12) contrast(1.15)";
    const bx = (slotIdx % 4) * 72 + frameCol * 24;
    const by = Math.floor(slotIdx / 4) * 128 + dir * 32;
    if (tilt !== 0 || lift !== 0) {
      ctx.translate(Math.round(x), Math.round(y - lift));
      ctx.rotate(tilt);
      ctx.drawImage(sheet, bx, by, 24, 32, -12, -30, 24, 32);
    } else {
      ctx.drawImage(sheet, bx, by, 24, 32, Math.round(x - 12), Math.round(y - 30), 24, 32);
    }
  }
  ctx.restore();
}

function drawMonsterSheet(
  ctx: CanvasRenderingContext2D,
  sheet: HTMLImageElement | null,
  dir: Dir,
  frameCol: number,
  x: number,
  y: number,
  alpha = 1,
  filter = "",
  scale = 1,
): void {
  if (!sheet) return;
  ctx.save();
  ctx.globalAlpha = alpha;
  if (filter) ctx.filter = filter;
  if (scale !== 1) {
    ctx.translate(Math.round(x), Math.round(y - 12));
    ctx.scale(scale, scale);
    ctx.drawImage(sheet, frameCol * 24, dir * 32, 24, 32, -12, -17, 24, 32);
  } else {
    ctx.drawImage(sheet, frameCol * 24, dir * 32, 24, 32, Math.round(x - 12), Math.round(y - 29), 24, 32);
  }
  ctx.restore();
}

function drawSparkBurst(ctx: CanvasRenderingContext2D, cx: number, cy: number, p: number, colors: readonly string[], count = 10): void {
  if (p < 0 || p > 1) return;
  ctx.save();
  ctx.globalAlpha = 1 - p;
  for (let i = 0; i < count; i += 1) {
    const ang = (i / count) * Math.PI * 2 + 0.35;
    const dist = (5 + (i % 3) * 6) + p * 28;
    const sx = Math.round(cx + Math.cos(ang) * dist);
    const sy = Math.round(cy + Math.sin(ang) * dist + p * p * 11);
    ctx.fillStyle = colors[i % colors.length]!;
    ctx.fillRect(sx, sy, i % 2 === 0 ? 2 : 1, i % 2 === 0 ? 2 : 1);
  }
  ctx.restore();
}

function drawPixelLabel(
  ctx: CanvasRenderingContext2D,
  text: string,
  x: number,
  y: number,
  color: string,
  alpha = 1,
  heavy = false,
): void {
  const rx = Math.round(x);
  const ry = Math.round(y);
  const a = Math.max(0, Math.min(1, alpha));
  ctx.save();
  ctx.font = heavy ? "900 20px monospace" : "900 13px monospace";
  ctx.textAlign = "center";
  // 8방향 깔끔한 테두리 + alpha*alpha 감쇠로 페이드 중 올리브 변색 방지!
  ctx.globalAlpha = a * a;
  ctx.fillStyle = "rgba(6, 8, 16, 0.96)";
  const d = heavy ? 2 : 1;
  ctx.fillText(text, rx - d, ry);
  ctx.fillText(text, rx + d, ry);
  ctx.fillText(text, rx, ry - d);
  ctx.fillText(text, rx, ry + d);
  ctx.fillText(text, rx - d, ry - d);
  ctx.fillText(text, rx + d, ry - d);
  ctx.fillText(text, rx - d, ry + d);
  ctx.fillText(text, rx + d, ry + d);
  ctx.globalAlpha = a;
  ctx.fillStyle = color;
  ctx.fillText(text, rx, ry);
  ctx.restore();
}

export function buildBladeScene(id: FirstRunBladeId): HTMLElement {
  const canvas = el("canvas", {
    class: "fr-blade-canvas",
    attrs: { width: String(GAME_W), height: String(GAME_H), "aria-hidden": "true" },
  });

  const children: HTMLElement[] = [canvas];

  if (id === "souls" || id === "rpg") {
    children.push(
      el("div", {
        class: "fr-scene-hud fr-blade-boss-hud",
        children: [
          el("div", { class: "fr-blade-boss-name", text: id === "souls" ? "몰락한 수호기사" : "심연의 아크데몬" }),
          el("div", {
            class: "fr-blade-boss-track",
            children: [
              el("span", { class: "fr-blade-boss-trail" }),
              el("span", { class: "fr-blade-boss-fill" }),
            ],
          }),
          el("div", {
            class: "fr-blade-player-hp",
            children: [
              el("span", { class: "fr-blade-player-hp-lbl", text: id === "rpg" ? "PARTY" : "HP" }),
              el("div", {
                class: "fr-blade-player-hp-track",
                children: [
                  el("span", { class: "fr-blade-player-hp-trail" }),
                  el("span", { class: "fr-blade-player-hp-fill" }),
                ],
              }),
              el("span", { class: "fr-blade-player-hp-num", text: "100/100" }),
            ],
          }),
        ],
      }),
    );
  } else if (id === "story") {
    children.push(
      el("div", {
        class: "fr-scene-hud fr-blade-dialog",
        children: [
          el("div", { class: "fr-blade-dialog-speaker", text: "동행자" }),
          el("div", { class: "fr-blade-dialog-text", text: "" }),
          el("span", { class: "fr-blade-dialog-next", text: "▼" }),
        ],
      }),
    );
  }

  return el("div", {
    class: `fr-scene fr-scene-${id}`,
    attrs: { "aria-hidden": "true" },
    dataset: { bladeScene: id },
    children,
  });
}

export type BladeLiveController = {
  setActive(id: FirstRunBladeId | null): void;
  setPointer(id: FirstRunBladeId, nx: number, ny: number): void;
  destroy(): void;
};

export function createBladeLiveController(rootEl: HTMLElement): BladeLiveController {
  getImg(CHARSET_URL);
  getImg(CHEST_URL);
  for (const f of BLADE_SCENE_ASSETS) bladeImg(f);
  preloadAllSpriteFx();

  const maskCanvas = typeof document !== "undefined" ? document.createElement("canvas") : null;
  if (maskCanvas) {
    maskCanvas.width = GAME_W;
    maskCanvas.height = GAME_H;
  }
  const maskCtx = maskCanvas?.getContext("2d") ?? null;

  let activeId: FirstRunBladeId | null = null;
  let rafId = 0;
  let startTs = 0;
  let pointerNx = 0.72;
  let pointerNy = 0.46;
  let pointerFreshUntil = 0;

  function renderRpg(ctx: CanvasRenderingContext2D, sceneEl: HTMLElement, t: number): void {
    // 7.8초 루프: 왼쪽 석조 다리 건너기(x=56→130, y=174) → 빈 석재 타일 위 보물상자 개봉(130, 188)
    // → 중앙 석재 보스 아레나 진입(x=206, y=186) → 용사 돌진·마법사 낙뢰 → 아크데몬(298,186) 지옥염 반격 → 크리티컬 피니시!
    const cyc = t % 7.8;
    const chestX = 130;
    const chestY = 188;
    const bossX = 298;
    const bossY = 186;

    let hx = 56;
    let hy = 174;
    let hDir: Dir = 1;
    let walking = false;
    let chestFrame = 0;
    let heroLunge = 0;
    let mageStep = 0;
    let slashP1 = -1;
    let slashP2 = -1;
    let magicImpactP = -1;
    let bossHp = 100;
    let bossTrailHp = 100;
    let bossHit = false;
    let bossWhiteFlash = false;
    let bossHurtProg = 0;
    let bossRecoil = 0;
    let bossCharge = false;
    let bossSlam = false;
    let heroHit = false;
    let heroHurtProg = 0;
    let partyHp = 100;
    let partyTrailHp = 100;
    let hurtVig = 0;
    let shake = 0;

    if (cyc < 0.95) {
      // 왼쪽 석조 다리(y=174)를 건너 중앙 석재 아레나로 진입!
      const p = cyc / 0.95;
      hx = 56 + p * 74;
      hy = 174;
      hDir = 1;
      walking = true;
    } else if (cyc < 1.75) {
      // 빈 석재 타일(130, 188)에 놓인 보물상자를 아래로 바라보며 개봉!
      hx = 130;
      hy = 174;
      hDir = 2;
      chestFrame = Math.min(4, (cyc - 0.95) * 8.5);
    } else if (cyc < 2.85) {
      // 석재 아레나 중앙(x=208, y=186)으로 대각 진입!
      const p = (cyc - 1.75) / 1.1;
      hx = 130 + p * 78;
      hy = 174 + p * 12;
      hDir = 1;
      walking = true;
      chestFrame = 4;
    } else if (cyc < 7.0) {
      hx = 208;
      hy = 186;
      hDir = 1;
      chestFrame = 4;
      if (cyc >= 2.9 && cyc < 3.58) {
        const dp = (cyc - 2.9) / 0.68;
        heroLunge = dp < 0.18 ? (dp / 0.18) * 48 : dp < 0.64 ? 48 : (1 - (dp - 0.64) / 0.36) * 48;
      }
      if (cyc >= 3.0 && cyc < 3.6) {
        slashP1 = (cyc - 3.0) / 0.6;
        bossHit = cyc < 3.56;
        bossWhiteFlash = cyc < 3.08;
        bossHurtProg = Math.max(0, 1 - (cyc - 3.0) / 0.64);
        bossRecoil = Math.round(bossHurtProg * 16);
        if (cyc < 3.24) shake = 4.8;
      }
      if (cyc >= 3.04) {
        bossHp = 76;
        bossTrailHp = cyc < 3.65 ? 76 + (1 - (cyc - 3.04) / 0.61) * 24 : 76;
      }

      if (cyc >= 3.45 && cyc < 3.95) {
        mageStep = Math.sin(((cyc - 3.45) / 0.5) * Math.PI) * 14;
      }
      if (cyc >= 3.84 && cyc < 4.2) {
        magicImpactP = (cyc - 3.84) / 0.36;
        bossHit = cyc < 4.12;
        bossWhiteFlash = cyc < 3.91;
        bossHurtProg = Math.max(0, 1 - (cyc - 3.84) / 0.36);
        bossRecoil = Math.round(bossHurtProg * 10);
        if (cyc < 4.0) shake = 3.4;
      }
      if (cyc >= 3.86) {
        bossHp = 58;
        bossTrailHp = cyc < 4.3 ? 58 + (1 - (cyc - 3.86) / 0.44) * 18 : 58;
      }

      if (cyc >= 4.15 && cyc < 4.74) {
        bossCharge = true;
        bossRecoil = 6;
      }
      if (cyc >= 4.74 && cyc < 5.58) {
        bossSlam = true;
        bossRecoil = cyc < 5.2 ? -18 : -8;
        if (cyc < 5.42) shake = cyc < 5.15 ? 8.0 : 4.8;
      }
      if (cyc >= 4.92 && cyc < 5.62) {
        heroHit = cyc < 5.52;
        heroHurtProg = Math.max(0, 1 - (cyc - 4.92) / 0.58);
        hurtVig = Math.max(0, 1 - (cyc - 4.92) / 0.65) * 0.68;
      }
      if (cyc >= 4.94) {
        partyHp = 56;
        partyTrailHp = cyc < 5.75 ? 56 + (1 - (cyc - 4.94) / 0.81) * 44 : 56;
      }

      if (cyc >= 5.64 && cyc < 6.52) {
        const dp = (cyc - 5.64) / 0.88;
        heroLunge = dp < 0.16 ? (dp / 0.16) * 54 : dp < 0.68 ? 54 : (1 - (dp - 0.68) / 0.32) * 54;
      }
      if (cyc >= 5.72 && cyc < 6.38) {
        slashP2 = Math.min(1, (cyc - 5.72) / 0.6);
        bossHit = cyc < 6.34;
        bossWhiteFlash = cyc < 5.81;
        bossHurtProg = Math.max(0, 1 - (cyc - 5.72) / 0.66);
        bossRecoil = Math.round(bossHurtProg * 22);
        if (cyc < 6.12) shake = 7.2;
      }
      if (cyc >= 5.76) {
        bossHp = 22;
        bossTrailHp = cyc < 6.62 ? 22 + (1 - (cyc - 5.76) / 0.86) * 36 : 22;
      }
    } else {
      const p = (cyc - 7.0) / 0.8;
      hx = 208 - p * 152;
      hy = 186 - p * 12;
      hDir = 3;
      walking = true;
      bossHp = 22 + p * 78;
      bossTrailHp = bossHp;
      partyHp = 56 + p * 44;
      partyTrailHp = partyHp;
    }

    const shX = shake > 0 ? Math.round(Math.sin(t * 145) * shake) : 0;
    const shY = shake > 0 ? Math.round(Math.cos(t * 115) * (shake * 0.7)) : 0;

    ctx.save();
    ctx.translate(shX, shY);

    const bg = bladeImg("bg-rpg.png");
    if (bg) ctx.drawImage(bg, 0, 0, GAME_W, GAME_H);

    // 맵에 원래 그려진 푸른 화로 2곳(176,132 & 304,132)에 은은한 실시간 불빛 반사 (덧붙인 스티커 0개!)
    const glowPulse = 0.22 + Math.sin(t * 7) * 0.06;
    drawTileGlow(ctx, 176, 134, 34, `rgba(56, 189, 248, ${glowPulse.toFixed(2)})`);
    drawTileGlow(ctx, 304, 134, 34, `rgba(56, 189, 248, ${glowPulse.toFixed(2)})`);

    // 보스 필살기 암전 + 바닥 진홍 마법진
    if (bossCharge || bossSlam) {
      const dimAlpha = bossCharge
        ? Math.min(0.32, ((cyc - 4.15) / 0.59) * 0.32)
        : Math.max(0, 0.32 * (1 - (cyc - 4.74) / 0.84));
      ctx.fillStyle = `rgba(18, 3, 8, ${dimAlpha.toFixed(2)})`;
      ctx.fillRect(-10, -10, GAME_W + 20, GAME_H + 20);
      drawPixelBossSigil(ctx, bossX - 88, bossY + 1, 86, 22, t, "#ef4444");
    }

    const walkCol = walking ? WALK_SEQ[Math.floor(t * 8.5) % 4]! : 1;
    const fCol = walking ? WALK_SEQ[(Math.floor(t * 8.5) + 2) % 4]! : 1;

    // 빈 석재 타일(130, 188)에 밀착된 1:1 보물상자
    const chestImg = getImg(CHEST_URL);
    if (chestImg) {
      drawGroundedShadow(ctx, chestX, chestY, 10, 3);
      ctx.drawImage(chestImg, Math.floor(chestFrame) * 32, 0, 32, 32, chestX - 16, chestY - 26, 32, 32);
    }
    if (cyc >= 1.05 && cyc < 1.75) {
      const p = (cyc - 1.05) / 0.7;
      drawSparkBurst(ctx, chestX, chestY - 12, p, ["#fde047", "#ffffff", "#93c5fd"], 10);
      drawPixelLabel(ctx, "✦ GET!", chestX, chestY - 28 - p * 10, "#fde047", 1 - p * 0.5);
    }

    // 3인 파티 좌표 계산 (전방 공격 기울기 + 피격 시 -0.58rad 젖혀짐·적백 교차 필터 — blinkSkip 삭제!)
    const dirSign = hDir === 3 ? -1 : 1;
    const kb = heroHurtProg > 0 ? -Math.round(heroHurtProg * 28) : 0;
    const hurtTilt = heroHurtProg > 0 ? -heroHurtProg * 0.58 : 0;
    const hurtLift = heroHurtProg > 0 ? Math.round(Math.sin(heroHurtProg * Math.PI) * 10) : 0;
    const heroFlash: 0 | 1 | 2 = !heroHit ? 0 : Math.floor(t * 24) % 2 === 0 ? 2 : 1;
    const palAttackLean = (slashP1 >= 0 || slashP2 >= 0) ? 0.22 : 0;
    const palX = hx + heroLunge + kb;
    const mageX = hx - dirSign * 22 + mageStep + kb;
    const archX = hx - dirSign * 44 + kb;

    // 보스 3연발 지옥염 기둥 + 거대 화염 대검 참격 — 파티 뒤·양옆 레이어로 먼저 그려 피격 실루엣 완전 노출!
    const pillars: readonly [number, number, number][] = [
      [252, 4.76, 72],
      [212, 4.84, 82],
      [128, 4.92, 86],
    ];
    for (let i = 0; i < pillars.length; i += 1) {
      const [pxPos, startT, maxH] = pillars[i]!;
      if (cyc >= startT && cyc < startT + 0.66) {
        drawPixelFirePillar(ctx, pxPos, bossY - 4, (cyc - startT) / 0.66, maxH, t + i * 1.4);
      }
    }
    if (cyc >= 4.74 && cyc < 5.18) {
      const cp = (cyc - 4.74) / 0.44;
      drawPixelBossCleave(ctx, bossX - 38, bossY - 28, -1, cp, "#dc2626", "#fb923c", 56);
      if (cp < 0.22) {
        ctx.fillStyle = `rgba(255, 224, 150, ${(0.24 * (1 - cp / 0.22)).toFixed(2)})`;
        ctx.fillRect(-10, -10, GAME_W + 20, GAME_H + 20);
      }
    }

    if (walking) {
      drawFootstepDust(ctx, palX, hy, t, ["#94a3b8", "#cbd5e1"]);
    }
    if (heroLunge > 14) {
      drawChar(ctx, 4, 1, 2, palX - 24, hy, 0.24);
      drawChar(ctx, 4, 1, 2, palX - 12, hy, 0.46);
    }
    // 1:1 원본 128×128 심연의 아크데몬 — 피격 시 idle 유지 + +8px 순수 크림슨 잔상 + 0.26rad 뒤쪽 젖혀짐!
    const bImg = bladeImg(bossCharge || bossSlam ? "rpg-dragon-breath.png" : "rpg-dragon-idle.png");
    if (bImg) {
      const bob = bossWhiteFlash || bossHurtProg > 0 ? 0 : Math.round(Math.sin(t * 3.0) * 1.2);
      const bShake = bossHit ? Math.round(Math.sin(t * 125) * 4) : 0;
      const drawBx = bossX + bossRecoil + bShake;
      const secondFlash = (slashP1 > 0.52 && slashP1 < 0.68) || (slashP2 > 0.52 && slashP2 < 0.68);
      drawGroundedShadow(ctx, drawBx, bossY, 34, 5);
      // 피격 시 보스 뒤쪽 +8px 순수 크림슨 경직 잔상!
      if (bossHurtProg > 0.15) {
        ctx.save();
        ctx.globalAlpha = bossHurtProg * 0.5;
        ctx.filter = "sepia(1) saturate(7.5) hue-rotate(-38deg) brightness(1.12) contrast(1.15)";
        ctx.translate(drawBx + 8, bossY);
        ctx.rotate(bossHurtProg * 0.26);
        ctx.scale(-1, 1);
        ctx.drawImage(bImg, -64, -125, 128, 128);
        ctx.restore();
      }
      ctx.save();
      if (bossWhiteFlash || secondFlash) ctx.filter = "brightness(3.4) saturate(0.18)";
      else if (bossHit) ctx.filter = "brightness(1.65)";
      ctx.translate(drawBx, bossY);
      if (bossHurtProg > 0) {
        ctx.rotate(bossHurtProg * 0.26);
        ctx.scale(1 + bossHurtProg * 0.1, 1 - bossHurtProg * 0.1);
      }
      ctx.scale(-1, 1);
      ctx.drawImage(bImg, -64, -125 + bob, 128, 128);
      ctx.restore();
    }

    // 파티 3인 전경 렌더링 (불기둥/클리브 앞쪽에서 순수 크림슨·순백 플래시 + 젖혀짐 선명 노출!)
    drawChar(ctx, 1, hDir, fCol, archX, hy + 2, 1, heroFlash, hurtTilt, hurtLift);
    drawChar(ctx, 2, hDir, mageStep > 2 ? 2 : fCol, mageX, hy + 1, 1, heroFlash, hurtTilt, hurtLift);
    drawChar(ctx, 4, hDir, heroLunge > 4 || slashP1 >= 0 || slashP2 >= 0 ? 2 : walkCol, palX, hy, 1, heroFlash, heroHurtProg > 0 ? hurtTilt : palAttackLean, hurtLift);

    // 마법사 아케인 볼트 → 진성 핸드-픽셀 썬더 낙뢰!(thunder 64×64×8f)
    if (cyc >= 3.55 && cyc < 3.86) {
      const p = (cyc - 3.55) / 0.31;
      const mx = mageX + 10 + p * (bossX - 24 - (mageX + 10));
      const my = hy - 14 - Math.sin(p * Math.PI) * 10;
      drawPixelMagicBolt(ctx, mx, my, 1, 0, t);
    }
    if (magicImpactP >= 0) {
      drawFxStrip(ctx, "thunder", bossX - 12 + bossRecoil, bossY - 48, magicImpactP);
      drawSparkBurst(ctx, bossX - 18 + bossRecoil, bossY - 44, magicImpactP, ["#ffffff", "#38bdf8", "#fde047"], 14);
    }

    // 아크데몬 화염 대검 충전 (4.15 ~ 4.74)
    if (bossCharge) {
      const cp = (cyc - 4.15) / 0.59;
      const cx = bossX - 44;
      const cy = bossY - 30;
      for (let i = 0; i < 10; i += 1) {
        const a = t * 8 + (i / 10) * Math.PI * 2;
        const r = Math.max(2, (1 - cp) * 26);
        ctx.fillStyle = i % 2 === 0 ? "#fb923c" : "#fef08a";
        ctx.fillRect(Math.round(cx + Math.cos(a) * r), Math.round(cy + Math.sin(a) * r), 2, 2);
      }
      drawPixelLightningArc(ctx, bossX - 24, bossY - 82, cx, cy, Math.floor(t * 16), "#fb923c");
      drawPixelLabel(ctx, "!", bossX - 44, Math.max(92, bossY - 82), "#f87171", 1, true);
    }

    // 파티 피격 섬광 & 고대비 -410! (불기둥 상단)
    if (cyc >= 4.92 && cyc < 5.68) {
      const p = (cyc - 4.92) / 0.76;
      const lblA = p < 0.72 ? 1 : Math.max(0, (1 - p) / 0.28);
      drawPixelHitFlash(ctx, palX + 10, hy - 14, Math.min(1, p * 1.45), "#ef4444", true);
      drawPixelHitFlash(ctx, archX + 8, hy - 12, Math.min(1, p * 1.45), "#fb923c", false);
      drawSparkBurst(ctx, mageX, hy - 14, p, ["#ef4444", "#fb923c", "#fef08a", "#ffffff"], 22);
      const bounce = p < 0.22 ? Math.sin((p / 0.22) * Math.PI) * 9 : 0;
      drawPixelLabel(ctx, "-410!", mageX, Math.max(96, hy - 56 - p * 8 - bounce), "#ff6b6b", lblA, true);
    }

    // 전경 패스: 2패스 빛나는 성검 휘두르기 + 상단 잘림 없는 paladinHolySlash + 이중 황금 검기!
    if (slashP1 >= 0) {
      drawPixelWeaponSwing(ctx, palX, hy, 1, slashP1, "holy");
      drawFxStrip(ctx, "paladinHolySlash", bossX - 18 + bossRecoil, bossY - 48, slashP1);
      drawPixelSlash(ctx, bossX - 28, bossY - 44, -0.1, slashP1, "#fbbf24", 28, false);
      drawPixelHitFlash(ctx, bossX - 18 + bossRecoil, bossY - 48, slashP1, "#fde047", true);
      drawSparkBurst(ctx, bossX - 18 + bossRecoil, bossY - 48, slashP1, ["#ffffff", "#fef08a", "#fbbf24"], 18);
    }
    if (slashP2 >= 0) {
      drawPixelWeaponSwing(ctx, palX, hy, 1, slashP2, "crit");
      drawFxStrip(ctx, "paladinHolySlash", bossX - 14 + bossRecoil, bossY - 52, Math.min(0.99, 0.15 + slashP2 * 0.85));
      drawPixelSlash(ctx, bossX - 26, bossY - 46, -0.18, slashP2, "#fbbf24", 36, true);
      if (slashP2 > 0.08) {
        drawPixelSlash(ctx, bossX - 22, bossY - 42, 0.44, Math.min(1, (slashP2 - 0.08) * 1.25), "#fef08a", 32, true);
      }
      drawPixelHitFlash(ctx, bossX - 14 + bossRecoil, bossY - 52, slashP2, "#fde047", true);
      drawSparkBurst(ctx, bossX - 14 + bossRecoil, bossY - 52, slashP2, ["#fde047", "#fb923c", "#ffffff"], 26);
    }

    // 보스 데미지 팝업: HUD(y<90)와 완전 이격된 좌상단 (bossX - 32, max(96, bossY - 80)) + 72% 선명 홀드!
    if (cyc >= 3.04 && cyc < 3.78) {
      const p = (cyc - 3.04) / 0.74;
      const lblA = p < 0.72 ? 1 : Math.max(0, (1 - p) / 0.28);
      const bounce = p < 0.2 ? Math.sin((p / 0.2) * Math.PI) * 7 : 0;
      drawPixelLabel(ctx, "-184", bossX - 32, Math.max(96, bossY - 80 - p * 8 - bounce), "#ffffff", lblA, true);
    }
    if (cyc >= 3.86 && cyc < 4.5) {
      const p = (cyc - 3.86) / 0.64;
      const lblA = p < 0.72 ? 1 : Math.max(0, (1 - p) / 0.28);
      const bounce = p < 0.2 ? Math.sin((p / 0.2) * Math.PI) * 5 : 0;
      drawPixelLabel(ctx, "-136", bossX - 36, Math.max(96, bossY - 76 - p * 8 - bounce), "#7dd3fc", lblA, true);
    }
    if (cyc >= 5.74 && cyc < 6.64) {
      const p = (cyc - 5.74) / 0.9;
      const lblA = p < 0.72 ? 1 : Math.max(0, (1 - p) / 0.28);
      const bounce = p < 0.18 ? Math.sin((p / 0.18) * Math.PI) * 9 : 0;
      drawPixelLabel(ctx, "-342!", bossX - 32, Math.max(96, bossY - 82 - p * 8 - bounce), "#fde047", lblA, true);
    }

    ctx.restore();

    sceneEl.classList.toggle("is-hurt", hurtVig > 0.08);
    if (hurtVig > 0) {
      drawHurtVignette(ctx, GAME_W, GAME_H, hurtVig);
    }

    const track = sceneEl.querySelector<HTMLElement>(".fr-blade-boss-track");
    const fill = sceneEl.querySelector<HTMLElement>(".fr-blade-boss-fill");
    const trail = sceneEl.querySelector<HTMLElement>(".fr-blade-boss-trail");
    if (track) track.classList.toggle("is-hit", bossHit);
    if (fill) fill.style.width = `${bossHp.toFixed(1)}%`;
    if (trail) trail.style.width = `${bossTrailHp.toFixed(1)}%`;

    const pRow = sceneEl.querySelector<HTMLElement>(".fr-blade-player-hp");
    const pFill = sceneEl.querySelector<HTMLElement>(".fr-blade-player-hp-fill");
    const pTrail = sceneEl.querySelector<HTMLElement>(".fr-blade-player-hp-trail");
    const pNum = sceneEl.querySelector<HTMLElement>(".fr-blade-player-hp-num");
    if (pRow) pRow.classList.toggle("is-hit", heroHit);
    if (pFill) {
      pFill.style.width = `${partyHp.toFixed(1)}%`;
      pFill.classList.toggle("is-warn", partyHp <= 65 && partyHp > 35);
      pFill.classList.toggle("is-danger", partyHp <= 35);
    }
    if (pTrail) pTrail.style.width = `${partyTrailHp.toFixed(1)}%`;
    if (pNum) pNum.textContent = `${Math.round(partyHp)}/100`;
  }

  function renderMonster(ctx: CanvasRenderingContext2D, t: number): void {
    // 8.4초 루프: 흙길(y=140) 행진 → 실제 풀숲 타일(x=220, y=140→176) 진입·풀잎 흩날림 + "!" 조우!
    // → 흙길 복귀 후 야생 푸른 와이번과 교전(얼음 가시 ↔ 화염 폭발) → 12×12 포획 볼 → 흙길 동행!
    const cyc = t % 8.4;
    let tx = 116;
    let ty = 140;
    let tDir: Dir = 1;
    let walking = false;
    let inGrass = false;
    let encounterPop = false;
    let mx = 298;
    let my = 140;
    let wildVisible = true;
    let caught = false;
    let wildHp = 100;
    let wildHit = false;
    let wildWhiteFlash = false;
    let wildRecoil = 0;
    let partnerHit = false;
    let wildLunge = 0;
    let partnerLunge = 0;
    let shake = 0;

    if (cyc < 0.75) {
      // 흙길(y=140) 중앙을 따라 풀숲 입구(x=220)까지 보행
      tx = 116 + (cyc / 0.75) * 104;
      ty = 140;
      tDir = 1;
      walking = true;
      wildVisible = false;
    } else if (cyc < 1.35) {
      // 실제 풀숲 타일(x=220, y=140→172)로 내려가며 풀잎 흩날림 + "!" 조우!
      const p = (cyc - 0.75) / 0.6;
      tx = 220;
      ty = 140 + (p < 0.55 ? (p / 0.55) * 32 : 32);
      tDir = p < 0.55 ? 2 : 1;
      walking = p < 0.55;
      inGrass = ty > 152;
      encounterPop = p >= 0.55;
      wildVisible = p >= 0.55;
      mx = 248 + (p >= 0.55 ? ((p - 0.55) / 0.45) * 50 : 0);
      my = 172 - (p >= 0.55 ? ((p - 0.55) / 0.45) * 32 : 0);
    } else if (cyc < 1.7) {
      // 흙길(y=140)로 복귀해 정면 대치
      const p = (cyc - 1.35) / 0.35;
      tx = 220 - p * 36;
      ty = 172 - p * 32;
      tDir = 0;
      walking = true;
      inGrass = ty > 152;
    } else if (cyc < 6.4) {
      tx = 184;
      ty = 140;
      tDir = 1;
      if (cyc >= 1.85 && cyc < 2.1) wildLunge = -Math.sin(((cyc - 1.85) / 0.25) * Math.PI) * 8;
      if (cyc >= 2.42 && cyc < 2.74) {
        partnerHit = true;
        if (cyc < 2.58) shake = 2;
      }
      if (cyc >= 2.85 && cyc < 3.1) partnerLunge = Math.sin(((cyc - 2.85) / 0.25) * Math.PI) * 9;
      if (cyc >= 3.36 && cyc < 3.72) {
        wildHit = true;
        wildWhiteFlash = cyc < 3.46;
        wildRecoil = Math.round((1 - (cyc - 3.36) / 0.36) * 6);
        if (cyc < 3.52) shake = 2.6;
      }
      if (cyc >= 3.4) wildHp = 32;
    } else {
      const p = (cyc - 6.4) / 2.0;
      tx = 184 - Math.sin(p * Math.PI) * 56;
      ty = 140;
      tDir = p < 0.5 ? 3 : 1;
      walking = true;
      caught = true;
      mx = tx + (tDir === 3 ? 44 : -44);
      my = ty + 1;
    }

    const shX = shake > 0 ? Math.round(Math.sin(t * 140) * shake) : 0;
    const shY = shake > 0 ? Math.round(Math.cos(t * 110) * (shake * 0.6)) : 0;

    ctx.save();
    ctx.translate(shX, shY);

    const bg = bladeImg("bg-monster.png");
    if (bg) ctx.drawImage(bg, 0, 0, GAME_W, GAME_H);

    const walkCol = walking ? WALK_SEQ[Math.floor(t * 8.5) % 4]! : 1;
    const monWalkCol = WALK_SEQ[Math.floor(t * 7.2) % 4]!;
    const wingCol = WALK_SEQ[Math.floor(t * 8.0) % 4]!;
    if (walking) {
      drawFootstepDust(ctx, tx, ty, t, inGrass ? ["#4ade80", "#22c55e", "#bbf7d0"] : ["#e7d5a8", "#d4be8a"]);
    }
    drawChar(ctx, 3, tDir, walkCol, tx, ty);
    if (encounterPop) {
      drawPixelLabel(ctx, "!", tx, ty - 34, "#fde047", 1, true);
    }

    // 1:1 24×32 오버월드 파트너 가시도마뱀 (흙길/풀숲 타일 위 밀착 보행!)
    const partnerImg = bladeImg("monster-partner.png");
    const partX = (caught ? tx + (tDir === 3 ? 22 : -22) : cyc < 1.7 ? tx - 20 : tx + 34) + partnerLunge + (partnerHit ? -4 : 0);
    const partY = ty + 1;
    if (partnerImg) {
      const pDirMon: Dir = caught || cyc < 1.7 ? tDir : 1;
      const pFrame = walking || partnerLunge > 0 ? monWalkCol : (Math.floor(t * 3.5) % 2 === 0 ? 1 : 0);
      drawGroundedShadow(ctx, partX, partY, 8, 2);
      drawMonsterSheet(
        ctx,
        partnerImg,
        pDirMon,
        pFrame,
        partX,
        partY,
        1,
        partnerHit ? "brightness(2.4) hue-rotate(150deg)" : "",
      );
    }

    // 야생 푸른 와이번의 다이아몬드 얼음 결정 → 빙결 가시(dragonewtFrost)! (1.92 ~ 2.46)
    if (cyc >= 1.92 && cyc < 2.46) {
      const p = (cyc - 1.92) / 0.54;
      const ix = mx - 10 - p * (mx - partX - 12);
      const iy = my - 13 + Math.sin(p * Math.PI * 2) * 4;
      drawPixelFrostShard(ctx, ix, iy, t);
      if (p > 0.14) drawPixelFrostShard(ctx, ix + 13, iy - 5, t + 1);
    }
    if (cyc >= 2.42 && cyc < 2.98) {
      const p = (cyc - 2.42) / 0.56;
      drawFxStrip(ctx, "dragonewtFrost", partX, partY - 16, p);
      drawSparkBurst(ctx, partX, partY - 10, p, ["#38bdf8", "#e0f2fe", "#ffffff"], 10);
      drawPixelLabel(ctx, "-18", partX, partY - 30 - p * 10, "#7dd3fc", 1 - p);
    }

    // 파트너 가시도마뱀의 픽셀 화염탄 → 화염 폭발(mageFireBurst)! (2.92 ~ 3.38)
    if (cyc >= 2.92 && cyc < 3.38) {
      const p = (cyc - 2.92) / 0.46;
      const fx = partX + 10 + p * (mx - partX - 18);
      const fy = partY - 11 - Math.sin(p * Math.PI) * 8;
      drawPixelFireball(ctx, fx, fy, 1, 0, t);
    }
    if (cyc >= 3.36 && cyc < 3.92) {
      const p = (cyc - 3.36) / 0.56;
      drawFxStrip(ctx, "mageFireBurst", mx + wildRecoil, my - 18, p);
      drawSparkBurst(ctx, mx + wildRecoil, my - 13, p, ["#fb923c", "#fde047", "#ffffff"], 12);
      drawPixelLabel(ctx, "-46!", mx + wildRecoil, my - 36 - p * 12, "#fde047", 1 - p, true);
    }

    // 1:1 24×32 야생 푸른 와이번
    const mImg = bladeImg("monster-emberkit.png");
    const absorbing = cyc >= 4.4 && cyc < 4.74;
    const insideBall = cyc >= 4.74 && cyc < 6.38;
    if (mImg && wildVisible && !insideBall) {
      const hover = absorbing ? 0 : Math.round(Math.sin(t * 5.2) * 2);
      const drawMx = mx + wildLunge + wildRecoil;
      drawGroundedShadow(ctx, drawMx, my, 8, 2);
      if (absorbing) {
        const ap = (cyc - 4.4) / 0.34;
        const sc = Math.max(0.15, 1 - ap * 0.85);
        drawMonsterSheet(ctx, mImg, 3, wingCol, mx, my, 1 - ap * 0.7, "brightness(3.5) saturate(0.2)", sc);
      } else {
        const wDir: Dir = caught ? tDir : 3;
        const filt = wildWhiteFlash ? "brightness(4.0) saturate(0.15)" : wildHit ? "brightness(2.2)" : "";
        drawMonsterSheet(ctx, mImg, wDir, wingCol, drawMx, my - hover, 1, filt);
      }
      if (!caught && !absorbing) {
        ctx.fillStyle = "rgba(8, 10, 16, 0.86)";
        ctx.fillRect(Math.round(drawMx - 13), Math.round(my - 32), 26, 4);
        ctx.fillStyle = wildHp > 45 ? "#4ade80" : "#facc15";
        ctx.fillRect(Math.round(drawMx - 12), Math.round(my - 31), Math.round((wildHp / 100) * 24), 2);
      }
    }

    // 진성 포켓몬식 둥근 12×12 몬스터볼 포획 시퀀스 (3.94 ~ 6.38)
    if (cyc >= 3.94 && cyc < 6.38) {
      if (cyc < 4.4) {
        const p = (cyc - 3.94) / 0.46;
        const ox = tx + 8 + (mx - tx - 8) * p;
        const oy = ty - 14 + (my - 20 - (ty - 14)) * p - Math.sin(p * Math.PI) * 34;
        drawPixelBall(ctx, ox, oy, false, 0);
      } else if (cyc < 4.74) {
        const ap = (cyc - 4.4) / 0.34;
        ctx.fillStyle = `rgba(254, 202, 202, ${(0.7 - ap * 0.6).toFixed(2)})`;
        ctx.beginPath();
        ctx.moveTo(mx, my - 20);
        ctx.lineTo(mx - 12 * (1 - ap), my - 2);
        ctx.lineTo(mx + 12 * (1 - ap), my - 2);
        ctx.closePath();
        ctx.fill();
        drawPixelBall(ctx, mx, my - 20, true, 0);
      } else if (cyc < 5.14) {
        const dp = (cyc - 4.74) / 0.4;
        const bounceY = dp < 0.55
          ? (my - 20) + (14 * ((dp / 0.55) ** 2))
          : (my - 6) - Math.sin(((dp - 0.55) / 0.45) * Math.PI) * 9;
        drawGroundedShadow(ctx, mx, my, 5, 2);
        drawPixelBall(ctx, mx, bounceY, false, 0);
      } else {
        const wt = cyc - 5.14;
        const locked = wt >= 0.9;
        const wob = locked ? 0 : Math.round(Math.sin(wt * 21) * 2.5);
        const blink = !locked && Math.sin(wt * 21) > 0.3;
        drawGroundedShadow(ctx, mx + wob, my, 5, 2);
        drawPixelBall(ctx, mx, my - 6, blink, wob);
        if (locked) {
          const sp = Math.min(1, (wt - 0.9) / 0.34);
          drawPixelStar(ctx, mx - 12 - sp * 4, my - 16 - sp * 10, "#fde047");
          drawPixelStar(ctx, mx, my - 22 - sp * 12, "#ffffff");
          drawPixelStar(ctx, mx + 12 + sp * 4, my - 16 - sp * 10, "#7dd3fc");
          drawPixelLabel(ctx, "★ GET!", mx, my - 28 - sp * 8, "#fde047", 1 - sp * 0.25, true);
        }
      }
    }

    ctx.restore();
  }

  function renderStory(ctx: CanvasRenderingContext2D, sceneEl: HTMLElement, t: number): void {
    const bg = bladeImg("bg-story.png");
    if (bg) ctx.drawImage(bg, 0, 0, GAME_W, GAME_H);

    // 맵에 원래 배치된 스탠드 조명 2개(200,148 & 376,148) + 자판기(136,146)의 따뜻한 노을 반사광!
    drawTileGlow(ctx, 200, 148, 32, "rgba(253, 186, 116, 0.26)");
    drawTileGlow(ctx, 376, 148, 32, "rgba(253, 186, 116, 0.26)");
    drawTileGlow(ctx, 136, 146, 26, "rgba(186, 230, 253, 0.16)");

    // 실제 옥상 문(104, 166) → 콘크리트 통로 보행 → 나무 데크(y=156)로 올라와 노을을 보던 동행자와 대면!
    const cyc = t % 7.2;
    const npcX = 296;
    const npcY = 156;
    let hx = 112;
    let hy = 166;
    let hDir: Dir = 1;
    let walking = false;
    let npcDir: Dir = 0; // 처음엔 난간 너머 노을을 올려다봄!

    if (cyc < 1.1) {
      hx = 112 + (cyc / 1.1) * 112;
      hy = 166;
      hDir = 1;
      walking = true;
    } else if (cyc < 1.75) {
      const p = (cyc - 1.1) / 0.65;
      hx = 224 + p * 32;
      hy = 166 - p * 10;
      hDir = p < 0.35 ? 0 : 1;
      walking = true;
    } else {
      hx = 256;
      hy = 156;
      hDir = 1;
      npcDir = 3;
    }

    const walkCol = walking ? WALK_SEQ[Math.floor(t * 7.5) % 4]! : 1;
    if (walking) {
      drawFootstepDust(ctx, hx, hy, t, ["#d6b38c", "#f1d7b8"]);
    }
    drawChar(ctx, 6, hDir, walkCol, hx, hy);
    drawChar(ctx, 1, npcDir, 1, npcX, npcY);

    if (cyc >= 1.8 && cyc < 2.6) {
      const bob = Math.round(Math.sin(t * 8) * 1.5);
      drawPixelLabel(ctx, "…", npcX, npcY - 34 + bob, "#fde68a", 0.95);
    }

    for (let i = 0; i < 14; i += 1) {
      const px = ((i * 53 - t * (14 + (i % 4) * 4)) % GAME_W + GAME_W) % GAME_W;
      const py = ((i * 31 + t * (12 + (i % 3) * 3)) % GAME_H);
      ctx.fillStyle = i % 2 === 0 ? "rgba(251, 207, 232, 0.72)" : "rgba(254, 215, 170, 0.68)";
      ctx.fillRect(Math.round(px), Math.round(py), 2, 1);
    }

    const dlg = sceneEl.querySelector<HTMLElement>(".fr-blade-dialog");
    const txt = sceneEl.querySelector<HTMLElement>(".fr-blade-dialog-text");
    if (dlg && txt) {
      const showDlg = cyc >= 1.9 && cyc < 6.65;
      dlg.classList.toggle("is-visible", showDlg);
      if (showDlg) {
        const full = translate(cyc < 4.35 ? "노을 지기 전에, 꼭 전하고 싶은 말이 있었어." : "이 이야기의 결말은 네가 직접 정해 줘.");
        const elapsedLine = cyc < 4.35 ? cyc - 1.9 : cyc - 4.35;
        txt.textContent = full.slice(0, Math.min(full.length, Math.floor(elapsedLine * 24)));
      }
    }
  }

  function renderSouls(ctx: CanvasRenderingContext2D, sceneEl: HTMLElement, t: number): void {
    // 7.4초 루프: 짝수 루프 = 보스 강타에 직격 피격(-440! 체력 52% 급감·적색 비네트·넉백) 후 반격!
    // 홀수 루프 = 아슬아슬 회피(DODGE!) 후 카운터 강타!
    const cyc = t % 7.4;
    const dodgeCycle = Math.floor(t / 7.4) % 2 === 1;
    const bossX = 314;
    const bossY = 148;
    let kx = 246;
    let ky = 206;
    let kDir: Dir = 0;
    let walking = false;
    let dashing = false;
    let slashP = -1;
    let isCritSlash = false;
    let slamP = -1;
    let bossWindup = false;
    let bossHit = false;
    let bossWhite = false;
    let bossHurtProg = 0;
    let bossRecoil = 0;
    let bossHp = 100;
    let bossTrailHp = 100;
    let knightHit = false;
    let knightHurtProg = 0;
    let knightHp = 100;
    let knightTrailHp = 100;
    let hurtVig = 0;
    let shake = 0;

    if (cyc < 1.15) {
      // 중앙 돌계단을 실제로 올라감 (dir=0 Up!)
      const p = cyc / 1.15;
      kx = 246;
      ky = 206 - p * 58;
      kDir = 0;
      walking = true;
    } else if (cyc < 2.25) {
      ky = 148;
      kDir = 1;
      kx = 246 + (cyc >= 1.24 && cyc < 1.66 ? Math.sin(((cyc - 1.24) / 0.42) * Math.PI) * 26 : 0);
      if (cyc >= 1.28 && cyc < 1.66) {
        slashP = (cyc - 1.28) / 0.38;
        bossHit = cyc < 1.58;
        bossWhite = cyc < 1.35;
        bossHurtProg = Math.max(0, 1 - (cyc - 1.28) / 0.36);
        bossRecoil = Math.round(bossHurtProg * 14);
        if (cyc < 1.46) shake = 4.5;
      }
      if (cyc >= 1.32) {
        bossHp = 74;
        bossTrailHp = cyc < 1.82 ? 74 + (1 - (cyc - 1.32) / 0.5) * 26 : 74;
      }
    } else if (cyc < 2.9) {
      kx = 246;
      ky = 148;
      kDir = 1;
      bossWindup = true;
    } else if (cyc < 3.62) {
      const p = (cyc - 2.9) / 0.72;
      slamP = Math.min(1, p * 1.18);
      if (p < 0.5) shake = p < 0.25 ? 8.6 : 4.8;
      ky = 148;
      if (dodgeCycle) {
        kx = p < 0.48 ? 246 - (p / 0.48) * 52 : 194 + ((p - 0.48) / 0.52) * 56;
        kDir = p < 0.48 ? 3 : 1;
        dashing = true;
      } else {
        // 보스 지반 파열 직격 피격 → 뒤쪽 38px 넉백 + 체력 48% 증발!
        const hp = Math.min(1, p / 0.85);
        knightHit = p < 0.88;
        knightHurtProg = Math.max(0, 1 - p / 0.88);
        hurtVig = Math.max(0, 1 - p / 0.95) * 0.72;
        kx = 246 - Math.sin(Math.min(1, hp * 1.4) * Math.PI * 0.5) * 38;
        kDir = 1;
        knightHp = 52;
        knightTrailHp = p < 0.9 ? 52 + (1 - p / 0.9) * 48 : 52;
      }
    } else if (cyc < 5.5) {
      ky = 148;
      const baseKx = dodgeCycle ? 250 : 212 + Math.min(1, (cyc - 3.62) / 0.25) * 38;
      kx = baseKx + (cyc >= 3.68 && cyc < 4.48 ? Math.sin(((cyc - 3.68) / 0.8) * Math.PI) * 28 : 0);
      kDir = 1;
      if (!dodgeCycle) {
        knightHp = 52;
        knightTrailHp = 52;
      }
      if (cyc >= 3.72 && cyc < 4.38) {
        slashP = Math.min(1, (cyc - 3.72) / 0.6);
        isCritSlash = true;
        bossHit = cyc < 4.34;
        bossWhite = cyc < 3.8;
        bossHurtProg = Math.max(0, 1 - (cyc - 3.72) / 0.66);
        bossRecoil = Math.round(bossHurtProg * 20);
        if (cyc < 4.08) shake = 6.8;
      }
      if (cyc >= 3.76) {
        bossHp = 34;
        bossTrailHp = cyc < 4.55 ? 34 + (1 - (cyc - 3.76) / 0.79) * 40 : 34;
      }
    } else {
      // 돌계단 아래로 잠시 후퇴해 다음 사이클 준비
      const p = (cyc - 5.5) / 1.9;
      kx = 246;
      ky = 148 + p * 58;
      kDir = 2;
      walking = true;
      bossHp = 34 + p * 66;
      bossTrailHp = bossHp;
      knightHp = dodgeCycle ? 100 : 52 + p * 48;
      knightTrailHp = knightHp;
    }

    const shX = shake > 0 ? Math.round(Math.sin(t * 145) * shake) : 0;
    const shY = shake > 0 ? Math.round(Math.cos(t * 120) * (shake * 0.75)) : 0;

    ctx.save();
    ctx.translate(shX, shY);

    const bg = bladeImg("bg-souls.png");
    if (bg) ctx.drawImage(bg, 0, 0, GAME_W, GAME_H);

    // 화산 신전 상단 평평한 석조 테라스(168, 148)에 안착한 화톳불
    const campX = 168;
    const campY = 148;
    const cImg = bladeImg(Math.floor(t * 6) % 2 === 0 ? "souls-campfire-1.png" : "souls-campfire-2.png");
    drawTileGlow(ctx, campX, campY - 6, 38 + Math.sin(t * 9) * 3, "rgba(251, 146, 60, 0.40)");
    drawGroundedShadow(ctx, campX, campY, 10, 3);
    if (cImg) ctx.drawImage(cImg, campX - 16, campY - 29, 32, 32);

    // 보스 필살기 암전 + 석조 테라스 바닥 룬 마법진 + 대검 번개 충전!
    if (bossWindup || (slamP >= 0 && slamP < 0.85)) {
      const dimA = bossWindup ? 0.26 : Math.max(0, 0.26 * (1 - slamP / 0.85));
      ctx.fillStyle = `rgba(14, 4, 8, ${dimA.toFixed(2)})`;
      ctx.fillRect(-10, -10, GAME_W + 20, GAME_H + 20);
    }
    if (bossWindup) {
      drawPixelDangerZone(ctx, bossX - 48, bossY - 2, 54, 18, 0.5 + 0.5 * Math.sin(t * 28));
      drawPixelBossSigil(ctx, bossX - 48, bossY - 2, 44, 14, t, "#f97316");
      drawPixelLightningArc(ctx, bossX - 30, bossY - 82, bossX - 38, bossY - 12, Math.floor(t * 18), "#fbbf24");
      drawPixelLabel(ctx, "!", bossX - 38, Math.max(92, bossY - 68), "#f87171", 1, true);
    }

    // 보스 지반 파열 화염 + 거대 참격(drawPixelBossCleave) 모두 기사 뒤쪽 레이어로 내려 기사 매몰 원천 차단!
    if (slamP >= 0 && slamP <= 1) {
      drawPixelGroundSlam(ctx, bossX - 42, bossY - 6, slamP, t);
      if (slamP < 0.55) {
        drawPixelBossCleave(ctx, bossX - 34, bossY - 26, -1, slamP / 0.55, "#b91c1c", "#fbbf24", 56);
      }
    }

    // 1:1 원본 128×128 몰락한 수호기사 — 피격 시 idle + +8px 순수 크림슨 잔상 + 0.26rad 뒤쪽 젖혀짐!
    const isSlamming = slamP >= 0 && slamP < 0.76;
    const bImg = bladeImg(isSlamming ? "souls-golem-punch.png" : "souls-golem-idle.png");
    if (bImg) {
      const bob = bossWhite || bossHurtProg > 0 ? 0 : Math.round(Math.sin(t * 2.5) * 1.1);
      const offset = (bossWindup ? 5 : isSlamming ? -16 : 0) + bossRecoil;
      const sh = bossHit ? Math.round(Math.sin(t * 120) * 4) : 0;
      const secondFlash = slashP > 0.52 && slashP < 0.68;
      drawGroundedShadow(ctx, bossX + offset, bossY, 32, 5);
      if (bossHurtProg > 0.15 && !isSlamming) {
        ctx.save();
        ctx.globalAlpha = bossHurtProg * 0.5;
        ctx.filter = "sepia(1) saturate(7.5) hue-rotate(-38deg) brightness(1.12) contrast(1.15)";
        ctx.translate(bossX + sh + offset + 8, bossY);
        ctx.rotate(bossHurtProg * 0.26);
        ctx.scale(-1, 1);
        ctx.drawImage(bImg, -64, -125, 128, 128);
        ctx.restore();
      }
      ctx.save();
      if (bossWhite || secondFlash) ctx.filter = "brightness(3.4) saturate(0.18)";
      else if (bossHit) ctx.filter = "brightness(1.65)";
      ctx.translate(bossX + sh + offset, bossY);
      if (bossHurtProg > 0 && !isSlamming) {
        ctx.rotate(bossHurtProg * 0.26);
        ctx.scale(1 + bossHurtProg * 0.1, 1 - bossHurtProg * 0.1);
      }
      ctx.scale(-1, 1);
      ctx.drawImage(bImg, -64, -125 + bob, 128, 128);
      ctx.restore();
    }

    if (walking) {
      drawFootstepDust(ctx, kx, ky, t, ["#94a3b8", "#64748b", "#fb923c"]);
    }
    if (dashing) {
      const sign = kDir === 3 ? 1 : -1;
      drawChar(ctx, 7, kDir, 1, kx + sign * 18, ky, 0.25);
      drawChar(ctx, 7, kDir, 1, kx + sign * 9, ky, 0.45);
    }
    // 기사 전경 렌더링 (불기둥/클리브 앞쪽에서 순수 크림슨·순백 플래시 + 넉백 젖혀짐 100% 선명 노출!)
    const walkCol = walking ? WALK_SEQ[Math.floor(t * 9) % 4]! : slashP >= 0 ? 2 : 1;
    const kTilt = knightHurtProg > 0 ? -knightHurtProg * 0.6 : slashP >= 0 ? 0.22 : 0;
    const kLift = knightHurtProg > 0 ? Math.round(Math.sin(knightHurtProg * Math.PI) * 12) : 0;
    const kFlash: 0 | 1 | 2 = !knightHit ? 0 : Math.floor(t * 24) % 2 === 0 ? 2 : 1;
    drawChar(ctx, 7, kDir, walkCol, kx, ky, 1, kFlash, kTilt, kLift);

    if (slamP >= 0 && slamP < 0.18) {
      ctx.fillStyle = `rgba(255, 224, 150, ${(0.28 * (1 - slamP / 0.18)).toFixed(2)})`;
      ctx.fillRect(-10, -10, GAME_W + 20, GAME_H + 20);
    }
    if (cyc >= 2.94 && cyc < 3.68) {
      const p = (cyc - 2.94) / 0.74;
      const lblA = p < 0.72 ? 1 : Math.max(0, (1 - p) / 0.28);
      if (dodgeCycle) {
        drawPixelLabel(ctx, "DODGE!", kx, Math.max(96, ky - 44 - p * 8), "#67e8f9", lblA, true);
      } else {
        drawPixelHitFlash(ctx, kx + 10, ky - 14, Math.min(1, p * 1.45), "#ef4444", true);
        drawSparkBurst(ctx, kx + 10, ky - 14, p, ["#ef4444", "#fb923c", "#fef08a", "#ffffff"], 22);
        const bounce = p < 0.22 ? Math.sin((p / 0.22) * Math.PI) * 9 : 0;
        drawPixelLabel(ctx, "-440!", kx, Math.max(96, ky - 48 - p * 8 - bounce), "#ff6b6b", lblA, true);
      }
    }

    // 전경 패스: 보스보다 앞쪽에 2패스 빛나는 대검 스윙 + demonKnightX(0.2+0.8p 절정 프레임!)
    if (slashP >= 0) {
      drawPixelWeaponSwing(ctx, kx, ky, 1, slashP, isCritSlash ? "crit" : "greatsword");
      drawFxStrip(ctx, isCritSlash ? "demonKnightX" : "demonKnightSlash", bossX - 16 + bossRecoil, bossY - 50, isCritSlash ? Math.min(0.99, 0.2 + slashP * 0.8) : slashP);
      drawPixelSlash(ctx, bossX - 28, bossY - 44, isCritSlash ? -0.16 : -0.05, slashP, isCritSlash ? "#fbbf24" : "#fb923c", isCritSlash ? 34 : 28, isCritSlash);
      drawPixelHitFlash(ctx, bossX - 16 + bossRecoil, bossY - 50, slashP, isCritSlash ? "#fde047" : "#fb923c", true);
      drawSparkBurst(ctx, bossX - 16 + bossRecoil, bossY - 50, slashP, ["#fde047", "#fb923c", "#ffffff"], isCritSlash ? 24 : 16);
    }
    if (cyc >= 1.32 && cyc < 2.04) {
      const p = (cyc - 1.32) / 0.72;
      const lblA = p < 0.72 ? 1 : Math.max(0, (1 - p) / 0.28);
      const bounce = p < 0.2 ? Math.sin((p / 0.2) * Math.PI) * 7 : 0;
      drawPixelLabel(ctx, "-176", bossX - 32, Math.max(96, bossY - 76 - p * 8 - bounce), "#ffffff", lblA, true);
    }
    if (cyc >= 3.74 && cyc < 4.64) {
      const p = (cyc - 3.74) / 0.9;
      const lblA = p < 0.72 ? 1 : Math.max(0, (1 - p) / 0.28);
      const bounce = p < 0.18 ? Math.sin((p / 0.18) * Math.PI) * 9 : 0;
      drawPixelLabel(ctx, "-318!", bossX - 32, Math.max(96, bossY - 78 - p * 8 - bounce), "#fde047", lblA, true);
    }

    for (let i = 0; i < 20; i += 1) {
      const ex = (i * 29 + Math.sin(t * 2 + i) * 10 + GAME_W) % GAME_W;
      const ey = (GAME_H - ((t * (22 + (i % 5) * 7) + i * 23) % GAME_H));
      ctx.fillStyle = i % 2 === 0 ? "rgba(251, 146, 60, 0.8)" : "rgba(254, 240, 138, 0.75)";
      ctx.fillRect(Math.round(ex), Math.round(ey), 2, 2);
    }

    ctx.restore();

    sceneEl.classList.toggle("is-hurt", hurtVig > 0.08);
    if (hurtVig > 0) {
      drawHurtVignette(ctx, GAME_W, GAME_H, hurtVig);
    }

    const track = sceneEl.querySelector<HTMLElement>(".fr-blade-boss-track");
    const fill = sceneEl.querySelector<HTMLElement>(".fr-blade-boss-fill");
    const trail = sceneEl.querySelector<HTMLElement>(".fr-blade-boss-trail");
    if (track) track.classList.toggle("is-hit", bossHit);
    if (fill) fill.style.width = `${bossHp.toFixed(1)}%`;
    if (trail) trail.style.width = `${bossTrailHp.toFixed(1)}%`;

    const pRow = sceneEl.querySelector<HTMLElement>(".fr-blade-player-hp");
    const pFill = sceneEl.querySelector<HTMLElement>(".fr-blade-player-hp-fill");
    const pTrail = sceneEl.querySelector<HTMLElement>(".fr-blade-player-hp-trail");
    const pNum = sceneEl.querySelector<HTMLElement>(".fr-blade-player-hp-num");
    if (pRow) pRow.classList.toggle("is-hit", knightHit);
    if (pFill) {
      pFill.style.width = `${knightHp.toFixed(1)}%`;
      pFill.classList.toggle("is-warn", knightHp <= 65 && knightHp > 35);
      pFill.classList.toggle("is-danger", knightHp <= 35);
    }
    if (pTrail) pTrail.style.width = `${knightTrailHp.toFixed(1)}%`;
    if (pNum) pNum.textContent = `${Math.round(knightHp)}/100`;
  }

  function renderHorror(ctx: CanvasRenderingContext2D, t: number): void {
    const bg = bladeImg("bg-horror.png");
    if (bg) ctx.drawImage(bg, 0, 0, GAME_W, GAME_H);

    // 실제 심야 폐교 하단 메인 복도(y=208) 타일 위 보행 + 오른쪽 복도 끝에서 원령 접근!
    const cyc = t % 6.0;
    const sx = 224 + Math.sin(t * 0.9) * 26;
    const sy = 208;
    const walkCol = WALK_SEQ[Math.floor(t * 5.2) % 4]!;
    const gx = cyc < 3.8 ? 368 - (cyc / 3.8) * 74 : 294 + ((cyc - 3.8) / 2.2) * 74;
    const gy = 206 + Math.cos(t * 2.1) * 2;

    const useMouse = performance.now() < pointerFreshUntil;
    const beamAngle = useMouse
      ? Math.atan2(pointerNy * GAME_H - (sy - 12), pointerNx * GAME_W - sx)
      : -0.05 + Math.sin(t * 1.25) * 0.34;
    const angToGhost = Math.atan2(gy - (sy - 12), gx - sx);
    let diff = Math.abs(beamAngle - angToGhost);
    if (diff > Math.PI) diff = Math.PI * 2 - diff;
    const lit = diff < 0.38;
    const flare = cyc >= 3.7 && cyc < 4.2;

    drawChar(ctx, 6, Math.cos(beamAngle) < 0 ? 3 : 1, walkCol, sx, sy);

    // 1:1 원본 64×64 창백한 원령 (복도 타일 위를 미끄러지듯 추격!)
    const gImg = bladeImg(lit || flare ? "horror-ghost-lunge.png" : "horror-ghost-float.png");
    if (gImg) {
      drawGroundedShadow(ctx, gx, gy, 14, 3, 0.55);
      ctx.save();
      ctx.globalAlpha = lit ? (Math.sin(t * 48) > 0 ? 0.96 : 0.48) : 0.82;
      ctx.drawImage(gImg, Math.round(gx - 32), Math.round(gy - 46), 64, 64);
      ctx.restore();
      if (lit || flare) {
        drawFxStrip(ctx, "ghostPossess", gx, gy - 16, (t * 1.4) % 1, false, 0.85);
      }
    }

    if (maskCtx && maskCanvas) {
      maskCtx.clearRect(0, 0, GAME_W, GAME_H);
      maskCtx.globalCompositeOperation = "source-over";
      maskCtx.fillStyle = flare ? "rgba(3, 5, 11, 0.34)" : "rgba(3, 5, 11, 0.84)";
      maskCtx.fillRect(0, 0, GAME_W, GAME_H);

      maskCtx.globalCompositeOperation = "destination-out";
      const lx = sx;
      const ly = sy - 12;
      const halo = maskCtx.createRadialGradient(lx, ly, 4, lx, ly, 44);
      halo.addColorStop(0, "rgba(0,0,0,0.95)");
      halo.addColorStop(1, "rgba(0,0,0,0)");
      maskCtx.fillStyle = halo;
      maskCtx.beginPath();
      maskCtx.arc(lx, ly, 44, 0, Math.PI * 2);
      maskCtx.fill();

      const coneR = flare ? 225 : 182;
      const cone = maskCtx.createRadialGradient(lx, ly, 6, lx, ly, coneR);
      cone.addColorStop(0, "rgba(0,0,0,0.96)");
      cone.addColorStop(0.7, "rgba(0,0,0,0.74)");
      cone.addColorStop(1, "rgba(0,0,0,0)");
      maskCtx.fillStyle = cone;
      maskCtx.beginPath();
      maskCtx.moveTo(lx, ly);
      maskCtx.arc(lx, ly, coneR, beamAngle - 0.34, beamAngle + 0.34);
      maskCtx.closePath();
      maskCtx.fill();

      ctx.drawImage(maskCanvas, 0, 0);

      if (!lit && !flare) {
        ctx.fillStyle = "rgba(248, 113, 113, 0.85)";
        ctx.fillRect(Math.round(gx - 5), Math.round(gy - 22), 2, 2);
        ctx.fillRect(Math.round(gx + 2), Math.round(gy - 22), 2, 2);
      }
    }
  }

  function tick(ts: number): void {
    if (!activeId) {
      rafId = 0;
      return;
    }
    if (!startTs) startTs = ts;
    const t = (ts - startTs) / 1000;
    const sceneEl = rootEl.querySelector<HTMLElement>(`[data-blade-scene="${activeId}"]`);
    const canvas = sceneEl?.querySelector<HTMLCanvasElement>(".fr-blade-canvas");
    const ctx = canvas?.getContext("2d") ?? null;
    if (ctx && sceneEl) {
      ctx.imageSmoothingEnabled = false;
      ctx.clearRect(0, 0, GAME_W, GAME_H);
      if (activeId === "rpg") renderRpg(ctx, sceneEl, t);
      else if (activeId === "monster") renderMonster(ctx, t);
      else if (activeId === "story") renderStory(ctx, sceneEl, t);
      else if (activeId === "souls") renderSouls(ctx, sceneEl, t);
      else renderHorror(ctx, t);
    }
    rafId = window.requestAnimationFrame(tick);
  }

  return {
    setActive(id: FirstRunBladeId | null): void {
      if (activeId === id) return;
      activeId = id;
      startTs = 0;
      if (activeId && !rafId && typeof window !== "undefined") {
        rafId = window.requestAnimationFrame(tick);
      } else if (!activeId && rafId && typeof window !== "undefined") {
        window.cancelAnimationFrame(rafId);
        rafId = 0;
      }
    },
    setPointer(id: FirstRunBladeId, nx: number, ny: number): void {
      if (id !== activeId) return;
      pointerNx = nx;
      pointerNy = ny;
      pointerFreshUntil = performance.now() + 1800;
    },
    destroy(): void {
      activeId = null;
      if (rafId && typeof window !== "undefined") {
        window.cancelAnimationFrame(rafId);
        rafId = 0;
      }
    },
  };
}
