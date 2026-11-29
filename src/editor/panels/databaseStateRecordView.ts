import { damageTypeRatesFields } from "@/editor/panels/databaseDamageTypeRatesFields";
import { BATTLE_AURA_IDS, BATTLE_AURA_LABELS, normalizeBattleAura, resolveStateAura } from "@/assets/battleStateAuras";
import { partyPixelChoices } from "@/assets/partyPixelSheets";
import { numberField, selectField, selectLiteral, textField } from "@/editor/panels/databaseControls";
import { updateDatabaseRecord } from "@/editor/databaseActions";
import { resourcePickerControl } from "@/editor/panels/databaseResourcePickerDialog";
import { stateBehavior } from "@/battle/battleStates";
import { resolvedStateValues, stateOntologyFor } from "@/project/ontology/databaseStateOntology";
import type { StateRateGrade } from "@/project/ontology/databaseStateOntology";
import { stateEffectChips, type StateEffectChip } from "@/project/stateEffectChips";
import { store } from "@/project/store";
import { equipmentSlots } from "@/project/equipmentSlots";
import type { StateRecord } from "@/project/types";
import { el } from "@/util/dom";

const RATE_GRADES: readonly StateRateGrade[] = ["A", "B", "C", "D", "E"];
const RATE_GRADE_LABEL: Record<StateRateGrade, string> = {
  A: "약함",
  B: "조금 약함",
  C: "보통",
  D: "강함",
  E: "무효",
};

const REMOVAL_OPTIONS = ["전투 종료 후 유지", "전투 종료", "피격 또는 전투 종료", "즉시 해제", "턴 경과"] as const;
const RESTRICTION_OPTIONS = ["없음", "행동 불가", "아군에게 공격 불가", "스킬 사용 불가", "물리 공격 불가"] as const;
const GEN1_MAJOR_STATUS_OPTIONS = ["none", "poison", "toxic", "burn", "sleep", "freeze", "paralysis"] as const;
const VOLATILE_STATUS_OPTIONS = ["none", "confusion"] as const;

export function renderStateRecordForm(form: HTMLElement, state: StateRecord, onRename?: (name: string) => void): HTMLElement {
  const database = store.getCurrent().database;
  // 이 상태를 실제로 참조(stateEffects.stateId)하는 스킬만 — effect.kind === "switch" 는
  // 스위치 조작 스킬 여부일 뿐 상태 참조와 무관했다(P10, 삭제 가드 databaseReferences.ts와 동일 조건).
  const referencingSkills = database.skills.filter((skill) =>
    skill.stateEffects?.some((effect) => effect.stateId === state.id)
  );
  const referencingItems = database.items.filter((item) =>
    item.stateEffects?.some((effect) => effect.stateId === state.id)
  );
  // 사용자 재정의(record)를 우선, 없으면 ontology 기본값으로 병합.
  const ontology = resolvedStateValues(state.id, state.name, state);
  const baseOntology = stateOntologyFor(state.id, state.name);
  const chipHost = el("div", { class: "db-state-effect-chips", dataset: { testid: "db-state-effect-chips" } });
  const paintChips = (): void => {
    const current = store.getCurrent().database.states.find((entry) => entry.id === state.id) ?? state;
    chipHost.replaceChildren(...stateEffectChipNodes(current, 6));
    const listed = [...(chipHost.ownerDocument?.querySelectorAll(".db-state-chip-row") ?? [])]
      .find((node) => (node as HTMLElement).dataset?.testid === `db-state-chips-${state.id}`);
    if (listed) listed.replaceChildren(...stateEffectChipNodes(current, 2));
  };
  const update = (patch: Partial<StateRecord>): void => {
    updateDatabaseRecord("states", state.id, patch);
    paintChips();
  };
  paintChips();
  const advancedPanels: HTMLElement[] = [];
  const advanced = (node: HTMLElement): HTMLElement => {
    advancedPanels.push(node);
    return node;
  };
  const toggle = advancedToggle(advancedPanels);

  form.append(
    el("div", {
      class: "db-state-oprn-workbench",
      dataset: { testid: "db-states-oprn-workbench" },
      children: [
        titledPanel(stateNameTitle(state, update, onRename), [
          chipHost,
          stateIconSlot(state.id),
          selectLiteral("해제 조건", "db-state-removal-condition", ontology.removalCondition, REMOVAL_OPTIONS, (removalCondition) =>
            update({ removalCondition })
          ),
          selectLiteral("제한", "db-state-restriction", ontology.restriction, RESTRICTION_OPTIONS, (restriction) =>
            update({ restriction })
          ),
          numberField("우선도", "db-state-rating", ontology.rating, (priority) => update({ priority }), { min: 0, max: 100 }),
          numberField("전투 중(턴당%)", "db-state-hp-turn", numericRelease(state.hpReleaseTurn, baseOntology.hpTurn), (hpReleaseTurn) =>
            update({ hpReleaseTurn }), { min: -100, max: 100 }
          ),
          numberField("자연 회복(턴부터)", "db-state-recover-turn", ontology.recoverNaturallyFromTurn, (recoverNaturallyFromTurn) =>
            update({ recoverNaturallyFromTurn }), { min: 0, max: 999 }
          ),
          toggle.button,
        ], "db-state-panel-base"),
        advanced(panel("명중률 보정", [
          numberField("성공률", "db-state-accuracy", ontology.accuracyModifier, (accuracyModifier) =>
            update({ accuracyModifier }), { min: 0, max: 100 }
          ),
        ], "db-state-panel-acc")),
        advanced(panel("특수", [
          selectLiteral("주요 상태", "db-state-gen1-major-status", state.gen1MajorStatus ?? "none", GEN1_MAJOR_STATUS_OPTIONS, (gen1MajorStatus) =>
            update({ gen1MajorStatus: gen1MajorStatus === "none" ? undefined : gen1MajorStatus })
          ),
          selectLiteral("휘발 상태", "db-state-volatile-status", state.volatileStatus ?? "none", VOLATILE_STATUS_OPTIONS, (volatileStatus) =>
            update({ volatileStatus: volatileStatus === "none" ? undefined : volatileStatus })
          ),
          colorControl(ontology),
          ...specialFlags(baseOntology, state, update),
        ], "db-state-panel-special")),
        advanced(panel("상태 유효도", rateRows(ontology), "db-state-panel-rate")),
        advanced(panel("회복 방법", [
          numberField("회복 확률(%)", "db-state-recover-chance", ontology.recoverNaturallyChance, (recoverNaturallyChance) =>
            update({ recoverNaturallyChance }), { min: 0, max: 100 }
          ),
          numberField("피격 회복(%)", "db-state-hit-recover", ontology.recoverWhenHitChance, (recoverWhenHitChance) =>
            update({ recoverWhenHitChance }), { min: 0, max: 100 }
          ),
        ], "db-state-panel-heal")),
        advanced(panel("행동 제한", [
          readonlyControl("능력치", ontology.actorStatus, "db-state-actor-status"),
          readonlyControl("스킬 제한", ontology.skillLimit, "db-state-skill-limit"),
          readonlyControl("고정 항목", ontology.lockedParameters.join(", ") || "없음", "db-state-locked-params"),
        ], "db-state-panel-restrict")),
        advanced(panel("HP", [
          numberField("맵 이동(걸음당)", "db-state-hp-move", numericRelease(state.hpReleaseStep, baseOntology.hpMove), (hpReleaseStep) =>
            update({ hpReleaseStep }), { min: -999, max: 999 }
          ),
          // 명작 공백 #25: 걸음 효과 간격·치사 여부·N걸음 후 해제.
          numberField("걸음 효과 간격", "db-state-step-interval", state.fieldStepInterval ?? 1, (fieldStepInterval) =>
            update({ fieldStepInterval: Math.max(1, fieldStepInterval) }), { min: 1, max: 99 }
          ),
          numberField("N걸음 후 풀림(0=안 풀림)", "db-state-release-steps", state.releaseAfterSteps ?? 0, (releaseAfterSteps) =>
            update({ releaseAfterSteps: Math.max(0, releaseAfterSteps) }), { min: 0, max: 9999 }
          ),
          // 칼 기름 「다음 싸움 N번」 — 전투가 끝날 때마다 세어 N번째에 풀린다.
          numberField("전투 N번 뒤 풀림(0=안 풀림)", "db-state-release-battles", state.releaseAfterBattles ?? 0, (releaseAfterBattles) =>
            update({ releaseAfterBattles: releaseAfterBattles > 0 ? Math.min(99, Math.round(releaseAfterBattles)) : undefined }), { min: 0, max: 99 }
          ),
          numberField("걸음 피해로 쓰러짐(1=예)", "db-state-step-can-kill", state.fieldStepCanKill ? 1 : 0, (value) =>
            update({ fieldStepCanKill: value >= 1 }), { min: 0, max: 1 }
          ),
        ], "db-state-panel-hp")),
        advanced(panel("MP", [
          numberField("전투 중(턴당%)", "db-state-mp-turn", numericRelease(state.mpReleaseTurn, baseOntology.mpTurn), (mpReleaseTurn) =>
            update({ mpReleaseTurn }), { min: -100, max: 100 }
          ),
          numberField("맵 이동(걸음당)", "db-state-mp-move", numericRelease(state.mpReleaseStep, baseOntology.mpMove), (mpReleaseStep) =>
            update({ mpReleaseStep }), { min: -999, max: 999 }
          ),
        ], "db-state-panel-mp")),
        advanced(animationPanel(state, ontology, update)),
        referencePanel(referencingSkills.map((skill) => skill.name), referencingItems.map((item) => item.name)),
        // 배치는 DOM 순서가 아니라 패널이 직접 들고 있는 `db-state-panel-*` 클래스가 정한다.
        // 예전에는 states.css 가 nth-child(1..9) → grid-area 로 잡아서, 중간에 패널을
        // 하나 끼우면 이후 전부가 다른 영역으로 밀렸다(실제로 그렇게 깨졌고 이 주석이
        // 그 흔적이었다). 이제는 어디에 넣어도 안전하다.
        advanced(runtimeEffectsPanel(state, update)),
        advanced(panel("부위 손실", [
          selectLiteral("잃는 장비 슬롯", "db-state-disables-equip-slot", state.disablesEquipSlot ?? "",
            ["", ...equipmentSlots(store.getCurrent()).map((slot) => slot.id)], (slot) => update({ disablesEquipSlot: slot || undefined })),
          el("p", { class: "db-skill-card-note", text: "이 상태인 동안 그 슬롯 장비의 능력치를 잃습니다(팔 부상 → 무기 등)." }),
        ], "db-state-panel-part-loss")),
        advanced(panel("전투 오라", [
          selectField("걸려 있는 동안 몸에 남는 표시", "db-state-battle-aura", normalizeBattleAura(state.battleAura) ?? "", [
            { id: "", name: autoAuraLabel(state) },
            { id: "none", name: "끔" },
            ...BATTLE_AURA_IDS.map((id) => ({ id, name: BATTLE_AURA_LABELS[id] })),
          ], (aura) => update({ battleAura: aura || undefined })),
          el("p", { class: "db-skill-card-note", text: "retro2003 전투에서 이 상태가 걸린 동안 그 배틀러 몸에 계속 남는 색·입자 표시입니다(그림 시트 없음)." }),
        ], "db-state-panel-battle-aura")),
        el("div", { class: "db-state-summary", dataset: { testid: "db-state-ontology-summary" }, text: ontology.summary }),
      ],
    }),
  );
  toggle.paint();
  return form;
}

// ontology의 텍스트 형태(예: "매 턴 최대 HP의 -6%")에서 부호가 붙은 수치를 추출하거나,
// 이미 숫자로 저장된 값을 그대로 반환. 사용자가 아직 편집하지 않았다면 ontology에서 파생.
/** 상태 아이콘 고르기(StateRecord.iconResourceId) — 전투 상태 배지가 글자 대신 이 그림을 쓴다. 고르면 이 칸만 다시 그린다. */
function stateIconSlot(stateId: string): HTMLElement {
  const slot = el("div");
  const render = (): void => {
    const current = store.getCurrent().database.states.find((entry) => entry.id === stateId);
    slot.replaceChildren(resourcePickerControl({
      label: "아이콘",
      resourceId: current?.iconResourceId,
      kind: "icon",
      testid: "db-state-icon-resource",
      allowClear: true,
      dialogTitle: "상태 아이콘",
      queueKey: `state-icon-${stateId}`,
      onChange: (result) => updateDatabaseRecord("states", stateId, { iconResourceId: result.resourceId || undefined }),
      rerender: render,
    }));
  };
  render();
  return slot;
}

/**
 * 드문 칸(명중률·특수·유효도·회복·HP/MP·전투 규칙·애니메이션·부위 손실·오라)은 「고급」 뒤에 둔다
 * (btn-trim-r2, 오너 2026-11-24 「사용자는 많은 버튼을 원하지 않는다」 · 고칠 땐 머리줄 「말로 고치기」).
 * 패널은 격자 직계 자식 그대로 `hidden` 만 바꾼다 — grid-area 배치·testid·저장 경로가 그대로다.
 * 펼친 상태는 레코드를 바꾸거나 다시 그려도 유지한다.
 */
let stateAdvancedOpen = false;

function advancedToggle(panels: readonly HTMLElement[]): { readonly button: HTMLElement; readonly paint: () => void } {
  const button = el("button", {
    class: "btn small",
    attrs: { type: "button" },
    dataset: { testid: "db-state-advanced-toggle" },
  }) as HTMLButtonElement;
  const paint = (): void => {
    // 패널 CSS 가 display 를 정해 hidden 속성만으로는 안 숨는다 — 인라인 display 도 함께 끈다.
    for (const node of panels) {
      node.hidden = !stateAdvancedOpen;
      node.style.display = stateAdvancedOpen ? "" : "none";
    }
    button.textContent = stateAdvancedOpen ? "고급 접기" : "고급 — 명중·유효도·회복·전투 규칙…";
    button.setAttribute("aria-expanded", String(stateAdvancedOpen));
  };
  button.addEventListener("click", () => {
    stateAdvancedOpen = !stateAdvancedOpen;
    paint();
  });
  // 패널은 이 단추보다 뒤에 만들어진다 — 폼을 다 붙인 뒤 부르는 쪽이 칠한다.
  return { button, paint };
}

function stateEffectChipNodes(record: StateRecord, limit: number): HTMLElement[] {
  return stateEffectChips(record, limit).map((chip) => stateEffectChip(chip));
}

export function stateEffectChip(chip: StateEffectChip): HTMLElement {
  return el("span", { class: `db-state-chip is-${chip.tone}`, text: chip.label });
}

function numericRelease(value: number | undefined, ontologyText: string): number {
  if (value !== undefined) return value;
  const match = ontologyText.match(/-?\d+/);
  return match ? Number(match[0]) : 0;
}

function stateNameTitle(state: StateRecord, update: (patch: Partial<StateRecord>) => void, onRename?: (name: string) => void): HTMLElement {
  const input = el("input", {
    class: "db-state-title",
    attrs: { type: "text", "aria-label": "이름" },
    value: state.name,
    dataset: { testid: "db-field-name" },
  }) as HTMLInputElement;
  input.addEventListener("input", () => {
    update({ name: input.value });
    onRename?.(input.value);
  });
  return input;
}

function titledPanel(title: HTMLElement, children: readonly HTMLElement[], extraClass?: string): HTMLElement {
  return el("fieldset", {
    class: `db-advanced-panel db-state-panel${extraClass ? ` ${extraClass}` : ""}`,
    children: [el("legend", { children: [title] }), ...children],
  });
}

function panel(title: string, children: readonly HTMLElement[], extraClass?: string): HTMLElement {
  return el("fieldset", {
    class: `db-advanced-panel db-state-panel${extraClass ? ` ${extraClass}` : ""}`,
    children: [el("legend", { text: title }), ...children],
  });
}

// Gen1 규칙 knob 직접 저작. 온톨로지 텍스트 파싱 경로(restrictsActionFrom 등)는 영어
// 정규식인데 온톨로지 데이터는 한국어라 사실상 죽어 있다 — 그래서 위 "제한: 행동 불가"
// 드롭다운을 골라도 새 상태는 그대로 행동한다. 이 패널은 runtimeEffects 에 직접 써서
// 그 경로를 우회하고, 표시값은 stateBehavior() 의 실효값(재정의 없으면 온톨로지 폴백)이다.
function runtimeEffectsPanel(state: StateRecord, update: (patch: Partial<StateRecord>) => void): HTMLElement {
  const behavior = stateBehavior(state);
  const patchEffects = (effects: Partial<NonNullable<StateRecord["runtimeEffects"]>>): void =>
    update({ runtimeEffects: effects });
  return panel("전투 규칙 (Gen1 knob)", [
    checkControl("행동 불가", "db-state-rt-restricts", behavior.restrictsAction, (restrictsAction) =>
      patchEffects({ restrictsAction })
    ),
    numberField("턴당 HP 피해(%)", "db-state-rt-hp-percent", behavior.hpDamagePercentPerTurn, (hpDamagePercentPerTurn) =>
      patchEffects({ hpDamagePercentPerTurn }), { min: 0, max: 100, step: 0.05 }
    ),
    numberField("턴당 HP 회복(%)", "db-state-rt-hp-heal-percent", behavior.hpHealPercentPerTurn, (hpHealPercentPerTurn) =>
      patchEffects({ hpHealPercentPerTurn }), { min: 0, max: 100, step: 0.05 }
    ),
    checkControl("스킬 사용 불가", "db-state-rt-blocks-skill", behavior.blocksSkillUse, (blocksSkillUse) =>
      patchEffects({ blocksSkillUse })
    ),
    numberField("공격 배율", "db-state-rt-attack-mult", behavior.attackMultiplier, (attackMultiplier) =>
      patchEffects({ attackMultiplier }), { min: 0, max: 10, step: 0.05 }
    ),
    numberField("방어 배율", "db-state-rt-defense-mult", behavior.defenseMultiplier, (defenseMultiplier) =>
      patchEffects({ defenseMultiplier }), { min: 0, max: 10, step: 0.05 }
    ),
    numberField("민첩 배율", "db-state-rt-agility-mult", behavior.agilityMultiplier, (agilityMultiplier) =>
      patchEffects({ agilityMultiplier }), { min: 0, max: 10, step: 0.05 }
    ),
    checkControl("전투 종료 시 해제", "db-state-rt-remove-on-end", behavior.removeOnBattleEnd, (removeOnBattleEnd) =>
      patchEffects({ removeOnBattleEnd })
    ),
    checkControl("전투 불능으로 침 (석화 — 전원이면 패배)", "db-state-rt-incapacitates", state.runtimeEffects?.incapacitates === true, (incapacitates) =>
      patchEffects({ incapacitates: incapacitates ? true : undefined })
    ),
    numberField("피해를 MP 로 (0~1)", "db-state-rt-damage-to-mp", state.runtimeEffects?.damageToMpRate ?? 0, (damageToMpRate) =>
      patchEffects({ damageToMpRate: damageToMpRate > 0 ? Math.min(1, damageToMpRate) : undefined }), { min: 0, max: 1, step: 0.05 }
    ),
    ...retroGimmickControls(state, patchEffects),
    // 감정 계열·단계(battleEmotion). 같은 계열을 다시 걸면 단계가 오른다. 계열 상성은 시스템 → 전투 자원.
    emotionFamilyControl(state, update),
    numberField("감정 단계", "db-state-emotion-tier", state.emotion?.tier ?? 1, (tier) => {
      const family = store.getCurrent().database.states.find((entry) => entry.id === state.id)?.emotion?.family;
      if (family) update({ emotion: { family, tier } });
    }, { min: 1, max: 9 }, state.emotion ? undefined : { disabled: true, disabledReason: "감정 계열을 먼저 적으세요." }),
    el("div", {
      // db-state-summary 를 쓰면 안 된다 — 그 클래스에 grid-area: summary 가 박혀 있어
      // 온톨로지 요약 칸과 겹쳐 찌그러진다(실제로 그렇게 깨졌다).
      class: "db-state-runtime-hint",
      dataset: { testid: "db-state-runtime-hint" },
      // 위 "HP > 전투 중(턴당%)" 필드는 정수 파서를 타서 6.25 가 0 으로 뭉개진다. 소수는 여기로.
      text: "Gen1에서 화상은 공격력을 절반으로 낮추고 턴마다 최대 HP의 6.25%를 깎습니다. 독도 같은 피해를 줍니다. 전투 중 적용되는 배율의 범위는 0.4~2.5입니다.",
    }),
  ], "db-state-runtime-panel");
}

/** 감정 계열 이름 입력. 비우면 감정 상태가 아니다. */
function emotionFamilyControl(state: StateRecord, update: (patch: Partial<StateRecord>) => void): HTMLElement {
  const input = el("input", {
    attrs: { type: "text", maxlength: "24", placeholder: "예: 기쁨 · 분노 · 슬픔" },
    value: state.emotion?.family ?? "",
    dataset: { testid: "db-state-emotion-family" },
  }) as HTMLInputElement;
  input.addEventListener("change", () => {
    const family = input.value.trim();
    const tier = store.getCurrent().database.states.find((entry) => entry.id === state.id)?.emotion?.tier ?? 1;
    update({ emotion: family ? { family, tier } : undefined });
  });
  return el("label", { class: "db-state-control", children: [el("span", { text: "감정 계열" }), input] });
}

function checkControl(label: string, testid: string, checked: boolean, onChange: (value: boolean) => void): HTMLElement {
  const input = el("input", { attrs: { type: "checkbox" }, dataset: { testid } }) as HTMLInputElement;
  input.checked = checked;
  input.addEventListener("change", () => onChange(input.checked));
  return el("label", { class: "db-state-check", children: [input, el("span", { text: label })] });
}

/**
 * 파생 값(온톨로지에서 계산돼 여기서는 못 고치는 값)은 **입력처럼 보이면 안 된다**.
 * 예전에는 `<input readonly>` 였고 테두리·배경·높이·폰트가 옆의 살아 있는 숫자 필드와
 * 똑같아서, 클릭해 타이핑해도 아무 일이 안 일어나는데 이유를 알 수 없었다(감사 G 축).
 * 값은 칩으로 두고 "어디서 온 값인지"를 함께 적는다.
 */
function readonlyControl(label: string, value: string, testid: string): HTMLElement {
  return el("div", {
    class: "db-state-control db-state-derived",
    children: [
      el("span", { text: label }),
      el("output", { class: "db-state-derived-value", dataset: { testid }, text: value }),
    ],
  });
}

function colorControl(ontology: ReturnType<typeof stateOntologyFor>): HTMLElement {
  return el("label", {
    class: "db-state-control db-state-color-control",
    children: [
      el("span", { text: "색상" }),
      el("i", { attrs: { "aria-hidden": "true", style: `background:${ontology.colorHex}` } }),
      // 색상도 온톨로지 파생값이라 여기서는 못 바꾼다 — readonly 입력으로 위장하지 않는다.
      el("output", { class: "db-state-derived-value", dataset: { testid: "db-state-color" }, text: ontology.color }),
    ],
  });
}

// 특수 플래그 — ontology에서 파생된 후보에 대해 현재 record의 선택 상태를 반영.
const ALL_FLAGS = ["100% 회피", "마법 반사", "장비 고정", "회피 불가", "장비 고정 영향 없음"] as const;

function specialFlags(
  baseOntology: ReturnType<typeof stateOntologyFor>,
  state: StateRecord,
  update: (patch: Partial<StateRecord>) => void
): HTMLElement[] {
  const active = new Set(state.specialFlags ?? baseOntology.specialFlags);
  return ALL_FLAGS.map((flag) => {
    const input = el("input", { attrs: { type: "checkbox" } }) as HTMLInputElement;
    input.checked = active.has(flag);
    input.addEventListener("change", () => {
      const next = new Set(active);
      if (input.checked) next.add(flag);
      else next.delete(flag);
      update({ specialFlags: [...next] });
    });
    return el("label", { class: "db-state-check", children: [input, el("span", { text: flag })] });
  });
}

let rateRowSequence = 0;

function rateRows(ontology: ReturnType<typeof stateOntologyFor>): HTMLElement[] {
  return RATE_GRADES.map((grade) => {
    // 등급 글자(b)를 읽기 전용 칸의 이름으로 잇는다 — 예전에는 칸 이름이 비어 화면 낭독기가 값(「90%」)만
    // 읽었다(V-database-03).
    const labelId = `db-state-rate-label-${++rateRowSequence}`;
    return el("div", {
      class: `db-state-rate-row grade-${grade.toLowerCase()}`,
      dataset: { testid: `db-state-rate-${grade}` },
      children: [
        el("b", { text: RATE_GRADE_LABEL[grade], attrs: { id: labelId } }),
        el("input", { attrs: { readonly: "true", type: "text", "aria-labelledby": labelId }, value: `${ontology.rates[grade]}%` }),
      ],
    });
  });
}

function animationPanel(
  state: StateRecord,
  ontology: ReturnType<typeof stateOntologyFor>,
  update: (patch: Partial<StateRecord>) => void
): HTMLElement {
  const index = state.animationIndex ?? ontology.animationIndex;
  return panel("애니메이션", [
    el("div", { class: "db-state-animation-preview", text: "상태" }),
    numberField("번호", "db-state-animation-index", index, (animationIndex) => update({ animationIndex }), { min: 0, max: 999 }),
  ], "db-state-panel-anim");
}

function referencePanel(skills: readonly string[], items: readonly string[]): HTMLElement {
  return el("fieldset", {
    class: "db-advanced-panel db-state-panel db-state-reference-panel",
    dataset: { testid: "db-state-references" },
    children: [
      el("legend", { text: "참조" }),
      ...collapsedNames("스킬", skills, "(참조하는 스킬 없음)"),
      ...collapsedNames("아이템", items, "(참조하는 아이템 없음)"),
    ],
  });
}

function collapsedNames(title: string, values: readonly string[], emptyText: string): HTMLElement[] {
  const head = el("h4", { text: title });
  if (!values.length) return [head, el("div", { class: "empty-hint", text: emptyText })];
  const shown = values.slice(0, 3).map((value) => el("div", { class: "db-ref-row", text: value }));
  const rest = values.slice(3);
  if (!rest.length) return [head, ...shown];
  return [head, ...shown, el("details", {
    class: "db-state-ref-more",
    children: [
      el("summary", { text: `${rest.length}개 더` }),
      ...rest.map((value) => el("div", { class: "db-ref-row", text: value })),
    ],
  })];
}

/**
 * 레트로 전투 기믹 — 스톱(게이지 정지)·버서크(무작위 강제 공격)·프로텍트/실드(물리·마법 방어 배율)·
 * 속성 등급 덮어쓰기(젖음·기름 → 약점). 예전엔 조수 도구(dbTools stateRecordSchema)로만 저작할 수 있었다.
 * 값은 state.runtimeEffects 에 저장되고 battleStates.stateBehavior 가 그대로 읽는다.
 */
function retroGimmickControls(
  state: StateRecord,
  patchEffects: (effects: Partial<NonNullable<StateRecord["runtimeEffects"]>>) => void
): HTMLElement[] {
  const fx = (): NonNullable<StateRecord["runtimeEffects"]> =>
    store.getCurrent().database.states.find((entry) => entry.id === state.id)?.runtimeEffects ?? {};
  const multiplier = (label: string, testid: string, key: "physicalDefenseMultiplier" | "magicDefenseMultiplier"): HTMLElement =>
    numberField(label, testid, fx()[key] ?? 1, (value) => patchEffects({ [key]: value > 0 && value !== 1 ? value : undefined }), { min: 0, max: 10, step: 0.05 });
  const elements = store.getCurrent().database.elements ?? [];
  const elementRows = elements.map((element) => {
    const options = [{ id: "", name: "덮어쓰지 않음" }, ...RATE_GRADES.map((grade) => ({ id: grade, name: `${grade} · ${RATE_GRADE_LABEL[grade]}` }))];
    return selectField(`속성 ${element.name}`, `db-state-rt-element-${element.id}`, fx().elementRates?.[element.id] ?? "", options, (grade) => {
      const next: Record<string, StateRateGrade> = { ...(fx().elementRates ?? {}) };
      if (grade) next[element.id] = grade as StateRateGrade;
      else delete next[element.id];
      patchEffects({ elementRates: Object.keys(next).length ? next : undefined });
    });
  });
  return [
    checkControl("스톱 — ATB 게이지 정지·행동 불가", "db-state-rt-freezes-gauge", fx().freezesGauge === true, (freezesGauge) =>
      patchEffects({ freezesGauge: freezesGauge ? true : undefined })
    ),
    selectField("강제 행동", "db-state-rt-forced-action", fx().forcedAction ?? "", [
      { id: "", name: "없음" },
      { id: "attackRandom", name: "버서크 — 명령 없이 무작위 상대를 통상 공격" },
      { id: "rage", name: "폭주 — 정해진 몬스터의 행동 표대로 자동 행동" },
    ], (forcedAction) => patchEffects({ forcedAction: forcedAction === "attackRandom" || forcedAction === "rage" ? forcedAction : undefined })),
    selectField("칼 기름 — 통상 공격 속성 (무기 대신)", "db-state-rt-attack-element", fx().attackElementId ?? "", [{ id: "", name: "무기 그대로" }, ...elements.map((element) => ({ id: element.id, name: element.name }))], (attackElementId) =>
      patchEffects({ attackElementId: attackElementId || undefined })
    ),
    textField("트랜스 — 이 상태인 동안 더해지는 기술 ID(쉼표)", "db-state-rt-grant-skills", (fx().grantSkillIds ?? []).join(", "), (value) => {
      const ids = value.split(",").map((id) => id.trim()).filter(Boolean).slice(0, 12);
      patchEffects({ grantSkillIds: ids.length ? ids : undefined });
    }),
    numberField("반격 % (물리에 맞으면 통상 공격)", "db-state-rt-counter", fx().counterChance ?? 0, (value) =>
      patchEffects({ counterChance: value > 0 ? Math.min(100, value) : undefined }), { min: 0, max: 100, step: 5 }
    ),
    numberField("회피 % (물리 명중 감소, 최대 95)", "db-state-rt-evasion", fx().evasionChance ?? 0, (value) =>
      patchEffects({ evasionChance: value > 0 ? Math.min(95, value) : undefined }), { min: 0, max: 95, step: 5 }
    ),
    checkControl("도발 — 상대가 단일 대상으로 먼저 노린다", "db-state-rt-taunt", fx().taunt === true, (taunt) =>
      patchEffects({ taunt: taunt ? true : undefined })
    ),
    checkControl("감싸기 — 빈사(HP ¼ 이하) 아군 대신 물리 공격을 맞는다", "db-state-rt-cover", fx().cover === true, (cover) =>
      patchEffects({ cover: cover ? true : undefined })
    ),
    checkControl("리플렉 — 단일 마법을 시전자에게 튕긴다", "db-state-rt-reflect", fx().reflect === true, (reflect) =>
      patchEffects({ reflect: reflect ? true : undefined })
    ),
    numberField("리레이즈 — 쓰러지면 HP % 로 한 번 부활 (0 = 끔)", "db-state-rt-reraise", fx().reraisePercent ?? 0, (value) =>
      patchEffects({ reraisePercent: value > 0 ? Math.min(100, value) : undefined }), { min: 0, max: 100, step: 5 }
    ),
    numberField("선고 — 자기 차례 N 번 뒤 전투 불능 (0 = 끔)", "db-state-rt-doom", fx().doomTurns ?? 0, (value) =>
      patchEffects({ doomTurns: value > 0 ? Math.min(9, Math.round(value)) : undefined }), { min: 0, max: 9, step: 1 }
    ),
    checkControl("좀비 — HP 회복이 피해로 뒤집힌다", "db-state-rt-invert-healing", fx().invertHealing === true, (invertHealing) =>
      patchEffects({ invertHealing: invertHealing ? true : undefined })
    ),
    transformControl(fx().transformResourceId, (transformResourceId) => patchEffects({ transformResourceId: transformResourceId || undefined })),
    ...damageTypeRatesFields("db-state-rt-damage-type", () => fx().damageTypeRates, (damageTypeRates) => patchEffects({ damageTypeRates }), () => undefined),
    multiplier("물리 피해 방어 배율 (프로텍트)", "db-state-rt-physical-defense", "physicalDefenseMultiplier"),
    multiplier("마법 피해 방어 배율 (실드)", "db-state-rt-magic-defense", "magicDefenseMultiplier"),
    ...(elementRows.length
      ? [el("p", { class: "db-skill-card-note", text: "이 상태인 동안 대상의 속성 등급을 덮어씁니다(젖음 → 번개 약점 등). A 가 가장 약합니다." }), ...elementRows]
      : []),
  ];
}

/** 변신 그림 고르기: 파티원 9칸 시트(짐승·몬스터 칩) 목록. 조수가 넣은 다른 id(적 몬스터 그림 등)도 그대로 보인다. */
function transformControl(current: string | undefined, onChange: (resourceId: string) => void): HTMLElement {
  return selectField("변신 — 이 상태인 동안 전투 그림", "db-state-rt-transform", current ?? "", partyPixelChoices("변신 안 함", current), onChange);
}

/** 자동 오라 이름 — 저자 지정(battleAura)을 빼고 id·몬스터 주 상태로 고른 것. */
function autoAuraLabel(state: { readonly id: string; readonly gen1MajorStatus?: string }): string {
  const aura = resolveStateAura(state.id, { gen1MajorStatus: state.gen1MajorStatus });
  return aura ? `자동 — ${BATTLE_AURA_LABELS[aura]}` : "자동 (없음)";
}
