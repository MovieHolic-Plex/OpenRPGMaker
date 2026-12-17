// 조수 v2 출하 기본값 채우기 — 싼 모델이 끝내 못 고쳐 출하가 막히거나 경고만 남는 출하 검사 여섯(2026-10-29 vm1 측정):
import { blueprintPlaceName } from "@/project/blueprintAssembly";
import { endingClosing } from "@/project/gameBlueprint";
import type { Project } from "@/project/types";
import { editorDefaultsLeft, endingClosureProblems, endingConditionsUnset, emptySparkles, selfLoopTransfers, silentLockedExits, writtenStateIds } from "../judge/shipChecks";
import { uiLookFacts } from "@/project/uiLook";
import { strayStepCopies } from "./blueprint";
import { offArtEntrances } from "../judge/discoverability";
import { lateStartObjective, repeatingStartObjectives } from "../judge/objectivePlan";
import { normalizeGameOverSettings } from "@/project/cinematicSettings";
import { isUntouchedDefaultOpening } from "@/project/defaults/defaultOpeningSequence";
import { isPassable } from "@/project/collision";
import { fieldMenu, storyFieldMenu } from "@/project/fieldMenu";
import { syncMenuFeatures, syncMenuUiStyle } from "@/project/menuSystem";
import { FACTORY_HERO_ARMS } from "../genreDefaults";
import { fitGateLevelCurve, fitRouteLevelsToGates } from "./monsterRouteLevels";
import { fitRequiredBattlesToStarters } from "./monsterRequiredBattles";
import { equipMonsterCampaign } from "./monsterCampaignGifts";
import { beginFitBudget, enterFastFit, FitBudgetExceeded, rememberFitCache, restoreFitState, snapshotFitState } from "./monsterFitBudget";
import { redressHeroTwins } from "./heroTwins";
import { dedupeBossSpritesIn } from "./currentFoes";
import { applyThemeBackdrop } from "../place/placeTheme";
import { fillBattleSeCues } from "./shipBattleSe";
import { Obj, reconcileFieldHud, fillBattleBgm, fillBattleBackgrounds, fillEnemyHpLook, fillPartyLooks, fillPartyNames, fillUiLook, fillDialogueContainer, pruneUnusedFactoryDummies, reconcilePartyClassesAndExp } from "./shipLookDefaults";
import { moveEntrancesOntoArt, fillStaleObjectives, moveRepeatingStartObjective, pullBackStartObjective, fillGymArrivalObjectives, hasFinal, quietFieldGuides } from "./shipObjectiveDefaults";
import { endsAtMvp, MVP_REACHED_SWITCH } from "../judge/blueprintScale";

/** 출하 기본값을 채운다. 바꾼 항목 설명을 돌려준다(없으면 빈 배열). task 는 실행 지시문(앞선 요청 메모 포함). */
export function applyShipDefaults(project: Project, _task = project.gameBlueprint?.request ?? "", lookSeed = ""): string[] {
  const applied = applyLookDefaults(project, _task, lookSeed);
  if (offArtEntrances(project).length) applied.push(...moveEntrancesOntoArt(project));
  applied.push(...promoteBlockedTransfers(project));
  applied.push(...unblockDefeatedBossEvents(project));
  if (repeatingStartObjectives(project).length) applied.push(...moveRepeatingStartObjective(project));
  if (lateStartObjective(project)) applied.push(...pullBackStartObjective(project));
  applied.push(...fillStaleObjectives(project));
  applied.push(...fillGymArrivalObjectives(project));
  applied.push(...quietFieldGuides(project));
  // 레벨 맞춤 전에: 경험치 나누기·체육관 회복 지점(깎기보다 먼저 쓰는 수단).
  applied.push(...equipMonsterCampaign(project));
  // 곡선 → 스타터 맞춤(선물 동료·기술·깎기)을 바뀌는 것이 없을 때까지(최대 3바퀴). 선물 동료가 생기면 다음 바퀴 곡선이 관문을 더 올릴 수 있다 —
  // 한 바퀴만 돌면 두 번째 끝맺음이 관문을 또 올렸다(멱등 아님).
  // 맞춤은 시간 예산이 있다(monsterRouteLevels FIT_BUDGET_MS) — 모의전이 워커 이벤트 루프를 수백 초 막아 턴이 끊겼다(2026-11-09 monster).
  // 예산을 넘으면 거기서 멈추고 «미완» 을 한 줄로 남긴다(침묵 금지; 끝맺음 단계가 session.fitIncomplete 로 옮겨 최종 보고가 읽는다).
  beginFitBudget(project);
  // 바퀴마다 맞춤이 건드리는 부분(적·트룹·종 기술 레벨·맵 조우표·이벤트 — 시험으로 바꿨다 되돌리는 값, 선물 동료 splice 포함)을 먼저 떠 둔다.
  // 예산이 시험 한가운데서 터지면(대부분 그렇다) 되돌리기 코드를 건너뛰어 퇴짜 맞은 종·레벨이 출하된다(2026-11-09 ultrabrain 검토) —
  // 그래서 끊긴 바퀴는 통째로 버리고 «마지막으로 끝난 바퀴» 상태로 돌아간다. 그 바퀴까지의 applied 줄은 그대로 남는다.
  for (let round = 0; round < 3; round += 1) {
    // 싼 단계(관문 곡선 → 길 맞춤)는 예산 없이 끝까지 돌고 바로 확정한다(실측 gate 2.5초·route 5ms — 곡선은 맞는다).
    const cheap = [...fitGateLevelCurve(project), ...fitRouteLevelsToGates(project)];
    applied.push(...cheap);
    // 비싼 필수전투 단계(실측 174~343초, 전체의 80%)에만 시간 예산을 건다. 시험 한가운데서 터지면 이 단계만 되돌리고(싼 단계 결과는 남긴다),
    // 빠른 모드(표본 10)로 한 번 더 시도한다. 그래도 넘으면 이 단계만 버리고 «미완» 을 기록한다.
    let required: string[] = [];
    const snap = snapshotFitState(project);
    try { required = fitRequiredBattlesToStarters(project); }
    catch (error) {
      if (!(error instanceof FitBudgetExceeded)) throw error;
      restoreFitState(project, snap);
      enterFastFit(project);
      try { required = fitRequiredBattlesToStarters(project); applied.push(`필수 전투 맞춤: 정밀 모의전(40판)이 ${Math.round(error.spentMs / 1000)}초를 넘겨 빠른 모드(10판)로 다시 맞췄다`); }
      catch (again) {
        if (!(again instanceof FitBudgetExceeded)) throw again;
        restoreFitState(project, snap);
        // 앞 바퀴의 필수전투 맞춤이 이미 끝나 남아 있으면 «미완» 이 아니다(접두 줄은 finish 단계가 session.fitIncomplete 로 읽는다).
        if (round > 0) applied.push(`필수 전투 맞춤: ${round + 1}번째 바퀴는 시간이 모자라 버리고 앞 ${round}바퀴의 맞춤을 그대로 두었다`);
        else applied.push(`${again.message} — 필수 전투 맞춤을 ${round + 1}번째 바퀴에서 멈췄다(빠른 모드도 ${Math.round(again.spentMs / 1000)}초 넘음). 첫 관문 승률이 보정되지 않았을 수 있다`);
        break;
      }
    }
    applied.push(...required);
    if (!cheap.length && !required.length) break;
  }
  if (endingConditionsUnset(project).length) applied.push(...dropDeadEndingConditions(project));
  if (selfLoopTransfers(project).length) applied.push(...dropSelfLoopTransfers(project));
  if (emptySparkles(project).length) applied.push(...dropEmptySparkles(project));
  if (strayStepCopies(project).length) applied.push(...dropStrayStepCopies(project));
  if (silentLockedExits(project).length) applied.push(...explainLockedExits(project));
  applied.push(...(endsAtMvp(project, _task) ? endMvpAtLastStep(project) : attachEndingToLastStep(project)));
  applied.push(...wireRomanceDefaults(project, _task));
  // 목표 줄이 있는데 필드 HUD 가 「현재 목표」 줄을 숨기면 켠다(출하 검사 objective-missing — 2026-10-29 vm4 argon 탈출, 목표 글은 다 있었다).
  {
    const hud = project.system.fieldHud as { objective?: boolean } | undefined;
    if (hud && hud.objective === false && JSON.stringify(project.maps).includes('"surface":"objectiveChip"')) { hud.objective = true; applied.push("필드 HUD 「현재 목표」 줄 켬"); }
  }
  applied.push(...forkStackedEndingCalls(project));
  if (endingClosureProblems(project).length) applied.push(...fillEndingClosure(project));
  // 다음 끝맺음(체크포인트로 바뀜 새 프로젝트 객체)이 내용이 같으면 이 모의전 결과를 이어 쓴다 — 열쇠는 이 끝맺음을 마친 내용이다.
  rememberFitCache(project);
  return applied;
}

/**
 * 겉모습 기본값만 채운다 — 전투 곡·전투 배경·파티 모습/얼굴/이름·창 모양·게임 오버·전투 없는 게임의 전투 메뉴. 이벤트·목표·엔딩은 건드리지 않는다.
 * applyShipDefaults 의 앞부분이고, v1 조수(piAgentRuntime)도 게임 하나를 만드는 요청의 끝에서 부른다 — 실측(2026-11-05 gpt-only-game, Terra 혼자 v1):
 * 다섯 판 모두 엔딩까지 플레이되는데 전투 곡·전투 배경·게임 오버·창 모양이 편집기 기본으로 남았다(v2 끝맺음만 이것을 채웠다).
 */
export function applyLookDefaults(project: Project, story = "", lookSeed = ""): string[] {
  // 청사진 없는 v1 게임은 요청 글(story)을 이야기로 읽는다 — 제목만으로는 성별·장르를 못 고른다.
  const applied: string[] = [];
  // 커스텀 파티·적이 이미 저작됐다면 미사용 공장 더미(actor_hero·enemy_slime)를 먼저 정리해 후속 기본값 채우기가 더미에 낭비되지 않게 한다.
  applied.push(...pruneUnusedFactoryDummies(project));
  const left = new Set(editorDefaultsLeft(project).map((b) => b.id));
  if (left.has("battle-bgm")) applied.push(...fillBattleBgm(project, story));
  applied.push(...fillBattleSeCues(project));
  // 출하 검사는 맵 다섯 장까지만 이른다 — 전투가 나는 맵이 더 많으면 남은 맵이 런타임 짐작(실내 = 동굴 · 모르면 숲)으로 떨어지므로 다 채울 때까지 돈다.
  for (let round = 0; round < 40; round += 1) {
    const filled = fillBattleBackgrounds(project, editorDefaultsLeft(project).find((b) => b.id === "battle-background")?.evidence ?? "");
    if (!filled.length) break;
    applied.push(...filled);
  }
  // 탑다운 맵 폴백(battle-scenery-field)으로 남아 있지만 세계 테마에 전용 측면 전투 배경이 있는 맵은 승격한다(04 조선·06 사이버 등).
  for (const map of Object.values(project.maps)) {
    if (map.battleBackground === "battle-scenery-field") {
      const upgraded = applyThemeBackdrop(project, map.id);
      if (upgraded.note) applied.push(upgraded.note);
    }
  }
  // 보스가 잡몹과 동일한 전투 시트를 중복 사용하지 않도록 고유 보스 5×4 시트를 우선 배정한다(JRPG R4).
  applied.push(...dedupeBossSpritesIn(project));
  applied.push(...fillEnemyHpLook(project));
  if (left.has("hero-look") || left.has("party-faces")) applied.push(...fillPartyLooks(project, story));
  // 파티원 경험치 곡선 불균형(34배 차이)과 비-판타지·마법 동료의 기본 '전사'(class_hero) 오할당을 보정한다(JRPG R6 P1).
  applied.push(...reconcilePartyClassesAndExp(project));
  // 주인공의 모습이 정해진 뒤에야 알 수 있다 — 먼저 선 사람이 주인공과 같은 사람으로 보이면 그 사람을 다시 입힌다.
  applied.push(...redressHeroTwins(project));
  // 이름은 모습 뒤(고른 칩의 성별로 이름을 고른다), 엔딩 맺음 앞(맺음 글이 새 이름을 쓴다).
  if (left.has("party-names")) applied.push(...fillPartyNames(project, story));
  if (left.has("game-over")) applied.push(...fillGameOver(project, story));
  applied.push(...keepProgressOnDefeat(project));
  if (left.has("combat-leftovers")) applied.push(...clearCombatLeftovers(project));
  applied.push(...reconcileFieldHud(project));
  // UI 모습 한 벌은 HUD 구성 뒤에 — HUD 의 글꼴·판(껍질)을 그 구성 위에 입힌다. 열쇠는 게임 열쇠(조수 실행의 projectKey), 없으면 제목.
  applied.push(...fillUiLook(project, lookSeed || project.gameBlueprint?.title || project.meta.title || ""));
  applied.push(...fillDialogueContainer(project, story));
  // 와이드 논리 해상도 기본 승격: 320×240(4:3 필러박스·380px대 협소 시야) 대신 640×360(16:9, 1280×720 정확히 2배 정수 배율, 40×22.5타일) 적용.
  // 단, 저자가 명시적으로 playResolution을 지정했거나 포켓몬 휴대기 스킨 게임은 존중한다.
  if (project.system.playResolution === undefined && project.system.battleUiStyle !== "pokemon") {
    project.system.playResolution = { width: 640, height: 360 };
    applied.push("논리 해상도 → 640×360 (16:9 와이드 · 1280×720 2× 정수 배율)");
  }
  // 모델이 인맵 오프닝 컷신을 넣었거나 청사진 없이 맵을 지었는데 공장 출하 중세 왕국 오프닝이 그대로 남아 있으면 꺼서 현대/호러/SF 게임에 왕국 스틸이 새지 않게 한다.
  const opening = project.system.opening;
  if (opening?.enabled !== false && (isUntouchedDefaultOpening(opening, project.meta.title) || isUntouchedDefaultOpening(opening, "새 프로젝트"))) {
    const hasAuthoredIntro = Object.values(project.maps).some((m) =>
      (m.events ?? []).some((e) => (e.pages ?? []).some((p) => (p.trigger as { kind?: string } | undefined)?.kind === "auto" && (p.commands ?? []).length > 0)),
    );
    if (hasAuthoredIntro && !project.gameBlueprint) {
      project.system.opening = { ...opening, enabled: false, skippable: opening?.skippable ?? true, scenes: [] };
      applied.push("미교체 기본 왕국 오프닝을 끔(인맵 자동 컷신과 충돌·장르 누출 방지)");
    }
  }
  // 타이틀·오프닝 BGM이 공장 기본 중세곡(cc0-bgm-rtp-ttl-001 / cc0-bgm-rtp-flt-022) 그대로면 시작 맵의 맞춤 BGM으로 동기화한다.
  {
    const startMapBgm = project.maps[project.startMapId]?.bgm;
    const fallbackMapBgm = Object.values(project.maps).map((m) => m.bgm).find((b) => b?.mode === "custom" && !!b.resourceId && b.resourceId !== "cc0-bgm-rtp-ttl-001" && b.resourceId !== "cc0-bgm-rtp-flt-022");
    const chosenId = (startMapBgm?.mode === "custom" && startMapBgm.resourceId && startMapBgm.resourceId !== "cc0-bgm-rtp-ttl-001" && startMapBgm.resourceId !== "cc0-bgm-rtp-flt-022")
      ? startMapBgm.resourceId
      : fallbackMapBgm?.resourceId;
    if (chosenId) {
      const isFactory = (id: string | undefined): boolean => !id || id === "cc0-bgm-rtp-ttl-001" || id === "cc0-bgm-rtp-flt-022";
      if (project.system.titleScreen && isFactory(project.system.titleScreen.musicResourceId)) {
        project.system.titleScreen.musicResourceId = chosenId;
        applied.push(`타이틀 BGM → 시작 맵 맞춤 곡(${chosenId})으로 동기화`);
      }
      if (project.system.opening && isFactory(project.system.opening.musicResourceId)) {
        project.system.opening.musicResourceId = chosenId;
        applied.push(`오프닝 BGM → 시작 맵 맞춤 곡(${chosenId})으로 동기화`);
      }
    }
  }
  // 오너 결정(2026-11-04 · 2026-12-07): 작은 방도 1× 자연 배율로 가운데 배치한다 — 자동 cameraZoom=2 과대 확대 금지.
  // 제목 그림·엔딩 그림은 함수가 번들 스틸로 대신 깔지 않는다 — 출하 검사(title-image·ending-bg·ending-screen)가 막고 모델이 그림 단계에서 고르거나 만든다.
  return applied;
}

/**
 * 이름 붙은 triggerEnding 이 줄줄이 붙어 있으면(「평범」 엔딩 → 「혼자」 엔딩) 첫 호출만 돈다 — 이름 붙은 호출은 엔딩 조건을 보지 않고 그 엔딩으로 끝낸다
 * (selectEnding). 모델은 「호감이 되면 평범, 아니면 혼자」를 뜻했다. 앞 엔딩에 조건이 있으면 그 조건으로 가르는 fork 사슬로 바꾼다
 * (조건 없는 엔딩에서 사슬이 끝난다). 2026-10-29 standin romance 「다음 주에도, 단골손님」 뒤 「커피 한 잔의 거리」가 영영 안 열렸다.
 */
/**
 * 엔딩이 정의됐는데 어떤 명령도 엔딩을 부르지 않으면(출하 검사 no-ending-trigger) 청사진 마지막 단계 이벤트에 붙인다 —
 * 그 이벤트가 전투를 하면 승리 갈래 끝에, 아니면 첫 페이지 끝에. 조건 없는 엔딩을 먼저 고른다.
 * 왜(2026-10-29 vm4 argon jrpg): 마지막 단계가 마왕 전투였고 경로 짓기는 «전투가 든 이벤트라 다시 짓지 않음»으로 건너뛰어, 엔딩이 정의만 있고 끝낼 수 없었다.
 */
/**
 * 첫 판 MVP 는 엔딩·결말 이벤트를 만들지 않는다(2026-11-23 오너). 경로가 지은 엔딩 호출은 MVP 끝 스위치 켜기로 바꾸고 엔딩 정의를 걷는다.
 * 끝 스위치를 켜는 곳이 없으면 청사진 마지막 단계 이벤트(전투면 승리 뒤)에 붙인다 — 자동 플레이·측정이 여기까지 간다.
 */
export function endMvpAtLastStep(project: Project): string[] {
  const applied: string[] = [];
  const mark = { kind: "setSwitch", switchId: MVP_REACHED_SWITCH, value: true };
  let replaced = 0, marked = false;
  const swap = (node: unknown): void => {
    if (!node || typeof node !== "object") return;
    if (Array.isArray(node)) {
      for (let i = 0; i < node.length; i += 1) {
        const o = node[i] as Obj | undefined;
        if (o && (o.kind === "triggerEnding" || o.kind === "ending")) { node[i] = { ...mark }; replaced += 1; continue; }
        swap(o);
      }
      return;
    }
    const o = node as Obj;
    if (o.kind === "setSwitch" && o.switchId === MVP_REACHED_SWITCH) marked = true;
    Object.values(o).forEach(swap);
  };
  for (const map of Object.values(project.maps)) swap(map.events ?? []);
  swap(project.commonEvents ?? []);
  if (!project.switches.some((s) => s.id === MVP_REACHED_SWITCH)) project.switches.push({ id: MVP_REACHED_SWITCH, name: "첫 판(MVP) 끝 지점" });
  if (replaced) applied.push(`첫 판(MVP): 엔딩 호출 ${replaced}개를 끝 지점 스위치(${MVP_REACHED_SWITCH})로 바꿈`);
  if ((project.endings ?? []).length) { applied.push(`첫 판(MVP): 엔딩 정의 ${project.endings!.length}개를 걷음(MVP 는 엔딩을 만들지 않는다)`); project.endings = []; }
  if (!marked && !replaced) applied.push(...placeOnLastStep(project, mark, "첫 판(MVP) 끝 지점 스위치"));
  return applied;
}

function attachEndingToLastStep(project: Project): string[] {
  const endings = project.endings ?? [];
  const steps = project.gameBlueprint?.steps ?? [];
  if (!endings.length || !steps.length) return [];
  let calls = false;
  const scan = (node: unknown): void => {
    if (calls || !node || typeof node !== "object") return;
    if (Array.isArray(node)) { node.forEach(scan); return; }
    const o = node as Obj;
    if (o.kind === "triggerEnding" || o.kind === "ending") { calls = true; return; }
    if (o.kind === "script" && typeof o.source === "string" && /\btriggerEnding\s*\(/u.test(o.source)) { calls = true; return; }
    Object.values(o).forEach(scan);
  };
  for (const map of Object.values(project.maps)) scan(map.events ?? []);
  scan(project.commonEvents ?? []);
  if (calls) return [];
  const ending = endings.find((e) => !(e.conditions ?? []).length) ?? endings[0]!;
  return placeOnLastStep(project, { kind: "triggerEnding", endingId: ending.id }, `엔딩 「${ending.name}」`);
}

/** 명령 하나를 청사진 마지막 단계 이벤트에 붙인다 — 전투면 승리 갈래 끝에, 아니면 첫 페이지 끝에. */
function placeOnLastStep(project: Project, call: Obj, label: string): string[] {
  const steps = project.gameBlueprint?.steps ?? [];
  if (!steps.length) return [];
  const last = steps.at(-1)!;
  const place = Object.values(project.maps).find((m) => m.id === last.place || m.name === last.place);
  // 마지막 단계가 가리키는 장소 맵이 실제로 있으면 그 맵 안에서만 찾는다 — 맵 1의 같은 이름 NPC에 엔딩을 덮어씌우는 사고 방지(rom3-11).
  const maps = place ? [place] : Object.values(project.maps);
  let hit: { map: (typeof maps)[number]; event: NonNullable<(typeof maps)[number]["events"]>[number] } | undefined;
  for (const map of maps) {
    const event = (map.events ?? []).find((e) => e.id === last.event || e.name === last.event);
    if (event) { hit = { map, event }; break; }
  }
  if (!hit) return [];
  const isVictoryFork = (c: Obj) => c.kind === "fork" && (c.condition as Obj | undefined)?.kind === "battleResult" && (c.condition as Obj).result === "victory" && Array.isArray(c.then);
  for (const page of hit.event.pages ?? []) {
    const commands = page.commands as unknown as Obj[] | undefined;
    if (!Array.isArray(commands)) continue;
    const fork = commands.find(isVictoryFork);
    if (fork) { (fork.then as unknown[]).push(call); return [`${label}을 마지막 단계 「${hit.event.name ?? hit.event.id}」 승리 뒤에 붙임`]; }
    const battle = commands.find((c) => c.kind === "battleProcessing");
    if (battle) {
      if (battle.branchOnResult === true && Array.isArray(battle.victoryBranch)) (battle.victoryBranch as unknown[]).push(call);
      else commands.splice(commands.indexOf(battle) + 1, 0, { kind: "fork", condition: { kind: "battleResult", result: "victory" }, then: [call] });
      return [`${label}을 마지막 단계 「${hit.event.name ?? hit.event.id}」 승리 뒤에 붙임`];
    }
  }
  const first = hit.event.pages?.[0];
  if (!first || !Array.isArray(first.commands)) return [];
  (first.commands as unknown as Obj[]).push(call);
  return [`${label}을 마지막 단계 「${hit.event.name ?? hit.event.id}」 끝에 붙임`];
}

function forkStackedEndingCalls(project: Project): string[] {
  const endings = new Map((project.endings ?? []).map((e) => [e.id, e]));
  const out: string[] = [];
  const named = (c: unknown): string | undefined => {
    const o = c as Obj | undefined;
    return o && o.kind === "triggerEnding" && typeof o.endingId === "string" && endings.has(o.endingId) ? o.endingId : undefined;
  };
  const fixList = (list: unknown[], where: string): void => {
    for (let i = 0; i < list.length; i++) {
      const first = named(list[i]);
      if (!first) continue;
      let j = i + 1;
      while (j < list.length && named(list[j])) j++;
      const run = list.slice(i, j).map((c) => named(c)!);
      if (run.length < 2 || !(endings.get(first)!.conditions ?? []).length) continue;
      let chain: unknown[] = [{ kind: "triggerEnding", endingId: run[run.length - 1] }];
      for (const id of run.slice(0, -1).reverse()) {
        const conds = structuredClone(endings.get(id)!.conditions ?? []);
        chain = conds.length ? [{ kind: "fork", condition: conds.length === 1 ? conds[0] : { kind: "all", conditions: conds }, then: [{ kind: "triggerEnding", endingId: id }], else: chain }] : [{ kind: "triggerEnding", endingId: id }];
      }
      list.splice(i, run.length, ...chain);
      out.push(`${where}: 엔딩 ${run.map((id) => endings.get(id)!.name).join(" → ")} 를 조건으로 가름`);
    }
    for (const c of list) visit(c, where);
  };
  const visit = (node: unknown, where: string): void => {
    if (!node || typeof node !== "object") return;
    for (const v of Object.values(node as Obj)) {
      if (Array.isArray(v)) { if (v.some((x) => x && typeof x === "object" && "kind" in (x as Obj))) fixList(v, where); else for (const x of v) visit(x, where); }
      else if (v && typeof v === "object") visit(v, where);
    }
  };
  for (const map of Object.values(project.maps)) for (const event of map.events ?? []) for (const page of event.pages ?? []) {
    const commands = page.commands as unknown[] | undefined;
    if (Array.isArray(commands)) fixList(commands, `${map.name ?? map.id} ${event.name ?? event.id}`);
  }
  for (const common of (project.commonEvents ?? []) as unknown as Obj[]) {
    if (Array.isArray(common.commands)) fixList(common.commands as unknown[], `공통 ${String(common.name ?? common.id)}`);
  }
  return out;
}

/**
 * 전투 없는 게임의 전투 기본값(출하 검사 combat-leftovers 와 같은 판정): ESC 메뉴를 이야기용(configure_field_menu{preset:'story'} 와 같은 항목)으로 —
 * 저작한 메뉴가 있으면 스킬·장비·상태·진형·전투 기록 칸만 뺀다 — 하고, 파티의 공장 기본 무기·방어구(검·방패…)만 뺀다(고른 장비는 그대로).
 * 2026-10-29 standin magic·vm2 flash 추리: 전투 없는 게임 ESC 메뉴에 스킬·장비가, 주인공 손에 검·방패가 남았다.
 */
const COMBAT_MENU = new Set(["skills", "equipment", "status", "row", "formation", "battle-reports"]);
function clearCombatLeftovers(project: Project): string[] {
  const out: string[] = [];
  const authored = project.meta.oprnFieldMenu;
  const current = fieldMenu(project);
  const kept = current?.entries.filter((row) => !COMBAT_MENU.has(row.command)) ?? [];
  if (!current || kept.length !== current.entries.length) {
    const next = current && kept.length ? { version: 1 as const, entries: kept } : storyFieldMenu();
    project.meta.oprnFieldMenu = next;
    // 메뉴를 처음 저작하면 창 모양도 맞춘다 — 이미 고른 모양(메뉴 모양 기본값 journal·classic)은 그대로.
    if (!authored) syncMenuUiStyle(project, true, project.system.menuUiStyle && project.system.menuUiStyle !== "pixel" ? project.system.menuUiStyle : undefined);
    syncMenuFeatures(project, next);
    out.push(`ESC 메뉴 → ${next.entries.map((row) => row.label).join("·")}`);
  }
  for (const id of project.system.startActorIds ?? []) {
    const actor = project.database.actors.find((a) => a.id === id);
    const equipment = actor?.initialEquipment as Record<string, unknown> | undefined;
    if (!actor || !equipment) continue;
    const gone = Object.entries(FACTORY_HERO_ARMS).filter(([slot, item]) => equipment[slot] === item).map(([slot]) => slot);
    for (const slot of gone) delete equipment[slot];
    if (gone.length) out.push(`${actor.name} 기본 장비 ${gone.join("·")} 뺌`);
  }
  return out;
}

/**
 * 죽거나 질 수 있는데 게임 오버 화면이 기본이다 — 공포는 공포 연출(잡혔다), 그 밖은 고전(쓰러졌다). 글은 주인공 이름으로 짧게, 다시 하기·타이틀 단추는 기본.
 */
function fillGameOver(project: Project, _story: string): string[] {
  const facts = uiLookFacts(project);
  const hero = project.database.actors.find((a) => a.id === project.system.startActorIds?.[0])?.name?.trim() ?? "";
  const horror = facts.era === "gothic" || (facts.tones ?? []).some((t) => t === "horror" || t === "gothic");
  const settings = horror
    ? { presentation: "horror" as const, title: "붙잡혔다", message: hero ? `${topic(hero)} 어둠 속에서 더는 도망칠 곳이 없었다.` : "어둠 속에서 더는 도망칠 곳이 없었다." }
    : { presentation: "classic" as const, title: "쓰러졌다", message: hero ? `${topic(hero)} 힘이 다해 쓰러지고 말았다. 다시 일어나 도전하자.` : "힘이 다해 쓰러지고 말았다. 다시 일어나 도전하자." };
  project.system.gameOver = normalizeGameOverSettings(settings);
  return [`게임 오버 → ${settings.presentation} 「${settings.title}」`];
}

/**
 * 패배하면 진행을 지킨 채 다시 일어나게 한다 — 게임 오버 결과를 정하지 않으면(outcome 생략 = 메뉴) 기록된 체크포인트가 없을 때
 * 메뉴에는 「타이틀로 돌아가기」만 남아 새로 시작할 수밖에 없었다(2026-10-29 vm5 flash jrpg: 「패배하면 시작 지점·0G·첫 목표로 돌아가
 * 상자 보상 등 진행이 사라짐, 복귀 지점 안내 없음」). 결과를 recover(귀환)로 — 런타임 createDefeatRecovery 가 진행·소지품을 그대로 두고
 * 파티를 회복시켜 마지막 체크포인트, 없으면 recoveryFallback, 없으면 시작 지점으로 옮긴다. 화면 글(「다시 일어나 도전하자」)은 그대로 쓴다.
 * 체크포인트 저장 이벤트가 있어도 그 앞에서 지면 메뉴는 「타이틀로」뿐이었다(vm5 terra: 동굴 세이브 지점 전에 박쥐에게 전멸). 공포 연출(잡히면 끝)·
 * 작가가 결과를 정한 게임 오버는 둔다.
 */
function keepProgressOnDefeat(project: Project): string[] {
  const settings = project.system.gameOver;
  if (!settings || settings.outcome || settings.presentation === "horror" || settings.presentation === "blackout") return [];
  project.system.gameOver = { ...settings, outcome: "recover" };
  return [`게임 오버 → 귀환(진행·소지품 유지, 회복 뒤 마지막 체크포인트·${settings.recoveryFallback ? "지정한 자리" : "시작 지점"}으로) — 「타이틀로」만 남던 메뉴 대신`];
}

/**
 * 엔딩 조건 중 아무 이벤트도 켜지 않는 스위치·변수(endingConditionsUnset)를 뺀다 — 엔딩을 부르는 이벤트가 곧 관문이다.
 * 켜는 곳이 있는 조건·친밀도·회차 조건은 그대로 둔다.
 */
function dropDeadEndingConditions(project: Project): string[] {
  const written = writtenStateIds(project);
  const targeted = new Set(endingConditionsUnset(project).map((b) => b.evidence.split(":")[0]!));
  const out: string[] = [];
  for (const ending of (project.endings ?? []).filter((e) => targeted.has(e.id))) {
    const keep = (ending.conditions ?? []).filter((c) => !((c.kind === "switch" && c.value !== false && !written.switches.has(c.switchId)) || (c.kind === "variable" && !written.variables.has(c.variableId))));
    if (keep.length === (ending.conditions ?? []).length) continue;
    out.push(`엔딩 「${ending.name}」 조건 ${(ending.conditions ?? []).length - keep.length}개 뺌(켜는 이벤트 없음)`);
    ending.conditions = keep;
  }
  return out;
}
const topic = (word: string): string => `${word}${hasFinal(word) ? "은" : "는"}`;
const sentence = (text: string): string => { const t = text.trim().replace(/[.。!?]+$/u, ""); return t ? `${t}.` : ""; };

/**
 * 장면으로 맺지 않는 엔딩(endingClosureProblems)에 청사진의 맺음 글(ending.closing)·feeling 과 주인공 이름으로 짧은 맺음 글을 덧붙이고,
 * 마지막 그림이 없으면 이야기에 맞는 스틸을 준다. 모델이 쓴 줄은 그대로 두고 앞에 둔다.
 *
 * 설계 메모는 화면에 내지 않는다 — ending.how(«강수연 아내를 지목하면 … 진실 엔딩. 다른 지목은 미궁»)와 마지막 단계의 action(«범인을 지목한다»)은
 * 플레이어에게 하는 말이 아니다(2026-11-12 Haiku r1h-mystery · r1h-snow: 그 줄이 엔딩 화면에 그대로 나왔다 — 눈가림 판정 «개발자 메모»).
 * 맺음 글이 없고 남는 줄(주인공·느낌)로 모자라면 채우지 않고 둔다 — 출하 검사(ending-closure)가 모델에게 맺음 글을 쓰게 한다.
 */
function fillEndingClosure(project: Project): string[] {
  const blueprint = project.gameBlueprint;
  if (!blueprint) return [];
  // 이름이 편집기 기본(「주인공」)이어도 그 이름으로 맺는다 — 기본 이름은 party-names 가 따로 짚는다.
  const heroName = project.database.actors.find((a) => a.id === project.system.startActorIds?.[0])?.name?.trim() ?? "";
  const place = blueprintPlaceName(project, blueprint);
  const out: string[] = [];
  const failing = new Map(endingClosureProblems(project).map((b) => [b.evidence.split(":")[0]!, b.message]));
  for (const ending of project.endings ?? []) {
    const problem = failing.get(ending.id);
    if (!problem) continue;
    const needLines = problem.includes("맺음 대사가"), needPerson = problem.includes("인물의 매듭");
    const beats = ((ending.epilogue ?? []) as unknown as Obj[]);
    const said = () => beats.filter((b) => (b.kind === "say" || b.kind === "text") && typeof b.text === "string" && String(b.text).trim()).map((b) => String(b.text).trim());
    const has = (line: string) => said().some((t) => t.replace(/\s+/gu, "").includes(line.replace(/[.\s]+/gu, "")));
    const add = (line: string) => { if (line && !has(line)) beats.push({ kind: "say", text: line }); };
    const enough = () => { const lines = said(); return lines.length >= 3 && lines.reduce((n, t) => n + t.length, 0) >= 80; };
    const before = said().length;
    if (needLines) for (const line of endingClosing(blueprint)) add(sentence(line));
    if ((needLines || needPerson) && heroName) add(`${topic(heroName)} ${place ? `${place}에서 시작한 ` : ""}이 여정을 끝까지 걸어냈다.`);
    const feeling = blueprint.ending.feeling.trim();
    // 청사진 feeling 칸에 «해방 또는 여운» 같은 짧은 설계 키워드/메타 메모가 들어 있으면 플레이어 엔딩 대사로 그대로 찍지 않는다(rom3-11).
    const looksLikeMetaToken = /(?:또는|분기|엔딩|루트|선택지)/u.test(feeling)
      || (feeling.length < 14 && !/(?:다|요|네|지|군|구나|을까|었다|았다|였다)[.!?]?$/u.test(feeling));
    if (feeling && !looksLikeMetaToken && !enough()) add(sentence(feeling));
    if (!enough() && heroName) add(`${heroName}의 이야기는 여기서 한 매듭을 짓는다.`);
    (ending as unknown as Obj).epilogue = beats;
    const added = said().length - before;
    if (added) out.push(`엔딩 「${ending.name}」 맺음 글 ${added}줄`);
  }
  return out;
}

// ── 제자리 옮기기 ─────────────────────────────────────────────────────────

/** 같은 맵 1칸 이내로 옮기는 명령을 지운다(selfLoopTransfers). 옮기기만 하던 투명 이벤트는 통째로 지운다. */
function dropSelfLoopTransfers(project: Project): string[] {
  const notes: string[] = [];
  for (const loop of selfLoopTransfers(project)) {
    const map = project.maps[loop.mapId];
    const event = map?.events.find((e) => e.id === loop.eventId);
    if (!map || !event) continue;
    const strip = (list: unknown): unknown[] => (Array.isArray(list) ? list : []).flatMap((raw) => {
      const c = raw as Record<string, unknown>;
      if (c?.kind === "transfer" && c.mapId === loop.mapId && c.x === loop.to.x && c.y === loop.to.y) return [];
      const copy: Record<string, unknown> = { ...c };
      for (const [key, value] of Object.entries(copy)) if (Array.isArray(value) && value.some((v) => v && typeof v === "object" && "kind" in (v as object))) copy[key] = strip(value);
      if (Array.isArray(copy.options)) copy.options = (copy.options as Record<string, unknown>[]).map((o) => ({ ...o, branch: strip(o.branch) }));
      return [copy];
    });
    const pages = (event.pages ?? []).map((page) => ({ ...page, commands: strip(page.commands) as typeof page.commands }));
    const empty = pages.every((page) => !(page.commands ?? []).length) && pages.every((page) => (page.graphic as { transparent?: boolean } | undefined)?.transparent === true);
    map.events = empty ? map.events.filter((e) => e.id !== event.id) : map.events.map((e) => e.id === event.id ? { ...e, pages } : e);
    notes.push(`제자리 옮기기 ${empty ? "이벤트" : "명령"} 지움: ${map.name ?? map.id} ${event.id}(${loop.x},${loop.y})`);
  }
  return notes;
}

/** 아무 일도 안 하는 페이지의 반짝임을 뗀다(emptySparkles). 반짝임은 «여기 할 일이 있다» 는 약속이다. */
function dropEmptySparkles(project: Project): string[] {
  const notes: string[] = [];
  for (const hit of emptySparkles(project)) {
    const map = project.maps[hit.mapId];
    const event = map?.events.find((e) => e.id === hit.eventId);
    const page = event?.pages?.[hit.page] as unknown as Record<string, unknown> | undefined;
    if (!page) continue;
    delete page.nearSparkle;
    notes.push(`빈 반짝임 뗌: ${map!.name ?? map!.id} ${hit.eventId}(${hit.x},${hit.y})`);
  }
  return notes;
}

/** 다른 맵에 남은 단계 이벤트 사본(싸움·엔딩)을 지운다 — 청사진 장소의 정본만 남긴다(strayStepCopies).
 * 단, 여러 맵에 같은 이름 인물(예: 맵 1과 맵 2 모두에 등장하는 연애 공략 캐릭터)이 각 청사진 단계로 명시된 경우는 절대 지우지 않는다(rom3-11). */
function dropStrayStepCopies(project: Project): string[] {
  const notes: string[] = [];
  const steps = project.gameBlueprint?.steps ?? [];
  for (const hit of strayStepCopies(project)) {
    const map = project.maps[hit.mapId];
    if (!map) continue;
    const ev = map.events.find((e) => e.id === hit.eventId);
    const targetedHere = steps.some((st) =>
      (st.place === map.id || (!!map.name?.trim() && st.place.trim() === map.name.trim()))
      && (st.event === ev?.id || (!!ev?.name?.trim() && st.event.trim() === ev.name.trim())),
    );
    if (targetedHere) continue;
    map.events = map.events.filter((e) => e.id !== hit.eventId);
    notes.push(`단계 사본 지움: ${map.name ?? map.id} 「${ev?.name ?? hit.eventId}」(${hit.x},${hit.y}) — 정본은 ${project.maps[hit.canonicalMapId]?.name ?? hit.canonicalMapId}`);
  }
  return notes;
}

const withJosa = (word: string, batchim: string, plain: string): string => {
  const code = (word.trim().at(-1) ?? "").charCodeAt(0) - 0xac00;
  return `${word}${code >= 0 && code <= 11171 ? (code % 28 ? batchim : plain) : `${batchim}(${plain})`}`;
};
/** 조건부 출구에 «막힐 때 이유 한 줄» 페이지를 맨 앞에 넣는다(silentLockedExits). 이유는 첫 조건에서 — 아이템이면 그 이름, 스위치면 켜는 이벤트 이름. */
function explainLockedExits(project: Project): string[] {
  const notes: string[] = [];
  const sets = (value: unknown, switchId: string): boolean => {
    if (Array.isArray(value)) return value.some((v) => sets(v, switchId));
    if (!value || typeof value !== "object") return false;
    const r = value as Record<string, unknown>;
    if (r.kind === "setSwitch" && r.switchId === switchId && r.value !== false) return true;
    return Object.values(r).some((v) => sets(v, switchId));
  };
  const hasTransfer = (value: unknown): boolean => {
    if (Array.isArray(value)) return value.some(hasTransfer);
    if (!value || typeof value !== "object") return false;
    const r = value as Record<string, unknown>;
    if (r.kind === "transfer") return true;
    return Object.values(r).some(hasTransfer);
  };
  const setterName = (switchId: string): string | undefined => {
    for (const map of Object.values(project.maps)) for (const ev of map.events ?? []) {
      if (ev.name && !ev.id.startsWith("ev_objective") && sets(ev.pages ?? [], switchId)) return ev.name;
    }
    return undefined;
  };
  for (const hit of silentLockedExits(project)) {
    const map = project.maps[hit.mapId];
    const ev = map?.events.find((e) => e.id === hit.eventId);
    if (!map || !ev) continue;
    const pages = ev.pages as unknown as Record<string, unknown>[];
    const lockedPage = pages.find((p) => hasTransfer(p.commands ?? []))!;
    const cond = ((lockedPage.conditions as Record<string, unknown>[] | undefined) ?? [])[0] ?? {};
    let line = "아직 이쪽으로는 갈 수 없다.";
    if (cond.kind === "item" && typeof cond.itemId === "string") {
      const item = project.database.items.find((i) => i.id === cond.itemId);
      if (item?.name) line = `${withJosa(item.name, "이", "가")} 있어야 지나갈 수 있을 것 같다.`;
    } else if (cond.kind === "switch" && typeof cond.switchId === "string") {
      const name = setterName(cond.switchId);
      if (name) line = `먼저 「${name}」${withJosa(name, "을", "를").slice(name.length)} 마쳐야 지나갈 수 있을 것 같다.`;
    }
    const page = { ...structuredClone(lockedPage), conditions: [], commands: [{ kind: "text", body: line }] };
    (ev as { pages: unknown[] }).pages = [page, ...pages];
    notes.push(`조건부 출구에 막힘 안내: ${map.name ?? map.id} (${ev.x},${ev.y}) 「${line}」`);
  }
  return notes;
}

/**
 * 연애 게임에서 호감 연결이 빠져 있거나 호감 변수가 특정 인물과 매핑되지 않았을 때 안전하게 보정한다.
 * 주의: 명명된 triggerEnding({endingId}) 이나 변수 기반 분기를 덮어써 autoplay 가 막히는 사고(rom5-08·rom5-14)를 절대 내지 않는다.
 */
function wireRomanceDefaults(project: Project, task: string): string[] {
  const ROMANCE_HINT = /연애|로맨스|호감|고백|romance|dating/iu;
  const isRomance = project.gameDesignBrief?.interview?.genre === "romance"
    || project.system?.genreLock?.preset === "romance"
    || project.system?.fieldHud?.theme === "hearts"
    || ROMANCE_HINT.test(`${project.gameBlueprint?.genre ?? ""} ${task}`);
  if (!isRomance) return [];
  const out: string[] = [];
  const maps = Object.values(project.maps ?? {});
  const heroName = project.database?.actors?.find((a) => a.id === project.system?.startActorIds?.[0])?.name?.trim() ?? "";
  const PROP_NAME = /표지판|게시판|안내판|푯말|우편함|시계탑|나무|상자|벤치|분수대|자판기|포인트|안내데스크|다이어리|수첩|커피머신|간식|코너|출구|입구|문|계단|포털/u;
  const AFF_VAR = /호감|friendship|affection|favou?r/iu;

  let hasChangeFriendship = false;
  let hasTalkFriendship = false;
  let hasFriendshipFork = false;
  let hasBareTriggerEnding = false;
  const namedTriggeredEndings = new Set<string>();
  const walkCommands = (node: unknown, depth = 0): void => {
    if (depth > 20 || !node || typeof node !== "object") return;
    if (Array.isArray(node)) { for (const item of node) walkCommands(item, depth + 1); return; }
    const o = node as Obj;
    if (o.kind === "changeFriendship" || o.kind === "talkFriendship") hasChangeFriendship = true;
    if (o.kind === "friendshipAtLeast") hasFriendshipFork = true;
    if (o.kind === "triggerEnding") {
      if (typeof o.endingId === "string" && o.endingId.trim()) namedTriggeredEndings.add(o.endingId.trim());
      else hasBareTriggerEnding = true;
    }
    for (const v of Object.values(o)) if (v && typeof v === "object") walkCommands(v, depth + 1);
  };
  const candidatePeople: Array<{ ev: (typeof maps)[number]["events"][number]; name: string; lines: number }> = [];
  const seenNames = new Set<string>();
  for (const map of maps) {
    for (const ev of map.events ?? []) {
      if (ev.characterId?.trim() && (ev.talkFriendship === true || (ev.talkFriendship && typeof ev.talkFriendship === "object"))) {
        hasTalkFriendship = true;
      }
      walkCommands(ev.pages ?? []);
      const name = (ev.name ?? "").trim();
      if (!name || name === heroName || PROP_NAME.test(name) || seenNames.has(name)) continue;
      const visible = (ev.pages ?? []).some((p) => {
        const g = p.graphic as { transparent?: boolean; sprite?: unknown; appearanceId?: string; characterResourceId?: string } | undefined;
        return g && g.transparent !== true && Boolean(g.sprite || g.appearanceId || g.characterResourceId);
      });
      if (!visible) continue;
      let lines = 0;
      const countLines = (n: unknown, d = 0): void => {
        if (d > 14 || !n || typeof n !== "object") return;
        if (Array.isArray(n)) { for (const x of n) countLines(x, d + 1); return; }
        const r = n as Obj;
        if (r.kind === "text") lines += 1;
        for (const val of Object.values(r)) if (val && typeof val === "object") countLines(val, d + 1);
      };
      countLines(ev.pages ?? []);
      if (lines >= 1) {
        seenNames.add(name);
        candidatePeople.push({ ev, name, lines });
      }
    }
  }
  walkCommands(project.commonEvents ?? []);
  candidatePeople.sort((a, b) => b.lines - a.lines);

  // 1) 미매핑 호감 변수(예: «호감도», «호감도 / 10» 처럼 인물 이름이 없는 변수)에 주 공략 인물 이름을 붙여
  // 런타임 호감 동기화(affectionVariableOwners)·ESC 관계 화면·HUD 에 자동 반영되게 한다(rom5-03·rom5-26).
  const primaryPerson = candidatePeople[0];
  if (primaryPerson) {
    const primaryShortName = primaryPerson.name.split(/\s+/u)[0] ?? primaryPerson.name;
    for (const variable of project.variables ?? []) {
      const vname = (variable.name ?? "").trim();
      if (!vname || !AFF_VAR.test(vname)) continue;
      const alreadyNamed = candidatePeople.some((p) => vname.includes(p.name) || vname.includes(p.name.split(/\s+/u)[0] ?? p.name));
      if (!alreadyNamed) {
        if (!primaryPerson.ev.characterId?.trim()) {
          primaryPerson.ev.characterId = `char_${primaryPerson.ev.id.replace(/[^a-zA-Z0-9_-]/gu, "")}`;
        }
        variable.name = `${primaryShortName} 호감도`;
        out.push(`호감 변수 인물 매핑: ${variable.id}(«${vname}» → «${variable.name}»)`);
      }
    }
  }

  // 2) 호감 수단이 전혀 없으면 대사가 있는 주요 인물 1~2명에게 talkFriendship 을 켠다.
  const hasAffectionVar = (project.variables ?? []).some((v) => AFF_VAR.test(v.name ?? ""));
  if (!hasChangeFriendship && !hasTalkFriendship && !hasAffectionVar) {
    for (const { ev } of candidatePeople.slice(0, 2)) {
      if (!ev.characterId?.trim()) ev.characterId = `char_${ev.id.replace(/[^a-zA-Z0-9_-]/gu, "")}`;
      ev.talkFriendship = true;
      hasTalkFriendship = true;
      out.push(`연애 호감 자동 연결: 「${ev.name}」(${ev.characterId}) talkFriendship 켬`);
    }
  }

  // 3) 이름 없는 triggerEnding() 으로 조건 분기하는 게임에 한해(그리고 실제 호감 수단이 있을 때만) 도달 가능한 낮은 문턱(15/5)을 부여한다.
  // 명명된 triggerEnding({endingId}) 으로 fork 분기하는 엔딩은 절대 덮어쓰지 않는다.
  const endings = project.endings ?? [];
  const hasAnyFriendshipEnding = hasFriendshipFork || endings.some((e) => (e.conditions ?? []).some((c) => c.kind === "friendshipAtLeast"));
  const unconditionedBare = endings.filter((e) => (e.conditions ?? []).length === 0 && !namedTriggeredEndings.has(e.id));
  if (hasBareTriggerEnding && (hasChangeFriendship || hasTalkFriendship) && !hasAnyFriendshipEnding && unconditionedBare.length >= 2) {
    const HAPPY_RE = /해피|진|고백|연인|함께|약속|키스|사랑|영원|true|happy|love/iu;
    const SOLO_RE = /혼자|이별|아쉬|배드|홀로|쓸쓸|bad|solo|alone/iu;
    const happy = unconditionedBare.find((e) => HAPPY_RE.test(e.name ?? ""));
    const solo = unconditionedBare.find((e) => e !== happy && SOLO_RE.test(e.name ?? "")) ?? unconditionedBare[unconditionedBare.length - 1]!;
    const gated = unconditionedBare.filter((e) => e !== solo);
    const ordered = happy && gated.includes(happy) ? [happy, ...gated.filter((e) => e !== happy)] : gated;
    ordered.forEach((ending, idx) => {
      const threshold = idx === 0 ? 15 : 5;
      const priority = idx === 0 ? 30 : 20 - idx;
      ending.conditions = [{ kind: "friendshipAtLeast", npcKey: "*", value: threshold }];
      ending.priority = Math.max(ending.priority ?? 0, priority);
      out.push(`연애 엔딩 분기 보정: 「${ending.name}」 → 호감 ≥ ${threshold} (priority ${ending.priority})`);
    });
    if ((solo.priority ?? 0) >= 20) solo.priority = 0;
  }
  return out;
}

/**
 * 막힌 칸(!isPassable) 위에 놓인 playerTouch/touch 이동 이벤트는 priority:"below" 면 밟을 수 없어 이동이 막힌다.
 * 부딪힘 문(priority:"same", overlapForbidden:true)으로 승격해 막힌 외벽 문에서도 정상 진입되게 한다.
 */
function promoteBlockedTransfers(project: Project): string[] {
  const out: string[] = [];
  for (const map of Object.values(project.maps)) {
    for (const ev of map.events ?? []) {
      if (ev.x < 0 || ev.y < 0 || ev.x >= map.width || ev.y >= map.height) continue;
      if (isPassable(project, map, ev.x, ev.y)) continue;
      let promoted = false;
      for (const page of ev.pages ?? []) {
        const tk = (page.trigger as { kind?: string } | undefined)?.kind;
        if (tk !== "playerTouch" && tk !== "touch") continue;
        if (!JSON.stringify(page.commands ?? []).includes('"kind":"transfer"')) continue;
        if (page.priority !== "same" || page.overlapForbidden !== true) {
          page.priority = "same";
          page.overlapForbidden = true;
          promoted = true;
        }
      }
      if (promoted) out.push(`막힌 칸 출구 「${ev.name || ev.id}」(${map.name || map.id} ${ev.x},${ev.y}) → 부딪혀 열림 보정`);
    }
  }
  return out;
}

/**
 * 보스·적 이벤트가 전투 승리 후 전환되는 뒷페이지에서 priority:"same" 를 유지하면
 * 1칸 통로·콘솔 앞을 영구히 막아 진행 불능(softlock)을 일으킨다(jrpg1-05 sp_kronos_event).
 * 앞 페이지에 battleProcessing 이 있고, 뒤의 조건부 비전투 페이지가 투명하거나 상호작용 명령이 없으면 priority:"below" 로 내려 통로를 연다.
 */
function unblockDefeatedBossEvents(project: Project): string[] {
  const out: string[] = [];
  for (const map of Object.values(project.maps)) {
    for (const ev of map.events ?? []) {
      const pages = ev.pages ?? [];
      if (pages.length < 2) continue;
      let sawBattle = false;
      let fixed = false;
      for (const page of pages) {
        const hasBattle = JSON.stringify(page.commands ?? []).includes('"kind":"battleProcessing"');
        if (hasBattle) { sawBattle = true; continue; }
        if (!sawBattle) continue;
        const hasCondition = (page.conditions?.length ?? 0) > 0;
        if (!hasCondition || page.priority !== "same") continue;
        const graphic = page.graphic as { transparent?: boolean; sprite?: unknown; appearanceId?: string; characterResourceId?: string } | undefined;
        const isInvisible = !graphic || graphic.transparent === true || (!graphic.sprite && !graphic.appearanceId && !graphic.characterResourceId);
        const isEmpty = (page.commands?.length ?? 0) === 0;
        if (isInvisible || isEmpty) {
          page.priority = "below";
          fixed = true;
        }
      }
      if (fixed) out.push(`처치 후 통로 막힘 해제: 「${ev.name || ev.id}」(${map.name || map.id} ${ev.x},${ev.y}) → priority:below`);
    }
  }
  return out;
}
