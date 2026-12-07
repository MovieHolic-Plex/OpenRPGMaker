// editor/tools/playTools.ts
// Play validation tools. They create their own runtime sessions and never mutate the project.

import { isSceneTestInput, runSceneTest, sceneTestInputProblem } from "@/testing/sceneTestRunner";
import { runWalkthrough } from "@/testing/walkthroughRunner";
import type { Project } from "@/project/types";
import type { ToolDefinition, ToolExecResult } from "./types";
import { ToolError } from "./types";
import { COORD_SCHEMA } from "./schemaShapes";
import { isPassable } from "@/project/collision";
import { preloadScriptEngine, projectUsesScripts } from "@/player/script/engine";

/** Headless runs are synchronous: load the script sandbox first when the project has `script` commands. */
const prepareScripts = (_args: Record<string, unknown>, project?: Project): Promise<void> =>
  projectUsesScripts(project) ? preloadScriptEngine().catch(() => undefined) : Promise.resolve();

const playWalkthrough: ToolDefinition = {
  name: "play_walkthrough",
  prepare: prepareScripts,
  description:
    "브라우저 없이 명령 흐름을 검사하며 실제 키보드 플레이 증거는 아니다. " +
    "moveTo는 좌표 이동만 하고 playerTouch/eventTouch를 자동 실행하지 않는다. " +
    "이동문은 interact로 해당 이벤트를 실행한 뒤 mapId를 검사한다. 실제 터치 발동은 플레이어에서 별도 확인한다. 스텝: " +
    "{do:'interact',eventId} / {do:'choose',index} / {do:'moveTo',mapId,x,y} / {do:'battle',expect:'victory'|'defeat'} / " +
    "{expect:'switch'|'item'|'variable'|'mapId'|'gold'|'ended', ...}. 도달 스텝/실패 지점/최종 상태를 반환한다.",
  mode: "read",
  parameters: {
    type: "object",
    properties: {
      scenario: {
        type: "array",
        description: "워크스루 스텝 배열",
        items: {
          type: "object",
          properties: {
            do: { type: "string", enum: ["moveTo", "interact", "choose", "battle"] },
            expect: { type: "string", enum: ["switch", "item", "variable", "mapId", "gold", "ended", "victory", "defeat"] },
            mapId: { type: "string" },
            x: { type: "integer" },
            y: { type: "integer" },
            facing: { type: "string", enum: ["up", "down", "left", "right"], description: "set 전용: 순간이동 뒤 바라볼 방향" },
            eventId: { type: "string" },
            index: { type: "integer", minimum: 0 },
            switchId: { type: "string" },
            value: { description: "switch에는 boolean, variable/gold에는 number" },
            present: { type: "boolean" },
            count: { type: "integer", minimum: 0 },
            variableId: { type: "string" },
            op: { type: "string", enum: ["=", ">=", "<=", ">", "<"] },
            itemId: { type: "string" },
          },
          // 스텝 variant 별 전용 필드는 워크스루 실행기가 검증한다.
          additionalProperties: false,
        },
      },
      seed: { type: "integer", description: "전투 판정 시드(선택, 재현용)" },
    },
    required: ["scenario"],
  },
  run(project, args): ToolExecResult {
    const seed = typeof args.seed === "number" ? args.seed : undefined;
    const result = runWalkthrough(project, args.scenario, { seed });
    const summary = result.ok
      ? `완주 성공 (${result.stepsRun}/${result.totalSteps} 스텝, 엔딩=${result.reachedEnding})`
      : `스텝 ${result.failedStepIndex}에서 실패: ${result.failureReason}`;
    return {
      summary,
      data: {
        ok: result.ok,
        stepsRun: result.stepsRun,
        totalSteps: result.totalSteps,
        failedStepIndex: result.failedStepIndex,
        failedStep: result.failedStep,
        failureReason: result.failureReason,
        reachedEnding: result.reachedEnding,
        finalState: {
          currentMapId: result.session.currentMapId,
          x: result.session.x,
          y: result.session.y,
          gold: result.session.gold,
          switchesOn: Object.entries(result.session.switches).filter(([, v]) => v).map(([k]) => k),
          inventory: result.session.inventory,
        },
        log: result.log,
      },
    };
  },
};

/**
 * `{kind:"expect", expect:{inventoryCount:…}}` 처럼 단언을 한 겹 더 감싼 스텝을 펼친다. 추리 도그푸딩 gen 두 판에서
 * 모델이 동봉 시나리오를 옮겨 적으며 이 모양을 만들어 run_scene_test 가 한 번씩 헛돌았다. 뜻이 하나라 추측이 아니다.
 */
export function flattenNestedExpectSteps(args: unknown): { input: unknown; flattened: number[] } {
  if (!args || typeof args !== "object" || !Array.isArray((args as { steps?: unknown }).steps)) return { input: args, flattened: [] };
  const flattened: number[] = [];
  const steps = ((args as { steps: unknown[] }).steps).map((step, index) => {
    if (!step || typeof step !== "object") return step;
    const record = step as Record<string, unknown>;
    const inner = record.expect;
    if (record.kind !== "expect" || !inner || typeof inner !== "object" || Array.isArray(inner)) return step;
    const { expect: _nested, ...rest } = record;
    if (Object.keys(inner).some((key) => key in rest)) return step;
    flattened.push(index);
    return { ...rest, ...(inner as Record<string, unknown>) };
  });
  return flattened.length > 0 ? { input: { ...(args as object), steps }, flattened } : { input: args, flattened };
}

/**
 * `{kind:"interact", to:{x,y}, adjacent:true}` 처럼 걷기와 조사를 한 스텝에 쓴 것을 walk + interact 두 스텝으로 나눈다.
 * JRPG 도그푸딩 ember-4 에서 합류·엔딩 검증 세 번이 모두 이 모양으로 거부됐다. walk(adjacent) 는 도착하면 대상 쪽을
 * 바라보므로 뜻이 하나다. to 가 {x,y} 가 아니거나 dir 처럼 다른 틀린 필드가 섞이면 그대로 두고 원래 오류를 낸다.
 */
export function splitInteractWalkSteps(args: unknown): { input: unknown; split: number[] } {
  if (!args || typeof args !== "object" || !Array.isArray((args as { steps?: unknown }).steps)) return { input: args, split: [] };
  const split: number[] = [];
  const steps = ((args as { steps: unknown[] }).steps).flatMap((step, index) => {
    if (!step || typeof step !== "object") return [step];
    const { to, adjacent, ...rest } = step as Record<string, unknown>;
    if (rest.kind !== "interact" || !to || typeof to !== "object") return [step];
    const { x, y } = to as { x?: unknown; y?: unknown };
    if (!Number.isInteger(x) || !Number.isInteger(y) || (adjacent !== undefined && typeof adjacent !== "boolean")) return [step];
    split.push(index);
    return [{ kind: "walk", to: { x, y }, adjacent: adjacent ?? true }, rest];
  });
  return split.length > 0 ? { input: { ...(args as object), steps }, split } : { input: args, split };
}

/**
 * 걷기에만 있는 adjacent 를 다른 스텝에 붙인 두 모양을 편다(2026-10-05 스트레스: 한 실행에서 다섯 번 거부·재시도).
 * - `{kind:"move", to, adjacent}` → `{kind:"walk", to, adjacent}` — move 에 dir 이 없으면 뜻이 하나다.
 * - `{kind:"interact", eventId, adjacent:true}` → 그 이벤트 칸으로 walk(adjacent) + interact. 이벤트가 시작 맵에 하나뿐일 때만.
 * 다른 틀린 필드가 섞이면 그대로 두고 원래 오류를 낸다.
 */
export function normalizeAdjacentSteps(project: Project, args: unknown): { input: unknown; normalized: number[] } {
  if (!args || typeof args !== "object" || !Array.isArray((args as { steps?: unknown }).steps)) return { input: args, normalized: [] };
  const mapId = (args as { mapId?: unknown }).mapId;
  const events = typeof mapId === "string" ? project.maps[mapId]?.events ?? [] : [];
  const normalized: number[] = [];
  const steps = ((args as { steps: unknown[] }).steps).flatMap((step, index) => {
    if (!step || typeof step !== "object") return [step];
    const { adjacent, ...rest } = step as Record<string, unknown>;
    if (typeof adjacent !== "boolean") return [step];
    if (rest.kind === "move" && rest.to && typeof rest.to === "object" && Object.keys(rest).every(key => key === "kind" || key === "to")) {
      normalized.push(index);
      return [{ kind: "walk", to: rest.to, adjacent }];
    }
    if (rest.kind === "interact" && adjacent && typeof rest.eventId === "string" && Object.keys(rest).every(key => key === "kind" || key === "eventId")) {
      const matches = events.filter(event => event.id === rest.eventId);
      if (matches.length !== 1) return [step];
      normalized.push(index);
      return [{ kind: "walk", to: { x: matches[0]!.x, y: matches[0]!.y }, adjacent: true }, rest];
    }
    return [step];
  });
  return normalized.length > 0 ? { input: { ...(args as object), steps }, normalized } : { input: args, normalized };
}

/**
 * `{kind:"move", dir:"up", count:3}` 을 한 칸 이동 세 번으로 편다. 스키마가 count(구매 수량)를 스텝 공통 필드로
 * 보여 주므로 모델이 이동 반복에도 쓴다(2026-10-05 스트레스: ashen-manor-chase 가 그대로 거부돼 재시도했다).
 * 뜻이 하나뿐일 때만(dir 있는 move 에 count 만 더해진 경우) 편다. to·다른 필드가 섞이면 원래 오류를 낸다.
 */
export function expandRepeatedMoveSteps(args: unknown): { input: unknown; expanded: number[] } {
  if (!args || typeof args !== "object" || !Array.isArray((args as { steps?: unknown }).steps)) return { input: args, expanded: [] };
  const expanded: number[] = [];
  const steps = ((args as { steps: unknown[] }).steps).flatMap((step, index) => {
    if (!step || typeof step !== "object") return [step];
    const { count, ...rest } = step as Record<string, unknown>;
    if (rest.kind !== "move" || count === undefined || Object.keys(rest).some(key => key !== "kind" && key !== "dir")) return [step];
    if (!Number.isInteger(count) || (count as number) < 1 || (count as number) > 99 || typeof rest.dir !== "string") return [step];
    expanded.push(index);
    return Array.from({ length: count as number }, () => ({ ...rest }));
  });
  return expanded.length > 0 ? { input: { ...(args as object), steps }, expanded } : { input: args, expanded };
}

/**
 * 주인공을 벽·가구 속에 놓는 start/set 칸 — 2026-10-26 j80: 추격 시험 셋이 주인공을 벽 덩이 (28~30,22) 안에 놓아
 * 추격자가 닿지 못했고 「게임 오버: 기대 true, 실제 false」만 보여 추격이 고장 난 것처럼 보였다(바로 옆 걸을 칸에서는 잡혔다).
 */
function unwalkablePlacements(project: Project, args: { mapId: string; start: { x: number; y: number }; steps: readonly unknown[] }): string[] {
  const out: string[] = [];
  let mapId = args.mapId;
  const check = (where: string, x: number, y: number) => {
    const map = project.maps[mapId];
    if (!map || !Number.isInteger(x) || !Number.isInteger(y)) return;
    if (x < 0 || y < 0 || x >= map.width || y >= map.height || !isPassable(project, map, x, y)) out.push(`${where} 의 주인공 칸 (${x},${y}) 은 걸을 수 없는 칸(벽·가구)이다 — 그 자리에서는 이동·추격·접촉 결과가 실제 플레이와 다르다. 걸을 수 있는 칸에 놓고 다시 시험한다.`);
  };
  check("start", args.start?.x, args.start?.y);
  args.steps.forEach((step, i) => {
    const s = step as { kind?: string; mapId?: string; x?: number; y?: number };
    if (s?.kind !== "set") return;
    if (typeof s.mapId === "string") mapId = s.mapId;
    if (typeof s.x === "number" && typeof s.y === "number") check(`스텝 ${i}(set)`, s.x, s.y);
  });
  return out;
}

const runSceneTestTool: ToolDefinition = {
  name: "run_scene_test",
  prepare: prepareScripts,
  description:
    "브라우저 없이 장면을 고정 tick으로 실행해 컷신/카메라/스폰/픽처/오디오 상태를 검증한다. 입력: " +
    "{mapId,start:{x,y},steps:[{kind:'wait',ticks}|{kind:'face',dir}|{kind:'set',switches?,variables?,inventory?,party?:[actorId…],mapId?,x?,y?,facing?}|{kind:'move',dir|to}|{kind:'interact',eventId?}|{kind:'snapshotRewards'}|{kind:'gift',eventId?,itemId}|{kind:'choose',index}|{kind:'battleChoice',index?|indices?:[…]}|{kind:'present',itemId?}|{kind:'useFieldSkill',skillId,target?,actorId?}|{kind:'retryCheckpoint'}|{kind:'advanceDays',days}|{kind:'expect',...}]}. playerTouch/eventTouch 함정·접촉 이벤트는 interact 가 아니라 {kind:'move',dir|to} 로 그 칸을 밟아야 발동한다." +
    " useFieldSkill 은 메뉴에서 필드 스킬(skill.fieldCommonEventId)을 바라보는 앞 칸에 쓴다 — 파티(배우·몬스터)가 그 스킬을 알아야 하고 actorId 를 빼면 아는 첫 구성원이 쓴다, target 은 앞 칸 이벤트 id 확인(바위깨기·물 건너기 게이트 증명: 알기 전엔 막히고, 쓰면 길이 열려 move 로 지나간다). 이벤트 조건은 partyKnowsSkill{skillId}." +
    " 몬스터 파티 게임의 HM 체인(기술머신을 파티 몬스터에게 가르쳐 길 열기) 선행 조건: ① 새 장면 세션의 몬스터 파티는 비어 있다 — set 스텝에는 몬스터 지급이 없으니 스타터를 주는 이벤트(박사 interact → 선택지가 뜨면 choose index)를 같은 steps 에서 먼저 지나거나, 이미 스타터를 지급한 뒤의 상태를 만들어 두고 시작한다. 파티가 비면 useItem 이 「가르칠 파티 몬스터를 선택하세요」로 실패한다. ② 아이템은 set {inventory:{item_hm_…:1}} 또는 상자·NPC interact 로 먼저 가방에 넣는다. ③ useItem {itemId} 는 파티 몬스터 중 그 기술을 배울 수 있는 첫 몬스터에게 쓰이며(대상을 고를 수 없다, machineSkillIds 제한 종은 건너뜀) 기술 칸이 가득 차면 교체 선택 대기로 남는다. ④ choose 는 대기 중인 선택지(대화 선택·교체)가 있을 때만 된다 — 없으면 「choose를 처리할 대기 중 선택지가 없습니다」. ⑤ 그다음 장애물 옆으로 walk·face → useFieldSkill {skillId,target:장애물 이벤트 id} → move 로 지나간다." +
    " present 는 대기 중인 presentItem(아이템 제시)에 itemId 를 내고, itemId 를 빼면 닫는다(cancelBranch)." +
    " 전투(battleProcessing)는 헤드리스로 끝까지 돈다 — 적 무리 전투 페이지(upsert_troop_battle_page)의 선택지는 choose 로 답할 수 없으니 전투가 시작되기 전에 {kind:'battleChoice',indices:[1,0]}(하나면 index) 로 답을 차례로 넣는다(0부터, -1 취소). 답이 모자라면 멈춘 페이지·선택지 글로 실패한다. 전투 이벤트 대사도 messages 에 남는다." +
    " expect는 playerAt, switchOn/Off, variableEquals, variableAtLeast, eventAt, eventOnMap, eventDistanceToPlayerLessThan, followerCount, followerAt, partyIncludes, partyExcludes, cameraAt, lightingAmbient, lightAt, lightCount, weatherKind, animationPlaying, fieldSpawnCount, spawnedCount, pictureVisible, bgmPlaying, gameOver, endingReached, cutsceneLocked, mapId, gameTimeAt, timerRemaining({timer1:초}), timerRunning(id), timePhase, cropStageAt, inventoryCount, goldDelta, inventoryDelta, ownedMonsterDelta, interactionComplete, friendshipAtLeast, shopStock를 지원한다. " +
    "Purchase proof: walk to/interact with the intended seller, then purchase {eventId,itemId,count,unitPrice}; assert goldDelta and inventoryDelta. Opens a real pending shop; no transaction means interactionComplete:false. Ordinary player-buy stock only, not haggle/shopkeeper/services. lastTransfer:{fromMapId,toMapId,eventId?} asserts the last actual interpreter transfer (eventId optional; copy it exactly or omit it). " +
    "NPC reward proof: snapshotRewards immediately before interacting; expect goldDelta:20 for currency, inventoryDelta:{itemId:count} / ownedMonsterDelta:{speciesId:count} (or {atLeast:1}) and interactionComplete:true. inventoryDelta.gold is an inventory item ID, never currency. For one-time rewards, snapshot again and interact twice in the SAME steps array, then expect zero gold/item/monster deltas. eventId checks the physically selected NPC, never directly executes its commands. finalState includes gold, partyActorIds (actor battle party), ownedMonsterCounts across party+box, monsterParty and monsterBox." +
    " Party-join proof: expect partyIncludes:\"actor_id\" after the join interaction. followerCount/followerAt only prove a walking follower (addFollower), not a battle-party member; only changeParty {actorId,action:\"add\"} changes partyActorIds." +
    " 필드 액션 전투는 실행하지 않으며, wait/스폰 성공은 전투 증거가 아니다. 액션 전투는 run_action_combat_test로 검증한다.",
  mode: "read",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string" },
      start: COORD_SCHEMA,
      steps: {
        type: "array",
        description: "SceneStep[]",
        items: {
          type: "object",
          properties: {
            kind: { type: "string", description: "스텝 종류" },
            dir: { type: "string", enum: ["up", "down", "left", "right"] },
            to: COORD_SCHEMA,
            adjacent: { type: "boolean" },
            ticks: { type: "integer" },
            index: { type: "integer" },
            indices: { type: "array", items: { type: "integer" }, description: "battleChoice: 전투 이벤트 선택지에 차례로 낼 답(0부터, -1 취소)" },
            mapId: { type: "string" },
            x: { type: "integer" },
            y: { type: "integer" },
            eventId: { type: "string" },
            itemId: { type: "string" },
            skillId: { type: "string", description: "useFieldSkill: 쓸 필드 스킬 id" },
            target: { type: "string", description: "useFieldSkill: 앞 칸 이벤트 id(확인용)" },
            actorId: { type: "string", description: "useFieldSkill: 쓰는 배우/몬스터 인스턴스 id(생략=아는 첫 구성원)" },
            count: { type: "integer", minimum: 1, maximum: 99 },
            unitPrice: { type: "integer", minimum: 0 },
            lastTransfer: { type: "object", properties: { fromMapId: { type: "string" }, eventId: { type: "string" }, toMapId: { type: "string" } }, required: ["fromMapId", "toMapId"], additionalProperties: false },
            text: { type: "string" },
            interactionComplete: { type: "boolean" },
            endingReached: { type: "string", minLength: 1, pattern: "\\S", description: "Exact ending ID reached by the scene (e.g. ending_escape), never a boolean." },
            goldDelta: { description: "Currency delta: exact signed safe integer (e.g. 20 or 0), or {atLeast:1}. Relative to snapshotRewards, scene start by default. Not an inventory item." },
            inventoryDelta: {
              type: "object", description: "Item ID to exact delta or {atLeast:number}, relative to snapshotRewards (scene start by default).",
              additionalProperties: true,
            },
            ownedMonsterDelta: {
              type: "object", description: "Species ID to exact delta or {atLeast:number}; counts owned instances in party and box, not actor party members.",
              additionalProperties: true,
            },
          },
          required: ["kind"],
          additionalProperties: true,
        },
      },
    },
    required: ["mapId", "start", "steps"],
  },
  run(project, rawArgs): ToolExecResult {
    const { input: flatArgs, flattened } = flattenNestedExpectSteps(rawArgs);
    const { input: splitArgs, split } = splitInteractWalkSteps(flatArgs);
    const { input: adjacentArgs, normalized } = normalizeAdjacentSteps(project, splitArgs);
    const { input: movedArgs, expanded } = expandRepeatedMoveSteps(adjacentArgs);
    const { input: args, fixes } = repairCommonSceneFields(movedArgs);
    const problem = sceneTestInputProblem(args);
    if (problem || !isSceneTestInput(args)) {
      const hasBattleResult = Array.isArray((args as { steps?: unknown[] })?.steps)
        && (args as { steps: Array<{ kind?: unknown }> }).steps.some((s) => s?.kind === "battleResult");
      const hint = hasBattleResult
        ? " (hint: battleResult is not a step kind — battles run automatically inside interact; only queue {kind:'battleChoice', indices:[0]} BEFORE the interact that starts a battle with troop battle-page choices.)"
        : "";
      throw new ToolError(`Malformed scene test input: ${problem}${hint}`, { code: "invalid-scene-test" });
    }
    const result = runSceneTest(project, args);
    const unwalkable = unwalkablePlacements(project, args);
    return {
      ...(flattened.length + split.length + normalized.length + expanded.length + fixes.length + unwalkable.length > 0 ? { warnings: [
        ...unwalkable,
        ...fixes,
        ...(flattened.length > 0 ? [`expect 스텝 ${flattened.join(", ")} 의 { kind:"expect", expect:{…} } 를 { kind:"expect", …} 로 펼쳐 실행했다 — 단언 필드는 스텝에 바로 쓴다.`] : []),
        ...(split.length > 0 ? [`interact 스텝 ${split.join(", ")} 의 to/adjacent 를 앞 스텝 {kind:"walk",to,adjacent:true} 로 나눠 실행했다 — 걷기와 조사는 두 스텝이다(스텝 번호가 하나씩 밀린다).`] : []),
        ...(normalized.length > 0 ? [`스텝 ${normalized.join(", ")} 의 adjacent 를 walk 스텝으로 옮겨 실행했다 — adjacent 는 {kind:"walk",to,adjacent:true} 에만 있다(interact 는 앞에 walk 가 붙어 스텝 번호가 밀린다).`] : []),
        ...(expanded.length > 0 ? [`move 스텝 ${expanded.join(", ")} 의 count 를 한 칸 이동 반복으로 펴서 실행했다 — 스텝 번호가 그만큼 밀린다. 좌표까지 걷기는 {kind:"move",to:{x,y}} 가 짧다.`] : []),
      ] } : {}),
      summary: result.ok
        ? `scene test 성공 (${result.stepsRun}/${result.totalSteps} 스텝)`
        : `scene test 실패: 스텝 ${result.failedStepIndex} — ${result.failureReason}${unwalkable.length ? ` (주의: ${unwalkable[0]})` : ""}`,
      data: {
        ok: result.ok,
        stepsRun: result.stepsRun,
        totalSteps: result.totalSteps,
        failedStepIndex: result.failedStepIndex,
        failedStep: result.failedStep,
        failureReason: result.failureReason,
        finalState: result.finalState,
        interactions: result.interactions,
        ...(result.setupFailure ? { setupFailure: result.setupFailure } : {}),
        ...(result.failedSelection ? { failedSelection: result.failedSelection } : {}),
        ...(result.safetyStops ? { safetyStops: result.safetyStops } : {}),
        log: result.log,
      },
    };
  },
};

const runActionCombatTestTool: ToolDefinition = {
  name: "run_action_combat_test",
  description: "전용 브라우저 플레이어에서 필드 액션 공격·처치·피격·회피·스태미나·적 투사체·보상을 실제 실행한다. 현재 맵/프로젝트에 귀속된 하네스 증거만 완료 조건을 통과한다. 장면 테스트나 모델 제공 증거로 대체할 수 없다.",
  mode: "read",
  parameters: {
    type: "object",
    properties: { mapId: { type: "string", minLength: 1 } },
    required: ["mapId"],
    additionalProperties: false,
  },
  run(): ToolExecResult {
    throw new ToolError("Action combat proof requires the asynchronous browser harness.", { code: "async-harness-required" });
  },
};

export const PLAY_TOOLS: readonly ToolDefinition[] = [playWalkthrough, runSceneTestTool, runActionCombatTestTool];


/**
 * 모델이 자주 틀리는 시험 스텝 칸을 뜻이 분명한 것만 고친다(2026-10-24 v2 스위트: run_scene_test 거절이 도구 실패의 1위).
 * - expect.text/message/says → messageShown:true(대사가 떴는가만 본다 — 글자 비교는 시험기가 하지 않는다)
 * - expect.variableEquals/variableAtLeast {id,value} → {variableId,value}
 * - expect.eventOnMap "id" → {eventId:"id", mapId: 시험 맵}
 * - useItem.actorId·target → 버린다(아이템은 파티에 쓴다)
 * - set.hour·minute·time → 버린다(시험기는 시간을 못 바꾼다 — advanceDays 만)
 */
function repairCommonSceneFields(input: unknown): { input: unknown; fixes: string[] } {
  const fixes: string[] = [];
  if (!input || typeof input !== "object" || !Array.isArray((input as { steps?: unknown }).steps)) return { input, fixes };
  const mapId = (input as { mapId?: unknown }).mapId;
  const steps = ((input as { steps: unknown[] }).steps).map((raw, i) => {
    if (!raw || typeof raw !== "object" || Array.isArray(raw)) return raw;
    const step = { ...(raw as Record<string, unknown>) };
    if (step.kind === "expect") {
      for (const k of ["text", "message", "says", "dialogue", "textIncludes"]) if (k in step) { delete step[k]; step.messageShown = true; fixes.push(`steps[${i}] expect.${k} 를 messageShown:true 로 바꿨다(대사 글자는 비교하지 않는다).`); }
      for (const k of ["variableEquals", "variableAtLeast"]) {
        const v = step[k] as Record<string, unknown> | undefined;
        if (v && typeof v === "object" && typeof v.id === "string" && v.variableId === undefined) { step[k] = { variableId: v.id, value: v.value }; fixes.push(`steps[${i}] expect.${k}.id 를 variableId 로 옮겼다.`); }
      }
      if (typeof step.eventOnMap === "string") { step.eventOnMap = { eventId: step.eventOnMap, mapId }; fixes.push(`steps[${i}] expect.eventOnMap 문자열을 {eventId,mapId} 로 감쌌다.`); }
    }
    if (step.kind === "shopBuy" || step.kind === "buy") {
      const oldKind = step.kind;
      step.kind = "purchase";
      fixes.push(`steps[${i}] kind:'${oldKind}' 를 kind:'purchase' 로 바꿨다(상점 구매 검증은 {kind:'purchase', eventId, itemId, count, unitPrice}).`);
    }
    if (step.kind === "battleChoice") {
      for (const k of ["command", "target", "actorId", "action"]) if (k in step) { delete step[k]; fixes.push(`steps[${i}] battleChoice.${k} 는 없는 칸이라 뺐다(전투 이벤트 선택지 답은 index 또는 indices:[0,…] 만 쓴다).`); }
    }
    if (step.kind === "useItem") for (const k of ["actorId", "target", "actor"]) if (k in step) { delete step[k]; fixes.push(`steps[${i}] useItem.${k} 는 없는 칸이라 뺐다(아이템은 파티에 쓴다).`); }
    if (step.kind === "set") for (const k of ["hour", "minute", "time", "timePhase"]) if (k in step) { delete step[k]; fixes.push(`steps[${i}] set.${k} 는 시험기가 못 바꿔 뺐다(시간은 advanceDays 만 — 시간대 페이지는 정적 확인).`); }
    return step;
  });
  return { input: { ...(input as Record<string, unknown>), steps }, fixes };
}
