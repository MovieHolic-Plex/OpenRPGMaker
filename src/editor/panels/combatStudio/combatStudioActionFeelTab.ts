// editor/panels/combatStudio/combatStudioActionFeelTab.ts
// 실시간 액션 RPG 핵심 워크벤치: 「2. 무기 스윙 · 액션 스킬 판정 & F8 손맛 공방」
// - 좌측: 장착 무기 스윙 로스터 ↔ 액션 스킬(Q·1·2·3 호환 필터 + 1클릭 액션기 변환)
// - 중앙: 실시간 2D 스윙 호 / 타격칸 격자 샌드박스 + 선딜·유효타격·역경직·후딜 밀리초 타임라인 바 + 선택 항목 판정 폼
// - 우측: 인게임 F8 실시간 손맛 튜너와 1:1 정본을 공유하는 전역 손맛 슬라이더 도크

import { resolveWeaponCommitmentFrames } from "@/battle/action/commitment";
import { isActionWeaponArchetype, type ActionWeaponArchetype } from "@/battle/action/weaponArchetypes";
import { updateDatabaseRecord } from "@/editor/databaseActions";
import { recordProjectSnapshot } from "@/editor/mapEditHistory";
import { actionSkillFields } from "@/editor/panels/databaseActionSkillForm";
import { numberField, selectField, toggleSwitch } from "@/editor/panels/databaseControls";
import {
  ACTION_FEEL_PRESETS,
  applyActionFeelPreset,
  applyActionRuleset,
  DEFAULT_SWING_COOLDOWN_MS,
  DEFAULT_SWING_RANGE,
  normalizeActionCombatConfig,
  resolveActionCombatConfig,
} from "@/project/actionCombat";
import { store } from "@/project/store";
import type {
  ActionCombatRuleset,
  ActionFeelPresetId,
  ActionTelegraphStyle,
  ActionWeaponProfile,
  EquipmentRecord,
  SkillRecord,
  SystemActionCombat,
} from "@/project/types";
import { el } from "@/util/dom";
import { toast } from "@/util/toast";
import { CS_SPRITE_URLS, drawCharsetCell, drawStudioTileGrid, loadCombatStudioSheet } from "./combatStudioSprites";
import { getCombatStudioState, setCombatStudioSelection } from "./combatStudioState";

const ARCHETYPE_OPTIONS: readonly { readonly id: ActionWeaponArchetype | ""; readonly name: string }[] = [
  { id: "", name: "자동 판별 (이름·분류 기준)" },
  { id: "sword", name: "한손검 — 90° 3단 콤보" },
  { id: "heavy", name: "중무기·대검 — 135° 광폭·벽격돌" },
  { id: "spear", name: "창·폴암 — 전방 직선 찌르기" },
  { id: "dagger", name: "단검 — 초고속 4연타·배후 치명" },
  { id: "ranged", name: "원거리·활 — 직선 조준 투사체" },
];

const ARCHETYPE_BADGE: Readonly<Record<string, string>> = {
  sword: "한손검 90°",
  heavy: "중무기 135°",
  spear: "직선 찌르기",
  dagger: "단검 고속",
  ranged: "원거리 사격",
};

function inferWeaponArchetype(eq: EquipmentRecord): ActionWeaponArchetype {
  if (eq.actionWeapon?.archetype && isActionWeaponArchetype(eq.actionWeapon.archetype)) {
    return eq.actionWeapon.archetype;
  }
  const nm = `${eq.name} ${eq.description ?? ""}`.toLowerCase();
  if (/도끼|대검|망치|해머|철퇴|axe|greatsword|hammer/u.test(nm)) return "heavy";
  if (/창|랜스|폴암|봉|spear|lance/u.test(nm)) return "spear";
  if (/단검|단도|쌍검|dagger|knife/u.test(nm)) return "dagger";
  if (/활|석궁|총|지팡이|bow|gun|wand/u.test(nm)) return "ranged";
  return "sword";
}

let skillActionOnlyFilter = true;

function drawWeaponOrSkillSandbox(
  canvas: HTMLCanvasElement,
  mode: "weapons" | "skills",
  weapon: EquipmentRecord | undefined,
  skill: SkillRecord | undefined,
  hitstopMs: number,
  pulsePhase = 1,
): void {
  const ctx = canvas.getContext("2d");
  if (!ctx) return;
  const w = canvas.width;
  const h = canvas.height;
  const paint = (
    actorSheet: CanvasImageSource | null,
    monSheet: CanvasImageSource | null,
    peopleSheet: CanvasImageSource | null,
  ): void => {
    drawStudioTileGrid(ctx, w, h, 34);
    const px = 176;
    const py = 132;

    if (mode === "weapons" && weapon) {
      const arch = inferWeaponArchetype(weapon);
      const rangeTiles = weapon.actionWeapon?.swingRange ?? DEFAULT_SWING_RANGE;
      const radiusPx = Math.min(185, (44 + rangeTiles * 28) * pulsePhase);
      const poise = weapon.actionWeapon?.poiseDamage ?? (arch === "heavy" ? 26 : 12);
      const cycleMs = weapon.actionWeapon?.swingCooldownMs ?? DEFAULT_SWING_COOLDOWN_MS;
      const baseAtk = Math.max(8, (weapon.statBonuses.attack ?? 10) + (weapon.actionWeapon?.swingDamageBonus ?? 0) + 12);
      const dps = ((baseAtk * 1000) / Math.max(120, cycleMs)).toFixed(1);
      const hitsToBreak = Math.max(1, Math.ceil(44 / Math.max(1, poise)));

      if (arch === "spear" || arch === "ranged") {
        const beamLen = arch === "ranged" ? 245 : Math.round(64 + rangeTiles * 38);
        const beamH = arch === "ranged" ? 16 : 28;
        ctx.fillStyle = arch === "ranged" ? "rgba(56, 189, 248, 0.28)" : "rgba(168, 85, 247, 0.28)";
        ctx.strokeStyle = arch === "ranged" ? "#38bdf8" : "#c084fc";
        ctx.lineWidth = 2.5;
        ctx.fillRect(px + 18, py - beamH / 2, beamLen, beamH);
        ctx.strokeRect(px + 18, py - beamH / 2, beamLen, beamH);
      } else {
        const halfAngle = arch === "heavy" ? 1.18 : arch === "dagger" ? 0.58 : 0.82;
        ctx.fillStyle = arch === "heavy" ? "rgba(249, 115, 22, 0.28)" : "rgba(56, 189, 248, 0.26)";
        ctx.strokeStyle = arch === "heavy" ? "#fb923c" : "#7dd3fc";
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.moveTo(px, py);
        ctx.arc(px, py, radiusPx, -halfAngle, halfAngle);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
      }

      // Knockback arrow
      const kb = weapon.actionWeapon?.knockbackScale ?? 1;
      const arrowEnd = Math.round(274 + kb * 36);
      ctx.strokeStyle = "#fde047";
      ctx.lineWidth = 2.4;
      ctx.beginPath();
      ctx.moveTo(274, py);
      ctx.lineTo(arrowEnd, py);
      ctx.stroke();

      drawCharsetCell(ctx, actorSheet, 0, 1, 1, px - 24, py - 36, 2.2);
      drawCharsetCell(ctx, monSheet, 1, 3, 1, 246, py - 36, 2.2);
      drawCharsetCell(ctx, peopleSheet, 2, 1, 1, 96, py + 24, 1.9);

      // Hitboxes
      ctx.strokeStyle = "#4ade80";
      ctx.lineWidth = 1.8;
      ctx.strokeRect(px - 18, py - 26, 42, 56);
      ctx.strokeStyle = "#f87171";
      ctx.strokeRect(250, py - 26, 44, 56);

      // Telemetry box
      ctx.fillStyle = "#090d16";
      ctx.fillRect(12, 12, 232, 52);
      ctx.strokeStyle = "#334155";
      ctx.strokeRect(12.5, 12.5, 231, 51);
      ctx.fillStyle = "#f8fafc";
      ctx.font = "bold 11.5px sans-serif";
      ctx.fillText(`추정 DPS: ${dps}  |  보스(44) ${hitsToBreak}타 BREAK`, 20, 31);
      ctx.fillStyle = "#93c5fd";
      ctx.font = "bold 10.8px sans-serif";
      ctx.fillText(`역경직 ${hitstopMs}ms · 사거리 ${rangeTiles}칸 · 체간 ${poise}`, 20, 50);

      ctx.fillStyle = "#fde047";
      ctx.font = "bold 14px sans-serif";
      ctx.fillText(`-${baseAtk}!`, 252, py - 36);
    } else if (skill) {
      const prof = skill.actionSkill;
      const cs = 32;
      const ox = 152;
      const oy = 38;
      for (let r = 0; r < 5; r += 1) {
        for (let c = 0; c < 5; c += 1) {
          const x = ox + c * cs;
          const y = oy + r * cs;
          let hit = false;
          if (prof) {
            if (prof.kind === "melee") hit = (c === 2 || c === 3) && r >= 1 && r <= 3;
            else if (prof.kind === "dash") hit = r === 2 && c >= 2 && c <= 4;
            else if (prof.kind === "trap") hit = r >= 1 && r <= 3 && c >= 3 && c <= 4;
            else hit = r === 2 && c >= 2;
          }
          ctx.fillStyle = hit ? "rgba(249, 115, 22, 0.38)" : "rgba(30, 41, 59, 0.65)";
          ctx.fillRect(x + 1, y + 1, cs - 2, cs - 2);
          ctx.strokeStyle = hit ? "#fb923c" : "#334155";
          ctx.strokeRect(x + 0.5, y + 0.5, cs - 1, cs - 1);
        }
      }
      drawCharsetCell(ctx, actorSheet, 0, 1, 1, ox + 1 * cs - 2, oy + 2 * cs - 14, 1.35);
      drawCharsetCell(ctx, monSheet, 1, 3, 1, ox + 3 * cs - 2, oy + 2 * cs - 14, 1.35);

      ctx.fillStyle = "#090d16";
      ctx.fillRect(12, 12, 130, 52);
      ctx.strokeStyle = "#334155";
      ctx.strokeRect(12.5, 12.5, 129, 51);
      ctx.fillStyle = prof ? "#4ade80" : "#f87171";
      ctx.font = "bold 11.5px sans-serif";
      ctx.fillText(prof ? `⚡ ${prof.kind.toUpperCase()}` : "턴제 전용 스킬", 20, 31);
      ctx.fillStyle = "#cbd5e1";
      ctx.font = "bold 10.5px sans-serif";
      ctx.fillText(prof ? `피해 ${prof.damage} · ${prof.range}칸` : "액션 슬롯 미배치", 20, 50);
    }
  };

  paint(null, null, null);
  void Promise.all([
    loadCombatStudioSheet(CS_SPRITE_URLS.actor1, true),
    loadCombatStudioSheet(CS_SPRITE_URLS.monster1, true),
    loadCombatStudioSheet(CS_SPRITE_URLS.people1, false),
  ]).then(([actorSheet, monSheet, peopleSheet]) => {
    paint(actorSheet, monSheet, peopleSheet);
  });
}

export function renderCombatStudioActionFeelTab(
  host: HTMLElement,
  callbacks: {
    readonly onOpenDatabaseRecord: (tab: "items" | "skills", recordId?: string) => void;
  },
): void {
  const rerender = (): void => {
    host.replaceChildren();
    renderCombatStudioActionFeelTab(host, callbacks);
  };

  const project = store.getCurrent();
  const state = getCombatStudioState();
  const mode = state.actionFeelRosterMode;
  const cfg = resolveActionCombatConfig(project);
  const rawAc = project.system.actionCombat;

  const weapons = project.database.equipment.filter((e) => e.slot === "weapon");
  const allSkills = project.database.skills;
  const shownSkills = skillActionOnlyFilter
    ? allSkills.filter((s) => Boolean(s.actionSkill))
    : allSkills.slice(0, 60);

  const activeWeapon = weapons.find((w) => w.id === state.selectedWeaponId) ?? weapons[0];
  const activeSkill =
    shownSkills.find((s) => s.id === state.selectedSkillId) ??
    allSkills.find((s) => s.id === state.selectedSkillId) ??
    shownSkills[0] ??
    allSkills[0];

  // ── Left Pane: Weapon / Skill Segmented Roster ──
  const segBar = el("div", {
    class: "db-cs-seg",
    children: [
      el("button", {
        class: mode === "weapons" ? "is-active" : "",
        attrs: { type: "button" },
        dataset: { testid: "cs-feel-tab-weapons" },
        text: `무기 스윙 (${weapons.length})`,
        on: {
          click: () => {
            setCombatStudioSelection({ actionFeelMode: "weapons" });
            rerender();
          },
        },
      }),
      el("button", {
        class: mode === "skills" ? "is-active" : "",
        attrs: { type: "button" },
        dataset: { testid: "cs-feel-tab-skills" },
        text: `액션 스킬 (${allSkills.filter((s) => Boolean(s.actionSkill)).length})`,
        on: {
          click: () => {
            setCombatStudioSelection({ actionFeelMode: "skills" });
            rerender();
          },
        },
      }),
    ],
  });

  const rosterChildren: HTMLElement[] = [segBar];

  if (mode === "weapons") {
    rosterChildren.push(
      el("div", { class: "db-cs-card-sub", text: "장착 무기별 스윙 호 · 주기 · 체간 감쇄" }),
    );
    for (const w of weapons.slice(0, 40)) {
      const arch = inferWeaponArchetype(w);
      const isAct = w.id === activeWeapon?.id;
      const ms = w.actionWeapon?.swingCooldownMs ?? cfg.swingCooldownMs;
      const poise = w.actionWeapon?.poiseDamage ?? (arch === "heavy" ? 26 : 12);
      rosterChildren.push(
        el("button", {
          class: `db-cs-roster-item${isAct ? " is-active" : ""}`,
          attrs: { type: "button" },
          dataset: { testid: `cs-weapon-item-${w.id}` },
          children: [
            el("div", {
              class: "db-cs-roster-head",
              children: [
                el("span", { class: "db-cs-roster-name", text: w.name || w.id }),
                el("span", { class: `db-cs-badge${isAct ? " is-accent" : ""}`, text: ARCHETYPE_BADGE[arch] ?? arch }),
              ],
            }),
            el("span", { class: "db-cs-roster-sub", text: `${ms}ms · 사거리 ${w.actionWeapon?.swingRange ?? 1}칸 · 체간 ${poise}` }),
          ],
          on: {
            click: () => {
              setCombatStudioSelection({ weaponId: w.id });
              rerender();
            },
          },
        }),
      );
    }
  } else {
    const filterToggle = el("button", {
      class: `db-cs-btn${skillActionOnlyFilter ? " is-primary" : ""}`,
      attrs: { type: "button" },
      dataset: { testid: "cs-skill-compat-filter" },
      text: skillActionOnlyFilter
        ? `✓ 액션 호환 스킬만 (${allSkills.filter((s) => Boolean(s.actionSkill)).length})`
        : `전체 스킬 보기 (${allSkills.length}개 중 상위 60)`,
      on: {
        click: () => {
          skillActionOnlyFilter = !skillActionOnlyFilter;
          rerender();
        },
      },
    });
    rosterChildren.push(filterToggle);
    for (const sk of shownSkills) {
      const isAct = sk.id === activeSkill?.id;
      const prof = sk.actionSkill;
      rosterChildren.push(
        el("button", {
          class: `db-cs-roster-item${isAct ? " is-active" : ""}`,
          attrs: { type: "button" },
          dataset: { testid: `cs-skill-item-${sk.id}` },
          children: [
            el("div", {
              class: "db-cs-slider-head",
              children: [
                el("strong", { text: sk.name || sk.id }),
                el("span", {
                  class: `db-cs-badge ${prof ? "is-accent" : "is-warn"}`,
                  text: prof ? `⚡ ${prof.kind}` : "턴제 전용",
                }),
              ],
            }),
            el("span", {
              class: "db-cs-card-sub",
              text: prof
                ? `Q·1·2·3 슬롯 호환 · 피해 ${prof.damage} · 사거리 ${prof.range}칸`
                : "액션 슬롯 미배치 (클릭해 변환)",
            }),
          ],
          on: {
            click: () => {
              setCombatStudioSelection({ skillId: sk.id });
              rerender();
            },
          },
        }),
      );
    }
  }

  const leftPane = el("aside", { class: "db-cs-pane-list", children: rosterChildren });

  // ── Center Pane: Sandbox Canvas + Frame Timeline + Item Form ──
  const sandboxCanvas = el("canvas", {
    dataset: { testid: "cs-action-feel-canvas" },
    attrs: { width: "520", height: "240", "aria-label": "무기 스윙 및 스킬 타격칸 미리보기" },
  }) as HTMLCanvasElement;
  sandboxCanvas.style.width = "100%";
  sandboxCanvas.style.height = "auto";
  sandboxCanvas.style.borderRadius = "8px";
  sandboxCanvas.style.imageRendering = "pixelated";

  drawWeaponOrSkillSandbox(sandboxCanvas, mode, activeWeapon, activeSkill, cfg.hitstopMs);

  const pulseBtn = el("button", {
    class: "db-cs-btn",
    attrs: { type: "button" },
    text: "▶ 스윙·타격 모션 재생",
    on: {
      click: () => {
        let step = 0;
        const phases = [0.55, 0.85, 1.12, 1.0];
        const tick = () => {
          const p = phases[step];
          if (p === undefined) return;
          drawWeaponOrSkillSandbox(sandboxCanvas, mode, activeWeapon, activeSkill, cfg.hitstopMs, p);
          step += 1;
          if (step < phases.length) window.setTimeout(tick, 75);
        };
        tick();
      },
    },
  });

  const dbJumpBtn = el("button", {
    class: "db-cs-btn",
    attrs: { type: "button" },
    dataset: { testid: "cs-feel-jump-to-database" },
    text: mode === "weapons" ? "자료집에서 상점가·도감 설명 편집 ↗" : "자료집에서 MP·서사 편집 ↗",
    on: {
      click: () => {
        if (mode === "weapons") callbacks.onOpenDatabaseRecord("items", activeWeapon?.id);
        else callbacks.onOpenDatabaseRecord("skills", activeSkill?.id);
      },
    },
  });

  // Frame timeline bar calculation (true 3-stage commitment in soulslike / authored weapons)
  const activeArch = activeWeapon ? inferWeaponArchetype(activeWeapon) : "sword";
  const baseCycleMs = mode === "weapons"
    ? (activeWeapon?.actionWeapon?.swingCooldownMs ?? cfg.swingCooldownMs)
    : (activeSkill?.actionSkill?.cooldownMs ?? 400);
  const commitSpec = mode === "weapons"
    ? resolveWeaponCommitmentFrames(
        activeArch,
        { cooldownMultiplier: 1, finisher: false, lungeTiles: 0.16 },
        activeWeapon?.actionWeapon,
        baseCycleMs,
        cfg.ruleset,
      )
    : null;
  const isCommittedTimeline = Boolean(commitSpec && commitSpec.startupMs > 0);
  const windupMs = isCommittedTimeline ? commitSpec!.startupMs : Math.round(baseCycleMs * 0.25);
  const activeHitMs = isCommittedTimeline ? commitSpec!.activeMs : Math.round(baseCycleMs * 0.35);
  const recoverLockMs = isCommittedTimeline
    ? commitSpec!.rollCancelAfterRecoveryMs
    : Math.max(40, baseCycleMs - windupMs - activeHitMs);
  const rollCancelWindowMs = isCommittedTimeline
    ? Math.max(20, commitSpec!.recoveryMs - commitSpec!.rollCancelAfterRecoveryMs)
    : 0;
  const sumMs = windupMs + activeHitMs + cfg.hitstopMs + recoverLockMs + rollCancelWindowMs;

  const timelineCard = el("div", {
    class: "db-cs-card",
    dataset: { testid: "cs-commitment-timeline-card" },
    children: [
      el("div", {
        class: "db-cs-slider-head",
        children: [
          el("span", {
            text: isCommittedTimeline
              ? `소울라이크 3단 커밋먼트 (발묶임 ${windupMs + activeHitMs + recoverLockMs}ms + 롤캔슬 ${rollCancelWindowMs}ms)`
              : `프레임 타임라인 (스윙/재사용 ${baseCycleMs}ms + 역경직 ${cfg.hitstopMs}ms)`,
          }),
          el("strong", { text: `총 체감 템포 ${sumMs}ms` }),
        ],
      }),
      el("div", {
        class: "db-cs-frame-bar",
        children: [
          el("div", {
            class: "db-cs-frame-seg is-windup",
            attrs: { style: `width:${Math.max(12, Math.round((windupMs / sumMs) * 100))}%` },
            text: isCommittedTimeline ? `선딜 ${windupMs}ms` : `예비 ${windupMs}ms`,
          }),
          el("div", {
            class: "db-cs-frame-seg is-hit",
            attrs: { style: `width:${Math.max(14, Math.round((activeHitMs / sumMs) * 100))}%` },
            text: `★ 판정 ${activeHitMs}ms`,
          }),
          el("div", {
            class: "db-cs-frame-seg is-parry",
            attrs: { style: `width:${Math.max(11, Math.round((cfg.hitstopMs / sumMs) * 100))}%` },
            text: `역경직 ${cfg.hitstopMs}ms`,
          }),
          el("div", {
            class: "db-cs-frame-seg is-recover",
            attrs: { style: `width:${Math.max(14, Math.round((recoverLockMs / sumMs) * 100))}%` },
            text: isCommittedTimeline ? `후딜 잠금 ${recoverLockMs}ms` : `후딜 ${recoverLockMs}ms`,
          }),
          ...(rollCancelWindowMs > 0
            ? [
                el("div", {
                  class: "db-cs-frame-seg is-parry",
                  attrs: { style: `width:${Math.max(13, Math.round((rollCancelWindowMs / sumMs) * 100))}%` },
                  text: `롤캔슬 ${rollCancelWindowMs}ms`,
                }),
              ]
            : []),
        ],
      }),
    ],
  });

  // Selected Weapon or Skill Editor Card
  let itemEditorCard: HTMLElement;
  if (mode === "weapons" && activeWeapon) {
    const patchWeaponNum = (
      key:
        | "swingRange"
        | "swingCooldownMs"
        | "swingDamageBonus"
        | "finisherMultiplier"
        | "knockbackScale"
        | "poiseDamage"
        | "startupMs"
        | "activeMs"
        | "recoveryMs",
      fallback: number,
      val: number,
    ) => {
      const live = store.getCurrent().database.equipment.find((e) => e.id === activeWeapon.id) ?? activeWeapon;
      const next: ActionWeaponProfile = { ...(live.actionWeapon ?? {}) };
      if (Math.abs(val - fallback) < 0.001) delete next[key];
      else next[key] = val;
      updateDatabaseRecord("equipment", activeWeapon.id, {
        actionWeapon: Object.keys(next).length > 0 ? next : undefined,
      });
      rerender();
    };
    const prof = activeWeapon.actionWeapon;
    itemEditorCard = el("section", {
      class: "db-cs-card",
      children: [
        el("div", {
          class: "db-cs-card-head",
          children: [
            el("h3", { class: "db-cs-card-title", text: `${activeWeapon.name} — 개별 스윙·체간 판정` }),
            dbJumpBtn,
          ],
        }),
        el("div", {
          class: "db-cs-form-grid",
          children: [
            selectField(
              "무기 모션 유형",
              "db-cs-weapon-archetype",
              prof?.archetype ?? "",
              ARCHETYPE_OPTIONS,
              (raw) => {
                const live = store.getCurrent().database.equipment.find((e) => e.id === activeWeapon.id) ?? activeWeapon;
                const next: ActionWeaponProfile = { ...(live.actionWeapon ?? {}) };
                if (isActionWeaponArchetype(raw)) next.archetype = raw;
                else delete next.archetype;
                updateDatabaseRecord("equipment", activeWeapon.id, {
                  actionWeapon: Object.keys(next).length > 0 ? next : undefined,
                });
                rerender();
              },
            ),
            numberField("스윙 사거리(칸)", "db-cs-weapon-range", prof?.swingRange ?? DEFAULT_SWING_RANGE, (v) => patchWeaponNum("swingRange", DEFAULT_SWING_RANGE, v), { min: 1, max: 5 }),
            numberField("스윙 주기(ms)", "db-cs-weapon-cooldown", prof?.swingCooldownMs ?? DEFAULT_SWING_COOLDOWN_MS, (v) => patchWeaponNum("swingCooldownMs", DEFAULT_SWING_COOLDOWN_MS, v), { min: 60, max: 3000 }),
            numberField("보스 체간 감쇄(Poise)", "db-cs-weapon-poise", prof?.poiseDamage ?? 12, (v) => patchWeaponNum("poiseDamage", 12, v), { min: 1, max: 200 }),
            numberField("콤보 막타 배율(×)", "db-cs-weapon-finisher", prof?.finisherMultiplier ?? 1.35, (v) => patchWeaponNum("finisherMultiplier", 1.35, v), { min: 1, max: 3.5, step: 0.05 }),
            numberField("넉백 배율(×)", "db-cs-weapon-knockback", prof?.knockbackScale ?? 1, (v) => patchWeaponNum("knockbackScale", 1, v), { min: 0, max: 2.5, step: 0.05 }),
            ...(cfg.ruleset === "soulslike" || prof?.startupMs !== undefined || prof?.recoveryMs !== undefined
              ? [
                  numberField("선딜 startup(ms)", "db-cs-weapon-startup", prof?.startupMs ?? (commitSpec?.startupMs ?? 165), (v) => patchWeaponNum("startupMs", 0, v), { min: 30, max: 1500 }),
                  numberField("유효 판정 active(ms)", "db-cs-weapon-active", prof?.activeMs ?? (commitSpec?.activeMs ?? 85), (v) => patchWeaponNum("activeMs", 0, v), { min: 30, max: 800 }),
                  numberField("발묶임 후딜 recovery(ms)", "db-cs-weapon-recovery", prof?.recoveryMs ?? (commitSpec?.recoveryMs ?? 230), (v) => patchWeaponNum("recoveryMs", 0, v), { min: 40, max: 2000 }),
                ]
              : []),
          ],
        }),
      ],
    });
  } else if (activeSkill) {
    const convertBtn = !activeSkill.actionSkill
      ? el("button", {
          class: "db-cs-btn is-primary",
          attrs: { type: "button" },
          dataset: { testid: "cs-convert-to-action-skill" },
          text: "⚡ 원클릭 실시간 액션 스킬(Q·1·2·3 슬롯)로 활성화",
          on: {
            click: () => {
              updateDatabaseRecord("skills", activeSkill.id, {
                actionSkill: {
                  kind: "melee",
                  damage: Math.max(12, activeSkill.power || 18),
                  range: 2,
                  cooldownMs: 1800,
                },
              });
              toast(`「${activeSkill.name}」을 실시간 액션 슬롯 호환 스킬로 전환했습니다`, "ok");
              rerender();
            },
          },
        })
      : null;

    itemEditorCard = el("section", {
      class: "db-cs-card",
      children: [
        el("div", {
          class: "db-cs-card-head",
          children: [
            el("h3", { class: "db-cs-card-title", text: `${activeSkill.name} — 액션 슬롯 · 타격칸 판정` }),
            dbJumpBtn,
          ],
        }),
        ...(convertBtn ? [convertBtn] : []),
        el("div", { class: "db-cs-form-grid", children: actionSkillFields(activeSkill, rerender) }),
      ],
    });
  } else {
    itemEditorCard = el("div", { class: "db-cs-card", text: "편집할 무기나 스킬이 없습니다." });
  }

  const centerPane = el("div", {
    class: "db-cs-pane-center",
    children: [
      el("div", {
        class: "db-cs-dark-stage",
        children: [
          el("div", {
            class: "db-cs-slider-head",
            children: [
              el("strong", {
                text: mode === "weapons"
                  ? `${activeWeapon?.name ?? "무기"} — 실시간 스윙 호 · 판정 반경 샌드박스`
                  : `${activeSkill?.name ?? "스킬"} — 5×5 타격칸 격자 미리보기`,
              }),
              pulseBtn,
            ],
          }),
          sandboxCanvas,
        ],
      }),
      timelineCard,
      itemEditorCard,
    ],
  });

  // ── Right Pane: Docked Global F8 Game-Feel Sliders ──
  const patchGlobalFeel = (patch: Partial<SystemActionCombat>): void => {
    recordProjectSnapshot();
    store.update((draft) => {
      const merged: SystemActionCombat = {
        ...(draft.system.actionCombat ?? { enabled: true }),
        enabled: true,
        feelPreset: "custom",
        ...patch,
      };
      draft.system.actionCombat = normalizeActionCombatConfig(merged) ?? { enabled: true };
    }, { scope: "system", label: "전투 스튜디오 손맛 튜닝" });
    rerender();
  };

  const makeSlider = (
    label: string,
    unit: string,
    val: number,
    min: number,
    max: number,
    step: number,
    onCommit: (next: number) => void,
  ): HTMLElement => {
    const valEl = el("strong", { text: `${val}${unit}` });
    const input = el("input", {
      attrs: { type: "range", min: String(min), max: String(max), step: String(step), value: String(val) },
    }) as HTMLInputElement;
    input.addEventListener("input", () => {
      valEl.textContent = `${input.value}${unit}`;
    });
    input.addEventListener("change", () => {
      onCommit(Number(input.value));
    });
    return el("div", {
      class: "db-cs-slider-row",
      children: [
        el("div", { class: "db-cs-slider-head", children: [el("span", { text: label }), valEl] }),
        input,
      ],
    });
  };

  const presetOptions: readonly { readonly id: ActionFeelPresetId; readonly name: string }[] = [
    { id: "arcade", name: `${ACTION_FEEL_PRESETS.arcade.label}` },
    { id: "standard", name: `${ACTION_FEEL_PRESETS.standard.label}` },
    { id: "heavy", name: `${ACTION_FEEL_PRESETS.heavy.label}` },
    { id: "custom", name: "커스텀 · 세부 수치 조율" },
  ];

  const rulesetOptions: readonly { readonly id: ActionCombatRuleset; readonly name: string }[] = [
    { id: "arcade", name: "⚡ 경쾌 아케이드 (젤다풍)" },
    { id: "soulslike", name: "🔥 소울라이크 하드코어" },
  ];

  const telegraphOptions: readonly { readonly id: ActionTelegraphStyle; readonly name: string }[] = [
    { id: "spriteTell", name: "도트 예비동작 · 안광 (장판 제거)" },
    { id: "floor", name: "바닥 예고 장판 (표준)" },
  ];

  const rightPane = el("aside", {
    class: "db-cs-pane-right",
    dataset: { testid: "cs-f8-feel-dock" },
    children: [
      el("div", {
        class: "db-cs-pane-right-head",
        children: [
          el("strong", { text: "전역 손맛 · F8 동기화" }),
          el("span", {
            class: `db-cs-badge ${cfg.ruleset === "soulslike" ? "is-danger" : ""}`,
            text: cfg.ruleset === "soulslike" ? "소울라이크" : "정본 직결",
          }),
        ],
      }),
      selectField("액션 물리 룰셋", "db-cs-action-ruleset", cfg.ruleset, rulesetOptions, (val) => {
        const nextRuleset = val as ActionCombatRuleset;
        recordProjectSnapshot();
        store.update((draft) => {
          draft.system.actionCombat = applyActionRuleset(draft.system.actionCombat, nextRuleset);
        }, { scope: "system", label: `액션 물리 룰셋 변경: ${nextRuleset}` });
        rerender();
      }),
      selectField("손맛 프리셋", "db-cs-feel-preset", cfg.feelPreset, presetOptions, (val) => {
        const presetId = val as ActionFeelPresetId;
        if (presetId === "custom") return;
        recordProjectSnapshot();
        store.update((draft) => {
          draft.system.actionCombat = applyActionFeelPreset(draft.system.actionCombat, presetId);
        }, { scope: "system", label: "손맛 프리셋 변경" });
        rerender();
      }),
      makeSlider("기본 스윙 주기", " ms", cfg.swingCooldownMs, 120, 700, 10, (swingCooldownMs) => patchGlobalFeel({ swingCooldownMs })),
      makeSlider("타격 역경직 (Hitstop)", " ms", cfg.hitstopMs, 0, 220, 5, (hitstopMs) => patchGlobalFeel({ hitstopMs })),
      makeSlider("화면 진동 (Shake)", " %", cfg.cameraShakePercent, 0, 250, 5, (cameraShakePercent) => patchGlobalFeel({ cameraShakePercent })),
      makeSlider("패링 허용창", " ms", cfg.parryWindowMs, 50, 320, 5, (parryWindowMs) => patchGlobalFeel({ parryWindowMs })),
      makeSlider("패링 카운터 배율", " ×", cfg.counterMultiplier, 1, 3, 0.05, (counterMultiplier) => patchGlobalFeel({ counterMultiplier })),
      makeSlider("회피 무적 (i-frame)", " ms", cfg.dodgeIframesMs, 80, 600, 10, (dodgeIframesMs) => patchGlobalFeel({ dodgeIframesMs })),
      makeSlider("초당 스태미나 회복", " /초", cfg.staminaRegenPerSec, 5, 60, 1, (staminaRegenPerSec) => patchGlobalFeel({ staminaRegenPerSec })),
      ...(cfg.ruleset === "soulslike"
        ? [
            makeSlider("구르기 후딜 (롤캐치)", " ms", cfg.dodgeRecoveryMs, 0, 450, 10, (dodgeRecoveryMs) => patchGlobalFeel({ dodgeRecoveryMs })),
            makeSlider("스태미나 리젠 지연", " ms", cfg.staminaRegenDelayMs, 0, 1800, 50, (staminaRegenDelayMs) => patchGlobalFeel({ staminaRegenDelayMs })),
            makeSlider("방패 기본 안정도", " %", cfg.guardStability, 0, 85, 5, (guardStability) => patchGlobalFeel({ guardStability })),
            makeSlider("에스트 병 충전 (H)", " 회", cfg.estusMaxCharges, 0, 12, 1, (estusMaxCharges) => patchGlobalFeel({ estusMaxCharges })),
            selectField("적 공격 예고 방식", "db-cs-telegraph-style", cfg.telegraphStyle, telegraphOptions, (val) => {
              patchGlobalFeel({ telegraphStyle: val as ActionTelegraphStyle });
            }),
            toggleSwitch("전투 중 메뉴 노포즈 (시간 흐름)", "db-cs-feel-nopause", cfg.noCombatPause, (noCombatPause) => {
              patchGlobalFeel({ noCombatPause });
            }),
            toggleSwitch("화톳불 부활 & 혈흔 회수 루프", "db-cs-feel-bonfire", cfg.bonfireRespawn, (bonfireRespawn) => {
              patchGlobalFeel({ bonfireRespawn });
            }),
          ]
        : []),
      toggleSwitch("동료 AI 동행 참전 (V 교대)", "db-cs-feel-allies", rawAc?.allies === true, (allies) => {
        recordProjectSnapshot();
        store.update((draft) => {
          draft.system.actionCombat = {
            ...(draft.system.actionCombat ?? { enabled: true }),
            enabled: true,
            ...(allies ? { allies: true } : { allies: undefined }),
          };
        }, { scope: "system", label: "동료 AI 참전 전환" });
        rerender();
      }),
      toggleSwitch("1px 서브타일 자유 이동·모서리 활주 (끄면 16px 격자)", "db-cs-feel-subtile", cfg.subtileMovement, (subtileMovement) => {
        recordProjectSnapshot();
        store.update((draft) => {
          draft.system.actionCombat = {
            ...(draft.system.actionCombat ?? { enabled: true }),
            enabled: true,
            ...(subtileMovement
              ? { subtileMovement: undefined, fourWayMovement: undefined }
              : { subtileMovement: false }),
          };
        }, { scope: "system", label: "서브타일 자유 이동 전환" });
        rerender();
      }),
      toggleSwitch("4방향 고정 이동 (끄면 8방향)", "db-cs-feel-fourway", cfg.fourWayMovement, (fourWayMovement) => {
        recordProjectSnapshot();
        store.update((draft) => {
          draft.system.actionCombat = {
            ...(draft.system.actionCombat ?? { enabled: true }),
            enabled: true,
            ...(fourWayMovement ? { fourWayMovement: true } : { fourWayMovement: undefined }),
          };
        }, { scope: "system", label: "이동 방향 전환" });
        rerender();
      }),
    ],
  });

  host.replaceChildren(
    el("div", { class: "db-cs-three-pane", children: [leftPane, centerPane, rightPane] }),
  );
}
