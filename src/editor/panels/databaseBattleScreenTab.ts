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
  effectiveFieldCommandHudWindow,
  FIELD_COMMAND_COMMAND_LAYOUT_LABELS,
  FIELD_COMMAND_COMMAND_LAYOUTS,
  FIELD_COMMAND_DAMAGE_STYLE_LABELS,
  FIELD_COMMAND_DAMAGE_STYLES,
  FIELD_COMMAND_ENEMY_HUD_LABELS,
  FIELD_COMMAND_ENEMY_HUD_MODES,
  FIELD_COMMAND_FIELD_GUIDES,
  FIELD_COMMAND_FIELD_GUIDES_LABELS,
  FIELD_COMMAND_HUD_SKINS,
  FIELD_COMMAND_HUD_SKIN_SPECS,
  FIELD_COMMAND_HUD_WINDOW_LABELS,
  FIELD_COMMAND_HUD_WINDOWS,
  FIELD_COMMAND_PARTY_LAYOUT_LABELS,
  FIELD_COMMAND_PARTY_LAYOUTS,
  FIELD_COMMAND_PRESET_DESCRIPTIONS,
  FIELD_COMMAND_PRESET_LABELS,
  FIELD_COMMAND_PRESETS,
  isFieldCommandCommandLayout,
  isFieldCommandDamageStyle,
  isFieldCommandEnemyHudMode,
  isFieldCommandFieldGuides,
  isFieldCommandHudWindow,
  isFieldCommandPartyLayout,
  normalizeFieldCommandConfig,
  resolveFieldCommandConfig,
  selectFieldCommandHudSkin,
  type FieldCommandHudAxes,
  type ResolvedFieldCommandConfig,
} from "@/project/fieldCommandCombat";
import type { FieldCommandHudSkin, FieldCommandHudWindow } from "@/project/types";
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
import { REALTIME_ACTION_STUDIO_ENABLED } from "../../../electron/shared/realtimeAction";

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
  const methods = REALTIME_ACTION_STUDIO_ENABLED
    ? BATTLE_STAGE_METHODS[currentStage]
    : BATTLE_STAGE_METHODS[currentStage].filter((m) => m !== "action" || current === "action");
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
      ? (REALTIME_ACTION_STUDIO_ENABLED
        ? "두 현장 전투 모두 동일한 4방향 필드 보행 칩셋을 공용으로 쓰며, 조작 규칙(전술 커맨드 vs 실시간 타격)만 다릅니다"
        : "4방향 필드 보행 칩셋으로 실제 타일맵 위에서 반경 이동·지형 엄폐·공간 합체기를 구사하는 심리스 전술 커맨드 전투입니다")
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
            draft.system.fieldCommand = applyFieldCommandPreset(preset, draft.system.fieldCommand);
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

function hudWindowPalette(win: Exclude<FieldCommandHudWindow, "auto">): {
  readonly bg: string;
  readonly rim: string;
  readonly activeRim: string;
  readonly text: string;
  readonly hp: string;
  readonly time: string;
} {
  switch (win) {
    case "darkSteel":
      return { bg: "rgba(50, 56, 68, 0.96)", rim: "#b6c0d0", activeRim: "#f8fafc", text: "#f4f7fc", hp: "#f4f7fc", time: "#e2e8f0" };
    case "royalBlue":
      return { bg: "rgba(18, 42, 122, 0.94)", rim: "#f8fafc", activeRim: "#fde047", text: "#f8fafc", hp: "#86efac", time: "#38bdf8" };
    case "goldBevel":
      return { bg: "rgba(20, 27, 58, 0.94)", rim: "#baccf6", activeRim: "#f6c760", text: "#fef9e7", hp: "#4ade80", time: "#60a5fa" };
    case "parchment":
      return { bg: "rgba(238, 224, 194, 0.95)", rim: "#78532a", activeRim: "#b46914", text: "#2a1b0e", hp: "#166534", time: "#1d4eb0" };
    case "obsidian":
      return { bg: "rgba(12, 16, 28, 0.88)", rim: "#64748b", activeRim: "#67e8f9", text: "#f1f5f9", hp: "#4ade80", time: "#38bdf8" };
    case "popSlash":
      return { bg: "rgba(10, 10, 14, 0.96)", rim: "#fafafa", activeRim: "#f43f5e", text: "#ffffff", hp: "#4ade80", time: "#fde047" };
    case "bare":
      return { bg: "rgba(6, 9, 16, 0.28)", rim: "rgba(255,255,255,0.08)", activeRim: "#fef08a", text: "#f8fafc", hp: "#86efac", time: "#7dd3fc" };
    case "slate":
      return { bg: "rgba(28, 37, 59, 0.95)", rim: "#cbd8ee", activeRim: "#fad66c", text: "#f4f8ff", hp: "#bbf7d0", time: "#38bdf8" };
  }
}

let fcHudDetailsOpen = false;

function drawHudOverlaySample(
  ctx: CanvasRenderingContext2D,
  w: number,
  h: number,
  axes: FieldCommandHudAxes & { readonly presetGear?: boolean },
): void {
  const pal = hudWindowPalette(axes.window);
  const scale = w >= 280 ? 1 : 0.56;
  const pad = Math.round(6 * scale);
  const isBare = axes.window === "bare";

  if (isBare) {
    const lbH = Math.max(6, Math.round(12 * scale));
    ctx.fillStyle = "rgba(3, 5, 10, 0.84)";
    ctx.fillRect(0, 0, w, lbH);
    ctx.fillRect(0, h - lbH, w, lbH);
  }

  const topOffset = axes.partyLayout === "topBoxes" ? Math.round(34 * scale) : isBare ? Math.round(14 * scale) : pad;

  // 상단 적·보스 크레스트 바
  if (axes.enemyPlate === "always" || axes.enemyPlate === "bossOnly") {
    const bw = Math.round(92 * scale);
    const bh = Math.round(22 * scale);
    ctx.fillStyle = "rgba(42, 18, 32, 0.92)";
    ctx.strokeStyle = pal.activeRim;
    ctx.lineWidth = 1.2;
    ctx.fillRect(pad, topOffset, bw, bh);
    if (!isBare) ctx.strokeRect(pad, topOffset, bw, bh);
    ctx.fillStyle = "#ef4444";
    ctx.fillRect(pad + 4, topOffset + Math.round(12 * scale), Math.round((bw - 8) * 0.74), Math.max(3, Math.round(4 * scale)));
  }

  // 상단 턴 순서 타임라인 칩
  if (axes.turnOrder) {
    const chipW = Math.round(16 * scale);
    const chipH = Math.round(12 * scale);
    for (let i = 0; i < 5; i += 1) {
      const cx = w - pad - (5 - i) * (chipW + 2);
      ctx.fillStyle = i === 0 ? "rgba(234, 179, 8, 0.45)" : i % 2 === 1 ? "rgba(68, 18, 28, 0.85)" : pal.bg;
      ctx.strokeStyle = i === 0 ? pal.activeRim : pal.rim;
      ctx.lineWidth = 1;
      ctx.fillRect(cx, topOffset, chipW, chipH);
      ctx.strokeRect(cx, topOffset, chipW, chipH);
    }
  } else if (axes.presetGear) {
    const gw = Math.round(38 * scale);
    const gh = Math.round(13 * scale);
    ctx.fillStyle = pal.bg;
    ctx.strokeStyle = pal.rim;
    ctx.lineWidth = 1;
    ctx.fillRect(w - pad - gw, topOffset, gw, gh);
    ctx.strokeRect(w - pad - gw, topOffset, gw, gh);
  }

  // 순수 도트 4모서리 [ ] 브래킷 + 손가락 커서 vs 저스트 타이밍 링 샘플
  if (axes.fieldGuides === "purePixel") {
    const bx = Math.round(w * 0.28);
    const by = Math.round(h * 0.54);
    const bs = Math.max(7, Math.round(13 * scale));
    const arm = Math.max(2, Math.round(3.5 * scale));
    ctx.strokeStyle = "#ffffff";
    ctx.lineWidth = Math.max(1, Math.round(1.4 * scale));
    ctx.beginPath();
    ctx.moveTo(bx - bs, by - bs + arm); ctx.lineTo(bx - bs, by - bs); ctx.lineTo(bx - bs + arm, by - bs);
    ctx.moveTo(bx + bs - arm, by - bs); ctx.lineTo(bx + bs, by - bs); ctx.lineTo(bx + bs, by - bs + arm);
    ctx.moveTo(bx - bs, by + bs - arm); ctx.lineTo(bx - bs, by + bs); ctx.lineTo(bx - bs + arm, by + bs);
    ctx.moveTo(bx + bs - arm, by + bs); ctx.lineTo(bx + bs, by + bs); ctx.lineTo(bx + bs, by + bs - arm);
    ctx.stroke();

    const fx = Math.round(w * 0.61);
    const fy = Math.round(h * 0.31);
    ctx.fillStyle = "#090d16";
    ctx.fillRect(fx - 1, fy - 1, Math.max(6, Math.round(11 * scale)), Math.max(4, Math.round(6 * scale)));
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(fx, fy, Math.max(5, Math.round(9 * scale)), Math.max(3, Math.round(4 * scale)));
  }
  if (axes.qteRing) {
    ctx.save();
    ctx.strokeStyle = "rgba(250, 204, 21, 0.88)";
    ctx.lineWidth = Math.max(1.2, 1.8 * scale);
    ctx.beginPath();
    ctx.arc(Math.round(w * 0.65), Math.round(h * 0.34), Math.round(13 * scale), 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();
  }

  const botPad = isBare ? Math.round(15 * scale) : pad;
  const dockH = Math.round(42 * scale);
  const isContiguousSplit = axes.partyLayout === "splitTube" && axes.enemyPlate === "bottomList";

  // ① 좌하단 고전 적 이름·마릿수 창 (splitTube 조합 시 38.5% 폭으로 우측 파티 창과 무간격 밀착)
  const hasBottomEnemyBox = axes.enemyPlate === "bottomList";
  const totalDockW = w - pad * 2;
  const enemyW = hasBottomEnemyBox
    ? (isContiguousSplit ? Math.round(totalDockW * 0.385) : Math.round(w * 0.22))
    : 0;
  if (hasBottomEnemyBox) {
    const ey = h - botPad - dockH;
    ctx.fillStyle = pal.bg;
    ctx.strokeStyle = pal.rim;
    ctx.lineWidth = 1.4;
    ctx.fillRect(pad, ey, enemyW, dockH);
    if (!isBare) ctx.strokeRect(pad, ey, enemyW, dockH);
    for (let r = 0; r < 2; r += 1) {
      const ry = ey + Math.round((11 + r * 12) * scale);
      ctx.fillStyle = r === 0 ? pal.activeRim : pal.text;
      ctx.fillRect(pad + 4, ry, Math.round(enemyW * 0.48), Math.max(2, Math.round(3 * scale)));
      if (!isContiguousSplit) {
        ctx.fillStyle = pal.activeRim;
        ctx.fillRect(pad + enemyW - Math.round(9 * scale), ry, Math.max(2, Math.round(4 * scale)), Math.max(2, Math.round(3 * scale)));
      }
    }
  }

  // ② 파티 스테이터스 배치 6종
  if (axes.partyLayout === "splitTube") {
    const y = h - botPad - dockH;
    const partyW = isContiguousSplit ? totalDockW - enemyW : Math.round(totalDockW * 0.615);
    const partyX = w - pad - partyW;
    ctx.fillStyle = pal.bg;
    ctx.strokeStyle = pal.rim;
    ctx.lineWidth = 1.4;
    ctx.fillRect(partyX, y, partyW, dockH);
    if (!isBare) ctx.strokeRect(partyX, y, partyW, dockH);
    for (let r = 0; r < 3; r += 1) {
      const ry = y + Math.round((10 + r * 11) * scale);
      ctx.fillStyle = r === 1 ? "#ffffff" : "rgba(176, 186, 204, 0.72)";
      ctx.fillRect(partyX + 5, ry, Math.round(partyW * 0.24), Math.max(2, Math.round(3.2 * scale)));
      ctx.fillStyle = pal.hp;
      ctx.fillRect(partyX + Math.round(partyW * 0.35), ry, Math.round(partyW * 0.14), Math.max(2, Math.round(3.2 * scale)));
      ctx.fillRect(partyX + Math.round(partyW * 0.53), ry, Math.round(partyW * 0.08), Math.max(2, Math.round(3.2 * scale)));
      const gx = partyX + Math.round(partyW * 0.66);
      const gw = Math.round(partyW * 0.28);
      const gh = Math.max(4, Math.round(5.5 * scale));
      ctx.fillStyle = "rgba(10, 14, 22, 0.92)";
      ctx.strokeStyle = pal.rim;
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.roundRect(gx, ry - 1, gw, gh, gh / 2);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = r === 1 ? "#fef08a" : pal.time;
      ctx.beginPath();
      ctx.roundRect(gx + 1, ry, Math.max(2, Math.round((gw - 2) * (r === 1 ? 1 : r === 0 ? 0.68 : 0.42))), Math.max(2, gh - 2), gh / 2);
      ctx.fill();
    }
  } else if (axes.partyLayout === "bottomTable") {
    const y = h - botPad - dockH;
    const leftTaken = hasBottomEnemyBox
      ? enemyW + Math.round(w * 0.22) + Math.round(8 * scale)
      : Math.round(w * 0.31);
    const partyW = Math.max(Math.round(w * 0.44), w - pad * 2 - leftTaken);
    const partyX = w - pad - partyW;
    ctx.fillStyle = pal.bg;
    ctx.strokeStyle = pal.rim;
    ctx.lineWidth = 1.4;
    ctx.fillRect(partyX, y, partyW, dockH);
    if (!isBare) ctx.strokeRect(partyX, y, partyW, dockH);
    for (let r = 0; r < 3; r += 1) {
      const ry = y + Math.round((10 + r * 11) * scale);
      ctx.fillStyle = r === 0 ? pal.activeRim : pal.text;
      ctx.fillRect(partyX + 5, ry, Math.round(partyW * 0.22), Math.max(2, Math.round(3.5 * scale)));
      ctx.fillStyle = pal.hp;
      ctx.fillRect(partyX + Math.round(partyW * 0.34), ry, Math.round(partyW * 0.2), Math.max(2, Math.round(3.5 * scale)));
      ctx.fillStyle = "rgba(8, 12, 24, 0.7)";
      const gx = partyX + Math.round(partyW * 0.65);
      const gw = Math.round(partyW * 0.29);
      const gh = Math.max(3, Math.round(4 * scale));
      ctx.fillRect(gx, ry, gw, gh);
      ctx.fillStyle = r === 0 ? pal.activeRim : pal.time;
      ctx.fillRect(gx, ry, Math.round(gw * (r === 0 ? 1 : 0.74 - r * 0.16)), gh);
    }
  } else if (axes.partyLayout === "topBoxes") {
    const boxW = Math.round((w * 0.72) / 3);
    const boxH = Math.round(24 * scale);
    const totalW = boxW * 3 + Math.round(8 * scale);
    const startX = Math.round((w - totalW) / 2);
    for (let i = 0; i < 3; i += 1) {
      const bx = startX + i * (boxW + Math.round(4 * scale));
      const by = isBare ? Math.round(14 * scale) : pad;
      ctx.fillStyle = pal.bg;
      ctx.strokeStyle = i === 0 ? pal.activeRim : pal.rim;
      ctx.lineWidth = 1.3;
      ctx.fillRect(bx, by, boxW, boxH);
      if (!isBare) ctx.strokeRect(bx, by, boxW, boxH);
      ctx.fillStyle = pal.hp;
      ctx.fillRect(bx + 4, by + Math.round(11 * scale), boxW - 8, Math.max(2, Math.round(3 * scale)));
      ctx.fillStyle = i === 0 ? pal.activeRim : pal.time;
      ctx.fillRect(bx + 4, by + Math.round(17 * scale), Math.round((boxW - 8) * (i === 0 ? 1 : 0.68)), Math.max(2, Math.round(2.5 * scale)));
    }
  } else if (axes.partyLayout === "portraitCards") {
    const cardW = Math.round((w * 0.6) / 3);
    const cardH = Math.round(40 * scale);
    for (let i = 0; i < 3; i += 1) {
      const cx = w - pad - (3 - i) * cardW - (2 - i) * Math.round(4 * scale);
      const cy = h - botPad - cardH - (i === 0 ? Math.round(4 * scale) : 0);
      ctx.fillStyle = pal.bg;
      ctx.strokeStyle = i === 0 ? pal.activeRim : pal.rim;
      ctx.lineWidth = 1.3;
      ctx.fillRect(cx, cy, cardW, cardH);
      if (!isBare) ctx.strokeRect(cx, cy, cardW, cardH);
      const fw = Math.round(13 * scale);
      ctx.fillStyle = "rgba(56, 189, 248, 0.35)";
      ctx.fillRect(cx + 3, cy + 4, fw, fw);
      ctx.fillStyle = pal.hp;
      ctx.fillRect(cx + fw + 5, cy + Math.round(13 * scale), Math.max(8, cardW - fw - 9), Math.max(2, Math.round(3.5 * scale)));
      ctx.fillStyle = i === 0 ? pal.activeRim : pal.time;
      ctx.fillRect(cx + 4, cy + cardH - Math.round(8 * scale), Math.round((cardW - 8) * (i === 0 ? 1 : 0.7)), Math.max(2, Math.round(3 * scale)));
    }
  } else if (axes.partyLayout === "compactPills") {
    const pillW = Math.round((w * 0.52) / 3);
    const pillH = Math.round(23 * scale);
    for (let i = 0; i < 3; i += 1) {
      const px = w - pad - (3 - i) * pillW - (2 - i) * 3;
      const py = h - botPad - pillH;
      ctx.fillStyle = pal.bg;
      ctx.strokeStyle = i === 0 ? pal.activeRim : pal.rim;
      ctx.lineWidth = 1.2;
      ctx.fillRect(px, py, pillW, pillH);
      if (!isBare) ctx.strokeRect(px, py, pillW, pillH);
      ctx.fillStyle = pal.hp;
      ctx.fillRect(px + 4, py + Math.round(12 * scale), pillW - 8, Math.max(2, Math.round(3 * scale)));
    }
  } else {
    // angledStrip
    const stripW = Math.round(w * 0.54);
    const stripH = Math.round(23 * scale);
    const sx = w - pad - stripW;
    const sy = h - botPad - stripH;
    ctx.fillStyle = pal.bg;
    ctx.fillRect(sx, sy, stripW, stripH);
    ctx.fillStyle = pal.activeRim;
    ctx.fillRect(sx, sy + stripH - 2, stripW, 2);
    const colW = Math.floor((stripW - 12) / 3);
    for (let i = 0; i < 3; i += 1) {
      const cx = sx + 4 + i * (colW + 2);
      ctx.fillStyle = pal.hp;
      ctx.fillRect(cx, sy + Math.round(9 * scale), colW - 4, Math.max(2, Math.round(3 * scale)));
      ctx.fillStyle = i === 0 ? pal.activeRim : pal.time;
      ctx.fillRect(cx, sy + Math.round(15 * scale), Math.round((colW - 4) * (i === 0 ? 1 : 0.7)), Math.max(2, Math.round(2.5 * scale)));
    }
  }

  // ③ 명령창 배치 6종
  if (axes.commandLayout === "slotPopup") {
    // 2번 파티원 전용 X슬롯(2열: 좌측 적 칸 우반부)에 겹쳐 솟아오른 3줄 소형 팝업
    const cmdW = Math.round(totalDockW * 0.195);
    const cmdX = pad + Math.round(totalDockW * 0.19);
    const cy = h - botPad - dockH;
    ctx.fillStyle = pal.bg;
    ctx.strokeStyle = pal.activeRim;
    ctx.lineWidth = 1.5;
    ctx.fillRect(cmdX, cy, cmdW, dockH);
    if (!isBare) ctx.strokeRect(cmdX, cy, cmdW, dockH);
    for (let r = 0; r < 3; r += 1) {
      const ry = cy + Math.round((9 + r * 11) * scale);
      if (r === 0) {
        ctx.fillStyle = "#ffffff";
        ctx.fillRect(cmdX + 3, ry, Math.max(3, Math.round(5 * scale)), Math.max(2, Math.round(3 * scale)));
      }
      ctx.fillStyle = r === 0 ? "#ffffff" : pal.text;
      ctx.fillRect(cmdX + Math.round(10 * scale), ry, Math.round(cmdW * 0.54), Math.max(2, Math.round(3.3 * scale)));
    }
  } else if (axes.commandLayout === "classic3Line") {
    const cmdX = hasBottomEnemyBox ? pad + enemyW + Math.round(4 * scale) : pad;
    const cmdW = Math.round(w * 0.21);
    const cy = h - botPad - dockH;
    ctx.fillStyle = pal.bg;
    ctx.strokeStyle = pal.rim;
    ctx.lineWidth = 1.4;
    ctx.fillRect(cmdX, cy, cmdW, dockH);
    if (!isBare) ctx.strokeRect(cmdX, cy, cmdW, dockH);
    for (let r = 0; r < 3; r += 1) {
      const ry = cy + Math.round((10 + r * 11) * scale);
      ctx.fillStyle = r === 1 ? pal.activeRim : pal.text;
      ctx.fillRect(cmdX + 4, ry, Math.round(cmdW * (r === 1 ? 0.78 : 0.55)), Math.max(2, Math.round(3.5 * scale)));
    }
  } else if (axes.commandLayout === "classic2Col") {
    const cmdX = hasBottomEnemyBox ? pad + enemyW + Math.round(4 * scale) : pad;
    const cmdW = Math.round(w * 0.26);
    const cy = h - botPad - dockH;
    ctx.fillStyle = pal.bg;
    ctx.strokeStyle = pal.activeRim;
    ctx.lineWidth = 1.4;
    ctx.fillRect(cmdX, cy, cmdW, dockH);
    if (!isBare) ctx.strokeRect(cmdX, cy, cmdW, dockH);
    for (let r = 0; r < 3; r += 1) {
      const ry = cy + Math.round((10 + r * 10) * scale);
      ctx.fillStyle = r === 0 ? pal.activeRim : pal.text;
      ctx.fillRect(cmdX + 4, ry, Math.round(cmdW * 0.38), Math.max(2, Math.round(3 * scale)));
      ctx.fillStyle = pal.text;
      ctx.fillRect(cmdX + Math.round(cmdW * 0.52), ry, Math.round(cmdW * 0.36), Math.max(2, Math.round(3 * scale)));
    }
  } else if (axes.commandLayout === "bottomIcons") {
    const barW = Math.round(w * 0.56);
    const barH = Math.round(22 * scale);
    const bx = Math.round((w - barW) / 2);
    const by = h - botPad - barH;
    ctx.fillStyle = pal.bg;
    ctx.strokeStyle = pal.activeRim;
    ctx.lineWidth = 1.3;
    ctx.fillRect(bx, by, barW, barH);
    if (!isBare) ctx.strokeRect(bx, by, barW, barH);
    const slotW = Math.floor((barW - 12) / 5);
    for (let i = 0; i < 5; i += 1) {
      ctx.fillStyle = i === 0 ? pal.activeRim : "rgba(255, 255, 255, 0.24)";
      ctx.fillRect(bx + 4 + i * (slotW + 1), by + Math.round(6 * scale), slotW - 3, barH - Math.round(12 * scale));
    }
  } else if (axes.commandLayout === "actorKeys") {
    const fx = Math.round(w * 0.33);
    const fy = Math.round(h * 0.42);
    const fw = Math.round(w * 0.24);
    const fh = Math.round(48 * scale);
    ctx.fillStyle = pal.bg;
    ctx.strokeStyle = pal.activeRim;
    ctx.lineWidth = 1.3;
    ctx.fillRect(fx, fy, fw, fh);
    if (!isBare) ctx.strokeRect(fx, fy, fw, fh);
    for (let r = 0; r < 3; r += 1) {
      const ry = fy + Math.round((9 + r * 13) * scale);
      ctx.fillStyle = pal.activeRim;
      ctx.fillRect(fx + 4, ry, Math.max(3, Math.round(5 * scale)), Math.max(3, Math.round(5 * scale)));
      ctx.fillStyle = r === 0 ? pal.activeRim : pal.text;
      ctx.fillRect(fx + 4 + Math.round(7 * scale), ry + 1, fw - Math.round(16 * scale), Math.max(2, Math.round(3.5 * scale)));
    }
  } else {
    // slashFan
    const bladeW = Math.round(w * 0.25);
    for (let r = 0; r < 4; r += 1) {
      const bx = pad + (3 - r) * Math.round(2 * scale);
      const by = h - botPad - Math.round((52 - r * 12) * scale);
      const bh = Math.max(5, Math.round(9.5 * scale));
      ctx.fillStyle = r === 0 ? pal.activeRim : pal.bg;
      ctx.fillRect(bx, by, bladeW, bh);
      ctx.fillStyle = r === 0 ? "#ffffff" : pal.activeRim;
      ctx.fillRect(bx, by, Math.max(2, Math.round(3 * scale)), bh);
    }
  }
}

export function renderFieldHudSkinThumb(
  skin: FieldCommandHudSkin,
  winOverride: FieldCommandHudWindow,
): HTMLCanvasElement {
  const canvas = el("canvas", {
    attrs: { width: "160", height: "96", "aria-hidden": "true" },
  }) as HTMLCanvasElement;
  canvas.style.width = "100%";
  canvas.style.height = "auto";
  canvas.style.display = "block";
  canvas.style.borderRadius = "5px";
  canvas.style.marginBottom = "6px";
  const ctx = canvas.getContext("2d");
  if (!ctx) return canvas;
  for (let y = 0; y < 6; y += 1) {
    for (let x = 0; x < 10; x += 1) {
      ctx.fillStyle = (x + y) % 2 === 0 ? "#1f3327" : "#243b2d";
      ctx.fillRect(x * 16, y * 16, 16, 16);
    }
  }
  ctx.fillStyle = "#1d4ed8";
  ctx.fillRect(80, 20, 48, 22);
  for (const [hx, hy, col] of [[46, 52, "#38bdf8"], [34, 40, "#34d399"], [60, 56, "#34d399"], [102, 31, "#f87171"]] as const) {
    ctx.beginPath();
    ctx.arc(hx, hy, 4.2, 0, Math.PI * 2);
    ctx.fillStyle = col;
    ctx.fill();
  }
  const spec = FIELD_COMMAND_HUD_SKIN_SPECS[skin];
  const effWin = winOverride !== "auto" ? effectiveFieldCommandHudWindow(skin, winOverride) : spec.defaultWindow;
  drawHudOverlaySample(ctx, 160, 96, { ...spec.axes, window: effWin });
  return canvas;
}

function fieldCommandHudCard(project: Project, rerender: () => void): HTMLElement {
  const cfg = resolveFieldCommandConfig(project);
  const patchFc = (patch: Record<string, unknown>): void => {
    updateSystem((draft) => {
      const base = draft.system.fieldCommand ?? applyFieldCommandPreset(cfg.preset);
      draft.system.fieldCommand = normalizeFieldCommandConfig({
        ...base,
        enabled: true,
        ...patch,
      });
    }, "idle");
    rerender();
  };

  const skinCards = FIELD_COMMAND_HUD_SKINS.map((skin) => {
    const spec = FIELD_COMMAND_HUD_SKIN_SPECS[skin];
    const active = cfg.hudSkin === skin;
    return el("button", {
      class: `db-battle-method-option${active ? " active" : ""}`,
      attrs: { type: "button", role: "radio", "aria-checked": String(active), title: spec.description },
      dataset: { testid: `db-field-command-hud-skin-${skin}` },
      children: [
        renderFieldHudSkinThumb(skin, "auto"),
        el("strong", { text: spec.label }),
        el("small", { text: spec.summary }),
      ],
      on: {
        click: () => {
          if (active && !cfg.hudCustomized) return;
          updateSystem((draft) => {
            draft.system.fieldCommand = selectFieldCommandHudSkin(draft.system.fieldCommand, skin);
          }, "idle");
          rerender();
        },
      },
    });
  });

  const activeSpec = FIELD_COMMAND_HUD_SKIN_SPECS[cfg.hudSkin];
  const statusRow = el("div", {
    class: "db-battle-look-status",
    dataset: { testid: "db-fc-hud-status" },
    children: [
      el("span", { text: activeSpec.label }),
      ...(cfg.hudCustomized
        ? [
            el("em", { class: "db-battle-look-custom", text: "사용자 설정" }),
            el("button", {
              class: "db-ws-btn",
              text: "되돌리기",
              attrs: { type: "button", title: "선택한 HUD 프리셋 기본 8축 구성으로 되돌립니다" },
              dataset: { testid: "db-fc-hud-reset" },
              on: {
                click: () => {
                  updateSystem((draft) => {
                    draft.system.fieldCommand = selectFieldCommandHudSkin(draft.system.fieldCommand, cfg.hudSkin);
                  }, "idle");
                  rerender();
                },
              },
            }),
          ]
        : []),
    ],
  });

  const axesGrid = el("div", {
    class: "db-battle-feel-grid",
    dataset: { testid: "db-fc-hud-axes-grid" },
    children: [
      selectField(
        "파티 상태 배치",
        "db-field-system-fc-party-layout",
        cfg.hudPartyLayout,
        FIELD_COMMAND_PARTY_LAYOUTS.map((id) => ({ id, name: FIELD_COMMAND_PARTY_LAYOUT_LABELS[id] })),
        (value) => {
          if (isFieldCommandPartyLayout(value)) patchFc({ hudPartyLayout: value });
        },
      ),
      selectField(
        "명령창 배치",
        "db-field-system-fc-command-layout",
        cfg.hudCommandLayout,
        FIELD_COMMAND_COMMAND_LAYOUTS.map((id) => ({ id, name: FIELD_COMMAND_COMMAND_LAYOUT_LABELS[id] })),
        (value) => {
          if (isFieldCommandCommandLayout(value)) patchFc({ hudCommandLayout: value });
        },
      ),
      selectField(
        "적 정보 표시",
        "db-field-system-fc-hud-enemy-plate",
        cfg.hudEnemyPlate,
        FIELD_COMMAND_ENEMY_HUD_MODES.map((id) => ({ id, name: FIELD_COMMAND_ENEMY_HUD_LABELS[id] })),
        (value) => {
          if (isFieldCommandEnemyHudMode(value)) patchFc({ hudEnemyPlate: value });
        },
      ),
      selectField(
        "전장 가이드",
        "db-field-system-fc-field-guides",
        cfg.hudFieldGuides,
        FIELD_COMMAND_FIELD_GUIDES.map((id) => ({ id, name: FIELD_COMMAND_FIELD_GUIDES_LABELS[id] })),
        (value) => {
          if (isFieldCommandFieldGuides(value)) patchFc({ hudFieldGuides: value });
        },
      ),
      selectField(
        "창 질감",
        "db-field-system-fc-hud-window",
        cfg.hudWindow,
        FIELD_COMMAND_HUD_WINDOWS.map((id) => ({ id, name: FIELD_COMMAND_HUD_WINDOW_LABELS[id] })),
        (value) => {
          if (isFieldCommandHudWindow(value)) patchFc({ hudWindow: value });
        },
      ),
      selectField(
        "데미지 숫자 연출",
        "db-field-system-fc-damage-style",
        cfg.hudDamageStyle,
        FIELD_COMMAND_DAMAGE_STYLES.map((id) => ({ id, name: FIELD_COMMAND_DAMAGE_STYLE_LABELS[id] })),
        (value) => {
          if (isFieldCommandDamageStyle(value)) patchFc({ hudDamageStyle: value });
        },
      ),
    ],
  });

  const axesToggles = el("div", {
    class: "db-battle-feel-grid",
    children: [
      toggleSwitch(
        "상단 턴 순서 타임라인",
        "db-field-system-fc-turn-order",
        cfg.hudTurnOrder,
        (hudTurnOrder) => patchFc({ hudTurnOrder }),
      ),
      toggleSwitch(
        "저스트 타이밍 · 패링 링 (QTE)",
        "db-field-system-fc-qte-ring",
        cfg.hudQteRing,
        (hudQteRing) => patchFc({ hudQteRing }),
      ),
      toggleSwitch(
        "우상단 빠른 전환 기어 (⚙)",
        "db-field-system-fc-hud-gear",
        cfg.hudPresetGear,
        (hudPresetGear) => patchFc({ hudPresetGear }),
      ),
    ],
  });

  const details = el("details", {
    class: "db-battle-details",
    dataset: { testid: "db-fc-hud-axes-details" },
    children: [
      el("summary", {
        class: "db-battle-details-summary",
        children: [
          el("span", { text: "배치 · 창 · 전장 가이드 직접 조립 (8축)" }),
          el("small", { text: cfg.hudCustomized ? "사용자 조립 적용 중" : "프리셋 기본값" }),
        ],
      }),
      el("div", { class: "db-battle-details-body", children: [axesGrid, axesToggles] }),
    ],
  }) as HTMLDetailsElement;
  details.open = fcHudDetailsOpen;
  details.addEventListener("toggle", () => {
    fcHudDetailsOpen = details.open;
  });

  return sectionCard({
    title: "3. 현장 전투 HUD 프리셋 (8종) & 8축 조립",
    hint: "다크스틸 2창 슬롯 팝업(기본)부터 감청색 고전 3창·캐릭터 옆 키 링·상단 아케이드 독·왕국 초상 카드·양피지 전술 서책·어반 사선 블레이드·무테 레터박스까지 선택하고 세부 8축을 자유롭게 조합합니다",
    testid: "db-field-command-hud-card",
    children: [
      statusRow,
      el("div", {
        class: "db-battle-method-options",
        attrs: {
          role: "radiogroup",
          "aria-label": "현장 전투 HUD 프리셋",
          style: "grid-template-columns:repeat(4,minmax(0,1fr));",
        },
        children: skinCards,
      }),
      el("p", { class: "db-ws-usage", text: activeSpec.description }),
      details,
    ],
  });
}

function drawFieldArenaCanvas(canvas: HTMLCanvasElement, cfg: ResolvedFieldCommandConfig): void {
  const cols = 16;
  const rows = 13;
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

  // 삼각 합체기 결계 프리뷰 (purePixel 에서는 도형 가이드 대신 순수 타일맵 유지)
  if (cfg.hudFieldGuides !== "purePixel") {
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
  }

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

  const liveAxes: FieldCommandHudAxes & { readonly presetGear?: boolean } = {
    partyLayout: cfg.hudPartyLayout,
    commandLayout: cfg.hudCommandLayout,
    enemyPlate: cfg.hudEnemyPlate,
    fieldGuides: cfg.hudFieldGuides,
    window: cfg.effectiveHudWindow,
    turnOrder: cfg.hudTurnOrder,
    damageStyle: cfg.hudDamageStyle,
    qteRing: cfg.hudQteRing,
    presetGear: cfg.hudPresetGear,
  };

  // 선택한 현장 전투 8축 HUD & 창 질감 실시간 오버레이 미리보기
  drawHudOverlaySample(ctx, canvas.width, canvas.height, liveAxes);
}

function renderFieldBattleArenaPreview(project: Project): HTMLElement {
  const cfg = resolveFieldCommandConfig(project);
  const canvas = el("canvas", {
    dataset: { testid: "db-field-command-arena-preview" },
    attrs: { width: "320", height: "260", "aria-label": "현장 커맨드 전장 미리보기" },
  }) as HTMLCanvasElement;
  canvas.style.width = "100%";
  canvas.style.height = "auto";
  canvas.style.display = "block";
  canvas.style.borderRadius = "6px";
  canvas.style.imageRendering = "pixelated";
  drawFieldArenaCanvas(canvas, cfg);
  overlaySpritesOnFieldCommandArena(canvas, () => {
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    drawHudOverlaySample(ctx, canvas.width, canvas.height, {
      partyLayout: cfg.hudPartyLayout,
      commandLayout: cfg.hudCommandLayout,
      enemyPlate: cfg.hudEnemyPlate,
      fieldGuides: cfg.hudFieldGuides,
      window: cfg.effectiveHudWindow,
      turnOrder: cfg.hudTurnOrder,
      damageStyle: cfg.hudDamageStyle,
      qteRing: cfg.hudQteRing,
      presetGear: cfg.hudPresetGear,
    });
  });

  const summary = [
    `${FIELD_COMMAND_HUD_SKIN_SPECS[cfg.hudSkin].label}${cfg.hudCustomized ? " (직접 조립)" : ""}`,
    FIELD_COMMAND_HUD_WINDOW_LABELS[cfg.effectiveHudWindow],
    FIELD_COMMAND_PRESET_LABELS[cfg.preset],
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
        text: "파란 원 = 턴 이동 반경 · 노란 삼각형 = 3인 공간 합체기 · 회색 기둥 = 시야 엄폐물 · 모든 적은 공용 4방향 필드 보행 칩셋으로 맵 위에서 곧바로 교전합니다.",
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
      ...(method === "fieldCommand" ? [fieldCommandCard(project, rerender), fieldCommandHudCard(project, rerender)] : []),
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
        ? "맵 현장 전투(심리스 현장 커맨드)는 별도 전투 창 전환 없이 실제 맵 위에서 공용 4방향 보행 칩셋으로 싸웁니다."
        : "교전 공간과 세부 방식, 화면 분위기만 고르면 자료집 전체가 그 체계에 맞춰 정돈됩니다.",
    ),
    studioBanner,
    el("div", {
      class: "db-battle-screen-layout",
      children: [
        stack,
        el("aside", {
          class: "db-battle-screen-aside",
          attrs: { style: "position:sticky;top:12px;align-self:start;" },
          children: [asidePreview],
        }),
      ],
    }),
  );
  host.append(form);
}
