// start/firstRun/stageInteract.ts
// 2단계 실시간 플레이어블 480×270 픽셀 RPG 미니게임 엔진.
// 보스 반격(텔레그래프·충격파·화염구·플레이어 HP·화톳불 회복), 파트너 몬스터 교전·포획,
// 16비트 타자기 대사창, 픽셀 암전 손전등·원령 추격을 단일 픽셀 그리드 캔버스 위에서 60fps로 구동한다.
import type { FirstRunBladeId } from "./firstRunBlades";
import { synthesizeWalkSheet } from "./photoToHeroSprite";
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
import { drawFxStrip, preloadAllSpriteFx, type FxStripKey } from "./spriteFx";
import {
  clampToWalkable,
  dustColorsForSurface,
  isInTallGrass,
  isWalkable,
  resolveStageWalkMap,
  type StageWalkMap,
} from "./stageCollision";

export type StageFxKind = "embers" | "rain" | "snow" | "wisps" | "flashlight" | "petals" | "mist";

const GAME_W = 480;
const GAME_H = 270;
const CHARSET_URL = "/assets/generated/charsets/FantasyPeople1.png";

const BLADE_HERO_SLOT: Record<FirstRunBladeId, number> = {
  rpg: 4,     // 팔라딘 용사
  monster: 3, // 붉은 베레모 트레이너
  story: 6,   // 갈색 머리 주인공
  souls: 7,   // 검은 갑옷 기사
  horror: 6,  // 손전등 생존자
};

type Dir = 0 | 1 | 2 | 3; // 0: Up, 1: Right, 2: Down, 3: Left

type Particle = {
  x: number;
  y: number;
  vx: number;
  vy: number;
  size: number;
  alpha: number;
  phase: number;
  hue: number;
};

type Spark = {
  x: number;
  y: number;
  vx: number;
  vy: number;
  life: number;
  maxLife: number;
  color: string;
  size: number;
};

type Afterimage = {
  x: number;
  y: number;
  dir: Dir;
  frame: number;
  life: number;
};

type SlashFx = {
  x: number;
  y: number;
  angle: number;
  life: number;
  maxLife: number;
  color: string;
  radius: number;
  heavy?: boolean;
};

type HitFlashFx = {
  x: number;
  y: number;
  life: number;
  maxLife: number;
  color: string;
  heavy: boolean;
};

type GroundSlamFx = {
  x: number;
  y: number;
  life: number;
  maxLife: number;
};

type FirePillarFx = {
  x: number;
  y: number;
  delay: number;
  life: number;
  maxLife: number;
  maxH: number;
  didHit: boolean;
};

type BossCleaveFx = {
  x: number;
  y: number;
  dirSign: 1 | -1;
  life: number;
  maxLife: number;
  outerColor: string;
  midColor: string;
  radius: number;
};

type Projectile = {
  x: number;
  y: number;
  vx: number;
  vy: number;
  owner: "boss" | "wild" | "partner" | "ally";
  kind: "fireball" | "frost" | "ember" | "magic";
  life: number;
};

type TrailPoint = { x: number; y: number; dir: Dir };

type CaptureOrb = {
  active: boolean;
  phase: "fly" | "absorb" | "drop" | "wobble";
  t: number;
  sx: number;
  sy: number;
  tx: number;
  ty: number;
  x: number;
  y: number;
};

type SpriteFxInstance = {
  key: FxStripKey;
  x: number;
  y: number;
  delay: number;
  life: number;
  maxLife: number;
  startProg?: number;
  flipX?: boolean;
  alpha?: number;
  damagePlayerOnActive?: number;
  didHit?: boolean;
};

export function inferStageFx(bladeId: FirstRunBladeId, stageImage: string | undefined): StageFxKind {
  const s = (stageImage ?? "").toLowerCase();
  if (s.includes("volcano") || s.includes("lava") || s.includes("ruined-village")) return "embers";
  if (s.includes("lighthouse") || s.includes("harbor-warehouse") || s.includes("konbini")) return "rain";
  if (s.includes("ice-valley") || s.includes("snow")) return "snow";
  if (s.includes("ghost-palace") || s.includes("clocktower") || s.includes("dungeon-cave") || s.includes("library")) return "wisps";
  if (s.includes("midnight-school") || s.includes("subway") || s.includes("night-office")) return "flashlight";
  if (s.includes("sunset-rooftop") || s.includes("park") || s.includes("joseon") || s.includes("town") || s.includes("school-yard")) return "petals";
  if (s.includes("harbor") || s.includes("forest") || s.includes("lake")) return "mist";
  if (bladeId === "horror") return "flashlight";
  if (bladeId === "souls") return "embers";
  if (bladeId === "story") return "petals";
  if (bladeId === "monster") return "mist";
  return "wisps";
}

export function buildStageReactionLine(
  bladeId: FirstRunBladeId,
  placeLabel: string,
  eventLabel: string,
  trigger: "open" | "stage" | "shuffle" | "wild" | "photo",
): string {
  if (trigger === "photo") return "내 사진이 도트 주인공으로 변신할 준비 완료!";
  if (trigger === "wild") return `${placeLabel}에서 ${eventLabel}?! 재밌겠는데!`;
  if (trigger === "shuffle") return `이번엔 "${eventLabel}" 쪽으로 가 볼까?`;
  if (placeLabel.includes("화산")) return "용암 열기가 여기까지 전해져…!";
  if (placeLabel.includes("폐교")) return "불 꺼진 교실… 방금 발소리 들렸지?";
  if (placeLabel.includes("옥상")) return "노을 지기 전에 꼭 할 말이 있었어.";
  if (placeLabel.includes("지하철")) return "막차가 끊겼어… 저쪽 플랫폼이 수상해.";
  if (placeLabel.includes("편의점")) return "새벽 2시, 형광등이 깜빡이기 시작했다.";
  if (placeLabel.includes("조선")) return "물레방아 소리 너머로 이상한 기운이…";
  if (placeLabel.includes("등대")) return "폭풍이 거세져! 등대 불빛을 지켜야 해.";
  if (placeLabel.includes("얼음")) return "숨결이 얼어붙는 계곡이야. 방심하지 마.";
  if (placeLabel.includes("도깨비불") || placeLabel.includes("폐궁")) return "푸른 도깨비불이 길을 안내하고 있어.";
  if (placeLabel.includes("서고")) return "금지된 서고가 열렸다…";
  if (placeLabel.includes("시계탑")) return "거대한 시계탑 톱니가 멈춰 있어!";
  if (placeLabel.includes("항구")) return "바닷바람이 좋다. 여기서 모험을 시작할까?";
  if (placeLabel.includes("동굴")) return "횃불 너머에서 무언가 반짝이고 있어!";
  if (bladeId === "horror") return "손전등 배터리가 얼마 남지 않았어…";
  if (bladeId === "souls") return "화톳불이 흔들린다. 앞쪽에 강한 기운이 있어.";
  if (bladeId === "monster") return "풀숲이 흔들렸어! 야생 몬스터가 나올 것 같아.";
  if (bladeId === "story") return "이 풍경, 왠지 오래 기억에 남을 것 같아.";
  return `${placeLabel}에 도착했다. 어서 탐색해 보자!`;
}

function buildStoryDialogues(placeLabel: string, eventLabel: string): readonly { speaker: string; text: string }[] {
  return [
    { speaker: "동행자", text: `${placeLabel}… 여기까지 와 줄 줄 알았어.` },
    { speaker: "동행자", text: `사실 "${eventLabel}" 때문에 오래 망설였거든.` },
    { speaker: "동행자", text: "이제 네 선택으로 이 이야기를 끝까지 써 내려가 보자." },
  ];
}

export type StageDiorama = {
  readonly fxCanvas: HTMLCanvasElement;
  readonly actorLayer: HTMLElement;
  setActive(active: boolean): void;
  setScene(opts: {
    bladeId: FirstRunBladeId;
    tone: string;
    heroSprite: string;
    heroPhoto: string | null;
    stageImage: string | undefined;
    placeLabel: string;
    eventLabel: string;
    reaction?: "open" | "stage" | "shuffle" | "wild" | "photo";
  }): void;
  handleStageClick(clientX: number, clientY: number): void;
  handlePointerMove(clientX: number, clientY: number): void;
  destroy(): void;
};

export function createStageDiorama(
  backdropEl: HTMLElement,
  imgLayerA: HTMLElement,
  imgLayerB: HTMLElement,
): StageDiorama {
  const fxCanvas = document.createElement("canvas");
  fxCanvas.className = "fr-stage-fx";
  fxCanvas.width = GAME_W;
  fxCanvas.height = GAME_H;
  fxCanvas.setAttribute("aria-hidden", "true");

  const maskCanvas = typeof document !== "undefined" ? document.createElement("canvas") : null;
  if (maskCanvas) {
    maskCanvas.width = GAME_W;
    maskCanvas.height = GAME_H;
  }
  const maskCtx = maskCanvas?.getContext("2d") ?? null;

  const actorLayer = document.createElement("div");
  actorLayer.className = "fr-stage-actor-layer";
  actorLayer.setAttribute("aria-hidden", "true");

  const bossHud = document.createElement("div");
  bossHud.className = "fr-game-boss-hud";
  const bossNameEl = document.createElement("div");
  bossNameEl.className = "fr-game-boss-name";
  const bossTrack = document.createElement("div");
  bossTrack.className = "fr-game-boss-track";
  const bossTrail = document.createElement("span");
  bossTrail.className = "fr-game-boss-trail";
  const bossFill = document.createElement("span");
  bossFill.className = "fr-game-boss-fill";
  bossTrack.append(bossTrail, bossFill);

  const playerHpRow = document.createElement("div");
  playerHpRow.className = "fr-game-player-hp";
  const playerHpLbl = document.createElement("span");
  playerHpLbl.className = "fr-game-player-hp-lbl";
  playerHpLbl.textContent = "HP";
  const playerHpTrack = document.createElement("div");
  playerHpTrack.className = "fr-game-player-hp-track";
  const playerHpTrail = document.createElement("span");
  playerHpTrail.className = "fr-game-player-hp-trail";
  const playerHpFill = document.createElement("span");
  playerHpFill.className = "fr-game-player-hp-fill";
  playerHpTrack.append(playerHpTrail, playerHpFill);
  const playerHpNum = document.createElement("span");
  playerHpNum.className = "fr-game-player-hp-num";
  playerHpNum.textContent = "100/100";
  playerHpRow.append(playerHpLbl, playerHpTrack, playerHpNum);

  bossHud.append(bossNameEl, bossTrack, playerHpRow);

  const dialogBox = document.createElement("div");
  dialogBox.className = "fr-game-dialog";
  const dialogSpeaker = document.createElement("div");
  dialogSpeaker.className = "fr-game-dialog-speaker";
  const dialogBody = document.createElement("div");
  dialogBody.className = "fr-game-dialog-text";
  const dialogNext = document.createElement("span");
  dialogNext.className = "fr-game-dialog-next";
  dialogNext.textContent = "▼";
  dialogBox.append(dialogSpeaker, dialogBody, dialogNext);

  const toastEl = document.createElement("div");
  toastEl.className = "fr-game-toast";

  const popLayer = document.createElement("div");
  popLayer.className = "fr-game-pop-layer";

  const ctrlHint = document.createElement("div");
  ctrlHint.className = "fr-game-ctrl-hint";

  actorLayer.append(bossHud, dialogBox, toastEl, popLayer, ctrlHint);

  const canCanvas = typeof HTMLCanvasElement !== "undefined";
  const ctx: CanvasRenderingContext2D | null = canCanvas
    ? (() => {
      try { return fxCanvas.getContext("2d"); } catch { return null; }
    })()
    : null;

  const imgCache = new Map<string, HTMLImageElement>();
  function getImg(src: string): HTMLImageElement | null {
    if (typeof Image === "undefined" || !src) return null;
    let img = imgCache.get(src);
    if (!img) {
      img = new Image();
      img.decoding = "async";
      img.src = src;
      imgCache.set(src, img);
    }
    return img.complete && img.naturalWidth > 0 ? img : null;
  }

  const PRELOAD = [
    CHARSET_URL,
    "/assets/harnesses/interactive-props/treasure-chest.png",
    "/assets/start/blades/souls-campfire-1.png",
    "/assets/start/blades/souls-campfire-2.png",
    "/assets/start/blades/souls-golem-idle.png",
    "/assets/start/blades/souls-golem-punch.png",
    "/assets/start/blades/rpg-dragon-idle.png",
    "/assets/start/blades/rpg-dragon-breath.png",
    "/assets/start/blades/monster-emberkit.png",
    "/assets/start/blades/monster-partner.png",
    "/assets/start/blades/horror-ghost-float.png",
    "/assets/start/blades/horror-ghost-lunge.png",
  ];
  for (const src of PRELOAD) getImg(src);
  preloadAllSpriteFx();

  let active = false;
  let rafId = 0;
  let lastTs = 0;
  let elapsed = 0;

  let bladeId: FirstRunBladeId = "souls";
  let fxKind: StageFxKind = "embers";
  let placeLabel = "";
  let eventLabel = "";
  let currentStageUrl: string | undefined;
  let prevStageUrl: string | undefined;
  let stageFade = 1;
  let activeImgSlot: "a" | "b" = "a";

  let customWalkSheet: HTMLCanvasElement | null = null;
  let customPhotoKey = "";
  let walkReskinSeq = 0;

  // 플레이어 상태
  let px = 224;
  let py = 166;
  let tx = 224;
  let ty = 166;
  let pDir: Dir = 1;
  let walkClock = 0;
  let isWalking = false;
  let dashTimer = 0;
  let dashVx = 0;
  let dashVy = 0;
  let attackCooldown = 0;
  let pendingActionOnArrive = false;
  let hasInteracted = false;
  let playerHp = 100;
  let playerTrailHp = 100;
  let playerHitFlash = 0;
  let playerHurtTimer = 0;
  let playerHurtDir: 1 | -1 = -1;
  let playerInvuln = 0;
  let playerDownTimer = 0;
  let hurtVignette = 0;
  let bonfireHealAccum = 0;
  let heroSwingTimer = 0;
  const heroSwingDur = 0.28;
  let heroSwingDir: 1 | -1 = 1;
  let heroSwingCrit = false;
  let bossHudHitTimer = 0;
  let playerHudHitTimer = 0;

  let shakeMag = 0;
  let hitstopTimer = 0;
  let screenFlash = 0;
  let clickMarkX = 0;
  let clickMarkY = 0;
  let clickMarkLife = 0;

  let mouseGx = 240;
  let mouseGy = 152;
  let pointerInCanvas = false;
  let walkMap: StageWalkMap = resolveStageWalkMap(undefined, "souls");

  let trail: TrailPoint[] = [];

  // 보스 AI 상태 (소울 / RPG)
  let bossX = 314;
  let bossY = 148;
  let bossHomeX = 314;
  let bossHp = 100;
  let bossTrailHp = 100;
  let bossHitFlash = 0;
  let bossHurtTimer = 0;
  let bossRecoilX = 0;
  let bossAttackAnim = 0;
  let bossAttackSeq = 0;
  let bossRespawnTimer = 0;
  let bossAiState: "idle" | "windup" = "idle";
  let bossAiTimer = 1.9;

  // RPG 보물상자 & 소울 화톳불 (맵 실제 타일 위 접지 좌표)
  let chestX = 130;
  let chestY = 188;
  let chestOpen = false;
  let chestFrame = 0;
  let bonfireX = 168;
  let bonfireY = 148;

  // 몬스터 수집 (1:1 24×32 파트너 가시도마뱀 + 야생 푸른 와이번 + 반격 AI + 포획구)
  let monHomeX = 300;
  let monHomeY = 140;
  let monX = 300;
  let monY = 140;
  let monHp = 100;
  let monHitFlash = 0;
  let monRecoilX = 0;
  let monAttackTimer = 2.0;
  let monCaught = false;
  let monBuddyX = 160;
  let monBuddyY = 140;
  let partnerX = 214;
  let partnerY = 140;
  const orb: CaptureOrb = { active: false, phase: "fly", t: 0, sx: 0, sy: 0, tx: 0, ty: 0, x: 0, y: 0 };

  // 스토리 NPC & 타자기 대사창
  let npcX = 298;
  let npcY = 158;
  let npcDir: Dir = 3;
  let dialogOpen = false;
  let dialogIdx = 0;
  let dialogChars = 0;
  let dialogLines: readonly { speaker: string; text: string }[] = [];
  let toastTimer = 0;

  // 호러 원령 & 손전등
  let ghostX = 348;
  let ghostY = 206;
  let ghostLit = false;
  let ghostRecoil = 0;
  let flareTimer = 0;

  function tryMove(nextX: number, nextY: number): boolean {
    let moved = false;
    if (isWalkable(walkMap, nextX, py)) {
      px = nextX;
      moved = true;
    }
    if (isWalkable(walkMap, px, nextY)) {
      py = nextY;
      moved = true;
    }
    return moved;
  }

  function applyWalkMapForScene(stageImage: string | undefined, nextBlade: FirstRunBladeId, resetActors: boolean): void {
    walkMap = resolveStageWalkMap(stageImage, nextBlade);
    if (resetActors) {
      px = walkMap.spawn[0];
      py = walkMap.spawn[1];
      tx = px;
      ty = py;
      trail = [];
      for (let i = 0; i < 42; i += 1) trail.push({ x: px - i * 0.6, y: py, dir: 1 });
    } else {
      const clamped = clampToWalkable(walkMap, px, py);
      px = clamped.x;
      py = clamped.y;
      tx = px;
      ty = py;
    }
    if (walkMap.bossPos) {
      bossX = walkMap.bossPos[0];
      bossY = walkMap.bossPos[1];
      bossHomeX = bossX;
    }
    if (walkMap.chestPos) {
      chestX = walkMap.chestPos[0];
      chestY = walkMap.chestPos[1];
    }
    if (walkMap.bonfirePos) {
      bonfireX = walkMap.bonfirePos[0];
      bonfireY = walkMap.bonfirePos[1];
    }
    if (walkMap.monPos) {
      monHomeX = walkMap.monPos[0];
      monHomeY = walkMap.monPos[1];
      monX = monHomeX;
      monY = monHomeY;
    }
    if (walkMap.npcPos) {
      npcX = walkMap.npcPos[0];
      npcY = walkMap.npcPos[1];
    }
    if (walkMap.ghostPos) {
      ghostX = walkMap.ghostPos[0];
      ghostY = walkMap.ghostPos[1];
    }
    monBuddyX = clampToWalkable(walkMap, px - 28, py).x;
    monBuddyY = clampToWalkable(walkMap, px - 28, py).y;
    partnerX = clampToWalkable(walkMap, px + 24, py + 1).x;
    partnerY = clampToWalkable(walkMap, px + 24, py + 1).y;
  }

  const keys = new Set<string>();
  let particles: Particle[] = [];
  let sparks: Spark[] = [];
  let afterimages: Afterimage[] = [];
  let slashes: SlashFx[] = [];
  let hitFlashes: HitFlashFx[] = [];
  let groundSlams: GroundSlamFx[] = [];
  let firePillars: FirePillarFx[] = [];
  let bossCleaves: BossCleaveFx[] = [];
  let spriteFxList: SpriteFxInstance[] = [];
  let projectiles: Projectile[] = [];
  let dustAccum = 0;

  function screenToGame(clientX: number, clientY: number): { gx: number; gy: number } {
    const rect = backdropEl.getBoundingClientRect();
    if (rect.width <= 0 || rect.height <= 0) return { gx: GAME_W / 2, gy: GAME_H / 2 };
    const scale = Math.max(rect.width / GAME_W, rect.height / GAME_H);
    const drawnW = GAME_W * scale;
    const drawnH = GAME_H * scale;
    const offX = (rect.width - drawnW) / 2;
    const offY = (rect.height - drawnH) / 2;
    return {
      gx: Math.max(0, Math.min(GAME_W, (clientX - rect.left - offX) / scale)),
      gy: Math.max(0, Math.min(GAME_H, (clientY - rect.top - offY) / scale)),
    };
  }

  function gameToScreenPercent(gx: number, gy: number): { left: string; top: string } {
    const rect = backdropEl.getBoundingClientRect();
    if (rect.width <= 0 || rect.height <= 0) {
      return { left: `${(gx / GAME_W) * 100}%`, top: `${(gy / GAME_H) * 100}%` };
    }
    const scale = Math.max(rect.width / GAME_W, rect.height / GAME_H);
    const drawnW = GAME_W * scale;
    const drawnH = GAME_H * scale;
    const offX = (rect.width - drawnW) / 2;
    const offY = (rect.height - drawnH) / 2;
    return {
      left: `${(((gx * scale + offX) / rect.width) * 100).toFixed(2)}%`,
      top: `${(((gy * scale + offY) / rect.height) * 100).toFixed(2)}%`,
    };
  }

  function spawnPopup(
    gx: number,
    gy: number,
    text: string,
    kind: "dmg" | "crit" | "loot" | "hurt" | "dodge" = "dmg",
    replaceTag?: "boss" | "player",
  ): void {
    if (replaceTag) {
      for (const prev of popLayer.querySelectorAll(`[data-pop-tag="${replaceTag}"]`)) {
        prev.remove();
      }
    }
    const el = document.createElement("span");
    el.className = `fr-game-pop is-${kind}`;
    if (replaceTag) el.dataset.popTag = replaceTag;
    el.textContent = text;
    const pos = gameToScreenPercent(gx, gy);
    el.style.left = pos.left;
    el.style.top = pos.top;
    popLayer.appendChild(el);
    window.setTimeout(() => { el.remove(); }, 1120);
  }

  function showToast(text: string): void {
    if (dialogOpen) return;
    toastEl.textContent = text;
    toastEl.classList.add("is-visible");
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(() => {
      toastEl.classList.remove("is-visible");
    }, 3000);
  }

  function syncBossHud(): void {
    const show = active && (bladeId === "souls" || bladeId === "rpg") && bossRespawnTimer <= 0;
    bossHud.classList.toggle("is-visible", show);
    if (!show) return;
    bossNameEl.textContent = bladeId === "souls" ? "몰락한 수호기사" : "심연의 아크데몬";
    bossFill.style.width = `${Math.max(0, Math.min(100, bossHp))}%`;
    bossTrail.style.width = `${Math.max(0, Math.min(100, bossTrailHp))}%`;
    bossTrack.classList.toggle("is-hit", bossHudHitTimer > 0);
    playerHpLbl.textContent = bladeId === "rpg" ? "PARTY" : "HP";
    const clampedHp = Math.max(0, Math.min(100, playerHp));
    playerHpFill.style.width = `${clampedHp}%`;
    playerHpTrail.style.width = `${Math.max(clampedHp, Math.min(100, playerTrailHp))}%`;
    playerHpFill.classList.toggle("is-warn", clampedHp <= 65 && clampedHp > 35);
    playerHpFill.classList.toggle("is-danger", clampedHp <= 35);
    playerHpRow.classList.toggle("is-hit", playerHudHitTimer > 0);
    playerHpNum.textContent = `${Math.round(clampedHp)}/100`;
  }

  function syncCtrlHint(): void {
    const label = bladeId === "souls"
      ? "WASD 이동 · Space 베기 · Shift 반격 회피"
      : bladeId === "rpg"
        ? "WASD 이동 · 상자 개봉 · Space 베기/화염구 쳐내기"
        : bladeId === "monster"
          ? "WASD 이동 · Space 파트너 공격 → 약화 후 포획구"
          : bladeId === "story"
            ? "WASD 이동 · 동료 클릭 / Space 대화"
            : "마우스 손전등 조준 · WASD 이동 · Space 섬광";
    ctrlHint.textContent = label;
    ctrlHint.classList.toggle("is-faded", hasInteracted);
  }

  function damagePlayer(amount: number, fromX: number, fromY: number): void {
    if (playerInvuln > 0 || playerDownTimer > 0) return;
    if (dashTimer > 0) {
      // 회피 무적 프레임 성공!
      spawnPopup(px, py - 34, "DODGE!", "dodge");
      spawnSparks(px, py - 10, 12, ["#67e8f9", "#ffffff"], 82);
      playerInvuln = 0.45;
      return;
    }
    playerHp = Math.max(0, playerHp - amount);
    playerHitFlash = 1.02;
    playerHurtTimer = 1.08;
    playerHurtDir = px >= fromX ? 1 : -1;
    playerInvuln = 0.92;
    playerHudHitTimer = 0.52;
    hurtVignette = 0.92;
    shakeMag = Math.max(shakeMag, 8.8);
    hitstopTimer = 0.09;
    const prevPx = px;
    const prevPy = py;
    const dx = px - fromX;
    const dy = py - fromY;
    const len = Math.hypot(dx, dy) || 1;
    // 강한 넉백(벽 충돌 유지하며 단계별 밀어내기 + trail[] 동반 후퇴로 RPG 동료도 함께 밀려남!)
    for (let s = 0; s < 4; s += 1) {
      tryMove(px + (dx / len) * 7.5, py + (dy / len) * 4);
    }
    const kbDx = px - prevPx;
    const kbDy = py - prevPy;
    if (kbDx !== 0 || kbDy !== 0) {
      for (const pt of trail) {
        const clamped = clampToWalkable(walkMap, pt.x + kbDx, pt.y + kbDy);
        pt.x = clamped.x;
        pt.y = clamped.y;
      }
    }
    tx = px;
    ty = py;
    const fxOff = px <= fromX ? 10 : -10;
    hitFlashes.push({ x: px + fxOff, y: py - 14, life: 0, maxLife: 0.36, color: "#ef4444", heavy: true });
    spawnSparks(px + fxOff, py - 14, 24, ["#ef4444", "#fb923c", "#fef08a", "#ffffff"], 100);
    spawnPopup(px, Math.max(96, py - 48), `-${amount * 10}!`, "hurt", "player");
    if (playerHp <= 0) {
      playerDownTimer = 0.95;
      spawnPopup(px, Math.max(82, py - 68), "✖ 쓰러졌다!", "hurt");
    }
    syncBossHud();
  }

  function seedParticles(kind: StageFxKind): void {
    const count = kind === "rain" ? 56 : kind === "embers" ? 36 : kind === "snow" ? 42 : kind === "wisps" ? 16 : kind === "mist" ? 10 : kind === "flashlight" ? 18 : 22;
    particles = [];
    for (let i = 0; i < count; i += 1) particles.push(makeParticle(kind, true));
  }

  function makeParticle(kind: StageFxKind, scatterY: boolean): Particle {
    const r = Math.random;
    if (kind === "embers") {
      return { x: r() * GAME_W, y: scatterY ? r() * GAME_H : GAME_H + 6, vx: (r() - 0.5) * 14, vy: -(18 + r() * 34), size: 1 + Math.floor(r() * 2), alpha: 0.55 + r() * 0.45, phase: r() * 6.28, hue: 18 + r() * 28 };
    }
    if (kind === "rain") {
      return { x: r() * (GAME_W + 60), y: scatterY ? r() * GAME_H : -10, vx: -75 - r() * 25, vy: 250 + r() * 90, size: 7 + r() * 7, alpha: 0.25 + r() * 0.25, phase: 0, hue: 205 };
    }
    if (kind === "snow") {
      return { x: r() * GAME_W, y: scatterY ? r() * GAME_H : -4, vx: (r() - 0.5) * 12, vy: 12 + r() * 20, size: 1 + Math.floor(r() * 2), alpha: 0.5 + r() * 0.45, phase: r() * 6.28, hue: 200 };
    }
    if (kind === "wisps") {
      return { x: 40 + r() * (GAME_W - 80), y: 40 + r() * (GAME_H - 90), vx: (r() - 0.5) * 8, vy: (r() - 0.5) * 7, size: 2, alpha: 0.5 + r() * 0.45, phase: r() * 6.28, hue: r() > 0.35 ? 192 : 44 };
    }
    if (kind === "mist") {
      return { x: scatterY ? r() * GAME_W : -60, y: 50 + r() * 170, vx: 6 + r() * 8, vy: 0, size: 32 + r() * 44, alpha: 0.05 + r() * 0.05, phase: r() * 6.28, hue: 205 };
    }
    if (kind === "flashlight") {
      return { x: r() * GAME_W, y: r() * GAME_H, vx: (r() - 0.5) * 5, vy: -4 - r() * 5, size: 1, alpha: 0.35 + r() * 0.35, phase: r() * 6.28, hue: 46 };
    }
    return { x: r() * GAME_W, y: scatterY ? r() * GAME_H : -6, vx: -10 - r() * 14, vy: 10 + r() * 14, size: 2, alpha: 0.5 + r() * 0.4, phase: r() * 6.28, hue: 24 + r() * 22 };
  }

  function spawnSparks(x: number, y: number, count: number, colors: readonly string[], speed = 64): void {
    for (let i = 0; i < count; i += 1) {
      const a = Math.random() * Math.PI * 2;
      const sp = speed * (0.35 + Math.random() * 0.85);
      sparks.push({
        x,
        y,
        vx: Math.cos(a) * sp,
        vy: Math.sin(a) * sp - 12,
        life: 0,
        maxLife: 0.28 + Math.random() * 0.24,
        color: colors[i % colors.length]!,
        size: Math.random() > 0.45 ? 2 : 1,
      });
    }
  }

  function dirFromVec(dx: number, dy: number): Dir {
    if (Math.abs(dx) >= Math.abs(dy)) return dx < 0 ? 3 : 1;
    return dy < 0 ? 0 : 2;
  }

  function resetWorldForBlade(nextBlade: FirstRunBladeId, stageImage?: string): void {
    bladeId = nextBlade;
    pDir = 1;
    dashTimer = 0;
    hitstopTimer = 0;
    screenFlash = 0;
    bossAttackSeq = 0;
    playerHp = 100;
    playerTrailHp = 100;
    playerHitFlash = 0;
    playerHurtTimer = 0;
    playerInvuln = 0;
    playerDownTimer = 0;
    hurtVignette = 0;
    heroSwingTimer = 0;
    bossHudHitTimer = 0;
    playerHudHitTimer = 0;
    pendingActionOnArrive = false;
    dialogOpen = false;
    dialogBox.classList.remove("is-visible");
    projectiles = [];
    slashes = [];
    hitFlashes = [];
    groundSlams = [];
    firePillars = [];
    bossCleaves = [];
    spriteFxList = [];

    bossHp = 100;
    bossTrailHp = 100;
    bossHitFlash = 0;
    bossHurtTimer = 0;
    bossRecoilX = 0;
    bossAttackAnim = 0;
    bossRespawnTimer = 0;
    bossAiState = "idle";
    bossAiTimer = 1.8;

    chestOpen = false;
    chestFrame = 0;

    monHp = 100;
    monHitFlash = 0;
    monRecoilX = 0;
    monAttackTimer = 1.9;
    monCaught = false;
    orb.active = false;

    ghostRecoil = 0;
    flareTimer = 0;

    applyWalkMapForScene(stageImage, nextBlade, true);
    syncBossHud();
    syncCtrlHint();
  }

  function triggerDash(): void {
    if (dashTimer > 0) return;
    hasInteracted = true;
    syncCtrlHint();
    const dx = pDir === 1 ? 1 : pDir === 3 ? -1 : 0;
    const dy = pDir === 2 ? 1 : pDir === 0 ? -1 : 0;
    dashVx = dx * 215;
    dashVy = dy * 215;
    dashTimer = 0.2;
    spawnSparks(px, py + 2, 6, ["#e2e8f0", "#94a3b8"], 38);
  }

  function triggerGenreAction(): void {
    hasInteracted = true;
    syncCtrlHint();

    // 1. 스토리: NPC 대화
    if (bladeId === "story") {
      if (dialogOpen) {
        const line = dialogLines[dialogIdx];
        if (line && dialogChars < line.text.length) {
          dialogChars = line.text.length;
          dialogBody.textContent = line.text;
          return;
        }
        dialogIdx += 1;
        if (dialogIdx >= dialogLines.length) {
          dialogOpen = false;
          dialogBox.classList.remove("is-visible");
        } else {
          dialogChars = 0;
          dialogSpeaker.textContent = dialogLines[dialogIdx]!.speaker;
          dialogBody.textContent = "";
        }
        return;
      }
      pDir = dirFromVec(npcX - px, npcY - py);
      npcDir = dirFromVec(px - npcX, py - npcY);
      dialogLines = buildStoryDialogues(placeLabel || "노을 지는 옥상", eventLabel || "그날 밤의 약속");
      dialogIdx = 0;
      dialogChars = 0;
      dialogOpen = true;
      toastEl.classList.remove("is-visible");
      dialogSpeaker.textContent = dialogLines[0]!.speaker;
      dialogBody.textContent = "";
      dialogBox.classList.add("is-visible");
      spawnSparks(npcX, npcY - 24, 6, ["#fde68a", "#f9a8d4"], 36);
      return;
    }

    // 2. 몬스터 수집: 1타 파트너 가시도마뱀 불꽃 공격 → 약화 시 포획구 투척!
    if (bladeId === "monster") {
      if (monCaught) {
        spawnSparks(monBuddyX, monBuddyY - 12, 8, ["#7dd3fc", "#fde047"], 48);
        spawnPopup(monBuddyX, monBuddyY - 22, "♥ 푸른 와이번", "loot");
        return;
      }
      if (orb.active) return;
      pDir = dirFromVec(monX - px, monY - py);
      if (monHp > 45) {
        const ang = Math.atan2(monY - partnerY, monX - partnerX);
        projectiles.push({
          x: partnerX + 8,
          y: partnerY - 10,
          vx: Math.cos(ang) * 190,
          vy: Math.sin(ang) * 190,
          owner: "partner",
          kind: "ember",
          life: 1.4,
        });
        spawnSparks(partnerX + 8, partnerY - 10, 6, ["#fb923c", "#fde047"], 44);
        return;
      }
      orb.active = true;
      orb.phase = "fly";
      orb.t = 0;
      orb.sx = px;
      orb.sy = py - 10;
      orb.tx = monX;
      orb.ty = monY - 6;
      orb.x = orb.sx;
      orb.y = orb.sy;
      return;
    }

    // 3. 호러: 손전등 섬광 펄스
    if (bladeId === "horror") {
      flareTimer = 0.42;
      shakeMag = 2.4;
      const dx = ghostX - px;
      const dy = ghostY - py;
      const dist = Math.hypot(dx, dy) || 1;
      ghostRecoil = 0.85;
      ghostX = Math.max(70, Math.min(GAME_W - 60, ghostX + (dx / dist) * 62));
      ghostY = Math.max(66, Math.min(GAME_H - 68, ghostY + (dy / dist) * 44));
      spriteFxList.push({ key: "ghostPossess", x: ghostX, y: ghostY - 14, delay: 0, life: 0, maxLife: 0.65 });
      spawnSparks(px, py - 12, 10, ["#fef08a", "#ffffff"], 72);
      spawnPopup(ghostX, ghostY - 16, "빛에 쫓겨났다!", "loot");
      return;
    }

    // 4. 왕도 RPG: 보물상자 개봉
    if (bladeId === "rpg" && !chestOpen && Math.hypot(px - chestX, py - chestY) < 48) {
      pDir = dirFromVec(chestX - px, chestY - py);
      chestOpen = true;
      chestFrame = 0.01;
      spawnSparks(chestX, chestY - 10, 14, ["#fde047", "#ffffff", "#60a5fa"], 76);
      spawnPopup(chestX, chestY - 22, "✦ 전설의 성검 획득!", "loot");
      showToast("보물상자를 열었다! 전설의 성검을 얻었다.");
      return;
    }

    // 5. souls & rpg: 실시간 근접 파고들기 + 도트 무기 스윙 + 64×64 정본 참격 FX + 보스 경직/기울기!
    if (attackCooldown > 0 || playerDownTimer > 0) return;
    attackCooldown = 0.28;
    const distToBoss = Math.hypot(bossX - px, bossY - py);
    const lockBoss = bossRespawnTimer <= 0 && distToBoss < 118;
    const targetX = lockBoss ? bossX : px + (pDir === 1 ? 26 : pDir === 3 ? -26 : 0);
    const targetY = lockBoss ? bossY : py + (pDir === 2 ? 22 : pDir === 0 ? -22 : 0);
    const angle = lockBoss
      ? Math.atan2(targetY - py, targetX - px)
      : (pDir === 1 ? 0 : pDir === 3 ? Math.PI : pDir === 0 ? -Math.PI / 2 : Math.PI / 2);
    pDir = dirFromVec(Math.cos(angle), Math.sin(angle));

    const crit = Math.random() > 0.52;
    heroSwingTimer = heroSwingDur;
    heroSwingDir = Math.cos(angle) < -0.1 ? -1 : 1;
    heroSwingCrit = crit;

    afterimages.push({ x: px, y: py, dir: pDir, frame: 2, life: 0.22 });
    const lungeStep = lockBoss ? Math.min(36, Math.max(10, distToBoss - 42)) : 12;
    for (let s = 0; s < 3; s += 1) {
      tryMove(px + (Math.cos(angle) * lungeStep) / 3, py + (Math.sin(angle) * lungeStep * 0.45) / 3);
    }
    afterimages.push({ x: px - Math.cos(angle) * 8, y: py, dir: pDir, frame: 2, life: 0.16 });
    tx = px;
    ty = py;

    const sx = lockBoss ? bossX + (px <= bossX ? -24 : 24) : px + Math.cos(angle) * 24;
    const sy = lockBoss ? bossY - 48 : py - 14 + Math.sin(angle) * 14;
    slashes.push({
      x: sx,
      y: sy,
      angle,
      life: 0,
      maxLife: crit ? 0.32 : 0.26,
      color: crit ? "#fbbf24" : bladeId === "souls" ? "#fb923c" : "#fbbf24",
      radius: crit ? 34 : 28,
      heavy: crit,
    });
    if (crit) {
      slashes.push({
        x: sx + 4,
        y: sy + 3,
        angle: angle + 0.48,
        life: 0,
        maxLife: 0.3,
        color: "#fef08a",
        radius: 28,
        heavy: true,
      });
    }

    // 적 투사체 쳐내기(패링!)
    for (let i = projectiles.length - 1; i >= 0; i -= 1) {
      const pr = projectiles[i]!;
      if (pr.owner === "boss" && Math.hypot(pr.x - (px + Math.cos(angle) * 20), pr.y - (py - 10)) < 32) {
        projectiles.splice(i, 1);
        hitstopTimer = 0.06;
        shakeMag = 3.2;
        hitFlashes.push({ x: pr.x, y: pr.y, life: 0, maxLife: 0.24, color: "#67e8f9", heavy: true });
        spawnSparks(pr.x, pr.y, 14, ["#67e8f9", "#ffffff", "#fde047"], 88);
        spawnPopup(pr.x, pr.y - 12, "DEFLECT!", "dodge");
      }
    }

    if (lockBoss) {
      const dmg = crit ? 286 + Math.floor(Math.random() * 68) : 168 + Math.floor(Math.random() * 42);
      bossHp = Math.max(0, bossHp - (crit ? 26 : 18));
      // 보스 피격 시 공격 모션(bossAttackAnim) 절대 켜지 않음 — 전용 경직 타이머(bossHurtTimer 0.65s)로 분리!
      bossHitFlash = 0.16;
      bossHurtTimer = crit ? 0.65 : 0.56;
      bossHudHitTimer = 0.28;
      bossRecoilX = px <= bossX ? (crit ? 20 : 14) : (crit ? -20 : -14);
      hitstopTimer = crit ? 0.085 : 0.055;
      shakeMag = crit ? 7.0 : 4.6;
      const hitX = bossX + (px <= bossX ? -16 : 16);
      const hitY = bossY - 50;
      spriteFxList.push({
        key: bladeId === "souls" ? "demonKnightX" : "paladinHolySlash",
        x: hitX,
        y: hitY,
        delay: 0,
        life: 0,
        maxLife: crit ? 0.52 : 0.46,
        startProg: bladeId === "souls" ? 0.2 : crit ? 0.15 : 0,
        flipX: px > bossX,
      });
      hitFlashes.push({
        x: hitX,
        y: hitY,
        life: 0,
        maxLife: crit ? 0.36 : 0.28,
        color: crit ? "#fde047" : bladeId === "souls" ? "#fb923c" : "#fde047",
        heavy: true,
      });
      spawnSparks(hitX, hitY, crit ? 26 : 18, crit ? ["#fef08a", "#fb923c", "#ffffff"] : ["#ffffff", "#fef08a", "#fbbf24"], 110);
      // 보스 좌상단 안전 이격 좌표 (bossX ± 34, y >= 96) + 직전 희미한 보스 팝업 제거!
      spawnPopup(bossX + (px <= bossX ? -34 : 34), Math.max(96, bossY - 80), crit ? `-${dmg}!` : `-${dmg}`, crit ? "crit" : "dmg", "boss");

      // 왕도 RPG 동료 마법사 아케인 볼트 연계 지원!
      if (bladeId === "rpg" && bossHp > 0) {
        const magePos = trail[Math.min(trail.length - 1, 13)] ?? { x: px - 22, y: py, dir: pDir };
        const mAng = Math.atan2(bossY - 46 - (magePos.y - 12), bossX - magePos.x);
        projectiles.push({
          x: magePos.x + Math.cos(mAng) * 8,
          y: magePos.y - 12,
          vx: Math.cos(mAng) * 205,
          vy: Math.sin(mAng) * 205,
          owner: "ally",
          kind: "magic",
          life: 1.2,
        });
      }

      if (bossHp <= 0) {
        bossRespawnTimer = 2.6;
        bossAiState = "idle";
        hitstopTimer = 0.1;
        shakeMag = 7.4;
        hitFlashes.push({ x: bossX, y: bossY - 52, life: 0, maxLife: 0.36, color: "#fde047", heavy: true });
        spawnSparks(bossX, bossY - 46, 28, ["#fde047", "#fb923c", "#ffffff"], 124);
        spawnPopup(bossX - 24, Math.max(92, bossY - 76), bladeId === "souls" ? "✦ 수호자 격파!" : "✦ 승리! EXP +240", "loot");
      }
      syncBossHud();
    }
  }

  function handleStageClick(clientX: number, clientY: number): void {
    if (!active) return;
    const { gx, gy } = screenToGame(clientX, clientY);
    hasInteracted = true;
    syncCtrlHint();

    if (bladeId === "story" && dialogOpen) {
      triggerGenreAction();
      return;
    }

    if ((bladeId === "souls" || bladeId === "rpg") && bossRespawnTimer <= 0 && Math.hypot(gx - bossX, gy - (bossY - 12)) < 42) {
      if (Math.hypot(px - bossX, py - bossY) < 76) {
        triggerGenreAction();
      } else {
        const ang = Math.atan2(py - bossY, px - bossX);
        const dest = clampToWalkable(walkMap, bossX + Math.cos(ang) * 44, bossY + Math.sin(ang) * 24);
        tx = dest.x;
        ty = dest.y;
        pendingActionOnArrive = true;
      }
      return;
    }

    if (bladeId === "rpg" && !chestOpen && Math.hypot(gx - chestX, gy - (chestY - 8)) < 28) {
      if (Math.hypot(px - chestX, py - chestY) < 44) {
        triggerGenreAction();
      } else {
        const dest = clampToWalkable(walkMap, chestX + 20, chestY + 4);
        tx = dest.x;
        ty = dest.y;
        pendingActionOnArrive = true;
      }
      return;
    }

    if (bladeId === "monster" && !monCaught && Math.hypot(gx - monX, gy - (monY - 10)) < 36) {
      triggerGenreAction();
      return;
    }

    if (bladeId === "story" && Math.hypot(gx - npcX, gy - (npcY - 10)) < 32) {
      if (Math.hypot(px - npcX, py - npcY) < 56) {
        triggerGenreAction();
      } else {
        const dest = clampToWalkable(walkMap, npcX - 28, npcY + 2);
        tx = dest.x;
        ty = dest.y;
        pendingActionOnArrive = true;
      }
      return;
    }

    if (bladeId === "horror" && Math.hypot(gx - ghostX, gy - (ghostY - 8)) < 38) {
      triggerGenreAction();
      return;
    }

    const dest = clampToWalkable(walkMap, gx, gy);
    tx = dest.x;
    ty = dest.y;
    pendingActionOnArrive = false;
    clickMarkX = tx;
    clickMarkY = ty;
    clickMarkLife = 0.42;
  }

  function handlePointerMove(clientX: number, clientY: number): void {
    if (!active) return;
    const { gx, gy } = screenToGame(clientX, clientY);
    mouseGx = gx;
    mouseGy = gy;
    pointerInCanvas = true;
    if (bladeId === "horror") {
      pDir = dirFromVec(gx - px, gy - py);
    }
  }

  function drawGroundedShadow(c: CanvasRenderingContext2D, x: number, y: number, rx: number, ry: number): void {
    const cx = Math.round(x);
    const cy = Math.round(y);
    c.fillStyle = "rgba(0, 0, 0, 0.28)";
    c.fillRect(cx - rx, cy - Math.floor(ry / 2), rx * 2, ry);
    c.fillStyle = "rgba(0, 0, 0, 0.56)";
    c.fillRect(cx - Math.max(3, rx - 2), cy - Math.floor(ry / 2) + 1, Math.max(6, (rx - 2) * 2), Math.max(2, ry - 2));
  }

  function drawTileGlow(c: CanvasRenderingContext2D, x: number, y: number, r: number, color: string): void {
    const g = c.createRadialGradient(Math.round(x), Math.round(y), 2, Math.round(x), Math.round(y), r);
    g.addColorStop(0, color);
    g.addColorStop(1, "rgba(0, 0, 0, 0)");
    c.fillStyle = g;
    c.beginPath();
    c.arc(Math.round(x), Math.round(y), r, 0, Math.PI * 2);
    c.fill();
  }

  function drawTileHoverCursor(c: CanvasRenderingContext2D): void {
    if (!pointerInCanvas) return;
    const tileX = Math.floor(mouseGx / 16) * 16;
    const tileY = Math.floor(mouseGy / 16) * 16;
    const walkable = isWalkable(walkMap, tileX + 8, tileY + 8);
    if (walkable) {
      c.fillStyle = "rgba(255, 255, 255, 0.08)";
      c.fillRect(tileX + 1, tileY + 1, 14, 14);
      c.fillStyle = "rgba(248, 250, 252, 0.62)";
      // 4개 모서리 픽셀 브래킷 ([ ])
      c.fillRect(tileX, tileY, 4, 1);
      c.fillRect(tileX, tileY, 1, 4);
      c.fillRect(tileX + 12, tileY, 4, 1);
      c.fillRect(tileX + 15, tileY, 1, 4);
      c.fillRect(tileX, tileY + 15, 4, 1);
      c.fillRect(tileX, tileY + 12, 1, 4);
      c.fillRect(tileX + 12, tileY + 15, 4, 1);
      c.fillRect(tileX + 15, tileY + 12, 1, 4);
    } else {
      c.fillStyle = "rgba(248, 113, 113, 0.28)";
      c.fillRect(tileX, tileY, 2, 1);
      c.fillRect(tileX, tileY, 1, 2);
      c.fillRect(tileX + 14, tileY, 2, 1);
      c.fillRect(tileX + 15, tileY, 1, 2);
      c.fillRect(tileX, tileY + 15, 2, 1);
      c.fillRect(tileX, tileY + 14, 1, 2);
      c.fillRect(tileX + 14, tileY + 15, 2, 1);
      c.fillRect(tileX + 15, tileY + 14, 1, 2);
    }
  }

  function drawCharFrame(
    c: CanvasRenderingContext2D,
    slotIdx: number,
    dir: Dir,
    frameCol: number,
    x: number,
    y: number,
    overrideSheet?: HTMLCanvasElement | null,
    alpha = 1,
    hitFlash: 0 | 1 | 2 = 0,
    tilt = 0,
    lift = 0,
  ): void {
    c.save();
    c.globalAlpha = alpha;
    drawGroundedShadow(c, x, y, 7, 4);
    if (hitFlash === 2) c.filter = "brightness(3.2) saturate(0.2)";
    else if (hitFlash === 1) c.filter = "sepia(1) saturate(7.5) hue-rotate(-38deg) brightness(1.12) contrast(1.15)";
    const drawImg = (dx: number, dy: number) => {
      if (overrideSheet) {
        c.drawImage(overrideSheet, frameCol * 24, dir * 32, 24, 32, dx, dy, 24, 32);
      } else {
        const sheet = getImg(CHARSET_URL);
        if (sheet) {
          const bx = (slotIdx % 4) * 72 + frameCol * 24;
          const by = Math.floor(slotIdx / 4) * 128 + dir * 32;
          c.drawImage(sheet, bx, by, 24, 32, dx, dy, 24, 32);
        }
      }
    };
    if (tilt !== 0 || lift !== 0) {
      c.translate(Math.round(x), Math.round(y - lift));
      c.rotate(tilt);
      drawImg(-12, -29);
    } else {
      drawImg(Math.round(x - 12), Math.round(y - 29));
    }
    // 실제 풀숲 타일 안에 들어가면 발목에 풀잎 오버레이로 깊이감 부여!
    if (alpha >= 0.9 && tilt === 0 && isInTallGrass(walkMap, x, y)) {
      const rx = Math.round(x);
      const ry = Math.round(y);
      c.fillStyle = "#15803d";
      c.fillRect(rx - 7, ry - 4, 3, 4);
      c.fillRect(rx - 2, ry - 5, 4, 5);
      c.fillRect(rx + 4, ry - 4, 3, 4);
      c.fillStyle = "#4ade80";
      c.fillRect(rx - 6, ry - 5, 2, 2);
      c.fillRect(rx - 1, ry - 6, 2, 2);
      c.fillRect(rx + 5, ry - 5, 2, 2);
    }
    c.restore();
  }

  function step(ts: number): void {
    if (!active) return;
    const rawDt = Math.min(0.05, lastTs ? (ts - lastTs) / 1000 : 0.016);
    lastTs = ts;
    if (hitstopTimer > 0) {
      hitstopTimer = Math.max(0, hitstopTimer - rawDt);
    }
    const dt = hitstopTimer > 0 ? rawDt * 0.08 : rawDt;
    elapsed += dt;

    if (stageFade < 1) stageFade = Math.min(1, stageFade + rawDt * 3.4);
    if (attackCooldown > 0) attackCooldown = Math.max(0, attackCooldown - rawDt);
    if (shakeMag > 0) shakeMag = Math.max(0, shakeMag - rawDt * 22);
    if (screenFlash > 0) screenFlash = Math.max(0, screenFlash - rawDt);
    if (clickMarkLife > 0) clickMarkLife = Math.max(0, clickMarkLife - rawDt);
    if (bossHitFlash > 0) bossHitFlash = Math.max(0, bossHitFlash - rawDt);
    if (bossHurtTimer > 0) bossHurtTimer = Math.max(0, bossHurtTimer - rawDt);
    if (bossRecoilX !== 0) bossRecoilX *= Math.pow(0.002, rawDt);
    if (Math.abs(bossRecoilX) < 0.25) bossRecoilX = 0;
    if (bossAttackAnim > 0) bossAttackAnim = Math.max(0, bossAttackAnim - dt);
    if (monHitFlash > 0) monHitFlash = Math.max(0, monHitFlash - rawDt);
    if (monRecoilX !== 0) monRecoilX *= Math.pow(0.001, rawDt);
    if (Math.abs(monRecoilX) < 0.25) monRecoilX = 0;
    if (playerHitFlash > 0) playerHitFlash = Math.max(0, playerHitFlash - rawDt);
    if (playerHurtTimer > 0) playerHurtTimer = Math.max(0, playerHurtTimer - rawDt);
    if (playerInvuln > 0) playerInvuln = Math.max(0, playerInvuln - rawDt);
    if (hurtVignette > 0) hurtVignette = Math.max(0, hurtVignette - rawDt * 0.66);
    actorLayer.classList.toggle("is-hurt", hurtVignette > 0.08);
    if (heroSwingTimer > 0) heroSwingTimer = Math.max(0, heroSwingTimer - rawDt);
    if (bossHudHitTimer > 0) {
      bossHudHitTimer = Math.max(0, bossHudHitTimer - rawDt);
      if (bossHudHitTimer === 0) bossTrack.classList.remove("is-hit");
    }
    if (playerHudHitTimer > 0) {
      playerHudHitTimer = Math.max(0, playerHudHitTimer - rawDt);
      if (playerHudHitTimer === 0) playerHpRow.classList.remove("is-hit");
    }
    if (playerDownTimer > 0) {
      playerDownTimer -= rawDt;
      if (playerDownTimer <= 0) {
        playerHp = 100;
        playerTrailHp = 100;
        spawnPopup(px, py - 46, "✦ 화톳불에서 부활!", "loot");
        spawnSparks(px, py - 14, 14, ["#86efac", "#fde047", "#ffffff"], 64);
        syncBossHud();
      }
    }
    if (ghostRecoil > 0) ghostRecoil = Math.max(0, ghostRecoil - dt);
    if (flareTimer > 0) flareTimer = Math.max(0, flareTimer - rawDt);

    if (bossTrailHp > bossHp) {
      bossTrailHp = Math.max(bossHp, bossTrailHp - dt * 34);
      bossTrail.style.width = `${bossTrailHp.toFixed(1)}%`;
    }
    if (playerTrailHp > playerHp) {
      playerTrailHp = Math.max(playerHp, playerTrailHp - dt * 28);
      playerHpTrail.style.width = `${playerTrailHp.toFixed(1)}%`;
    }
    if (bossRespawnTimer > 0) {
      bossRespawnTimer -= dt;
      if (bossRespawnTimer <= 0) {
        bossHp = 100;
        bossTrailHp = 100;
        bossAiState = "idle";
        bossAiTimer = 1.8;
        syncBossHud();
      }
    }

    if (chestOpen && chestFrame < 4) {
      chestFrame = Math.min(4, chestFrame + dt * 11);
    }

    if (dialogOpen) {
      const line = dialogLines[dialogIdx];
      if (line && dialogChars < line.text.length) {
        dialogChars = Math.min(line.text.length, dialogChars + dt * 34);
        dialogBody.textContent = line.text.slice(0, Math.floor(dialogChars));
      }
    }

    // 1. 플레이어 이동 (실제 타일맵 보행 영역 충돌 + 벽/난간 슬라이딩!)
    if (dashTimer > 0) {
      dashTimer -= dt;
      tryMove(px + dashVx * dt, py + dashVy * dt);
      tx = px;
      ty = py;
      afterimages.push({ x: px, y: py, dir: pDir, frame: 1, life: 0.22 });
      isWalking = true;
    } else {
      let kvx = 0;
      let kvy = 0;
      if (keys.has("KeyA") || keys.has("ArrowLeft")) kvx -= 1;
      if (keys.has("KeyD") || keys.has("ArrowRight")) kvx += 1;
      if (keys.has("KeyW") || keys.has("ArrowUp")) kvy -= 1;
      if (keys.has("KeyS") || keys.has("ArrowDown")) kvy += 1;

      if (kvx !== 0 || kvy !== 0) {
        const len = Math.hypot(kvx, kvy) || 1;
        const speed = 96;
        const moved = tryMove(px + (kvx / len) * speed * dt, py + (kvy / len) * speed * dt);
        tx = px;
        ty = py;
        pDir = dirFromVec(kvx, kvy);
        isWalking = moved;
        pendingActionOnArrive = false;
        hasInteracted = true;
        syncCtrlHint();
      } else {
        const dx = tx - px;
        const dy = ty - py;
        const dist = Math.hypot(dx, dy);
        if (dist > 2) {
          const stepDist = Math.min(dist, 108 * dt);
          const moved = tryMove(px + (dx / dist) * stepDist, py + (dy / dist) * stepDist);
          pDir = dirFromVec(dx, dy);
          if (moved) {
            isWalking = true;
          } else {
            tx = px;
            ty = py;
            isWalking = false;
          }
        } else {
          isWalking = false;
          if (pendingActionOnArrive) {
            pendingActionOnArrive = false;
            triggerGenreAction();
          }
        }
      }
    }

    if (isWalking) {
      walkClock += dt * 8.5;
      trail.unshift({ x: px, y: py, dir: pDir });
      if (trail.length > 48) trail.pop();
      dustAccum += dt;
      if (dustAccum > 0.13) {
        dustAccum = 0;
        const inGrass = isInTallGrass(walkMap, px, py);
        const palette = dustColorsForSurface(walkMap.surface, inGrass);
        const color = palette[Math.floor(Math.random() * palette.length)]!;
        sparks.push({
          x: px + (Math.random() - 0.5) * 7,
          y: py - (inGrass ? 3 : 0),
          vx: (Math.random() - 0.5) * (inGrass ? 24 : 14),
          vy: inGrass ? -18 : -9,
          life: 0,
          maxLife: inGrass ? 0.34 : 0.26,
          color,
          size: inGrass ? 2 : 1,
        });
      }
    } else {
      walkClock = 0;
    }

    // 2. 보스 반격 AI (souls: 텔레그래프 + 충격파 반격, rpg: 텔레그래프 + 화염구 반격)
    if ((bladeId === "souls" || bladeId === "rpg") && bossRespawnTimer <= 0) {
      bossX = bossHomeX + Math.sin(elapsed * 0.85) * 8;
      bossAiTimer -= dt;
      if (bossAiState === "idle" && bossAiTimer <= 0) {
        bossAiState = "windup";
        bossAiTimer = 0.62;
      } else if (bossAiState === "windup" && bossAiTimer <= 0) {
        bossAiState = "idle";
        bossAiTimer = 2.45;
        bossAttackAnim = 1.25;
        const bossFaceSign: 1 | -1 = px <= bossX ? -1 : 1;
        bossAttackSeq += 1;
        if (bladeId === "souls") {
          const slamX = bossX + bossFaceSign * 44;
          bossCleaves.push({
            x: bossX + bossFaceSign * 34,
            y: bossY - 26,
            dirSign: bossFaceSign,
            life: 0,
            maxLife: 0.46,
            outerColor: "#b91c1c",
            midColor: "#fbbf24",
            radius: 58,
          });
          groundSlams.push({ x: slamX, y: bossY - 4, life: 0, maxLife: 1.12 });
          shakeMag = Math.max(shakeMag, 7.2);
          screenFlash = 0.16;
          spawnSparks(slamX, bossY - 8, 22, ["#ef4444", "#fb923c", "#fef08a", "#ffffff"], 96);
          if (Math.hypot(px - slamX, py - bossY) < 82) {
            damagePlayer(42, bossX, bossY);
          }
        } else {
          // 심연의 아크데몬 필살기: 매 공격마다 파티 정위치([0, -24, 26], maxLife=1.12s) 3연 지옥염 기둥 보장 + 짝수 턴 화염구 추가!
          const muzzleX = bossX + bossFaceSign * 42;
          const muzzleY = bossY - 28;
          bossRecoilX = bossFaceSign * 14;
          shakeMag = Math.max(shakeMag, 6.8);
          screenFlash = 0.15;
          bossCleaves.push({
            x: bossX + bossFaceSign * 36,
            y: bossY - 28,
            dirSign: bossFaceSign,
            life: 0,
            maxLife: 0.48,
            outerColor: "#dc2626",
            midColor: "#fb923c",
            radius: 56,
          });
          const offsets = [4, -20, -44] as const;
          for (let k = 0; k < offsets.length; k += 1) {
            firePillars.push({
              x: px + offsets[k]!,
              y: py - 4,
              delay: k * 0.05,
              life: 0,
              maxLife: 1.2,
              maxH: 76 + k * 8,
              didHit: false,
            });
          }
          spawnSparks(muzzleX, muzzleY, 18, ["#ef4444", "#fb923c", "#fef08a", "#ffffff"], 88);
          if (bossAttackSeq % 2 === 0) {
            const baseAng = Math.atan2(py - 12 - muzzleY, px - muzzleX);
            for (const spread of [-0.26, 0, 0.26]) {
              const a = baseAng + spread;
              projectiles.push({
                x: muzzleX,
                y: muzzleY,
                vx: Math.cos(a) * 148,
                vy: Math.sin(a) * 148,
                owner: "boss",
                kind: "fireball",
                life: 2.2,
              });
            }
          }
        }
      }
      // 화톳불 근처 서 있으면 HP 회복 (souls)
      if (bladeId === "souls" && playerHp < 100 && Math.hypot(px - bonfireX, py - bonfireY) < 34) {
        bonfireHealAccum += dt;
        if (bonfireHealAccum > 0.6) {
          bonfireHealAccum = 0;
          playerHp = Math.min(100, playerHp + 18);
          spawnPopup(px, py - 30, "+18 HP", "loot");
          spawnSparks(px, py - 12, 6, ["#86efac", "#fde047"], 40);
          syncBossHud();
        }
      }
    }

    // 3. 몬스터 수집 AI (1:1 24×32 파트너 가시도마뱀 팔로우 + 야생 푸른 와이번 얼음 반격 + 포획)
    if (bladeId === "monster") {
      const pAnchor = monCaught
        ? (trail[Math.min(trail.length - 1, 12)] ?? { x: px - 22, y: py + 1 })
        : clampToWalkable(walkMap, px + 24, py + 1);
      partnerX += (pAnchor.x - partnerX) * Math.min(1, dt * 6.5);
      partnerY += (pAnchor.y - partnerY) * Math.min(1, dt * 6.5);

      if (!monCaught && !orb.active) {
        monX = monHomeX + Math.sin(elapsed * 1.4) * 10;
        monY = monHomeY + Math.cos(elapsed * 1.9) * 2;
        monAttackTimer -= dt;
        if (monAttackTimer <= 0) {
          monAttackTimer = 2.35;
          const ang = Math.atan2(partnerY - 12 - (monY - 14), partnerX - (monX - 10));
          projectiles.push({
            x: monX - 10,
            y: monY - 14,
            vx: Math.cos(ang) * 138,
            vy: Math.sin(ang) * 138,
            owner: "wild",
            kind: "frost",
            life: 1.8,
          });
        }
      } else if (monCaught) {
        const bAnchor = trail[Math.min(trail.length - 1, 24)] ?? { x: px - 42, y: py };
        monBuddyX += (bAnchor.x - monBuddyX) * Math.min(1, dt * 6.2);
        monBuddyY += (bAnchor.y - monBuddyY) * Math.min(1, dt * 6.2);
      }

      if (orb.active) {
        orb.t += dt;
        if (orb.phase === "fly") {
          const p = Math.min(1, orb.t / 0.42);
          orb.x = orb.sx + (orb.tx - orb.sx) * p;
          orb.y = orb.sy + (orb.ty - 16 - orb.sy) * p - Math.sin(p * Math.PI) * 34;
          if (p >= 1) {
            orb.phase = "absorb";
            orb.t = 0;
            orb.x = orb.tx;
            orb.y = orb.ty - 16;
            spawnSparks(orb.tx, orb.ty - 12, 10, ["#ffffff", "#fecaca", "#fde047"], 62);
          }
        } else if (orb.phase === "absorb") {
          if (orb.t >= 0.34) {
            orb.phase = "drop";
            orb.t = 0;
          }
        } else if (orb.phase === "drop") {
          const dp = Math.min(1, orb.t / 0.38);
          orb.y = dp < 0.55
            ? (orb.ty - 16) + 16 * ((dp / 0.55) ** 2)
            : orb.ty - Math.sin(((dp - 0.55) / 0.45) * Math.PI) * 9;
          if (dp >= 1) {
            orb.phase = "wobble";
            orb.t = 0;
            orb.y = orb.ty;
          }
        } else {
          if (orb.t >= 0.92) {
            orb.active = false;
            monCaught = true;
            monBuddyX = orb.tx;
            monBuddyY = orb.ty + 4;
            spawnSparks(orb.tx, orb.ty - 4, 18, ["#fde047", "#7dd3fc", "#ffffff"], 82);
            spawnPopup(orb.tx, orb.ty - 22, "★ 푸른 와이번 포획!", "loot");
            showToast("푸른 와이번이 동료가 되었다! 이제 파트너와 함께 걸어다닌다.");
          }
        }
      }
    }

    // 4. 투사체 충돌 처리 (화염구 / 얼음조각 / 파트너 불꽃탄 / 아군 마법탄)
    for (let i = projectiles.length - 1; i >= 0; i -= 1) {
      const pr = projectiles[i]!;
      pr.life -= dt;
      pr.x += pr.vx * dt;
      pr.y += pr.vy * dt;
      if (pr.life <= 0 || pr.x < 0 || pr.x > GAME_W || pr.y < 0 || pr.y > GAME_H) {
        projectiles.splice(i, 1);
        continue;
      }
      if (pr.owner === "boss" && Math.hypot(pr.x - px, pr.y - (py - 12)) < 18) {
        projectiles.splice(i, 1);
        damagePlayer(34, pr.x, pr.y);
      } else if (pr.owner === "ally" && bossRespawnTimer <= 0 && Math.hypot(pr.x - bossX, pr.y - (bossY - 46)) < 40) {
        projectiles.splice(i, 1);
        bossHp = Math.max(0, bossHp - 8);
        bossHitFlash = 0.09;
        bossHurtTimer = Math.max(bossHurtTimer, 0.22);
        bossRecoilX = px <= bossX ? 6 : -6;
        shakeMag = Math.max(shakeMag, 2.8);
        spriteFxList.push({ key: "thunder", x: pr.x, y: pr.y - 6, delay: 0, life: 0, maxLife: 0.42 });
        spawnSparks(pr.x, pr.y, 10, ["#ffffff", "#38bdf8", "#fde047"], 68);
        spawnPopup(bossX - 44, Math.max(96, bossY - 72), "-112", "dmg");
        syncBossHud();
      } else if (pr.owner === "wild" && Math.hypot(pr.x - partnerX, pr.y - (partnerY - 10)) < 16) {
        projectiles.splice(i, 1);
        shakeMag = Math.max(shakeMag, 1.8);
        spriteFxList.push({ key: "dragonewtFrost", x: partnerX, y: partnerY - 16, delay: 0, life: 0, maxLife: 0.56 });
        spawnSparks(partnerX, partnerY - 10, 8, ["#38bdf8", "#e0f2fe", "#ffffff"], 56);
        spawnPopup(partnerX, partnerY - 24, "-16", "dmg");
      } else if (pr.owner === "partner" && !monCaught && Math.hypot(pr.x - monX, pr.y - (monY - 10)) < 18) {
        projectiles.splice(i, 1);
        monHp = Math.max(22, monHp - 62);
        monHitFlash = 0.22;
        monRecoilX = 6;
        hitstopTimer = 0.045;
        shakeMag = Math.max(shakeMag, 2.6);
        spriteFxList.push({ key: "mageFireBurst", x: monX, y: monY - 18, delay: 0, life: 0, maxLife: 0.52 });
        spawnSparks(monX, monY - 12, 12, ["#fb923c", "#fde047", "#ffffff"], 68);
        spawnPopup(monX, monY - 28, "-48! 약화됨", "crit");
      }
    }

    // 5. 스토리 NPC 시선
    if (bladeId === "story" && Math.hypot(px - npcX, py - npcY) < 76) {
      npcDir = dirFromVec(px - npcX, py - npcY);
    }

    // 6. 호러 원령 추격 & 돌진 위협
    if (bladeId === "horror") {
      const angToMouse = Math.atan2(mouseGy - (py - 12), mouseGx - px);
      const angToGhost = Math.atan2(ghostY - (py - 12), ghostX - px);
      let diff = Math.abs(angToMouse - angToGhost);
      if (diff > Math.PI) diff = Math.PI * 2 - diff;
      const distG = Math.hypot(ghostX - px, ghostY - py);
      ghostLit = diff < 0.36 && distG < 220;
      if (!ghostLit && ghostRecoil <= 0) {
        const sp = 28;
        ghostX += ((px - ghostX) / (distG || 1)) * sp * dt;
        ghostY += ((py - ghostY) / (distG || 1)) * sp * dt;
        if (distG < 20) {
          ghostRecoil = 0.9;
          damagePlayer(15, ghostX, ghostY);
          ghostX = Math.max(60, Math.min(GAME_W - 60, ghostX + (ghostX < px ? -48 : 48)));
        }
      } else if (ghostLit) {
        ghostX += (Math.random() - 0.5) * 1.4;
      }
    }

    // ── 480×270 단일 픽셀 그리드 캔버스 렌더링 ─────────────────────────────
    if (ctx) {
      ctx.imageSmoothingEnabled = false;
      ctx.clearRect(0, 0, GAME_W, GAME_H);

      const shX = shakeMag > 0 ? Math.round((Math.random() - 0.5) * shakeMag * 2) : 0;
      const shY = shakeMag > 0 ? Math.round((Math.random() - 0.5) * shakeMag * 2) : 0;

      ctx.save();
      ctx.translate(shX, shY);

      // EXACT 1:1 480×270 타일맵 렌더링 (비정수 확대·찌그러짐 원천 금지!)
      const prevImg = prevStageUrl ? getImg(prevStageUrl) : null;
      const currImg = currentStageUrl ? getImg(currentStageUrl) : null;
      if (prevImg && stageFade < 1) {
        ctx.drawImage(prevImg, 0, 0, GAME_W, GAME_H);
      }
      if (currImg) {
        ctx.save();
        ctx.globalAlpha = stageFade;
        ctx.drawImage(currImg, 0, 0, GAME_W, GAME_H);
        ctx.restore();
      } else {
        ctx.fillStyle = "#0b0e16";
        ctx.fillRect(0, 0, GAME_W, GAME_H);
      }

      // 보스 필살기 암전 + 바닥 룬 마법진 + 대검 번개 충전!
      const bossUltActive = (bladeId === "souls" || bladeId === "rpg") && bossRespawnTimer <= 0
        && (bossAiState === "windup" || firePillars.length > 0 || groundSlams.length > 0 || bossCleaves.length > 0);
      if (bossUltActive) {
        ctx.fillStyle = "rgba(18, 3, 8, 0.26)";
        ctx.fillRect(-10, -10, GAME_W + 20, GAME_H + 20);
      }
      if ((bladeId === "souls" || bladeId === "rpg") && bossRespawnTimer <= 0 && bossAiState === "windup") {
        const pulse = 0.5 + 0.5 * Math.sin(elapsed * 28);
        const bossFaceSign = px <= bossX ? -1 : 1;
        if (bladeId === "souls") {
          drawPixelDangerZone(ctx, bossX + bossFaceSign * 48, bossY - 2, 56, 22, pulse);
          drawPixelBossSigil(ctx, bossX + bossFaceSign * 48, bossY - 2, 46, 16, elapsed, "#f97316");
          drawPixelLightningArc(ctx, bossX + bossFaceSign * 30, bossY - 82, bossX + bossFaceSign * 38, bossY - 12, Math.floor(elapsed * 18), "#fbbf24");
        } else {
          drawPixelBossSigil(ctx, bossX + bossFaceSign * 66, bossY + 1, 68, 20, elapsed, "#ef4444");
          const cx = bossX + bossFaceSign * 44;
          const cy = bossY - 28;
          for (let i = 0; i < 12; i += 1) {
            const a = elapsed * 8 + (i / 12) * Math.PI * 2;
            const r = Math.max(2, (bossAiTimer / 0.62) * 26);
            ctx.fillStyle = i % 3 === 0 ? "#ef4444" : i % 3 === 1 ? "#fb923c" : "#fef08a";
            ctx.fillRect(Math.round(cx + Math.cos(a) * r), Math.round(cy + Math.sin(a) * r), 2, 2);
          }
          ctx.fillStyle = "#ffffff";
          ctx.fillRect(cx - 3, cy - 3, 6, 6);
          drawPixelLightningArc(ctx, bossX + bossFaceSign * 24, bossY - 82, cx, cy, Math.floor(elapsed * 16), "#fb923c");
        }
      }

      // 실제 16×16 타일맵 위 격자 호버 커서 + 클릭 목적지 타일 핑
      drawTileHoverCursor(ctx);
      if (clickMarkLife > 0) {
        const tx16 = Math.floor(clickMarkX / 16) * 16;
        const ty16 = Math.floor(clickMarkY / 16) * 16;
        const alpha = (clickMarkLife / 0.42) * 0.85;
        ctx.strokeStyle = `rgba(253, 224, 71, ${alpha.toFixed(2)})`;
        ctx.lineWidth = 1;
        ctx.strokeRect(tx16 + 0.5, ty16 + 0.5, 15, 15);
      }

      // 기존 맵에 이미 구워져 있는 화로/가로등 위치에 동적 빛 반사만 살짝 얹어 공간 일체감 확보!
      if (currentStageUrl?.includes("abyss-boss-hall")) {
        const fl = 0.24 + 0.08 * Math.sin(elapsed * 7.4);
        drawTileGlow(ctx, 176, 134, 34, `rgba(56, 189, 248, ${fl.toFixed(2)})`);
        drawTileGlow(ctx, 304, 134, 34, `rgba(56, 189, 248, ${fl.toFixed(2)})`);
      } else if (currentStageUrl?.includes("sunset-rooftop")) {
        const fl = 0.22 + 0.06 * Math.sin(elapsed * 5.2);
        drawTileGlow(ctx, 200, 148, 36, `rgba(253, 186, 116, ${fl.toFixed(2)})`);
        drawTileGlow(ctx, 376, 148, 36, `rgba(253, 186, 116, ${fl.toFixed(2)})`);
      }

      for (let i = afterimages.length - 1; i >= 0; i -= 1) {
        const ai = afterimages[i]!;
        ai.life -= dt;
        if (ai.life <= 0) { afterimages.splice(i, 1); continue; }
        drawCharFrame(ctx, BLADE_HERO_SLOT[bladeId], ai.dir, ai.frame, ai.x, ai.y, customWalkSheet, (ai.life / 0.22) * 0.38);
      }

      // 보스 지옥염 기둥 · 지반 파열 · 보스 대검 클리브를 액터 뒤(배경 패스)에 그려 피격 쓰러짐 실루엣을 절대 가리지 않음!
      for (let i = firePillars.length - 1; i >= 0; i -= 1) {
        const fp = firePillars[i]!;
        if (fp.delay > 0) {
          fp.delay -= rawDt;
          continue;
        }
        fp.life += rawDt;
        if (fp.life >= fp.maxLife) { firePillars.splice(i, 1); continue; }
        const prog = fp.life / fp.maxLife;
        drawPixelFirePillar(ctx, fp.x, fp.y, prog, fp.maxH, elapsed + i * 1.4);
        if (!fp.didHit && prog >= 0.16 && prog < 0.72 && Math.abs(px - fp.x) < 34 && Math.abs(py - fp.y) < 42) {
          fp.didHit = true;
          damagePlayer(40, fp.x, fp.y);
        }
      }
      for (let i = groundSlams.length - 1; i >= 0; i -= 1) {
        const gs = groundSlams[i]!;
        gs.life += rawDt;
        if (gs.life >= gs.maxLife) { groundSlams.splice(i, 1); continue; }
        drawPixelGroundSlam(ctx, gs.x, gs.y, gs.life / gs.maxLife, elapsed);
      }
      for (let i = bossCleaves.length - 1; i >= 0; i -= 1) {
        const bc = bossCleaves[i]!;
        bc.life += rawDt;
        if (bc.life >= bc.maxLife) { bossCleaves.splice(i, 1); continue; }
        drawPixelBossCleave(ctx, bc.x, bc.y, bc.dirSign, bc.life / bc.maxLife, bc.outerColor, bc.midColor, bc.radius);
      }

      const drawables: { y: number; draw: () => void }[] = [];
      const WALK_SEQ = [0, 1, 2, 1] as const;
      const heroCol = heroSwingTimer > 0 ? 2 : isWalking ? WALK_SEQ[Math.floor(walkClock) % 4]! : 1;
      const hurtProg = playerDownTimer > 0 ? 1 : Math.min(1, playerHurtTimer / 1.08);
      const pTilt = playerDownTimer > 0
        ? playerHurtDir * 1.15
        : hurtProg > 0
          ? playerHurtDir * hurtProg * 0.6
          : heroSwingTimer > 0 ? heroSwingDir * 0.22 : 0;
      const pLift = playerDownTimer > 0
        ? 0
        : hurtProg > 0 ? Math.round(Math.sin(hurtProg * Math.PI) * 12) : 0;
      const pFlash: 0 | 1 | 2 = playerHitFlash <= 0 ? 0 : Math.floor(elapsed * 24) % 2 === 0 ? 2 : 1;

      drawables.push({
        y: py + 4,
        draw: () => {
          drawCharFrame(ctx, BLADE_HERO_SLOT[bladeId], pDir, heroCol, px, py, customWalkSheet, 1, pFlash, pTilt, pLift);
        },
      });

      if (bladeId === "rpg") {
        const f1 = trail[Math.min(trail.length - 1, 13)] ?? { x: px - 22, y: py, dir: pDir };
        const f2 = trail[Math.min(trail.length - 1, 26)] ?? { x: px - 44, y: py, dir: pDir };
        const fCol = isWalking ? WALK_SEQ[(Math.floor(walkClock) + 2) % 4]! : 1;
        drawables.push({
          y: f1.y + 3,
          draw: () => {
            drawCharFrame(ctx, 2, f1.dir, fCol, f1.x, f1.y, null, 1, pFlash, pTilt * 0.88, Math.round(pLift * 0.85));
          },
        });
        drawables.push({
          y: f2.y + 3,
          draw: () => {
            drawCharFrame(ctx, 1, f2.dir, fCol, f2.x, f2.y, null, 1, pFlash, pTilt * 0.88, Math.round(pLift * 0.85));
          },
        });

        drawables.push({
          y: chestY,
          draw: () => {
            const chestImg = getImg("/assets/harnesses/interactive-props/treasure-chest.png");
            if (!chestImg) return;
            const fi = Math.min(4, Math.floor(chestFrame));
            drawGroundedShadow(ctx, chestX, chestY, 9, 4);
            ctx.drawImage(chestImg, fi * 32, 0, 32, 32, Math.round(chestX - 16), Math.round(chestY - 26), 32, 32);
            if (!chestOpen && Math.sin(elapsed * 4) > 0) {
              ctx.fillStyle = "#fde047";
              ctx.fillRect(Math.round(chestX - 1), Math.round(chestY - 28), 2, 2);
            }
          },
        });

        if (bossRespawnTimer <= 0) {
          drawables.push({
            y: bossY,
            draw: () => {
              const bImg = getImg(bossAttackAnim > 0 || bossAiState === "windup" ? "/assets/start/blades/rpg-dragon-breath.png" : "/assets/start/blades/rpg-dragon-idle.png");
              if (!bImg) return;
              const bossFaceLeft = px <= bossX;
              const hurtP = Math.min(1, bossHurtTimer / 0.62);
              const bob = bossHitFlash > 0 || hurtP > 0 ? 0 : Math.round(Math.sin(elapsed * 3.0) * 1.2);
              const windOff = bossAiState === "windup" ? (bossFaceLeft ? 5 : -5) : 0;
              const bShake = hurtP > 0 ? Math.round(Math.sin(elapsed * 125) * 4) : 0;
              const drawBx = Math.round(bossX + bossRecoilX + windOff + bShake);
              const secondFlash = hurtP > 0.25 && hurtP < 0.42;
              drawGroundedShadow(ctx, drawBx, bossY, 34, 9);
              if (hurtP > 0.18 && bossAttackAnim <= 0) {
                ctx.save();
                ctx.globalAlpha = hurtP * 0.48;
                ctx.filter = "sepia(1) saturate(7.5) hue-rotate(-38deg) brightness(1.12) contrast(1.15)";
                ctx.translate(drawBx + (bossFaceLeft ? 8 : -8), Math.round(bossY));
                ctx.rotate((bossFaceLeft ? 1 : -1) * hurtP * 0.26);
                if (bossFaceLeft) ctx.scale(-1, 1);
                ctx.drawImage(bImg, -64, -124, 128, 128);
                ctx.restore();
              }
              ctx.save();
              if (bossHitFlash > 0.05 || secondFlash) ctx.filter = "brightness(3.4) saturate(0.18)";
              else if (bossHitFlash > 0) ctx.filter = "brightness(1.65)";
              ctx.translate(drawBx, Math.round(bossY));
              if (hurtP > 0 && bossAttackAnim <= 0) {
                ctx.rotate((bossFaceLeft ? 1 : -1) * hurtP * 0.26);
                ctx.scale(1 + hurtP * 0.1, 1 - hurtP * 0.1);
              }
              if (bossFaceLeft) ctx.scale(-1, 1);
              ctx.drawImage(bImg, -64, -124 + bob, 128, 128);
              ctx.restore();
            },
          });
        }
      }

      if (bladeId === "souls") {
        drawables.push({
          y: bonfireY,
          draw: () => {
            const cImg = getImg(Math.floor(elapsed * 6) % 2 === 0 ? "/assets/start/blades/souls-campfire-1.png" : "/assets/start/blades/souls-campfire-2.png");
            drawTileGlow(ctx, bonfireX, bonfireY - 8, 38 + Math.sin(elapsed * 9) * 3, "rgba(251, 146, 60, 0.36)");
            drawGroundedShadow(ctx, bonfireX, bonfireY, 10, 4);
            if (cImg) ctx.drawImage(cImg, Math.round(bonfireX - 16), Math.round(bonfireY - 29), 32, 32);
          },
        });

        if (bossRespawnTimer <= 0) {
          drawables.push({
            y: bossY,
            draw: () => {
              const isSlamming = bossAttackAnim > 0;
              const bImg = getImg(isSlamming ? "/assets/start/blades/souls-golem-punch.png" : "/assets/start/blades/souls-golem-idle.png");
              if (!bImg) return;
              const bossFaceLeft = px <= bossX;
              const hurtP = Math.min(1, bossHurtTimer / 0.62);
              const bob = bossHitFlash > 0 || hurtP > 0 ? 0 : Math.round(Math.sin(elapsed * 2.5) * 1.1);
              const lungeOff = bossAiState === "windup" ? (bossFaceLeft ? 4 : -4) : isSlamming ? (bossFaceLeft ? -14 : 14) : 0;
              const bShake = hurtP > 0 ? Math.round(Math.sin(elapsed * 125) * 4) : 0;
              const drawBx = Math.round(bossX + lungeOff + bossRecoilX + bShake);
              const secondFlash = hurtP > 0.25 && hurtP < 0.42;
              drawGroundedShadow(ctx, drawBx, bossY, 32, 8);
              if (hurtP > 0.18 && !isSlamming) {
                ctx.save();
                ctx.globalAlpha = hurtP * 0.48;
                ctx.filter = "sepia(1) saturate(7.5) hue-rotate(-38deg) brightness(1.12) contrast(1.15)";
                ctx.translate(drawBx + (bossFaceLeft ? 8 : -8), Math.round(bossY));
                ctx.rotate((bossFaceLeft ? 1 : -1) * hurtP * 0.26);
                if (bossFaceLeft) ctx.scale(-1, 1);
                ctx.drawImage(bImg, -64, -124, 128, 128);
                ctx.restore();
              }
              ctx.save();
              if (bossHitFlash > 0.05 || secondFlash) ctx.filter = "brightness(3.4) saturate(0.18)";
              else if (bossHitFlash > 0) ctx.filter = "brightness(1.65)";
              ctx.translate(drawBx, Math.round(bossY));
              if (hurtP > 0 && !isSlamming) {
                ctx.rotate((bossFaceLeft ? 1 : -1) * hurtP * 0.26);
                ctx.scale(1 + hurtP * 0.1, 1 - hurtP * 0.1);
              }
              if (bossFaceLeft) ctx.scale(-1, 1);
              ctx.drawImage(bImg, -64, -124 + bob, 128, 128);
              ctx.restore();
            },
          });
        }
      }

      if (bladeId === "monster") {
        // 1:1 24×32 오버월드 파트너 가시도마뱀 (22×20 — 트레이너와 자연스러운 1:1 스케일!)
        const partImg = getImg("/assets/start/blades/monster-partner.png");
        if (partImg) {
          drawables.push({
            y: partnerY,
            draw: () => {
              const partDir: Dir = !monCaught ? (monX >= partnerX ? 1 : 3) : pDir;
              const pFrame = isWalking ? WALK_SEQ[Math.floor(walkClock) % 4]! : (Math.floor(elapsed * 3.5) % 2 === 0 ? 1 : 0);
              drawGroundedShadow(ctx, partnerX, partnerY, 8, 4);
              ctx.drawImage(partImg, pFrame * 24, partDir * 32, 24, 32, Math.round(partnerX - 12), Math.round(partnerY - 29), 24, 32);
            },
          });
        }

        // 1:1 24×32 오버월드 야생 푸른 와이번 (24×25 — 4방향 날갯짓 애니메이션!)
        const mImg = getImg("/assets/start/blades/monster-emberkit.png");
        const absorbing = orb.active && orb.phase === "absorb";
        const insideBall = orb.active && (orb.phase === "drop" || orb.phase === "wobble");
        if (mImg && !insideBall) {
          const mx = (monCaught ? monBuddyX : monX) + monRecoilX;
          const my = monCaught ? monBuddyY : monY;
          const wingCol = WALK_SEQ[Math.floor(elapsed * 8.0) % 4]!;
          const mDir: Dir = monCaught ? pDir : (px <= monX ? 3 : 1);
          drawables.push({
            y: my,
            draw: () => {
              const hover = absorbing ? 0 : Math.round(Math.sin(elapsed * 5.2) * 2);
              drawGroundedShadow(ctx, mx, my, 8, 4);
              ctx.save();
              if (absorbing) {
                const ap = Math.min(1, orb.t / 0.34);
                const sc = Math.max(0.15, 1 - ap * 0.85);
                ctx.globalAlpha = 1 - ap * 0.7;
                ctx.filter = "brightness(3.5) saturate(0.2)";
                ctx.translate(Math.round(mx), Math.round(my - 12));
                ctx.scale(sc, sc);
                ctx.drawImage(mImg, wingCol * 24, mDir * 32, 24, 32, -12, -17, 24, 32);
              } else {
                if (monHitFlash > 0.11) ctx.filter = "brightness(4.0) saturate(0.15)";
                else if (monHitFlash > 0) ctx.filter = "brightness(2.2)";
                ctx.drawImage(mImg, wingCol * 24, mDir * 32, 24, 32, Math.round(mx - 12), Math.round(my - 29 - hover), 24, 32);
              }
              ctx.restore();
              if (!monCaught && !absorbing) {
                ctx.fillStyle = "rgba(8, 10, 16, 0.86)";
                ctx.fillRect(Math.round(mx - 13), Math.round(my - 32), 26, 4);
                ctx.fillStyle = monHp > 45 ? "#4ade80" : "#facc15";
                ctx.fillRect(Math.round(mx - 12), Math.round(my - 31), Math.round((monHp / 100) * 24), 2);
              }
            },
          });
        }
        if (orb.active) {
          drawables.push({
            y: orb.y + 8,
            draw: () => {
              if (orb.phase === "absorb") {
                const ap = Math.min(1, orb.t / 0.34);
                ctx.fillStyle = `rgba(254, 202, 202, ${(0.7 - ap * 0.6).toFixed(2)})`;
                ctx.beginPath();
                ctx.moveTo(orb.x, orb.y);
                ctx.lineTo(orb.x - 14 * (1 - ap), orb.ty);
                ctx.lineTo(orb.x + 14 * (1 - ap), orb.ty);
                ctx.closePath();
                ctx.fill();
              }
              const wob = orb.phase === "wobble" ? Math.round(Math.sin(orb.t * 21) * 2.5) : 0;
              const blink = orb.phase === "absorb" || (orb.phase === "wobble" && Math.sin(orb.t * 21) > 0.3);
              if (orb.phase === "drop" || orb.phase === "wobble") {
                drawGroundedShadow(ctx, orb.x + wob, orb.ty, 5, 3);
              }
              drawPixelBall(ctx, orb.x, orb.y - 4, blink, wob);
              if (orb.phase === "wobble" && orb.t > 0.72) {
                const sp = (orb.t - 0.72) / 0.2;
                drawPixelStar(ctx, orb.x - 11, orb.y - 16 - sp * 8, "#fde047");
                drawPixelStar(ctx, orb.x, orb.y - 20 - sp * 10, "#ffffff");
                drawPixelStar(ctx, orb.x + 11, orb.y - 16 - sp * 8, "#7dd3fc");
              }
            },
          });
        }
      }

      if (bladeId === "story") {
        drawables.push({
          y: npcY,
          draw: () => {
            drawCharFrame(ctx, 1, npcDir, 1, npcX, npcY);
            if (!dialogOpen) {
              const bob = Math.round(Math.sin(elapsed * 3.4) * 1.5);
              ctx.fillStyle = "rgba(10,12,20,0.88)";
              ctx.fillRect(Math.round(npcX - 7), Math.round(npcY - 40 + bob), 14, 9);
              ctx.fillStyle = "#f8fafc";
              ctx.fillRect(Math.round(npcX - 4), Math.round(npcY - 36 + bob), 2, 2);
              ctx.fillRect(Math.round(npcX - 1), Math.round(npcY - 36 + bob), 2, 2);
              ctx.fillRect(Math.round(npcX + 2), Math.round(npcY - 36 + bob), 2, 2);
            }
          },
        });
      }

      if (bladeId === "horror") {
        drawables.push({
          y: ghostY,
          draw: () => {
            const gImg = getImg(ghostLit ? "/assets/start/blades/horror-ghost-lunge.png" : "/assets/start/blades/horror-ghost-float.png");
            if (!gImg) return;
            const drift = Math.sin(elapsed * 3.2) * 2.5;
            drawGroundedShadow(ctx, ghostX, ghostY, 12, 4);
            ctx.save();
            ctx.globalAlpha = ghostLit ? (Math.sin(elapsed * 42) > 0 ? 0.94 : 0.48) : 0.82;
            ctx.drawImage(gImg, Math.round(ghostX - 32), Math.round(ghostY - 48 + drift), 64, 64);
            ctx.restore();
          },
        });
      }

      drawables.sort((a, b) => a.y - b.y);
      for (const item of drawables) item.draw();

      // 전경 패스: 보스보다 앞쪽에 34~38px 도트 성검/대검 휘두르기 렌더링!
      if (heroSwingTimer > 0) {
        const sp = 1 - heroSwingTimer / heroSwingDur;
        drawPixelWeaponSwing(
          ctx,
          px,
          py,
          heroSwingDir,
          sp,
          heroSwingCrit ? "crit" : bladeId === "souls" ? "greatsword" : "holy",
        );
      }

      // 진성 픽셀 투사체 그리기 (화염구 · 마법탄 · 다이아몬드 얼음 결정 · 파트너 불꽃탄)
      for (const pr of projectiles) {
        if (pr.kind === "fireball" || pr.kind === "ember") {
          drawPixelFireball(ctx, pr.x, pr.y, pr.vx, pr.vy, elapsed);
        } else if (pr.kind === "magic") {
          drawPixelMagicBolt(ctx, pr.x, pr.y, pr.vx, pr.vy, elapsed);
        } else {
          drawPixelFrostShard(ctx, pr.x, pr.y, elapsed);
        }
      }

      // 정본 핸드-픽셀 멀티프레임 VFX 스트립 렌더링 (성검 참격 · 데몬 X참격 · 썬더 · 빙결 · 화염 · 원령)
      for (let i = spriteFxList.length - 1; i >= 0; i -= 1) {
        const fx = spriteFxList[i]!;
        if (fx.delay > 0) {
          fx.delay -= rawDt;
          continue;
        }
        fx.life += rawDt;
        if (fx.life >= fx.maxLife) { spriteFxList.splice(i, 1); continue; }
        const startP = fx.startProg ?? 0;
        const prog = Math.min(0.99, startP + (fx.life / fx.maxLife) * (1 - startP));
        drawFxStrip(ctx, fx.key, fx.x, fx.y, prog, Boolean(fx.flipX), fx.alpha ?? 1);
      }

      // 필살기 작렬 순간 화염 섬광 플래시
      if (screenFlash > 0) {
        ctx.fillStyle = `rgba(255, 224, 150, ${(screenFlash * 1.65).toFixed(2)})`;
        ctx.fillRect(-10, -10, GAME_W + 20, GAME_H + 20);
      }

      // 16비트 픽셀 초승달 검기
      for (let i = slashes.length - 1; i >= 0; i -= 1) {
        const s = slashes[i]!;
        s.life += rawDt;
        if (s.life >= s.maxLife) { slashes.splice(i, 1); continue; }
        drawPixelSlash(ctx, s.x, s.y, s.angle, s.life / s.maxLife, s.color, s.radius, Boolean(s.heavy));
      }

      // 16비트 타격 임팩트 섬광 + 충격 링 (히트스톱 동안에도 생생하게 폭발!)
      for (let i = hitFlashes.length - 1; i >= 0; i -= 1) {
        const hf = hitFlashes[i]!;
        hf.life += rawDt;
        if (hf.life >= hf.maxLife) { hitFlashes.splice(i, 1); continue; }
        drawPixelHitFlash(ctx, hf.x, hf.y, hf.life / hf.maxLife, hf.color, hf.heavy);
      }

      for (let i = sparks.length - 1; i >= 0; i -= 1) {
        const sp = sparks[i]!;
        sp.life += dt;
        if (sp.life >= sp.maxLife) { sparks.splice(i, 1); continue; }
        sp.x += sp.vx * dt;
        sp.y += sp.vy * dt;
        sp.vy += 90 * dt;
        ctx.save();
        ctx.globalAlpha = 1 - sp.life / sp.maxLife;
        ctx.fillStyle = sp.color;
        ctx.fillRect(Math.round(sp.x), Math.round(sp.y), sp.size, sp.size);
        ctx.restore();
      }

      for (let i = 0; i < particles.length; i += 1) {
        const p = particles[i]!;
        p.phase += dt * 2.4;
        if (fxKind === "embers") {
          p.x += (p.vx + Math.sin(p.phase) * 6) * dt;
          p.y += p.vy * dt;
          if (p.y < -6) particles[i] = makeParticle(fxKind, false);
          ctx.fillStyle = `hsla(${p.hue}, 100%, 66%, ${(p.alpha * (0.65 + 0.35 * Math.sin(p.phase * 2))).toFixed(2)})`;
          ctx.fillRect(Math.round(p.x), Math.round(p.y), p.size, p.size);
        } else if (fxKind === "rain") {
          p.x += p.vx * dt;
          p.y += p.vy * dt;
          if (p.y > GAME_H + 8 || p.x < -20) particles[i] = makeParticle(fxKind, false);
          ctx.strokeStyle = `rgba(200, 226, 255, ${p.alpha.toFixed(2)})`;
          ctx.lineWidth = 1;
          ctx.beginPath();
          ctx.moveTo(Math.round(p.x), Math.round(p.y));
          ctx.lineTo(Math.round(p.x - 3), Math.round(p.y + p.size));
          ctx.stroke();
        } else if (fxKind === "snow") {
          p.x += (p.vx + Math.sin(p.phase) * 6) * dt;
          p.y += p.vy * dt;
          if (p.y > GAME_H + 4) particles[i] = makeParticle(fxKind, false);
          ctx.fillStyle = `rgba(232, 246, 255, ${p.alpha.toFixed(2)})`;
          ctx.fillRect(Math.round(p.x), Math.round(p.y), p.size, p.size);
        } else if (fxKind === "wisps") {
          p.x += (p.vx + Math.sin(p.phase * 0.7) * 5) * dt;
          p.y += (p.vy + Math.cos(p.phase * 0.9) * 5) * dt;
          if (p.x < 10 || p.x > GAME_W - 10) p.vx *= -1;
          if (p.y < 20 || p.y > GAME_H - 40) p.vy *= -1;
          ctx.fillStyle = `hsla(${p.hue}, 100%, 78%, ${(p.alpha * (0.6 + 0.4 * Math.sin(p.phase))).toFixed(2)})`;
          ctx.fillRect(Math.round(p.x), Math.round(p.y), 2, 2);
        } else if (fxKind === "petals") {
          p.x += (p.vx + Math.sin(p.phase) * 6) * dt;
          p.y += p.vy * dt;
          if (p.y > GAME_H + 6 || p.x < -10) particles[i] = makeParticle(fxKind, false);
          ctx.fillStyle = `hsla(${p.hue}, 96%, 80%, ${p.alpha.toFixed(2)})`;
          ctx.fillRect(Math.round(p.x), Math.round(p.y), 2, 1);
        }
      }

      ctx.restore();

      if (hurtVignette > 0) {
        drawHurtVignette(ctx, GAME_W, GAME_H, hurtVignette);
      }

      // 호러 진성 암전 손전등 마스크 + 어둠 속 원령 눈빛
      if (fxKind === "flashlight" && maskCtx && maskCanvas) {
        maskCtx.clearRect(0, 0, GAME_W, GAME_H);
        maskCtx.globalCompositeOperation = "source-over";
        maskCtx.fillStyle = flareTimer > 0 ? "rgba(3, 5, 11, 0.35)" : "rgba(3, 5, 11, 0.84)";
        maskCtx.fillRect(0, 0, GAME_W, GAME_H);

        maskCtx.globalCompositeOperation = "destination-out";
        const lx = px;
        const ly = py - 12;
        const ang = Math.atan2(mouseGy - ly, mouseGx - lx);
        const coneR = flareTimer > 0 ? 220 : 170;

        const halo = maskCtx.createRadialGradient(lx, ly, 4, lx, ly, 42);
        halo.addColorStop(0, "rgba(0,0,0,0.95)");
        halo.addColorStop(1, "rgba(0,0,0,0)");
        maskCtx.fillStyle = halo;
        maskCtx.beginPath();
        maskCtx.arc(lx, ly, 42, 0, Math.PI * 2);
        maskCtx.fill();

        const cone = maskCtx.createRadialGradient(lx, ly, 6, lx, ly, coneR);
        cone.addColorStop(0, "rgba(0,0,0,0.96)");
        cone.addColorStop(0.7, "rgba(0,0,0,0.72)");
        cone.addColorStop(1, "rgba(0,0,0,0)");
        maskCtx.fillStyle = cone;
        maskCtx.beginPath();
        maskCtx.moveTo(lx, ly);
        maskCtx.arc(lx, ly, coneR, ang - 0.34, ang + 0.34);
        maskCtx.closePath();
        maskCtx.fill();

        ctx.drawImage(maskCanvas, 0, 0);

        if (bladeId === "horror" && !ghostLit && flareTimer <= 0) {
          ctx.fillStyle = "rgba(248, 113, 113, 0.85)";
          ctx.fillRect(Math.round(ghostX - 4), Math.round(ghostY - 22), 2, 2);
          ctx.fillRect(Math.round(ghostX + 1), Math.round(ghostY - 22), 2, 2);
        }
      }
    }

    rafId = window.requestAnimationFrame(step);
  }

  function onKeyDown(event: KeyboardEvent): void {
    if (!active) return;
    const tag = (event.target as HTMLElement | null)?.tagName;
    if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
    if (["KeyW", "KeyA", "KeyS", "KeyD", "ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight"].includes(event.code)) {
      keys.add(event.code);
      if (event.code.startsWith("Arrow")) event.preventDefault();
    } else if (event.code === "Space" || event.code === "KeyZ") {
      event.preventDefault();
      triggerGenreAction();
    } else if (event.code === "ShiftLeft" || event.code === "ShiftRight") {
      triggerDash();
    }
  }
  function onKeyUp(event: KeyboardEvent): void {
    keys.delete(event.code);
  }

  function setActive(next: boolean): void {
    if (active === next) return;
    active = next;
    actorLayer.classList.toggle("is-visible", next);
    if (next) {
      lastTs = 0;
      keys.clear();
      syncBossHud();
      syncCtrlHint();
      window.addEventListener("keydown", onKeyDown);
      window.addEventListener("keyup", onKeyUp);
      rafId = window.requestAnimationFrame(step);
    } else {
      keys.clear();
      dialogOpen = false;
      dialogBox.classList.remove("is-visible");
      bossHud.classList.remove("is-visible");
      window.removeEventListener("keydown", onKeyDown);
      window.removeEventListener("keyup", onKeyUp);
      window.cancelAnimationFrame(rafId);
      rafId = 0;
      currentStageUrl = undefined;
      prevStageUrl = undefined;
    }
  }

  function setScene(opts: {
    bladeId: FirstRunBladeId;
    tone: string;
    heroSprite: string;
    heroPhoto: string | null;
    stageImage: string | undefined;
    placeLabel: string;
    eventLabel: string;
    reaction?: "open" | "stage" | "shuffle" | "wild" | "photo";
  }): void {
    actorLayer.style.setProperty("--fr-blade-tone", opts.tone);
    placeLabel = opts.placeLabel;
    eventLabel = opts.eventLabel;

    const needsFullReset = opts.bladeId !== bladeId || opts.reaction === "open";
    if (needsFullReset) {
      resetWorldForBlade(opts.bladeId, opts.stageImage);
    }

    const nextPhotoKey = opts.heroPhoto ? `${opts.bladeId}:${opts.heroPhoto.slice(0, 64)}` : "";
    if (nextPhotoKey !== customPhotoKey) {
      customPhotoKey = nextPhotoKey;
      walkReskinSeq += 1;
      const seq = walkReskinSeq;
      if (!opts.heroPhoto) {
        customWalkSheet = null;
      } else {
        void synthesizeWalkSheet(opts.heroPhoto, CHARSET_URL, BLADE_HERO_SLOT[opts.bladeId]).then((sheet) => {
          if (seq === walkReskinSeq && customPhotoKey === nextPhotoKey) {
            customWalkSheet = sheet;
          }
        });
      }
    }

    if (opts.stageImage && opts.stageImage !== currentStageUrl) {
      prevStageUrl = currentStageUrl;
      currentStageUrl = opts.stageImage;
      stageFade = prevStageUrl ? 0 : 1;
      getImg(opts.stageImage);
      if (!needsFullReset) {
        applyWalkMapForScene(opts.stageImage, opts.bladeId, true);
      }

      const incoming = activeImgSlot === "a" ? imgLayerB : imgLayerA;
      const outgoing = activeImgSlot === "a" ? imgLayerA : imgLayerB;
      incoming.style.backgroundImage = `url("${opts.stageImage}")`;
      incoming.classList.add("is-front");
      outgoing.classList.remove("is-front");
      activeImgSlot = activeImgSlot === "a" ? "b" : "a";
    }

    const nextFx = inferStageFx(opts.bladeId, opts.stageImage);
    if (nextFx !== fxKind || particles.length === 0) {
      fxKind = nextFx;
      seedParticles(fxKind);
    }

    if (opts.reaction === "photo") {
      spawnSparks(px, py - 12, 16, ["#ffffff", "#fde047", "#93c5fd"], 74);
      spawnPopup(px, py - 34, "✦ 내 사진 반영!", "loot");
    }
  }

  function destroy(): void {
    setActive(false);
    window.clearTimeout(toastTimer);
  }

  return {
    fxCanvas,
    actorLayer,
    setActive,
    setScene,
    handleStageClick,
    handlePointerMove,
    destroy,
  };
}
