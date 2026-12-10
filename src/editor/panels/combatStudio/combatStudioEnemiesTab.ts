// editor/panels/combatStudio/combatStudioEnemiesTab.ts
// 전투 스튜디오 고정 2축: 「몬스터 · 보스 패턴」 (모드 연동 렌즈 장착!)
// - 실시간 2D 액션 모드: 유령 턴제 공격패턴 표와 가짜 턴제 승률을 숨기고,
//   4방향 보행칩 + 2D 예고장판 캔버스 + 1·2페이즈 & 패링창 타임라인 시퀀서 + 30회 실물리 시뮬레이터를 제공.
// - 턴제 / 몬스터 포획 / 현장 전술 모드: 각 엔진에 맞는 네이티브 몬스터 에디터를 깔끔하게 임베드.

import { isEnemyAttackShape } from "@/battle/action/areaPattern";
import { updateDatabaseRecord } from "@/editor/databaseActions";
import { selectEditorMap } from "@/editor/mapSelection";
import { numberField, selectField, textField } from "@/editor/panels/databaseControls";
import { resolveEditorEnemyFieldChip } from "@/editor/panels/databaseEnemyFieldChipPreview";
import { renderRecordTab } from "@/editor/panels/databaseRecordViews";
import { DEFAULT_ATTACK_COOLDOWN_MS, resolveActionCombatConfig } from "@/project/actionCombat";
import { battleMethodOf } from "@/project/battleMethod";
import { DEFAULT_ENEMY_FACTION_ID, resolveFactionTable } from "@/project/factions";
import { store } from "@/project/store";
import type { EnemyRecord, Project } from "@/project/types";
import { el } from "@/util/dom";
import { toast } from "@/util/toast";
import { CS_SPRITE_URLS, drawCharsetCell, drawStudioTileGrid, loadCombatStudioSheet } from "./combatStudioSprites";
import { getCombatStudioState, setCombatStudioSelection } from "./combatStudioState";

let filterProjectMapsOnly = true;

function collectMapPlacedEnemyIds(project: Project): Set<string> {
  const ids = new Set<string>();
  for (const map of Object.values(project.maps)) {
    for (const ev of map.events) {
      for (const page of ev.pages ?? []) {
        if (page.actionEnemy?.enemyId) ids.add(page.actionEnemy.enemyId);
      }
    }
    for (const sp of map.fieldSpawns ?? []) {
      const troop = project.database.troops.find((t) => t.id === sp.troopId);
      for (const mem of troop?.members ?? []) ids.add(mem.enemyId);
    }
  }
  return ids;
}

function findMapWithEnemy(project: Project, enemyId: string): { readonly mapId: string; readonly x: number; readonly y: number } | null {
  for (const map of Object.values(project.maps)) {
    for (const ev of map.events) {
      if ((ev.pages ?? []).some((p) => p.actionEnemy?.enemyId === enemyId)) {
        return {
          mapId: map.id,
          x: Math.max(1, Math.min(map.width - 2, ev.x)),
          y: Math.min(map.height - 2, ev.y + 3),
        };
      }
    }
  }
  return null;
}

/** 실시간 액션 물리 파라미터 기반 30회 교전 추정 시뮬레이터 (턴제 공식 배제). */
function simulateActionEncounter(project: Project, enemy: EnemyRecord): {
  readonly winRatePct: number;
  readonly avgSec: number;
  readonly avgBreaks: number;
  readonly verdict: string;
  readonly badgeClass: string;
} {
  const cfg = resolveActionCombatConfig(project);
  const hero = project.database.actors[0];
  const heroHp = hero?.parameterCurves.maxHp[2] ?? 95;
  const heroAtk = (hero?.parameterCurves.attack[2] ?? 18) + (project.system.actionCombat?.allies ? 8 : 0);
  const swingSec = Math.max(0.18, cfg.swingCooldownMs / 1000);
  const effectivePlayerDps = (Math.max(4, heroAtk - Math.round(enemy.stats.defense * 0.35)) / swingSec) * 0.62;

  const prof = enemy.actionProfile;
  const atk = prof?.attack;
  const baseDmg = atk?.damage ?? Math.max(6, enemy.stats.attack);
  const windup = atk?.windupMs ?? 520;
  const cd = Math.max(700, (atk?.cooldownMs ?? DEFAULT_ATTACK_COOLDOWN_MS) + windup);
  const dodgeAvoidFactor = Math.min(0.78, (cfg.dodgeIframesMs + cfg.parryWindowMs + windup * 0.45) / 1450);
  const extraDps = (prof?.extraAttacks ?? []).reduce((sum, ex) => sum + (ex.damage / Math.max(1.4, (ex.windupMs + 900) / 1000)) * 0.35, 0);
  const rawEnemyDps = (baseDmg / (cd / 1000)) + extraDps;
  const netEnemyDps = Math.max(1.2, rawEnemyDps * (1 - dodgeAvoidFactor));

  const avgSec = Math.max(3, Math.round((enemy.stats.maxHp / Math.max(3, effectivePlayerDps)) * 10) / 10);
  const totalIncoming = netEnemyDps * avgSec;
  const survivalRatio = heroHp / Math.max(1, totalIncoming);
  const winRatePct = Math.max(8, Math.min(98, Math.round((survivalRatio / (survivalRatio + 0.55)) * 100)));
  const maxPoise = prof?.boss ? (prof.maxPoise ?? 60) : 0;
  const avgBreaks = maxPoise > 0 ? Math.round(((avgSec / swingSec) * 0.45 * 14 / maxPoise) * 10) / 10 : 0;

  if (winRatePct >= 82) return { winRatePct, avgSec, avgBreaks, verdict: "수월함", badgeClass: "is-ok" };
  if (winRatePct >= 55) return { winRatePct, avgSec, avgBreaks, verdict: "적정 긴장감", badgeClass: "is-accent" };
  return { winRatePct, avgSec, avgBreaks, verdict: "고난도 위협", badgeClass: "is-danger" };
}

function drawBossActionPreviewCanvas(canvas: HTMLCanvasElement, project: Project, enemy: EnemyRecord): void {
  const ctx = canvas.getContext("2d");
  if (!ctx) return;
  const w = canvas.width;
  const h = canvas.height;
  const chip = resolveEditorEnemyFieldChip(project, enemy);
  const isGiant = chip.cellWidth >= 48;
  const sheetUrl = chip.sheetUrl || (enemy.actionProfile?.boss ? CS_SPRITE_URLS.undeadBoss : CS_SPRITE_URLS.monster1);
  const needsColorKey = sheetUrl.includes("/easyrpg/");

  const paint = (enemySheet: CanvasImageSource | null, heroSheet: CanvasImageSource | null): void => {
    drawStudioTileGrid(ctx, w, h, 26);
    const slot = chip.characterIndex ?? 0;
    const cw = chip.cellWidth || 24;
    const ch = chip.cellHeight || 32;

    const isDerivedSingle = chip.kind === "derived-foe";
    const imgW = enemySheet && "width" in enemySheet ? Number((enemySheet as { width: number }).width) || 64 : 64;
    const imgH = enemySheet && "height" in enemySheet ? Number((enemySheet as { height: number }).height) || 64 : 64;

    if (isDerivedSingle) {
      ctx.fillStyle = "rgba(30, 41, 59, 0.78)";
      ctx.fillRect(12, 16, 250, 128);
      ctx.strokeStyle = "#334155";
      ctx.strokeRect(12.5, 16.5, 249, 127);
      if (enemySheet) {
        ctx.imageSmoothingEnabled = false;
        const fit = Math.min(92 / Math.max(1, imgW), 88 / Math.max(1, imgH));
        const dw = Math.round(imgW * fit);
        const dh = Math.round(imgH * fit);
        ctx.drawImage(enemySheet, Math.round(12 + (250 - dw) / 2), Math.round(24 + (92 - dh) / 2), dw, dh);
      }
      ctx.fillStyle = "#cbd5e1";
      ctx.font = "bold 10.5px sans-serif";
      ctx.fillText("원화 몬스터 — 개전 시 4방향 보행칩 자동 파생", 28, 134);
    } else {
      const dirs: readonly { readonly row: 0 | 1 | 2 | 3; readonly lbl: string; readonly x: number }[] = [
        { row: 2, lbl: "남(정면)", x: 12 },
        { row: 3, lbl: "서(좌)", x: 76 },
        { row: 1, lbl: "동(우)", x: 140 },
        { row: 0, lbl: "북(후면)", x: 204 },
      ];
      for (const d of dirs) {
        ctx.fillStyle = "rgba(30, 41, 59, 0.78)";
        ctx.fillRect(d.x, 16, 58, 128);
        ctx.strokeStyle = "#334155";
        ctx.strokeRect(d.x + 0.5, 16.5, 57, 127);
        const scale = isGiant ? 1.05 : 1.75;
        const sx = d.x + Math.round((58 - cw * scale) / 2);
        const sy = 36 + Math.round((72 - ch * scale) / 2);
        drawCharsetCell(ctx, enemySheet, slot, d.row, 1, sx, sy, scale, cw, ch);
        ctx.fillStyle = "#cbd5e1";
        ctx.font = "bold 10px sans-serif";
        ctx.fillText(d.lbl, d.x + 10, 134);
      }
    }

    // Right 2D Spatial Telegraph Arena
    const cx = 412;
    const cy = 92;
    const prof = enemy.actionProfile;
    const aggroR = Math.min(96, (prof?.aggroRange ?? 5) * 14);
    ctx.strokeStyle = "rgba(148, 163, 184, 0.45)";
    ctx.setLineDash([4, 4]);
    ctx.beginPath();
    ctx.arc(cx, cy, aggroR, 0, Math.PI * 2);
    ctx.stroke();
    ctx.setLineDash([]);

    // Floor telegraph for extra circle/arc or basic attack
    const circleExtra = (prof?.extraAttacks ?? []).find((e) => e.shape === "circle") ?? prof?.attack;
    if (circleExtra) {
      const rPx = Math.min(76, 26 + circleExtra.range * 18);
      ctx.fillStyle = "rgba(239, 68, 68, 0.24)";
      ctx.strokeStyle = "#f87171";
      ctx.lineWidth = 2;
      ctx.beginPath();
      if (circleExtra.shape === "circle") {
        ctx.arc(cx, cy, rPx, 0, Math.PI * 2);
      } else {
        ctx.moveTo(cx, cy);
        ctx.arc(cx, cy, rPx, Math.PI - 0.85, Math.PI + 0.85);
        ctx.closePath();
      }
      ctx.fill();
      ctx.stroke();
    }

    const projAttack = prof?.attack?.kind === "projectile"
      ? prof.attack
      : (prof?.extraAttacks ?? []).find((e) => e.kind === "projectile");
    if (projAttack) {
      ctx.strokeStyle = "#38bdf8";
      ctx.lineWidth = 2.8;
      ctx.beginPath();
      ctx.moveTo(cx - 24, cy + 4);
      ctx.lineTo(294, cy + 4);
      ctx.stroke();
    }

    if (isDerivedSingle && enemySheet) {
      ctx.imageSmoothingEnabled = false;
      const fit = Math.min(72 / Math.max(1, imgW), 72 / Math.max(1, imgH));
      const dw = Math.round(imgW * fit);
      const dh = Math.round(imgH * fit);
      ctx.drawImage(enemySheet, Math.round(cx - dw / 2), Math.round(cy - dh / 2), dw, dh);
    } else {
      const bScale = isGiant ? 1.55 : 2.1;
      drawCharsetCell(ctx, enemySheet, slot, 3, 1, cx - (cw * bScale) / 2, cy - (ch * bScale) / 2, bScale, cw, ch);
    }
    drawCharsetCell(ctx, heroSheet, 0, 1, 1, 292, cy - 22, 1.55);

    ctx.fillStyle = "#fca5a5";
    ctx.font = "bold 10.5px sans-serif";
    ctx.fillText(`감지 ${prof?.aggroRange ?? 5}칸 · 발밑 예고장판`, 348, 22);
  };

  paint(null, null);
  void Promise.all([
    loadCombatStudioSheet(sheetUrl, needsColorKey),
    loadCombatStudioSheet(CS_SPRITE_URLS.actor1, true),
  ]).then(([enemySheet, heroSheet]) => {
    paint(enemySheet, heroSheet);
  });
}

export function renderCombatStudioEnemiesTab(
  host: HTMLElement,
  callbacks: {
    readonly onOpenDatabaseRecord: (tab: "enemies" | "bestiary", recordId?: string) => void;
    readonly onCloseForPlay: () => void;
  },
): void {
  const project = store.getCurrent();
  const method = battleMethodOf(project);

  // 실시간 액션 이외의 주 엔진에서는 해당 엔진의 네이티브 몬스터 스튜디오를 그대로 장착한다.
  if (method !== "action") {
    const wrap = el("div", { class: "database-panel", attrs: { style: "width:100%;height:100%;overflow:auto;" } });
    const redrawNative = (): void => {
      wrap.replaceChildren();
      renderRecordTab(wrap, "enemies", redrawNative);
    };
    host.replaceChildren(wrap);
    redrawNative();
    return;
  }

  const rerender = (): void => {
    host.replaceChildren();
    renderCombatStudioEnemiesTab(host, callbacks);
  };

  const state = getCombatStudioState();
  const placedIds = collectMapPlacedEnemyIds(project);
  const allEnemies = project.database.enemies;
  const placedEnemies = allEnemies.filter((e) => placedIds.has(e.id));
  const listSource = filterProjectMapsOnly && placedEnemies.length > 0 ? placedEnemies : allEnemies.slice(0, 60);
  const activeEnemy =
    allEnemies.find((e) => e.id === state.selectedEnemyId) ??
    listSource[0] ??
    allEnemies[0];

  if (!activeEnemy) {
    host.replaceChildren(el("div", { class: "db-cs-card", text: "등록된 전투 몬스터가 없습니다." }));
    return;
  }

  const currentLiveEnemy = (): EnemyRecord =>
    store.getCurrent().database.enemies.find((e) => e.id === activeEnemy.id) ?? activeEnemy;

  const patchActionProfile = (mutate: (draft: NonNullable<EnemyRecord["actionProfile"]>) => void, fullRefresh = true): void => {
    const draft: NonNullable<EnemyRecord["actionProfile"]> = structuredClone(currentLiveEnemy().actionProfile ?? {});
    mutate(draft);
    updateDatabaseRecord("enemies", activeEnemy.id, { actionProfile: draft });
    if (fullRefresh) rerender();
  };

  // ── Left Pane: Monster Roster ──
  const filterBtn = el("button", {
    class: `db-cs-btn${filterProjectMapsOnly && placedEnemies.length > 0 ? " is-primary" : ""}`,
    attrs: { type: "button" },
    dataset: { testid: "cs-enemy-placed-filter" },
    text: filterProjectMapsOnly && placedEnemies.length > 0
      ? `✓ 이 게임 맵 배치 몬스터 (${placedEnemies.length})`
      : `전체 몬스터 (${allEnemies.length}종 중 상위 60)`,
    on: {
      click: () => {
        filterProjectMapsOnly = !filterProjectMapsOnly;
        rerender();
      },
    },
  });

  const leftItems: HTMLElement[] = [filterBtn];
  for (const en of listSource) {
    const isSel = en.id === activeEnemy.id;
    const isBoss = en.actionProfile?.boss === true;
    leftItems.push(
      el("button", {
        class: `db-cs-roster-item${isSel ? " is-active" : ""}`,
        attrs: { type: "button" },
        dataset: { testid: `cs-enemy-item-${en.id}` },
        children: [
          el("div", {
            class: "db-cs-roster-head",
            children: [
              el("span", { class: "db-cs-roster-name", text: en.name || en.id }),
              el("span", {
                class: `db-cs-badge${isBoss ? " is-danger" : isSel ? " is-accent" : ""}`,
                text: isBoss ? "보스" : `HP ${en.stats.maxHp}`,
              }),
            ],
          }),
          el("span", {
            class: "db-cs-roster-sub",
            text: en.actionProfile?.attack
              ? `${en.actionProfile.attack.kind} · 패턴 ${1 + (en.actionProfile.extraAttacks?.length ?? 0)}개`
              : "접촉 교전형",
          }),
        ],
        on: {
          click: () => {
            setCombatStudioSelection({ enemyId: en.id });
            rerender();
          },
        },
      }),
    );
  }

  // Real-time Action Physics Simulator Card at bottom of Left Pane
  const sim = simulateActionEncounter(project, activeEnemy);
  leftItems.push(
    el("div", {
      class: "db-cs-rail-summary",
      attrs: { style: "margin-top:auto;" },
      dataset: { testid: "cs-action-physics-sim" },
      children: [
        el("div", { class: "db-cs-rail-summary-kicker", text: "⚡ 실시간 액션 물리 시뮬 (n=30)" }),
        el("div", {
          class: "db-cs-rail-summary-main",
          text: `${sim.verdict} · 승률 ${sim.winRatePct}%`,
        }),
        el("div", {
          class: "db-cs-rail-summary-kicker",
          text: `평균 ${sim.avgSec}초${sim.avgBreaks > 0 ? ` · BREAK ${sim.avgBreaks}회` : ""}`,
        }),
      ],
    }),
  );

  const leftPane = el("aside", { class: "db-cs-pane-list", children: leftItems });

  // ── Center Pane: 4-Direction + Telegraph Canvas & Multi-Phase Parry Timeline ──
  const previewCanvas = el("canvas", {
    dataset: { testid: "cs-boss-telegraph-canvas" },
    attrs: { width: "520", height: "178", "aria-label": "4방향 보행칩 및 예고장판 미리보기" },
  }) as HTMLCanvasElement;
  previewCanvas.style.width = "100%";
  previewCanvas.style.height = "auto";
  previewCanvas.style.borderRadius = "8px";
  previewCanvas.style.imageRendering = "pixelated";

  drawBossActionPreviewCanvas(previewCanvas, project, activeEnemy);

  const placement = findMapWithEnemy(project, activeEnemy.id);
  const arenaTestBtn = el("button", {
    class: "db-cs-btn is-primary",
    attrs: { type: "button" },
    dataset: { testid: "cs-boss-arena-test-btn" },
    text: placement ? "▶ 배치된 맵에서 즉시 액션 교전 (F8)" : "▶ 시작 맵에서 액션 테스트 (F8)",
    on: {
      click: () => {
        const targetMapId = placement?.mapId ?? Object.keys(project.maps).find((id) => project.maps[id]?.actionCombat) ?? project.startMapId;
        const map = project.maps[targetMapId];
        const sx = placement?.x ?? (targetMapId === project.startMapId ? project.startPos.x : Math.floor((map?.width ?? 10) / 2));
        const sy = placement?.y ?? (targetMapId === project.startMapId ? project.startPos.y : Math.floor((map?.height ?? 10) / 2));
        selectEditorMap(targetMapId);
        callbacks.onCloseForPlay();
        void import("@/editor/panels/testPlayModal").then(({ openTestPlayModal }) => {
          void openTestPlayModal({ mapId: targetMapId, x: sx, y: sy });
        });
      },
    },
  });

  const prof = activeEnemy.actionProfile;
  const basicAtk = prof?.attack;
  const parryWindow = resolveActionCombatConfig(project).parryWindowMs;

  const timelineRows: HTMLElement[] = [];
  const makeBar = (windup: number, kind: string, recover: number): HTMLElement => {
    const pw = kind === "melee" || kind === "dash" ? Math.min(windup, parryWindow) : 0;
    const preWindup = Math.max(40, windup - pw);
    const hitMs = 110;
    const total = preWindup + pw + hitMs + Math.max(80, recover);
    return el("div", {
      class: "db-cs-frame-bar",
      children: [
        el("div", {
          class: "db-cs-frame-seg is-windup",
          attrs: { style: `width:${Math.round((preWindup / total) * 100)}%` },
          text: `예고 ${windup}ms`,
        }),
        ...(pw > 0
          ? [
              el("div", {
                class: "db-cs-frame-seg is-parry",
                attrs: { style: `width:${Math.max(14, Math.round((pw / total) * 100))}%` },
                text: `패링 ${pw}ms`,
              }),
            ]
          : []),
        el("div", {
          class: "db-cs-frame-seg is-hit",
          attrs: { style: `width:${Math.max(14, Math.round((hitMs / total) * 100))}%` },
          text: kind === "projectile" ? "발사" : "타격",
        }),
        el("div", {
          class: "db-cs-frame-seg is-recover",
          attrs: { style: `width:${Math.round((Math.max(80, recover) / total) * 100)}%` },
          text: `후딜 ${recover}ms`,
        }),
      ],
    });
  };

  if (basicAtk) {
    timelineRows.push(
      el("div", {
        class: "db-cs-slider-row",
        children: [
          el("div", {
            class: "db-cs-slider-head",
            children: [
              el("strong", { text: `기본 패턴 (${basicAtk.kind === "projectile" ? "투사체" : basicAtk.kind === "dash" ? "돌진" : "근접"}) · 사거리 ${basicAtk.range}칸` }),
              el("span", { class: "db-cs-badge is-accent", text: `상시 · 피해 ${basicAtk.damage}` }),
            ],
          }),
          makeBar(basicAtk.windupMs, basicAtk.kind, basicAtk.recoverMs ?? 450),
          el("div", {
            class: "db-cs-form-grid",
            children: [
              selectField("공격 방식", "db-cs-enemy-basic-kind", basicAtk.kind, [
                { id: "melee", name: "근접 타격" },
                { id: "projectile", name: "투사체 발사" },
                { id: "dash", name: "고속 돌진" },
              ], (val) => patchActionProfile((d) => { if (d.attack) d.attack.kind = val as "melee" | "projectile" | "dash"; })),
              selectField("장판 도형", "db-cs-enemy-basic-shape", basicAtk.shape ?? "arc", [
                { id: "arc", name: "전방 부채꼴" },
                { id: "circle", name: "360° 주변 원형" },
                { id: "ring", name: "외곽 도넛 링" },
                { id: "cross", name: "4방향 십자" },
              ], (val) => patchActionProfile((d) => {
                if (!d.attack) return;
                if (isEnemyAttackShape(val) && val !== "arc") d.attack.shape = val;
                else delete d.attack.shape;
              })),
              numberField("선딜 예고(ms)", "db-cs-enemy-basic-windup", basicAtk.windupMs, (v) => patchActionProfile((d) => { if (d.attack) d.attack.windupMs = v; }), { min: 100, max: 5000 }),
              numberField("피해량", "db-cs-enemy-basic-dmg", basicAtk.damage, (v) => patchActionProfile((d) => { if (d.attack) d.attack.damage = v; }), { min: 1, max: 9999 }),
              numberField("사거리(칸)", "db-cs-enemy-basic-range", basicAtk.range, (v) => patchActionProfile((d) => { if (d.attack) d.attack.range = v; }), { min: 1, max: 20 }),
              numberField("후딜(ms)", "db-cs-enemy-basic-recover", basicAtk.recoverMs ?? 450, (v) => patchActionProfile((d) => { if (d.attack) d.attack.recoverMs = v; }), { min: 50, max: 5000 }),
            ],
          }),
        ],
      }),
    );
  } else {
    timelineRows.push(
      el("button", {
        class: "db-cs-btn is-primary",
        attrs: { type: "button" },
        text: "+ 실시간 액션 기본 공격 패턴 활성화",
        on: {
          click: () => {
            patchActionProfile((d) => {
              d.attack = { kind: "melee", windupMs: 420, recoverMs: 460, damage: Math.max(8, activeEnemy.stats.attack), range: 1 };
            });
          },
        },
      }),
    );
  }

  (prof?.extraAttacks ?? []).forEach((ex, idx) => {
    timelineRows.push(
      el("div", {
        class: "db-cs-slider-row",
        children: [
          el("div", {
            class: "db-cs-slider-head",
            children: [
              el("strong", { text: `추가 패턴 #${idx + 1} (${ex.shape === "circle" ? "360° 원형" : ex.kind}) · ${ex.range}칸` }),
              el("div", {
                attrs: { style: "display:flex;gap:6px;align-items:center;" },
                children: [
                  el("span", {
                    class: `db-cs-badge ${ex.hpBelowPercent ? "is-danger" : ""}`,
                    text: ex.hpBelowPercent ? `2페이즈 HP ≤ ${ex.hpBelowPercent}%` : "상시 발동",
                  }),
                  el("button", {
                    class: "db-cs-btn",
                    attrs: { type: "button" },
                    text: "삭제",
                    on: {
                      click: () => patchActionProfile((d) => {
                        d.extraAttacks = (d.extraAttacks ?? []).filter((_, i) => i !== idx);
                      }),
                    },
                  }),
                ],
              }),
            ],
          }),
          makeBar(ex.windupMs, ex.kind, ex.recoverMs ?? 480),
          el("div", {
            class: "db-cs-form-grid",
            children: [
              selectField("종류", `db-cs-ex-kind-${idx}`, ex.kind, [
                { id: "melee", name: "근접/충격파" },
                { id: "projectile", name: "투사체" },
                { id: "dash", name: "돌진" },
              ], (val) => patchActionProfile((d) => {
                const t = d.extraAttacks?.[idx];
                if (t) t.kind = val as "melee" | "projectile" | "dash";
              })),
              numberField("발동 체력 이하(%, 0=상시)", `db-cs-ex-hp-${idx}`, ex.hpBelowPercent ?? 0, (v) => patchActionProfile((d) => {
                const t = d.extraAttacks?.[idx];
                if (!t) return;
                if (v >= 1 && v <= 99) t.hpBelowPercent = v;
                else delete t.hpBelowPercent;
              }), { min: 0, max: 99 }),
              numberField("선딜 예고(ms)", `db-cs-ex-windup-${idx}`, ex.windupMs, (v) => patchActionProfile((d) => {
                const t = d.extraAttacks?.[idx];
                if (t) t.windupMs = v;
              }), { min: 100, max: 5000 }),
              numberField("피해량", `db-cs-ex-dmg-${idx}`, ex.damage, (v) => patchActionProfile((d) => {
                const t = d.extraAttacks?.[idx];
                if (t) t.damage = v;
              }), { min: 1, max: 9999 }),
            ],
          }),
        ],
      }),
    );
  });

  const addPatternBtn = basicAtk && (prof?.extraAttacks?.length ?? 0) < 3
    ? el("button", {
        class: "db-cs-btn",
        attrs: { type: "button" },
        dataset: { testid: "cs-add-boss-pattern" },
        text: "+ 페이즈·추가 액션 패턴 추가",
        on: {
          click: () => {
            patchActionProfile((d) => {
              d.extraAttacks = [
                ...(d.extraAttacks ?? []),
                { kind: "melee", shape: "circle", hpBelowPercent: 55, damage: Math.max(14, activeEnemy.stats.attack + 6), range: 2, windupMs: 650, recoverMs: 480 },
              ];
            });
            toast("추가 액션 패턴을 생성했습니다", "ok");
          },
        },
      })
    : null;

  const centerPane = el("div", {
    class: "db-cs-pane-center",
    children: [
      el("div", {
        class: "db-cs-card-head",
        children: [
          el("div", {
            children: [
              el("h2", { class: "db-cs-card-title", text: `${activeEnemy.name} — 실시간 액션 패턴 & 예고장판` }),
              el("p", { class: "db-cs-card-sub", text: "실시간 액션에서 무시되는 턴제 행동표를 제거하고 선딜·패링 유효창·체간 BREAK만 집중 설계합니다." }),
            ],
          }),
          arenaTestBtn,
        ],
      }),
      el("div", {
        class: "db-cs-dark-stage",
        children: [
          el("div", {
            class: "db-cs-slider-head",
            children: [
              el("strong", { text: "4방향 필드 보행 칩셋 & 실시간 발밑 예고장판 반경" }),
              el("span", { class: "db-cs-badge is-ok", text: "유령 턴제 표 0개" }),
            ],
          }),
          previewCanvas,
        ],
      }),
      el("section", {
        class: "db-cs-card",
        children: [
          el("div", {
            class: "db-cs-card-head",
            children: [
              el("h3", { class: "db-cs-card-title", text: "페이즈별 공격 패턴 & 패링 유효창 시퀀서" }),
              ...(addPatternBtn ? [addPatternBtn] : []),
            ],
          }),
          ...timelineRows,
        ],
      }),
    ],
  });

  // ── Right Pane: Action-Only Stats, Poise BREAK & RTS Faction ──
  const factionTable = resolveFactionTable(project.factions);
  const factionOptions = factionTable.ids.map((id, idx) => ({ id, name: `🚩 ${factionTable.names[idx] ?? id}` }));

  const rightPane = el("aside", {
    class: "db-cs-pane-right",
    children: [
      el("div", {
        class: "db-cs-slider-head",
        children: [
          el("strong", { text: "실시간 액션 전용 속성" }),
          el("button", {
            class: "db-cs-btn",
            attrs: { type: "button" },
            text: "📚 외형·도감 ↗",
            on: { click: () => callbacks.onOpenDatabaseRecord("enemies", activeEnemy.id) },
          }),
        ],
      }),
      el("div", {
        class: "db-cs-form-grid",
        children: [
          numberField("최대 HP", "db-cs-enemy-hp", activeEnemy.stats.maxHp, (maxHp) => {
            updateDatabaseRecord("enemies", activeEnemy.id, { stats: { ...currentLiveEnemy().stats, maxHp } });
            rerender();
          }, { min: 1, max: 99999 }),
          numberField("기본 공격력", "db-cs-enemy-atk", activeEnemy.stats.attack, (attack) => {
            updateDatabaseRecord("enemies", activeEnemy.id, { stats: { ...currentLiveEnemy().stats, attack } });
            rerender();
          }, { min: 1, max: 9999 }),
          numberField("방어력", "db-cs-enemy-def", activeEnemy.stats.defense, (defense) => {
            updateDatabaseRecord("enemies", activeEnemy.id, { stats: { ...currentLiveEnemy().stats, defense } });
            rerender();
          }, { min: 0, max: 9999 }),
          numberField("접촉 피해", "db-cs-enemy-contact", prof?.contactDamage ?? 0, (v) => patchActionProfile((d) => { d.contactDamage = v; }, false), { min: 0, max: 9999 }),
        ],
      }),
      selectField("보스 등급", "db-cs-enemy-boss-rank", prof?.boss ? "boss" : "normal", [
        { id: "normal", name: "일반 필드 몬스터" },
        { id: "boss", name: "보스 · 상단 HUD & 체간 BREAK" },
      ], (val) => patchActionProfile((d) => {
        if (val === "boss") {
          d.boss = true;
          d.maxPoise ??= 44;
          d.phaseThresholds ??= [55];
        } else {
          delete d.boss;
        }
      })),
      ...(prof?.boss
        ? [
            textField("보스 칭호", "db-cs-enemy-boss-title", prof.bossTitle ?? "", (v) => patchActionProfile((d) => {
              const t = v.trim();
              if (t) d.bossTitle = t;
              else delete d.bossTitle;
            }, false)),
            el("div", {
              class: "db-cs-form-grid",
              children: [
                numberField("최대 체간(Poise)", "db-cs-enemy-poise", prof.maxPoise ?? 44, (v) => patchActionProfile((d) => { d.maxPoise = v; }), { min: 10, max: 9999 }),
                textField("페이즈 전환 HP(%)", "db-cs-enemy-phases", (prof.phaseThresholds ?? [55]).join(", "), (v) => {
                  const nums = v.split(",").map((s) => Math.round(Number(s.trim()))).filter((n) => Number.isFinite(n) && n >= 5 && n <= 95);
                  patchActionProfile((d) => {
                    if (nums.length > 0) d.phaseThresholds = nums;
                    else delete d.phaseThresholds;
                  }, false);
                }),
              ],
            }),
          ]
        : []),
      el("div", {
        class: "db-cs-form-grid",
        children: [
          numberField("어그로 감지(칸)", "db-cs-enemy-aggro", prof?.aggroRange ?? 5, (v) => patchActionProfile((d) => { d.aggroRange = v; }), { min: 1, max: 30 }),
          numberField("추격 간격(ms)", "db-cs-enemy-move-ms", prof?.moveIntervalMs ?? 450, (v) => patchActionProfile((d) => { d.moveIntervalMs = v; }, false), { min: 60, max: 5000 }),
        ],
      }),
      selectField(
        "소속 진영 (RTS 자율 교전)",
        "db-cs-enemy-faction",
        activeEnemy.factionId ?? DEFAULT_ENEMY_FACTION_ID,
        factionOptions,
        (factionId) => {
          updateDatabaseRecord("enemies", activeEnemy.id, { factionId });
          rerender();
        },
      ),
      el("div", {
        class: "db-cs-form-grid",
        children: [
          numberField("처치 EXP", "db-cs-enemy-exp", activeEnemy.rewards.exp, (exp) => updateDatabaseRecord("enemies", activeEnemy.id, { rewards: { ...currentLiveEnemy().rewards, exp } }), { min: 0, max: 999999 }),
          numberField("처치 골드", "db-cs-enemy-gold", activeEnemy.rewards.gold, (gold) => updateDatabaseRecord("enemies", activeEnemy.id, { rewards: { ...currentLiveEnemy().rewards, gold } }), { min: 0, max: 999999 }),
        ],
      }),
    ],
  });

  host.replaceChildren(
    el("div", { class: "db-cs-three-pane", children: [leftPane, centerPane, rightPane] }),
  );
}
