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
import { battleLookFields, openLookBattleTest } from "@/editor/panels/databaseBattleLook";
import { battleStudioHeading } from "@/editor/panels/databaseBattleStudio";
import { field, selectField, toggleSwitch } from "@/editor/panels/databaseControls";
import { sectionCard } from "@/editor/panels/databaseWorkspace";
import { BATTLE_FANFARE_STYLES, BATTLE_FANFARE_STYLE_LABELS, isBattleFanfareStyle, normalizeBattleFanfare, resolveBattleFanfare, type BattleFanfareSettings } from "@/project/battleFanfare";
import { BATTLE_HIT_FEEL_DESCRIPTIONS, BATTLE_HIT_FEEL_IDS, BATTLE_HIT_FEEL_LABELS, DEFAULT_BATTLE_HIT_FEEL, resolveBattleHitFeel } from "@/project/battleHitFeel";
import { applyBattleMethod, BATTLE_METHOD_LABELS, battleMethodOf, type BattleMethod } from "@/project/battleMethod";
import { BATTLE_PACES, BATTLE_PACE_LABELS, normalizeBattleStaging, resolveBattleStaging, type BattlePace, type BattleStagingSettings } from "@/project/battleStaging";
import { store } from "@/project/store";
import type { Project } from "@/project/types";
import { el } from "@/util/dom";

const BATTLE_METHOD_HELP: Readonly<Record<BattleMethod, string>> = {
  side: "파티와 적이 마주 보고 싸우는 표준 턴제 전투",
  monster: "내 몬스터 1마리와 상대가 대결하는 상성·포획 전투",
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

function battleMethodCard(project: Project, rerender: () => void): HTMLElement {
  const current = battleMethodOf(project);
  const rulesMismatch = (current === "monster") !== (project.system.battleModel === "gen1");
  const options = (Object.keys(BATTLE_METHOD_LABELS) as BattleMethod[]).map((method) => el("button", {
    class: `db-battle-method-option${method === current ? " active" : ""}`,
    attrs: { type: "button", role: "radio", "aria-checked": String(method === current) },
    dataset: { testid: `db-battle-method-${method}` },
    children: [
      el("strong", { text: BATTLE_METHOD_LABELS[method] }),
      el("small", { text: BATTLE_METHOD_HELP[method] }),
    ],
    on: {
      click: () => {
        if (method === current && !rulesMismatch) return;
        updateSystem((draft) => applyBattleMethod(draft, method), "idle");
        rerender();
      },
    },
  }));
  const notes: HTMLElement[] = [];
  if (rulesMismatch) {
    notes.push(el("p", {
      class: "db-ws-usage",
      dataset: { testid: "db-battle-method-rules-mismatch" },
      text: `화면과 규칙이 어긋나 있습니다(화면: ${BATTLE_METHOD_LABELS[current]}, 규칙: ${project.system.battleModel === "gen1" ? "몬스터 대치 규칙" : "표준 턴제 규칙"}). 방식을 다시 누르면 맞춰집니다.`,
    }));
  }
  return sectionCard({
    title: "1. 전투 방식",
    hint: "어떻게 싸울까요?",
    testid: "db-battle-method-card",
    children: [
      el("div", { class: "db-battle-method-options", attrs: { role: "radiogroup", "aria-label": "전투 방식" }, children: options }),
      ...notes,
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

export function renderBattleScreenTab(host: HTMLElement): void {
  const project = store.getCurrent();
  const rerender = (): void => {
    host.replaceChildren();
    renderBattleScreenTab(host);
  };
  const preview = previewFor(host);
  currentPreview = preview;
  const form = el("section", {
    class: "db-detail-form db-parity-form db-battle-studio-surface db-battle-screen-studio db-ws-studio",
    dataset: { testid: "db-detail-form" },
  });
  const stack = el("div", {
    class: "db-battle-screen-stack",
    children: [
      battleMethodCard(project, rerender),
      sectionCard({
        title: "2. 화면 분위기",
        hint: "원하는 분위기를 고르면 오른쪽에 바로 반영됩니다",
        testid: "db-battle-look-card",
        children: battleLookFields(project, updateSystem, rerender),
      }),
      battleFeelCard(project),
    ],
  });
  form.append(
    battleStudioHeading("battleScreen", "전투 화면", "전투 방식, 분위기, 감각만 고르면 끝납니다. 턴 흐름·참전 수는 시스템 › 시작 설정에 있습니다."),
    el("div", {
      class: "db-battle-screen-layout",
      children: [stack, el("aside", { class: "db-battle-screen-aside", children: [preview.element] })],
    }),
  );
  host.append(form);
}
