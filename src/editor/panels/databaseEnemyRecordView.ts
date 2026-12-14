import { enemyDropFields, enemyStealFields } from "@/editor/panels/databaseCombatRuleFields";
import { elementGradeWord } from "@/editor/panels/databaseElementPresentation";
import { elementDisplayName } from "@/battle/skillHelp";
import { renderEnemyStudio } from "@/editor/panels/databaseEnemyStudio";
import { recordProjectSnapshot } from "@/editor/mapEditHistory";
import { updateDatabaseRecord } from "@/editor/databaseActions";
import { emptyToUndefined, field, numberField, selectField, sliderStepperField, textField, toggleSwitch } from "@/editor/panels/databaseControls";
import { isEnemyAttackShape } from "@/battle/action/areaPattern";
import { REALTIME_ACTION_STUDIO_ENABLED } from "../../../electron/shared/realtimeAction";
import { damageTypeRatesFields } from "@/editor/panels/databaseDamageTypeRatesFields";
import { ENEMY_COLLAPSE_EFFECTS, ENEMY_COLLAPSE_LABELS, normalizeEnemyCollapseEffect } from "@/project/enemyCollapse";
import { capturePreviewLine } from "@/editor/panels/databaseCapturePreview";
import { switchDatabaseActiveTab } from "@/editor/panels/database";
import { openActionContextMenu, openActionDialog } from "@/editor/panels/databaseEnemyActionDialog";
import { openGraphicDialog } from "@/editor/panels/databaseEnemyGraphicDialog";
import { openDatabaseResourcePickerDialog } from "@/editor/panels/databaseResourcePickerDialog";
import { resourceControl } from "@/editor/panels/actorRecordControls";
import { monsterResourceSummary } from "@/editor/panels/monsterResourcePresentation";
import { setSelectedMonsterSpeciesId } from "@/editor/panels/databaseMonsterSpeciesView";
import { monsterSpeciesForEnemy, normalizeMonsterSpeciesRecord } from "@/project/monsterCollection";
import { showConfirm } from "@/editor/ui/modal";
import {
  DEFAULT_ENEMY_FACTION_ID,
  PLAYER_FACTION_ID,
  factionAggression,
  factionColor,
  factionName,
  factionStance,
  resolveFactionTable,
  stanceBarColor,
  willAttackOnSight,
} from "@/project/factions";
import { store } from "@/project/store";
import { ACTOR_RATE_GRADES, stateRatePercentage } from "@/project/actorModel";
import { DEFAULT_ATTACK_COOLDOWN_MS, DEFAULT_PROJECTILE_SPEED_TILES_PER_SEC } from "@/project/actionCombat";
import { resolveEditorEnemyFieldChip } from "@/editor/panels/databaseEnemyFieldChipPreview";
import { fieldBossFields } from "@/editor/panels/databaseFieldBossForm";
import { BATTLE_METHOD_LABELS, battleMethodOf, isActionBattleMode, isFieldBattleMode, isFieldCommandMode } from "@/project/battleMethod";
import type { ActorRateGrade, EnemyRecord } from "@/project/types";
import { el } from "@/util/dom";
import { genId } from "@/util/id";
import { toast } from "@/util/toast";
import { detailHero, emptyState, listToolbar, noticeBar, restoreFocusAfterRerender, sectionCard } from "@/editor/panels/databaseWorkspace";
import { enemyResistCard } from "@/editor/panels/databaseEnemyResistSummary";
import { clearEnemyDifficultyCache, enemyDifficultyBadge } from "@/editor/panels/databaseEnemyDifficulty";
// 이 뷰의 CSS(database/modern/enemies.css)는 database/index.css 진입 시트가 database 레이어 끝에서 읽는다(2026-09-11 Task 7).
// studio-theme.css 뒤에 오므로 그 잔재(`grid-area: combat !important` 등)를 !important 남발 없이 이긴다.
import {
  checkboxField,
  conditionLabel,
  currentEnemy,
  defaultAction,
  rateField,
  replaceAction,
  skillName,
} from "@/editor/panels/databaseEnemyRecordSupport";

/** 공격 패턴 표에서 편집 대상 행. 레코드 id → 원본 배열 인덱스(정렬 인덱스가 아니다). */
const selectedActionIndexes = new Map<string, number>();

const FACTION_STANCE_LABEL = {
  [-2]: "최악의 적",
  [-1]: "적",
  [0]: "중립",
  [1]: "우호",
  [2]: "동맹",
} as const;

const FACTION_RELATION_PREVIEW_LIMIT = 6;

/**
 * 패널 상자. 예전에는 `<fieldset><legend>` 였는데, studio-theme.css 가
 * `.oprn-detail-enemies fieldset { border:0 !important; background:transparent !important }`
 * 로 11 개 패널의 테두리를 통째로 지워 "능력치"와 "종족"의 경계가 사라져 있었다.
 * `sectionCard()` 는 `<section class="db-ws-card">` 를 내므로 그 선택자에 아예 걸리지 않는다.
 *
 * `db-advanced-panel` + `db-enemy-panel-*` 클래스는 그대로 유지한다 —
 * test/databasePanelGridClasses.test.ts 가 패널 11 개와 각 고유 클래스를 고정한다.
 */
function enemyCard(
  title: string,
  key: string,
  children: readonly HTMLElement[],
  options: { readonly hint?: string; readonly span?: boolean } = {}
): HTMLElement {
  const card = sectionCard({
    title,
    ...(options.hint ? { hint: options.hint } : {}),
    children,
    testid: `db-enemy-card-${key}`,
  });
  card.classList.add("db-advanced-panel", `db-enemy-panel-${key}`);
  if (options.span) card.classList.add("db-ws-span");
  return card;
}

/** 「N번에 1번 (x%)」 — 저장값은 N(oneIn) 그대로다. */
function criticalHint(record: EnemyRecord): string {
  if (!record.criticalHit.enabled) return "치명타 사용 안 함";
  const oneIn = Math.max(1, record.criticalHit.oneIn);
  return `${oneIn}번에 1번 (${Number((100 / oneIn).toFixed(2))}%)`;
}

export function renderEnemyRecordForm(form: HTMLElement, record: EnemyRecord, rerender: () => void = () => undefined, onRename?: (name: string) => void): void {
  // 전체 다시 그리기 — 다른 탭(직업·스킬)을 고친 뒤일 수 있으니 강도 추정을 새로 한다.
  clearEnemyDifficultyCache();
  const project = store.getCurrent();
  const fieldSpace = isFieldBattleMode(project);
  const fieldMode = isFieldCommandMode(project);
  const actionMode = isActionBattleMode(project);
  const hero = enemyHero(record);
  let skillField = actionSkillField(record, rerender);
  const refreshSkillField = (): void => {
    const next = actionSkillField(record, rerender);
    skillField.replaceWith(next);
    skillField = next;
  };
  const actions = enemyCard("공격 패턴", "actions", [skillField, attackPatternTable(record, rerender, refreshSkillField)]);
  const speciesCard = enemyCard("포획·성장 종족", "species", speciesFields(record, rerender), {
    hint: "포획·성장 정보를 연결합니다. 능력치·외형은 자동 상속되지 않습니다.",
  });
  speciesCard.hidden = fieldSpace;
  if (fieldSpace) speciesCard.style.display = "none";

  const actionCombatCard = enemyCard(
    actionMode ? "실시간 액션 전투 AI · 타격 판정" : "액션 전투",
    "action-combat",
    actionCombatFields(record, rerender),
    { hint: "필드에서 직접 추격·접촉·사격하는 실시간 액션 전투용 설정입니다." },
  );
  if (fieldMode || (!actionMode && !record.actionProfile)) {
    actionCombatCard.hidden = fieldMode;
    if (fieldMode) actionCombatCard.style.display = "none";
  }

  // test/databasePanelGridClasses.test.ts 가 .db-advanced-panel 개수와 고유 db-enemy-panel-* 집합을
  // 고정하므로 현장 커맨드 전용 카드는 sectionCard 로 분리한다.
  const fieldBossCard = sectionCard({
    title: fieldMode ? "현장 커맨드 전술 · 거대보스" : "현장 커맨드 거대보스",
    hint: "현장 커맨드 전투의 다부위 파괴 · 차징 속성 락 · 폭뢰석 기믹을 설정합니다",
    testid: "db-enemy-card-field-boss",
    collapsible: !fieldMode,
    collapsed: !fieldMode && !record.fieldBoss,
    children: fieldBossFields(record, rerender),
  });
  if (!fieldMode && !record.fieldBoss) {
    fieldBossCard.hidden = true;
    fieldBossCard.style.display = "none";
  }

  const studio = renderEnemyStudio(record, [
    { id: "basic", label: "기본", cards: [
      enemyCard("기본 정보", "name", identityFields(record, hero.setTitle, rerender)),
      enemyCard("능력치", "stats", [el("div", { class: "db-enemy-stat-grid", children: statFields(record) })], { hint: "전투에 그대로 쓰는 고정값입니다. 종족 성장값과 별개입니다." }),
      speciesCard,
    ] },
    { id: "appearance", label: "외형", cards: [
      enemyCard(
        fieldSpace ? "공용 4방향 필드 보행 칩셋" : "그래픽",
        "graphic",
        graphicFields(record, rerender),
        {
          hint: fieldSpace
            ? "맵 현장 전투(현장 커맨드 · 실시간 액션)는 무대 배틀러 대신 이 공용 4방향 보행 칩셋으로 맵을 걸어 다닙니다."
            : "100%는 기본 크기입니다. 큰 값은 전투 화면 안에 맞춰 표시됩니다. 실제 크기는 시험 전투에서 확인하세요. 맵 외형은 바뀌지 않습니다.",
        },
      ),
    ] },
    { id: "combat", label: "전투", cards: [
      ...(fieldMode ? [fieldBossCard] : []),
      ...(actionMode ? [actionCombatCard] : []),
      // 약점·저항은 기본과 다른 것만 칩으로 — 전체 등급 표(상태/속성 유효도 카드)는 그 안에 접혀 있다.
      enemyResistCard(record, enemyCard("상태 유효도", "state", rateRows(record, "state")), enemyCard("속성 유효도", "element", rateRows(record, "element"))),
      enemyCard("치명타 확률", "critical", [el("div", { class: "db-enemy-critical-row", children: criticalFields(record, rerender) })], { hint: criticalHint(record) }),
      enemyCard("명중", "options", optionFields(record)),
      enemyCard("최후의 일격", "last-stand", lastStandFields(record), { hint: "아군 공격에 쓰러질 때 한 번, 고른 스킬을 쓰고 쓰러집니다." }),
      ...(actionMode ? [] : [actionCombatCard]),
      ...(fieldMode ? [] : [fieldBossCard]),
    ] },
    { id: "rewards", label: "보상", cards: [
      enemyCard("보상", "rewards", [el("div", { class: "db-enemy-reward-grid", children: rewardFields(record) })]),
    ] },
  ], actions);
  form.append(el("div", {
    class: "db-enemy-workbench",
    dataset: { testid: "db-enemies-bm101-workbench", enemyId: record.id },
    children: [hero.node, studio],
  }));
  const refreshHero = (): void => {
    const live = currentEnemy(record);
    const next = enemyHero(live);
    hero.node.replaceChildren(...Array.from(next.node.children));
    onRename?.(live.name);
  };
  form.addEventListener("input", refreshHero);
  form.addEventListener("change", refreshHero);
}

/**
 * 상세 창 상단 고정 헤더. 지금 어떤 몬스터를 편집 중인지(스프라이트/이름/핵심 수치)가
 * 항상 보인다 — 예전에는 좌측 목록 말고는 단서가 없었고 상세 창 상단 절반이 빈 칸이었다.
 */
function enemyHero(record: EnemyRecord): { readonly node: HTMLElement; readonly setTitle: (name: string) => void } {
  const project = store.getCurrent();
  const method = battleMethodOf(project);
  const fieldSpace = isFieldBattleMode(project);
  const live = currentEnemy(record);
  const species = monsterSpeciesForEnemy(project, live);
  const factionTable = resolveFactionTable(project.factions);
  const fieldChip = fieldSpace ? resolveEditorEnemyFieldChip(project, live) : null;
  // 배지는 「라벨 + 값」 두 조각이다. 값(종족 이름·진영 이름)은 저작 데이터라 번역하지 않는다(translate=no).
  // 예전처럼 「종족 슬라임」 한 문자열로 이으면 번역기가 데이터의 한국어 때문에 라벨까지 원문으로 남겼다
  // (J-p8-language-15). 개수는 「행동 · 3」 처럼 값으로 써서 영어 복수형(「1 actions」) 문제를 피한다.
  const tags: (string | Node)[] = [
    `Lv ${live.level ?? 1}`,
    ...(fieldChip
      ? [
        labelledTag("필드 칩", fieldChip.chipLabel),
        ...(method === "fieldCommand" && live.fieldBoss ? [labelledTag("거대보스", `${live.fieldBoss.widthTiles}×${live.fieldBoss.heightTiles}칸`)] : []),
      ]
      : [
        species
          ? labelledTag("종족", species.name, live.speciesId ? undefined : "같은 ID 호환 연결")
          : live.speciesId ? labelledTag("종족", live.speciesId, "존재하지 않음") : "종족 미설정",
      ]),
    labelledTag("행동", String(live.actions.length)),
    enemyFactionHeroTag(factionTable, live.factionId),
  ];
  const node = detailHero({
    eyebrow: fieldSpace ? `전투 몬스터 · ${BATTLE_METHOD_LABELS[method]}` : "전투 몬스터",
    title: live.name || "(이름 없음)",
    subtitle: fieldSpace
      ? "맵 현장 전투 공용 4방향 보행 칩셋·능력치·전투 규칙을 설정합니다."
      : "출현 전투의 고정 능력치·행동·보상을 설정합니다.",
    tags,
    testid: "db-enemy-hero",
  });
  const difficulty = enemyDifficultyBadge(live, store.getCurrent());
  if (difficulty) node.append(difficulty);
  const titleNode = node.querySelector(".db-ws-hero-title");
  return {
    node,
    setTitle: (name: string): void => {
      if (titleNode instanceof HTMLElement) titleNode.textContent = name || "(이름 없음)";
    },
  };
}

/** 「라벨 · 값 · 덧붙임」 배지. 라벨·덧붙임은 화면 글자(번역), 값은 저작 데이터(번역하지 않음)다. */
function labelledTag(label: string, value: string, note?: string): Node {
  const fragment = document.createDocumentFragment();
  fragment.append(
    el("span", { class: "db-ws-tag-label", text: label }),
    document.createTextNode(" "),
    el("span", { class: "db-ws-tag-value", text: value, attrs: { translate: "no" } }),
  );
  if (note) fragment.append(document.createTextNode(" · "), el("span", { text: note }));
  return fragment;
}

/** 기본 진영(player·enemy)의 이름은 화면 글자(번역 대상), 저작한 진영 이름은 데이터다. */
function isBuiltInFaction(id: string): boolean {
  return id === PLAYER_FACTION_ID || id === DEFAULT_ENEMY_FACTION_ID;
}

function enemyFactionHeroTag(
  table: ReturnType<typeof resolveFactionTable>,
  factionId: string | undefined,
): Node {
  if (factionId && !table.ids.includes(factionId)) {
    return labelledTag("진영", factionId, "존재하지 않는 진영 · 기본 적 진영으로 전투");
  }
  const id = factionId ?? DEFAULT_ENEMY_FACTION_ID;
  const name = factionName(table, factionId);
  if (!isBuiltInFaction(id)) return labelledTag("진영", name);
  const fragment = document.createDocumentFragment();
  fragment.append(el("span", { class: "db-ws-tag-label", text: "진영" }), document.createTextNode(" "), el("span", { text: name }));
  return fragment;
}

function identityFields(
  record: EnemyRecord,
  setHeroTitle: (name: string) => void,
  rerender: () => void,
): HTMLElement[] {
  const level = numberField("레벨", "db-field-enemy-level", record.level ?? 1, (value) =>
    updateDatabaseRecord("enemies", record.id, { level: value }),
    { min: 1, max: 99 }
  );
  level.title = "경험치 레벨갭 보정과 포획 몬스터의 시작 레벨에 쓰입니다.";
  const [factionSelect, ...factionRest] = factionFields(record, rerender);
  // 존재하지 않는 진영 경고는 접지 않는다 — 고칠 일이므로 모든 모드에서 보인다.
  const factionMissing = factionRest.filter((node) => node.dataset.testid === "db-enemy-faction-missing");
  const factionDetails = factionRest.filter((node) => !factionMissing.includes(node));
  return [
    textField("이름", "db-field-name", record.name, (name) => {
      updateDatabaseRecord("enemies", record.id, { name });
      setHeroTitle(name);
    }),
    level,
    factionSelect,
    ...factionMissing,
    el("details", { class: "db-enemy-faction-details", children: [
      el("summary", { text: "진영 관계와 설정" }), ...factionDetails,
    ] }),
  ];
}

function factionFields(record: EnemyRecord, rerender: () => void): HTMLElement[] {
  const projectFactions = store.getCurrent().factions;
  const table = resolveFactionTable(projectFactions);
  const storedId = record.factionId;
  const dangling = Boolean(storedId && !table.ids.includes(storedId));
  const effectiveId = dangling ? DEFAULT_ENEMY_FACTION_ID : (storedId ?? DEFAULT_ENEMY_FACTION_ID);
  const select = el("select", {
    attrs: { "aria-describedby": "db-enemy-faction-effective" },
    dataset: { testid: "db-picker-enemy-faction" },
  }) as HTMLSelectElement;
  if (dangling && storedId) {
    // 삭제된 ID를 기본값처럼 보이게 바꾸지 않는다. 선택된 결손 항목을 그대로 두어
    // 렌더만으로 원본을 고치지 않으면서, 다른 유효 진영을 고르면 명시적으로 복구된다.
    select.append(el("option", {
      attrs: { value: storedId, disabled: "" },
      text: `${storedId} · 존재하지 않는 진영`,
    }));
  }
  // 선택지는 진영 이름으로 읽는다. 내부 id(「(enemy)」)는 이름이 겹칠 때만 구별용으로 붙인다 — 예전에는
  // 「적 (enemy) · 기본값」처럼 원시 enum 이 모든 언어에 그대로 보였다(J-p8-language-15·20).
  const nameCounts = new Map<string, number>();
  for (const id of table.ids) nameCounts.set(factionName(table, id), (nameCounts.get(factionName(table, id)) ?? 0) + 1);
  for (const id of table.ids) {
    const isDefault = id === DEFAULT_ENEMY_FACTION_ID;
    const name = factionName(table, id);
    const option = el("option", {
      attrs: { value: id, title: id },
      // 기본 진영은 「기본: 적」 — 「적 · 기본값」은 번역기가 「{0} 기본값」 틀로 읽어 「적」을 원문으로 남겼다.
      text: `${isDefault ? "기본: " : ""}${(nameCounts.get(name) ?? 0) > 1 ? `${name} [${id}]` : name}`,
    });
    if (!isBuiltInFaction(id)) option.setAttribute("translate", "no");
    select.append(option);
  }
  select.value = dangling && storedId ? storedId : effectiveId;
  select.addEventListener("change", () => {
    // enemy는 "진영 없음"이 아니라 런타임 기본 진영이다. 기본값으로 돌아오면 키를
    // 지워 레코드를 희소하게 유지하고, 다른 선택만 명시적으로 저작한다.
    updateDatabaseRecord("enemies", record.id, {
      factionId: select.value === DEFAULT_ENEMY_FACTION_ID ? undefined : select.value,
    });
    rerender();
  });

  const fields: HTMLElement[] = [
    field("소속 진영", select),
    el("p", {
      class: "db-enemy-faction-clear-hint",
      text: "기본값을 고르면 저장된 소속 진영 값을 지웁니다.",
      dataset: { testid: "db-enemy-faction-default-clears" },
    }),
    factionConsequence(table, effectiveId, dangling ? "dangling" : storedId === effectiveId ? "authored" : "default", storedId),
  ];
  if (dangling && storedId) {
    const missingNotice = noticeBar({
      text: `저장된 진영 ID '${storedId}'가 존재하지 않는 진영을 가리킵니다. 런타임에서는 기본 적 진영으로 전투합니다. 드롭다운에서 다시 지정하거나 저장값을 지우세요.`,
      tone: "bad",
      action: {
        label: "저장값 지우기",
        testid: "db-enemy-faction-clear-missing",
        onClick: () => {
          updateDatabaseRecord("enemies", record.id, { factionId: undefined });
          rerender();
        },
      },
      testid: "db-enemy-faction-missing",
    });
    missingNotice.classList.add("db-enemy-faction-missing");
    fields.push(missingNotice);
  }
  if (table.size === 2) {
    fields.push(noticeBar({
      text: "현재 예약 진영만 있습니다. [진영] 탭에서 산적·경비대 같은 진영과 관계를 만드세요.",
      action: {
        label: "진영 탭 열기",
        testid: "db-enemy-open-factions",
        onClick: () => {
          const panelRoot = databasePanelRootFrom(select);
          if (!panelRoot) {
            toast("진영 탭에서 전투 진영을 먼저 만드세요", "ok");
            return;
          }
          switchDatabaseActiveTab("factions", panelRoot);
        },
      },
      testid: "db-enemy-faction-guide",
    }));
  }
  return fields;
}

type EnemyFactionSource = "authored" | "default" | "dangling";

function factionConsequence(
  table: ReturnType<typeof resolveFactionTable>,
  effectiveId: string,
  source: EnemyFactionSource,
  storedId: string | undefined,
): HTMLElement {
  const projectFactions = store.getCurrent().factions;
  const effectiveAggression = factionAggression(table, effectiveId);
  const peers = table.ids
    .filter((id) => id !== effectiveId && id !== PLAYER_FACTION_ID)
    .map((id) => {
      const stance = factionStance(table, effectiveId, id);
      return {
        id,
        authored: (projectFactions?.relations ?? []).some((relation) => (
          (relation.a === effectiveId && relation.b === id)
          || (relation.a === id && relation.b === effectiveId)
        )),
        stance,
        // 런타임은 공격자 자신의 성향으로 판정한다. 어느 쪽이든 상대를 선공할 수 있으면
        // 실제 난전 상대이므로 미리보기 제한 뒤에 접어 관계를 숨기지 않는다.
        fightsOnSight: willAttackOnSight(stance, effectiveAggression)
          || willAttackOnSight(stance, factionAggression(table, id)),
      };
    });
  const combatPeers = peers
    .filter((peer) => peer.fightsOnSight)
    .sort((left, right) => left.stance - right.stance);
  const nonCombatPeers = peers
    .filter((peer) => !peer.fightsOnSight)
    .sort((left, right) => Number(right.authored) - Number(left.authored));
  const primaryPeers = [...combatPeers, ...nonCombatPeers.slice(0, FACTION_RELATION_PREVIEW_LIMIT)];
  const remainingPeers = nonCombatPeers.slice(FACTION_RELATION_PREVIEW_LIMIT);
  const missing = source === "dangling";
  const identityName = missing ? "존재하지 않는 진영" : factionName(table, effectiveId);
  const identityId = missing ? (storedId ?? effectiveId) : effectiveId;
  const sourceText = missing
    ? "저장됨 · 기본 적 진영으로 전투"
    : source === "authored" ? "레코드에 저장됨" : "미저장 · 기본 적 진영으로 전투";
  const swatch = el("span", {
    class: "db-enemy-faction-swatch",
    attrs: { role: "img", "aria-label": `${factionName(table, effectiveId)} 런타임 식별 색` },
    dataset: { testid: "db-enemy-faction-color" },
  });
  swatch.style.setProperty("--db-enemy-faction-color", factionColor(table, effectiveId));

  return el("div", {
    class: `db-enemy-faction-consequence${missing ? " is-missing" : ""}`,
    attrs: { id: "db-enemy-faction-effective" },
    dataset: {
      testid: "db-enemy-faction-effective",
      effectiveFactionId: effectiveId,
      ...(missing && storedId ? { storedFactionId: storedId } : {}),
    },
    children: [
      el("div", {
        class: "db-enemy-faction-identity",
        children: [
          swatch,
          el("span", {
            class: "db-enemy-faction-name",
            children: [
              el("strong", { text: identityName }),
              el("small", { text: identityId }),
            ],
          }),
          el("span", {
            class: `db-enemy-faction-source is-${source}`,
            text: sourceText,
          }),
        ],
      }),
      factionStanceReadout(table, effectiveId, PLAYER_FACTION_ID, "플레이어 기준"),
      ...(primaryPeers.length > 0
        ? [el("div", {
          class: "db-enemy-faction-relationships",
          attrs: { "aria-label": "우선 표시된 다른 진영과의 태도" },
          dataset: { testid: "db-enemy-faction-relationships-primary" },
          children: primaryPeers.map((peer) => factionStanceReadout(table, effectiveId, peer.id)),
        })]
        : []),
      ...(remainingPeers.length > 0 ? [collapsedFactionRelationships(table, effectiveId, remainingPeers)] : []),
    ],
  });
}

function collapsedFactionRelationships(
  table: ReturnType<typeof resolveFactionTable>,
  effectiveId: string,
  peers: readonly { readonly id: string; readonly stance: number }[],
): HTMLElement {
  const neutralCount = peers.filter((peer) => peer.stance === 0).length;
  const card = sectionCard({
    title: `서로 선공하지 않는 관계 ${peers.length}개`,
    hint: neutralCount > 0 ? `중립 ${neutralCount}개 포함` : "비선공 관계 더 보기",
    collapsible: true,
    collapsed: true,
    testid: "db-enemy-faction-relationships-more",
    children: [el("div", {
      class: "db-enemy-faction-relationships",
      attrs: { "aria-label": "접힌 다른 진영과의 태도" },
      children: peers.map((peer) => factionStanceReadout(table, effectiveId, peer.id)),
    })],
  });
  card.classList.add("db-enemy-faction-relationships-more");
  card.dataset.neutralCount = String(neutralCount);
  return card;
}

function factionStanceReadout(
  table: ReturnType<typeof resolveFactionTable>,
  factionId: string,
  targetId: string,
  prefix?: string,
): HTMLElement {
  const stance = factionStance(table, factionId, targetId);
  const label = FACTION_STANCE_LABEL[stance];
  const readout = el("span", {
    class: "db-enemy-faction-stance",
    text: `${prefix ?? factionName(table, targetId)} ${stance} · ${label}`,
    attrs: { "aria-label": `${prefix ?? factionName(table, targetId)}: ${stance} ${label}` },
    dataset: {
      testid: targetId === PLAYER_FACTION_ID ? "db-enemy-faction-stance-player" : `db-enemy-faction-stance-${targetId}`,
      stance: String(stance),
    },
  });
  // 런타임 HP 바와 같은 세 색을 그대로 써야 저작 화면의 판단이 플레이 화면과 일치한다.
  // 숫자와 한국어 태도 라벨을 함께 두므로 색만으로 관계를 전달하지 않는다.
  readout.style.setProperty("--db-enemy-faction-stance-color", cssColor(stanceBarColor(stance)));
  return readout;
}

function cssColor(value: number): string {
  return `#${value.toString(16).padStart(6, "0")}`;
}

function speciesFields(record: EnemyRecord, rerender: () => void): HTMLElement[] {
  const project = store.getCurrent();
  const speciesList = project.database.monsterSpecies ?? [];
  const current = currentEnemy(record);
  const speciesId = current.speciesId ?? "";
  const species = monsterSpeciesForEnemy(project, current);
  const fallback = monsterSpeciesForEnemy(project, { ...current, speciesId: undefined });
  const picker = el("select", { dataset: { testid: "db-picker-enemy-species" } });
  picker.append(el("option", {
    attrs: { value: "" },
    text: fallback ? `미지정 · ${fallback.name} (같은 ID 호환 연결)` : "(없음)",
  }));
  if (speciesId && !species) {
    picker.append(el("option", {
      attrs: { value: speciesId, disabled: "" },
      text: `${speciesId} · 존재하지 않는 종족`,
    }));
  }
  for (const entry of speciesList) picker.append(el("option", { attrs: { value: entry.id }, text: entry.name }));
  picker.value = speciesId;
  picker.addEventListener("change", () => {
    updateDatabaseRecord("enemies", record.id, { speciesId: emptyToUndefined(picker.value) });
    rerender();
  });
  const fields: HTMLElement[] = [field("포획 종족", picker)];

  if (!speciesId && !species && speciesList.length > 0 && project.system.monsterCollection === true) {
    fields.push(speciesStatusChip("warn", "db-enemy-species-unset-warn", "포획 종족 미설정"));
  }
  if (speciesId && !species) {
    fields.push(speciesStatusChip("error", "db-enemy-species-missing-error", "존재하지 않는 종족"));
  }
  if (species && !speciesId) {
    fields.push(speciesStatusChip("info", "db-enemy-species-legacy", `${species.name} · 같은 ID 호환 연결 (저장된 종족 ID 없음)`));
  }
  // 그림만 비교한다 — 색조·투명·비행은 화면에서 지운 칸이라(2026-10-02) 그 차이로 경고를 띄우면 고칠 데가 없다.
  if (species && (current.monsterResourceId ?? "") !== (species.graphic.monsterResourceId ?? "")) {
    fields.push(el("div", {
      class: "db-enemy-species-mismatch-row",
      children: [
        speciesStatusChip("info", "db-enemy-species-graphic-mismatch", "그래픽이 종족과 다름"),
        el("button", {
          class: "db-ws-btn db-ws-btn-ghost",
          text: "종족 외형을 이 몬스터로 복사",
          attrs: { type: "button", title: "종족의 그림을 이 몬스터에 한 번 복사합니다. 능력치는 바뀌지 않습니다." },
          dataset: { testid: "db-enemy-species-copy-graphic" },
          on: { click: () => { copySpeciesGraphicToEnemy(record); rerender(); } },
        }),
      ],
    }));
  }
  if (species) fields.push(capturePreviewLine(species.captureRate, "db-enemy-capture-preview"));

  // G006: append open/create species actions (panel structure owned by G002).
  fields.push(...speciesNavActions(record, rerender));
  return fields;
}

function speciesNavActions(record: EnemyRecord, rerender: () => void): HTMLElement[] {
  const current = currentEnemy(record);
  const species = monsterSpeciesForEnemy(store.getCurrent(), current);
  const actions: HTMLElement[] = [];

  if (species) {
    actions.push(
      el("button", {
        class: "db-ws-btn db-ws-btn-ghost",
        text: "연결된 종족 열기",
        attrs: { type: "button" },
        dataset: { testid: "db-enemy-open-species" },
        on: {
          click: (event) => {
            const project = store.getCurrent();
            const target = monsterSpeciesForEnemy(project, project.database.enemies.find((entry) => entry.id === record.id));
            if (!target) return;
            const speciesId = target.id;
            const panelRoot = databasePanelRootFrom(event.currentTarget as HTMLElement | null);
            setSelectedMonsterSpeciesId(speciesId, { reveal: true });
            if (!panelRoot) {
              toast(`포획·성장 종족 탭에서 ${speciesId}를 선택하세요`, "ok");
              return;
            }
            switchDatabaseActiveTab("monsterSpecies", panelRoot);
          },
        },
      })
    );
  }

  actions.push(
    el("button", {
      class: "db-ws-btn db-ws-btn-ghost",
      text: species ? "새 종족으로 연결 교체" : "이 몬스터로 종족 만들기",
      attrs: { type: "button", title: species ? "기존 종족은 보존하고, 이 몬스터로 새 종족을 만들어 연결을 교체합니다." : "이 몬스터의 이름·외형·능력치를 새 종족으로 한 번 복사하고 연결합니다." },
      dataset: { testid: "db-enemy-create-species" },
      on: {
        click: async (event) => {
          const panelRoot = databasePanelRootFrom(event.currentTarget as HTMLElement | null);
          const created = await createSpeciesFromEnemy(record.id, panelRoot);
          // Cancellation must preserve the modal's restored opener, not remount it.
          if (created && !panelRoot) rerender();
        },
      },
    })
  );

  return [
    el("div", {
      class: "db-enemy-species-nav-actions",
      dataset: { testid: "db-enemy-species-nav-actions" },
      children: actions,
    }),
    el("small", {
      class: "db-ws-card-hint",
      text: "생성: 이 몬스터의 이름·외형·능력치 → 새 종족의 이름·외형·종족값으로 한 번 복사. 같은 레벨의 전투 수치는 달라질 수 있습니다.",
    }),
    ...(species ? [el("small", { class: "db-ws-card-hint", text: "연결 교체 시 기존 종족은 남습니다. 외형 복사는 종족 → 이 몬스터의 그림만 바꿉니다." })] : []),
  ];
}

// Single undo unit: snapshot → seed species → append + set enemy.speciesId → select + switch tab.
async function createSpeciesFromEnemy(enemyId: string, panelRoot: HTMLElement | null): Promise<boolean> {
  const initial = store.getCurrent();
  let enemy = initial.database.enemies.find((entry) => entry.id === enemyId);
  if (!enemy) return false;
  const linked = monsterSpeciesForEnemy(initial, enemy);
  if (linked) {
    const storedId = enemy.speciesId;
    const identity = store.getProjectIdentity();
    let switched = false;
    const unsubscribe = store.subscribe((_project, change) => { switched ||= change.projectSwitch === true; });
    let confirmed: boolean;
    try {
      confirmed = await showConfirm({
        title: "연결 종족 교체",
        message: `현재 '${linked.name}' 종족과 연결되어 있습니다. 기존 종족은 남기고 새 종족을 만들어 이 몬스터의 연결을 교체할까요? 능력치는 종족값으로 한 번 복사하며, 같은 레벨의 전투 능력치를 보장하지 않습니다.`,
        confirmLabel: "새 종족으로 교체",
        danger: true,
      });
    } finally { unsubscribe(); }
    if (!confirmed) return false;
    const project = store.getCurrent();
    const liveIdentity = store.getProjectIdentity();
    enemy = project.database.enemies.find((entry) => entry.id === enemyId);
    if (switched || identity.kind !== liveIdentity.kind || identity.id !== liveIdentity.id
      || !enemy || enemy.speciesId !== storedId || monsterSpeciesForEnemy(project, enemy)?.id !== linked.id) {
      toast("몬스터 또는 종족 연결이 변경되어 생성하지 않았습니다. 현재 연결을 확인하고 다시 시도하세요.", "error");
      return false;
    }
  }

  const source = enemy;
  const id = genId("species");
  recordProjectSnapshot("몬스터에서 종족 생성 및 연결");
  store.update(
    (project) => {
      project.database.monsterSpecies ??= [];
      project.database.monsterSpecies.push(
        normalizeMonsterSpeciesRecord({
          id,
          name: source.name,
          graphic: {
            monsterResourceId: source.monsterResourceId,
            graphicHue: source.graphicHue,
            transparent: source.transparent,
            flying: source.flying,
          },
          baseStats: { ...source.stats },
          types: [],
        })
      );
      const target = project.database.enemies.find((entry) => entry.id === enemyId);
      if (target) target.speciesId = id;
    },
    { scope: "database", collection: "monsterSpecies", label: "몬스터에서 종족 생성 및 연결" }
  );

  setSelectedMonsterSpeciesId(id, { reveal: true });
  if (!panelRoot) {
    toast(`포획·성장 종족 탭에서 ${id}를 선택하세요`, "ok");
    return true;
  }
  switchDatabaseActiveTab("monsterSpecies", panelRoot);
  return true;
}

function databasePanelRootFrom(node: HTMLElement | null): HTMLElement | null {
  if (!node) return null;
  const modalBody = node.closest(".database-modal-body");
  if (modalBody instanceof HTMLElement) return modalBody;
  let current: HTMLElement | null = node;
  while (current) {
    if (current.querySelector(".db-body") && !current.classList.contains("db-body")) return current;
    current = current.parentElement;
  }
  return null;
}

function copySpeciesGraphicToEnemy(record: EnemyRecord): void {
  const project = store.getCurrent();
  const enemy = project.database.enemies.find((entry) => entry.id === record.id);
  const species = monsterSpeciesForEnemy(project, enemy);
  if (!species) return;
  const graphic = species.graphic;
  updateDatabaseRecord("enemies", record.id, {
    monsterResourceId: graphic.monsterResourceId,
    graphicHue: graphic.graphicHue,
    transparent: graphic.transparent,
    flying: graphic.flying,
  });
}

function speciesStatusChip(kind: "warn" | "info" | "error", testid: string, text: string): HTMLElement {
  return el("p", {
    class: `db-enemy-species-status db-enemy-species-status-${kind}`,
    text,
    dataset: { testid, speciesStatus: kind },
  });
}

function statFields(record: EnemyRecord): HTMLElement[] {
  return [
    enemyStatField(record, "최대 HP", "maxHp", "db-field-enemy-max-hp", { min: 1, max: 99999 }),
    enemyStatField(record, "최대 MP", "maxMp", "db-field-enemy-max-mp", { min: 0, max: 9999 }),
    enemyStatField(record, "공격력", "attack", "db-field-enemy-attack", { min: 1, max: 999 }),
    enemyStatField(record, "방어력", "defense", "db-field-enemy-defense", { min: 1, max: 999 }),
    enemyStatField(record, "정신력", "mind", "db-field-enemy-mind", { min: 1, max: 999 }),
    enemyStatField(record, "민첩성", "agility", "db-field-enemy-agility", { min: 1, max: 999 }),
  ];
}

function enemyStatField(
  record: EnemyRecord,
  label: string,
  key: keyof EnemyRecord["stats"],
  testid: string,
  bounds: { readonly min: number; readonly max: number }
): HTMLElement {
  return numberField(label, testid, record.stats[key], (value) =>
    updateDatabaseRecord("enemies", record.id, { stats: { ...currentEnemy(record).stats, [key]: value } }),
    bounds
  );
}

function graphicFields(record: EnemyRecord, rerender: () => void): HTMLElement[] {
  const project = store.getCurrent();
  const fieldSpace = isFieldBattleMode(project);
  const walkChipPicker = resourceControl(
    fieldSpace ? "공용 4방향 필드 보행 칩셋" : "걷기 칩 (서 있는 적)",
    "db-field-enemy-walk-chip",
    record.walkChip?.characterResourceId ?? "",
    (characterResourceId) => {
      const id = characterResourceId.trim();
      updateDatabaseRecord("enemies", record.id, {
        walkChip: id ? { characterResourceId: id, characterIndex: currentEnemy(record).walkChip?.characterIndex ?? 0 } : undefined,
      });
    },
    () =>
      openDatabaseResourcePickerDialog({
        kind: "charset",
        title: "걷기 칩 (전투에 서는 적)",
        currentId: record.walkChip?.characterResourceId,
        currentCharacterIndex: record.walkChip?.characterIndex ?? 0,
        testidPrefix: "db-enemy-walk-chip-dialog",
        onConfirm: (result) => {
          updateDatabaseRecord("enemies", record.id, {
            walkChip: result.resourceId ? { characterResourceId: result.resourceId, characterIndex: result.characterIndex ?? 0 } : undefined,
          });
          rerender();
        },
      })
  );

  const sideViewGraphicControls: HTMLElement[] = [
    ...(record.monsterResourceId ? [monsterResourceSummary(project, record.monsterResourceId)] : []),
    sliderStepperField("전투 표시 크기 (%)", "db-field-enemy-battle-scale", record.battleScalePercent ?? 100, (battleScalePercent) =>
      updateDatabaseRecord("enemies", record.id, { battleScalePercent }),
      { min: 10, max: 300, step: 1, unit: "%" }
    ),
    sliderStepperField("달려드는 속도 (%)", "db-field-enemy-lunge-speed", record.lungeSpeedPercent ?? 100, (lungeSpeedPercent) =>
      updateDatabaseRecord("enemies", record.id, { lungeSpeedPercent: lungeSpeedPercent === 100 ? undefined : lungeSpeedPercent }),
      { min: 25, max: 300, step: 5, unit: "%" }
    ),
    selectField(
      "쓰러지는 연출",
      "db-field-enemy-collapse",
      record.collapseEffect ?? "dissolve",
      ENEMY_COLLAPSE_EFFECTS.map((id) => ({ id, name: ENEMY_COLLAPSE_LABELS[id] })),
      (value) => updateDatabaseRecord("enemies", record.id, { collapseEffect: normalizeEnemyCollapseEffect(value) })
    ),
    el("div", {
      class: "db-enemy-graphic-actions",
      children: [
        el("button", {
          class: "db-ws-btn db-ws-btn-primary",
          text: "설정",
          attrs: { type: "button" },
          dataset: { testid: "db-enemy-graphic-set" },
          on: { click: () => openGraphicDialog(record, rerender) },
        }),
      ],
    }),
  ];

  const commonTail: HTMLElement[] = [
    toggleSwitch("HP 숨김 (보스) — 전투에서 HP 막대·숫자를 보이지 않는다", "db-field-enemy-hide-hp", record.hideHp === true, (hideHp) =>
      updateDatabaseRecord("enemies", record.id, { hideHp: hideHp ? true : undefined })
    ),
    ...damageTypeRatesFields(
      "db-field-enemy-damage-type",
      () => store.getCurrent().database.enemies.find((entry) => entry.id === record.id)?.damageTypeRates,
      (damageTypeRates) => updateDatabaseRecord("enemies", record.id, { damageTypeRates }),
      rerender,
    ),
  ];

  if (fieldSpace) {
    const resolved = resolveEditorEnemyFieldChip(project, record);
    return [
      el("p", {
        class: "db-ws-usage",
        dataset: { testid: "db-enemy-field-chip-summary" },
        text: `현재 적용 칩셋: ${resolved.chipLabel} (${resolved.sourceBadge} · 현장 커맨드 & 실시간 액션 공용)`,
      }),
      walkChipPicker,
      ...commonTail,
      el("details", {
        class: "db-enemy-faction-details",
        children: [
          el("summary", { text: "무대 전환 전투 호환 배틀러 (맵 현장 전투 미사용)" }),
          ...sideViewGraphicControls,
        ],
      }),
    ];
  }

  return [
    ...sideViewGraphicControls.slice(0, -1),
    walkChipPicker,
    ...commonTail,
    sideViewGraphicControls[sideViewGraphicControls.length - 1]!,
  ];
}

function rewardFields(record: EnemyRecord): HTMLElement[] {
  return [
    enemyDropFields(record),
    enemyStealFields(record),
    numberField("경험치", "db-field-enemy-exp", record.rewards.exp, (exp) =>
      updateDatabaseRecord("enemies", record.id, { rewards: { ...currentEnemy(record).rewards, exp } }),
      { min: 0, max: 9999999 }
    ),
    numberField("돈", "db-field-enemy-gold", record.rewards.gold, (gold) =>
      updateDatabaseRecord("enemies", record.id, { rewards: { ...currentEnemy(record).rewards, gold } }),
      { min: 0, max: 999999 }
    ),
    numberField("마석 AP", "db-field-enemy-ap", record.rewards.ap ?? 0, (ap) =>
      updateDatabaseRecord("enemies", record.id, { rewards: { ...currentEnemy(record).rewards, ap: ap > 0 ? ap : undefined } }),
      { min: 0, max: 999999 }
    ),
    selectField("아이템", "db-picker-enemy-drop", record.rewards.dropItemId ?? "", store.getCurrent().database.items, (dropItemId) =>
      updateDatabaseRecord("enemies", record.id, { rewards: { ...currentEnemy(record).rewards, dropItemId: emptyToUndefined(dropItemId) } })
    ),
    numberField("드롭률(%)", "db-field-enemy-drop-rate", record.rewards.dropRatePercent, (dropRatePercent) =>
      updateDatabaseRecord("enemies", record.id, { rewards: { ...currentEnemy(record).rewards, dropRatePercent } }),
      { min: 0, max: 100 }
    ),
  ];
}

function criticalFields(record: EnemyRecord, rerender: () => void): HTMLElement[] {
  // 「사용」이 꺼져 있으면 확률 입력을 잠근다. 잠그기 전에는 꺼진 상태에서도 값이 편집을
  // 받아들여(30 → 7 실측) 저장은 되지만 전투에는 아무 영향이 없었다 — 죽은 입력이다.
  // 같은 패턴을 진영 탭의 「처치당 가중치」가 이미 쓰고 있다.
  return [
    checkboxField("사용", "db-field-enemy-critical-enabled", record.criticalHit.enabled, (enabled) => {
      updateDatabaseRecord("enemies", record.id, { criticalHit: { ...currentEnemy(record).criticalHit, enabled } });
      // 확률 입력의 잠금 상태가 이 체크박스에 달려 있으므로 폼을 다시 그린다. 리렌더는 이
      // 체크박스 노드를 교체하므로 포커스가 body 로 떨어진다 — 같은 좌표의 새 노드로 되돌린다.
      rerender();
      restoreFocusAfterRerender("db-field-enemy-critical-enabled");
    }),
    // "1/N" 은 수식 표기라 읽히지 않았다. 입력값은 그대로 N 이고 라벨은 「몇 번에 1번」,
    // 카드 힌트가 「N번에 1번 (x%)」 으로 읽어 준다. 라벨 열은 CSS 가 내용 폭으로 연다.
    numberField("몇 번에 1번", "db-field-enemy-critical-one-in", record.criticalHit.oneIn, (oneIn) =>
      updateDatabaseRecord("enemies", record.id, { criticalHit: { ...currentEnemy(record).criticalHit, oneIn } }),
      { min: 1, max: 999 },
      {
        disabled: !record.criticalHit.enabled,
        disabledReason: "[사용]을 켜면 치명타 확률을 편집할 수 있습니다",
      }
    ),
  ];
}

/** 라벨 글자를 늘리지 않고 설명만 붙인다 — 좁은 행에서 절단을 만들지 않는 방법. */
function withTitle(node: HTMLElement, title: string): HTMLElement {
  node.title = title;
  return node;
}

function optionFields(record: EnemyRecord): HTMLElement[] {
  return [
    checkboxField("기본 명중률 90% (끄면 100%)", "db-field-enemy-normal-miss", record.attackOptions.normalAttacksMiss, (normalAttacksMiss) =>
      updateDatabaseRecord("enemies", record.id, { attackOptions: { ...currentEnemy(record).attackOptions, normalAttacksMiss } })
    ),
  ];
}

/** 반격 목록의 onDeath 항목 하나를 편집한다. 다른 반격(physical/magic/속성)은 그대로 둔다. */
function lastStandFields(record: EnemyRecord): HTMLElement[] {
  const current = record.reactions?.find((entry) => entry.trigger === "onDeath");
  const skills = [{ id: "__attack", name: "통상 공격" }, ...store.getCurrent().database.skills.map((skill) => ({ id: skill.id, name: skill.name }))];
  const selected = current ? (current.skillId === "" ? "__attack" : current.skillId) : "";
  const write = (skillChoice: string, chance: number): void => {
    const others = (currentEnemy(record).reactions ?? []).filter((entry) => entry.trigger !== "onDeath");
    const reactions = skillChoice
      ? [...others, { trigger: "onDeath", skillId: skillChoice === "__attack" ? "" : skillChoice, chance }]
      : others;
    updateDatabaseRecord("enemies", record.id, { reactions });
  };
  return [
    selectField("쓰러질 때 쓰는 스킬", "db-field-enemy-last-stand-skill", selected, skills, (value) =>
      write(value, currentEnemy(record).reactions?.find((entry) => entry.trigger === "onDeath")?.chance ?? 100)
    ),
    numberField("발동 확률(%)", "db-field-enemy-last-stand-chance", current?.chance ?? 100, (chance) => {
      const live = currentEnemy(record).reactions?.find((entry) => entry.trigger === "onDeath");
      if (live) write(live.skillId === "" ? "__attack" : live.skillId, Math.max(0, Math.min(100, Math.round(chance))));
    }, { min: 0, max: 100 }),
  ];
}

function rateRows(record: EnemyRecord, kind: "state" | "element"): HTMLElement[] {
  const database = store.getCurrent().database;
  // 속성 행은 하드코딩 목록 대신 프로젝트 데이터를 쓴다 — 런타임(runtime.ts elementMultiplierFor)이
  // database.elements 를 권위로 본다. 상태 행의 state_death 는 데이터에 없어도 런타임이 인정하는
  // 암묵 상태이므로(references.ts isKnownStateId, commandCatalog) 항상 앞에 붙인다.
  const source: readonly { readonly id: string; readonly name: string }[] =
    kind === "state"
      ? [{ id: "state_death", name: "전투불능" }, ...database.states.filter((state) => state.id !== "state_death")]
      : database.elements ?? [];
  const rows = source.map((entry) => {
    const value = kind === "state" ? record.stateRates[entry.id] : record.elementRates[entry.id];
    const testid = kind === "state" ? `db-picker-enemy-state-rate-${entry.id}` : `db-picker-enemy-element-rate-${entry.id}`;
    const multipliers = database.elements?.find((element) => element.id === entry.id)?.damageMultipliers;
    const labels = Object.fromEntries(ACTOR_RATE_GRADES.map((grade) => [grade,
      kind === "state" ? `${grade} · 적용 ${stateRatePercentage(grade)}%` : `피해 ${elementGradeWord(multipliers?.[grade] ?? 100)}`,
    ])) as Record<ActorRateGrade, string>;
    const row = rateField(kind === "state" ? entry.name : elementDisplayName({ database }, entry.id), testid, value, (grade) => {
      const current = currentEnemy(record);
      const rates = { ...(kind === "state" ? current.stateRates : current.elementRates) };
      if (grade) rates[entry.id] = grade;
      else delete rates[entry.id];
      updateDatabaseRecord("enemies", record.id, kind === "state" ? { stateRates: rates } : { elementRates: rates });
    }, labels);
    const fallback = row.querySelector("option");
    if (fallback) fallback.textContent = kind === "state" ? "미지정 · 적용 100%" : `기본 · 피해 ${elementGradeWord(multipliers?.C ?? 100)}`;
    return row;
  });
  if (kind !== "element") return [rateList(rows, kind)];
  // 속성 목록에서 사라졌는데 등급이 남아 있는 키 — 런타임은 무시하므로 정리 경로를 준다.
  const known = new Set((database.elements ?? []).map((element) => element.id));
  for (const danglingId of Object.keys(record.elementRates).filter((id) => !known.has(id))) {
    rows.push(danglingElementRateRow(record, danglingId));
  }
  return [rateList(rows, kind)];
}

function rateList(rows: readonly HTMLElement[], kind: "state" | "element"): HTMLElement {
  if (rows.length === 0) {
    return emptyState({
      icon: "○",
      title: kind === "state" ? "상태가 없습니다" : "속성이 없습니다",
      body: kind === "state" ? "[상태] 탭에서 상태를 먼저 만드세요." : "[속성] 탭에서 속성을 먼저 만드세요.",
      compact: true,
      testid: `db-enemy-${kind}-rates-empty`,
    });
  }
  return el("div", { class: "db-enemy-rate-list", children: [...rows] });
}

function danglingElementRateRow(record: EnemyRecord, elementId: string): HTMLElement {
  return el("div", {
    class: "db-enemy-rate-row is-dangling",
    dataset: { testid: `db-enemy-element-rate-dangling-${elementId}` },
    children: [
      el("span", { text: `속성 목록에 없는 등급: ${elementId} (${record.elementRates[elementId]})` }),
      el("button", {
        class: "db-ws-btn db-ws-btn-danger",
        attrs: { type: "button" },
        text: "삭제",
        dataset: { testid: `db-enemy-element-rate-dangling-delete-${elementId}` },
        on: {
          click: () => {
            const current = currentEnemy(record);
            const next = { ...current.elementRates };
            delete next[elementId];
            updateDatabaseRecord("enemies", record.id, { elementRates: next });
          },
        },
      }),
    ],
  });
}

/** 지금 선택된 행의 **원본 배열 인덱스**. 툴바 클로저는 렌더 시점 값이 아니라 이걸 쓴다. */
function liveSelectedActionIndex(record: EnemyRecord): number {
  const length = currentEnemy(record).actions.length;
  return Math.min(selectedActionIndexes.get(record.id) ?? 0, Math.max(0, length - 1));
}

/** 선택 표시를 형제 행에 직접 옮긴다 — 표를 다시 그리지 않으므로 노드가 살아 있다. */
function markActiveActionRow(row: HTMLElement | null, index: number): void {
  const body = row?.parentElement;
  if (!body) return;
  for (const sibling of Array.from(body.children)) {
    if (!(sibling instanceof HTMLElement)) continue;
    const active = sibling.dataset.actionIndex === String(index);
    sibling.classList.toggle("active", active);
    sibling.setAttribute("aria-pressed", String(active));
  }
}

function attackPatternTable(record: EnemyRecord, rerender: () => void, onSelect: () => void): HTMLElement {
  const actions = currentEnemy(record).actions;
  const selectedIndex = liveSelectedActionIndex(record);
  const toolbar = listToolbar([
    {
      label: "행 추가",
      kind: "primary",
      testid: "db-enemy-action-add",
      onClick: () => {
        const current = currentEnemy(record);
        updateDatabaseRecord("enemies", record.id, { actions: [...current.actions, defaultAction()] });
        selectedActionIndexes.set(record.id, current.actions.length);
        rerender();
      },
    },
    {
      label: "행 복사",
      testid: "db-enemy-action-duplicate",
      disabled: actions.length === 0,
      ...(actions.length === 0 ? { title: "행동을 추가하면 사용할 수 있습니다" } : {}),
      onClick: () => {
        const current = currentEnemy(record);
        const selected = liveSelectedActionIndex(record);
        const source = current.actions[selected];
        if (!source) return;
        const next = [...current.actions];
        next.splice(selected + 1, 0, { ...source });
        updateDatabaseRecord("enemies", record.id, { actions: next });
        selectedActionIndexes.set(record.id, selected + 1);
        rerender();
      },
    },
    {
      label: "행 제거",
      kind: "danger",
      testid: "db-enemy-action-delete",
      disabled: actions.length === 0,
      ...(actions.length === 0 ? { title: "행동을 추가하면 사용할 수 있습니다" } : {}),
      onClick: () => {
        const current = currentEnemy(record);
        if (current.actions.length === 0) return;
        const selected = liveSelectedActionIndex(record);
        updateDatabaseRecord("enemies", record.id, { actions: current.actions.filter((_, index) => index !== selected) });
        selectedActionIndexes.set(record.id, Math.max(0, selected - 1));
        rerender();
      },
    },
  ]);
  toolbar.classList.add("db-enemy-action-toolbar");
  if (actions.length === 0) {
    return el("div", {
      class: "db-enemy-attack-patterns is-empty",
      children: [
        toolbar,
        emptyState({
          // 폰트에 없는 글리프(⚔ 등)는 두부(□)로 떨어진다 — 공용 빈 상태와 같은 기호를 쓴다.
          icon: "○",
          title: "행동이 없습니다",
          body: "전투에서 일반 공격만 사용합니다. [행 추가]로 스킬·조건·우선도를 지정하세요.",
          compact: true,
          testid: "db-enemy-actions-empty",
        }),
      ],
    });
  }
  const body = el("tbody");
  // 런타임 선택 순서(priority*10 + 상황 점수)를 흉내내 우선도 내림차순으로 보여준다.
  // 편집은 정렬 순서가 아니라 원본 배열 인덱스를 써야 한다.
  const sorted = actions.map((action, index) => ({ action, index })).sort((left, right) => right.action.priority - left.action.priority);
  for (const { action, index } of sorted) {
    const dangling = action.skillId.length > 0 && !store.getCurrent().database.skills.some((skill) => skill.id === action.skillId);
    const label = action.skillId.length === 0 ? "일반 공격" : dangling ? `삭제된 스킬(${action.skillId})` : skillName(action.skillId);
    const selectRow = (event: Event): void => {
      selectedActionIndexes.set(record.id, index);
      markActiveActionRow(event.currentTarget instanceof HTMLElement ? event.currentTarget : null, index);
      onSelect();
    };
    const editRow = (event: Event): void => {
      selectRow(event);
      const live = currentEnemy(record).actions[index];
      if (live) openActionDialog(record, index, live, rerender);
    };
    body.append(
      el("tr", {
        class: `${index === selectedIndex ? "active" : ""}${dangling ? " is-dangling" : ""}`.trim(),
        attrs: { role: "button", tabindex: "0", "aria-label": `${label} 공격 패턴 편집`, "aria-pressed": String(index === selectedIndex) },
        dataset: { testid: `db-enemy-action-row-${index}`, actionIndex: String(index) },
        on: {
          // 선택은 제자리에서 클래스만 바꾼다. 예전처럼 rerender() 하면 첫 클릭에서 행이
          // DOM 에서 떨어져 나가 두 번째 클릭이 다른 노드에 떨어지고, 그래서 더블클릭으로
          // 행동 편집 창을 여는 경로가 아예 동작하지 않았다(qa-enemies.spec.ts 주석 참조).
          click: selectRow,
          focus: selectRow,
          contextmenu: (event) => {
            selectRow(event);
            const live = currentEnemy(record).actions[index];
            if (live && event instanceof MouseEvent) openActionContextMenu(record, index, live, event, rerender);
          },
          dblclick: editRow,
          keydown: (event) => {
            if (!(event instanceof KeyboardEvent) || (event.key !== "Enter" && event.key !== " ")) return;
            event.preventDefault();
            editRow(event);
          },
        },
        children: [
          el("td", { text: label }),
          el("td", { text: conditionLabel(action.condition) }),
          el("td", { text: String(action.priority) }),
        ],
      })
    );
  }
  const priorityHeader = el("th", { text: "우선도" });
  priorityHeader.title = "우선도 × 10 + 상황 점수로 행동을 고릅니다. 우선도가 낮아도 상황에 따라 선택될 수 있습니다.";
  return el("div", {
    class: "db-enemy-attack-patterns",
    children: [
      toolbar,
      el("div", {
        class: "db-enemy-attack-table",
        children: [
          el("table", {
            children: [
              el("thead", { children: [el("tr", { children: [el("th", { text: "행동" }), el("th", { text: "조건" }), priorityHeader] })] }),
              body,
            ],
          }),
        ],
      }),
      el("p", {
        class: "db-enemy-attack-hint",
        text: "행을 더블클릭하거나 Enter 를 눌러 조건·우선도·스위치를 편집합니다.",
      }),
    ],
  });
}

// Direct and store-driven renders can both detach the picker. Only repair that
// loss: subsequent input/focus owns navigation, even if it later lands on BODY.
function restoreActionSkillFocus(original: HTMLSelectElement): void {
  if (document.activeElement !== original || typeof requestAnimationFrame !== "function") return;
  let last = original;
  let cancelled = false;
  let frame = 0;
  const stop = (): void => {
    cancelled = true;
    cancelAnimationFrame(frame);
    document.removeEventListener("keydown", stop, true);
    document.removeEventListener("pointerdown", stop, true);
    document.removeEventListener("focusin", onFocus, true);
  };
  const onFocus = (event: FocusEvent): void => {
    if (event.target !== last) stop();
  };
  const tick = (remaining: number): void => {
    if (cancelled) return;
    const next = document.querySelector<HTMLSelectElement>('[data-testid="db-picker-enemy-action-skill"]');
    if (!next || next.dataset.enemyId !== original.dataset.enemyId || next.dataset.skillActionIndex !== original.dataset.skillActionIndex || next.disabled) {
      stop();
      return;
    }
    if (document.activeElement !== last) {
      if (last.isConnected || document.activeElement !== document.body) {
        stop();
        return;
      }
      last = next;
      next.focus();
    }
    if (remaining > 0 && !cancelled) frame = requestAnimationFrame(() => tick(remaining - 1));
    else stop();
  };
  document.addEventListener("keydown", stop, true);
  document.addEventListener("pointerdown", stop, true);
  document.addEventListener("focusin", onFocus, true);
  frame = requestAnimationFrame(() => tick(8));
}

function actionSkillField(record: EnemyRecord, rerender: () => void): HTMLElement {
  const action = currentEnemy(record).actions[liveSelectedActionIndex(record)];
  const skills = store.getCurrent().database.skills;
  const options = action?.skillId && !skills.some((skill) => skill.id === action.skillId)
    ? [...skills, { id: action.skillId, name: `삭제된 스킬(${action.skillId})` }]
    : skills;
  const node = selectField("스킬", "db-picker-enemy-action-skill", action?.skillId ?? "", options, (skillId) => {
    const current = currentEnemy(record);
    const index = liveSelectedActionIndex(record);
    const live = current.actions[index];
    if (!live) return;
    if (select instanceof HTMLSelectElement) restoreActionSkillFocus(select);
    updateDatabaseRecord("enemies", record.id, { actions: replaceAction(current.actions, index, { ...live, skillId }) });
    rerender();
  });
  const select = node.querySelector("select");
  if (select instanceof HTMLSelectElement) {
    select.dataset.enemyId = record.id;
    select.dataset.skillActionIndex = String(liveSelectedActionIndex(record));
    select.disabled = !action;
    const empty = select.querySelector("option");
    if (empty) empty.textContent = action ? "일반 공격" : "행동이 없습니다";
    if (!action) select.title = "행동을 추가하면 사용할 수 있습니다";
  }
  node.classList.add("db-enemy-action-skill-field");
  return node;
}

function actionCombatFields(record: EnemyRecord, rerender: () => void): HTMLElement[] {
  const profile = record.actionProfile;
  const attack = profile?.attack;
  const patchProfile = (mutate: (draft: NonNullable<EnemyRecord["actionProfile"]>) => void, shouldRerender = false): void => {
    const draft: NonNullable<EnemyRecord["actionProfile"]> = structuredClone(currentEnemy(record).actionProfile ?? {});
    mutate(draft);
    updateDatabaseRecord("enemies", record.id, { actionProfile: draft });
    if (shouldRerender) rerender();
  };
  const knockback = sliderStepperField("밀려남 저항", "db-field-enemy-knockback-resist", profile?.knockbackResist ?? 0, (value) =>
    patchProfile((draft) => {
      draft.knockbackResist = value;
    }),
    { min: 0, max: 1, step: 0.05 }
  );
  // 슬라이더+스테퍼는 2열 수치 그리드 한 칸(≈130px)에 안 들어간다 — 한 줄을 다 쓴다.
  knockback.classList.add("db-enemy-wide-field");
  knockback.title = "맞았을 때 밀려나지 않는 정도. 0 = 그대로 밀림, 1 = 전혀 안 밀림";
  const ENEMY_ATTACK_SHAPE_OPTIONS = [
    { id: "arc", name: "앞쪽 부채꼴" },
    { id: "circle", name: "주변 전체" },
    { id: "ring", name: "바깥 한 겹" },
    { id: "cross", name: "십자" },
  ];
  const attackKindOptions = [
    { id: "", name: "없음(접촉만)" },
    { id: "melee", name: "근접" },
    { id: "projectile", name: "투사체" },
    { id: "dash", name: "돌진" },
  ];
  const fields: HTMLElement[] = [
    ...(REALTIME_ACTION_STUDIO_ENABLED ? [el("div", {
      class: "db-cs-db-jump-banner db-enemy-wide-field",
      children: [
        el("div", {
          class: "db-cs-db-jump-text",
          children: [
            el("strong", { text: "⚔ 전투 스튜디오 보스 타임라인 · 물리 시뮬 연동" }),
            el("span", { text: "턴제 표 없는 전용 시퀀서·발밑 예고장판·30회 실물리 승률 검증" }),
          ],
        }),
        el("button", {
          class: "db-cs-btn is-primary",
          attrs: { type: "button" },
          dataset: { testid: "db-enemy-jump-combat-studio" },
          text: "⚔ 전투 스튜디오에서 열기 ↗",
          on: {
            click: () => {
              void import("@/editor/panels/combatStudioModalLazy").then(({ openCombatStudioModalLazy }) => {
                openCombatStudioModalLazy({ section: "enemies", enemyId: record.id });
              });
            },
          },
        }),
      ],
    })] : []),
    numberField("접촉 데미지", "db-field-enemy-contact-damage", profile?.contactDamage ?? 0, (value) =>
      patchProfile((draft) => {
        draft.contactDamage = value;
      }),
      { min: 0, max: 9999 }
    ),
    withTitle(numberField("알아채는 거리", "db-field-enemy-aggro-range", profile?.aggroRange ?? 5, (value) =>
      patchProfile((draft) => {
        draft.aggroRange = value;
      }),
      { min: 1, max: 30 }
    ), "플레이어가 몇 칸 안에 들어오면 알아채고 쫓아오는지(칸)"),
    numberField("이동 간격(ms)", "db-field-enemy-move-interval-ms", profile?.moveIntervalMs ?? 500, (value) =>
      patchProfile((draft) => {
        draft.moveIntervalMs = value;
      }),
      { min: 50, max: 10000 }
    ),
    knockback,
    selectField("공격 종류", "db-field-enemy-action-kind", attack?.kind ?? "", attackKindOptions, (value) => {
      if (!value) {
        updateDatabaseRecord("enemies", record.id, { actionProfile: { ...structuredClone(currentEnemy(record).actionProfile ?? {}), attack: undefined, extraAttacks: undefined } });
        rerender();
        return;
      }
      patchProfile((draft) => {
        draft.attack = {
          kind: value as "melee" | "projectile" | "dash",
          windupMs: draft.attack?.windupMs ?? 500,
          recoverMs: draft.attack?.recoverMs ?? 500,
          damage: draft.attack?.damage ?? 4,
          range: draft.attack?.range ?? 1,
          ...(draft.attack?.cooldownMs !== undefined ? { cooldownMs: draft.attack.cooldownMs } : {}),
          ...(draft.attack?.projectileSpeedTilesPerSec !== undefined ? { projectileSpeedTilesPerSec: draft.attack.projectileSpeedTilesPerSec } : {}),
        };
      }, true);
    }),
  ];
  if (attack) {
    // bounds 는 normalizeEnemyActionAttack(actionCombat.ts)의 clampInt 범위와 숫자까지 일치해야 한다.
    const attackBounds = {
      windupMs: { min: 100, max: 5000 },
      recoverMs: { min: 0, max: 5000 },
      damage: { min: 1, max: 9999 },
      range: { min: 1, max: 20 },
      cooldownMs: { min: 0, max: 30000 },
      projectileSpeedTilesPerSec: { min: 1, max: 30 },
    } as const;
    const patchAttack = (key: keyof typeof attackBounds, label: string, testid: string): HTMLElement =>
      numberField(label, testid, attack[key] ?? (key === "cooldownMs" ? DEFAULT_ATTACK_COOLDOWN_MS : key === "projectileSpeedTilesPerSec" ? DEFAULT_PROJECTILE_SPEED_TILES_PER_SEC : 0), (value) =>
        patchProfile((draft) => {
          if (!draft.attack) return;
          (draft.attack as unknown as Record<string, number>)[key] = value;
        }),
        attackBounds[key]
      );
    fields.push(
      patchAttack("windupMs", "선딜(ms)", "db-field-enemy-windup-ms"),
      patchAttack("recoverMs", "후딜(ms)", "db-field-enemy-recover-ms"),
      patchAttack("damage", "공격 데미지", "db-field-enemy-attack-damage"),
      patchAttack("range", "사거리", "db-field-enemy-attack-range"),
      patchAttack("cooldownMs", "쿨다운(ms)", "db-field-enemy-attack-cooldown")
    );
    if (attack.kind === "melee") {
      fields.push(
        selectField("범위 모양", "db-field-enemy-attack-shape", attack.shape ?? "arc", ENEMY_ATTACK_SHAPE_OPTIONS, (value) =>
          patchProfile((draft) => {
            if (!draft.attack) return;
            if (isEnemyAttackShape(value) && value !== "arc") draft.attack.shape = value;
            else delete draft.attack.shape;
          })
        )
      );
    }
    if (attack.kind === "projectile") {
      fields.push(patchAttack("projectileSpeedTilesPerSec", "탄 속도(타일/초)", "db-field-enemy-projectile-speed"));
    }
  }

  // 보스 HUD · 체간(Poise) · 다중 페이즈 설정
  const bossFields: HTMLElement[] = [
    selectField(
      "보스 등급",
      "db-field-enemy-action-boss",
      profile?.boss === true ? "boss" : "normal",
      [
        { id: "normal", name: "일반 몬스터" },
        { id: "boss", name: "보스 · 체간 BREAK" },
      ],
      (val) => {
        patchProfile((draft) => {
          if (val === "boss") {
            draft.boss = true;
            draft.maxPoise ??= 60;
            draft.phaseThresholds ??= [55];
          } else {
            delete draft.boss;
          }
        }, true);
      },
    ),
  ];
  if (profile?.boss === true) {
    const thresholdsStr = (profile.phaseThresholds ?? [55]).join(", ");
    bossFields.push(
      textField("보스 칭호", "db-field-enemy-action-boss-title", profile.bossTitle ?? "", (val) => {
        patchProfile((draft) => {
          const trimmed = val.trim();
          if (trimmed) draft.bossTitle = trimmed;
          else delete draft.bossTitle;
        });
      }),
      numberField("최대 체간(Poise)", "db-field-enemy-action-boss-poise", profile.maxPoise ?? 60, (val) => {
        patchProfile((draft) => {
          draft.maxPoise = val;
        });
      }, { min: 10, max: 9999 }),
      textField("페이즈 전환 HP(%)", "db-field-enemy-action-boss-phases", thresholdsStr, (val) => {
        const nums = val
          .split(",")
          .map((s) => Math.round(Number(s.trim())))
          .filter((n) => Number.isFinite(n) && n >= 5 && n <= 95);
        patchProfile((draft) => {
          if (nums.length > 0) draft.phaseThresholds = nums;
          else delete draft.phaseThresholds;
        });
      }),
    );
  }

  // 추가 공격 패턴 (extraAttacks, 최대 3개)
  const extraNodes: HTMLElement[] = [];
  if (attack) {
    const extras = profile?.extraAttacks ?? [];
    extras.forEach((extra, idx) => {
      const rowGrid = el("div", {
        class: "db-enemy-stat-grid",
        children: [
          selectField(`추가 패턴 #${idx + 1}`, `db-field-enemy-extra-kind-${idx}`, extra.kind, [
            { id: "melee", name: "근접" },
            { id: "projectile", name: "투사체" },
            { id: "dash", name: "돌진" },
          ], (kind) => {
            patchProfile((draft) => {
              const target = draft.extraAttacks?.[idx];
              if (target) target.kind = kind as "melee" | "projectile" | "dash";
            }, true);
          }),
          numberField("발동 체력 이하(%, 0=상시)", `db-field-enemy-extra-hp-${idx}`, extra.hpBelowPercent ?? 0, (hpPct) => {
            patchProfile((draft) => {
              const target = draft.extraAttacks?.[idx];
              if (!target) return;
              if (hpPct >= 1 && hpPct <= 99) target.hpBelowPercent = hpPct;
              else delete target.hpBelowPercent;
            });
          }, { min: 0, max: 99 }),
          numberField("데미지", `db-field-enemy-extra-dmg-${idx}`, extra.damage, (dmg) => {
            patchProfile((draft) => {
              const target = draft.extraAttacks?.[idx];
              if (target) target.damage = dmg;
            });
          }, { min: 1, max: 9999 }),
          numberField("사거리", `db-field-enemy-extra-range-${idx}`, extra.range, (rng) => {
            patchProfile((draft) => {
              const target = draft.extraAttacks?.[idx];
              if (target) target.range = rng;
            });
          }, { min: 1, max: 20 }),
          numberField("선딜(ms)", `db-field-enemy-extra-windup-${idx}`, extra.windupMs, (ms) => {
            patchProfile((draft) => {
              const target = draft.extraAttacks?.[idx];
              if (target) target.windupMs = ms;
            });
          }, { min: 100, max: 5000 }),
          ...(extra.kind === "melee"
            ? [
              selectField("범위 모양", `db-field-enemy-extra-shape-${idx}`, extra.shape ?? "arc", ENEMY_ATTACK_SHAPE_OPTIONS, (shape) => {
                patchProfile((draft) => {
                  const target = draft.extraAttacks?.[idx];
                  if (!target) return;
                  if (isEnemyAttackShape(shape) && shape !== "arc") target.shape = shape;
                  else delete target.shape;
                });
              }),
            ]
            : []),
        ],
      });
      const removeBtn = el("button", {
        class: "db-ws-btn",
        text: `추가 패턴 #${idx + 1} 삭제`,
        attrs: { type: "button" },
        dataset: { testid: `db-field-enemy-extra-remove-${idx}` },
        on: {
          click: () => {
            patchProfile((draft) => {
              const list = [...(draft.extraAttacks ?? [])];
              list.splice(idx, 1);
              if (list.length > 0) draft.extraAttacks = list;
              else delete draft.extraAttacks;
            }, true);
          },
        },
      });
      extraNodes.push(rowGrid, removeBtn);
    });
    if (extras.length < 3) {
      extraNodes.push(
        el("button", {
          class: "db-ws-btn",
          text: "+ 추가 공격 패턴 넣기 (2페이즈 광역기·원거리 견제 등)",
          attrs: { type: "button" },
          dataset: { testid: "db-field-enemy-extra-add" },
          on: {
            click: () => {
              patchProfile((draft) => {
                draft.extraAttacks = [
                  ...(draft.extraAttacks ?? []),
                  { kind: "melee", shape: "circle", windupMs: 650, recoverMs: 480, damage: Math.max(6, (draft.attack?.damage ?? 8) + 4), range: 2, cooldownMs: 1400, hpBelowPercent: 55 },
                ];
              }, true);
            },
          },
        }),
      );
    }
  }

  return [
    el("p", { class: "db-ws-usage", text: "시스템의 액션 전투와 맵의 액션 전투를 모두 켜야 적용됩니다. 접촉 피해는 공격 피해와 별도입니다." }),
    el("div", { class: "db-enemy-stat-grid", children: fields }),
    el("div", { class: "db-enemy-stat-grid", children: bossFields }),
    ...extraNodes,
  ];
}
