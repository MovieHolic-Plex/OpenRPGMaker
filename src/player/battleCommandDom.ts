import { enemyHidesHp } from "@/project/enemyHpVisibility";
import { statStageEffectText } from "@/battle/statStages";
import { battleTypeBadges } from "@/player/battleTypeBadges";
import { captureConditionLabel, captureConditionMultiplier } from "@/battle/captureBalls";
import { gen1CaptureProbability } from "@/battle/gen1/capture";
import { readGen1MajorStatus } from "@/battle/gen1/status";
import { evaluateMatchupBadge } from "@/battle/trainerAi";
import { captureItemMultiplier, captureStatusMultiplier, captureSuccessRate, monsterSpeciesForEnemy } from "@/project/monsterCollection";
import { isBattleItemUserEligible } from "@/battle/battleItemEligibility";
import type {
  ActorCommand,
  BattleBattlerSnapshot,
  BattleRuntime,
  BattleSnapshot,
  TargetedActorCommand,
} from "@/battle/runtime";
import { commandPromptState, type BattleDirectorState } from "@/player/battleDirectorDom";
import { battleNameText, disambiguatedBattlerName, hpBarState, syncStatusIcons } from "@/player/battleFieldDom";
import type { BattlePresentationLedger } from "@/player/battlePresentation";
import { noEscapeInlineReason } from "@/player/emeraldBattleNarration";
import { store } from "@/project/store";
import { resolveAssetResourceUrl } from "@/assets/generatedAssetResourceResolver";
import { isEmeraldMonsterStyle } from "@/project/emeraldMonsterStyle";
import type { ItemId, Project, SkillId, SkillRecord } from "@/project/types";
import { resolveTerms, type ResolvedTerms } from "@/project/terms";
import { isCaptureTool } from "@/project/itemUsage";
import { activeActor, predictSkillDamageFor } from "@/battle/battlePredict";
import { battleCommandsForActor, type RuntimeBattleCommand } from "@/battle/battleCommands";
import { alreadyAppliedLabel, skillAddsNothingTo, skillAlreadyAppliedStateId } from "@/battle/battleSkillRedundancy";
import { battleActorSkillFailure, battleSkillMpCostFor, battleSkillResource2Cost, battleSkillUseFailure, battleSkillUseFailureLabel, battlerSkillIdsWithGrants, comboActorIdsOf, comboParticipantsFromSnapshot, comboSkillIdsFor } from "@/battle/battleSkillUse";
import { resource2Config } from "@/battle/battleGauges";
import { targetScopeForCommand } from "@/battle/battleTargetResolver";
import { BATTLE_KEY_PROMPT } from "@/player/keyBindings";
import { mountBattleCommandCss } from "@/project/battleCommandCss";
import { withJosa } from "@/util/josa";
import { teamSwapCommandNodes } from "@/player/battleTeamSwapDom";
import { elementDisplayName, skillHelp, skillHelpOneLiner, skillHelpTagLine } from "@/battle/skillHelp";
import { battlerTypes, typeChartMultiplierForTypes } from "@/battle/typeChart";
import { effectivenessFeedbackHidden, resolveBattleStaging } from "@/project/battleStaging";

export type BattleCommandSubmenu =
  | { readonly kind: "skill"; readonly command: RuntimeBattleCommand }
  /** 연계기(듀얼·트리플 테크) 목록 — 기술 목록과 따로 「연계」 명령으로 연다. */
  | { readonly kind: "combo" }
  | { readonly kind: "pokemonFight" }
  | { readonly kind: "item" }
  | { readonly kind: "capture" }
  | { readonly kind: "switch" }
  | null;

export interface BattleCommandPanelOptions {
  readonly runtime: BattleRuntime;
  /** 기술·연계기 목록을 찾는 프로젝트. 생략 = 저장소의 프로젝트(BattleDomOptions.project 가 넘긴다). */
  readonly project?: Project;
  readonly submenu: BattleCommandSubmenu;
  setSubmenu(submenu: BattleCommandSubmenu): void;
  setDirectorState(state: BattleDirectorState): void;
  render(): void;
  runActorCommand(command: ActorCommand): void;
  /** 팀 교대 전투(system.battleTeams) 전용 — 설정이 없으면 호출되지 않는다. */
  runTeamSwap?(targetTeamId: string): void;
  /** 연계 대기 — 준비된 연계기가 없을 때 「연계」를 누르면 차례를 미루고 동료를 기다린다(runtime.holdForCombo). */
  holdForCombo?(): void;
  beginTargetCommand(command: TargetedActorCommand): void;
  confirmTargetSelection(targetId: string): void;
  cancelTargetSelection?(): void;
}

/** 한 번 그리는 동안만 목록(기술·연계기)이 읽는 프로젝트 — options.project 가 있을 때만 저장소 대신 쓴다. */
let panelListingProject: Project | undefined;
function listingProject(): Project {
  return panelListingProject ?? store.getCurrent();
}

export function commandPanel(snapshot: BattleSnapshot, options: BattleCommandPanelOptions): HTMLElement {
  panelListingProject = options.project;
  try {
    return buildCommandPanel(snapshot, options);
  } finally {
    panelListingProject = undefined;
  }
}

function buildCommandPanel(snapshot: BattleSnapshot, options: BattleCommandPanelOptions): HTMLElement {
  const panel = document.createElement("div");
  panel.className = "battle-command-panel";
  mountBattleCommandCss(panel, store.getCurrent().system.battleCommandCss ?? "");
  const terms = resolveTerms(store.getCurrent());
  // 누구의 차례인지 — 스킨이 `attr(data-actor-name)` 으로 카드 위 턴 칩을 그린다(rm2000).
  // 4인 파티에서 파티 카드의 강조 행만으로는 명령 카드와 시선이 멀어 "지금 누가 고르는지" 가
  // 한눈에 안 들어왔다. 데이터 속성이라 다른 스킨·테스트에는 영향이 없다.
  const activeActor = snapshot.actors.find((entry) => entry.recordId === snapshot.activeActorId);
  if (activeActor) panel.dataset.actorName = activeActor.name;

  if (snapshot.phase === "targetSelect") {
    panel.setAttribute("aria-label", terms.target);
    // 적 대상 선택도 하단 패널에 대상 메뉴를 유지한다. 예전에는 패널을 통째로 비워
    // ("field" 표시) 하단 밴드가 빈 화면이 됐고, 어느 적이 선택됐는지 읽을 곳이 없었다.
    panel.dataset.targetPresentation = "menu";
    panel.append(targetPrompt(snapshot, terms));
    const targetMenu = targetSelectionMenu(snapshot, options, terms);
    targetMenu.append(targetCancelButton(options, terms));
    attachScrollCue(targetMenu);
    panel.append(targetMenu);
    panel.append(keyPrompts());
    return panel;
  }
  if (snapshot.phase !== "actorCommand") return panel;

  if (snapshot.battleFlow === "strict") panel.append(strictFlowStatus(snapshot));
  const menu = commandGrid(snapshot, options, false);
  // 뒤로/취소는 메뉴의 마지막 항목이다. 패널의 형제로 두면 패널 그리드에 암시적 행이
  // 생기고 그 행이 남은 높이를 전부 가져가 메뉴 행(1fr)이 0px 로 굶는다(실측:
  // panelRows "0px 13.5px 106.5px", 메뉴 clientHeight 0). 그래서 메뉴 안에 넣는다.
  if (options.submenu && !(options.submenu.kind === "switch" && snapshot.forcedSwitchActorId)) {
    menu.append(submenuBackButton(options, terms));
  }
  attachScrollCue(menu);
  panel.append(menu);
  if (options.submenu?.kind === "skill" || options.submenu?.kind === "combo") {
    // 기본(line)은 큰 창 없이 질문 줄(「카엘은 무엇을 할까?」) 자리에 한 줄 — syncBattleSkillHelp 가 문장 창에 쓴다.
    if (resolveBattleStaging(store.getCurrent().system.battleStaging).skillHint === "window") {
      panel.dataset.skillHelp = "true";
      panel.append(skillHelpBox());
    } else panel.dataset.skillHint = "line";
  }
  panel.append(keyPrompts());
  return panel;
}

/** 기술 도움말 창 — 커서가 선 기술의 설명·비용·꼬리표. 내용은 syncBattleSkillHelp 가 채운다. */
function skillHelpBox(): HTMLElement {
  const box = document.createElement("div");
  box.className = "battle-skill-help";
  box.dataset.testid = "battle-skill-help";
  box.setAttribute("role", "status");
  box.setAttribute("aria-live", "polite");
  box.hidden = true;
  return box;
}

/**
 * 커서가 선 버튼의 기술 도움말을 그린다(battleDom 의 커서 표시가 부른다). 도움말 창이 없거나 기술 행이 아니면 숨긴다.
 * 터치는 첫 탭이 커서만 옮기고(이 창이 뜬다) 같은 행을 한 번 더 누르면 쓴다 — battleDom 의 터치 가드.
 */
export function syncBattleSkillHelp(host: HTMLElement, selected: HTMLElement | undefined, actor: BattleBattlerSnapshot | undefined): void {
  syncBattleSkillHintLine(host, selected, actor);
  const box = host.querySelector<HTMLElement>(".battle-skill-help");
  if (!box) return;
  const skillId = selected?.dataset.skillHelpId;
  const project = store.getCurrent();
  const skill = skillId ? project.database.skills.find((record) => record.id === skillId) : undefined;
  if (!skill) {
    box.hidden = true;
    box.replaceChildren();
    return;
  }
  if (box.dataset.skillId === skill.id && !box.hidden) return;
  const help = skillHelp(project, skill, actor ? { recordId: actor.recordId, maxMp: actor.maxMp, ...(actor.equipmentEffects ? { equipmentEffects: actor.equipmentEffects } : {}) } : undefined);
  box.dataset.skillId = skill.id;
  box.dataset.combo = help.comboNames ? "true" : "false";
  const head = document.createElement("div");
  head.className = "battle-skill-help-head";
  const name = document.createElement("strong");
  name.className = "battle-skill-help-name";
  name.textContent = help.comboNames ? `${help.name} — ${help.comboNames.join(" × ")}` : help.name;
  const cost = document.createElement("span");
  cost.className = "battle-skill-help-cost";
  cost.textContent = help.cost;
  head.append(name, cost);
  const tags = document.createElement("div");
  tags.className = "battle-skill-help-tags";
  tags.dataset.testid = "battle-skill-help-tags";
  tags.textContent = skillHelpTagLine(help);
  const children: HTMLElement[] = [head, tags];
  if (help.description) {
    const description = document.createElement("p");
    description.className = "battle-skill-help-description";
    description.dataset.testid = "battle-skill-help-description";
    description.textContent = help.description;
    children.push(description);
  }
  if (selected?.dataset.battleCommandInert === "true" && selected.dataset.battleCommandInertReason) {
    const reason = document.createElement("div");
    reason.className = "battle-skill-help-reason";
    reason.textContent = selected.dataset.battleCommandInertReason;
    children.push(reason);
  }
  box.replaceChildren(...children);
  box.hidden = false;
}

/**
 * 한 줄 도움말(system.battleStaging.skillHint = line, 기본) — 기술·연계 목록에서 커서가 선 기술을
 * 문장 창의 질문 줄(「카엘은 무엇을 할까?」) 자리에 「MP6 · 적 전체 · 냉기 · 둔화」 한 줄로 바꿔 쓴다.
 * 문장 창의 줄은 건드리지 않고 위에 겹치는 한 줄만 붙였다 뗀다 — 목록을 닫으면 원래 질문이 그대로 보인다.
 */
function syncBattleSkillHintLine(host: HTMLElement, selected: HTMLElement | undefined, actor: BattleBattlerSnapshot | undefined): void {
  const scene = host.closest<HTMLElement>(".battle-scene") ?? host.ownerDocument;
  const windowNode = scene.querySelector<HTMLElement>(".battle-message-window");
  if (!windowNode) return;
  const lineMode = Boolean(host.querySelector("[data-skill-hint='line']"));
  const project = store.getCurrent();
  const skillId = lineMode ? selected?.dataset.skillHelpId : undefined;
  const skill = skillId ? project.database.skills.find((record) => record.id === skillId) : undefined;
  let hint = windowNode.querySelector<HTMLElement>(".battle-message-hint");
  // 커서가 선 루트 명령이 못 쓰는 것이고 사유가 버튼 안에 안 들어갈 만큼 길면, 질문 줄 자리에 그 사유를 보인다.
  const rootReason = !skill && selected?.dataset.battleCommandInert === "true" && selected.dataset.testid?.startsWith("actor-command-")
    ? selected.dataset.battleCommandInertReason
    : undefined;
  if (!skill && rootReason && rootReason.length > ROOT_INLINE_REASON_MAX) {
    if (!hint) {
      hint = document.createElement("div");
      hint.className = "battle-message-line battle-message-hint";
      hint.dataset.testid = "battle-skill-hint";
      const lines = windowNode.querySelector<HTMLElement>(".battle-message-lines") ?? windowNode;
      lines.prepend(hint);
    }
    delete hint.dataset.skillId;
    hint.dataset.inert = "true";
    hint.textContent = rootReason;
    windowNode.dataset.skillHint = "true";
    return;
  }
  if (!skill) {
    hint?.remove();
    delete windowNode.dataset.skillHint;
    return;
  }
  if (!hint) {
    // 문장 줄과 같은 칸·같은 글꼴로 보이도록 줄 목록 맨 앞에 끼운다(원래 질문 줄은 CSS 가 잠시 숨긴다).
    hint = document.createElement("div");
    hint.className = "battle-message-line battle-message-hint";
    hint.dataset.testid = "battle-skill-hint";
    const lines = windowNode.querySelector<HTMLElement>(".battle-message-lines") ?? windowNode;
    lines.prepend(hint);
  }
  const inert = selected?.dataset.battleCommandInert === "true" ? selected.dataset.battleCommandInertReason : undefined;
  const text = skillHelpOneLiner(project, skill, actor ? { recordId: actor.recordId, maxMp: actor.maxMp, ...(actor.equipmentEffects ? { equipmentEffects: actor.equipmentEffects } : {}) } : undefined);
  hint.dataset.skillId = skill.id;
  hint.dataset.inert = inert ? "true" : "false";
  // 막힌 기술은 사유가 먼저다 — 한 줄 창은 넘치면 끝을 말줄임하므로, 사유를 뒤에 붙이면 정작 「왜 못 쓰나」가 잘린다
  // (2026-10-30 이세계 고딩: 「MP4 · 아군 전체 · 공격 상승 — 이미 공격 상승」이 창을 넘쳤다).
  hint.textContent = inert ? `${inert} · ${text}` : text;
  hint.title = skill.description;
  windowNode.dataset.skillHint = "true";
}

/**
 * 스크롤 가능한 커맨드 메뉴(4행 스크롤포트) 아래에 항목이 더 있으면 "▾" 신호를 띄운다.
 * sticky + bottom:0 이라 잘린 동안은 뷰포트 하단에 떠 있다가, 끝까지 스크롤하면 마지막
 * 행 자리에 도킹된다. 도주/교체가 카드 밖에 잘려 존재 자체가 안 보이던 문제
 * (실플레이 11판 적대 리뷰)를 막는다. 스크롤이 없는 스킨에서는 hidden 처리된다.
 */
function attachScrollCue(menu: HTMLElement): void {
  const cue = document.createElement("div");
  cue.className = "battle-command-scroll-cue";
  cue.setAttribute("aria-hidden", "true");
  cue.dataset.testid = "battle-command-scroll-cue";
  cue.textContent = "▾";
  cue.hidden = true;
  menu.append(cue);
  // 큐 자신도 그리드 한 트랙을 차지해 scrollHeight 에 들어간다. 이를 빼지 않으면 마지막 행에
  // 커서가 있어도 "더 있다" 신호가 켜진 채 그 행 위에 얹혔다(2026-09-14 실측: 5행 메뉴에 유령 행 1개).
  const syncCue = (): void => {
    if (!menu.isConnected) return;
    const cueHeight = cue.hidden ? 0 : cue.offsetHeight;
    const contentHeight = menu.scrollHeight - cueHeight;
    const overflow = contentHeight - menu.clientHeight > 1;
    const atEnd = menu.scrollTop + menu.clientHeight >= contentHeight - 1;
    cue.hidden = !overflow || atEnd;
  };
  // 패널은 detached 상태로 만들어져 같은 태스크에서 DOM 에 붙는다 — 마이크로태스크면
  // 붙은 뒤 레이아웃을 읽을 수 있다. rAF 는 fake-timer 환경에서 타이머 누수로 잡힌다.
  queueMicrotask(syncCue);
  // 끝까지 스크롤되면(키보드 커서 이동이 scrollIntoView 를 부른다) 신호를 거둔다.
  menu.addEventListener("scroll", syncCue);
}

export function enemyListPanel(snapshot: BattleSnapshot): HTMLElement {
  const panel = document.createElement("div");
  panel.className = "battle-enemy-list-panel";
  panel.append(enemyNameList(snapshot.enemies, snapshot));
  syncEnemyPartyBalls(panel, snapshot);
  return panel;
}

/** 표준 커맨드 종류는 클래스에 적힌 이름 대신 프로젝트 용어를 쓴다.
 *  예전에는 attack/skill/item 만 용어를 타고 defend/escape/capture 는 `command.name` 이라
 *  영어 용어 + 한글 방어/도주가 한 메뉴에 섞였다(실측: Attack / Skill / Item / 방어 / 도주). */
export function battleCommandKindLabel(command: RuntimeBattleCommand, terms: ResolvedTerms): string {
  const normalizedName = command.name.trim().toLowerCase();
  switch (command.kind) {
    case "attack":
      return terms.attack;
    case "skill":
      return command.id === "cmd_skill"
        || normalizedName === "skill"
        || normalizedName === "스킬"
        || normalizedName === "기술"
        ? terms.skill
        : command.name;
    case "item":
      return command.id === "cmd_item"
        || normalizedName === "item"
        || normalizedName === "아이템"
        ? terms.item
        : command.name;
    case "defend":
      return terms.defend;
    case "escape":
      return terms.escape;
    case "capture":
      return terms.capture;
    default:
      return command.name;
  }
}

function commandGrid(snapshot: BattleSnapshot, options: BattleCommandPanelOptions, targetMode: boolean): HTMLElement {
  const actor = activeActor(snapshot);
  const menu = document.createElement("div");
  menu.className = "battle-command-menu";
  menu.dataset.testid = "battle-command-grid";
  const terms = resolveTerms(store.getCurrent());

  if (options.submenu?.kind === "skill") {
    menu.append(...skillSubmenu(snapshot, options, terms));
    return menu;
  }
  if (options.submenu?.kind === "combo") {
    menu.append(...comboSubmenu(snapshot, options, terms));
    return menu;
  }
  if (options.submenu?.kind === "pokemonFight") {
    menu.append(...pokemonFightSubmenu(snapshot, options));
    return menu;
  }
  if (options.submenu?.kind === "item") {
    menu.append(...itemSubmenu(snapshot, options, terms));
    return menu;
  }
  if (options.submenu?.kind === "capture") {
    menu.append(...captureSubmenu(snapshot, options, terms));
    return menu;
  }
  // 포켓몬 화면에서 앞 몬스터가 쓰러지면 바로 다음 몬스터 목록이다 — 「무엇을 할까? ▸교체」 한 칸을 먼저 눌러야 해서
  // 플레이 영상에서 40초 가까이 멈춰 있었다(2026-10-07).
  if (options.submenu?.kind === "switch" || (snapshot.forcedSwitchActorId && store.getCurrent().system.battleUiStyle === "pokemon")) {
    menu.append(...switchSubmenu(snapshot, options, terms));
    return menu;
  }

  const project = store.getCurrent();
  if (isPokemonMonsterActor(project, actor) && !snapshot.forcedSwitchActorId) {
    menu.classList.add("battle-pokemon-root");
    menu.append(...pokemonRootCommands(snapshot, options, targetMode));
    return menu;
  }
  menu.classList.add("battle-standard-root");
  const overrideCommandIds = actor?.recordId
    ? snapshot.eventState.actorBattleCommands?.[actor.recordId]
    : undefined;
  for (const command of battleCommandsForActor(project, actor?.recordId, {
    classId: actor?.classId,
    includeSwitch: snapshot.reserveActors.length > 0 && (!snapshot.teams || snapshot.switchCandidateActorIds.length > 0),
    forceSwitchOnly: Boolean(snapshot.forcedSwitchActorId),
    overrideCommandIds,
    grantedCommands: actor?.equipmentEffects?.grantedCommands,
  })) {
    // 결투 규칙 noItems — 아이템 명령은 메뉴에서 뺀다(런타임도 같은 규칙으로 거부).
    if (command.kind === "item" && snapshot.duel?.noItems) continue;
    menu.append(commandControl(snapshot, options, command, actor, targetMode));
    // 「연계」는 기술 명령 바로 뒤에 선다 — 연계기를 쓸 수 있는 동료가 참전 중일 때만.
    if (command.kind === "skill" && !command.skillId && !menu.querySelector("[data-testid='actor-command-combo']")) {
      const combo = comboCommandButton(snapshot, options, actor, targetMode);
      if (combo) menu.append(combo);
    }
  }
  if (!menu.querySelector("[data-testid='actor-command-combo']") && !snapshot.forcedSwitchActorId) {
    const combo = comboCommandButton(snapshot, options, actor, targetMode);
    if (combo) menu.append(combo);
  }
  if (!targetMode && !snapshot.forcedSwitchActorId) {
    menu.append(...teamSwapCommandNodes(snapshot, options, commandButton));
    const executableButton = 'button:not(:disabled):not([aria-disabled="true"]):not([data-no-usable-skill])';
    if (overrideCommandIds?.length === 0 && !menu.querySelector(executableButton)) {
      menu.append(commandButton("대기", "actor-command-pass", "boot", "", () => options.runActorCommand({ kind: "pass" })));
    }
  }
  // 붙은 뒤(마이크로태스크) 못 쓰는 명령의 사유가 메뉴 오른쪽 끝을 넘는지 재서 맞춘다 — attachScrollCue 와 같은 시점.
  queueMicrotask(() => fitInertReasons(menu));
  return menu;
}

/**
 * 루트 명령의 거절 사유(「이 싸움에서는 도주할 수 없습니다.」)는 버튼 안 한 줄이라 2열 메뉴에서 버튼·메뉴 폭을 넘으면
 * 메뉴의 overflow 에 그냥 잘렸다(2026-10-31 jb3a jrpg 보스전 「…도주할 수 없」). 사유가 메뉴 안쪽 오른쪽 끝을 넘을 때만
 * 실제 남은 폭을 재서 그 폭으로 두 줄까지 감싸고, 그래도 넘치면 끝을 말줄임한다. 넘치지 않으면 손대지 않는다.
 * 전투 장면은 transform 으로 축소·확대되므로 화면 px 를 레이아웃 px 로 되돌려 쓴다.
 */
function fitInertReasons(menu: HTMLElement): void {
  if (!menu.isConnected) return;
  const reasons = Array.from(menu.querySelectorAll<HTMLElement>(".battle-command-reason"));
  if (reasons.length === 0) return;
  const menuRect = menu.getBoundingClientRect();
  if (menu.offsetWidth <= 0 || menuRect.width <= 0) return;
  const scale = menuRect.width / menu.offsetWidth;
  const menuStyle = getComputedStyle(menu);
  const innerRight = menuRect.right - (Number.parseFloat(menuStyle.paddingRight) || 0) * scale
    - (Number.parseFloat(menuStyle.borderRightWidth) || 0) * scale;
  for (const reason of reasons) {
    if (reason.offsetParent === null) continue;
    const rect = reason.getBoundingClientRect();
    if (rect.right <= innerRight + 0.5 && reason.scrollWidth <= reason.clientWidth + 1) continue;
    const room = Math.floor((innerRight - rect.left) / scale) - 2;
    if (room <= 0) continue;
    reason.dataset.reasonFit = "wrap";
    // 스킨 규칙(한 줄·inline-block)은 특이도가 높아 인라인으로 덮는다. 두 줄을 넘으면 끝을 말줄임.
    reason.style.setProperty("display", "-webkit-box");
    reason.style.setProperty("-webkit-box-orient", "vertical");
    reason.style.setProperty("-webkit-line-clamp", "2");
    reason.style.setProperty("white-space", "normal");
    reason.style.setProperty("word-break", "keep-all");
    reason.style.setProperty("overflow-wrap", "anywhere");
    reason.style.setProperty("overflow", "hidden");
    reason.style.setProperty("line-height", "1.15");
    reason.style.setProperty("max-width", `${room}px`);
    reason.style.setProperty("width", "max-content");
  }
}

function isPokemonMonsterActor(
  project: ReturnType<typeof store.getCurrent>,
  actor: BattleBattlerSnapshot | undefined,
): actor is BattleBattlerSnapshot & { readonly monsterInstanceId: string } {
  return project.system.battleUiStyle === "pokemon" && Boolean(actor?.monsterInstanceId);
}

function pokemonRootCommands(
  snapshot: BattleSnapshot,
  options: BattleCommandPanelOptions,
  targetMode: boolean,
): HTMLElement[] {
  const switches = switchCandidates(snapshot);
  const items = battleItems(snapshot);
  const balls = captureItems(snapshot);
  return [
    commandButton("싸운다", "actor-command-fight", "fire", "", () => {
      if (targetMode) return;
      options.setSubmenu({ kind: "pokemonFight" });
      options.render();
    }, targetMode),
    ...(snapshot.duel?.noItems ? [] : [commandButton("가방", "actor-command-item", "bag", items.length + balls.length > 0 ? `${items.length + balls.length}종` : "없음", () => {
      if (targetMode || items.length + balls.length === 0) return;
      options.setSubmenu({ kind: "item" });
      options.render();
    }, targetMode || items.length + balls.length === 0)]),
    commandButton("몬스터", "actor-command-pkmn", "switch", switches.length > 0 ? `${switches.length}명` : "없음", () => {
      if (targetMode || switches.length === 0) return;
      options.setSubmenu({ kind: "switch" });
      options.render();
    }, targetMode || switches.length === 0),
    commandButton(snapshot.duel?.forfeit ? "기권" : "도망간다", "actor-command-run", "boot", "", () => {
      if (!targetMode) options.runActorCommand({ kind: "escape" });
    }, targetMode || !snapshot.canEscape, snapshot.canEscape ? undefined : noEscapeInlineReason(snapshot)),
  ];
}

function commandControl(
  snapshot: BattleSnapshot,
  options: BattleCommandPanelOptions,
  command: RuntimeBattleCommand,
  actor: BattleBattlerSnapshot | undefined,
  targetMode: boolean
): HTMLElement {
  const terms = resolveTerms(store.getCurrent());
  const label = command.kind === "escape" && snapshot.duel?.forfeit
    ? "기권"
    : battleCommandKindLabel(command, terms);
  switch (command.kind) {
    case "attack": {
      // gen1 모델에서 사용 가능한 기술이 남아 있으면 통상 공격은 런타임이 거부한다
      // (Struggle 폴백 전용). 예전에는 버튼이 살아 있어 대상까지 고른 뒤 조용히
      // 무시됐다 — pokemon 스킨의 Fight 와 같은 의미로 비활성 + 사유를 표시한다.
      const project = store.getCurrent();
      const gen1Blocked = project.system.battleModel === "gen1"
        && actor != null
        && actor.skillIds.some((skillId) => !battleSkillUseFailure(project, actor, skillId));
      return commandButton(label, commandTestId(command), "sword", "", () => {
        if (!targetMode) options.beginTargetCommand({ kind: "attack" });
      }, targetMode || gen1Blocked,
        gen1Blocked ? "사용 가능한 기술이 있어 통상 공격을 쓸 수 없습니다." : undefined);
    }
    case "skill": {
      const skillIds = listedSkillIds(actor, command, snapshot);
      const project = store.getCurrent();
      const onlySkill = skillIds.length === 1 ? project.database.skills.find((skill) => skill.id === skillIds[0]) : undefined;
      const failure = skillIds.length === 1 && actor ? actorSkillFailure(snapshot, actor, skillIds[0]!) : undefined;
      const reason = failure && actor ? battleSkillUseFailureLabel(failure, onlySkill, actor, project) : skillIds.length === 0 ? "사용 가능한 스킬이 없습니다." : undefined;
      const button = commandButton(label, commandTestId(command), "fire", skillIds.length === 0 ? "없음" : "", () => {
        if (targetMode || skillIds.length === 0) return;
        if (skillIds.length === 1 && actor) {
          options.beginTargetCommand({ kind: "skill", skillId: skillIds[0]! });
          return;
        }
        options.setSubmenu({ kind: "skill", command });
        options.render();
      }, targetMode || skillIds.length === 0 || Boolean(failure), reason);
      // 사유를 살펴볼 수 있게 메뉴는 열어 두고, 아무 기술도 못 쓰면 대기 명령을 허용한다.
      if (skillIds.length > 1 && !skillIds.some(skillId => !skillChoiceDisabledReason(snapshot, actor, skillId,
        project.database.skills.find(skill => skill.id === skillId)))) {
        button.dataset.noUsableSkill = "true";
      }
      return button;
    }
    case "item": {
      const items = battleItems(snapshot);
      const itemBtn = commandButton(label, commandTestId(command), "bag", items.length > 0 ? `${items.length}종` : "없음", () => {
        if (targetMode || items.length === 0) return;
        options.setSubmenu({ kind: "item" });
        options.render();
      }, items.length === 0);
      return itemBtn;
    }
    case "capture": {
      const items = captureItems(snapshot);
      return commandButton(label, commandTestId(command), "target", items.length > 0 ? `${items.length}종` : "없음", () => {
        if (targetMode || items.length === 0) return;
        options.setSubmenu({ kind: "capture" });
        options.render();
      }, targetMode || items.length === 0);
    }
    case "defend":
      return commandButton(label, commandTestId(command), "shield", "", () => {
        if (!targetMode) options.runActorCommand({ kind: "defend" });
      }, targetMode);
    case "escape":
      return commandButton(label, commandTestId(command), "boot", "", () => {
        if (!targetMode) options.runActorCommand({ kind: "escape" });
      }, targetMode || !snapshot.canEscape, snapshot.canEscape ? undefined : noEscapeInlineReason(snapshot));
    case "commonEvent": {
      // RM2003 「이벤트 연결」 — 대상 없이 바로 행동이 되고, 차례가 오면 공통 이벤트를 실행한다.
      const commonEventId = command.commonEventId;
      return commandButton(label, commandTestId(command), "fire", "", () => {
        if (!targetMode && commonEventId) options.runActorCommand({ kind: "commonEvent", commonEventId });
      }, targetMode || !commonEventId);
    }
    case "switch": {
      const candidates = switchCandidates(snapshot);
      return commandButton(command.name, commandTestId(command), "switch", candidates.length > 0 ? `${candidates.length}명` : "없음", () => {
        if (targetMode || candidates.length === 0) return;
        options.setSubmenu({ kind: "switch" });
        options.render();
      }, targetMode || candidates.length === 0);
    }
  }
}

const PREVIEW_COMMAND_ICON: Readonly<Record<RuntimeBattleCommand["kind"], string>> = {
  attack: "sword", skill: "fire", item: "bag", capture: "target", defend: "shield", escape: "boot", commonEvent: "fire", switch: "switch",
};

/**
 * 편집기 「전투 명령」 탭의 미리보기(qa1124 항목 7): 전투에서 쓰는 명령 창과 같은 패널·버튼(commandButton)으로 그 명령 목록을 그린다.
 * 누르면 아무 일도 하지 않는다. 패널에는 프로젝트의 명령 창 CSS(system.battleCommandCss)도 그대로 붙는다.
 */
export function battleCommandMenuPreview(commands: readonly RuntimeBattleCommand[], terms: ResolvedTerms): HTMLElement {
  const panel = document.createElement("div");
  panel.className = "battle-command-panel";
  mountBattleCommandCss(panel, store.getCurrent().system.battleCommandCss ?? "");
  const menu = document.createElement("div");
  menu.className = "battle-command-menu battle-standard-root";
  menu.dataset.testid = "battle-command-grid";
  for (const command of commands) {
    const label = command.kind === "switch" ? command.name : battleCommandKindLabel(command, terms);
    const button = commandButton(label, commandTestId(command), PREVIEW_COMMAND_ICON[command.kind], "", () => undefined);
    button.dataset.commandId = command.id;
    button.dataset.kind = command.kind;
    menu.append(button);
  }
  panel.append(menu);
  return panel;
}

function commandTestId(command: RuntimeBattleCommand): string {
  switch (command.kind) {
    case "attack":
      return "actor-command-attack";
    case "item":
      return "actor-command-item";
    case "capture":
      return "actor-command-capture";
    case "defend":
      return "actor-command-defend";
    case "escape":
      return "actor-command-escape";
    case "skill":
      return command.skillId ? `actor-command-skill-${command.skillId}` : command.id === "cmd_skill" ? "actor-command-skill" : `actor-command-${command.id}`;
    case "switch":
      return "actor-command-switch";
    case "commonEvent":
      return `actor-command-${command.id}`;
  }
}

function enemyNameList(enemies: readonly BattleBattlerSnapshot[], snapshot?: BattleSnapshot): HTMLElement {
  const list = document.createElement("div");
  list.className = "battle-enemy-list";
  for (const enemy of enemies) {
    list.append(enemyListRow(enemy, enemies, snapshot));
  }
  return list;
}

function isSpeciesCaughtInSnapshot(snapshot: BattleSnapshot | undefined, speciesId: string | undefined): boolean {
  if (!snapshot || !speciesId) return false;
  if (snapshot.eventState.switches[`mx_caught_${speciesId}`] === true) return true;
  const instances = snapshot.eventState.monsterCollection?.instances;
  if (!instances) return false;
  return Object.values(instances).some((inst) => inst.speciesId === speciesId);
}

function syncEnemyPartyBalls(panel: HTMLElement, snapshot: BattleSnapshot | undefined): void {
  const project = store.getCurrent();
  const troop = snapshot?.troopId ? project.database.troops.find((record) => record.id === snapshot.troopId) : undefined;
  const existing = panel.querySelector<HTMLElement>(":scope > .battle-enemy-balls");
  if (!snapshot || project.system.battleUiStyle !== "pokemon" || !troop?.trainerBattle) {
    existing?.remove();
    return;
  }
  const totalSlots = Math.min(6, Math.max(snapshot.enemies.length, troop.members?.length ?? troop.enemyIds.length));
  if (totalSlots <= 0) {
    existing?.remove();
    return;
  }
  const strip = existing ?? document.createElement("div");
  if (!existing) {
    strip.className = "battle-party-balls battle-enemy-balls";
    strip.dataset.testid = "battle-enemy-balls";
    strip.setAttribute("aria-label", "상대 트레이너 파티");
    panel.append(strip);
  }
  const defeatedCount = snapshot.enemies.filter((e) => e.defeated).length;
  const activeStatused = snapshot.enemies.filter((e) => !e.defeated && e.stateIds.length > 0).length;
  const aliveCount = Math.max(0, totalSlots - defeatedCount);
  const states: string[] = [];
  for (let i = 0; i < totalSlots; i++) {
    if (i < aliveCount - activeStatused) states.push("alive");
    else if (i < aliveCount) states.push("status");
    else states.push("fainted");
  }
  const sig = states.join(",");
  if (strip.dataset.ballSig === sig) return;
  strip.dataset.ballSig = sig;
  strip.replaceChildren(
    ...states.map((state) => {
      const orb = document.createElement("span");
      orb.className = "battle-party-ball";
      orb.dataset.ballState = state;
      return orb;
    }),
  );
}

export function syncEnemyListPanel(
  panel: HTMLElement,
  enemies: readonly BattleBattlerSnapshot[],
  ledger?: BattlePresentationLedger,
  retainDepartedEnemies = false,
  snapshot?: BattleSnapshot,
): void {
  const list = panel.querySelector<HTMLElement>(".battle-enemy-list");
  if (!list) return;
  if (!retainDepartedEnemies) {
    const currentIds = new Set(enemies.map((enemy) => enemy.id));
    for (const row of list.querySelectorAll<HTMLElement>(":scope > .battle-enemy-list-row")) {
      if (!currentIds.has(row.dataset.enemyId ?? "")) row.remove();
    }
  }
  for (const enemy of enemies) {
    let row = list.querySelector<HTMLElement>(`.battle-enemy-list-row[data-enemy-id="${enemy.id}"]`);
    if (!row) {
      list.append(enemyListRow(enemy, enemies, snapshot));
      row = list.querySelector<HTMLElement>(`.battle-enemy-list-row[data-enemy-id="${enemy.id}"]`);
    }
    if (!row) continue;
    syncEnemyListName(row, enemy, enemies, snapshot);
    const vitals = ledger?.vitalsFor(enemy.id);
    const shownHp = vitals ? vitals.hp : enemy.hp;
    const shownDefeated = vitals ? vitals.defeated : enemy.defeated;
    const hp = row.querySelector<HTMLElement>(".battle-enemy-list-hp");
    const hideHp = enemyHidesHp(store.getCurrent(), enemy.recordId);
    if (hp) hp.textContent = hideHp ? "HP ???" : `HP ${shownHp}/${enemy.maxHp}`;
    const bar = row.querySelector<HTMLElement>(".battle-enemy-list-bar");
    if (bar) bar.hidden = hideHp;
    if (bar) {
      const pct = Math.max(0, Math.min(100, Math.round(shownHp / Math.max(1, enemy.maxHp) * 100)));
      const prevPct = bar.dataset.hpPrevPct !== undefined ? Number(bar.dataset.hpPrevPct) : pct;
      if (Number.isFinite(prevPct) && prevPct !== pct) {
        const deltaPct = Math.abs(prevPct - pct) / 100;
        const drainMs = Math.round(Math.max(260, Math.min(850, deltaPct * 900)));
        bar.style.setProperty("--battle-hp-drain-ms", `${drainMs}ms`);
      }
      bar.dataset.hpPrevPct = String(pct);
      bar.style.setProperty("--battle-stat", `${pct}%`);
      bar.dataset.hpState = hpBarState(pct);
    }
    row.classList.toggle("defeated", shownDefeated);
    // 에메랄드 상대 HP 상자에도 상태 배지를 단다(스프라이트 쪽 배지는 CSS 가 숨긴다).
    if (isEmeraldMonsterStyle(store.getCurrent())) syncStatusIcons(row, { ...enemy, defeated: false, stateIds: shownDefeated ? [] : enemy.stateIds, statStages: shownDefeated ? undefined : enemy.statStages });
  }
  syncEnemyPartyBalls(panel, snapshot);
}

function enemyListRow(
  enemy: BattleBattlerSnapshot,
  enemies: readonly BattleBattlerSnapshot[],
  snapshot?: BattleSnapshot,
): HTMLElement {
  const row = document.createElement("div");
  row.className = "battle-enemy-list-row";
  row.dataset.enemyId = enemy.id;
  const name = document.createElement("span");
  name.className = "battle-enemy-list-name";
  row.append(name);
  syncEnemyListName(row, enemy, enemies, snapshot);
  const hp = document.createElement("span");
  hp.className = "battle-enemy-list-hp";
  hp.dataset.testid = `battle-enemy-list-hp-${enemy.id}`;
  hp.textContent = enemyHidesHp(store.getCurrent(), enemy.recordId) ? "HP ???" : `HP ${enemy.hp}/${enemy.maxHp}`;
  // 포켓몬 스킨에선 숫자 대신 이 바만 노출된다(CSS로 전환).
  const pct = Math.max(0, Math.min(100, Math.round(enemy.hp / Math.max(1, enemy.maxHp) * 100)));
  const bar = document.createElement("span");
  bar.className = "battle-enemy-list-bar battle-stat-bar battle-stat-bar-hp";
  bar.style.setProperty("--battle-stat", `${pct}%`);
  bar.dataset.hpState = hpBarState(pct);
  row.append(hp, bar);
  const types = battleTypeBadges(enemy);
  if (types) row.append(types);
  if (enemy.defeated) row.classList.add("defeated");
  return row;
}

function syncEnemyListName(
  row: HTMLElement,
  enemy: BattleBattlerSnapshot,
  enemies: readonly BattleBattlerSnapshot[],
  snapshot?: BattleSnapshot,
): void {
  const name = row.querySelector<HTMLElement>(".battle-enemy-list-name");
  if (!name) return;
  const project = store.getCurrent();
  const troop = snapshot?.troopId ? project.database.troops.find((record) => record.id === snapshot.troopId) : undefined;
  const children: Node[] = [];
  if (project.system.monsterCollection === true && !troop?.trainerBattle && isSpeciesCaughtInSnapshot(snapshot, enemy.speciesId)) {
    const caught = document.createElement("span");
    caught.className = "battle-caught-orb";
    caught.dataset.testid = "battle-caught-orb";
    caught.title = "이미 포획한 종";
    children.push(caught);
  }
  children.push(battleNameText(disambiguatedBattlerName(enemy, enemies)));
  if (enemy.level) {
    const level = document.createElement("span");
    level.className = "battle-enemy-list-level";
    // 에메랄드 HP 상자는 「Lv9」 — 아군 상자(「레벨 14」)와 띄어쓰기까지 달라 두 상자가 다른 게임처럼 보였다.
    level.textContent = isEmeraldMonsterStyle(project) ? `Lv${enemy.level}`
      : project.system.battleUiStyle === "pokemon" ? `레벨${enemy.level}` : `Lv.${enemy.level}`;
    children.push(level);
  }
  name.replaceChildren(...children);
}

// 동명 구분은 필드 이름표도 써야 해서 battleFieldDom(하위 계층)으로 내렸다.
// 여기서 다시 내보내 기존 소비자(battleDirectorDom·battleSequencer)의 경로를 유지한다.
export { disambiguatedBattlerName };

const BASIC_ATTACK_SKILL_ID = "skill_attack";

function listedSkillIds(actor: BattleBattlerSnapshot | undefined, command?: RuntimeBattleCommand, _snapshot?: BattleSnapshot): SkillId[] {
  if (!actor) return command?.skillId ? [command.skillId] : [];
  if (command?.skillId) return [command.skillId];
  const project = store.getCurrent();
  // 장비가 준 스킬은 배우지 않아도 목록에 뜬다(EquipmentRecord.grantsSkillIds).
  // 연계기는 「연계」 명령이 따로 연다(listedComboSkillIds) — 기술 목록에는 넣지 않는다.
  const owned = battlerSkillIdsWithGrants(actor);
  return owned.filter((id) => {
    const skill = project.database.skills.find((record) => record.id === id);
    // 기본 공격 기술(skill_attack, 이름 「공격」)은 「공격」 명령 그 자체다 — RPG 메이커처럼 기술 목록에 다시 싣지 않는다.
    // 실은 채로 두면 기술이 그것뿐인 배우의 「스킬」이 공격 한 줄짜리 목록을 열었다(2026-10-29 잊힌 지하묘지·마왕의 동굴 실측).
    // 몬스터 파티(포켓몬 「싸운다」 기술 4칸)는 기술이 곧 공격 수단이라 그대로 둔다.
    if (id === BASIC_ATTACK_SKILL_ID && !actor.monsterInstanceId) return false;
    if (!skill) return true;
    if (comboActorIdsOf(skill)) return false;
    if (command?.skillSubsetName) return skill.type === skillTypeForSubsetName(command.skillSubsetName);
    return true;
  });
}

/** 이 배우가 지금 고를 수 있는 연계기 — 배운 연계기 + 연계 멤버라서 열린 것. 동료가 전부 참전 중인 것만. */
export function listedComboSkillIds(actor: BattleBattlerSnapshot | undefined, snapshot: BattleSnapshot): SkillId[] {
  if (!actor || actor.monsterInstanceId) return [];
  const project = listingProject();
  const owned = battlerSkillIdsWithGrants(actor);
  const partyIds = snapshot.actors.map((entry) => entry.recordId);
  const ownedCombos = owned.filter((id) => {
    const combo = comboActorIdsOf(project.database.skills.find((record) => record.id === id));
    return combo !== undefined && combo.every((member) => partyIds.includes(member));
  });
  return [...ownedCombos, ...comboSkillIdsFor(project, actor.recordId, partyIds, owned, comboParticipantsFromSnapshot(snapshot))];
}

function canHoldForCombo(
  snapshot: BattleSnapshot,
  options: BattleCommandPanelOptions,
  actor: BattleBattlerSnapshot | undefined,
  combos: readonly SkillId[],
): boolean {
  if (!actor || snapshot.battleFlow !== "gauge" || !options.holdForCombo) return false;
  const held = new Set(snapshot.heldActorIds ?? []);
  const hasUnreadyAlly = snapshot.actors.some(
    (entry) => entry.recordId !== actor.recordId && entry.hp > 0 && !held.has(entry.recordId) && entry.gauge < 100,
  );
  if (!hasUnreadyAlly) return false;
  return combos.some((skillId) => actorSkillFailure(snapshot, actor, skillId) === "comboPartnerNotReady");
}

/** 루트 메뉴의 「연계」 명령. 연계기가 하나도 없으면 null(명령을 아예 안 보인다). */
function comboCommandButton(
  snapshot: BattleSnapshot,
  options: BattleCommandPanelOptions,
  actor: BattleBattlerSnapshot | undefined,
  targetMode: boolean,
): HTMLButtonElement | null {
  if (!actor) return null;
  const project = listingProject();
  if (project.system.battleUiStyle === "pokemon") return null;
  const combos = listedComboSkillIds(actor, snapshot);
  if (combos.length === 0) return null;
  const ready = combos.filter((skillId) => !actorSkillFailure(snapshot, actor, skillId));
  const firstFailure = ready.length === 0 ? actorSkillFailure(snapshot, actor, combos[0]!) : undefined;
  const reason = firstFailure
    ? battleSkillUseFailureLabel(firstFailure, project.database.skills.find((record) => record.id === combos[0]), actor, project)
    : undefined;
  // 동료가 아직 준비 전이면(게이지 흐름) 「연계」가 곧 「동료 기다리기」다 — 차례를 미루고 게이지를 채운 채 기다린다.
  const canHold = ready.length === 0 && canHoldForCombo(snapshot, options, actor, combos);
  const detail = ready.length > 0 ? `${ready.length}개` : canHold ? "동료 기다리기" : "준비 중";
  const button = commandButton("연계", "actor-command-combo", "combo", detail, () => {
    if (targetMode) return;
    if (ready.length === 0) {
      if (canHold) options.holdForCombo?.();
      return;
    }
    options.setSubmenu({ kind: "combo" });
    options.render();
  }, targetMode || (ready.length === 0 && !canHold), canHold ? undefined : reason, canHold ? "차례를 미루고 동료의 차례를 기다린다 — 그때 둘 다 준비되어 연계기를 고를 수 있다." : undefined);
  button.dataset.comboReady = ready.length > 0 ? "true" : "false";
  if (canHold) button.dataset.comboHold = "true";
  else if (!ready.some(skillId => !skillChoiceDisabledReason(snapshot, actor, skillId,
    project.database.skills.find(skill => skill.id === skillId)))) button.dataset.noUsableSkill = "true";
  return button;
}

function comboSubmenu(snapshot: BattleSnapshot, options: BattleCommandPanelOptions, terms: ResolvedTerms): HTMLElement[] {
  const header = document.createElement("div");
  header.className = "battle-submenu-header";
  header.textContent = "연계";
  const nodes: HTMLElement[] = [header];
  const actor = activeActor(snapshot);
  const project = listingProject();
  const combos = listedComboSkillIds(actor, snapshot);
  for (const skillId of combos) {
    const skill = project.database.skills.find((record) => record.id === skillId);
    const reason = skillChoiceDisabledReason(snapshot, actor, skillId, skill);
    const partners = skill && actor ? comboPartnerNames(snapshot, skill, actor.recordId) : "";
    const detail = [skill && actor ? skillMpDetail(project, skill, terms, actor) : "", partners ? `+ ${partners}` : ""].filter(Boolean).join(" · ");
    const hint = skill && actor ? skillDetailFor(project, skill, terms, actor) : reason ?? terms.skill;
    const button = commandButton(skill?.name ?? skillId, `actor-skill-${skillId}`, "combo", detail, () => {
      options.beginTargetCommand({ kind: "skill", skillId });
    }, Boolean(reason), reason, hint);
    button.dataset.skillHelpId = skillId;
    button.dataset.combo = "true";
    appendSkillTypeBadge(button, project, skill?.elementId);
    nodes.push(button);
  }
  // 2인 연계가 이미 열려 있어도 3·4인 연계기(또는 다른 동료)를 기다릴 수 있게 하위 메뉴에서도 대기 버튼 제공.
  if (canHoldForCombo(snapshot, options, actor, combos)) {
    const holdBtn = commandButton("동료 기다리기", "actor-combo-hold", "combo", "대기", () => {
      options.holdForCombo?.();
    }, false, undefined, "차례를 미루고 다른 동료가 준비될 때까지 기다린다.");
    holdBtn.dataset.comboHold = "true";
    nodes.push(holdBtn);
  }
  return nodes;
}

// 자료집의 스킬 종류는 「일반」「스위치」처럼 한국어로 보이지만 저장값은 normal · switch 다.
// 스킬 그룹 칸에 화면 단어를 적어도 같은 종류로 읽는다.
const SKILL_SUBSET_ALIASES: Readonly<Record<string, string>> = {
  "일반": "normal",
  "일반 스킬": "normal",
  "스위치": "switch",
  "순간 이동": "teleport",
  "순간이동": "teleport",
  "장소 이동": "teleport",
  "도주": "escape",
  "탈출": "escape",
};

function skillTypeForSubsetName(name: string): string {
  const trimmed = name.trim();
  return SKILL_SUBSET_ALIASES[trimmed] ?? trimmed;
}

// 전투 아이템 목록은 전투 런타임의 이벤트 상태(현재 플레이 세션에서 시드됨)를 기준으로 한다.
// project.session은 에디터 시작 상태라 플레이 중 획득/소모가 반영되지 않는다.
function battleItems(snapshot: BattleSnapshot): { itemId: ItemId; name: string; count: number }[] {
  const project = store.getCurrent();
  const inventory = snapshot.eventState.inventory;
  const user = activeActor(snapshot);
  return project.database.items
    .filter((item) => (inventory[item.id] ?? 0) > 0 && isBattleUsableItem(item)
      && (!user || isBattleItemUserEligible(project, item, user)))
    .map((item) => ({ itemId: item.id, name: item.name, count: inventory[item.id] ?? 0 }));
}

function isBattleUsableItem(item: {
  readonly occasion: string;
  readonly occasionBattle: boolean;
  readonly captureProfile?: unknown;
  readonly skillId?: string;
  readonly activateSkillId?: string;
  readonly type: string;
  readonly hpRecovery: { flat: number; percentMax: number };
  readonly mpRecovery: { flat: number; percentMax: number };
  readonly ppRecovery?: { flat: number; percentMax: number };
  readonly healStateIds: readonly string[];
  readonly stateEffects: readonly unknown[];
}): boolean {
  if (isCaptureTool(item)) return false;
  if (item.occasion === "never" || item.occasion === "field") return false;
  if (item.occasionBattle === false && item.occasion !== "battle" && item.occasion !== "always") return false;
  if (item.type === "book") return false;
  return Boolean(
    item.skillId ||
      item.activateSkillId ||
      item.hpRecovery.flat > 0 ||
      item.hpRecovery.percentMax > 0 ||
      item.mpRecovery.flat > 0 ||
      item.mpRecovery.percentMax > 0 ||
      (item.ppRecovery?.flat ?? 0) > 0 ||
      (item.ppRecovery?.percentMax ?? 0) > 0 ||
      item.healStateIds.length > 0 ||
      item.stateEffects.length > 0
  );
}

interface CaptureItemSummary {
  readonly itemId: ItemId;
  readonly name: string;
  readonly count: number;
  readonly multiplier: number;
  readonly condition?: string;
  readonly activeBonusTag?: string;
  readonly oddsTier?: "low" | "mid" | "high" | "best";
  readonly oddsLabel?: string;
}

function activeBallConditionTag(
  name: string,
  condition: NonNullable<Project["database"]["items"][number]["captureProfile"]>["condition"],
  mult: number,
): string | undefined {
  if (!condition || mult <= 1) return undefined;
  switch (condition.kind) {
    case "firstTurn": return `${name} 첫턴 ×${mult}!`;
    case "type": return `${name} ×${mult} 활성!`;
    case "repeat": return `${name} ×${mult} 활성!`;
    case "turns": return `${name} ×${mult} 활성!`;
  }
}

function captureOddsForItem(
  project: Project,
  snapshot: BattleSnapshot,
  item: Project["database"]["items"][number],
): { readonly oddsTier?: "low" | "mid" | "high" | "best"; readonly oddsLabel?: string; readonly activeBonusTag?: string } {
  const target = snapshot.enemies.find((e) => !e.defeated && e.hp > 0);
  if (!target || !item.captureProfile) return {};
  const enemyRecord = project.database.enemies.find((e) => e.id === target.recordId);
  const species = monsterSpeciesForEnemy(project, enemyRecord);
  if (!species) return {};
  const speciesCaught = isSpeciesCaughtInSnapshot(snapshot, species.id);
  const condMult = captureConditionMultiplier(item.captureProfile.condition, {
    turn: snapshot.turn,
    targetTypes: battlerTypes(project, target),
    speciesCaught,
  });
  const activeBonusTag = activeBallConditionTag(item.name, item.captureProfile.condition, condMult);
  let rate: number;
  if (project.system.battleModel === "gen1") {
    rate = gen1CaptureProbability({
      ballClass: item.captureProfile.ballClass ?? "poke",
      maxHp: target.maxHp,
      currentHp: target.hp,
      catchRate: Math.min(255, Math.round(species.captureRate * 255 * condMult)),
      majorStatus: readGen1MajorStatus(target.stateIds, target.stateTurns ?? {}, project.database.states)?.kind,
    }).value;
  } else {
    rate = captureSuccessRate(species.captureRate, target.hp, target.maxHp, captureItemMultiplier(item) * condMult, {
      model: "rm2k3",
      statusMultiplier: captureStatusMultiplier(target.stateIds),
    });
  }
  const oddsTier: "low" | "mid" | "high" | "best" = rate >= 0.78 ? "best" : rate >= 0.5 ? "high" : rate >= 0.25 ? "mid" : "low";
  const oddsLabel = oddsTier === "best" ? "최적" : oddsTier === "high" ? "높음" : oddsTier === "mid" ? "보통" : "낮음";
  return { oddsTier, oddsLabel, ...(activeBonusTag ? { activeBonusTag } : {}) };
}

function captureItems(snapshot: BattleSnapshot): CaptureItemSummary[] {
  const project = store.getCurrent();
  const troop = project.database.troops.find((entry) => entry.id === snapshot.troopId);
  if (troop?.trainerBattle === true || troop?.uncapturable === true) return [];
  const inventory = snapshot.eventState.inventory;
  return project.database.items
    .filter((item) => isCaptureTool(item) && (inventory[item.id] ?? 0) > 0)
    .map((item) => {
      const odds = captureOddsForItem(project, snapshot, item);
      return {
        itemId: item.id,
        name: item.name,
        count: inventory[item.id] ?? 0,
        multiplier: item.captureProfile?.multiplier ?? 1,
        ...(item.captureProfile?.condition ? { condition: captureConditionLabel(item.captureProfile.condition, (id) => project.database.elements?.find((element) => element.id === id)?.name ?? id) } : {}),
        ...odds,
      };
    });
}

function skillSubmenu(snapshot: BattleSnapshot, options: BattleCommandPanelOptions, terms: ResolvedTerms): HTMLElement[] {
  const header = document.createElement("div");
  header.className = "battle-submenu-header";
  // 메인 커맨드 버튼과 같은 용어 해석을 쓴다 — 버튼은 "스킬"인데 헤더만 "기술"로
  // 갈리던 명칭 불일치(적대 리뷰 §기타)의 수정 지점. 커스텀 서브셋 커맨드만 고유 이름 유지.
  const submenuCommand = options.submenu?.kind === "skill" ? options.submenu.command : undefined;
  const normalizedName = submenuCommand?.name.trim().toLowerCase();
  const isGenericSkillCommand = submenuCommand
    && (submenuCommand.id === "cmd_skill" || normalizedName === "skill" || normalizedName === "스킬" || normalizedName === "기술");
  header.textContent = submenuCommand && !isGenericSkillCommand ? submenuCommand.name : terms.skill;
  const nodes: HTMLElement[] = [header];
  const actor = activeActor(snapshot);
  const project = store.getCurrent();
  for (const skillId of listedSkillIds(actor, submenuCommand, snapshot)) {
    const skill = project.database.skills.find((record) => record.id === skillId);
    const reason = skillChoiceDisabledReason(snapshot, actor, skillId, skill);
    const partners = skill && actor ? comboPartnerNames(snapshot, skill, actor.recordId) : "";
    const detail = [skill && actor ? skillMpDetail(project, skill, terms, actor) : "", partners ? `${withJosa(partners, "와/과")} 연계` : ""].filter(Boolean).join(" · ");
    const hint = skill && actor ? skillDetailFor(project, skill, terms, actor) : reason ?? terms.skill;
    const button = commandButton(skill?.name ?? skillId, `actor-skill-${skillId}`, "fire", detail, () => {
      options.beginTargetCommand({ kind: "skill", skillId });
    }, Boolean(reason), reason, hint);
    button.dataset.skillHelpId = skillId;
    setCommandIconImage(button, skill?.iconResourceId);
    appendSkillTypeBadge(button, project, skill?.elementId);
    nodes.push(button);
  }
  return nodes;
}

function moveCategoryMeta(skill: SkillRecord): { readonly kind: "physical" | "special" | "status"; readonly glyph: string; readonly label: string } {
  if (skill.effect?.kind !== "damage") return { kind: "status", glyph: "◈", label: "변화" };
  if (skill.effect.statistic === "mind") return { kind: "special", glyph: "✦", label: "특수" };
  return { kind: "physical", glyph: "⚔", label: "물리" };
}

function exactEffectivenessBadge(mult: number): { readonly code: string; readonly text: string } {
  if (mult <= 0) return { code: "immune", text: "0× 무효" };
  if (mult >= 4) return { code: "super4", text: "4× 초효과" };
  if (mult >= 2) return { code: "super", text: "2× 효과 굉장" };
  if (mult <= 0.25) return { code: "resist4", text: "0.25× 극반감" };
  if (mult < 1) return { code: "resist", text: "0.5× 반감" };
  return { code: "neutral", text: "1× 보통" };
}

function moveInfoBox(
  slot: string,
  project: ReturnType<typeof store.getCurrent>,
  skill: SkillRecord | undefined,
  pp: number | undefined,
  maxPp: number | undefined,
  reason: string | undefined,
  foe: BattleBattlerSnapshot | undefined,
  actor: BattleBattlerSnapshot | undefined,
): HTMLElement {
  const box = document.createElement("div");
  box.className = "battle-move-info";
  box.dataset.moveSlot = slot;
  box.dataset.testid = `battle-move-info-${slot}`;
  const ppNode = document.createElement("span");
  ppNode.className = "battle-move-pp";
  ppNode.dataset.ppState = pp === undefined || maxPp === undefined ? "none" : pp === 0 ? "empty" : pp * 4 <= maxPp ? "low" : "ok";
  ppNode.textContent = pp === undefined || maxPp === undefined ? "PP --" : `PP ${pp}/${maxPp}`;
  box.append(ppNode);

  const metaRow = document.createElement("span");
  metaRow.className = "battle-move-meta";
  const elementId = skill?.elementId;
  if (elementId) {
    const label = (project.database.elements ?? []).find((record) => record.id === elementId)?.name ?? elementId;
    const type = document.createElement("span");
    type.className = "battle-move-type";
    type.dataset.skillType = elementId;
    type.textContent = label;
    metaRow.append(type);
  }
  if (skill) {
    const cat = moveCategoryMeta(skill);
    const catNode = document.createElement("span");
    catNode.className = "battle-move-category";
    catNode.dataset.category = cat.kind;
    catNode.textContent = `${cat.glyph} ${cat.label}`;
    metaRow.append(catNode);
    // Golden STAB ×1.5 badge when damaging move matches user's type
    if (skill.effect?.kind === "damage" && elementId && actor && battlerTypes(project, actor).includes(elementId)) {
      const stab = document.createElement("span");
      stab.className = "battle-move-stab";
      stab.dataset.testid = `battle-move-stab-${slot}`;
      stab.textContent = "STAB ×1.5";
      metaRow.append(stab);
    }
  }
  if (metaRow.childElementCount > 0) box.append(metaRow);

  if (skill) {
    const statsParts: string[] = [];
    if (skill.effect?.kind === "damage" && skill.power > 0) statsParts.push(`위력 ${skill.power}`);
    const acc = skill.hitRate ?? 100;
    statsParts.push(`명중 ${acc >= 100 ? "100" : String(Math.round(acc))}`);
    const statsNode = document.createElement("span");
    statsNode.className = "battle-move-stats";
    statsNode.textContent = statsParts.join(" · ");
    box.append(statsNode);
  }

  if (!reason && skill) {
    const eff = document.createElement("span");
    eff.className = "battle-move-eff";
    const showEff = !effectivenessFeedbackHidden(project.system.battleStaging)
      && resolveBattleStaging(project.system.battleStaging).revealWeakness !== "never";
    if (skill.effect?.kind !== "damage") {
      eff.dataset.eff = "status";
      eff.textContent = "변화";
      box.append(eff);
    } else if (showEff && foe && elementId) {
      const mult = typeChartMultiplierForTypes(project, elementId, [], battlerTypes(project, foe));
      const exact = exactEffectivenessBadge(mult);
      eff.dataset.eff = exact.code;
      eff.dataset.effMultiplier = String(mult);
      eff.textContent = exact.text;
      box.append(eff);
    }
  }
  if (reason) {
    const why = document.createElement("span");
    why.className = "battle-move-reason";
    why.textContent = reason;
    box.append(why);
  }
  return box;
}

function pokemonFightSubmenu(snapshot: BattleSnapshot, options: BattleCommandPanelOptions): HTMLElement[] {
  const header = document.createElement("div");
  header.className = "battle-submenu-header";
  header.textContent = "싸운다";
  const nodes: HTMLElement[] = [header];
  const actor = activeActor(snapshot);
  const project = store.getCurrent();
  const moves = listedSkillIds(actor).slice(0, 4);
  const hasUsableMove = actor !== undefined
    && moves.some((skillId) => battleSkillUseFailure(project, actor, skillId) === undefined);
  if (!hasUsableMove) {
    nodes.push(commandButton("발버둥", "actor-command-struggle", "fire", "횟수 --", () => {
      options.beginTargetCommand({ kind: "attack" });
    }));
    return nodes;
  }
  const infoNodes: HTMLElement[] = [];
  for (const skillId of moves) {
    const skill = project.database.skills.find((record) => record.id === skillId);
    const useFailure = actor ? battleSkillUseFailure(project, actor, skillId) : "notLearned";
    const pp = skill?.maxPp === undefined
      ? undefined
      : Math.max(0, Math.min(skill.maxPp, Math.trunc(actor?.skillPp?.[skillId] ?? skill.maxPp)));
    const ppFailure = pp === 0 ? "남은 횟수가 없습니다." : undefined;
    const reason = ppFailure ?? (useFailure && actor
      ? battleSkillUseFailureLabel(useFailure, skill, actor)
      : useFailure ? "사용자가 없습니다." : undefined);
    const detail = skill?.maxPp === undefined ? "" : `횟수 ${pp}/${skill.maxPp}`;
    const button = commandButton(skill?.name ?? skillId, `actor-skill-${skillId}`, "fire", detail, () => {
      options.beginTargetCommand({ kind: "skill", skillId });
    }, Boolean(reason), reason);
    appendSkillTypeBadge(button, project, skill?.elementId);
    // 지금 앞의 적에게 줄 평균 기대 피해(상성·자속 포함) — 화면엔 안 보이고 런타임 QA 의 「가장 좋은 기술」 고르기가 읽는다(sim 과 같은 계산).
    const foe = snapshot.enemies.find((enemy) => enemy.hp > 0);
    if (skill && actor && foe && !reason) {
      try { button.dataset.expectedDamage = String(Math.round(predictSkillDamageFor(project, actor, skill, foe).amount)); } catch { /* 예측 불가 기술은 비워 둔다 */ }
    }
    const slot = String(infoNodes.length + 1);
    button.dataset.moveSlot = slot;
    nodes.push(button);
    // PP 0 은 우측 상자의 붉은 「PP 0/N」 이 이미 말한다 — 같은 뜻의 긴 문장을 또 쓰면 「뒤로」 와 겹쳤다(2026-10-21 PP-empty overlap). 버튼의 reason(title/aria)은 그대로.
    infoNodes.push(moveInfoBox(slot, project, skill, pp, skill?.maxPp, ppFailure ? undefined : reason, foe, actor));
  }
  // GBA 4칸 기술 상자에서 빈 칸은 「-」로 채워 좌우 대칭을 지킨다(커서 탐색 대상에서 제외).
  for (let emptySlot = moves.length; emptySlot < 4; emptySlot += 1) {
    const empty = document.createElement("div");
    empty.className = "battle-move-empty";
    empty.setAttribute("aria-hidden", "true");
    empty.textContent = "-";
    nodes.push(empty);
  }
  // 3세대 화면의 우측 정보 상자: 커서가 선 기술의 PP·타입. 커서 연동은 CSS(형제 선택자)가 한다.
  nodes.push(...infoNodes);
  return nodes;
}

/** 기술 타입(속성) 배지. elementId 가 없는 기술에는 아무것도 붙이지 않는다 — 무속성
 *  기술까지 "타입" 을 지어내면 상성 표시가 거짓이 된다. 표시 이름은 elements 레코드에서
 *  읽고(데모는 한글 타입명을 저작한다), 레코드가 없으면 id 를 그대로 보여준다. */
export function skillElementBadgeLabel(project: ReturnType<typeof store.getCurrent>, elementId: string): string {
  return elementDisplayName(project, elementId);
}

function appendSkillTypeBadge(
  button: HTMLButtonElement,
  project: ReturnType<typeof store.getCurrent>,
  elementId: string | undefined,
): void {
  if (!elementId) return;
  const label = skillElementBadgeLabel(project, elementId);
  const badge = document.createElement("em");
  badge.className = "battle-command-tag";
  badge.dataset.skillType = elementId;
  badge.textContent = label;
  // 제목(strong) 다음, 상세(small) 앞. 상세 문장 안에 섞으면 배지로 읽히지 않는다.
  button.querySelector(".battle-command-text")?.querySelector("strong")?.after(badge);
}

/** 전투 메뉴의 기술 사용 가능 판정 — 연계기는 런타임과 같은 동료 준비 규칙을 쓴다. */
function actorSkillFailure(snapshot: BattleSnapshot, actor: BattleBattlerSnapshot, skillId: SkillId) {
  return battleActorSkillFailure(listingProject(), actor, skillId, comboParticipantsFromSnapshot(snapshot), snapshot.partyGauge);
}

function skillChoiceDisabledReason(
  snapshot: BattleSnapshot, actor: BattleBattlerSnapshot | undefined, skillId: SkillId, skill: SkillRecord | undefined,
): string | undefined {
  if (!actor) return "사용자가 없습니다.";
  const project = listingProject();
  const failure = actorSkillFailure(snapshot, actor, skillId);
  if (failure) return battleSkillUseFailureLabel(failure, skill, actor, project);
  // 모든 대상에 이미 적용된 보조 기술은 차례만 소비하므로 메뉴에서 사유를 표시한다.
  const appliedStateId = skill && skillAlreadyAppliedStateId(skill, actor, snapshot.actors, snapshot.enemies);
  return appliedStateId ? alreadyAppliedLabel(project, appliedStateId) : undefined;
}

/** 연계기면 시전자를 됼 동료 이름(·로 잇는다), 아니면 빈 문자열. */
function comboPartnerNames(snapshot: BattleSnapshot, skill: { comboActorIds?: readonly string[] }, actorRecordId: string): string {
  const combo = comboActorIdsOf(skill as Parameters<typeof comboActorIdsOf>[0]);
  if (!combo) return "";
  const project = listingProject();
  return combo
    .filter((id) => id !== actorRecordId)
    .map((id) => snapshot.actors.find((entry) => entry.recordId === id)?.name ?? project.database.actors.find((entry) => entry.id === id)?.name ?? id)
    .join("·");
}

function skillMpDetail(
  project: ReturnType<typeof store.getCurrent>,
  skill: { id: SkillId },
  terms: ResolvedTerms,
  actor: BattleBattlerSnapshot,
): string {
  const fullSkill = project.database.skills.find((record) => record.id === skill.id);
  if (!fullSkill) return "";
  return skillCostText(project, fullSkill, terms, actor);
}

function skillDetailFor(
  project: ReturnType<typeof store.getCurrent>,
  skill: { id: SkillId; power: number; scope: "self" | "ally" | "allAllies" | "enemy" | "allEnemies"; effect: { kind: string }; stateEffects?: readonly { stateId: string; operation: string }[] },
  terms: ResolvedTerms,
  actor: BattleBattlerSnapshot,
): string {
  const fullSkill = project.database.skills.find((record) => record.id === skill.id);
  if (!fullSkill) return terms.skill;
  const mp = skillCostText(project, fullSkill, terms, actor);
  const scope = scopeLabel(fullSkill.scope);
  const states = (fullSkill.stateEffects ?? []).map((effect) => {
    const name = project.database.states.find((state) => state.id === effect.stateId)?.name ?? effect.stateId;
    return `${name} ${effect.operation === "remove" ? "해제" : "부여"}`;
  }).concat((fullSkill.statStageEffects ?? []).map(statStageEffectText)).join(", ");
  const effect = fullSkill.effect.kind === "healing"
    ? `${terms.hp} ${fullSkill.power} 회복`
    : fullSkill.effect.kind === "support" || fullSkill.effect.kind === "switch"
      ? "보조"
      : fullSkill.power > 0 ? `위력 ${fullSkill.power}` : "공격";
  return [mp, scope, effect, states].filter(Boolean).join(" · ");
}

/** MP(장비 절반 반영) + 기력 소모. 기력은 켠 프로젝트에서 소모가 있을 때만 붙인다. */
function skillCostText(
  project: ReturnType<typeof store.getCurrent>,
  skill: Parameters<typeof battleSkillMpCostFor>[0] & Parameters<typeof battleSkillResource2Cost>[1],
  terms: ResolvedTerms,
  actor: BattleBattlerSnapshot,
): string {
  const mp = `${terms.mp} ${battleSkillMpCostFor(skill, actor)}`;
  const resource2 = battleSkillResource2Cost(project, skill);
  return resource2 > 0 ? `${mp} · ${resource2Config(project)?.label || "기력"} ${resource2}` : mp;
}

function scopeLabel(scope: "self" | "ally" | "allAllies" | "enemy" | "allEnemies"): string {
  switch (scope) {
    case "self": return "자신";
    case "ally": return "아군 1명";
    case "allAllies": return "아군 전체";
    case "enemy": return "적 1명";
    case "allEnemies": return "적 전체";
  }
}

function buildCaptureBallButton(
  item: CaptureItemSummary,
  options: BattleCommandPanelOptions,
  terms: ResolvedTerms,
): HTMLButtonElement {
  const detailParts: string[] = [];
  if (item.oddsLabel) detailParts.push(`포획 ${item.oddsLabel}`);
  if (item.activeBonusTag) detailParts.push(item.activeBonusTag);
  else if (item.condition) detailParts.push(item.condition);
  else if (item.multiplier !== 1) detailParts.push(`×${item.multiplier}`);
  const detail = detailParts.join(" · ") || terms.capture;
  const button = commandButton(`${item.name} x${item.count}`, `actor-capture-${item.itemId}`, "target", detail, () => {
    options.beginTargetCommand({ kind: "capture", captureItemId: item.itemId });
  });
  if (item.oddsTier && item.oddsLabel) {
    const oddsBadge = document.createElement("em");
    oddsBadge.className = "battle-ball-odds";
    oddsBadge.dataset.oddsTier = item.oddsTier;
    oddsBadge.textContent = item.oddsLabel;
    button.querySelector(".battle-command-text")?.querySelector("strong")?.after(oddsBadge);
  }
  if (item.activeBonusTag) {
    const bonusBadge = document.createElement("em");
    bonusBadge.className = "battle-ball-bonus";
    bonusBadge.textContent = item.activeBonusTag;
    button.querySelector(".battle-command-text")?.append(bonusBadge);
  }
  return button;
}

function itemSubmenu(snapshot: BattleSnapshot, options: BattleCommandPanelOptions, terms: ResolvedTerms): HTMLElement[] {
  const header = document.createElement("div");
  header.className = "battle-submenu-header";
  header.textContent = terms.item;
  const nodes: HTMLElement[] = [header];
  const project = store.getCurrent();
  for (const item of battleItems(snapshot)) {
    const record = project.database.items.find((entry) => entry.id === item.itemId);
    const scope = record ? targetScopeForCommand(project, { kind: "item", itemId: record.id }) : "self";
    const states = record?.stateEffects.map((effect) => project.database.states.find((state) => state.id === effect.stateId)?.name ?? effect.stateId).join(", ");
    const hint = [scopeLabel(scope), states].filter(Boolean).join(" · ");
    // 수량은 이름과 분리된 **축소되지 않는** 슬롯으로 보낸다. 예전에는 한 라벨 문자열
    // "이름 xN" 을 모두 strong 에 넣어고, strong 에는 nowrap+ellipsis 가 걸려 있어 긴 이름이
    // 수량까지 지웠다(2026-09-16 실측: clientWidth 144 vs scrollWidth 235, x5 미표시).
    // 수량은 aria-label(hint)에도 남겨 보조기술이 읽는다.
    const countLabel = `x${item.count}`;
    const hintText = [countLabel, hint].filter(Boolean).join(" · ");
    const button = commandButton(item.name, `actor-item-${item.itemId}`, "bag", countLabel, () => {
      options.beginTargetCommand({ kind: "item", itemId: item.itemId });
    }, false, undefined, hintText || `${terms.item} 사용`);
    setCommandIconImage(button, record?.iconResourceId ?? record?.imageResourceId);
    nodes.push(button);
  }
  if (isPokemonMonsterActor(project, activeActor(snapshot))) {
    for (const item of captureItems(snapshot)) {
      nodes.push(buildCaptureBallButton(item, options, terms));
    }
  }
  return nodes;
}

function captureSubmenu(snapshot: BattleSnapshot, options: BattleCommandPanelOptions, terms: ResolvedTerms): HTMLElement[] {
  const header = document.createElement("div");
  header.className = "battle-submenu-header";
  header.textContent = terms.capture;
  const nodes: HTMLElement[] = [header];
  for (const item of captureItems(snapshot)) {
    nodes.push(buildCaptureBallButton(item, options, terms));
  }
  return nodes;
}

function switchSubmenu(snapshot: BattleSnapshot, options: BattleCommandPanelOptions, terms: ResolvedTerms): HTMLElement[] {
  const project = store.getCurrent();
  const header = document.createElement("div");
  header.className = "battle-submenu-header";
  header.textContent = snapshot.forcedSwitchActorId
    ? (project.system.battleUiStyle === "pokemon" ? "다음은 누구를 내보낼까?" : "교체 필요") : "교체";
  const nodes: HTMLElement[] = [header];
  const foe = snapshot.enemies.find((enemy) => !enemy.defeated && enemy.hp > 0);
  const showMatchup = !effectivenessFeedbackHidden(project.system.battleStaging)
    && resolveBattleStaging(project.system.battleStaging).revealWeakness !== "never";
  for (const actor of switchCandidates(snapshot)) {
    const button = commandButton(actor.name, `actor-switch-${actor.recordId}`, "switch", `${project.system.battleUiStyle === "pokemon" ? "체력" : terms.hp} ${actor.hp}/${actor.maxHp}`, () => {
      options.runActorCommand({ kind: "switch", targetActorId: actor.recordId });
    });
    if (showMatchup && foe) {
      const matchup = evaluateMatchupBadge(project, actor, foe);
      if (matchup !== "neutral") {
        const badge = document.createElement("em");
        badge.className = "battle-switch-matchup";
        badge.dataset.matchup = matchup;
        badge.textContent = matchup === "advantage" ? "유리 ▲" : "불리 ▼";
        button.querySelector(".battle-command-text")?.querySelector("strong")?.after(badge);
      }
    }
    nodes.push(button);
  }
  return nodes;
}

function switchCandidates(snapshot: BattleSnapshot): BattleBattlerSnapshot[] {
  const candidateIds = new Set(snapshot.switchCandidateActorIds);
  return snapshot.reserveActors.filter((actor) => candidateIds.has(actor.recordId) && !actor.defeated);
}

function submenuBackButton(options: BattleCommandPanelOptions, terms: ResolvedTerms): HTMLElement {
  return commandButton(terms.back, "actor-command-back", "back", "", () => {
    options.setSubmenu(null);
    options.render();
  });
}

function targetSelectionMenu(snapshot: BattleSnapshot, options: BattleCommandPanelOptions, terms: ResolvedTerms): HTMLElement {
  const menu = document.createElement("div");
  menu.className = "battle-command-menu battle-target-menu";
  const header = document.createElement("div");
  header.className = "battle-submenu-header";
  header.textContent = terms.target;
  menu.append(header);
  const targetIds = snapshot.targetSelection?.targetIds ?? [];
  for (const targetId of targetIds) {
    const target = snapshot.targetSelection?.side === "actor"
      ? snapshot.actors.find((entry) => entry.id === targetId || entry.recordId === targetId)
      : snapshot.enemies.find((entry) => entry.id === targetId);
    if (!target) continue;
    const peers = snapshot.targetSelection?.side === "actor" ? snapshot.actors : snapshot.enemies;
    const fullName = disambiguatedBattlerName(target, peers);
    const button = commandButton(fullName, `battle-target-${target.id}`, "target", snapshot.targetSelection?.side !== "actor" && enemyHidesHp(store.getCurrent(), target.recordId) ? `${terms.hp} ???` : `${terms.hp} ${target.hp}/${target.maxHp}`, () => {
      options.confirmTargetSelection(target.id);
    });
    // 순번은 별도 노드로 — 이름이 생략부호로 잘릴 때 식별 정보(1/2)가 마지막에 남아야 한다.
    // 긴 저작 이름(14자)이면 두 행이 똑같이 「심연에서기어나온…」 이 됐다(2026-09-14 실측).
    if (fullName !== target.name && fullName.startsWith(target.name)) {
      const title = button.querySelector<HTMLElement>(".battle-command-text strong");
      if (title) {
        title.textContent = target.name;
        const ordinal = document.createElement("b");
        ordinal.className = "battle-target-ordinal";
        ordinal.textContent = fullName.slice(target.name.length).trim();
        title.after(ordinal);
      }
    }
    // 고른 보조 기술이 이 대상에게 이미 다 걸려 있으면 미리 말한다(고를 수는 있다 — 막는 것은 기술 목록에서 전원일 때만).
    const pendingCommand = snapshot.targetSelection?.command;
    const pendingSkill = pendingCommand?.kind === "skill"
      ? store.getCurrent().database.skills.find((record) => record.id === pendingCommand.skillId)
      : undefined;
    if (pendingSkill && snapshot.targetSelection?.side === "actor" && skillAddsNothingTo(pendingSkill, target)) {
      const stateId = pendingSkill.stateEffects?.[0]?.stateId;
      const note = document.createElement("small");
      note.className = "battle-command-reason";
      note.dataset.testid = `battle-target-${target.id}-already`;
      note.textContent = stateId ? alreadyAppliedLabel(store.getCurrent(), stateId) : "이미 적용됨";
      button.querySelector(".battle-command-text")?.append(note);
      button.dataset.battleTargetAlreadyApplied = "true";
    }
    button.dataset.battleTargetable = "true";
    button.dataset.battleTargetId = target.id;
    button.dataset.battleTargetSide = snapshot.targetSelection?.side ?? "enemy";
    const selected = snapshot.targetSelection?.selectedTargetId === target.id;
    button.setAttribute("aria-pressed", selected ? "true" : "false");
    if (selected) button.classList.add("battle-target-selected");
    menu.append(button);
  }
  return menu;
}

function targetCancelButton(options: BattleCommandPanelOptions, terms: ResolvedTerms): HTMLButtonElement {
  return commandButton(terms.back, "battle-target-cancel", "back", "", () => {
    if (options.cancelTargetSelection) {
      options.cancelTargetSelection();
      return;
    }
    options.runtime.cancelTargetSelection();
    options.setDirectorState(commandPromptState(options.runtime.snapshot()));
    options.render();
  });
}

function targetPrompt(snapshot: BattleSnapshot, terms: ResolvedTerms): HTMLElement {
  const prompt = document.createElement("div");
  prompt.className = "battle-target-prompt";
  prompt.dataset.testid = "battle-target-prompt";
  const actor = activeActor(snapshot);
  const selectedId = snapshot.targetSelection?.selectedTargetId ?? snapshot.targetSelection?.targetIds[0];
  const selected = snapshot.targetSelection?.side === "actor"
    ? snapshot.actors.find((entry) => entry.id === selectedId || entry.recordId === selectedId)
    : snapshot.enemies.find((entry) => entry.id === selectedId);
  const peers = snapshot.targetSelection?.side === "actor" ? snapshot.actors : snapshot.enemies;
  prompt.textContent = selected
    ? `${terms.target}: ${disambiguatedBattlerName(selected, peers)}`
    : actor
      ? `${actor.name}: ${terms.target}을 선택`
      : `${terms.target} 선택`;
  return prompt;
}


function strictFlowStatus(snapshot: BattleSnapshot): HTMLElement {
  const status = document.createElement("div");
  status.className = "battle-flow-status battle-flow-status-strict";
  status.dataset.testid = "battle-strict-flow-status";
  const total = snapshot.strictPendingActorIds.length + snapshot.strictQueuedActorIds.length;
  status.textContent = `명령 ${snapshot.strictQueuedActorIds.length + 1}/${Math.max(1, total)}`;
  return status;
}

function keyPrompts(): HTMLElement {
  const prompt = document.createElement("div");
  prompt.className = "battle-key-prompts";
  prompt.textContent = BATTLE_KEY_PROMPT;
  return prompt;
}

/**
 * 기술·아이템 행 이름 앞에 레코드 그림(iconResourceId, 예: 스토어 아이콘 팩)을 붙인다. 스킨이 글리프 칸(.battle-command-icon)을
 * 서브메뉴에서 숨기므로 이름(strong) 안에 넣는다. 그림이 없으면 아무것도 붙이지 않는다 — 기존 화면 그대로.
 */
function setCommandIconImage(button: HTMLElement, resourceId: string | undefined): void {
  const url = resourceId ? resolveAssetResourceUrl(resourceId, { project: store.getCurrent() }) : null;
  const title = button.querySelector<HTMLElement>(".battle-command-text strong");
  if (!url || !title || !resourceId) return;
  const icon = document.createElement("span");
  icon.className = "battle-command-record-icon";
  icon.setAttribute("aria-hidden", "true");
  icon.dataset.iconResource = resourceId;
  icon.style.backgroundImage = `url("${url}")`;
  title.prepend(icon);
  button.dataset.recordIcon = "true";
}

/** 루트 명령 버튼 안에 그대로 남기는 사유의 최대 글자 수. 넘으면 커서 질문 줄로 옮긴다. */
const ROOT_INLINE_REASON_MAX = 8;

function commandButton(
  label: string,
  testId: string,
  icon: string,
  detail: string,
  onClick: () => void,
  inert = false,
  disabledReason?: string,
  hint?: string,
): HTMLButtonElement {
  // "없음" 은 정보가 아니다 — 소지품·스킬·후보가 없다는 뜻이라 명령 이름 아래에 회색 둘째 줄로
  // 남으면 커서 행이 하나 더 있는 것처럼 보인다(QA 실측: fs2_fort_court·map_field_north_2 에서
  // 빈 '없음' 행이 명령 목록에 한 줄 더 그려져 클릭 가능해 보였다). 비활성 사유는 inertReason 이
  // 따로 그리므로 여기서는 빈 문자열로 접는다.
  const detailText = detail === "없음" ? "" : detail;
  // 사유도 같은 접기를 쓴다. item 분기가 `detail = "없음"` 을 넘기면서 `inert` 로 들어오면
  // 예전엔 그 "없음" 이 곧 `inertReason` 이 되어 회색 사유 줄로 한 번 더 그려졌다
  // (QA 실측: fs2_fort_court·map_field_north_2 의 명령창에 빈 '없음' 행 — after 캡처에서도 그대로 남아 확인).
  const button = document.createElement("button");
  button.type = "button";
  button.className = "battle-command";
  button.dataset.testid = testId;
  button.dataset.commandIcon = icon;
  const inertReason = inert ? disabledReason || hint || detailText || "현재 사용할 수 없습니다." : "";
  // 능력이 없다는 것만 알리는 기본 문구도 화면 가치가 없다 — 회색 사유 줄을 하나 더 만든다.
  const DEFAULT_INERT = "현재 사용할 수 없습니다.";
  if (inert) {
    button.dataset.previewOnly = "true";
    // `disabled` 가 아니라 `aria-disabled` 다 — 비활성 행에도 커서가 **서야** 한다.
    // 예전엔 `disabled` 라 화살표가 행을 건너뛰었고, 감독은 기술이 목록에서 사라진 줄 알았다.
    // 왜 못 쓰는지(MP 부족·PP 없음)를 읽을 기회 자체가 없었다(적대 리뷰 보류 항목).
    // 실제 실행 차단은 클릭 리스너를 달지 않는 것으로 한다(아래 `if (!inert)`).
    button.dataset.battleCommandInert = "true";
    button.setAttribute("aria-disabled", "true");
    button.dataset.battleCommandInertReason = inertReason;
    button.setAttribute("aria-label", `${label}: ${inertReason}`);
  } else if (hint) {
    button.setAttribute("aria-label", `${label}: ${hint}`);
  }
  const iconNode = document.createElement("span");
  iconNode.className = `battle-command-icon battle-command-icon-${icon}`;
  iconNode.setAttribute("aria-hidden", "true");
  const text = document.createElement("span");
  text.className = "battle-command-text";
  const title = document.createElement("strong");
  title.textContent = label;
  text.append(title);
  if (detailText) {
    const small = document.createElement("small");
    small.textContent = detailText;
    text.append(small);
  }
  // 사유는 눈으로도 읽혀야 한다 — 예전엔 `aria-label` 에만 넣어서 화면을 보는 사람에겐 없는 정보였다.
  // `detail` 이 이미 같은 말이면 두 번 쓰지 않는다.
  // 루트 명령(공격·연계·도주…)의 긴 사유는 버튼 아래 한 줄이 둘째 줄로 넘쳐 아래 행(아이템·도주) 글자를 덮었다(1.36 VQA #25 #37).
  // 짧은 사유(「도주 불가」)만 그 자리에 남기고, 긴 것은 커서가 설 때 질문 줄(syncBattleSkillHintLine)에서 읽는다.
  const rootLongReason = testId.startsWith("actor-command-") && inertReason.length > ROOT_INLINE_REASON_MAX;
  if (inertReason && inertReason !== detailText && inertReason !== DEFAULT_INERT && !rootLongReason) {
    const reasonNode = document.createElement("small");
    reasonNode.className = "battle-command-reason";
    reasonNode.dataset.testid = `${testId}-reason`;
    reasonNode.textContent = inertReason;
    text.append(reasonNode);
  }
  button.append(iconNode, text);
  if (!inert) button.addEventListener("click", onClick);
  return button;
}
