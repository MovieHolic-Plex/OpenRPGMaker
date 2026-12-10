/**
 * 자료집 「전투 화면」 탭 — 보편적이고 컴팩트한 1스크린 3카드 구성.
 *
 * 1. 전투 방식: 측면 파티 / 몬스터 대치(화면과 규칙을 함께 정한다).
 * 2. 화면 분위기: 카테고리 탭별 1줄 4종 프리셋 + 카드 내부 접이식 「배치 · 창 · 색 직접 조절」(6축 + HUD 3토글).
 * 3. 전투 감각: 타격감 · 전투 속도 · 승리 연출 3항목(바꾸면 오른쪽 실시간 미리보기에서 바로 재생).
 * 연계기 전용 연출(컷인·효과·해금 알림)은 「스킬 › 연계기」 탭으로 옮겼다.
 * 오른쪽(좁은 화면은 위)에 실시간 전투 미리보기 + 「전투 테스트」 버튼이 붙는다.
 */
import { recordProjectSnapshot } from "@/editor/mapEditHistory";
import { createBattleScreenPreview, type BattleScreenPreview } from "@/editor/panels/battleScreenPreview";
import type { BattlePreviewScene } from "@/editor/panels/battleScreenPreviewDemo";
import { refreshDatabaseRailFold } from "@/editor/panels/database";
import { battleLookFields, openLookBattleTest } from "@/editor/panels/databaseBattleLook";
import { battleStudioHeading } from "@/editor/panels/databaseBattleStudio";
import {
  overlaySpritesOnFieldCommandArena,
  renderActionBattleArenaPreview,
  renderBattleMethodVisualThumb,
  renderBattleStageVisualThumb,
} from "@/editor/panels/databaseBattleVisualCards";
import { field, numberField, selectField, toggleSwitch } from "@/editor/panels/databaseControls";
import { sectionCard } from "@/editor/panels/databaseWorkspace";
import {
  ACTION_FEEL_PRESETS,
  applyActionFeelPreset,
  normalizeActionCombatConfig,
  resolveActionCombatConfig,
} from "@/project/actionCombat";
import {
  applyFieldCommandPreset,
  FIELD_COMMAND_PRESET_DESCRIPTIONS,
  FIELD_COMMAND_PRESET_LABELS,
  FIELD_COMMAND_PRESETS,
  normalizeFieldCommandConfig,
  resolveFieldCommandConfig,
  type ResolvedFieldCommandConfig,
} from "@/project/fieldCommandCombat";
import { BATTLE_FANFARE_STYLES, BATTLE_FANFARE_STYLE_LABELS, isBattleFanfareStyle, normalizeBattleFanfare, resolveBattleFanfare, type BattleFanfareSettings } from "@/project/battleFanfare";
import { BATTLE_HIT_FEEL_DESCRIPTIONS, BATTLE_HIT_FEEL_IDS, BATTLE_HIT_FEEL_LABELS, DEFAULT_BATTLE_HIT_FEEL, resolveBattleHitFeel } from "@/project/battleHitFeel";
import {
  applyBattleMethod,
  BATTLE_METHOD_LABELS,
  BATTLE_STAGE_LABELS,
  BATTLE_STAGE_METHODS,
  battleMethodOf,
  battleStageOf,
  type BattleMethod,
  type BattleStageKind,
} from "@/project/battleMethod";
import { BATTLE_PACES, BATTLE_PACE_LABELS, normalizeBattleStaging, resolveBattleStaging, type BattlePace, type BattleStagingSettings } from "@/project/battleStaging";
import { store } from "@/project/store";
import type { Project } from "@/project/types";
import { el } from "@/util/dom";

const BATTLE_STAGE_HELP: Readonly<Record<BattleStageKind, string>> = {
  stage: "적과 마주치면 전용 전투 배경으로 화면이 전환됩니다 · 무대 배틀러 시트 사용",
  field: "화면 전환 없이 걷던 맵 위에서 곧바로 싸웁니다 · 4방향 필드 보행 칩셋 공용",
};

const BATTLE_METHOD_HELP: Readonly<Record<BattleMethod, string>> = {
  side: "파티와 적이 좌우 대열로 마주 보고 싸우는 표준 턴제·ATB 전투",
  monster: "내 몬스터 1마리와 상대가 대결하는 상성·포획 턴제 전투",
  fieldCommand: "맵 위에서 반경 이동·직선 관통·엄폐·2/3인 공간 합체기로 싸우는 전술 전투",
  action: "동일한 4방향 필드 보행 칩셋으로 맵 위에서 직접 무기 스윙·투사체·회피로 싸우는 실시간 액션",
};

/** 탭 하나에 미리보기 하나 — 설정을 바꿔 탭이 다시 그려져도 같은 미리보기를 새 틀에 다시 붙인다. */
const previews = new WeakMap<HTMLElement, BattleScreenPreview>();
let currentPreview: BattleScreenPreview | undefined;

function previewFor(host: HTMLElement): BattleScreenPreview {
  const existing = previews.get(host);
  if (existing && !existing.isDisposed()) return existing;
  const created = createBattleScreenPreview("idle", {
    onTestBattle: () => void openLookBattleTest(store.getCurrent().system.initialTroopId),
  });
  previews.set(host, created);
  return created;
}

/** 시스템 설정을 저장하고, 그 설정이 보이는 미리보기 장면을 처음부터 다시 돌린다. */
function updateSystem(mutator: (draft: Project) => void, scene: BattlePreviewScene = "idle"): void {
  recordProjectSnapshot();
  store.update(mutator, { scope: "system", label: "전투 화면 편집" });
  currentPreview?.replay(scene);
}

function saveStagingSetting(patch: Partial<BattleStagingSettings>, scene: BattlePreviewScene): void {
  updateSystem((draft) => {
    const next = normalizeBattleStaging({ ...resolveBattleStaging(draft.system.battleStaging), ...patch });
    if (next) draft.system.battleStaging = next;
    else delete draft.system.battleStaging;
  }, scene);
}

function saveFanfareSetting(patch: Partial<BattleFanfareSettings>): void {
  updateSystem((draft) => {
    const next = normalizeBattleFanfare({ ...resolveBattleFanfare(draft.system.battleFanfare), ...patch });
    if (next) draft.system.battleFanfare = next;
    else delete draft.system.battleFanfare;
  }, "result");
}

function battleSpaceCard(project: Project, host: HTMLElement, rerender: () => void): HTMLElement {
  const currentStage = battleStageOf(project);
  const stages: readonly BattleStageKind[] = ["stage", "field"];
  const buttons = stages.map((stage) => {
    const active = stage === currentStage;
    const thumb = renderBattleStageVisualThumb(stage, project);
    thumb.style.marginBottom = "6px";
    return el("button", {
      class: `db-battle-method-option${active ? " active" : ""}`,
      attrs: { type: "button", "aria-pressed": String(active) },
      dataset: { testid: `db-battle-space-${stage}` },
      children: [
        thumb,
        el("strong", { text: BATTLE_STAGE_LABELS[stage] }),
        el("small", { text: BATTLE_STAGE_HELP[stage] }),
      ],
      on: {
        click: () => {
          if (active) return;
          const nextMethod: BattleMethod = stage === "field"
            ? "fieldCommand"
            : (project.system.battleModel === "gen1" ? "monster" : "side");
          updateSystem((draft) => applyBattleMethod(draft, nextMethod), "idle");
          refreshDatabaseRailFold(host);
          rerender();
        },
      },
    });
  });

  return sectionCard({
    title: "교전 공간 — 어디서 싸우나요?",
    hint: "전용 무대로 전환해 싸울지, 걷던 타일맵 위에서 4방향 필드 보행 칩셋으로 곧바로 싸울지 대개념을 정합니다",
    testid: "db-battle-space-card",
    children: [
      el("div", {
        class: "db-battle-method-options",
        attrs: { role: "group", "aria-label": "교전 공간" },
        children: buttons,
      }),
    ],
  });
}

function battleMethodCard(project: Project, host: HTMLElement, rerender: () => void): HTMLElement {
  const current = battleMethodOf(project);
  const currentStage = battleStageOf(project);
  const methods = BATTLE_STAGE_METHODS[currentStage];
  const rulesMismatch = (current === "monster") !== (project.system.battleModel === "gen1");
  const options = methods.map((method) => {
    return el("button", {
      class: `db-battle-method-option${method === current ? " active" : ""}`,
      attrs: { type: "button", role: "radio", "aria-checked": String(method === current) },
      dataset: { testid: `db-battle-method-${method}` },
      children: [
        renderBattleMethodVisualThumb(method, project),
        el("strong", { text: BATTLE_METHOD_LABELS[method] }),
        el("small", { text: BATTLE_METHOD_HELP[method] }),
      ],
      on: {
        click: () => {
          if (method === current && !rulesMismatch) return;
          updateSystem((draft) => {
            applyBattleMethod(draft, method);
            if (method === "action" && !Object.values(draft.maps).some((m) => m.actionCombat === true)) {
              const startMap = draft.maps[draft.startMapId];
              if (startMap) startMap.actionCombat = true;
            }
          }, "idle");
          refreshDatabaseRailFold(host);
          rerender();
        },
      },
    });
  });
  const notes: HTMLElement[] = [];
  if (rulesMismatch) {
    notes.push(el("p", {
      class: "db-ws-usage",
      dataset: { testid: "db-battle-method-rules-mismatch" },
      text: `화면과 규칙이 어긋나 있습니다(화면: ${BATTLE_METHOD_LABELS[current]}, 규칙: ${project.system.battleModel === "gen1" ? "몬스터 대치 규칙" : "표준 턴제 규칙"}). 방식을 다시 누르면 맞춰집니다.`,
    }));
  }
  return sectionCard({
    title: "1. 전투 방식 — 어떻게 조작하나요?",
    hint: currentStage === "field"
      ? "두 현장 전투 모두 동일한 4방향 필드 보행 칩셋을 공용으로 쓰며, 조작 규칙(전술 커맨드 vs 실시간 타격)만 다릅니다"
      : "무대 전환 전투의 대열과 진행 규칙을 고릅니다",
    testid: "db-battle-method-card",
    children: [
      el("div", { class: "db-battle-method-options", attrs: { role: "radiogroup", "aria-label": "전투 방식" }, children: options }),
      ...notes,
    ],
  });
}

function actionCombatRulesCard(project: Project, rerender: () => void): HTMLElement {
  const cfg = resolveActionCombatConfig(project);
  const raw = project.system.actionCombat;
  const presetOptions = [
    { id: "arcade", name: ACTION_FEEL_PRESETS.arcade.label },
    { id: "standard", name: ACTION_FEEL_PRESETS.standard.label },
    { id: "heavy", name: ACTION_FEEL_PRESETS.heavy.label },
    { id: "custom", name: "커스텀 · 세부 수치 직접 조율" },
  ];
  const patchCustomNumber = (patch: Partial<import("@/project/types").SystemActionCombat>, needsRerender = false): void => {
    updateSystem((draft) => {
      draft.system.actionCombat = normalizeActionCombatConfig({
        ...(draft.system.actionCombat ?? {}),
        enabled: true,
        feelPreset: "custom",
        ...patch,
      });
    }, "idle");
    if (needsRerender) rerender();
  };
  const presetDesc = cfg.feelPreset !== "custom"
    ? ACTION_FEEL_PRESETS[cfg.feelPreset].summary
    : "개별 타격 역경직·패링 허용창·화면 진동을 직접 조율 중입니다. 테스트 실행 중 [손맛 튜너 · F8]에서도 동일 항목을 실시간 조절할 수 있습니다.";

  return sectionCard({
    title: "2. 실시간 액션 규칙 & 손맛(Game Feel) 튜닝",
    hint: "원클릭 손맛 프리셋으로 전체 호흡을 고르거나 역경직·패링 허용창·화면 진동을 조율합니다 (테스트 실행 중 F8 실시간 튜너와 1:1 동기화)",
    testid: "db-action-combat-card",
    children: [
      selectField("손맛 프리셋", "db-field-system-ac-feel-preset", cfg.feelPreset, presetOptions, (value) => {
        if (value === "arcade" || value === "standard" || value === "heavy") {
          updateSystem((draft) => {
            draft.system.actionCombat = applyActionFeelPreset(draft.system.actionCombat, value);
          }, "idle");
          rerender();
        } else {
          patchCustomNumber({}, true);
        }
      }),
      el("p", { class: "db-ws-usage", text: presetDesc }),
      el("div", {
        class: "db-battle-feel-grid",
        children: [
          numberField("스윙 주기(ms)", "db-field-system-ac-swing", cfg.swingCooldownMs, (swingCooldownMs) => {
            patchCustomNumber({ swingCooldownMs }, true);
          }, { min: 50, max: 5000 }),
          numberField("타격 역경직(ms)", "db-field-system-ac-hitstop", cfg.hitstopMs, (hitstopMs) => {
            patchCustomNumber({ hitstopMs }, true);
          }, { min: 0, max: 250 }),
          numberField("화면 진동(%)", "db-field-system-ac-shake", cfg.cameraShakePercent, (cameraShakePercent) => {
            patchCustomNumber({ cameraShakePercent });
          }, { min: 0, max: 300 }),
          numberField("패링 허용창(ms)", "db-field-system-ac-parry-window", cfg.parryWindowMs, (parryWindowMs) => {
            patchCustomNumber({ parryWindowMs }, true);
          }, { min: 40, max: 500 }),
          numberField("카운터 배율(×)", "db-field-system-ac-counter-mult", cfg.counterMultiplier, (counterMultiplier) => {
            patchCustomNumber({ counterMultiplier });
          }, { min: 1, max: 4, step: 0.05 }),
          numberField("넉백 배율(×)", "db-field-system-ac-knockback", cfg.knockbackScale, (knockbackScale) => {
            patchCustomNumber({ knockbackScale });
          }, { min: 0, max: 2.5, step: 0.05 }),
          numberField("회피 무적(ms)", "db-field-system-ac-dodge", cfg.dodgeIframesMs, (dodgeIframesMs) => {
            patchCustomNumber({ dodgeIframesMs });
          }, { min: 0, max: 3000 }),
          numberField("피격 무적(ms)", "db-field-system-ac-iframes", cfg.playerIframesMs, (playerIframesMs) => {
            patchCustomNumber({ playerIframesMs });
          }, { min: 0, max: 10000 }),
          numberField("스태미나 회복(/초)", "db-field-system-ac-stamina-regen", cfg.staminaRegenPerSec, (staminaRegenPerSec) => {
            patchCustomNumber({ staminaRegenPerSec });
          }, { min: 1, max: 100 }),
          numberField("평타 스태미나 소모", "db-field-system-ac-swing-cost", cfg.swingStaminaCost, (swingStaminaCost) => {
            patchCustomNumber({ swingStaminaCost });
          }, { min: 0, max: 50 }),
        ],
      }),
      toggleSwitch("파티 동료 AI 실시간 동행 참전 (V 키 조작 교대)", "db-field-system-ac-allies", raw?.allies === true, (allies) => {
        updateSystem((draft) => {
          draft.system.actionCombat = { ...(draft.system.actionCombat ?? { enabled: true }), enabled: true, ...(allies ? { allies: true } : { allies: undefined }) };
        }, "idle");
        rerender();
      }),
      toggleSwitch("4방향 격자 고정 이동 (끄면 8방향 대각선 이동)", "db-field-system-ac-fourway", cfg.fourWayMovement, (fourWayMovement) => {
        updateSystem((draft) => {
          draft.system.actionCombat = { ...(draft.system.actionCombat ?? { enabled: true }), enabled: true, ...(fourWayMovement ? { fourWayMovement: true } : { fourWayMovement: undefined }) };
        }, "idle");
        rerender();
      }),
    ],
  });
}

function hitFeelField(project: Project): HTMLElement {
  const select = el("select", {
    dataset: { testid: "db-field-system-battle-hit-feel" },
  });
  for (const id of BATTLE_HIT_FEEL_IDS) {
    select.append(el("option", { text: BATTLE_HIT_FEEL_LABELS[id], attrs: { value: id } }));
  }
  select.value = resolveBattleHitFeel(project.system.battleHitFeel);
  select.title = BATTLE_HIT_FEEL_DESCRIPTIONS[resolveBattleHitFeel(select.value)];
  select.addEventListener("change", () => {
    const next = resolveBattleHitFeel(select.value);
    select.title = BATTLE_HIT_FEEL_DESCRIPTIONS[next];
    updateSystem((draft) => {
      if (next === DEFAULT_BATTLE_HIT_FEEL) delete draft.system.battleHitFeel;
      else draft.system.battleHitFeel = next;
    }, "hit");
  });
  return field("타격감", select);
}

/** 3. 전투 감각 — 보편 핵심 3항목(타격감 · 전투 속도 · 승리 연출). */
function battleFeelCard(project: Project): HTMLElement {
  const staging = resolveBattleStaging(project.system.battleStaging);
  const fanfare = resolveBattleFanfare(project.system.battleFanfare);
  return sectionCard({
    title: "3. 전투 감각",
    hint: "바꾸면 오른쪽 미리보기에서 바로 재생됩니다",
    testid: "db-battle-staging-card",
    children: [
      el("div", {
        class: "db-battle-feel-grid",
        children: [
          hitFeelField(project),
          selectField("전투 속도", "db-battle-staging-pace", staging.pace, BATTLE_PACES.map((id) => ({ id, name: BATTLE_PACE_LABELS[id] })), (value) => saveStagingSetting({ pace: value as BattlePace }, "attack")),
          selectField("승리 연출", "db-battle-fanfare-style", fanfare.style, BATTLE_FANFARE_STYLES.map((id) => ({ id, name: BATTLE_FANFARE_STYLE_LABELS[id] })), (value) => {
            if (isBattleFanfareStyle(value)) saveFanfareSetting({ style: value });
          }),
        ],
      }),
      toggleSwitch("승리 소리", "db-battle-fanfare-sound", fanfare.sound, (checked) => saveFanfareSetting({ sound: checked })),
    ],
  });
}

function fieldCommandCard(project: Project, rerender: () => void): HTMLElement {
  const cfg = resolveFieldCommandConfig(project);
  const presetOptions = FIELD_COMMAND_PRESETS.map((preset) =>
    el("button", {
      class: `db-battle-method-option${cfg.preset === preset ? " active" : ""}`,
      attrs: { type: "button", role: "radio", "aria-checked": String(cfg.preset === preset) },
      dataset: { testid: `db-field-command-preset-${preset}` },
      children: [
        el("strong", { text: FIELD_COMMAND_PRESET_LABELS[preset] }),
        el("small", { text: FIELD_COMMAND_PRESET_DESCRIPTIONS[preset] }),
      ],
      on: {
        click: () => {
          updateSystem((draft) => {
            draft.system.fieldCommand = applyFieldCommandPreset(preset);
          }, "idle");
          rerender();
        },
      },
    }),
  );

  const flow = project.system.battleFlow === "strict" ? "strict" : "gauge";
  const controls: HTMLElement[] = [
    el("div", {
      class: "db-battle-method-options",
      attrs: { role: "radiogroup", "aria-label": "현장 커맨드 전투 프리셋" },
      children: presetOptions,
    }),
    el("div", {
      class: "db-battle-feel-grid",
      children: [
        selectField(
          "턴 흐름",
          "db-field-system-fc-flow",
          flow,
          [
            { id: "gauge", name: "실시간 게이지 (ATB)" },
            { id: "strict", name: "차례 정지 (턴제)" },
          ],
          (value) => {
            updateSystem((draft) => {
              draft.system.battleFlow = value === "strict" ? "strict" : "gauge";
            }, "idle");
            rerender();
          },
        ),
        numberField("턴당 이동 반경(칸)", "db-field-system-fc-move-radius", cfg.moveRadiusTiles, (moveRadiusTiles) => {
          updateSystem((draft) => {
            const base = resolveFieldCommandConfig(draft);
            draft.system.fieldCommand = normalizeFieldCommandConfig({ ...base, enabled: true, moveRadiusTiles });
          }, "idle");
          rerender();
        }, { min: 0, max: 8 }),
        numberField("적 전술 배회(칸)", "db-field-system-fc-roam", cfg.enemyRoamRadius, (enemyRoamRadius) => {
          updateSystem((draft) => {
            const base = resolveFieldCommandConfig(draft);
            draft.system.fieldCommand = normalizeFieldCommandConfig({ ...base, enabled: true, enemyRoamRadius });
          }, "idle");
          rerender();
        }, { min: 0, max: 4 }),
      ],
    }),
    toggleSwitch("지형 엄폐 · 벽 격돌 보너스 · 수면 감전 연쇄", "db-field-system-fc-terrain", cfg.terrainPhysics, (terrainPhysics) => {
      updateSystem((draft) => {
        const base = resolveFieldCommandConfig(draft);
        draft.system.fieldCommand = normalizeFieldCommandConfig({
          ...base,
          enabled: true,
          terrainPhysics,
          waterChainLightning: terrainPhysics ? true : base.waterChainLightning,
        });
      }, "idle");
      rerender();
    }),
  ];

  if (cfg.terrainPhysics) {
    controls.push(
      el("div", {
        class: "db-battle-feel-grid",
        children: [
          numberField("벽 격돌 보너스(%)", "db-field-system-fc-wall-bonus", cfg.wallSlamBonusPercent, (wallSlamBonusPercent) => {
            updateSystem((draft) => {
              const base = resolveFieldCommandConfig(draft);
              draft.system.fieldCommand = normalizeFieldCommandConfig({ ...base, enabled: true, wallSlamBonusPercent });
            }, "idle");
          }, { min: 0, max: 200 }),
          toggleSwitch("수면 감전 연쇄", "db-field-system-fc-water-chain", cfg.waterChainLightning, (waterChainLightning) => {
            updateSystem((draft) => {
              const base = resolveFieldCommandConfig(draft);
              draft.system.fieldCommand = normalizeFieldCommandConfig({ ...base, enabled: true, waterChainLightning });
            }, "idle");
            rerender();
          }),
          numberField("용암 화상 비율(%)", "db-field-system-fc-lava", cfg.lavaHazardPercent, (lavaHazardPercent) => {
            updateSystem((draft) => {
              const base = resolveFieldCommandConfig(draft);
              draft.system.fieldCommand = normalizeFieldCommandConfig({ ...base, enabled: true, lavaHazardPercent });
            }, "idle");
          }, { min: 0, max: 90 }),
        ],
      }),
    );
  }

  return sectionCard({
    title: "2. 현장 전술 규칙",
    hint: "맵 위 산개 · 공간 도형 · 지형 엄폐 · 합체기 각도를 제어합니다 (특정 맵 예외는 맵 속성에서 지정)",
    testid: "db-field-command-card",
    children: controls,
  });
}

function drawFieldArenaCanvas(canvas: HTMLCanvasElement, cfg: ResolvedFieldCommandConfig): void {
  const cols = 16;
  const rows = 11;
  const cell = 20;
  canvas.width = cols * cell;
  canvas.height = rows * cell;
  const ctx = canvas.getContext("2d");
  if (!ctx) return;

  // 16px 전술 필드 바닥
  for (let y = 0; y < rows; y += 1) {
    for (let x = 0; x < cols; x += 1) {
      ctx.fillStyle = (x + y) % 2 === 0 ? "#1f3327" : "#243b2d";
      ctx.fillRect(x * cell, y * cell, cell, cell);
    }
  }
  // 수면 지대 (수면 감전 시뮬레이션)
  for (let y = 2; y <= 5; y += 1) {
    for (let x = 10; x <= 13; x += 1) {
      ctx.fillStyle = cfg.terrainPhysics && cfg.waterChainLightning ? "#1d4ed8" : "#1e3a5f";
      ctx.fillRect(x * cell + 1, y * cell + 1, cell - 2, cell - 2);
    }
  }
  // 엄폐 바위 기둥 (지형 엄폐 시뮬레이션)
  const pillar = { x: 7, y: 5 };
  ctx.fillStyle = "#64748b";
  ctx.fillRect(pillar.x * cell + 2, pillar.y * cell + 2, cell - 4, cell - 4);
  ctx.strokeStyle = "#cbd5e1";
  ctx.lineWidth = 1.5;
  ctx.strokeRect(pillar.x * cell + 2, pillar.y * cell + 2, cell - 4, cell - 4);

  // 격자선
  ctx.strokeStyle = "rgba(255,255,255,0.07)";
  ctx.lineWidth = 1;
  for (let x = 0; x <= cols; x += 1) {
    ctx.beginPath(); ctx.moveTo(x * cell, 0); ctx.lineTo(x * cell, canvas.height); ctx.stroke();
  }
  for (let y = 0; y <= rows; y += 1) {
    ctx.beginPath(); ctx.moveTo(0, y * cell); ctx.lineTo(canvas.width, y * cell); ctx.stroke();
  }

  const lead = { x: 4.5 * cell, y: 7.5 * cell };
  const ally2 = { x: 3.5 * cell, y: 4.5 * cell };
  const ally3 = { x: 6.5 * cell, y: 8.5 * cell };

  // 이동 반경 원
  if (cfg.moveRadiusTiles > 0) {
    ctx.save();
    ctx.beginPath();
    ctx.arc(lead.x, lead.y, Math.min(4.2, cfg.moveRadiusTiles) * cell, 0, Math.PI * 2);
    ctx.fillStyle = "rgba(56, 189, 248, 0.14)";
    ctx.fill();
    ctx.setLineDash([4, 3]);
    ctx.strokeStyle = "rgba(56, 189, 248, 0.8)";
    ctx.lineWidth = 1.5;
    ctx.stroke();
    ctx.restore();
  }

  // 삼각 합체기 결계 프리뷰
  ctx.save();
  ctx.beginPath();
  ctx.moveTo(lead.x, lead.y);
  ctx.lineTo(ally2.x, ally2.y);
  ctx.lineTo(ally3.x, ally3.y);
  ctx.closePath();
  ctx.fillStyle = "rgba(250, 204, 21, 0.14)";
  ctx.fill();
  ctx.strokeStyle = "rgba(250, 204, 21, 0.72)";
  ctx.lineWidth = 1.5;
  ctx.stroke();
  ctx.restore();

  // 시야 엄폐 그림자 vs 관통 레이
  if (cfg.terrainPhysics) {
    ctx.save();
    ctx.beginPath();
    ctx.moveTo((pillar.x + 1) * cell, pillar.y * cell);
    ctx.lineTo(cols * cell, (pillar.y - 2) * cell);
    ctx.lineTo(cols * cell, (pillar.y + 3) * cell);
    ctx.lineTo((pillar.x + 1) * cell, (pillar.y + 1) * cell);
    ctx.closePath();
    ctx.fillStyle = "rgba(15, 23, 42, 0.45)";
    ctx.fill();
    ctx.restore();
  }

  // 수면 감전 스파크 표시
  if (cfg.terrainPhysics && cfg.waterChainLightning) {
    ctx.save();
    ctx.strokeStyle = "#fde047";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(10.5 * cell, 3.5 * cell);
    ctx.lineTo(11.6 * cell, 2.9 * cell);
    ctx.lineTo(12.2 * cell, 4.3 * cell);
    ctx.lineTo(13.3 * cell, 3.6 * cell);
    ctx.stroke();
    ctx.restore();
  }

  // 적 4방향 보행 칩 마커 (수면 적 2 + 거대보스 3×3)
  const bossLeft = 10 * cell + 2;
  const bossTop = 6 * cell + 2;
  ctx.fillStyle = "rgba(239, 68, 68, 0.26)";
  ctx.strokeStyle = "#fb923c";
  ctx.lineWidth = 1.6;
  ctx.fillRect(bossLeft, bossTop, 3 * cell - 4, 3 * cell - 4);
  ctx.strokeRect(bossLeft, bossTop, 3 * cell - 4, 3 * cell - 4);

  for (const foe of [{ x: 11.5 * cell, y: 3.5 * cell }, { x: 12.8 * cell, y: 4.5 * cell }]) {
    ctx.beginPath();
    ctx.arc(foe.x, foe.y, 6.5, 0, Math.PI * 2);
    ctx.fillStyle = "#f87171";
    ctx.fill();
    ctx.strokeStyle = "#fef2f2";
    ctx.lineWidth = 1.4;
    ctx.stroke();
  }

  // 아군 3인 마커
  for (const [idx, hero] of [lead, ally2, ally3].entries()) {
    ctx.beginPath();
    ctx.arc(hero.x, hero.y, 7, 0, Math.PI * 2);
    ctx.fillStyle = idx === 0 ? "#38bdf8" : "#34d399";
    ctx.fill();
    ctx.strokeStyle = "#ffffff";
    ctx.lineWidth = 1.6;
    ctx.stroke();
  }
}

function renderFieldBattleArenaPreview(project: Project): HTMLElement {
  const cfg = resolveFieldCommandConfig(project);
  const canvas = el("canvas", {
    dataset: { testid: "db-field-command-arena-preview" },
    attrs: { width: "320", height: "220", "aria-label": "현장 커맨드 전장 미리보기" },
  }) as HTMLCanvasElement;
  canvas.style.width = "100%";
  canvas.style.height = "auto";
  canvas.style.display = "block";
  canvas.style.borderRadius = "6px";
  canvas.style.imageRendering = "pixelated";
  drawFieldArenaCanvas(canvas, cfg);
  overlaySpritesOnFieldCommandArena(canvas);

  const summary = [
    FIELD_COMMAND_PRESET_LABELS[cfg.preset],
    cfg.moveRadiusTiles > 0 ? `이동 ${cfg.moveRadiusTiles}칸` : "제자리 도약형",
    cfg.terrainPhysics ? "엄폐·벽격돌·감전 활성" : "기본 지형",
  ].join(" · ");

  const testBtn = el("button", {
    class: "db-ws-btn db-ws-btn-primary",
    text: "전투 테스트",
    attrs: { type: "button" },
    dataset: { testid: "db-field-command-battle-test" },
    on: { click: () => void openLookBattleTest(store.getCurrent().system.initialTroopId) },
  });

  return sectionCard({
    title: "현장 커맨드 전장 미리보기",
    hint: summary,
    testid: "db-field-command-preview-card",
    children: [
      canvas,
      el("p", {
        class: "db-ws-usage",
        text: "파란 원 = 턴 이동 반경 · 노란 삼각형 = 3인 공간 합체기 · 회색 기둥 = 시야 엄폐물 · 모든 적은 실시간 액션과 동일한 공용 4방향 필드 보행 칩셋으로 교전합니다.",
      }),
      testBtn,
    ],
  });
}

export function renderBattleScreenTab(host: HTMLElement): void {
  const project = store.getCurrent();
  const method = battleMethodOf(project);
  const stage = battleStageOf(project);
  const fieldSpace = stage === "field";
  const rerender = (): void => {
    host.replaceChildren();
    renderBattleScreenTab(host);
  };
  const preview = previewFor(host);
  currentPreview = preview;
  const form = el("section", {
    class: "db-detail-form db-parity-form db-battle-studio-surface db-battle-screen-studio db-ws-studio",
    dataset: { testid: "db-detail-form", battleMethod: method, battleStage: stage },
  });
  const lookCard = sectionCard({
    title: "2. 화면 분위기",
    hint: "원하는 분위기를 고르면 오른쪽에 바로 반영됩니다",
    testid: "db-battle-look-card",
    children: battleLookFields(project, updateSystem, rerender),
  });
  lookCard.hidden = fieldSpace;
  if (fieldSpace) lookCard.style.display = "none";

  const stack = el("div", {
    class: "db-battle-screen-stack",
    children: [
      battleSpaceCard(project, host, rerender),
      battleMethodCard(project, host, rerender),
      ...(method === "fieldCommand" ? [fieldCommandCard(project, rerender)] : []),
      ...(method === "action" ? [actionCombatRulesCard(project, rerender)] : []),
      lookCard,
      battleFeelCard(project),
    ],
  });
  const asidePreview = method === "fieldCommand"
    ? renderFieldBattleArenaPreview(project)
    : method === "action"
      ? renderActionBattleArenaPreview(project)
      : preview.element;

  const studioBanner = el("div", {
    class: "db-cs-db-jump-banner",
    children: [
      el("div", {
        class: "db-cs-db-jump-text",
        children: [
          el("strong", { text: "⚔ 전투 스튜디오 (단일 프레임 + 모듈 착탈식 워크벤치) 분리 지원" }),
          el("span", { text: "주 전투 엔진, RTS 다진영 외교, 8×6 격자 SRPG 보조 모듈과 전 맵 전투 배정 매트릭스를 전용 스튜디오에서 통합 관리합니다." }),
        ],
      }),
      el("button", {
        class: "db-cs-btn is-primary",
        attrs: { type: "button" },
        dataset: { testid: "db-battle-screen-jump-combat-studio" },
        text: "⚔ 전투 스튜디오 (엔진 & 맵 배정표) 열기 ↗",
        on: {
          click: () => {
            void import("@/editor/panels/combatStudioModalLazy").then(({ openCombatStudioModalLazy }) => {
              openCombatStudioModalLazy({ section: "arch" });
            });
          },
        },
      }),
    ],
  });

  form.append(
    battleStudioHeading(
      "battleScreen",
      "전투 화면",
      fieldSpace
        ? "맵 현장 전투(현장 커맨드 · 실시간 액션)는 별도 전투 창 전환 없이 실제 맵 위에서 공용 4방향 보행 칩셋으로 싸웁니다."
        : "교전 공간과 세부 방식, 화면 분위기만 고르면 자료집 전체가 그 체계에 맞춰 정돈됩니다.",
    ),
    studioBanner,
    el("div", {
      class: "db-battle-screen-layout",
      children: [
        stack,
        el("aside", {
          class: "db-battle-screen-aside",
          children: [asidePreview],
        }),
      ],
    }),
  );
  host.append(form);
}
