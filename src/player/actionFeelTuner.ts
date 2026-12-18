// player/actionFeelTuner.ts
// 테스트 실행·개발 QA(qaInstrumentation === true) 전용 실시간 액션 손맛(Game Feel) 튜너 오버레이.
// 출하 내보내기 빌드(qaInstrumentation !== true)에서는 마운트되지 않는다.

import {
  applyActionFeelPreset,
  applyActionRuleset,
  normalizeActionCombatConfig,
  resolveActionCombatConfig,
} from "@/project/actionCombat";
import { syncActorVitals } from "@/project/sessionVitals";
import { store } from "@/project/store";
import type { ActionFeelPresetId, Project, SystemActionCombat } from "@/project/types";
import type { PlaySceneContext } from "@/player/playSceneTypes";

interface SliderSpec {
  readonly key:
    | "swingCooldownMs"
    | "hitstopMs"
    | "cameraShakePercent"
    | "parryWindowMs"
    | "counterMultiplier"
    | "dodgeIframesMs"
    | "staminaRegenPerSec";
  readonly label: string;
  readonly min: number;
  readonly max: number;
  readonly step: number;
  readonly format: (v: number) => string;
}

const SLIDER_SPECS: readonly SliderSpec[] = [
  { key: "swingCooldownMs", label: "스윙 주기", min: 100, max: 900, step: 10, format: (v) => `${Math.round(v)}ms` },
  { key: "hitstopMs", label: "타격 역경직", min: 0, max: 200, step: 5, format: (v) => `${Math.round(v)}ms` },
  { key: "cameraShakePercent", label: "화면 진동", min: 0, max: 250, step: 5, format: (v) => `${Math.round(v)}%` },
  { key: "parryWindowMs", label: "패링 허용창", min: 60, max: 350, step: 5, format: (v) => `${Math.round(v)}ms` },
  { key: "counterMultiplier", label: "카운터 배율", min: 1, max: 3, step: 0.05, format: (v) => `${v.toFixed(2)}×` },
  { key: "dodgeIframesMs", label: "회피 무적", min: 80, max: 700, step: 10, format: (v) => `${Math.round(v)}ms` },
  { key: "staminaRegenPerSec", label: "스태미나 회복", min: 5, max: 60, step: 1, format: (v) => `${Math.round(v)}/초` },
];

export function mountActionFeelTuner(
  scene: PlaySceneContext,
  host: HTMLElement | null,
  onSpawnDummy?: () => void,
): { destroy(): void } | null {
  if (!host || scene.game?.registry?.get?.("qaInstrumentation") !== true) return null;
  // 중복 마운트 방지
  host.querySelector(".action-feel-tuner-root")?.remove();

  const root = document.createElement("div");
  root.className = "action-feel-tuner-root";
  root.dataset.testid = "action-feel-tuner-root";
  root.dataset.playInputOwner = "play-ui";

  const toggleBtn = document.createElement("button");
  toggleBtn.type = "button";
  toggleBtn.className = "action-feel-tuner-toggle";
  toggleBtn.dataset.testid = "action-feel-tuner-toggle";
  toggleBtn.title = "실시간 손맛 튜너 (F8)";
  toggleBtn.textContent = "⚙ F8";

  const panel = document.createElement("aside");
  panel.className = "action-feel-tuner-panel";
  panel.dataset.testid = "action-feel-tuner-panel";
  panel.hidden = true;

  const header = document.createElement("div");
  header.className = "action-feel-tuner-head";
  const title = document.createElement("strong");
  title.textContent = "실시간 손맛 튜너 (F8)";
  const closeBtn = document.createElement("button");
  closeBtn.type = "button";
  closeBtn.className = "action-feel-tuner-close";
  closeBtn.textContent = "닫기";
  header.append(title, closeBtn);

  const presetRow = document.createElement("div");
  presetRow.className = "action-feel-tuner-presets";
  const presetButtons = new Map<ActionFeelPresetId, HTMLButtonElement>();

  const sliderInputs = new Map<SliderSpec["key"], { input: HTMLInputElement; readout: HTMLSpanElement; spec: SliderSpec }>();

  const statusLine = document.createElement("div");
  statusLine.className = "action-feel-tuner-status";
  statusLine.dataset.testid = "action-feel-tuner-status";
  statusLine.textContent = "슬라이더 조작 즉시 현재 전투에 반영됩니다.";

  function currentRawActionCombat(): SystemActionCombat {
    const cur = store.getCurrent().system.actionCombat;
    return normalizeActionCombatConfig({ ...(cur ?? {}), enabled: true }) ?? { enabled: true };
  }

  function applyLivePatch(nextSystemConfig: SystemActionCombat): void {
    const snap = store.getCurrent();
    (snap.system as { actionCombat?: SystemActionCombat }).actionCombat = nextSystemConfig;
    const state = scene.actionCombatState;
    if (state) {
      state.config = resolveActionCombatConfig(snap as Project);
      state.lastHudSignature = "";
    }
    syncControlsFromState();
  }

  for (const [presetId, label] of [
    ["arcade", "경쾌·고속"],
    ["standard", "표준·균형"],
    ["heavy", "묵직·중량"],
  ] as const) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "action-feel-preset-btn";
    btn.dataset.testid = `action-feel-preset-${presetId}`;
    btn.textContent = label;
    btn.addEventListener("click", () => {
      const next = applyActionFeelPreset(currentRawActionCombat(), presetId);
      applyLivePatch(next);
      statusLine.textContent = `'${label}' 프리셋 즉시 반영됨`;
      toggleBtn.blur();
      btn.blur();
    });
    presetButtons.set(presetId, btn);
    presetRow.append(btn);
  }

  const soulsBtn = document.createElement("button");
  soulsBtn.type = "button";
  soulsBtn.className = "action-feel-preset-btn";
  soulsBtn.dataset.testid = "action-feel-ruleset-soulslike";
  soulsBtn.textContent = "🔥 소울라이크";
  soulsBtn.addEventListener("click", () => {
    const cur = scene.actionCombatState?.config.ruleset === "soulslike";
    const next = applyActionRuleset(currentRawActionCombat(), cur ? "arcade" : "soulslike");
    applyLivePatch(next);
    if (scene.actionCombatState) {
      scene.actionCombatState.estus.maxCharges = scene.actionCombatState.config.estusMaxCharges;
      scene.actionCombatState.estus.charges = scene.actionCombatState.config.estusMaxCharges;
    }
    statusLine.textContent = cur ? "아케이드(젤다풍) 룰셋 복원됨" : "🔥 소울라이크(선후딜·롤캐치·에스트) 활성!";
    toggleBtn.blur();
    soulsBtn.blur();
  });
  presetRow.append(soulsBtn);

  const slidersBox = document.createElement("div");
  slidersBox.className = "action-feel-tuner-sliders";

  for (const spec of SLIDER_SPECS) {
    const row = document.createElement("label");
    row.className = "action-feel-slider-row";

    const name = document.createElement("span");
    name.className = "action-feel-slider-label";
    name.textContent = spec.label;

    const input = document.createElement("input");
    input.type = "range";
    input.className = "action-feel-slider-input";
    input.dataset.testid = `action-feel-slider-${spec.key}`;
    input.min = String(spec.min);
    input.max = String(spec.max);
    input.step = String(spec.step);

    const readout = document.createElement("span");
    readout.className = "action-feel-slider-val";

    input.addEventListener("input", () => {
      const num = Number(input.value);
      if (!Number.isFinite(num)) return;
      const next = normalizeActionCombatConfig({
        ...currentRawActionCombat(),
        enabled: true,
        feelPreset: "custom",
        [spec.key]: num,
      })!;
      applyLivePatch(next);
      statusLine.textContent = `${spec.label}: ${spec.format(num)} 실시간 적용`;
    });

    row.append(name, input, readout);
    slidersBox.append(row);
    sliderInputs.set(spec.key, { input, readout, spec });
  }

  const actionsRow = document.createElement("div");
  actionsRow.className = "action-feel-tuner-actions";

  const hitboxBtn = document.createElement("button");
  hitboxBtn.type = "button";
  hitboxBtn.className = "action-feel-action-btn";
  hitboxBtn.dataset.testid = "action-feel-hitbox-toggle";
  const updateHitboxBtnLabel = (): void => {
    const on = scene.actionCombatState?.debugHitboxes === true;
    hitboxBtn.textContent = on ? "판정칸: 켜짐" : "판정칸 표시";
    hitboxBtn.classList.toggle("is-active", on);
  };
  hitboxBtn.addEventListener("click", () => {
    const state = scene.actionCombatState;
    if (!state) return;
    state.debugHitboxes = !state.debugHitboxes;
    if (!state.debugHitboxes) state.debugGraphics?.clear();
    updateHitboxBtnLabel();
    hitboxBtn.blur();
  });

  const refillBtn = document.createElement("button");
  refillBtn.type = "button";
  refillBtn.className = "action-feel-action-btn";
  refillBtn.dataset.testid = "action-feel-refill-btn";
  refillBtn.textContent = "전체 회복";
  refillBtn.addEventListener("click", () => {
    const project = store.getCurrent();
    for (const actorId of scene.session.partyActorIds) {
      syncActorVitals(project, scene.session.actorVitals, actorId);
      const v = scene.session.actorVitals[actorId];
      if (v) {
        v.hp = v.maxHp;
        v.mp = v.maxMp;
      }
    }
    if (scene.actionCombatState) {
      scene.actionCombatState.stamina = 100;
      scene.actionCombatState.lastHudSignature = "";
    }
    statusLine.textContent = "파티 HP·MP·스태미나 100% 회복";
    refillBtn.blur();
  });

  const dummyBtn = document.createElement("button");
  dummyBtn.type = "button";
  dummyBtn.className = "action-feel-action-btn";
  dummyBtn.dataset.testid = "action-feel-dummy-btn";
  dummyBtn.textContent = "연습 적 소환";
  dummyBtn.addEventListener("click", () => {
    onSpawnDummy?.();
    statusLine.textContent = "전방에 연습 표적을 배치했습니다.";
    dummyBtn.blur();
  });

  const moveModeBtn = document.createElement("button");
  moveModeBtn.type = "button";
  moveModeBtn.className = "action-feel-action-btn";
  moveModeBtn.dataset.testid = "action-feel-subtile-toggle";
  const updateMoveModeBtnLabel = (): void => {
    const cfg = scene.actionCombatState?.config ?? resolveActionCombatConfig(store.getCurrent());
    const subtileOn = cfg.subtileMovement && !cfg.fourWayMovement;
    moveModeBtn.textContent = subtileOn ? "이동: 자유(1px)" : "이동: 격자(16px)";
    moveModeBtn.classList.toggle("is-active", subtileOn);
  };
  moveModeBtn.addEventListener("click", () => {
    const raw = currentRawActionCombat();
    const currentlySubtile = raw.fourWayMovement !== true && raw.subtileMovement !== false;
    const next = normalizeActionCombatConfig({
      ...raw,
      enabled: true,
      ...(currentlySubtile ? { subtileMovement: false } : { subtileMovement: undefined, fourWayMovement: undefined }),
    })!;
    applyLivePatch(next);
    statusLine.textContent = currentlySubtile
      ? "고전 16px 타일 격자 스텝 이동으로 전환됨"
      : "1px 서브타일 자유 이동 + 모서리 슬라이딩 활성!";
    moveModeBtn.blur();
  });

  actionsRow.append(moveModeBtn, hitboxBtn, refillBtn, ...(onSpawnDummy ? [dummyBtn] : []));

  const saveBtn = document.createElement("button");
  saveBtn.type = "button";
  saveBtn.className = "action-feel-save-btn";
  saveBtn.dataset.testid = "action-feel-save-btn";
  saveBtn.textContent = "현재 손맛 에디터 프로젝트에 저장";
  saveBtn.addEventListener("click", () => {
    const snapshotCfg = currentRawActionCombat();
    store.update(
      (draft) => {
        draft.system.actionCombat = normalizeActionCombatConfig({
          ...(draft.system.actionCombat ?? {}),
          ...snapshotCfg,
          enabled: true,
        });
      },
      { scope: "database", label: "액션 손맛 실시간 튜닝 저장" },
    );
    statusLine.textContent = "✓ 에디터 프로젝트(System.actionCombat)에 저장됨";
    saveBtn.blur();
  });

  function syncControlsFromState(): void {
    const cfg = scene.actionCombatState?.config ?? resolveActionCombatConfig(store.getCurrent());
    for (const [id, btn] of presetButtons) {
      btn.classList.toggle("is-active", cfg.ruleset !== "soulslike" && cfg.feelPreset === id);
    }
    soulsBtn.classList.toggle("is-active", cfg.ruleset === "soulslike");
    for (const [key, entry] of sliderInputs) {
      const val = cfg[key];
      entry.input.value = String(val);
      entry.readout.textContent = entry.spec.format(val);
    }
    updateMoveModeBtnLabel();
    updateHitboxBtnLabel();
  }

  function setOpen(open: boolean): void {
    panel.hidden = !open;
    root.classList.toggle("is-open", open);
    toggleBtn.classList.toggle("is-open", open);
    if (open) syncControlsFromState();
  }

  toggleBtn.addEventListener("click", () => {
    setOpen(Boolean(panel.hidden));
    toggleBtn.blur();
  });
  closeBtn.addEventListener("click", () => {
    setOpen(false);
    closeBtn.blur();
  });

  const onKeyDown = (event: KeyboardEvent): void => {
    if (event.key !== "F8" || event.repeat) return;
    const tag = (event.target as HTMLElement | null)?.tagName;
    if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") {
      if (!panel.contains(event.target as Node)) return;
    }
    event.preventDefault();
    event.stopPropagation();
    setOpen(Boolean(panel.hidden));
  };
  window.addEventListener("keydown", onKeyDown, true);

  panel.append(header, presetRow, slidersBox, actionsRow, saveBtn, statusLine);
  root.append(toggleBtn, panel);
  host.append(root);
  syncControlsFromState();

  return {
    destroy(): void {
      window.removeEventListener("keydown", onKeyDown, true);
      root.remove();
    },
  };
}
