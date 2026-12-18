import { actorPictureActorId } from "@/project/pictureSources";
import { actorQueryConditionProblems } from "@/editor/panels/eventEditor/actorQueryConditionForm";
import { sightWatcherIds, watchersHaveSelector } from "@/project/sightWatchers";
import { isBuiltinFieldFxId } from "@/project/containerFx";
import { commandReferenceField, m2ReferenceField, withEventDraftIssueDetails } from "./eventDraftIssueDetails";
import { isWholePartyActorTarget } from "@/project/eventCommands/actorTarget";
import { m2CommandById } from "@/project/eventCommands/m2Catalog";
import {
  coordinateAxisSpec,
  COORDINATE_FAILURE_LABELS,
  resolveCoordinateAxis,
} from "@/project/eventCommands/coordinateDestination";
import { battleTroopError } from "@/project/battleAdmission";
import { scriptCalls } from "@/project/script/effects";
import { commandRuntimeSupport } from "@/project/eventCommands/runtimeSupport";
import { eventCommandBranches } from "@/editor/eventCommandBranches";
import { callMapEventTargetStatus } from "@/editor/eventCallTargetStatus";
import { LOOP_BODY_BRANCH_INDEX } from "@/editor/eventCommandPaths";
import { collectResourceIds } from "@/project/io/resourceReferenceValidation";
import { GOLD_MAX } from "@/project/economyValues";
import { DEFAULT_ENEMY_FACTION_ID, PLAYER_FACTION_ID } from "@/project/factions";
import { resolveTimeSystem } from "@/project/gameTime";
import { planScreenEffect } from "@/player/interpreter/screenEffectPlan";
import { PLAYER_MOVE_TARGET } from "@/project/moveRouteTarget";
import { projectWithEventDraftAuthoredWrites } from "@/project/eventDraftAuthored";
import { hasCharacterId } from "@/project/socialKey";
import { collectNpcActivitySuggestions } from "@/editor/panels/eventEditor/options";
import { advancedConditionEntries, pageConditionField } from "@/editor/panels/eventEditor/pageConditionLayout";
import { idleTimerSatisfies, idleTimerWarningMessage } from "@/editor/panels/eventEditor/timerConditionText";
import { textBodyOf } from "@/project/io/rewriteLegacyDialogue";
import { josa, withJosa } from "@/util/josa";
import { lookupLocation } from "@/editor/mapLocationLabels";
import { findLocationById } from "@/project/mapNamedLocations";
import { findShadowedPages, findUnwrittenSelfSwitchGates } from "@/project/eventPageShadow";
import type {
  Command,
  Condition,
  EventPage,
  GameEvent,
  MapId,
  MoveRoute,
  Project,
} from "@/project/types";

export type EventDraftIssueSeverity = "error" | "warning" | "info";

export type EventDraftFieldLocator = {
  readonly testId: string;
  /** Scopes reusable condition-form controls to their exact authored row. */
  readonly scopeTestId?: string;
  readonly conditionPath?: readonly number[];
  readonly selectBeforeFocus?: boolean;
  /** Open an existing subdialog, then select its current index-based child before field focus. */
  readonly openTestId?: string;
  readonly selectTestId?: string;
};

export type EventDraftIssue = {
  readonly severity: EventDraftIssueSeverity;
  /** Stable machine-readable rule id. */
  readonly code: string;
  readonly message: string;
  readonly cause?: string;
  readonly expected?: string;
  readonly hint?: string;
  readonly pageId: string;
  /** Path uses the same nested branch encoding as rendered command rows. */
  readonly commandPath?: readonly number[];
  readonly field?: EventDraftFieldLocator;
};

export type EventDraftValidation = {
  readonly issues: readonly EventDraftIssue[];
  readonly errorCount: number;
  readonly warningCount: number;
  readonly infoCount: number;
  readonly canCommit: boolean;
};

type ReferenceSets = ReturnType<typeof referenceSets>;
type M2CatalogEntry = NonNullable<ReturnType<typeof m2CommandById>>;

type CommandVisit = {
  readonly command: Command;
  readonly path: readonly number[];
};


function checkCallDepth(project: Project, pages: readonly EventPage[], issues: EventDraftIssue[]): void {
  const maxDepth = 8;
  const commonEvents = new Map(project.commonEvents.map((event) => [event.id, event]));
  // 스크립트의 game.callCommonEvent("…") 도 호출 간선이다(리터럴 id 만 — 계산된 id 는 따라갈 수 없다).
  const calledBy = (command: Command): string[] => command.kind === "callCommonEvent" ? [command.commonEventId]
    : command.kind === "script" ? scriptCalls(command, "commonEvent", project) : [];
  const calls = new Map(project.commonEvents.map((event) => [event.id, [...new Set(
    walkCommands(event.commands).flatMap(({ command }) => calledBy(command)),
  )]]));
  for (const page of pages) {
    for (const root of walkCommands(page.commands ?? [])) {
      const rootCalls = calledBy(root.command);
      if (rootCalls.length === 0) continue;
      const visiting = new Set<string>();
      const reported = new Set<string>();
      const completed = new Set<string>();
      const warn = (code: string, message: string): void => {
        if (reported.has(code)) return;
        reported.add(code);
        issues.push({ severity: "warning", code, message, pageId: page.id, commandPath: root.path });
      };
      const visit = (id: string, depth: number): void => {
        const commonEvent = commonEvents.get(id);
        if (!commonEvent) return;
        if (visiting.has(id)) {
          warn("callCommonEvent.cycle", `공통 이벤트 '${id}'${josa(id, "이/가")} 서로를 계속 불러서 끝나지 않아요.`);
          return;
        }
        if (depth > maxDepth) {
          warn("callCommonEvent.recursionDepth", `공통 이벤트가 ${maxDepth}단계 넘게 연달아 불려서 멈출 수 있어요.`);
          return;
        }
        const key = `${depth}:${id}`;
        if (completed.has(key)) return;
        visiting.add(id);
        for (const calledId of calls.get(id) ?? []) visit(calledId, depth + 1);
        visiting.delete(id);
        completed.add(key);
      };
      for (const calledId of rootCalls) visit(calledId, 1);
    }
  }
}

export function validateEventDraft(
  project: Project,
  mapId: MapId,
  eventId: string,
): EventDraftValidation {
  const event = project.maps[mapId]?.events.find((entry) => entry.id === eventId);
  if (!event) {
    return validationFromIssues([{
      severity: "error",
      code: "event.missing",
      message: "이 이벤트를 찾을 수 없어요.",
      pageId: "",
    }]);
  }
  return validateEventDraftBody(project, mapId, event);
}

export function validateEventDraftBody(
  project: Project,
  mapId: MapId,
  event: GameEvent,
): EventDraftValidation {
  const working = projectWithEventDraftAuthoredWrites(project, mapId, event.id);
  const issues: EventDraftIssue[] = [];
  const refs = referenceSets(working, mapId, event);
  const pages = event.pages ?? [];

  if (pages.length === 0) {
    issues.push({
      severity: "error",
      code: "page.missing",
      message: "페이지가 하나도 없어요. 먼저 페이지를 만들어 주세요.",
      pageId: "",
      field: { testId: "evt-page-add" },
    });
    return validationFromIssues(issues);
  }

  const firstPageId = pages[0]!.id;
  const map = working.maps[mapId];
  if (!map || event.x < 0 || event.y < 0 || event.x >= map.width || event.y >= map.height) {
    issues.push({
      severity: "error",
      code: "event.position.out-of-bounds",
      message: `이벤트가 맵 바깥(${event.x}, ${event.y})에 놓여 있어요.`,
      pageId: firstPageId,
      // 이동 문제는 헤더의 살아있는 좌표 표시로 데려간다 — 숨어 있던 identity 카드의 좌표 입력물은 삭제됐다.
      field: { testId: "event-editor-coords" },
    });
  }
  if (event.condition) validateCondition(event.condition, firstPageId, refs, issues, undefined, mapId);

  for (const [pageIndex, page] of pages.entries()) {
    validatePage(working, mapId, event, page, pageIndex, pages, refs, issues);
  }
  validatePageReachability(event, pages, issues);
  checkCallDepth(working, pages, issues);
  validateSchedule(working, event, refs, firstPageId, issues);
  return validationFromIssues(issues);
}

function validatePageReachability(
  event: GameEvent,
  pages: readonly EventPage[],
  issues: EventDraftIssue[],
): void {
  for (const shadow of findShadowedPages(pages)) {
    const reason = shadow.byUnconditional
      ? `${shadow.byIndex + 1}번 페이지에 조건이 없어 항상 먼저 켜져요`
      : `${shadow.byIndex + 1}번 페이지 조건이 먼저 맞아서 가려져요`;
    issues.push({
      severity: "warning",
      code: "page.shadowed",
      message: `${shadow.index + 1}번 페이지는 열리지 않아요 (${reason}).`,
      pageId: shadow.pageId,
      field: { testId: `evt-page-segment-${shadow.index + 1}` },
    });
  }
  for (const gate of findUnwrittenSelfSwitchGates({ pages, commands: event.commands })) {
    issues.push({
      severity: "warning",
      code: "page.self-switch-unwritten",
      message: `${gate.index + 1}번 페이지를 켜는 스위치(${gate.keys.join(", ")})를 아직 어디에서도 켜지 않았어요.`,
      pageId: gate.pageId,
      field: { testId: `evt-page-segment-${gate.index + 1}` },
    });
  }
}

export function hasRecursivePageCondition(conditions: readonly Condition[]): boolean {
  return conditions.some(conditionHasLeaf);
}

export function eventDraftIssuesForPage(
  validation: EventDraftValidation,
  pageId: string,
): readonly EventDraftIssue[] {
  return validation.issues.filter((issue) => issue.pageId === pageId);
}

function validationFromIssues(issues: readonly EventDraftIssue[]): EventDraftValidation {
  const errorCount = issues.filter((issue) => issue.severity === "error").length;
  const warningCount = issues.filter((issue) => issue.severity === "warning").length;
  const infoCount = issues.filter((issue) => issue.severity === "info").length;
  return { issues: issues.map(withEventDraftIssueDetails), errorCount, warningCount, infoCount, canCommit: errorCount === 0 };
}

function referenceSets(project: Project, mapId: MapId, host: GameEvent) {
  const map = project.maps[mapId];
  const items = new Set(project.database.items.map((entry) => entry.id));
  const equipment = new Set(project.database.equipment.map((entry) => entry.id));
  return {
    actors: new Set(project.database.actors.map((entry) => entry.id)),
    animations: new Set(project.database.battleAnimations.map((entry) => entry.id)),
    classes: new Set(project.database.classes.map((entry) => entry.id)),
    commonEvents: new Set((project.commonEvents ?? []).map((entry) => entry.id)),
    endings: new Set((project.endings ?? []).map((entry) => entry.id)),
    gameOvers: new Set((project.system.gameOvers ?? []).map(entry => entry.id)),
    equipment,
    factions: new Set([
      PLAYER_FACTION_ID,
      DEFAULT_ENEMY_FACTION_ID,
      ...(project.factions?.defs ?? []).map((entry) => entry.id),
    ]),
    events: new Set((map?.events ?? []).map((entry) => entry.id)),
    hostMap: map,
    eventTemplates: new Set(
      Object.values(project.maps).flatMap((projectMap) => projectMap.events.map((entry) => entry.id)),
    ),
    items,
    inventoryItems: new Set([...items, ...equipment]),
    schedules: new Set((project.database.schedules ?? []).map((entry) => entry.id)),
    lifeSkills: new Set((project.database.lifeSkills ?? []).map((entry) => entry.id)),
    maps: new Set(Object.keys(project.maps)),
    npcActivities: new Set(collectNpcActivitySuggestions(project)),
    recipes: new Set((project.system.craftRecipes ?? []).map((entry) => entry.id)),
    resources: collectResourceIds(project),
    skills: new Set(project.database.skills.map((entry) => entry.id)),
    states: new Set((project.database.states ?? []).map((entry) => entry.id)),
    species: new Set((project.database.monsterSpecies ?? []).map((entry) => entry.id)),
    difficulties: new Set((project.system.difficulties ?? []).map((entry) => entry.id)),
    switches: new Set(project.switches.map((entry) => entry.id)),
    troops: new Set(project.database.troops.map((entry) => entry.id)),
    upgrades: new Set((project.system.itemUpgrades ?? []).map((entry) => entry.id)),
    variables: new Set(project.variables.map((entry) => entry.id)),
    // 사회 기능은 이름표가 아니라 이 이벤트의 신원을 참조한다 — 같은 사전에 싣어 재긍 없이 나른다.
    hostHasCharacterId: hasCharacterId(host),
    hasTimeSystem: resolveTimeSystem(project) !== undefined,
    project,
  };
}

/**
 * 이 이벤트(대상)의 페이지를 callMapEvent로 부르는 이벤트들을 찾는다.
 * 유사 경고는 이벤트 여러 곳에 보여야 하므로 가장 정확한 곳은 여기(대상 페이지)이다.
 */
function findInertCallMapEventCallers(project: Project, mapId: MapId, target: GameEvent): readonly { readonly eventId: string }[] {
  const callers: { readonly eventId: string }[] = [];
  for (const candidate of project.maps[mapId]?.events ?? []) {
    if (candidate.id === target.id) continue;
    const commands = candidate.pages?.length
      ? candidate.pages.flatMap((page) => page.commands ?? [])
      : candidate.commands ?? [];
    for (const visit of walkCommands(commands)) {
      if (visit.command.kind === "callMapEvent" && visit.command.eventId === target.id) {
        callers.push({ eventId: candidate.id });
      }
    }
  }
  return callers;
}

function conditionGuaranteedBySelfSwitches(
  cond: Condition,
  writtenTrue: ReadonlySet<string>,
  negated = false,
): boolean {
  if (cond.kind === "selfSwitch") {
    const needsTrue = negated ? !cond.value : cond.value;
    return needsTrue && writtenTrue.has(cond.key);
  }
  if (cond.kind === "all") {
    return negated
      ? cond.conditions.some((child) => conditionGuaranteedBySelfSwitches(child, writtenTrue, true))
      : cond.conditions.length > 0 && cond.conditions.every((child) => conditionGuaranteedBySelfSwitches(child, writtenTrue, false));
  }
  if (cond.kind === "any") {
    return negated
      ? cond.conditions.length > 0 && cond.conditions.every((child) => conditionGuaranteedBySelfSwitches(child, writtenTrue, true))
      : cond.conditions.some((child) => conditionGuaranteedBySelfSwitches(child, writtenTrue, false));
  }
  if (cond.kind === "not") {
    return conditionGuaranteedBySelfSwitches(cond.condition, writtenTrue, !negated);
  }
  return false;
}

function autoPageExitsOrPromotes(
  page: EventPage,
  pageIndex: number,
  pages: readonly EventPage[],
): boolean {
  const topCommands = page.commands ?? [];
  if (topCommands.some((command) => command.kind === "transfer" || command.kind === "gameOver" || command.kind === "returnToTitle")) {
    return true;
  }
  const finalSelfSwitch = new Map<string, boolean>();
  for (const command of topCommands) {
    if (command.kind === "setSelfSwitch") {
      finalSelfSwitch.set(command.key, command.value);
    } else {
      for (const visit of walkCommands([command])) {
        if (visit.command.kind === "setSelfSwitch" && visit.command.value === false) {
          finalSelfSwitch.set(visit.command.key, false);
        }
      }
    }
  }
  const writtenSelfSwitches = new Set<string>();
  for (const [key, value] of finalSelfSwitch) {
    if (value) writtenSelfSwitches.add(key);
  }
  if (writtenSelfSwitches.size === 0) return false;
  for (let i = pageIndex + 1; i < pages.length; i += 1) {
    const laterConditions = pages[i]?.conditions ?? [];
    if (
      laterConditions.length > 0
      && laterConditions.every((cond) => conditionGuaranteedBySelfSwitches(cond, writtenSelfSwitches))
    ) {
      return true;
    }
  }
  return false;
}

function validatePage(
  project: Project,
  mapId: MapId,
  event: GameEvent,
  page: EventPage,
  pageIndex: number,
  pages: readonly EventPage[],
  refs: ReferenceSets,
  issues: EventDraftIssue[],
): void {
  const graphic = page.graphic ?? {};
  const conditions = page.conditions ?? [];
  const trigger = page.trigger ?? { kind: "action" as const };
  if (graphic.sprite?.id) {
    requireReference(issues, page.id, "reference.resource.missing", "그래픽 리소스", graphic.sprite.id, refs.resources, {
      testId: "event-classic-graphic",
    });
  }

  const advanced = advancedConditionEntries({ conditions });
  conditions.forEach((condition, index) => {
    const advancedIndex = advanced.findIndex((entry) => entry.index === index);
    const switchSlot = conditions.slice(0, index).filter((entry) => entry.kind === "switch").length;
    validatePageCondition(condition, page.id, refs, issues, mapId, advancedIndex < 0 ? undefined : String(advancedIndex), switchSlot);
  });
  if (page.movement) validateMovement(project, page, refs, issues);

  // 구역 드나듦 트리거는 조건이 아니라 **시작 방식**이므로 자기 검사가 필요하다.
  // 삭제된 구역을 기다리는 페이지는 생기긴 하는데 절대 실행되지 않는다 — 조용하 실패는
  // 이 저장소가 가장 싫어하는 종류의 결함이다(`insideLocation` 과 같은 진단 계약).
  if (trigger.kind === "locationTransition") {
    if (!trigger.locationId.trim()) {
      issues.push({
        severity: "error",
        code: "page.trigger.location-empty",
        message: "「구역에 드나들면」으로 시작하도록 했는데, 아직 구역을 고르지 않았어요.",
        pageId: page.id,
        field: { testId: "event-page-trigger-location" },
      });
    } else if (!lookupLocation(trigger.locationId, { project, mapId })) {
      issues.push({
        severity: "error",
        code: "page.trigger.location-missing",
        message: `구역 '${trigger.locationId}'${josa(trigger.locationId, "이/가")} 삭제됐어요. 다른 구역을 고르거나 시작 방식을 바꿔 주세요.`,
        pageId: page.id,
        field: { testId: "event-page-trigger-location" },
      });
    }
  }

  const riskyTrigger = trigger.kind === "auto" || trigger.kind === "parallel";
  const oneShotAuto = trigger.kind === "auto" && autoPageExitsOrPromotes(page, pageIndex, pages);
  if (riskyTrigger && !hasRecursivePageCondition(conditions) && !oneShotAuto) {
    issues.push({
      severity: "warning",
      code: "page.auto-parallel-ungated",
      message: "이 이벤트가 멈추지 않고 계속 반복돼요.",
      pageId: page.id,
      field: { testId: "event-page-safety-warning" },
    });
  }

  const invisible = graphic.transparent === true || !graphic.sprite?.id;
  // 아직 아무것도 안 만든 페이지(그림·명령·조건 없음, 투명을 고른 것도 아님)는 경고하지 않는다 —
  // 새 이벤트가 열리는 순간 빨간 「경고 1」로 시작하는 것은 기본값이 스스로 만든 소음이었다
  // (2026-09-17 적대적 리뷰 P2-14). 그림 없이 명령이나 조건을 넣기 시작하면 그때 경고한다.
  const untouched = graphic.transparent !== true && !graphic.sprite?.id && (page.commands ?? []).length === 0 && conditions.length === 0;
  if (invisible && !untouched && page.priority === "same" && (page.overlapForbidden ?? true)) {
    issues.push({
      severity: "warning",
      code: "page.invisible-collision",
      message: "투명한 이벤트가 투명 벽처럼 길을 막고 있어요.",
      pageId: page.id,
      field: { testId: "event-page-overlap-forbidden" },
    });
  }

  const commands = page.commands ?? [];
  if (commands.length === 0) {
    // 이 이벤트를 부르는 callMapEvent 가 있고 다른 페이지에도 실행 명령이 전혀 없을 때 경고한다.
    const anyPageHasCommands = pages.some((candidate) => (candidate.commands ?? []).length > 0);
    const callers = anyPageHasCommands ? [] : findInertCallMapEventCallers(project, mapId, event);
    const severity = callers.length > 0 ? "warning" : "info";
    issues.push({
      severity,
      code: callers.length > 0 ? "callMapEvent.target-page-empty" : "page.empty",
      message: callers.length > 0
        ? `다른 이벤트 ${callers.length}곳에서 이 이벤트를 부르는데, 안에 할 일이 비어 있어요.`
        : "이 페이지는 아직 비어 있어요. 모습만 바꾸는 용도라면 그대로 두셔도 돼요.",
      pageId: page.id,
      ...(callers.length > 0 ? { hint: "여기에 할 일을 넣거나, 부르는 쪽의 명령을 지워 주세요." } : {}),
    });
    return;
  }

  if (!commands.some(commandHasEffect)) {
    issues.push({
      severity: "info",
      code: "page.no-op",
      message: "이 페이지는 실행돼도 아무 일이 일어나지 않아요.",
      pageId: page.id,
    });
  }

  const visits = walkCommands(commands);
  validateLabels(page.id, commands, issues);
  validateBreakLoopPlacement(commands, page.id, issues);
  validateLoopBodies(commands, page.id, issues);
  validateVariableDivideByZero(commands, page.id, issues);
  for (const visit of visits) {
    validateCommand(project, mapId, event, page.id, visit, refs, issues);
  }
}

function validateSchedule(
  project: Project,
  event: GameEvent,
  refs: ReferenceSets,
  pageId: string,
  issues: EventDraftIssue[],
): void {
  for (const [index, entry] of (event.schedule ?? []).entries()) {
    const mapField = { testId: `event-schedule-map-${index}` };
    const positionField = { testId: `event-schedule-x-${index}` };
    requireReference(
      issues,
      pageId,
      "reference.map.missing",
      "일정 목적지 맵",
      entry.at.mapId,
      refs.maps,
      mapField,
    );
    validateMapPosition(
      project,
      entry.at.mapId,
      entry.at.x,
      entry.at.y,
      pageId,
      undefined,
      "일정 목적지",
      issues,
      positionField,
    );
  }
}

function validateMovement(
  project: Project,
  page: EventPage,
  refs: ReferenceSets,
  issues: EventDraftIssue[],
): void {
  if (page.movement.type === "custom") {
    validateMoveRoute(
      project,
      page.movement.route,
      page.id,
      undefined,
      refs,
      issues,
      { testId: "event-page-custom-route" },
    );
  }
  if (page.movement.type !== "living") return;
  for (const destination of page.movement.living?.destinations ?? []) {
    requireReference(
      issues,
      page.id,
      "reference.map.missing",
      "생활 이동 맵",
      destination.mapId,
      refs.maps,
      { testId: "event-page-living-target-map" },
    );
    validateMapPosition(
      project,
      destination.mapId,
      destination.x,
      destination.y,
      page.id,
      undefined,
      "생활 이동 목적지",
      issues,
      { testId: "event-page-living-target-x" },
    );
    if (destination.switchId) {
      requireReference(
        issues,
        page.id,
        "reference.switch.missing",
        "생활 이동 스위치",
        destination.switchId,
        refs.switches,
        { testId: "event-page-living-route" },
      );
    }
  }
}

/** Keep page-condition position through recursion instead of reusing command-form anchors. */
function validatePageCondition(
  condition: Condition,
  pageId: string,
  refs: ReferenceSets,
  issues: EventDraftIssue[],
  mapId: MapId,
  advancedSuffix?: string,
  switchSlot = 0,
): void {
  if ((condition.kind === "all" || condition.kind === "any") && condition.conditions.length > 0) {
    condition.conditions.forEach((child, index) =>
      validatePageCondition(child, pageId, refs, issues, mapId, `${advancedSuffix}-${index}`));
    return;
  }
  if (condition.kind === "not") {
    validatePageCondition(condition.condition, pageId, refs, issues, mapId, `${advancedSuffix}-0`);
    return;
  }
  const found: EventDraftIssue[] = [];
  validateCondition(condition, pageId, refs, found, undefined, mapId);
  const field = pageConditionField(condition, advancedSuffix, switchSlot);
  issues.push(...found.map((issue) => field ? { ...issue, field } : issue));
}

function validateCondition(
  condition: Condition,
  pageId: string,
  refs: ReferenceSets,
  issues: EventDraftIssue[],
  commandPath?: readonly number[],
  mapId?: MapId,
): void {
  switch (condition.kind) {
    case "switch":
      requireReference(issues, pageId, "reference.switch.missing", "스위치", condition.switchId, refs.switches, { testId: "event-condition-switch" }, commandPath);
      return;
    case "variable":
      requireReference(issues, pageId, "reference.variable.missing", "변수", condition.variableId, refs.variables, { testId: "event-condition-variable" }, commandPath);
      return;
    case "monsterSpecies":
      requireReference(issues, pageId, "reference.species.missing", "몬스터 종", condition.speciesId, refs.species, { testId: "event-condition-monster-species" }, commandPath);
      return;
    case "actor":
      requireReference(issues, pageId, "reference.actor.missing", "배우", condition.actorId, refs.actors, { testId: "event-condition-actor" }, commandPath);
      return;
    case "item":
      requireReference(issues, pageId, "reference.item.missing", "아이템", condition.itemId, refs.items, { testId: "event-condition-item" }, commandPath);
      return;
    case "all":
    case "any":
      if (condition.conditions.length === 0) {
        issues.push({
          severity: "warning",
          code: `condition.${condition.kind}.empty`,
          message: condition.kind === "all"
            ? "「모두 맞을 때」 안이 비어 있어 항상 조건이 맞아요."
            : "「하나라도 맞을 때」 안이 비어 있어 조건이 절대 맞지 않아요.",
          pageId,
          ...(commandPath ? { commandPath: [...commandPath] } : {}),
          field: { testId: `event-condition-${condition.kind}-empty` },
        });
      }
      condition.conditions.forEach((child) => validateCondition(child, pageId, refs, issues, commandPath, mapId));
      return;
    case "not":
      validateCondition(condition.condition, pageId, refs, issues, commandPath, mapId);
      return;
    case "selfSwitch":
      return;
    case "gold": {
      const trap = goldConditionTrap(condition.op, condition.amount);
      if (trap) {
        issues.push({
          severity: "warning",
          code: "condition.gold.impossible",
          message: trap === "always-false"
            ? "가진 돈으로는 이 조건이 절대 맞지 않아요."
            : "가진 돈이 얼마든 이 조건은 항상 맞아요.",
          pageId,
          ...(commandPath ? { commandPath: [...commandPath] } : {}),
          field: { testId: "event-condition-gold-amount" },
        });
      }
      return;
    }
    case "timer": {
      if (idleTimerSatisfies(condition)) {
        const detail = idleTimerWarningMessage(condition) ?? "";
        issues.push({
          severity: "warning",
          code: "condition.timer.always-true",
          message: commandPath
            ? detail
            : `${detail} 이 페이지가 타이머를 켜기 전에 보일 수 있어요.`,
          pageId,
          ...(commandPath ? { commandPath: [...commandPath] } : {}),
          field: {
            testId: commandPath
              ? "event-condition-timer-seconds"
              : `event-page-${condition.timerId}-condition-seconds`,
          },
        });
      }
      return;
    }
    case "timePhase":
      if (!refs.hasTimeSystem) {
        issues.push({
          severity: "warning",
          code: "condition.timePhase.no-time-system",
          message: "시간 기능이 꺼져 있어서 이 시간대 조건은 동작하지 않아요.",
          pageId,
          ...(commandPath ? { commandPath: [...commandPath] } : {}),
          field: {
            testId: commandPath ? "event-condition-time-phase" : "event-page-time-phase-condition-input",
          },
        });
      }
      return;
    case "season":
      if (!refs.hasTimeSystem) {
        issues.push({
          severity: "warning",
          code: "condition.season.no-time-system",
          message: "시간 기능이 꺼져 있어서 이 계절 조건은 동작하지 않아요.",
          pageId,
          ...(commandPath ? { commandPath: [...commandPath] } : {}),
          field: {
            testId: commandPath ? "event-condition-season" : "event-page-season-condition-input",
          },
        });
      }
      return;
    case "npcActivity": {
      const activity = condition.activity.trim();
      if (!activity) {
        issues.push({
          severity: "warning",
          code: "condition.npcActivity.empty",
          message: "활동 이름이 비어 있어 이 조건이 동작하지 않아요.",
          pageId,
          ...(commandPath ? { commandPath: [...commandPath] } : {}),
          field: {
            testId: commandPath ? "event-condition-npc-activity" : "event-page-npc-activity-condition-input",
          },
        });
        return;
      }
      // 세션 활동 값을 쓰는 곳은 npcSchedules.setActivity 하나뿐이고 그 값은 일정 항목의
      // activity 에서만 온다. 그래서 어떤 일정에도 없는 이름은 매칭될 수 없다.
      if (!refs.npcActivities.has(activity)) {
        issues.push({
          severity: "warning",
          code: "condition.npcActivity.unknown",
          message: `NPC 일정에 없는 활동이에요('${activity}'). 「NPC와 일정」에서 같은 이름으로 맞춰 주세요.`,
          pageId,
          ...(commandPath ? { commandPath: [...commandPath] } : {}),
          field: {
            testId: commandPath ? "event-condition-npc-activity" : "event-page-npc-activity-condition-input",
          },
        });
      }
      return;
    }
    case "battleResult":
      // battleResult 는 지속되는 세션 상태다 — 랜덤 인카운터·필드 스폰은 battleProcessing
      // 없이도 전투를 열고, 다른 이벤트·공통 이벤트가 남긴 결과도 살아남는다. 명령 순서나
      // 프로젝트 스캔으로 "항상 거짓"을 증명할 수 없으므로 검사하지 않는다.
      return;
    case "friendshipAtLeast":
      // 런타임 하드 게이트: NPC 키가 비었고 이 이벤트에 characterId 도 없으면 항상 거짓이다.
      if (!condition.npcKey?.trim() && !refs.hostHasCharacterId) {
        issues.push({
          severity: "warning",
          code: "condition.friendship.no-character-id",
          message: "누구와의 호감도인지 정해지지 않았어요. 「NPC와 일정」에서 인물을 연결하거나 대상을 골라 주세요.",
          pageId,
          ...(commandPath ? { commandPath: [...commandPath] } : {}),
          field: { testId: "event-page-friendship-condition-npc-key" },
        });
      }
      return;
    case "relationshipAtLeast":
      if (!condition.npcKey?.trim() && !refs.hostHasCharacterId) {
        issues.push({
          severity: "warning",
          code: "condition.relationship.no-character-id",
          message: "누구와의 관계인지 정해지지 않았어요. 「NPC와 일정」에서 인물을 연결하거나 대상을 골라 주세요.",
          pageId,
          ...(commandPath ? { commandPath: [...commandPath] } : {}),
          field: { testId: "event-page-relationship-condition-npc-key" },
        });
      }
      return;
    case "actorStat":
    case "actorState":
    case "partyLeader":
    case "partySize":
    case "badgeCount":
    case "facing":
    case "relativeFacing":
    case "hiding":
    case "pursuitActive":
    case "eventSeesPlayer":
    case "clearCount":
    case "endingSeen":
    case "newGamePlus":
    case "weekday":
    case "stringVariable":
      for (const message of actorQueryConditionProblems(condition, { actors: refs.actors, states: refs.states, endings: refs.endings })) {
        issues.push({
          severity: "warning",
          code: `condition.${condition.kind}.reference`,
          message: `${message} 그래서 이 조건이 동작하지 않아요.`,
          pageId,
          ...(commandPath ? { commandPath: [...commandPath] } : {}),
          field: { testId: `event-condition-${condition.kind}` },
        });
      }
      if (condition.kind === "eventSeesPlayer" && !condition.eventId && watchersHaveSelector(condition.watchers) && mapId) {
        const map = refs.hostMap;
        if (map && sightWatcherIds(map.events, condition.watchers!, map.locations).length === 0) issues.push({
          severity: "warning",
          code: "condition.eventSeesPlayer.watchers-empty",
          message: "이 맵에 시선을 확인할 NPC가 없어서 항상 «못 봄»으로 처리돼요.",
          pageId,
          ...(commandPath ? { commandPath: [...commandPath] } : {}),
          field: { testId: "event-condition-sees-watch-name" },
        });
      }
      return;
    case "run":
      if (condition.query === "flag" && !condition.flag.trim()) {
        issues.push({
          severity: "error",
          code: "condition.run.flag-empty",
          message: "기억 이름이 비어 있어요.",
          pageId,
          ...(commandPath ? { commandPath: [...commandPath] } : {}),
          field: { testId: "event-condition-run-flag" },
        });
      }
      return;
    case "insideLocation":
      if (!condition.locationId.trim()) {
        issues.push({
          severity: "error",
          code: "condition.insideLocation.empty",
          message: "아직 구역을 고르지 않았어요.",
          pageId,
          ...(commandPath ? { commandPath: [...commandPath] } : {}),
          field: { testId: "event-condition-inside-location" },
        });
      } else {
        // 런타임은 세션의 현재 맵만 본다 — 다른 맵의 로케이션은 항상 거짓이다.
        // 검증이 전 맵 순회로 통과시키면 「통과했는데 실행 안 됨」이 되므로 스코프를 나눈다.
        const ownMap = mapId ? refs.project.maps[mapId] : undefined;
        const ownHit = ownMap ? findLocationById(ownMap, condition.locationId) : undefined;
        if (ownHit) return;
        const elsewhere = lookupLocation(condition.locationId, { project: refs.project, ...(mapId ? { mapId } : {}) });
        issues.push({
          severity: elsewhere ? "warning" : "error",
          code: elsewhere ? "condition.insideLocation.other-map" : "condition.insideLocation.missing",
          message: elsewhere
            ? `구역 '${condition.locationId}'${josa(condition.locationId, "은/는")} 다른 맵에 있어서 여기서는 조건이 맞지 않아요.`
            : `구역 '${condition.locationId}'${josa(condition.locationId, "이/가")} 삭제됐어요. 다시 고르거나 조건을 지워 주세요.`,
          pageId,
          ...(commandPath ? { commandPath: [...commandPath] } : {}),
          field: { testId: "event-condition-inside-location" },
        });
      }
      return;
    case "difficulty":
      requireReference(issues, pageId, "reference.difficulty.missing", "난이도", condition.difficultyId, refs.difficulties, { testId: "event-condition-difficulty" }, commandPath);
      return;
    case "itemUsed":
      requireReference(issues, pageId, "reference.item.missing", "사용한 아이템", condition.itemId, refs.items, { testId: "event-condition-item-used" }, commandPath);
      return;
    case "partyKnowsSkill":
      requireReference(issues, pageId, "reference.skill.missing", "필드 스킬", condition.skillId, refs.skills, { testId: "event-condition-party-knows-skill" }, commandPath);
      return;
  }
  const exhaustive: never = condition;
  void exhaustive;
}

/** Preserve repeated condition positions independently of the owning command path. */
function validateForkCondition(
  condition: Condition, pageId: string, refs: ReferenceSets, issues: EventDraftIssue[],
  commandPath: readonly number[], conditionPath: readonly number[] = [], mapId?: MapId,
): void {
  if ((condition.kind === "all" || condition.kind === "any") && condition.conditions.length) {
    condition.conditions.forEach((child, index) =>
      validateForkCondition(child, pageId, refs, issues, commandPath, [...conditionPath, index], mapId));
    return;
  }
  if (condition.kind === "not") {
    validateForkCondition(condition.condition, pageId, refs, issues, commandPath, [...conditionPath, 0], mapId);
    return;
  }
  const found: EventDraftIssue[] = [];
  validateCondition(condition, pageId, refs, found, commandPath, mapId);
  const anchors: Readonly<Record<string, string>> = {
    switch: "event-condition-switch-target", variable: "event-condition-variable-target",
    actor: "event-condition-actor-select", item: "event-condition-item-select",
    friendshipAtLeast: "event-condition-friendship-npc-key", relationshipAtLeast: "event-condition-relationship-npc-key",
  };
  issues.push(...found.map(issue => ({ ...issue, field: {
    testId: anchors[condition.kind] ?? issue.field?.testId ?? "event-condition-form", conditionPath,
  } })));
}

function conditionHasLeaf(condition: Condition): boolean {
  if (condition.kind === "all" || condition.kind === "any") {
    return condition.conditions.some(conditionHasLeaf);
  }
  if (condition.kind === "not") return conditionHasLeaf(condition.condition);
  return true;
}

function goldConditionTrap(
  op: Extract<Condition, { kind: "gold" }>["op"],
  amount: number,
): "always-true" | "always-false" | undefined {
  if (!Number.isFinite(amount)) return "always-false";
  switch (op) {
    case ">=":
      if (amount <= 0) return "always-true";
      if (amount > GOLD_MAX) return "always-false";
      return undefined;
    case ">":
      if (amount < 0) return "always-true";
      if (amount >= GOLD_MAX) return "always-false";
      return undefined;
    case "<=":
      if (amount >= GOLD_MAX) return "always-true";
      if (amount < 0) return "always-false";
      return undefined;
    case "<":
      if (amount > GOLD_MAX) return "always-true";
      if (amount <= 0) return "always-false";
      return undefined;
    case "==":
      if (amount < 0 || amount > GOLD_MAX) return "always-false";
      return undefined;
    case "!=":
      if (amount < 0 || amount > GOLD_MAX) return "always-true";
      return undefined;
  }
}

function validateLabels(
  pageId: string,
  commands: readonly Command[],
  issues: EventDraftIssue[],
  containerPath: readonly number[] = [],
  ancestorLabels: readonly ReadonlySet<string>[] = [],
): void {
  const labels = new Map<string, CommandVisit[]>();
  commands.forEach((command, index) => {
    if (command.kind !== "label") return;
    const path = [...containerPath, index];
    const name = command.name.trim();
    if (!name) {
      issues.push({ severity: "error", code: "label.empty", message: "라벨 이름이 비어 있어요.", pageId, commandPath: path });
      return;
    }
    const rows = labels.get(name) ?? [];
    rows.push({ command, path });
    labels.set(name, rows);
  });

  for (const [name, rows] of labels) {
    if (rows.length < 2) continue;
    for (const row of rows) {
      issues.push({
        severity: "error",
        code: "label.duplicate",
        message: `같은 이름의 라벨 '${name}'${josa(name, "이/가")} ${rows.length}번 겹쳐 있어요.`,
        pageId,
        commandPath: row.path,
      });
    }
  }

  const localLabels = new Set(labels.keys());
  commands.forEach((command, index) => {
    const path = [...containerPath, index];
    if (command.kind === "gotoLabel") {
      const name = command.name.trim();
      const visible = localLabels.has(name) || ancestorLabels.some((scope) => scope.has(name));
      if (!name || !visible) {
        issues.push({
          severity: "error",
          code: "label.target-missing",
          message: name ? `이동할 라벨 '${name}'${josa(name, "을/를")} 찾을 수 없어요.` : "이동할 라벨 이름이 비어 있어요.",
          pageId,
          commandPath: path,
        });
      }
    }
    for (const branch of commandBranches(command)) {
      validateLabels(
        pageId,
        branch.commands,
        issues,
        [...path, branch.branchIndex],
        [localLabels, ...ancestorLabels],
      );
    }
  });
}

function validateBreakLoopPlacement(commands: readonly Command[], pageId: string, issues: EventDraftIssue[]): void {
  const loopDepthAt = (targetPath: readonly number[]): number => {
    let depth = 0;
    let list: readonly Command[] = commands;
    for (let i = 0; i < targetPath.length - 1; i += 2) {
      const cmdIndex = targetPath[i]!;
      const branchIndex = targetPath[i + 1]!;
      const cmd = list[cmdIndex];
      if (!cmd) break;
      if (cmd.kind === "loop" && branchIndex === LOOP_BODY_BRANCH_INDEX) depth += 1;
      const branch = commandBranches(cmd).find((entry) => entry.branchIndex === branchIndex);
      if (!branch) break;
      list = branch.commands;
    }
    return depth;
  };
  for (const visit of walkCommands(commands)) {
    if (visit.command.kind !== "breakLoop") continue;
    const depth = loopDepthAt(visit.path);
    if (depth <= 0) {
      issues.push({
        severity: "error",
        code: "loop.break-outside-loop",
        message: "'반복 끝내기'가 반복 바깥에 놓여 있어요. 반복 안쪽에서만 동작해요.",
        pageId,
        commandPath: [...visit.path],
        field: { testId: "break-loop-editor" },
      });
    }
  }
}

/** 중첩된 내부 loop 의 breakLoop 은 안쪽 루프만 탈출하므로, 현재 루프 스코프에 직접 속한 탈출만 인정한다. */
function hasDirectLoopExit(commands: readonly Command[]): boolean {
  for (const command of commands) {
    if (
      command.kind === "breakLoop"
      || command.kind === "transfer"
      || command.kind === "gameOver"
      || command.kind === "returnToTitle"
    ) {
      return true;
    }
    if (command.kind === "loop") continue;
    for (const branch of commandBranches(command)) {
      if (hasDirectLoopExit(branch.commands)) return true;
    }
  }
  return false;
}

function validateLoopBodies(commands: readonly Command[], pageId: string, issues: EventDraftIssue[]): void {
  for (const visit of walkCommands(commands)) {
    if (visit.command.kind !== "loop") continue;
    const body = visit.command.body;
    if (body.length === 0) {
      issues.push({
        severity: "warning",
        code: "loop.empty-body",
        message: "반복 안이 비어 있어요. 아무 일도 일어나지 않아요.",
        pageId,
        commandPath: [...visit.path],
      });
      continue;
    }
    if (!hasDirectLoopExit(body)) {
      issues.push({
        severity: "warning",
        code: "loop.no-break",
        message: "반복이 끝나는 곳이 없어 게임이 멈출 수 있어요.",
        pageId,
        commandPath: [...visit.path],
      });
    }
  }
}

function validateVariableDivideByZero(commands: readonly Command[], pageId: string, issues: EventDraftIssue[]): void {
  for (const visit of walkCommands(commands)) {
    if (visit.command.kind !== "setVariable") continue;
    if (visit.command.op !== "/=") continue;
    const value = visit.command.value;
    if (typeof value === "number" && value === 0) {
      issues.push({
        severity: "warning",
        code: "variable.divide-by-zero",
        message: "0으로 나누면 계산이 되지 않고 그대로 넘어가요.",
        pageId,
        commandPath: [...visit.path],
        field: { testId: "event-command-variable-operand" },
      });
    }
  }
}

const SCREEN_EFFECT_COMMAND_ID = "m2-202-screen-effect";

/**
 * 화면 효과의 런타임 경고를 효과 단위로 말한다(적대적 QA 3라운드 D9).
 *
 * 명령 단위 분류(m2CommandRuntimeSupport)는 이 커맨드를 map 컨텍스트에서 `runtime-partial` 로
 * 읽으므로, 모든 행에 `이 명령은 실제 게임에서 일부 효과만 실행됩니다` 가 붙었다. 그 문장은
 * fadeIn/fadeOut/flash/tint/weather 에는 거짓이다 — applyScreenEffect 가 실제 렌더 경로
 * (screen.tint / flash / weather)에 그대로 얹는다. 참인 경우는 렌더러가 없는 값(blur 등)뿐이다.
 *
 * @returns `"not-applicable"` = 화면 효과 명령이 아님(일반 규칙을 그대로 쓴다),
 *   `null` = 화면 효과이고 실제로 실행된다(경고 없음), 그 외 = 효과를 지목한 경고.
 */
function screenEffectRuntimeIssue(
  command: Command,
  pageId: string,
  path: readonly number[],
): EventDraftIssue | null | "not-applicable" {
  if (command.kind !== "m2Command" || command.commandId !== SCREEN_EFFECT_COMMAND_ID) return "not-applicable";
  const effect = String(command.fields?.effect ?? "fadeIn");
  const value = String(command.fields?.value ?? "");
  const plan = planScreenEffect(effect, value, Number(command.fields?.durationMs ?? 300));
  if (plan.kind !== "unsupported") return null;
  return {
    severity: "warning",
    code: "runtime.screenEffect.unsupported",
    message: `'${effect}' 화면 효과는 게임에서 아직 지원하지 않아요. 페이드·플래시·색조·날씨 중에서 골라 주세요.`,
    pageId,
    commandPath: path,
  };
}

function validateCommand(
  project: Project,
  mapId: MapId,
  _event: GameEvent,
  pageId: string,
  visit: CommandVisit,
  refs: ReferenceSets,
  issues: EventDraftIssue[],
): void {
  const command = visit.command;
  const path = visit.path;
  try {
    const support = commandRuntimeSupport(command, "map");
    const screenEffect = screenEffectRuntimeIssue(command, pageId, path);
    if (screenEffect !== "not-applicable") {
      // 화면 효과는 고른 어떤 것을 실행하는가로 갈린다 — 행당 "일부 효과만" 가 아니다(D9).
      if (screenEffect) issues.push(screenEffect);
    } else if (support === "editor-only") {
      issues.push({ severity: "warning", code: "runtime.editor-only", message: "메모·편집기용 명령이라 실제 게임에서는 지나가요.", pageId, commandPath: path });
    } else if (support === "runtime-partial") {
      issues.push({ severity: "warning", code: "runtime.partial", message: "이 명령은 일부 옵션만 게임에 반영돼요.", pageId, commandPath: path });
    }
  } catch {
    issues.push({ severity: "error", code: "runtime.unclassified", message: "이 명령은 아직 게임에서 실행할 수 없어요.", pageId, commandPath: path });
  }

  const require = (code: string, label: string, id: string | undefined, known: ReadonlySet<string>, allowEmpty = false) => {
    if (allowEmpty && !id?.trim()) return;
    requireReference(issues, pageId, code, label, id ?? "", known, commandReferenceField(command.kind, label), path);
  };
  const variableOperand = (value: unknown, label: string) => {
    if (typeof value === "object" && value !== null && "kind" in value && value.kind === "var" && "id" in value) {
      require("reference.variable.missing", label, String(value.id), refs.variables);
    }
  };

  switch (command.kind) {
    case "gameOver":
    case "killPlayer":
      require("reference.gameOver.missing", "게임 오버", command.gameOverId, refs.gameOvers, true);
      return;
    case "changeFace": require("reference.resource.missing", "얼굴 리소스", command.resourceId, refs.resources, true); return;
    case "fork": validateForkCondition(command.condition, pageId, refs, issues, path, [], mapId); return;
    case "chance": require("reference.variable.missing", "확률 결과 변수", command.resultVariableId, refs.variables, true); return;
    case "wait": require("reference.variable.missing", "대기 변수", command.variableId, refs.variables, true); return;
    case "inputWait": require("reference.variable.missing", "입력 대기 변수", command.variableId, refs.variables, true); return;
    case "inputNumber": require("reference.variable.missing", "숫자 입력 변수", command.variableId, refs.variables); return;
    case "setSwitch":
      require("reference.switch.missing", "스위치", command.switchId, refs.switches);
      variableOperand(command.value, "스위치 값 변수");
      return;
    case "setVariable":
      require("reference.variable.missing", "변수", command.variableId, refs.variables);
      variableOperand(command.value, "변수 피연산자");
      return;
    case "transfer":
      require("reference.map.missing", "맵", command.mapId, refs.maps);
      validateMapPosition(project, command.mapId, command.x, command.y, pageId, path, "맵 이동 목적지", issues, { testId: "transfer-player-map-preview" });
      return;
    case "changeTile":
      require("reference.map.missing", "맵", command.mapId, refs.maps);
      validateMapPosition(project, command.mapId, command.x, command.y, pageId, path, "타일 변경 위치", issues, { testId: "change-tile-x-input" });
      return;
    case "moveEvent":
      if (command.eventId && command.eventId !== PLAYER_MOVE_TARGET) require("reference.event.missing", "이동 대상 이벤트", command.eventId, refs.events);
      validateMoveRoute(project, command.route, pageId, path, refs, issues);
      return;
    case "setEventGraphicPattern": require("reference.event.missing", "외형 변경 이벤트", command.eventId, refs.events, true); return;
    case "callCommonEvent": require("reference.common-event.missing", "다른 이벤트", command.commonEventId, refs.commonEvents); return;
    case "callMapEvent": {
      require("reference.event.missing", "맵 위 이벤트", command.eventId, refs.events);
      if (command.eventId.trim() && refs.events.has(command.eventId)) {
        const target = project.maps[mapId]?.events.find((entry) => entry.id === command.eventId);
        const status = callMapEventTargetStatus(project, target);
        if (status.problem) {
          issues.push({
            severity: "warning",
            code: status.problem.kind === "transfer-target-missing"
              ? "callMapEvent.transfer-target-missing"
              : "callMapEvent.target-inert",
            message: status.problem.message,
            pageId,
            commandPath: path,
            field: { testId: "event-command-call-map-event-select" },
          });
        }
      }
      return;
    }
    case "battleProcessing":
      if (command.troopSource === "variable") require("reference.variable.missing", "적 그룹 변수", command.troopVariableId, refs.variables);
      else {
        require("reference.troop.missing", "적 그룹", command.troopId, refs.troops);
        const error = battleTroopError(project, command.troopId);
        if (error?.code === "BATTLE_TROOP_EMPTY") issues.push({
          severity: "error", code: "battle.troop.empty", message: error.message,
          pageId, commandPath: path, field: { testId: "battle-processing-troop-select" },
        });
      }
      return;
    case "learnSkill":
      if (!isWholePartyActorTarget(command.actorId)) require("reference.actor.missing", "배우", command.actorId, refs.actors, true);
      require("reference.skill.missing", "스킬", command.skillId, refs.skills);
      return;
    case "changeExp":
      if (!isWholePartyActorTarget(command.actorId)) require("reference.actor.missing", "배우", command.actorId, refs.actors, true);
      variableOperand(command.amount, "경험치 변수");
      return;
    case "changeLevel":
      require("reference.actor.missing", "배우", command.actorId, refs.actors);
      return;
    case "changeActorHp":
    case "changeActorMp":
      if (!isWholePartyActorTarget(command.actorId)) require("reference.actor.missing", "배우", command.actorId, refs.actors);
      return;
    case "changeParty":
      require("reference.actor.missing", "배우", command.actorId, refs.actors);
      if (command.action !== "add" && command.action !== "remove" && command.action !== "lead") issues.push({
        severity: "error", code: "changeParty.action.invalid",
        message: `파티 동작 설정이 잘못됐어요(${JSON.stringify(command.action)}). 합류·이탈·선두 중에서 골라 주세요.`,
        pageId, commandPath: path, field: { testId: "change-party-action-select" },
      });
      return;
    case "changeLifeSkillExp": require("reference.life-skill.missing", "생활 스킬", command.skillId, refs.lifeSkills); variableOperand(command.amount, "생활 스킬 경험치 변수"); return;
    case "promoteActor": require("reference.actor.missing", "배우", command.actorId, refs.actors); require("reference.class.missing", "전직 직업", command.toClassId, refs.classes, true); return;
    case "changeEquipment": require("reference.actor.missing", "배우", command.actorId, refs.actors); require("reference.equipment.missing", "장비", command.equipmentId, refs.equipment, true); return;
    case "recoverAll": require("reference.actor.missing", "배우", command.actorId, refs.actors, true); return;
    case "enterHeroName": if (!command.stringVariableId) require("reference.actor.missing", "배우", command.actorId, refs.actors, true); return;
    case "changeGold": variableOperand(command.amount, "골드 변수"); return;
    case "changeItem": require("reference.item.missing", "아이템", command.itemId, refs.inventoryItems); variableOperand(command.amount, "아이템 수량 변수"); return;
    case "planSchedule":
    case "runSchedule":
      require("reference.schedule.missing", "일정표", command.scheduleId, refs.schedules);
      if (command.kind === "runSchedule") require("reference.variable.missing", "슬롯 번호 변수", command.slotVariableId, refs.variables, true);
      return;
    case "presentItem":
      command.itemIds?.forEach((id) => require("reference.item.missing", "제시 후보 아이템", id, refs.items));
      command.options.forEach((option) => require("reference.item.missing", "제시 정답 아이템", option.itemId, refs.items));
      return;
    case "craftRecipe":
      require("reference.recipe.missing", "제작법", command.recipeId, refs.recipes);
      if (command.resultVariableId !== undefined) require("reference.variable.missing", "결과 변수", command.resultVariableId, refs.variables);
      return;
    case "openCraftShop":
      if (command.recipeIds === undefined ? refs.recipes.size === 0 : command.recipeIds.length === 0) issues.push({
        severity: "error", code: "openCraftShop.empty",
        message: command.recipeIds === undefined
          ? "제작 공방에 보여 줄 제작법이 없어요. 시스템에서 제작법을 먼저 만들어 주세요."
          : "제작 공방 목록이 비어 있어요. 제작법을 하나 이상 고르거나 «모든 제작법»을 켜 주세요.",
        pageId, commandPath: path, field: { testId: "craft-shop-all-recipes" },
      });
      command.recipeIds?.forEach((id) => require("reference.recipe.missing", "제작 공방 제작법", id, refs.recipes));
      return;
    case "applyItemUpgrade":
      require("reference.upgrade.missing", "업그레이드", command.upgradeId, refs.upgrades);
      if (command.resultVariableId !== undefined) require("reference.variable.missing", "결과 변수", command.resultVariableId, refs.variables);
      return;
    case "equipTool": require("reference.item.missing", "도구 아이템", command.itemId, refs.items, true); return;
    case "getFriendship": require("reference.variable.missing", "호감도 저장 변수", command.variableId, refs.variables); return;
    case "changeFactionStance":
      requireReference(
        issues,
        pageId,
        "reference.faction.missing",
        "진영 A",
        command.a,
        refs.factions,
        { testId: "event-command-faction-a" },
        path,
      );
      requireReference(
        issues,
        pageId,
        "reference.faction.missing",
        "진영 B",
        command.b,
        refs.factions,
        { testId: "event-command-faction-b" },
        path,
      );
      return;
    case "giveMonster": require("reference.species.missing", "몬스터 종", command.speciesId, refs.species); return;
    case "evolveMonster": require("reference.species.missing", "진화 대상 종", command.toSpeciesId, refs.species, true); return;
    case "tradeMonster":
      require("reference.species.missing", "내줄 몬스터 종", command.fromSpeciesId, refs.species);
      require("reference.species.missing", "받을 몬스터 종", command.toSpeciesId, refs.species);
      return;
    case "setDifficulty": require("reference.difficulty.missing", "난이도", command.difficultyId, refs.difficulties); return;
    case "addFollower":
      require("reference.actor.missing", "동료 배우", command.actorId, refs.actors, true);
      require("reference.resource.missing", "동료 그래픽", command.graphic?.sprite?.id, refs.resources, true);
      return;
    case "addLight":
      if (typeof command.source.at === "object") {
        if ("eventId" in command.source.at) {
          require("reference.event.missing", "빛 위치 이벤트", command.source.at.eventId, refs.events, true);
        } else {
          validateMapPosition(
            project,
            mapId,
            command.source.at.x,
            command.source.at.y,
            pageId,
            path,
            "빛 위치",
            issues,
            { testId: "add-light-x-input" },
          );
        }
      }
      return;
    case "showAnimation":
      if (!isBuiltinFieldFxId(command.animationId)) require("reference.animation.missing", "전투 애니메이션", command.animationId, refs.animations);
      if (typeof command.target === "object") {
        if ("eventId" in command.target) {
          require("reference.event.missing", "애니메이션 대상 이벤트", command.target.eventId, refs.events, true);
        } else {
          validateMapPosition(
            project,
            mapId,
            command.target.x,
            command.target.y,
            pageId,
            path,
            "애니메이션 대상 위치",
            issues,
            { testId: "show-animation-x-input" },
          );
        }
      }
      return;
    case "showEmote":
      if (typeof command.target === "object") {
        require("reference.event.missing", "이모트 대상 이벤트", command.target.eventId, refs.events, true);
      }
      return;
    case "floatingText":
    case "speechBubble":
      if (typeof command.target === "object" && "eventId" in command.target) {
        require("reference.event.missing", "문구 대상 이벤트", command.target.eventId, refs.events, true);
      }
      return;
    case "pushPullObject":
      if (command.targetEventId) {
        require("reference.event.missing", "밀기 대상 이벤트", command.targetEventId, refs.events, true);
      }
      if (command.successSwitchId) {
        require("reference.switch.missing", "성공 스위치", command.successSwitchId, refs.switches, true);
      }
      if (command.goalSwitchId) {
        require("reference.switch.missing", "목표 안착 스위치", command.goalSwitchId, refs.switches, true);
      }
      return;
    case "inputText":
      if (command.cancelSwitchId) {
        require("reference.switch.missing", "취소 스위치", command.cancelSwitchId, refs.switches, true);
      }
      return;
    case "actionGauge":
      if (command.resultSwitchId) {
        require("reference.switch.missing", "게이지 결과 스위치", command.resultSwitchId, refs.switches, true);
      }
      return;
    case "setStringVariable":
    case "readDocument":
    case "locationBanner":
    case "impactFrame":
    case "bossIntroCard":
    case "scrollingText":
      return;
    case "inspectHotspot":
      if (command.completedSwitchId) {
        require("reference.switch.missing", "조사 완료 스위치", command.completedSwitchId, refs.switches, true);
      }
      for (const spot of command.hotspots) {
        if (spot.switchId) {
          require("reference.switch.missing", "단서 스위치", spot.switchId, refs.switches, true);
        }
      }
      return;
    case "combinationLock":
      if (command.successSwitchId) {
        require("reference.switch.missing", "자물쇠 성공 스위치", command.successSwitchId, refs.switches, true);
      }
      return;
    case "characterLeap":
      if (typeof command.target === "object" && command.target.eventId) {
        require("reference.event.missing", "도약 대상 이벤트", command.target.eventId, refs.events, true);
      }
      return;
    case "throwProjectile":
      if (typeof command.from === "object" && command.from.eventId) {
        require("reference.event.missing", "투사체 발사 이벤트", command.from.eventId, refs.events, true);
      }
      if (typeof command.to === "object" && "eventId" in command.to && command.to.eventId) {
        require("reference.event.missing", "투사체 착탄 이벤트", command.to.eventId, refs.events, true);
      }
      if (command.hitSwitchId) {
        require("reference.switch.missing", "투사체 명중 스위치", command.hitSwitchId, refs.switches, true);
      }
      return;
    case "toastNotification":
      if (command.grantItemId) {
        require("reference.item.missing", "토스트 지급 아이템", command.grantItemId, refs.inventoryItems, true);
      }
      return;
    case "radialChoiceWheel":
      require("reference.variable.missing", "선택 결과 변수", command.variableId, refs.variables);
      return;
    case "visionCone":
      if (command.targetEventId) {
        require("reference.event.missing", "시야각 경비 이벤트", command.targetEventId, refs.events, true);
      }
      if (command.detectedSwitchId) {
        require("reference.switch.missing", "시야 발각 스위치", command.detectedSwitchId, refs.switches, true);
      }
      return;
    case "crisisCountdown":
      if (command.expireSwitchId) {
        require("reference.switch.missing", "카운트다운 만료 스위치", command.expireSwitchId, refs.switches, true);
      }
      return;
    case "showPicture": {
      // "actor:<배우 ID>" 는 그 배우의 걷기 그림 — 리소스 대신 배우를 확인한다.
      const pictureActor = actorPictureActorId(command.resourceId);
      if (pictureActor) require("reference.actor.missing", "그림 배우", pictureActor, refs.actors);
      else require("reference.resource.missing", "그림 리소스", command.resourceId, refs.resources);
      return;
    }
    case "playAudio": require("reference.resource.missing", "오디오 리소스", command.resourceId, refs.resources); return;
    // 동영상도 그림·오디오와 같은 기준이다 — 미지정·없는 리소스는 둘 다 오류로 말한다.
    case "playMovie": require("reference.resource.missing", "동영상 리소스", command.resourceId, refs.resources); return;
    case "shop": {
      if (command.itemIds.length === 0 && (command.stock?.length ?? 0) === 0) {
        issues.push({
          severity: "error",
          code: "shop.items.empty",
          message: "상점에 팔 아이템이 하나도 없어요.",
          pageId,
          commandPath: path,
        });
      }
      // 상점 카탈로그·로드 검증과 같이 아이템+장비를 판다. items만 보면 무기점이 전부 «찾을 수 없음»이다.
      command.itemIds.forEach((id) => require("reference.item.missing", "상점 아이템", id, refs.inventoryItems));
      command.stock?.forEach((entry) => require("reference.item.missing", "상점 재고 아이템", entry.itemId, refs.inventoryItems));
      if (command.stock) {
        const idSet = new Set(command.itemIds);
        for (const entry of command.stock) {
          if (!idSet.has(entry.itemId)) {
            issues.push({
              severity: "warning",
              code: "shop.stock.orphan",
              message: `재고에 넣은 '${entry.itemId}'${josa(entry.itemId, "이/가")} 상점 판매 목록에는 없어요.`,
              pageId,
              commandPath: path,
            });
          }
        }
      }
      return;
    }
    case "m2Command": {
      const entry = validateM2CommandReferences(command, pageId, path, refs, issues);
      if (entry) validateM2CommandCoordinates(project, mapId, command, pageId, path, entry, issues);
      return;
    }
    case "triggerEnding": require("reference.ending.missing", "엔딩", command.endingId, refs.endings, true); return;
    case "spawnFieldEnemy":
      require("reference.troop.missing", "필드 적 그룹", command.spawn.troopId, refs.troops);
      require("reference.switch.missing", "필드 적 처치 스위치", command.spawn.onKillSwitchId, refs.switches, true);
      require("reference.resource.missing", "필드 적 그래픽", command.spawn.graphic?.sprite?.id, refs.resources, true);
      validateMapRect(project, mapId, command.spawn.area, pageId, path, "필드 적 생성 영역", issues);
      return;
    case "choices":
      command.options.forEach((option) => {
        if (option.showWhen) validateForkCondition(option.showWhen, pageId, refs, issues, path, [], mapId);
        if (option.enableWhen) validateForkCondition(option.enableWhen, pageId, refs, issues, path, [], mapId);
      });
      return;
    case "inn":
      if (typeof command.price !== "number") {
        require("reference.variable.missing", "여관 요금 변수", command.price.id, refs.variables);
      }
      return;
    case "text":
    case "label":
    case "gotoLabel":
    case "loop":
    case "breakLoop":
    case "timer":
    case "advanceTime":
    case "advanceCropGrowth":
    case "setTime":
    case "sleepUntilMorning":
    case "moveMonster":
    case "openChest":
    case "changeFriendship":
    case "setRelationship":
    case "removeFollower":
    case "setLighting":
    case "removeLight":
    case "setWeather":
    case "erasePicture":
    case "stopAudio":
    case "cutsceneControl":
    case "displayTextSettings":
    case "checkpointSave":
    case "openSaveMenu":
    case "despawnFieldEnemy":
    case "tacticsBattle":
    case "runControl":
    case "ending":
    case "returnToTitle":
    case "setFlag":
    case "setSelfSwitch":
    case "storeParty":
    case "recallParty":
    case "removeMonster":
    case "fuseMonsters":
    // 스크립트의 참조는 저장 때 뽑은 effects 로 스크립트 분석기(src/editor/script/analyze.ts)가 본다.
    case "script":
    case "pluginCommand":
      return;
  }
  const exhaustive: never = command;
  void exhaustive;
}

type M2ReferenceRule = {
  readonly code: string;
  readonly label: string;
  readonly known: (refs: ReferenceSets) => ReadonlySet<string>;
};

const M2_REFERENCE_RULES: Readonly<Record<string, M2ReferenceRule>> = {
  actorId: { code: "reference.actor.missing", label: "M2 배우", known: (refs) => refs.actors },
  animationId: { code: "reference.animation.missing", label: "M2 애니메이션", known: (refs) => refs.animations },
  eventA: { code: "reference.event.missing", label: "M2 이벤트 A", known: (refs) => refs.events },
  eventB: { code: "reference.event.missing", label: "M2 이벤트 B", known: (refs) => refs.events },
  eventId: { code: "reference.event.missing", label: "M2 이벤트", known: (refs) => refs.events },
  itemId: { code: "reference.item.missing", label: "M2 아이템", known: (refs) => refs.items },
  mapId: { code: "reference.map.missing", label: "M2 맵", known: (refs) => refs.maps },
  mapVariableId: { code: "reference.variable.missing", label: "M2 맵 변수", known: (refs) => refs.variables },
  prefabId: { code: "reference.event.missing", label: "M2 생성 원본 이벤트", known: (refs) => refs.eventTemplates },
  // OPRN-OUT-013 결과 계약. 넣지 않는 것이 기본이지만, 넣었다면 실재해야 한다.
  resultSwitchId: { code: "reference.switch.missing", label: "M2 결과 스위치", known: (refs) => refs.switches },
  resultVariableId: { code: "reference.variable.missing", label: "M2 결과 변수", known: (refs) => refs.variables },
  resourceId: { code: "reference.resource.missing", label: "M2 리소스", known: (refs) => refs.resources },
  skillId: { code: "reference.skill.missing", label: "M2 스킬", known: (refs) => refs.skills },
  switchId: { code: "reference.switch.missing", label: "M2 스위치", known: (refs) => refs.switches },
  troopId: { code: "reference.troop.missing", label: "M2 적 그룹", known: (refs) => refs.troops },
  valueVariableId: { code: "reference.variable.missing", label: "M2 값 변수", known: (refs) => refs.variables },
  variableId: { code: "reference.variable.missing", label: "M2 변수", known: (refs) => refs.variables },
  xVariableId: { code: "reference.variable.missing", label: "M2 X 변수", known: (refs) => refs.variables },
  yVariableId: { code: "reference.variable.missing", label: "M2 Y 변수", known: (refs) => refs.variables },
};

const M2_ACTOR_TARGET_REQUIRED_IDS = new Set([
  "m2-022-change-actor-name",
  "m2-023-change-actor-nickname",
  "m2-024-change-actor-graphic",
  "m2-025-change-actor-faceset",
  "m2-091-change-actor-class",
]);

function validateM2CommandReferences(
  command: Extract<Command, { kind: "m2Command" }>,
  pageId: string,
  commandPath: readonly number[],
  refs: ReferenceSets,
  issues: EventDraftIssue[],
): M2CatalogEntry | undefined {
  const entry = m2CommandById(command.commandId);
  if (!entry) return undefined;
  if (M2_ACTOR_TARGET_REQUIRED_IDS.has(command.commandId) && !String(m2FieldValue(command, entry, "target")).trim()) {
    issues.push({
      severity: "warning",
      code: "m2.required.empty",
      message: `${entry.label}에서 바꿀 주인공을 아직 고르지 않았어요.`,
      pageId,
      commandPath: [...commandPath],
      field: m2ReferenceField(entry.title, "target"),
    });
  }
  if (command.commandId === "m2-091-change-actor-class" && !String(m2FieldValue(command, entry, "value")).trim()) {
    issues.push({
      severity: "warning",
      code: "m2.required.empty",
      message: `${entry.label}에서 바꿀 직업을 아직 고르지 않았어요.`,
      pageId,
      commandPath: [...commandPath],
      field: m2ReferenceField(entry.title, "value"),
    });
  }
  for (const field of entry.fields) {
    const rule = M2_REFERENCE_RULES[field.key];
    if (!rule || !m2ReferenceFieldApplies(command, entry, field.key)) continue;
    const value = m2FieldValue(command, entry, field.key);
    requireReference(
      issues,
      pageId,
      rule.code,
      rule.label,
      typeof value === "string" ? value : String(value),
      rule.known(refs),
      m2ReferenceField(entry.title, field.key),
      commandPath,
    );
  }
  return entry;
}

function m2ReferenceFieldApplies(
  command: Extract<Command, { kind: "m2Command" }>,
  entry: M2CatalogEntry,
  fieldKey: string,
): boolean {
  const value = String(m2FieldValue(command, entry, fieldKey)).trim();
  if (fieldKey === "valueVariableId") {
    return String(m2FieldValue(command, entry, "valueSource")) === "variable";
  }
  // OPRN-OUT-013: 좌표 변수는 그 축이 「변수」일 때만 참조다. 고정 좌표 명령의
  // 빈 변수 칸을 「없는 변수」로 신고하면 옛 프로젝트가 전부 빨간불이 된다.
  if (fieldKey === "xVariableId" || fieldKey === "yVariableId") {
    const axis = fieldKey === "xVariableId" ? "x" : "y";
    // 소스 키가 없는 명령(Move to Variable Location)은 예전대로 항상 필수 참조다 —
    // 빈 칸도 계속 신고해야 한다. 새 규칙은 소스를 선언한 명령에만 적용한다.
    if (!entry.fields.some((field) => field.key === `${axis}Source`)) return true;
    return coordinateAxisSpec(command.fields, axis).source === "variable";
  }
  // 결과 기록처는 선택이다 — 비워 두는 것이 기본이고, 값이 있을 때만 실재를 따진다.
  if (fieldKey === "resultVariableId" || fieldKey === "resultSwitchId") return value.length > 0;
  // 시스템 BGM·효과음 바꾸기의 빈 소리는 뜻이 있다 — 「기본으로 되돌리기(reset)」·「무음 큐」. 옛 저장 모양({slot, value})은 소리를 value 에 둔다.
  // 빈 칸을 「리소스가 선택되지 않았습니다」로 막으면 명령 설정 창의 확인이 막혔다(#5023 뒤 commandEditModalPreview 세 시험).
  if ((command.commandId === "m2-027-change-system-bgm" || command.commandId === "m2-028-change-system-se") && fieldKey === "resourceId") return value.length > 0;
  if (entry.title === "Spawn Event") {
    if (fieldKey === "eventId") return false;
    if (fieldKey === "mapId") return value.length > 0;
  }
  if (entry.title === "Remove Event" && fieldKey === "eventId") {
    // The blank value means the currently running event, and an explicit value
    // may identify an event created earlier by Spawn Event rather than project data.
    return false;
  }
  if (entry.title === "Swap Event Location" && (fieldKey === "eventA" || fieldKey === "eventB") && value === "this-event") {
    return false;
  }
  if (entry.title === "Region Trigger" && (fieldKey === "eventId" || fieldKey === "switchId")) {
    return value.length > 0;
  }
  // 시스템 BGM·SE 의 빈 소리는 「무음」 또는 「기본값으로 되돌리기」다. 옛 { slot, value } 형식은 resourceId 칸이 없다.
  if ((entry.title === "Change System BGM" || entry.title === "Change System SE") && fieldKey === "resourceId") {
    return value.length > 0;
  }
  return true;
}

function m2FieldValue(
  command: Extract<Command, { kind: "m2Command" }>,
  entry: M2CatalogEntry,
  fieldKey: string,
): string | number | boolean {
  return command.fields[fieldKey]
    ?? entry.fields.find((field) => field.key === fieldKey)?.defaultValue
    ?? "";
}

const M2_CURRENT_MAP_POSITION_TITLES = new Set([
  "Get Terrain ID",
  "Get Event ID",
  "Change Tile",
  "Pathfind Move",
]);

function m2UsesCurrentMapPosition(
  command: Extract<Command, { kind: "m2Command" }>,
  entry: M2CatalogEntry,
  x: number,
  y: number,
): boolean {
  if (M2_CURRENT_MAP_POSITION_TITLES.has(entry.title)) return true;
  if (entry.title !== "Camera Control") return false;

  const target = String(m2FieldValue(command, entry, "target"));
  if (target === "screen" || target === "position" || target === "fixed") return true;

  const authoredMode = String(m2FieldValue(command, entry, "mode"));
  const panMode = !["follow", "lock", "fixed", "return", "restore", "followPlayer"].includes(authoredMode);
  const hasEventTarget = Object.prototype.hasOwnProperty.call(command.fields, "targetEventId")
    || Object.prototype.hasOwnProperty.call(command.fields, "eventId");
  return panMode && (x !== 0 || y !== 0) && !hasEventTarget;
}

function validateM2CommandCoordinates(
  project: Project,
  currentMapId: MapId,
  command: Extract<Command, { kind: "m2Command" }>,
  pageId: string,
  commandPath: readonly number[],
  entry: M2CatalogEntry,
  issues: EventDraftIssue[],
): void {
  const fieldKeys = new Set(entry.fields.map((field) => field.key));
  if (!fieldKeys.has("x") || !fieldKeys.has("y")) return;
  // OPRN-OUT-013: 좌표 소스를 갖는 명령은 축별로 판정이 다르다. 고정 축은 지금
  // 범위까지 재고, 변수 축은 「런타상 전에 알 수 있는 것」만 — 변수를 골랐는가 —
  // 재다. 유효한 변수 참조의 장래 값은 어느 정적 검사로도 알 수 없다.
  if (fieldKeys.has("xSource") || fieldKeys.has("ySource")) {
    validateCoordinateSourceAxes(project, currentMapId, command, pageId, commandPath, entry, issues);
    return;
  }
  const x = Number(m2FieldValue(command, entry, "x"));
  const y = Number(m2FieldValue(command, entry, "y"));
  if (fieldKeys.has("mapId")) {
    const authoredMapId = String(m2FieldValue(command, entry, "mapId")).trim();
    const destinationMapId = entry.title === "Spawn Event" && !authoredMapId
      ? currentMapId
      : authoredMapId;
    validateMapPosition(
      project,
      destinationMapId,
      x,
      y,
      pageId,
      commandPath,
      `${entry.label} 위치`,
      issues,
      m2ReferenceField(entry.title, "x"),
    );
    return;
  }
  if (m2UsesCurrentMapPosition(command, entry, x, y)) {
    validateMapPosition(
      project,
      currentMapId,
      x,
      y,
      pageId,
      commandPath,
      `${entry.label} 위치`,
      issues,
      m2ReferenceField(entry.title, "x"),
    );
  }
}

/**
 * 고정/변수 좌표 명령의 자작 시점 진단 (OPRN-OUT-013).
 *
 * 단종으로 고정인 두 축만 지도 범위를 재다 — 한 축이라도 변수면 목적지가
 * 런타상에만 정해지므로 있지도 않는 사습을 단정하면 안 된다. 그래도 고정값
 * 자체가 정수·양수가 아니거나 변수 칸을 비워둔 것은 지금 잡을 수 있다.
 */
function validateCoordinateSourceAxes(
  project: Project,
  currentMapId: MapId,
  command: Extract<Command, { kind: "m2Command" }>,
  pageId: string,
  commandPath: readonly number[],
  entry: M2CatalogEntry,
  issues: EventDraftIssue[],
): void {
  const specs = { x: coordinateAxisSpec(command.fields, "x"), y: coordinateAxisSpec(command.fields, "y") };
  for (const axis of ["x", "y"] as const) {
    const spec = specs[axis];
    if (spec.source === "variable") {
      if (!spec.variableId) {
        issues.push({
          severity: "error",
          code: "m2.coordinate.variable.unselected",
          message: `${entry.label}의 ${axis.toUpperCase()} 위치를 변수로 쓰려면 어떤 변수인지 골라 주세요.`,
          pageId,
          commandPath: [...commandPath],
          field: m2ReferenceField(entry.title, `${axis}VariableId`),
        });
      }
      continue;
    }
    // 고정값은 런타임과 **같은** 해석기를 쓴다. 사사오입·소수·음수 판정이 달라지지 않는다.
    const resolved = resolveCoordinateAxis(spec, () => undefined);
    if (resolved.ok) continue;
    issues.push({
      severity: "error",
      code: "m2.coordinate.fixed.invalid",
      message: `${entry.label}의 ${axis.toUpperCase()} 위치가 올바른 칸 번호가 아니에요(${COORDINATE_FAILURE_LABELS[resolved.reason]}).`,
      pageId,
      commandPath: [...commandPath],
      field: m2ReferenceField(entry.title, axis),
    });
  }
  if (specs.x.source !== "fixed" || specs.y.source !== "fixed") return;
  validateMapPosition(
    project,
    currentMapId,
    specs.x.fixedValue,
    specs.y.fixedValue,
    pageId,
    commandPath,
    `${entry.label} 위치`,
    issues,
    m2ReferenceField(entry.title, "x"),
  );
}

function validateMapPosition(
  project: Project,
  mapId: MapId,
  x: number,
  y: number,
  pageId: string,
  commandPath: readonly number[] | undefined,
  label: string,
  issues: EventDraftIssue[],
  field?: EventDraftFieldLocator,
): void {
  const map = project.maps[mapId];
  if (!map) return;
  if (Number.isInteger(x) && Number.isInteger(y) && x >= 0 && y >= 0 && x < map.width && y < map.height) return;
  const positionField = field && Number.isInteger(x) && x >= 0 && x < map.width
    ? { ...field, testId: field.testId.replace(/-x(?=-|$)/u, "-y") } : field;
  issues.push({
    severity: "error",
    code: "map.position.out-of-bounds",
    message: `${label} (${x}, ${y})가 '${map.name}' 맵 바깥이에요.`,
    pageId,
    ...(commandPath ? { commandPath: [...commandPath] } : {}),
    ...(positionField ? { field: positionField } : {}),
  });
}

function validateMapRect(
  project: Project,
  mapId: MapId,
  rect: Readonly<{ x: number; y: number; w: number; h: number }>,
  pageId: string,
  commandPath: readonly number[] | undefined,
  label: string,
  issues: EventDraftIssue[],
): void {
  const map = project.maps[mapId];
  if (!map) return;
  const valid = Number.isInteger(rect.x)
    && Number.isInteger(rect.y)
    && Number.isInteger(rect.w)
    && Number.isInteger(rect.h)
    && rect.x >= 0
    && rect.y >= 0
    && rect.w > 0
    && rect.h > 0
    && rect.x + rect.w <= map.width
    && rect.y + rect.h <= map.height;
  if (valid) return;
  const invalidField = !Number.isInteger(rect.x) || rect.x < 0 || rect.x >= map.width ? "x"
    : !Number.isInteger(rect.y) || rect.y < 0 || rect.y >= map.height ? "y"
    : !Number.isInteger(rect.w) || rect.w <= 0 || rect.x + rect.w > map.width ? "w" : "h";
  issues.push({
    severity: "error",
    code: "map.area.out-of-bounds",
    message: `${label} (${rect.x}, ${rect.y}, ${rect.w}, ${rect.h})가 '${map.name}' 맵 바깥으로 삐져나왔어요.`,
    pageId,
    field: { testId: `event-command-spawn-area-${invalidField}` },
    ...(commandPath ? { commandPath: [...commandPath] } : {}),
  });
}

function validateMoveRoute(
  project: Project,
  route: MoveRoute | undefined,
  pageId: string,
  commandPath: readonly number[] | undefined,
  refs: ReferenceSets,
  issues: EventDraftIssue[],
  field?: EventDraftFieldLocator,
): void {
  for (const [index, move] of (route?.moves ?? []).entries()) {
    const pageField = (testId: string): EventDraftFieldLocator => field?.testId === "event-page-custom-route"
      ? { testId, openTestId: field.testId, scopeTestId: "event-page-move-route-dialog", selectTestId: `event-page-move-route-command-${index + 1}` }
      : field ?? { testId: `move-route-command-${index + 1}`, selectBeforeFocus: true };
    if (move.kind === "setSwitch") {
      requireReference(issues, pageId, "reference.switch.missing", "이동 경로 스위치", move.switchId, refs.switches, pageField("event-page-move-route-switch-id"), commandPath);
    }
    if (move.kind === "changeGraphic") {
      requireReference(issues, pageId, "reference.resource.missing", "이동 경로 그래픽", move.spriteId, refs.resources, pageField("event-page-move-route-graphic-id"), commandPath);
    }
    if (move.kind === "npcTransfer") {
      requireReference(issues, pageId, "reference.map.missing", "이동 경로 목적지 맵", move.mapId, refs.maps, pageField("event-page-move-route-npc-target-map"), commandPath);
      validateMapPosition(project, move.mapId, move.x, move.y, pageId, commandPath, "이동 경로 목적지", issues, pageField("event-page-move-route-npc-target-x"));
    }
    if (move.kind === "playSe") {
      requireReference(issues, pageId, "reference.resource.missing", "이동 경로 효과음", move.resourceId, refs.resources, pageField("event-page-move-route-sound-id"), commandPath);
    }
    if ((move.kind === "approach" || move.kind === "turnToward" || move.kind === "exitVia" || move.kind === "enterVia") && move.target && !["@player", "player", "@this", "this-event"].includes(move.target)) {
      const what = move.kind === "approach" ? "다가갈 대상 이벤트" : move.kind === "turnToward" ? "바라볼 대상 이벤트" : "드나들 문 이벤트";
      requireReference(issues, pageId, "reference.event.missing", what, move.target, refs.events, pageField("event-page-move-route-stage-target"), commandPath);
    }
  }
}

const REFERENCE_LABEL_DISPLAY: Readonly<Record<string, string>> = {
  "배우": "주인공",
  "동료 배우": "동료",
  "그림 배우": "주인공",
  "그래픽 리소스": "캐릭터 그림",
  "얼굴 리소스": "얼굴 그림",
  "그림 리소스": "그림",
  "오디오 리소스": "소리",
  "동영상 리소스": "동영상",
  "변수 피연산자": "계산에 쓰는 변수",
  "M2 배우": "주인공",
  "M2 애니메이션": "애니메이션",
  "M2 이벤트 A": "이벤트 A",
  "M2 이벤트 B": "이벤트 B",
  "M2 이벤트": "이벤트",
  "M2 아이템": "아이템",
  "M2 맵": "맵",
  "M2 맵 변수": "맵 변수",
  "M2 생성 원본 이벤트": "원본 이벤트",
  "M2 결과 스위치": "결과 스위치",
  "M2 결과 변수": "결과 변수",
  "M2 리소스": "그림·소리",
  "M2 스킬": "스킬",
  "M2 스위치": "스위치",
  "M2 적 그룹": "적 그룹",
  "M2 값 변수": "값 변수",
  "M2 변수": "변수",
  "M2 X 변수": "X 위치 변수",
  "M2 Y 변수": "Y 위치 변수",
};

function requireReference(
  issues: EventDraftIssue[],
  pageId: string,
  code: string,
  label: string,
  id: string,
  known: ReadonlySet<string>,
  field?: EventDraftFieldLocator,
  commandPath?: readonly number[],
): void {
  if (id.trim() && known.has(id)) return;
  // label 은 칸 위치 표(commandReferenceField)의 열쇠다. 화면 말은 여기서만 바꾼다(폼은 「주인공」).
  const shown = REFERENCE_LABEL_DISPLAY[label] ?? label;
  issues.push({
    severity: "error",
    code,
    message: id.trim()
      ? `고른 ${shown}('${id}')${josa(id, "을/를")} 찾을 수 없어요.`
      : `${withJosa(shown, "이/가")} 아직 선택되지 않았어요.`,
    pageId,
    ...(commandPath ? { commandPath: [...commandPath] } : {}),
    ...(field ? { field } : {}),
  });
}

function walkCommands(commands: readonly Command[], containerPath: readonly number[] = []): CommandVisit[] {
  const visits: CommandVisit[] = [];
  commands.forEach((command, index) => {
    const path = [...containerPath, index];
    visits.push({ command, path });
    for (const branch of commandBranches(command)) {
      visits.push(...walkCommands(branch.commands, [...path, branch.branchIndex]));
    }
  });
  return visits;
}

/**
 * 분기 열거는 `./eventCommandBranches` 가 정본이다. 얇은 어댑터로 두는 이유: 예전에 이
 * 함수가 자기 목록을 들고 상점 실패 분기를 빠뜨려, 그 안의 검증 문제를 아예 못 봤다.
 */
function commandBranches(command: Command): readonly { readonly branchIndex: number; readonly commands: readonly Command[] }[] {
  return eventCommandBranches(command).map((branch) => ({ branchIndex: branch.branchIndex, commands: branch.commands }));
}

function commandHasEffect(command: Command): boolean {
  if (command.kind === "label" || command.kind === "breakLoop") return false;
  if (command.kind === "text") return textBodyOf(command).trim().length > 0;
  if (command.kind === "m2Command" && command.commandId.endsWith("comment")) return false;
  if (command.kind === "loop") return command.body.some(commandHasEffect);
  if (command.kind === "fork") return command.then.some(commandHasEffect) || (command.else?.some(commandHasEffect) ?? false);
  if (command.kind === "chance") return command.branches.some((branch) => branch.then.some(commandHasEffect));
  return true;
}
