// editor/panels/databaseBattleVisualCards.ts
// 자료집 › 전투 화면 탭의 2축 대개념(무대 전환 vs 맵 현장 × 4대 방식)을
// 실제 번들 도트 캐릭터·4방향 필드 보행 칩셋·무대 배틀러가 그려진 이미지 리치 캔버스 썸네일로 시각화한다.

import { resolveAssetResourceUrl } from "@/assets/generatedAssetResourceResolver";
import { extractKeyedCharsetCell } from "@/editor/panels/databaseEnemyFieldChipPreview";
import { sectionCard } from "@/editor/panels/databaseWorkspace";
import { DEFAULT_SWING_COOLDOWN_MS, resolveActionCombatConfig } from "@/project/actionCombat";
import type { BattleMethod, BattleStageKind } from "@/project/battleMethod";
import { store } from "@/project/store";
import type { Project } from "@/project/types";
import { el } from "@/util/dom";

const HERO_SHEET_URL = "/assets/generated/charsets/FantasyPeople1.png";
const MONSTER_CHIP_URL = "/assets/easyrpg/charset/Monster1.png";
const UNDEAD_CHIP_URL = "/assets/generated/charsets/Undead2.png";
const BOSS_CHIP_URL = "/assets/generated/boss-charsets/UndeadBoss1.png";

const imageCache = new Map<string, Promise<HTMLImageElement | null>>();

function loadCachedImage(url: string | null | undefined): Promise<HTMLImageElement | null> {
  if (!url || typeof Image === "undefined") return Promise.resolve(null);
  const hit = imageCache.get(url);
  if (hit) return hit;
  const pending = new Promise<HTMLImageElement | null>((resolve) => {
    const img = new Image();
    img.onload = () => resolve(img);
    img.onerror = () => resolve(null);
    img.src = url;
  });
  imageCache.set(url, pending);
  return pending;
}

function drawCharsetSprite(
  ctx: CanvasRenderingContext2D,
  img: HTMLImageElement | null,
  charIdx: number,
  dirRow: 0 | 1 | 2 | 3,
  cx: number,
  cy: number,
  cellW = 24,
  cellH = 32,
  scale = 1,
): void {
  if (!img) return;
  const blockCol = (charIdx % 4) * 3;
  const blockRow = Math.floor(charIdx / 4) * 4;
  const sx = (blockCol + 1) * cellW;
  const sy = (blockRow + dirRow) * cellH;
  if (sx + cellW > img.naturalWidth || sy + cellH > img.naturalHeight) return;
  const dw = Math.round(cellW * scale);
  const dh = Math.round(cellH * scale);
  ctx.beginPath();
  ctx.ellipse(cx, cy + Math.round(dh * 0.42), Math.max(6, dw * 0.34), 3.5, 0, 0, Math.PI * 2);
  ctx.fillStyle = "rgba(0,0,0,0.36)";
  ctx.fill();
  const cell = extractKeyedCharsetCell(img, sx, sy, cellW, cellH);
  ctx.imageSmoothingEnabled = false;
  ctx.drawImage(cell, 0, 0, cellW, cellH, Math.round(cx - dw / 2), Math.round(cy - dh / 2), dw, dh);
}

function drawStageBackdrop(ctx: CanvasRenderingContext2D, w: number, h: number): void {
  const sky = ctx.createLinearGradient(0, 0, 0, h * 0.56);
  sky.addColorStop(0, "#1e3a5f");
  sky.addColorStop(1, "#3b82f6");
  ctx.fillStyle = sky;
  ctx.fillRect(0, 0, w, h * 0.56);

  // 원경 숲 실루엣
  ctx.fillStyle = "#14532d";
  for (let x = 0; x < w; x += 22) {
    ctx.beginPath();
    ctx.arc(x + 11, h * 0.54, 15, Math.PI, 0);
    ctx.fill();
  }
  const ground = ctx.createLinearGradient(0, h * 0.52, 0, h);
  ground.addColorStop(0, "#2f6f3e");
  ground.addColorStop(1, "#1e4628");
  ctx.fillStyle = ground;
  ctx.fillRect(0, h * 0.52, w, h * 0.48);
}

function drawFieldTileGrid(ctx: CanvasRenderingContext2D, w: number, h: number, tile = 16, withWater = true): void {
  const cols = Math.ceil(w / tile);
  const rows = Math.ceil(h / tile);
  // 유적 석조 타일 바닥 + 상단 3/4 석벽 띠(체커 자리표시 대신 실제 유적 석판 질감)
  for (let y = 0; y < rows; y += 1) {
    for (let x = 0; x < cols; x += 1) {
      const px = x * tile;
      const py = y * tile;
      if (y === 0) {
        ctx.fillStyle = "#1e293b";
        ctx.fillRect(px, py, tile, tile);
        ctx.fillStyle = "#475569";
        ctx.fillRect(px + 1, py + tile - 4, tile - 2, 3);
        continue;
      }
      const hash = ((x * 73 + y * 37) % 5);
      ctx.fillStyle = hash === 0 ? "#334155" : hash === 1 ? "#3b485c" : "#2d3a4b";
      ctx.fillRect(px, py, tile, tile);
      // 석판 줄눈 & 하이라이트
      ctx.fillStyle = "rgba(255,255,255,0.06)";
      ctx.fillRect(px + 1, py + 1, tile - 3, 1);
      ctx.fillStyle = "rgba(15,23,42,0.45)";
      ctx.fillRect(px, py + tile - 1, tile, 1);
      const seamX = y % 2 === 0 ? px : px + Math.floor(tile / 2);
      ctx.fillRect(seamX, py, 1, tile);
    }
  }
  if (withWater) {
    const wx0 = Math.floor(cols * 0.64);
    for (let y = 1; y < Math.min(rows - 1, 4); y += 1) {
      for (let x = wx0; x < Math.min(cols - 1, wx0 + 3); x += 1) {
        ctx.fillStyle = "#1d4ed8";
        ctx.fillRect(x * tile + 1, y * tile + 1, tile - 2, tile - 2);
      }
    }
  }
}

function drawHudWindow(ctx: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, accent = "#93c5fd"): void {
  ctx.fillStyle = "rgba(15, 23, 42, 0.88)";
  ctx.fillRect(x, y, w, h);
  ctx.strokeStyle = accent;
  ctx.lineWidth = 1.4;
  ctx.strokeRect(x + 0.5, y + 0.5, w - 1, h - 1);
}

/** 상단 0번 카드용 「무대 전환 vs 맵 현장」 비교 썸네일 캔버스. */
export function renderBattleStageVisualThumb(kind: BattleStageKind, project: Project): HTMLCanvasElement {
  const w = 260;
  const h = 92;
  const canvas = el("canvas", {
    attrs: { width: String(w), height: String(h), "aria-hidden": "true" },
  }) as HTMLCanvasElement;
  canvas.style.width = "100%";
  canvas.style.height = "auto";
  canvas.style.aspectRatio = `${w} / ${h}`;
  canvas.style.display = "block";
  canvas.style.borderRadius = "6px";
  canvas.style.border = "1px solid rgba(148, 163, 184, 0.28)";
  canvas.style.imageRendering = "pixelated";

  const ctx = canvas.getContext("2d");
  if (!ctx) return canvas;

  if (kind === "stage") {
    drawStageBackdrop(ctx, w, h);
    drawHudWindow(ctx, 8, h - 26, w - 16, 20, "#93c5fd");
    ctx.fillStyle = "#e2e8f0";
    ctx.font = "bold 9px sans-serif";
    ctx.fillText("▶ 공격   기술   아이템", 16, h - 13);
    ctx.fillStyle = "#86efac";
    ctx.fillText("HP 420 / 420", w - 82, h - 13);

    const dragonUrl = resolveAssetResourceUrl("generated-enemy-dragon-red", { project })
      ?? resolveAssetResourceUrl(project.database.enemies[0]?.monsterResourceId, { project });
    void Promise.all([loadCachedImage(HERO_SHEET_URL), loadCachedImage(dragonUrl)]).then(([heroImg, monImg]) => {
      drawStageBackdrop(ctx, w, h);
      if (monImg) {
        const cell = extractKeyedCharsetCell(monImg, 0, 0, monImg.naturalWidth, monImg.naturalHeight);
        const s = Math.min(54 / Math.max(1, monImg.naturalWidth), 54 / Math.max(1, monImg.naturalHeight));
        const dw = Math.round(monImg.naturalWidth * s);
        const dh = Math.round(monImg.naturalHeight * s);
        ctx.imageSmoothingEnabled = false;
        ctx.drawImage(cell, 0, 0, monImg.naturalWidth, monImg.naturalHeight, 34, Math.round(36 - dh / 2), dw, dh);
      }
      drawCharsetSprite(ctx, heroImg, 0, 3, 186, 28, 24, 32, 0.95);
      drawCharsetSprite(ctx, heroImg, 1, 3, 206, 40, 24, 32, 0.95);
      drawCharsetSprite(ctx, heroImg, 2, 3, 224, 52, 24, 32, 0.95);
      drawHudWindow(ctx, 8, h - 25, w - 16, 19, "#93c5fd");
      ctx.fillStyle = "#e2e8f0";
      ctx.font = "bold 9px sans-serif";
      ctx.fillText("▶ 공격   기술   방어", 16, h - 12);
      ctx.fillStyle = "#86efac";
      ctx.fillText("전용 전투 무대 전환", w - 98, h - 12);
    });
    return canvas;
  }

  // kind === "field"
  drawFieldTileGrid(ctx, w, h, 16, true);
  void Promise.all([
    loadCachedImage(HERO_SHEET_URL),
    loadCachedImage(BOSS_CHIP_URL),
    loadCachedImage(MONSTER_CHIP_URL),
    loadCachedImage(UNDEAD_CHIP_URL),
  ]).then(([heroImg, bossImg, monImg, undeadImg]) => {
    drawFieldTileGrid(ctx, w, h, 16, true);
    // 엄폐 돌기둥
    ctx.fillStyle = "#64748b";
    ctx.fillRect(7 * 16 + 2, 3 * 16 + 2, 12, 12);
    ctx.strokeStyle = "#e2e8f0";
    ctx.strokeRect(7 * 16 + 2, 3 * 16 + 2, 12, 12);

    // 아군 보행칩 & 적 4방향 보행칩 공용 표시
    drawCharsetSprite(ctx, heroImg, 0, 1, 56, 52, 24, 32, 1);
    drawCharsetSprite(ctx, heroImg, 1, 1, 34, 32, 24, 32, 1);
    drawCharsetSprite(ctx, monImg, 0, 3, 148, 30, 24, 32, 1);
    drawCharsetSprite(ctx, undeadImg, 3, 3, 152, 66, 24, 32, 1);
    drawCharsetSprite(ctx, bossImg, 0, 3, 212, 48, 48, 48, 0.95);

    drawHudWindow(ctx, 6, 5, 118, 16, "#34d399");
    ctx.fillStyle = "#bbf7d0";
    ctx.font = "bold 8.5px sans-serif";
    ctx.fillText("맵 현장 무전환 · 4방향 보행칩 공용", 11, 16);
  });
  return canvas;
}

/** 1번 카드용 4대 세부 전투 방식(측면 파티 / 몬스터 대치 / 현장 커맨드 / 실시간 액션) 시각 썸네일. */
export function renderBattleMethodVisualThumb(method: BattleMethod, project: Project): HTMLCanvasElement {
  const w = 236;
  const h = 86;
  const canvas = el("canvas", {
    attrs: { width: String(w), height: String(h), "aria-hidden": "true" },
  }) as HTMLCanvasElement;
  canvas.style.width = "100%";
  canvas.style.height = "auto";
  canvas.style.aspectRatio = `${w} / ${h}`;
  canvas.style.display = "block";
  canvas.style.borderRadius = "5px";
  canvas.style.border = "1px solid rgba(148, 163, 184, 0.25)";
  canvas.style.marginBottom = "6px";
  canvas.style.imageRendering = "pixelated";

  const ctx = canvas.getContext("2d");
  if (!ctx) return canvas;

  if (method === "side") {
    drawStageBackdrop(ctx, w, h);
    const dragonUrl = resolveAssetResourceUrl("generated-enemy-dragon-red", { project });
    void Promise.all([loadCachedImage(HERO_SHEET_URL), loadCachedImage(dragonUrl)]).then(([heroImg, monImg]) => {
      drawStageBackdrop(ctx, w, h);
      if (monImg) {
        const cell = extractKeyedCharsetCell(monImg, 0, 0, monImg.naturalWidth, monImg.naturalHeight);
        const s = Math.min(50 / Math.max(1, monImg.naturalWidth), 50 / Math.max(1, monImg.naturalHeight));
        ctx.imageSmoothingEnabled = false;
        ctx.drawImage(cell, 0, 0, monImg.naturalWidth, monImg.naturalHeight, 24, 14, Math.round(monImg.naturalWidth * s), Math.round(monImg.naturalHeight * s));
      }
      // 도트 검기 이펙트 호
      ctx.strokeStyle = "#fde047";
      ctx.lineWidth = 2.5;
      ctx.beginPath();
      ctx.arc(62, 36, 18, -0.7, 1.1);
      ctx.stroke();

      drawCharsetSprite(ctx, heroImg, 0, 3, 166, 26, 24, 32, 0.9);
      drawCharsetSprite(ctx, heroImg, 1, 3, 186, 38, 24, 32, 0.9);
      drawCharsetSprite(ctx, heroImg, 2, 3, 204, 50, 24, 32, 0.9);
      drawHudWindow(ctx, 6, h - 22, w - 12, 17, "#60a5fa");
      ctx.fillStyle = "#f8fafc";
      ctx.font = "bold 8.5px sans-serif";
      ctx.fillText("▶ 공격 · 도트 연출 · 좌우 파티 대열", 12, h - 10);
    });
    return canvas;
  }

  if (method === "monster") {
    ctx.fillStyle = "#ecfdf5";
    ctx.fillRect(0, 0, w, h);
    // 대치 발판 2개
    ctx.fillStyle = "#86efac";
    ctx.beginPath(); ctx.ellipse(172, 38, 36, 11, 0, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.ellipse(64, 68, 40, 12, 0, 0, Math.PI * 2); ctx.fill();

    const foeUrl = resolveAssetResourceUrl("generated-enemy-dragon-blue", { project });
    const allyUrl = resolveAssetResourceUrl("generated-enemy-wolf-grey", { project });
    void Promise.all([loadCachedImage(foeUrl), loadCachedImage(allyUrl)]).then(([foeImg, allyImg]) => {
      if (foeImg) {
        const cell = extractKeyedCharsetCell(foeImg, 0, 0, foeImg.naturalWidth, foeImg.naturalHeight);
        ctx.imageSmoothingEnabled = false;
        ctx.drawImage(cell, 0, 0, foeImg.naturalWidth, foeImg.naturalHeight, 152, 6, 40, 36);
      }
      if (allyImg) {
        const cell = extractKeyedCharsetCell(allyImg, 0, 0, allyImg.naturalWidth, allyImg.naturalHeight);
        ctx.imageSmoothingEnabled = false;
        ctx.drawImage(cell, 0, 0, allyImg.naturalWidth, allyImg.naturalHeight, 44, 34, 42, 38);
      }
      // 상성 HP 카드 + 포획 구체
      drawHudWindow(ctx, 8, 7, 94, 20, "#10b981");
      ctx.fillStyle = "#ecfdf5";
      ctx.font = "bold 8px sans-serif";
      ctx.fillText("야생 청룡 Lv18", 13, 19);
      ctx.beginPath();
      ctx.arc(118, 52, 6, 0, Math.PI * 2);
      ctx.fillStyle = "#ef4444";
      ctx.fill();
      ctx.strokeStyle = "#0f172a";
      ctx.lineWidth = 1.4;
      ctx.stroke();
      drawHudWindow(ctx, 118, h - 22, 110, 17, "#10b981");
      ctx.fillStyle = "#ecfdf5";
      ctx.fillText("▶ 기술(PP) · 포획 · 교체", 123, h - 10);
    });
    return canvas;
  }

  if (method === "fieldCommand") {
    drawFieldTileGrid(ctx, w, h, 16, true);
    void Promise.all([
      loadCachedImage(HERO_SHEET_URL),
      loadCachedImage(BOSS_CHIP_URL),
      loadCachedImage(MONSTER_CHIP_URL),
    ]).then(([heroImg, bossImg, monImg]) => {
      drawFieldTileGrid(ctx, w, h, 16, true);
      // 이동 반경 원
      ctx.save();
      ctx.beginPath();
      ctx.arc(62, 52, 28, 0, Math.PI * 2);
      ctx.fillStyle = "rgba(56, 189, 248, 0.17)";
      ctx.fill();
      ctx.setLineDash([3, 3]);
      ctx.strokeStyle = "#38bdf8";
      ctx.lineWidth = 1.4;
      ctx.stroke();
      ctx.restore();

      // 3인 삼각 합체기 결계
      ctx.save();
      ctx.beginPath();
      ctx.moveTo(62, 52);
      ctx.lineTo(44, 24);
      ctx.lineTo(96, 68);
      ctx.closePath();
      ctx.fillStyle = "rgba(250, 204, 21, 0.2)";
      ctx.fill();
      ctx.strokeStyle = "#facc15";
      ctx.lineWidth = 1.5;
      ctx.stroke();
      ctx.restore();

      // 직선 관통 조준선
      ctx.strokeStyle = "rgba(248, 113, 113, 0.85)";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(62, 52);
      ctx.lineTo(192, 44);
      ctx.stroke();

      drawCharsetSprite(ctx, heroImg, 0, 1, 62, 50, 24, 32, 0.95);
      drawCharsetSprite(ctx, heroImg, 1, 1, 44, 24, 24, 32, 0.9);
      drawCharsetSprite(ctx, heroImg, 2, 1, 96, 66, 24, 32, 0.9);
      drawCharsetSprite(ctx, monImg, 0, 3, 146, 32, 24, 32, 0.95);
      drawCharsetSprite(ctx, bossImg, 0, 3, 190, 46, 48, 48, 0.9);

      drawHudWindow(ctx, 6, h - 20, 118, 15, "#38bdf8");
      ctx.fillStyle = "#e0f2fe";
      ctx.font = "bold 8px sans-serif";
      ctx.fillText("ATB · 공간 도형 · 2/3인 합체기", 11, h - 9);
    });
    return canvas;
  }

  // method === "action" (현장 실시간 액션 — 동일한 4방향 보행칩 + 스윙 호·화살·구르기·하트 HUD!)
  drawFieldTileGrid(ctx, w, h, 16, false);
  void Promise.all([
    loadCachedImage(HERO_SHEET_URL),
    loadCachedImage(MONSTER_CHIP_URL),
    loadCachedImage(UNDEAD_CHIP_URL),
    loadCachedImage(BOSS_CHIP_URL),
  ]).then(([heroImg, monImg, undeadImg, bossImg]) => {
    drawFieldTileGrid(ctx, w, h, 16, false);
    // 적 추격 시야 원
    ctx.save();
    ctx.beginPath();
    ctx.arc(178, 46, 32, 0, Math.PI * 2);
    ctx.strokeStyle = "rgba(251, 146, 60, 0.55)";
    ctx.setLineDash([3, 3]);
    ctx.lineWidth = 1.2;
    ctx.stroke();
    ctx.restore();

    // 구르기 잔상
    ctx.fillStyle = "rgba(56, 189, 248, 0.28)";
    ctx.beginPath(); ctx.arc(42, 54, 7, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(58, 52, 8, 0, Math.PI * 2); ctx.fill();

    // 실시간 초승달 검격 스윙 호!
    ctx.save();
    ctx.strokeStyle = "#f8fafc";
    ctx.lineWidth = 3.2;
    ctx.beginPath();
    ctx.arc(82, 48, 22, -0.85, 0.85);
    ctx.stroke();
    ctx.strokeStyle = "#38bdf8";
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    ctx.arc(85, 48, 25, -0.75, 0.75);
    ctx.stroke();
    ctx.restore();

    // 날아가는 화살 투사체
    ctx.strokeStyle = "#fde047";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(156, 66);
    ctx.lineTo(118, 58);
    ctx.stroke();

    drawCharsetSprite(ctx, heroImg, 0, 1, 78, 48, 24, 32, 0.95);
    drawCharsetSprite(ctx, monImg, 0, 3, 114, 38, 24, 32, 0.95);
    drawCharsetSprite(ctx, undeadImg, 1, 3, 166, 66, 24, 32, 0.95);
    drawCharsetSprite(ctx, bossImg, 1, 3, 192, 38, 48, 48, 0.9);

    // 좌상단 실시간 액션 하트·스태미나 HUD
    drawHudWindow(ctx, 6, 5, 86, 16, "#f87171");
    ctx.fillStyle = "#fca5a5";
    ctx.font = "bold 8.5px sans-serif";
    ctx.fillText("♥ ♥ ♥ ♥  ⚡ 스윙·회피", 10, 16);
  });
  return canvas;
}

/** 우측 Aside 용 「실시간 액션(2D 액션 RPG)」 라이브 교전 미리보기 카드. */
export function renderActionBattleArenaPreview(project: Project): HTMLElement {
  const cfg = resolveActionCombatConfig(project);
  const w = 320;
  const h = 220;
  const canvas = el("canvas", {
    dataset: { testid: "db-action-combat-arena-preview" },
    attrs: { width: String(w), height: String(h), "aria-label": "실시간 액션 전장 미리보기" },
  }) as HTMLCanvasElement;
  canvas.style.width = "100%";
  canvas.style.height = "auto";
  canvas.style.display = "block";
  canvas.style.borderRadius = "6px";
  canvas.style.imageRendering = "pixelated";

  const ctx = canvas.getContext("2d");
  if (ctx) {
    drawFieldTileGrid(ctx, w, h, 20, false);
    void Promise.all([
      loadCachedImage(HERO_SHEET_URL),
      loadCachedImage(MONSTER_CHIP_URL),
      loadCachedImage(UNDEAD_CHIP_URL),
      loadCachedImage(BOSS_CHIP_URL),
    ]).then(([heroImg, monImg, undeadImg, bossImg]) => {
      drawFieldTileGrid(ctx, w, h, 20, false);

      // 어그로 시야 원
      ctx.save();
      ctx.beginPath();
      ctx.arc(236, 108, 64, 0, Math.PI * 2);
      ctx.fillStyle = "rgba(251, 146, 60, 0.09)";
      ctx.fill();
      ctx.setLineDash([4, 4]);
      ctx.strokeStyle = "rgba(251, 146, 60, 0.65)";
      ctx.lineWidth = 1.4;
      ctx.stroke();
      ctx.restore();

      // 근접 스윙 판정 부채꼴
      ctx.save();
      ctx.beginPath();
      ctx.moveTo(104, 112);
      ctx.arc(104, 112, 36, -0.75, 0.75);
      ctx.closePath();
      ctx.fillStyle = "rgba(56, 189, 248, 0.24)";
      ctx.fill();
      ctx.strokeStyle = "#f8fafc";
      ctx.lineWidth = 2.5;
      ctx.beginPath();
      ctx.arc(104, 112, 36, -0.75, 0.75);
      ctx.stroke();
      ctx.restore();

      // 적 투사체 궤적
      ctx.strokeStyle = "#fde047";
      ctx.lineWidth = 2.2;
      ctx.beginPath();
      ctx.moveTo(212, 154);
      ctx.lineTo(144, 128);
      ctx.stroke();

      drawCharsetSprite(ctx, heroImg, 0, 1, 100, 110, 24, 32, 1.25);
      if (project.system.actionCombat?.allies) {
        drawCharsetSprite(ctx, heroImg, 1, 1, 66, 138, 24, 32, 1.15);
      }
      drawCharsetSprite(ctx, monImg, 0, 3, 148, 96, 24, 32, 1.25);
      drawCharsetSprite(ctx, undeadImg, 1, 3, 218, 154, 24, 32, 1.25);
      drawCharsetSprite(ctx, bossImg, 1, 3, 250, 92, 48, 48, 1.2);

      drawHudWindow(ctx, 10, 10, 152, 24, "#f87171");
      ctx.fillStyle = "#ff5c77";
      ctx.font = "bold 12px sans-serif";
      ctx.fillText("♥ ♥ ♥ ♥ ♥", 16, 26);
      ctx.fillStyle = "#f8fafc";
      ctx.font = "bold 10px sans-serif";
      ctx.fillText("회피 · 가드", 96, 26);
    });
  }

  const summary = [
    `스윙 ${cfg?.swingCooldownMs ?? DEFAULT_SWING_COOLDOWN_MS}ms`,
    `역경직 ${cfg?.hitstopMs ?? 70}ms`,
    `패링창 ${cfg?.parryWindowMs ?? 145}ms`,
    project.system.actionCombat?.fourWayMovement ? "4방향 이동" : "8방향 이동",
    project.system.actionCombat?.allies ? "동료 AI 동행" : "단독 조작",
  ].join(" · ");

  const testBtn = el("button", {
    class: "db-ws-btn db-ws-btn-primary",
    text: "실시간 액션 테스트 (F8 손맛 튜너)",
    attrs: { type: "button" },
    dataset: { testid: "db-action-combat-battle-test" },
    on: {
      click: () => {
        void import("@/editor/panels/testPlayModal").then(({ openTestPlayModal }) => {
          const cur = store.getCurrent();
          const actionMapId = Object.keys(cur.maps).find((id) => cur.maps[id]?.actionCombat === true) ?? cur.startMapId;
          const map = cur.maps[actionMapId];
          const sx = actionMapId === cur.startMapId ? cur.startPos.x : Math.floor((map?.width ?? 10) / 2);
          const sy = actionMapId === cur.startMapId ? cur.startPos.y : Math.floor((map?.height ?? 10) / 2);
          void openTestPlayModal({ mapId: actionMapId, x: sx, y: sy });
        });
      },
    },
  });

  return sectionCard({
    title: "실시간 액션 전장 미리보기",
    hint: summary,
    testid: "db-action-combat-preview-card",
    children: [
      canvas,
      el("p", {
        class: "db-ws-usage",
        text: "현장 커맨드와 동일한 4방향 필드 보행 캐릭터(일반 마물 · 언데드 · 3×3 거대 보스)가 맵 위에서 직접 추격·사격하며, 무기 스윙 호·투사체·회피 무적으로 실시간 교전합니다.",
      }),
      testBtn,
    ],
  });
}

/** 우측 Aside 용 「현장 커맨드」 전술 전장 미리보기에 실제 4방향 보행칩을 덧그린다. */
export function overlaySpritesOnFieldCommandArena(canvas: HTMLCanvasElement, onDone?: () => void): void {
  const ctx = canvas.getContext("2d");
  if (!ctx) return;
  void Promise.all([
    loadCachedImage(HERO_SHEET_URL),
    loadCachedImage(MONSTER_CHIP_URL),
    loadCachedImage(UNDEAD_CHIP_URL),
    loadCachedImage(BOSS_CHIP_URL),
  ]).then(([heroImg, monImg, undeadImg, bossImg]) => {
    drawCharsetSprite(ctx, heroImg, 0, 1, 4.5 * 20, 7.5 * 20, 24, 32, 1.1);
    drawCharsetSprite(ctx, heroImg, 1, 1, 3.5 * 20, 4.5 * 20, 24, 32, 1.05);
    drawCharsetSprite(ctx, heroImg, 2, 1, 6.5 * 20, 8.5 * 20, 24, 32, 1.05);
    drawCharsetSprite(ctx, monImg, 0, 3, 11.5 * 20, 3.5 * 20, 24, 32, 1.1);
    drawCharsetSprite(ctx, undeadImg, 3, 3, 12.8 * 20, 4.5 * 20, 24, 32, 1.1);
    drawCharsetSprite(ctx, bossImg, 0, 3, 11.5 * 20, 7.5 * 20, 48, 48, 1.05);
    onDone?.();
  });
}
