// 자료집 「스킬 → 연계기」 하위 보기 — 크로노 트리거식 듀얼·트리플·4인 테크를 한 화면에서 만든다(2026-10-24).
//
// 연계기는 SkillRecord 의 comboActorIds·comboRequires·comboMpCosts·comboCombinedStats 다(전투 「연계」 명령이 연다).
// 스킬 편집 탭에서도 고칠 수 있지만 칸이 흩어져 있어 「누가 누구와, 무엇을 배우면, 몇 MP 씩」을 한 카드로 모았다.
// 조수 도구 upsert_combo_tech / list_combo_techs 와 같은 필드를 쓴다. 미리보기 줄은 전투 도움말 창과 같은 문장(skillHelp).
import { skillHelp, skillHelpTagLine } from "@/battle/skillHelp";
import { addDatabaseRecord, updateDatabaseRecord } from "@/editor/databaseActions";
import { recordProjectSnapshot } from "@/editor/mapEditHistory";
import { numberField, selectField, textField, toggleSwitch } from "@/editor/panels/databaseControls";
import { fieldSkillFields } from "@/editor/panels/databaseFieldSkillForm";
import { retroChoreographyPicker } from "@/editor/panels/databaseSkillRetroPicker";
import { sectionCard } from "@/editor/panels/databaseWorkspace";
import { normalizeBattleFanfare, resolveBattleFanfare } from "@/project/battleFanfare";
import { isFieldCommandMode } from "@/project/battleMethod";
import { store } from "@/project/store";
import { COMBO_MAX_ACTORS } from "@/project/databaseRecordModel";
import type { Project, SkillRecord } from "@/project/types";
import { el } from "@/util/dom";
import {
  BATTLE_COMBO_CUT_INS,
  BATTLE_COMBO_CUT_IN_LABELS,
  BATTLE_COMBO_FXS,
  BATTLE_COMBO_FX_LABELS,
  comboTint,
  normalizeBattleStaging,
  normalizeComboStaging,
  resolveBattleStaging,
  type BattleComboCutIn,
  type BattleComboFx,
  type ComboStaging,
} from "@/project/battleStaging";

const NONE = "";
let commonStagingCollapsed = true;

const SCOPES: readonly { readonly id: SkillRecord["scope"]; readonly name: string }[] = [
  { id: "enemy", name: "적 1명" },
  { id: "allEnemies", name: "적 전체" },
  { id: "ally", name: "아군 1명" },
  { id: "allAllies", name: "아군 전체" },
  { id: "self", name: "자신" },
];

function isComboTech(skill: SkillRecord): boolean {
  return (skill.comboActorIds?.length ?? 0) >= 2;
}

/** 이 배우가 배울 수 있는 기술(배우·직업 습득표) — 해금 조건 고르기 후보. 연계기 자신은 뺀다. */
function learnableSkills(project: Project, actorId: string): { id: string; name: string }[] {
  const actor = project.database.actors.find((record) => record.id === actorId);
  if (!actor) return [];
  const classRecord = project.database.classes.find((record) => record.id === actor.classId);
  const rows = [...(actor.learnedSkills ?? []), ...(classRecord?.learnedSkills ?? [])];
  const seen = new Set<string>();
  const out: { id: string; name: string }[] = [];
  for (const row of rows.sort((a, b) => a.level - b.level)) {
    if (seen.has(row.skillId)) continue;
    seen.add(row.skillId);
    const skill = project.database.skills.find((record) => record.id === row.skillId);
    if (!skill || isComboTech(skill)) continue;
    out.push({ id: skill.id, name: `Lv${row.level} ${skill.name}` });
  }
  return out;
}

function memberEditor(project: Project, skill: SkillRecord, slot: number, rerender: () => void): HTMLElement {
  const members = [...(skill.comboActorIds ?? [])];
  const actorId = members[slot] ?? NONE;
  const actorOptions = [
    ...(slot >= 2 ? [{ id: NONE, name: slot === 2 ? "(없음 — 듀얼)" : "(없음)" }] : []),
    ...project.database.actors.map((actor) => ({ id: actor.id, name: actor.name })),
  ];
  const actorSelect = selectField(slot === 0 ? "시전자" : `동료 ${slot}`, `db-combo-member-${skill.id}-${slot}`, actorId, actorOptions, (value) => {
    const next = [...members];
    if (value === NONE) next.splice(slot, 1);
    else next[slot] = value;
    const unique = next.filter((id, index) => id && next.indexOf(id) === index);
    if (unique.length < 2) return rerender();
    // 빠진 배우의 조건·몫은 함께 지운다.
    updateDatabaseRecord("skills", skill.id, {
      comboActorIds: unique,
      comboRequires: (skill.comboRequires ?? []).filter((row) => unique.includes(row.actorId)),
      comboMpCosts: (skill.comboMpCosts ?? []).filter((row) => unique.includes(row.actorId)),
    });
    rerender();
  });
  if (!actorId) return el("div", { class: "db-combo-member", children: [actorSelect] });
  const share = skill.comboMpCosts?.find((row) => row.actorId === actorId)?.mp ?? skill.mpCost.flat;
  const mp = numberField("MP 몫", `db-combo-mp-${skill.id}-${slot}`, share, (value) => {
    const rest = (skill.comboMpCosts ?? []).filter((row) => row.actorId !== actorId);
    updateDatabaseRecord("skills", skill.id, { comboMpCosts: [...rest, { actorId, mp: Math.max(0, Math.trunc(value)) }] });
  }, { min: 0, max: 999 });
  const required = skill.comboRequires?.find((row) => row.actorId === actorId)?.skillId ?? NONE;
  const requires = selectField("배워야 하는 기술", `db-combo-requires-${skill.id}-${slot}`, required, [
    { id: NONE, name: "(조건 없음)" },
    ...learnableSkills(project, actorId),
  ], (value) => {
    const rest = (skill.comboRequires ?? []).filter((row) => row.actorId !== actorId);
    updateDatabaseRecord("skills", skill.id, { comboRequires: value ? [...rest, { actorId, skillId: value }] : rest });
    rerender();
  });
  return el("div", { class: "db-combo-member", dataset: { testid: `db-combo-member-row-${skill.id}-${slot}` }, children: [actorSelect, mp, requires] });
}

function techCard(project: Project, skill: SkillRecord, rerender: () => void): HTMLElement {
  const help = skillHelp(project, skill);
  const preview = el("div", {
    class: "db-combo-preview",
    dataset: { testid: `db-combo-preview-${skill.id}` },
    children: [
      el("strong", { text: (help.comboNames ?? []).join(" × ") }),
      el("span", { text: help.cost }),
      el("span", { text: skillHelpTagLine(help) }),
    ],
  });
  const members = el("div", {
    class: "db-combo-members",
    // 빈 칸은 하나만 더 보인다(듀얼이면 셋째 칸까지, 트리플이면 넷째 칸까지).
    children: Array.from({ length: Math.min(COMBO_MAX_ACTORS, Math.max(3, (skill.comboActorIds?.length ?? 0) + 1)) }, (_, slot) => memberEditor(project, skill, slot, rerender)),
  });
  const elements = [{ id: NONE, name: "(없음)" }, ...(project.database.elements ?? []).map((element) => ({ id: element.id, name: element.name }))];
  const hits = skill.hitSequence?.length ?? 1;
  const descField = textField("설명(전투 도움말 창)", `db-combo-description-${skill.id}`, skill.description, (value) => updateDatabaseRecord("skills", skill.id, { description: value }));
  descField.style.gridColumn = "1 / -1";
  descField.style.flex = "1 1 100%";
  const descInput = descField.querySelector<HTMLInputElement>("input");
  if (descInput) {
    descInput.style.minWidth = "260px";
    descInput.style.width = "100%";
  }
  const body = el("div", {
    class: "db-combo-fields",
    children: [
      textField("이름", `db-combo-name-${skill.id}`, skill.name, (value) => updateDatabaseRecord("skills", skill.id, { name: value })),
      descField,
      selectField("대상", `db-combo-scope-${skill.id}`, skill.scope, SCOPES, (value) => { updateDatabaseRecord("skills", skill.id, { scope: value as SkillRecord["scope"] }); rerender(); }),
      selectField("속성", `db-combo-element-${skill.id}`, skill.elementId ?? NONE, elements, (value) => { updateDatabaseRecord("skills", skill.id, { elementId: value || undefined }); rerender(); }),
      numberField("위력", `db-combo-power-${skill.id}`, skill.power, (value) => updateDatabaseRecord("skills", skill.id, { power: Math.trunc(value) }), { min: 0, max: 999 }),
      numberField("타수", `db-combo-hits-${skill.id}`, hits, (value) => {
        const count = Math.max(1, Math.min(8, Math.trunc(value)));
        updateDatabaseRecord("skills", skill.id, { hitSequence: count > 1 ? Array.from({ length: count }, () => 1) : undefined });
      }, { min: 1, max: 8 }),
      toggleSwitch("합체 능력치(참가자 공격력·마력 합)", `db-combo-combined-${skill.id}`, skill.comboCombinedStats === true, (checked) => {
        updateDatabaseRecord("skills", skill.id, { comboCombinedStats: checked || undefined });
        rerender();
      }),
    ],
  });
  // 연계기 연출(comboStaging) — 색·착탄 흔들림·느린 화면·제목 위 글. 전역 세기는 「전투 화면 › 전투 연출」.
  const staging = skill.comboStaging ?? {};
  const saveStaging = (patch: Partial<ComboStaging>): void => {
    const next = normalizeComboStaging({ ...staging, ...patch });
    updateDatabaseRecord("skills", skill.id, { comboStaging: next });
    rerender();
  };
  const tintInput = el("input", { attrs: { type: "color", value: comboTint(skill) }, dataset: { testid: `db-combo-tint-${skill.id}` } }) as HTMLInputElement;
  tintInput.addEventListener("change", () => saveStaging({ tint: tintInput.value }));
  const stagingCard = sectionCard({
    title: "컷인 · 착탄 연출",
    hint: "얼굴 교차 → 참가자별 빛 → 합쳐진 마무리",
    collapsible: true,
    collapsed: true,
    children: [
      el("label", { class: "db-combo-tint", children: [el("span", { text: "색(번쩍임·오라·제목)" }), tintInput] }),
      selectField("착탄 흔들림", `db-combo-shake-${skill.id}`, staging.shake ?? "", [
        { id: "", name: "기본(셋 이상 강하게·듀얼 약하게)" }, { id: "none", name: "없음" }, { id: "light", name: "약하게" }, { id: "heavy", name: "강하게" },
      ], (value) => saveStaging({ shake: (value || undefined) as ComboStaging["shake"] })),
      toggleSwitch("착탄 순간 느린 화면", `db-combo-slowmo-${skill.id}`, staging.slowMo !== false, (checked) => saveStaging({ slowMo: checked ? undefined : false })),
      textField("제목 위 작은 글", `db-combo-kicker-${skill.id}`, staging.kicker ?? "", (value) => saveStaging({ kicker: value || undefined })),
    ],
  });
  const fieldMode = isFieldCommandMode(project);
  const choreography = sectionCard({
    title: "도트 연출",
    hint: "연계기답게 큰 연출을 고른다",
    collapsible: true,
    collapsed: true,
    children: [retroChoreographyPicker(skill, rerender)],
  });
  choreography.hidden = fieldMode;
  if (fieldMode) choreography.style.display = "none";

  const fieldComboCard = fieldMode
    ? sectionCard({
      title: "현장 공간 합체기 도형",
      hint: "아군들의 실제 맵 타일 위치를 잇는 사슬·교차·삼각 결계 범위를 설계합니다",
      testid: `db-combo-field-skill-${skill.id}`,
      collapsible: true,
      collapsed: false,
      children: fieldSkillFields(skill, rerender),
    })
    : null;

  const actorCount = skill.comboActorIds?.length ?? 2;
  const card = sectionCard({
    title: skill.name,
    hint: `${actorCount}인 연계기 · ${help.cost}`,
    testid: `db-combo-tech-${skill.id}`,
    children: [
      preview,
      members,
      body,
      ...(fieldComboCard ? [fieldComboCard] : []),
      stagingCard,
      choreography,
    ],
  });
  card.dataset.skillId = skill.id;
  return card;
}

export function renderComboTechTab(host: HTMLElement, rerender: () => void): void {
  const project = store.getCurrent();
  const fieldMode = isFieldCommandMode(project);
  const techs = project.database.skills.filter(isComboTech);
  const add = el("button", { class: "db-combo-add", text: "새 연계기", attrs: { type: "button" }, dataset: { testid: "db-combo-add" } });
  add.disabled = project.database.actors.length < 2;
  add.addEventListener("click", () => {
    const [first, second] = project.system.startActorIds?.length && project.system.startActorIds.length >= 2
      ? project.system.startActorIds
      : project.database.actors.map((actor) => actor.id);
    const id = addDatabaseRecord("skills");
    updateDatabaseRecord("skills", id, {
      name: "새 연계기",
      description: "두 사람이 힘을 합친다.",
      comboActorIds: [first!, second!],
      power: 60,
      hitSequence: [1, 1],
      ...(fieldMode
        ? {
          fieldSkill: {
            shape: "ray",
            rangeTiles: 6,
            radiusTiles: 1.5,
            comboZone: "betweenLine",
            lineOfSight: "ignoreWalls",
            element: "physical",
            breaksCharge: true,
          },
        }
        : {}),
    });
    rerender();
  });
  const intro = el("p", {
    class: "db-combo-intro",
    text: fieldMode
      ? "현장 커맨드 연계기는 참가자 전원의 ATB가 차고 각자 서 있는 맵 타일이 맺는 공간 도형(아군 사슬·X자 교차·삼각 결계) 안에 적이나 거대보스 부위가 들어올 때 발동합니다."
      : "연계기는 참가자 전원이 준비되고 각자 MP 몫이 있을 때 전투 명령 「연계」에 뜹니다. 쓰면 참가자 모두의 차례를 쓰고 「연계!」 띠와 도트 연출이 나옵니다. "
        + "「배워야 하는 기술」을 정하면 그 기술을 배우는 순간 결과 화면에 「새 연계기!」 카드가 뜹니다.",
  });
  const staging = resolveBattleStaging(project.system.battleStaging);
  const fanfare = resolveBattleFanfare(project.system.battleFanfare);
  const commonStagingCard = sectionCard({
    title: "공통 연계기 연출",
    hint: "모든 연계기에 함께 적용됩니다",
    testid: "db-combo-common-staging",
    collapsible: true,
    collapsed: commonStagingCollapsed,
    children: [
      selectField("연계기 컷인", "db-battle-staging-cutin", staging.comboCutIn, BATTLE_COMBO_CUT_INS.map((id) => ({ id, name: BATTLE_COMBO_CUT_IN_LABELS[id] })), (value) => {
        recordProjectSnapshot("연계기 연출 편집");
        store.update((draft) => {
          const next = normalizeBattleStaging({ ...resolveBattleStaging(draft.system.battleStaging), comboCutIn: value as BattleComboCutIn });
          if (next) draft.system.battleStaging = next;
          else delete draft.system.battleStaging;
        }, { scope: "system", label: "연계기 연출 편집" });
      }),
      selectField("연계기 효과", "db-battle-staging-fx", staging.comboFx, BATTLE_COMBO_FXS.map((id) => ({ id, name: BATTLE_COMBO_FX_LABELS[id] })), (value) => {
        recordProjectSnapshot("연계기 연출 편집");
        store.update((draft) => {
          const next = normalizeBattleStaging({ ...resolveBattleStaging(draft.system.battleStaging), comboFx: value as BattleComboFx });
          if (next) draft.system.battleStaging = next;
          else delete draft.system.battleStaging;
        }, { scope: "system", label: "연계기 연출 편집" });
      }),
      toggleSwitch("연계기 해금 알림", "db-battle-fanfare-combo", fanfare.comboUnlocked, (checked) => {
        recordProjectSnapshot("연계기 연출 편집");
        store.update((draft) => {
          const next = normalizeBattleFanfare({ ...resolveBattleFanfare(draft.system.battleFanfare), comboUnlocked: checked });
          if (next) draft.system.battleFanfare = next;
          else delete draft.system.battleFanfare;
        }, { scope: "system", label: "연계기 연출 편집" });
      }),
    ],
  });
  commonStagingCard.querySelector(".db-ws-card-toggle")?.addEventListener("click", () => {
    commonStagingCollapsed = commonStagingCard.classList.contains("collapsed");
  });
  host.append(el("div", {
    class: "db-combo-tech-view",
    dataset: { testid: "db-combo-tech-view", count: String(techs.length) },
    children: [
      el("div", { class: "db-combo-head", children: [intro, add] }),
      ...(techs.length > 0 ? [commonStagingCard] : []),
      ...(techs.length
        ? techs.map((skill) => techCard(project, skill, rerender))
        : [el("p", { class: "db-ws-empty", text: "아직 연계기가 없습니다. 「새 연계기」로 동료 둘의 합체기를 만드세요.", dataset: { testid: "db-combo-empty" } })]),
    ],
  }));
}

export function comboTechCount(project: Project): number {
  return project.database.skills.filter(isComboTech).length;
}
