// 툴 파라미터 스키마에서 반복되는 객체 shape 조각.
//
// `{ type: "object" }` 만 적고 실제 필드를 description 문자열에 적어두면, strict function-calling
// 경로에서 모델은 그 객체의 필드를 표현할 방법이 없어 `{}` 만 보낸다(2026-08-23 실측: set_build_spec
// `assets:[{}]` 10회 연속 실패 → 스펙 게이트가 후속 배치 툴까지 차단). properties 는 계약이고
// description 은 주석이다. 계약은 여기 조각들을 재사용해 선언한다.
//
// 유니온 shape 은 `oneOf`/`anyOf` 를 쓰지 않는다 — Gemini 계열 게이트웨이가 요청 전체를 400 으로
// 죽인다. 대신 키 합집합을 모두 선택 필드로 선언하고 required 를 비워 둔다.
import { PARTICLE_PRESETS, SPRITE_POSES } from "@/project/eventCommands/cinematicStaging";
import { EMOTE_KINDS } from "@/project/emotes";
import { RELATIONSHIP_STATES } from "@/project/relationshipState";
import { EVENT_ANIMATION_TYPES } from "@/project/types";
import { COMMAND_KINDS, CONDITION_KINDS } from "@/project/commandKindRegistry";
import { CONCEPT_PLAN_ENUMS } from "@/editor/conceptPlan";
import { DIALOGUE_CONTAINER_IDS, DIALOGUE_CONTEXT_IDS, DIALOGUE_STYLE_IDS, dialogueContainerGuideLines, dialogueInlineTagGuideLines } from "@/project/dialogueStyles";
import type { JsonSchema } from "./types";

/** `{x,y}` 좌표. 두 필드 모두 필수. */
export const COORD_SCHEMA: JsonSchema = {
  type: "object",
  properties: { x: { type: "integer" }, y: { type: "integer" } },
  required: ["x", "y"],
};

/** `{x,y}` 좌표 — 부분 지정을 허용하는 자리(선택 필드). */
export const COORD_LOOSE_SCHEMA: JsonSchema = {
  type: "object",
  properties: { x: { type: "integer" }, y: { type: "integer" } },
};

/** `{x,y,w,h}` 영역. 네 필드 모두 필수. */
export const RECT_SCHEMA: JsonSchema = {
  type: "object",
  properties: {
    x: { type: "integer" },
    y: { type: "integer" },
    w: { type: "integer" },
    h: { type: "integer" },
  },
  required: ["x", "y", "w", "h"],
};

/**
 * `Condition` (project/types/events) — 리프 + all/any/not 복합까지 17 variant.
 * `value` 는 boolean|number 로 갈리므로 단일 type을 강제하지 않는다.
 * 필수 값과 타입은 validateConditionShape가 kind별로 검사한다.
 */
export const CONDITION_SCHEMA: JsonSchema = {
  type: "object",
  description:
    "kind=switch → switchId + value(boolean). kind=variable → variableId + op + value(number). " +
    'kind=item → itemId + present(boolean), 예: {kind:"item",itemId:"조회한 ID",present:true}. ' +
    "kind=monsterSpecies → speciesId + present(boolean). 파티 또는 박스의 현재 보유 여부(과거 포획 이력 아님). " +
    "kind=partyKnowsSkill → skillId + present(boolean, 생략=true): 파티 배우·몬스터 파티 누군가가 그 스킬을 아는가(필드 스킬 게이트 — 바위깨기·나무베기·서핑·플래시. 막힌 길을 여는 페이지는 이 조건, 못 여는 안내 페이지는 present:false). " +
    "kind=badgeCount → op + value(number): 획득한 배지 수 비교(몬스터 캠페인 badges[].switchId 가 켜진 개수, 예 {kind:\"badgeCount\",op:\">=\",value:3} = 배지 3개 이상). 배지 N 의 스위치는 mx_badge_N. 「배지 N개 필요」 문은 place_badge_gate 가 이 조건으로 만든다. " +
    "kind=all|any → conditions[]. kind=not → condition. kind=selfSwitch → key + value(boolean).",
  properties: {
    kind: {
      type: "string",
      // 손으로 복사한 목록은 드리프트한다 — 실측으로 `run`(로그라이크 런)이 빠져 모델이 쓸 수 없었다.
      // 단일 진실 소스는 commandKindRegistry.CONDITION_KINDS 다.
      enum: [...CONDITION_KINDS],
    },
    state: { type: "string", enum: [...RELATIONSHIP_STATES] },
    switchId: { type: "string" },
    variableId: { type: "string" },
    itemId: { type: "string" },
    actorId: { type: "string" },
    value: { description: "switch/selfSwitch: boolean 필수. variable/friendshipAtLeast/badgeCount: number 필수. run: query별 boolean 또는 number." },
    speciesId: { type: "string", description: "monsterSpecies 조건: 조회한 몬스터 종 ID" },
    skillId: { type: "string", description: "partyKnowsSkill 조건: 조회한 스킬 ID(필드 스킬은 upsert_skill 의 fieldCommonEventId 가 있는 스킬)" },
    present: { type: "boolean", description: "item/actor/monsterSpecies 조건: true=보유/합류, false=미보유/미합류. 필수." },
    op: { type: "string", enum: ["==", ">=", "<=", ">", "<", "!="] },
    amount: { type: "integer" },
    phase: { type: "string", enum: ["morning", "day", "evening", "night"] },
    season: { type: "string", enum: ["spring", "summer", "fall", "winter"] },
    activity: { type: "string" },
    result: { type: "string", enum: ["victory", "defeat", "escape"] },
    key: { type: "string", enum: ["A", "B", "C", "D"], description: "selfSwitch 키" },
    npcKey: { type: "string", description: "friendshipAtLeast 대상. 비우면 이 이벤트 characterId" },
    eventId: { type: "string", description: "eventSeesPlayer: 보는 이벤트 id. 경비·집주인이 여럿이면 빈 문자열로 두고 watchers 로 고른다." },
    range: { type: "integer", description: "eventSeesPlayer: 시야 칸 수(기본 5). 벽과 다른 방은 늘 막는다(sameRoom:false 면 벽·방 무시)." },
    watchers: {
      type: "object",
      description: 'eventSeesPlayer: eventId 대신 «이 맵에서 맞는 누구든». 예 {kind:"eventSeesPlayer",eventId:"",watchers:{name:"경비"},range:6} = 이름에 «경비»가 든 이벤트 중 하나라도 보면 참. 주어진 칸을 모두 만족해야 한다.',
      properties: {
        characterId: { type: "string", description: "이벤트 characterId" },
        name: { type: "string", description: "이벤트 이름에 든 낱말(예: 경비)" },
        locationId: { type: "string", description: "이 명명 로케이션 안에 선 이벤트" },
      },
    },
    doorsBlock: { type: "boolean", description: "eventSeesPlayer: true 면 문 이벤트 칸도 시선을 막는다(닫힌 문). 생략 = 문은 막지 않는다." },
    darkness: {
      type: "object",
      description: "eventSeesPlayer: 밤·어둠에 줄어드는 시야. night = 밤 시간대 거리, dark = 조명 어둠(ambient)이 darkAmbient(기본 0.6) 이상일 때 거리.",
      properties: { night: { type: "integer" }, dark: { type: "integer" }, darkAmbient: { type: "number" } },
    },
  },
  required: ["kind"],
  additionalProperties: true,
};

/**
 * 이벤트 커맨드 — 조건은 CONDITION_SCHEMA로 분리한다. `kind` 로 분기하는 넓은 유니온이다. 전 variant 를 나열하면 스키마가 수백 줄이
 * 되고 노출 토큰이 폭증하므로 `kind` 와 최빈 필드만 선언한다. 값 검증은 커맨드 컴파일러가 한다.
 */
const COMMAND_LEAF_SCHEMA: JsonSchema = {
  type: "object",
  description:
    'Command 예: {kind:"changeItem",itemId:"조회한 ID",op:"-=",amount:1}, ' +
    '{kind:"setSwitch",switchId:"조회한 ID",value:true}, {kind:"triggerEnding",endingId:"정의한 ID"}. ' +
    '대사는 {kind:"text",body:"…"} — say·fade 는 컷신(script_cutscene·epilogue) 비트 kind 라서 ' +
    '이벤트 commands 에 넣으면 kind enum 에서 거부된다. ' +
    'triggerEnding의 endingId 생략 시 조건으로 선택한다. switch/item은 조건 kind이며 실행 명령이 아니다.',
  properties: {
    // kind 를 자유 문자열로 두면 모델이 존재하지 않는 kind 를 만들어 보낸다(2026-08-23 실측:
    // pages[0].choices[0].commands[0].kind 가 unknown 으로 거부). 단일 진실 소스 enum 을 노출한다.
    kind: { type: "string", enum: [...COMMAND_KINDS] },
    text: { type: "string" },
    // 단일 type/union 금지 provider 계약 때문에 다형 값만 type을 생략한다.
    // 타입과 필수 값은 기존 kind별 커맨드 shape 검증기가 엄격히 검사한다.
    value: {
      description: 'setSwitch: boolean 또는 "toggle" 또는 {kind:"var",id}. setVariable: number 또는 {kind:"var",id}. setSelfSwitch/setFlag: boolean. changeFactionStance: number.',
    },
    op: { type: "string", enum: ["=", "+=", "-=", "*=", "/="], description: "changeItem/changeGold: =|+=|-=. setVariable: =|+=|-=|*=|/=. 아이템 지급은 changeItem + itemId + op:+= + amount." },
    endingId: { type: "string", description: "triggerEnding 대상 ending ID. 생략하면 조건에 맞는 엔딩을 선택." },
    id: { type: "string" },
    mapId: { type: "string" },
    x: { type: "integer" },
    y: { type: "integer" },
    amount: { type: "integer" },
    itemId: { type: "string" },
    speciesId: { type: "string", description: "giveMonster: 조회한 monsterSpecies ID" },
    level: { type: "integer", description: "giveMonster: 지급할 몬스터의 레벨" },
    // kind 별 필수 참조 필드. 여기 없으면 Gemini 계열은 선언된 칸(speaker·itemId·fields·text)에 id 를 밀어 넣는다
    // (2026-09-24 실측: battleProcessing troopId 를 13번 연속 다른 칸에 넣어 거부, changeParty 는 speciesId 로 보냄).
    troopId: { type: "string", description: "battleProcessing: 조회한 troop ID(트레이너·관장·야생 무리)" },
    recipeId: { type: "string", description: "craftRecipe: system.craftRecipes 의 제작법 ID(upsert_craft_recipe 로 만든 것)" },
    recipeIds: {
      type: "array", items: { type: "string" },
      description: "openCraftShop: 공방에 내놓을 제작법 ID 목록(생략=전부). 재료를 모아 물건을 만드는 장인·공방·대장간 제작은 " +
        "choices+craftRecipe+fork+gotoLabel 로 짜지 말고 {kind:\"openCraftShop\",speaker:\"장인 이름\",title:\"공방 이름\"} 한 줄로 쓴다 — " +
        "재료 개수·골드 표시, 모자란 줄 흐림+이유, 제작 후 같은 창 복귀, «그만둔다»를 명령이 다 한다.",
    },
    title: { type: "string", description: "openCraftShop: 창 제목(예: 니나의 공방)" },
    canEscape: { type: "boolean", description: "battleProcessing: 도망 허용" },
    canLose: { type: "boolean", description: "battleProcessing: 져도 게임 오버 없이 계속" },
    actorId: { type: "string", description: "changeParty/changeExp/changeLevel/learnSkill/changeActorHp 등: 조회한 actor ID(몬스터 종 ID 아님)" },
    action: { type: "string", description: "changeParty: add|remove|lead(선두 교대 — 그 배우를 맨 앞으로, 필드 주인공 그림이 바뀐다). learnSkill: learn|forget(forget 은 직업·배우 레벨이 주는 스킬까지 지운다 — 다시 learn 하면 돌아온다)." },
    skillId: { type: "string", description: "learnSkill: 조회한 skill ID" },
    eventId: { type: "string", description: "moveEvent/callMapEvent: 대상 이벤트 ID" },
    commonEventId: { type: "string", description: "callCommonEvent: 공통 이벤트 ID" },
    scheduleId: { type: "string", description: "planSchedule/runSchedule: 일정표 ID (upsert_schedule 로 만든 것)" },
    slotCount: { type: "integer", description: "planSchedule: 사용할 칸 수(비우면 전부, 1~14)" },
    slotVariableId: { type: "string", description: "runSchedule: 실행 중인 칸 번호(1부터)를 담을 변수 ID(선택)" },
    ms: { type: "integer", description: "wait: 기다릴 밀리초" },
    switchId: { type: "string" },
    variableId: { type: "string" },
    label: { type: "string" },
    key: { type: "string", description: "setSelfSwitch 키 A|B|C|D" },
    delta: { type: "integer", description: "changeFriendship 변화량(호감은 변수가 아니라 이 명령으로 올린다 — ESC 관계 화면·호감 HUD·호감 엔딩이 이 값만 읽는다)" },
    npcKey: { type: "string", description: "changeFriendship/getFriendship: 호감을 올릴 인물의 characterId(place_npc/make_villager 의 characterId). 비우면 이 이벤트의 characterId. 선택지 분기 안에서 인물을 고르는 장면이면 반드시 적는다." },
    speaker: { type: "string" },
    body: { type: "string", description: "text 대사 본문" },
    // enum 을 두지 않는다 — 같은 키를 changeFace(left·right)·displayTextSettings(top·center·bottom)도 쓴다.
    position: { type: "string", description: "text: 이 줄의 대화창 위치 auto|top|center|bottom(생략=문장 표시 설정; auto=화면 속 주인공을 안 가리는 쪽, 주인공이 화면 아래쪽이면 top). changeFace: left|right. displayTextSettings: top|center|bottom. 흉상·전신 초상이 있는 줄은 위치와 상관없이 항상 아래로 나온다(초상 없는 줄만 이 설정을 따른다)." },
    commandId: { type: "string", description: "m2Command id, 예: m2-098-change-enemy-hp. 주인공 모습 바꾸기(변신·효과·옷 갈아입기)는 m2-024-change-actor-graphic + fields {target:actorId, value:charset 검색 id(\"charset:<텍스처>:<칸>\") 또는 텍스처 키, characterIndex:0~7}" },
    fields: { type: "object", additionalProperties: true, description: 'm2Command 필수 필드 객체. 예: {target:"all",operation:"remove",value:10}' },
  },
  required: ["kind"],
  // variant 전용 필드는 커맨드 shape 검증기가 본다.
  additionalProperties: true,
};

/** 설명만 뺀 사본 — 필드 이름·형·enum·required 는 그대로 둔다(Gemini 는 선언 안 된 필드를 보내지 않는다). */
function withoutDescriptions(schema: JsonSchema): JsonSchema {
  const strip = (value: unknown): unknown => Array.isArray(value)
    ? value.map(strip)
    : value && typeof value === "object"
      ? Object.fromEntries(Object.entries(value).filter(([key]) => key !== "description").map(([key, inner]) => [key, strip(inner)]))
      : value;
  return strip(schema) as JsonSchema;
}

// 분기 안 Command 는 바깥 Command 와 같은 형식이다. 분기 필드 6개가 설명까지 통째로 복사하면 Command 스키마 하나가 3.2만 자였고
// upsert_event·place_npc·make_villager 가 각각 7만 자를 넘었다(2026-10-07 조수 시험: NPC 과제 한 호출에 약 2만 토큰).
// 설명은 바깥 Command 에 한 번만 두고, 분기 안에는 이름·형·enum 만 남긴다.
const COMMAND_BRANCH_ITEM_SCHEMA: JsonSchema = (() => {
  const base = withoutDescriptions(COMMAND_LEAF_SCHEMA);
  // kind 목록(1,250자)도 분기마다 반복하지 않는다 — 값은 바깥 Command 의 kind 와 같고, 실행기가 모든 깊이를 검사한다.
  return { ...base, description: "Command — 바깥 commands 의 Command 와 같은 형식(kind 값도 같다)", properties: { ...base.properties, kind: { type: "string" } } };
})();

// A finite schema avoids cyclic JSON/$ref on provider transports. Nested branch
// commands retain the same kind/field contract; runtime validates every depth.
export const COMMAND_SCHEMA: JsonSchema = {
  ...COMMAND_LEAF_SCHEMA,
  properties: {
    ...COMMAND_LEAF_SCHEMA.properties,
    prompt: { type: "string" },
    options: {
      type: "array",
      description:
        "choices: {text,branch} 선택지. presentItem: {itemId,branch} — 그 아이템을 냈을 때 실행할 Command[]. " +
        "증거 제시·아이템 보여주기는 choices+아이템 조건이 아니라 presentItem 으로 만든다. " +
        "battleProcessing 은 options 를 받지 않는다 — 전투 결과 분기는 branchOnResult:true + victoryBranch/defeatBranch/escapeBranch.",
      items: {
        type: "object",
        properties: {
          text: { type: "string", description: "choices 전용 선택지 문구" },
          itemId: { type: "string", description: "presentItem 전용: 정답으로 받을 아이템 ID" },
          branch: { type: "array", items: COMMAND_BRANCH_ITEM_SCHEMA },
          showWhen: {
            ...CONDITION_SCHEMA,
            description: "choices 전용: 이 조건이 참일 때만 이 줄이 보인다(거짓이면 목록에서 빠지고 번호가 당겨진다). " +
              "이미 받은 계약·이미 한 질문·아직 모르는 단서를 숨길 때. 예: {kind:\"switch\",switchId:\"조회한 ID\",value:false}. 페이지를 쪼개지 않는다.",
          },
          enableWhen: {
            ...CONDITION_SCHEMA,
            description: "choices 전용: 이 조건이 거짓이면 줄은 보이지만 흐리고 고를 수 없다(이유는 disabledText). " +
              "돈·물건·단서가 모자란 선택지를 보여 주되 막을 때. 예: {kind:\"gold\",op:\">=\",amount:50}.",
          },
          disabledText: { type: "string", description: "choices 전용: enableWhen 이 거짓일 때 흐린 줄 아래 보이는 이유 한 줄(예: 「은화 50 필요」)." },
        },
        required: ["branch"],
      },
    },
    cancelBehavior: { type: "string", enum: ["disallow", "choice1", "choice2", "choice3", "choice4", "choice5", "branch"],
      description: 'choices의 Esc 동작. 취소하면 아무 일 없이 종료: cancelBehavior:"branch",cancelBranch:[]. choice1~choice5는 취소 시 해당 선택지를 실행하므로 종료가 아니다. disallow는 취소 불가. branch일 때만 cancelBranch를 실행한다.' },
    cancelBranch: { type: "array", items: COMMAND_BRANCH_ITEM_SCHEMA, description: 'choices: cancelBehavior:"branch"일 때만 실행하는 취소 명령. 빈 배열이면 종료. choice1~choice5/disallow에서는 무시된다. presentItem: 아무것도 안 내고 닫았거나 보여줄 후보가 없을 때.' },
    itemIds: { type: "array", items: { type: "string" }, description: "shop: 파는 아이템 ID 목록(필수). presentItem: 목록 후보 — 생략하면 소지품 전체 — 단 정답(options[].itemId)이 모두 「중요한 물건」(pocket key, 또는 occasion never·가격 0)이면 소지한 중요한 물건만(증거 제시에 약이 섞이지 않는다). 소지한 것만 뜬다." },
    otherwiseBranch: { type: "array", items: COMMAND_BRANCH_ITEM_SCHEMA, description: "presentItem: options 에 없는(틀린) 아이템을 냈을 때." },
    consume: { type: "boolean", description: "presentItem: true 면 맞는 아이템을 1개 소모." },
    troopId: { type: "string", description: "battleProcessing·tacticsBattle: 싸울 부대(troop) ID" },
    width: { type: "number", description: "tacticsBattle: 격자 가로 칸 수(기본 8). tacticsBattle 은 이동+인접 공격 턴제 격자 전투, 결과는 victoryBranch/defeatBranch." },
    height: { type: "number", description: "tacticsBattle: 격자 세로 칸 수(기본 6)" },
    canEscape: { type: "boolean", description: "battleProcessing: 도주 허용(기본 true)" },
    canLose: { type: "boolean", description: "battleProcessing: 패배해도 게임 오버 없이 진행(기본 false). defeatBranch 를 쓰려면 true." },
    formation: { type: "string", enum: ["normal", "preemptive", "surprise", "backAttack", "pincer"], description: "battleProcessing: 개시 진형 강제(선제 공격·기습·백어택·협공). 생략 = 시스템 설정" },
    branchOnResult: {
      type: "boolean",
      description:
        "battleProcessing: true 면 전투 결과로 분기한다. 보스 처치 후 스위치·셀프 스위치를 켜는 명령은 victoryBranch 에 넣는다. " +
        '예: {kind:"battleProcessing",troopId:"조회한 ID",canEscape:false,canLose:false,branchOnResult:true,victoryBranch:[{kind:"setSelfSwitch",key:"A",value:true}]}',
    },
    victoryBranch: { type: "array", items: COMMAND_BRANCH_ITEM_SCHEMA, description: "battleProcessing(branchOnResult:true): 이겼을 때 실행할 Command[]" },
    defeatBranch: { type: "array", items: COMMAND_BRANCH_ITEM_SCHEMA, description: "battleProcessing(branchOnResult:true, canLose:true): 졌을 때 실행할 Command[]" },
    escapeBranch: { type: "array", items: COMMAND_BRANCH_ITEM_SCHEMA, description: "battleProcessing(branchOnResult:true, canEscape:true): 도망쳤을 때 실행할 Command[]" },
    branches: {
      type: "array",
      description:
        'chance: 가중치로 결과 하나를 뽑는다. 각 항목 {label?, weight, then: Command[]}. 빈 then 은 아무 일도 없음. '
        + '예: {kind:"chance",branches:[{label:"물약",weight:70,then:[{kind:"changeItem",itemId:"item_potion",op:"+=",amount:1}]},{label:"없음",weight:30,then:[]}]}',
      items: {
        type: "object",
        properties: {
          label: { type: "string", description: "chance: 결과 이름(목록·미리보기용)" },
          weight: { type: "number", description: "chance: 상대 가중치. 편집기에서 퍼센트로 보여 준다." },
          then: { type: "array", items: COMMAND_BRANCH_ITEM_SCHEMA, description: "chance: 이 결과가 뽑혔을 때 실행할 Command[]" },
        },
        required: ["weight", "then"],
      },
    },
    resultVariableId: { type: "string", description: "chance: 뽑힌 결과의 저장값(양수 가중 행만 0부터)을 쓸 변수 ID. 생략하면 저장하지 않는다." },
  },
};
/** 같은 도구 안에 Command 목록이 두 번째로 나올 때 쓰는 설명 없는 사본. 설명은 첫 commands 에 있다. */
export const COMMAND_SCHEMA_COMPACT: JsonSchema = { ...withoutDescriptions(COMMAND_SCHEMA), description: "Command — 형식과 필드 설명은 commands 의 Command 와 같다" };


/** `GraphicSpec` (eventCompile.ts): `{selectionId,query?}` | `{query}` | `{textureKey,characterIndex?}` | `{transparent:true}`. */
export const GRAPHIC_SPEC_SCHEMA: JsonSchema = {
  type: "object",
  description: "검색의 실제 칩 이미지를 확인한 뒤 {selectionId,query?}로 같은 후보를 선택한다. {query} | {textureKey,characterIndex} | {transparent:true}도 지원한다.",
  properties: {
    selectionId: { type: 'string', description: 'list_npc_graphics/list_resources의 charset:<시트>:<칸>을 그대로 복사. 프레임 계산은 도구가 한다. query를 함께 주면 원하는 외형과 일치하는지도 검사한다.' },
    query: { type: "string", description: "별칭 또는 자유 질의(예: '할머니', 'old woman')" },
    textureKey: { type: "string", description: "charset textureKey 직접 지정" },
    characterIndex: { type: "integer", description: "charset 내 캐릭터 인덱스(기본 0)" },
    transparent: { type: "boolean", description: "true면 투명 이벤트" },
  },
};

/** `SimplePage.face` / place_npc `face` — 두 지정 방식의 키 합집합. */
export const FACE_SCHEMA: JsonSchema = {
  type: "object",
  description: "{resourceId} 또는 {textureKey,characterIndex}. resourceId는 얼굴 낱장(48×48)·흉상(bust)·전신(full) 초상 id를 모두 받는다. list_resources(kind:faceset,portraitMode:bust|full)로 후보를 확인한다. 같은 인물의 초상만 고른다. 오른쪽(position:'right')에 세우는 업로드 흉상이 오른쪽을 보고 있으면 flipHorizontally:true 로 안쪽(대화 상대)을 보게 한다(공용 shared-modern-* 는 자동 반전이므로 flipHorizontally 금지). 생략 시 각 페이지 graphic의 검토된 짝 얼굴을 사용하며, 미검토·얼굴 없음·미등록은 추정하지 않는다.",
  properties: {
    resourceId: { type: "string", description: "얼굴 또는 초상 id. 예: easyrpg-faceset-actor1-07, shared-brown-headband-expressions-bust-base. id가 bust/full이면 큰 초상으로 표시된다." },
    position: { type: "string", enum: ["left", "right"] },
    flipHorizontally: { type: "boolean", description: "업로드 초상의 시선을 좌우 반전. 공용 shared-modern-* 은 자동 반전되므로 주지 않는다." },
    textureKey: { type: "string" },
    characterIndex: { type: "integer" },
  },
};

/**
 * `CutsceneBeat` (editor/cutscene) — 13 variant 유니온. 전 variant 키를 나열하면 스키마가 비대해지므로
 * `kind` enum + 최빈 필드만 선언하고 variant 전용 필드는 `additionalProperties` 로 허용한다.
 */
const CUTSCENE_BEAT_BASE_SCHEMA: JsonSchema = {
  type: "object",
  properties: {
    kind: {
      type: "string",
      // text·narrate 는 say 의 별칭 — 받아서 say 로 옮긴다(이벤트 명령 모양 {kind:"text",body} 가 enum 에서 통째로 튕기던 문제).
      enum: [
        "say", "moveActor", "camera", "picture", "music", "fade", "tint", "distort", "background", "flash", "animation", "shake", "changeTile", "wait", "parallel",
        "label", "jump", "switch", "transfer", "ending", "letterbox", "particles", "look", "emote", "weather", "text", "narrate",
        "approach", "faceEachOther", "faceToward", "exitVia", "enterVia", "clash",
      ],
    },
    // 선언하지 않은 칸은 일부 공급자(Gemini)가 아예 보내지 않는다 — 비트가 실제로 읽는 칸은 전부 여기 둔다(2026-10-02:
    // shake.intensity·flash.color·picture.resourceId·parallel.beats 가 빠져 있었다).
    action: { type: "string", description: "picture 비트: show|move|erase. music 비트: bgm|se|fade|stop." },
    pictureId: { type: "string", description: "picture 비트: 그림 번호(같은 번호로 move·erase)" },
    resourceId: { type: "string", description: "picture 비트: 그림 리소스 id. music 비트: 오디오 리소스 id." },
    scale: { type: "number", description: "picture 비트: 배율 %(100=원래 크기)" },
    opacity: { type: "number", description: "picture 비트: 불투명도 0~255" },
    rotation: { type: "number", description: "picture 비트: 회전(도)" },
    waitForPicture: { type: "boolean", description: "picture 비트: 이동이 끝날 때까지 기다림" },
    loop: { type: "boolean", description: "music 비트: 반복" },
    moves: {
      type: "array",
      description: "moveActor 비트: 이동 명령 [{kind:'move',dir:'up'},{kind:'turn',dir:'left'},{kind:'jump',dx,dy}]. 누구에게 다가가 말 걸기는 걸음을 늘어놓지 말고 approach 비트(또는 {kind:'approach',target:'@player'|이벤트 id,distance})·{kind:'turnToward',target} 를 쓴다",
      items: { type: "object", additionalProperties: true, properties: { kind: { type: "string" }, dir: { type: "string" } } },
    },
    actor: { type: "string", description: "moveActor 비트: target 대신 인물 이름. approach·faceToward·exitVia·enterVia 비트: 움직이는 인물('player' 또는 이벤트 id·이름). say 비트: 말하는 맵 위 인물(비우면 speaker 이름으로 찾음)." },
    to: { type: "string", description: "say 비트: 듣는 인물('player'·이벤트 id). 비우면 NPC 대사는 주인공, 주인공 대사는 방금 말한 NPC. 말하는 인물이 이쪽으로 자동으로 돈다." },
    calling: { type: "boolean", description: "say 비트: 멀리서 부르는 한마디(가게 점원 인사·길 건너 이름 부르기). 대화는 approach 로 붙인 뒤에 한다." },
    autoFace: { type: "boolean", description: "say 비트: false 면 말하는 인물이 듣는 쪽으로 돌지 않는다(등 돌린 채 말하기 같은 의도된 연출만)." },
    distance: { type: "integer", minimum: 0, maximum: 6, description: "approach 비트: 대상에서 몇 칸 떨어져 설지(기본 1 = 바로 옆, 대화 거리. 0 = 칸 x,y 그 자리로 걸어가기)." },
    door: { type: "string", description: "exitVia·enterVia 비트: 문(이동) 이벤트 id·이름. 비우고 x,y 를 주면 그 칸, 둘 다 없으면 인물에게서 가장 가까운 문·이동 이벤트." },
    dir: { type: "string", enum: ["up", "down", "left", "right"], description: "enterVia 비트: 문 칸에서 들어서는 걸음 방향(생략 시 걸을 수 있는 쪽, 아래 우선)." },
    se: { type: "string", description: "exitVia·enterVia 비트: 문 여는 소리 리소스 id(\"\" = 소리 없음, 생략 = 기본 문 소리)." },
    closeSe: { type: "string", description: "exitVia·enterVia 비트: 문 닫는 소리 리소스 id(\"\" = 소리 없음)." },
    a: { type: "string", description: "faceEachOther 비트: 첫 인물('player'·이벤트 id)." },
    b: { type: "string", description: "faceEachOther 비트: 둘째 인물('player'·이벤트 id)." },
    ms: { type: "integer", description: "wait 비트: 기다릴 밀리초" },
    name: { type: "string", description: "label·jump 비트: 라벨 이름" },
    color: { type: "string", description: "flash 비트: 번쩍일 색(white·red·#rrggbb). tint 비트: 색조 이름(sepia·night·neutral …)." },
    intensity: { type: "number", description: "shake 비트: 1|3|6|10(약하게~매우 강하게, 기본 3). weather 비트: 0~1(기본 0.5)." },
    axis: { type: "string", enum: ["both", "horizontal", "vertical"], description: "shake 비트: 흔들 축. 지진·발소리=vertical, 부딪힘=horizontal, 폭발=both(기본)." },
    show: { type: "boolean", description: "letterbox 비트: false 면 띠를 걷는다(기본 true)." },
    size: { type: "number", minimum: 0, maximum: 25, description: "letterbox 비트: 띠 하나의 두께 %(기본 12)." },
    keep: { type: "boolean", description: "letterbox 비트: true 면 컷신이 끝나도 띠를 남긴다(기본은 자동으로 걷힘)." },
    preset: {
      type: "string",
      enum: [...PARTICLE_PRESETS],
      description: "particles 비트: sparkle=반짝임(보물·축복) magic=마법 기운 heal=회복 빛 fire=불티 smoke=연기(사라짐) dust=흙먼지(착지) explosion=폭발 splash=물보라 paper=흩날리는 서류(부딪힘) petals=꽃잎.",
    },
    sizePercent: { type: "integer", minimum: 25, maximum: 400, description: "particles 비트: 입자 크기 %(기본 100). 1배 화면에서 점으로 보이는 부딪힘 서류·폭발은 200 안팎." },
    pose: {
      type: "string",
      enum: [...SPRITE_POSES],
      description: "look 비트: fallen=옆으로 쓰러짐 fallenLeft=반대로 쓰러짐 crouch=웅크림 float=둥실 뜸 slash=공격·베기 guard=방어 hurt=피격 push=밀치기 normal=보통.",
    },
    shiver: { type: "boolean", description: "look 비트: 고속 좌우 떨림(난투·피격·분노)." },
    squash: { type: "number", minimum: 0.5, maximum: 1.4, description: "look 비트: 세로 압축률(0.8=피격 스쿼시, 1.08=돌진 스트레치)." },
    rounds: { type: "integer", minimum: 1, maximum: 4, description: "clash 비트: 공방 합 수(기본 2)." },
    pace: { type: "string", enum: ["slow", "normal", "fast"], description: "clash 비트: 템포 — slow(느리고 묵직·지친 싸움) · normal · fast(급박·난타)." },
    mood: { type: "string", enum: ["comic", "serious", "heavy", "desperate"], description: "clash 비트: 분위기 — comic(말풍선·경쾌) · serious(말풍선 없음·대치 정적·진지) · heavy(강한 일격) · desperate(지치고 비틀거리는 싸움)." },
    finisher: { type: "string", enum: ["none", "knockback", "kneelA", "kneelB", "fallA", "fallB"], description: "clash 비트: 마무리 동작(none·knockback·kneelA·kneelB·fallA·fallB)." },
    extraPairs: {
      type: "array",
      maxItems: 3,
      description: "clash 비트: 동시 다인 난투용 추가 페어(최대 3쌍 추가 = 최대 8명 동시 격돌).",
      items: {
        type: "object",
        properties: {
          a: { type: "string" },
          b: { type: "string" },
          dir: { type: "string", enum: ["up", "down", "left", "right"] },
        },
        required: ["a", "b"],
      },
    },
    tint: { type: "string", description: "look 비트: 인물 색 — red·blue·green·yellow·purple·gray·black·white·none(원래 색) 또는 #rrggbb." },
    tintFill: { type: "boolean", description: "look 비트: true 면 tint 색으로 통째로 칠한다(black=실루엣, white=피격 번쩍임)." },
    flip: { type: "boolean", description: "look 비트: 좌우 뒤집기" },
    angle: { type: "number", description: "look 비트: 기울기(도)" },
    afterimage: { type: "boolean", description: "look 비트: 움직일 때 잔상(빠른 이동·순간이동·유령)" },
    alpha: { type: "number", minimum: 0, maximum: 1, description: "look 비트: 불투명도 0~1(유령 0.5~0.7)" },
    reset: { type: "boolean", description: "look 비트: 먼저 원래 모습으로 되돌린 뒤 나머지 칸을 적용" },
    emote: { type: "string", enum: [...EMOTE_KINDS], description: "emote 비트: 머리 위 말풍선. 놀람=exclamation, 의문=question, 호감=heart, 화남=anger, 당황=sweat, 침묵=ellipsis, 잠=sleep, 깨달음=idea." },
    weather: { type: "string", enum: ["none", "rain", "storm", "snow", "fog", "meteor", "petals"], description: "weather 비트: 날씨(컷신 뒤에도 남는다)" },
    // 진행 비트: switch{switchId|key,value} · transfer{mapId,x,y,facing,fade} · ending{endingId}
    switchId: { type: "string", description: "switch 비트: 켤 전역 스위치 id" },
    key: { type: "string", enum: ["A", "B", "C", "D"], description: "switch 비트: 이 이벤트의 셀프 스위치(switchId 대신)" },
    value: { type: "boolean", description: "switch 비트: 기본 true" },
    mapId: { type: "string", description: "transfer 비트: 옮길 맵 id" },
    facing: { type: "string", enum: ["up", "down", "left", "right", "retain"], description: "transfer 비트: 도착 후 방향" },
    fade: { type: "string", enum: ["black", "white", "none"], description: "transfer 비트: 전환 페이드(기본 black)" },
    animationId: { type: "string", description: "animation 비트: 게임에 등록된 전투 애니메이션 id(예: anim_scarloxy_fire). target(기본 player)의 몸 위에서 재생한다." },
    endingId: { type: "string", description: "ending 비트: define_ending 으로 정의한 엔딩 id" },
    speaker: { type: "string" },
    text: { type: "string", description: `say 본문. 인라인 태그를 쓸 수 있다(여는 태그는 [/] 로 닫음):\n${dialogueInlineTagGuideLines().join("\n")}` },
    lines: { type: "array", items: { type: "string" } },
    emotion: { type: "string" },
    autoAdvance: { type: "boolean" },
    context: {
      type: "string",
      enum: [...DIALOGUE_CONTEXT_IDS],
      description: "say 전용 대사 종류. narration(내레이션)·thought(속마음)·whisper·shout·radio·sign(표지판)·letter(편지)·system(안내). 일반 대사는 생략.",
    },
    style: {
      type: "string",
      description: `say 비트: 이 대사만 다른 대화창(${DIALOGUE_STYLE_IDS.join("|")}, 보통 생략). clash 비트: 싸움 양식(duel|brawl|shove|cross).`,
    },
    container: { type: "string", enum: [...DIALOGUE_CONTAINER_IDS], description: `say 전용 대사 그릇:\n${dialogueContainerGuideLines().join("\n")}\n마을 사람 잡담은 bark, 무전·동료 한마디는 corner.` },
    position: { type: "string", enum: ["auto", "top", "center", "bottom"], description: `say 전용. 대화창 위치. 생략/auto = 화면 속 주인공을 가리지 않는 쪽으로 자동. top·center·bottom = 고정(그림·인물이 화면 아래쪽에 있으면 top). 흉상·전신 초상이 있는 줄은 위치와 상관없이 항상 아래로 나온다(초상 없는 줄만 이 설정을 따른다).` },
    face: FACE_SCHEMA,
    direction: { type: "string", enum: ["in", "out"] },
    target: { type: "string" },
    eventId: { type: "string" },
    mode: { type: "string" },
    x: { type: "integer" },
    y: { type: "integer" },
    durationMs: { type: "integer" },
    label: { type: "string" },
    wait: { type: "boolean" },
    // 카메라 배율. CutsceneCameraBeat.zoom 이 이미 받고 있었지만 스키마에 없어 모델이 쓸 수
    // 없었다(실측 2026-09-22) — 고해상도 배경을 1:1로 쓰려면 이 값이 필요하다.
    zoom: {
      type: "number",
      minimum: 0.25,
      maximum: 6,
      description: "camera 비트 전용. 배율(0.25~6, 기본 1). 고해상도 화면에서 클래식 시야(20x15 타일)를 유지하려면 해상도/타일크기의 비율을 쓴다 — 1440x1080 이면 4.5.",
    },
    offsetX: { type: "integer" },
    offsetY: { type: "integer" },
    // 화면 왜곡 비트 — 수중·꿈·시간 왜곡·회상 진입. 끄려면 effect "clear".
    effect: {
      type: "string",
      enum: ["wave", "mosaic", "rotate", "clear"],
      description: "distort 비트 전용: wave=줄마다 흔들리는 물결, mosaic=모자이크 블록, rotate=화면 기울기, clear=왜곡 모두 끄기. 컷신이 끝나도 남으므로 끝에 clear 를 넣을지 정한다.",
    },
    amount: {
      type: "number",
      description: "distort 비트 전용 세기: wave px 0~16(기본 4), mosaic 블록 px 0~32(기본 8), rotate 도 -180~180(기본 8). 0 이면 그 효과만 끈다.",
    },
    blendMode: {
      type: "string",
      enum: ["normal", "add", "screen", "multiply"],
      description: "picture 비트의 겹치기: add=빛기둥·불꽃·유령(밝게 더함), screen=부드러운 빛, multiply=그림자·핏빛 물들임. 생략=normal.",
    },
    easing: {
      type: "string",
      enum: ["linear", "easeIn", "easeOut", "easeInOut"],
      description: "camera·picture 비트의 움직임 곡선. 생략=일정하게. 카메라가 인물로 다가가 멈출 때 easeOut, 무게 있는 팬은 easeInOut.",
    },
    // 먼 배경(파노라마) 비트 — 회상·꿈에서 구름을 서서히 멈추기. 맵 배경 저작은 set_map_properties.background.
    flowPercent: {
      type: "number",
      minimum: 0,
      maximum: 400,
      description: "background 비트 전용: 배경 흐름 배율 %(100=맵에 저작한 속도, 0=멈춤). durationMs 동안 서서히 바뀐다.",
    },
    imageId: { type: "string", description: "background 비트 전용: 첫 장 배경 그림을 이것으로 바꾼다(생략하면 그림 유지)." },
  },
  // kind 는 필수로 두지 않는다 — 스키마 검사가 run 전에 호출을 통째로 거절해, 칸으로 짐작해 고칠 기회가 없었다
  // (canonicalizeSayBeatAliases 가 채우고 경고한다. 짐작할 칸이 없으면 validateCutscene 이 거절).
  additionalProperties: true,
};

/** 공급자 전송은 순환 $ref 를 못 쓴다 — parallel 의 안쪽 비트는 한 단계만 같은 모양으로 펼친다. */
export const CUTSCENE_BEAT_SCHEMA: JsonSchema = {
  ...CUTSCENE_BEAT_BASE_SCHEMA,
  properties: {
    ...CUTSCENE_BEAT_BASE_SCHEMA.properties,
    beats: { type: "array", description: "parallel 비트: 동시에 실행할 비트들(예: particles·shake·flash 를 한 번에)", items: CUTSCENE_BEAT_BASE_SCHEMA },
  },
};

/** Native EventPage input for the partial-update tool, not a SimplePage compiler. */
export const NATIVE_EVENT_PAGE_SCHEMA: JsonSchema = {
  type: "object",
  description: "EventPage. pages 지정은 페이지 배열 전체 교체다. 생략한 필수 페이지 필드는 기본값으로 보완한다. " +
    "대사/선택/효과는 commands에만 둔다: {kind:'choices',options:[{text:'선택',branch:[{kind:'triggerEnding',endingId:'정의한 ID'}]}]}. " +
    "page.choices/lines/showText/messages/text/face 및 graphic.query/textureKey/characterIndex는 지원하지 않는다. SimplePage는 place_npc/make_villager를 사용하라.",
  properties: {
    id: { type: "string" },
    name: { type: "string" },
    conditions: { type: "array", items: CONDITION_SCHEMA, description: "모든 조건이 참인 마지막 페이지를 실행. 기본 페이지를 먼저, 조건 페이지를 뒤에 둔다." },
    commands: { type: "array", items: COMMAND_SCHEMA },
    trigger: {
      type: "object",
      properties: { kind: { type: "string", enum: ["action", "touch", "playerTouch", "eventTouch", "auto", "parallel"] } },
      required: ["kind"],
    },
    graphic: {
      type: "object",
      properties: {
        sprite: {
          type: "object",
          properties: { id: { type: "string" }, type: { type: "string", enum: ["bundled", "uploaded"] } },
          required: ["id", "type"],
        },
        direction: { type: "string", enum: ["down", "left", "right", "up"] },
        pattern: {
          type: "integer",
          description: "스프라이트 시트의 프레임 번호이며 characterIndex(캐릭터 슬롯)가 아니다. " +
            "charset 슬롯 0~7의 아래방향 정지 프레임은 25,28,31,34,73,76,79,82. " +
            "list_resources(kind:'charset') / list_npc_graphics 결과의 nativeGraphic을 graphic에 그대로 사용하라.",
        },
        transparent: { type: "boolean" },
        scale: { type: "number" },
        blendMode: {
          type: "string",
          enum: ["normal", "add", "screen", "multiply"],
          description: "아래 화면과 섞는 법. add=불꽃·빛기둥·유령·마법진처럼 밝게, screen=부드러운 빛, multiply=그림자·물들임. 생략=normal.",
        },
        pose: {
          type: "string",
          enum: ["seated"],
          description: "의자 칸(타일 태그 「의자」)에 앉은 사람은 seated — 선 자세 그림을 조금 내리고 아랫단을 잘라 의자가 사람 아래로 보인다. 서 있는 사람·의자 아닌 칸에는 쓰지 않는다(run_lint scene-seated-standing/scene-seated-off-chair). 생략=선 자세.",
        },
      },
    },
    priority: { type: "string", enum: ["below", "same", "above"] },
    overlapForbidden: { type: "boolean" },
    animationType: {
      type: "string",
      enum: [...EVENT_ANIMATION_TYPES],
      description: "페이지 애니메이션 유형. 멈춰 있는 대상은 fixedGraphic(방향·프레임 고정), 걸어 다니는 캐릭터 기본은 normal. none 같은 값 금지 — 런타임이 조사 조작을 죽인다.",
    },
    footprint: {
      type: "object",
      properties: { width: { type: "integer" }, height: { type: "integer" } },
      required: ["width", "height"],
    },
    passRows: { type: "integer" },
    interaction: {
      type: "object",
      properties: {
        kind: { type: "string", enum: ["pushable", "hiding"] },
        directions: { type: "array", items: { type: "string", enum: ["down", "left", "right", "up"] } },
        sound: { type: "string", description: "pushable 전용: 밀 때 울리는 효과음 리소스 id(예: cc0-sound-puzzle-stone-push)." },
        enterSe: { type: "string", description: "hiding 전용: 숨는 순간 효과음(사물함 문 닫히는 소리)" },
        exitSe: { type: "string", description: "hiding 전용: 나오는 순간 효과음(생략 = enterSe)" },
        heldSe: { type: "string", description: "hiding 전용: 숨어 있는 동안 반복해 깔리는 소리(심장 고동). BGM·BGS 를 끊지 않는다" },
      },
      required: ["kind"],
    },
    movement: {
      type: "object",
      properties: {
        type: { type: "string", enum: ["fixed", "random", "approach", "custom", "living", "chase", "fly"], description: "fly = 새·나비 같은 장식이 칸에 묶이지 않고 맵 위를 자유롭게 날다 가끔 지붕·땅에 앉는다(우선순위 above 권장)." },
        speed: { type: "number" },
        frequency: { type: "number" },
        sightRange: { type: "number" },
        giveUpRange: { type: "number" },
        pathfind: { type: "boolean" },
        moveIntervalMs: { type: "number" },
        sightAlert: { type: "object", description: "chase 전용. 시야에 처음 든 순간 {emote,holdMs} 말풍선+멈춤 뒤 추격. emote:null 이면 말풍선 없이(호러)" },
        quietBreath: { type: "boolean", description: "chase 전용: 숨 고를 때 땀 말풍선을 띄우지 않는다(호러)" },
        footsteps: { type: "object", description: "걸을 때 발소리 {se, everySteps?(기본 2), radius?(칸, 기본 10), volume?(0..1)} — 주인공과 걸음 거리로 커지고 좌우로 갈린다", properties: { se: { type: "string" }, everySteps: { type: "integer" }, radius: { type: "number" }, volume: { type: "number" } }, required: ["se"] },
        approachStyle: { type: "string", enum: ["walk", "dash", "pounce", "hop", "swoop", "lumber", "float", "slither"], description: "chase 전용 다가오는 방식 — dash 질주(늑대)·pounce 아치 도약(거미)·hop 통통(슬라임)·swoop 들쭉날쭉 급강하(박쥐)·lumber 느리지만 끈질김(골렘)·float 부유(유령)·slither S자(뱀)" },
        chaseBrain: { type: "string", enum: ["auto", "smart", "beast", "knight", "ghost", "classic"], description: "chase 전용 성격 — auto(생략, 다가오는 방식으로)·smart 발소리 듣고 앞질러 막고 감쌈·beast 멀리서 냄새 맡고 곧장 돌진·knight 넓게 보고 포위해 퇴로 끊기·ghost 벽 통과+벽 너머 시야·classic 예전(시야로만)" },
      },
      description: "EventPageMovement. custom는 route:MoveRoute, living은 living:NpcLivingMovement, chase는 pursuit:ChaseAcrossMaps를 추가할 수 있다.",
      additionalProperties: true,
    },
  },
};

/** `SimplePage` (types.ts) — place_npc/make_villager 등이 받는 고수준 페이지. */
export const SIMPLE_PAGE_SCHEMA: JsonSchema = {
  type: "object",
  properties: {
    lines: { type: "array", description: "대사 줄", items: { type: "string" } },
    showText: { type: "array", description: "lines 별칭", items: { type: "string" } },
    messages: { type: "array", description: "lines 별칭", items: { type: "string" } },
    text: { type: "string", description: "단일 대사" },
    name: { type: "string", description: "페이지 표시 이름(예: '촌장 · 기본'). 생략 시 NPC 이름" },
    graphic: GRAPHIC_SPEC_SCHEMA,
    face: FACE_SCHEMA,
    choices: {
      type: "array",
      description: "선택지. 선택 결과(합류 changeParty·전투 battleProcessing·setSwitch 등)는 각 선택지의 commands에 넣는다 — 비우면 골라도 아무 일도 없다.",
      items: {
        type: "object",
        properties: {
          text: { type: "string" },
          commands: { type: "array", description: "이 선택지를 고르면 실행할 Command[] (branch로 보내도 commands로 읽는다)", items: COMMAND_SCHEMA_COMPACT },
          showWhen: { ...CONDITION_SCHEMA, description: "참일 때만 이 선택지가 보인다(이미 받은 계약·이미 들은 질문 숨기기)." },
          enableWhen: { ...CONDITION_SCHEMA, description: "거짓이면 보이지만 흐리고 고를 수 없다. 이유는 disabledText." },
          disabledText: { type: "string", description: "enableWhen 이 거짓일 때 흐린 줄 아래 이유 한 줄." },
        },
        required: ["text"],
      },
    },
    conditions: {
      type: "array",
      description:
        "이 페이지가 활성화되는 '등장 조건'(EventPageCondition[]). 모든 조건이 참이어야 활성 후보가 된다. 빈 배열=무조건. "
        + "런타임은 조건이 맞는 **마지막** 페이지 하나만 실행하므로, 조건 없는 페이지를 여러 장 만들면 마지막 1장만 나오고 앞 장은 죽는다. "
        + "상태별 NPC는 페이지마다 서로 다른 조건을 걸어라(기본=빈 배열, 그다음 selfSwitch/switch/timePhase/friendshipAtLeast 등).",
      items: CONDITION_SCHEMA,
    },
    commands: { type: "array", description: "Command[]", items: COMMAND_SCHEMA },
  },
};

/** `LightSource` (project/types/events). `at` 은 `{x,y}` | `{eventId}` | `"player"` 유니온이라 키 합집합. */
export const LIGHT_SOURCE_SCHEMA: JsonSchema = {
  type: "object",
  properties: {
    id: { type: "string" },
    at: {
      type: "object",
      description: "광원 자리(객체). 플레이어를 따라가는 빛(손전등) = {kind:'player'}, 칸 = {x,y}, 이벤트 = {eventId}.",
      properties: { kind: { type: "string", enum: ["player"], description: "플레이어를 따라가는 빛" }, x: { type: "integer" }, y: { type: "integer" }, eventId: { type: "string" } },
    },
    radius: { type: "number", description: "빛 반경, 칸(타일) 단위 — 손등불 3~4, 방 하나 6~8. 픽셀 값(48·72)을 넣으면 맵 전체가 밝아져 어둠이 사라진다." },
    intensity: { type: "number", description: "0~1" },
    color: { type: "string" },
    flicker: { type: "boolean" },
    cone: {
      type: "object",
      description: "부채꼴 빛(경비 등불 시야·손전등): {degrees:20~180, facing?}. at 이 이벤트면 그 이벤트가 바라보는 쪽으로 돌며 바닥에 시야 모양이 그대로 보인다. 칸·주인공 앵커는 facing(기본 down / 주인공은 보는 쪽).",
      properties: { degrees: { type: "number" }, facing: { type: "string", enum: ["up", "down", "left", "right"] } },
      required: ["degrees"],
    },
    edge: { type: "string", enum: ["soft", "hard"], description: "빛 가장자리. soft(기본) = 바깥으로 사위는 등불. hard = 끝까지 버티다 원 테두리에서 끊긴다 — 「이 빛 안에 들면 들킨다」 같은 규칙 빛(시야 등불)에." },
  },
  required: ["id", "radius"],
  // at 을 'player' 문자열로 보내는 경로를 스키마가 막지 않도록 자유 필드를 허용한다.
  additionalProperties: true,
};

/** `{itemId, amount}` 보상/재고 항목. */
export const ITEM_AMOUNT_SCHEMA: JsonSchema = {
  type: "object",
  properties: { itemId: { type: "string" }, amount: { type: "integer" } },
  required: ["itemId"],
};

/** 마을 집 계획 — plan_village/author_village/village 세션이 공유하는 `houses`/`housePlans` 항목. */
export const VILLAGE_HOUSE_PLAN_SCHEMA: JsonSchema = {
  type: "object",
  properties: {
    fence: { type: "boolean", description: "이 집만 울타리(기본 없음). 중요한 집에만 지정." },
    kitId: { type: "string", description: "집 킷 id" },
    ownerName: { type: "string" },
    interior: { type: "boolean", description: "내부 맵 생성 여부" },
    door: { type: "boolean", description: "문 자동(기본 true)" },
    wings: { type: "array", description: "집 동 bbox", items: RECT_SCHEMA },
    yard: {
      type: "array",
      description:
        "마당 꾸밈 태그(firewood|mailbox|pot|jar|bench_h|bench_v|flowers|fruit_box|wood_box|table_h|chair|sign). 개수는 같은 태그를 여러 번.",
      items: { type: "string" },
    },
  },
};

/**
 * 방 하네스 세션/파이프라인의 파괴적 재시공 옵트인.
 *
 * 기본은 거부(`map-exists`)다 — 존재 검사 없이 대입하던 시절 기존 실내 맵이 무음으로 지워졌다
 * (2026-08-29 modify 진단). 모델이 정말 폐기를 의도할 때만 이 플래그를 켠다.
 */
export const REPLACE_EXISTING_SCHEMA: JsonSchema = {
  type: "boolean",
  description:
    "기존 맵 id 를 대상으로 삼을 때만 true. 그 맵의 타일·이벤트가 전부 삭제되고 빈 방으로 교체된다. "
    + "기존 맵을 고치려는 요청이면 이 플래그를 쓰지 말고 fill_region/tile_erase 를 써라.",
};

/** 마을 NPC 계획 — `{name, lines?}`. */
export const VILLAGE_NPC_PLAN_SCHEMA: JsonSchema = {
  type: "object",
  properties: {
    name: { type: "string" },
    lines: { type: "array", items: { type: "string" } },
  },
};


/**
 * 개념 시설 설계(place_concept.plan · author_house.interiorPlan 공용).
 * 설계는 정본이다 — 생략하거나 템플릿을 그대로 복사하면 시공이 거부된다(2026-09-11: 모든 실내가 같은 도면으로 찍히던 결함).
 */
export const CONCEPT_PLAN_SCHEMA: JsonSchema = {
  type: "object",
  description:
    "설계한 시설 도면. get_concept_facility(query) 가 돌려준 템플릿을 요청에 맞게 고쳐 넘긴다 — 방 수(count)·크기(size)·바닥·층·구역(zone)·물건 추가/제외. "
    + "좌표는 코드가 정한다. objectId 는 vocabulary[].id 에서만. 템플릿의 required 물건을 빼면 경고(거부 아님). "
    + "**생략하거나 템플릿을 그대로 복사하면 거부된다** — 그러면 모든 실내가 같은 도면으로 찍힌다. 장소 수·크기·물건 중 둘 이상이 템플릿과 달라야 한다.",
  properties: {
    layout: {
      type: "string",
      enum: [...CONCEPT_PLAN_ENUMS.layouts],
      description: "도면 문법. row=방 줄→복도→홀(기본). double-row=객실은 복도 북쪽, 날개(주방·창고)는 홀 옆.",
    },
    wall: { type: "string", enum: [...CONCEPT_PLAN_ENUMS.walls], description: "벽 재질. 생략=cream" },
    places: {
      type: "array",
      description: "장소 목록. entrance(정문 홀) 하나, walkway(복도) 0~1, 나머지 room. row 는 홀→복도→방 줄, double-row 는 북 방 줄→복도→홀+남쪽 날개.",
      items: {
        type: "object",
        properties: {
          id: { type: "string" },
          label: { type: "string" },
          role: { type: "string", enum: [...CONCEPT_PLAN_ENUMS.roles], description: "생략=room" },
          shape: { type: "string", enum: ["rect", "l", "alcove", "l-right", "bay", "notch", "cross"], description: "방 바닥 형태. 생략=rect" },
          size: { type: "string", enum: [...CONCEPT_PLAN_ENUMS.sizes], description: "s 5×3 · m 7×4 · l 9×5. 생략=m" },
          count: { type: "integer", description: `같은 장소 개수 1..${CONCEPT_PLAN_ENUMS.countMax}(객실 ×3). 생략=1` },
          floor: { type: "string", enum: [...CONCEPT_PLAN_ENUMS.floors], description: "생략=wood" },
          level: { type: "integer", description: `층 1..${CONCEPT_PLAN_ENUMS.levelMax}. 2 이상은 <mapId>_<n>f 별도 맵 + 계단. 생략=1` },
          zone: { type: "string", enum: [...CONCEPT_PLAN_ENUMS.zones], description: "double-row 에서 north=복도 위 객실, south=홀 옆 날개. 생략 시 주방·창고 라벨은 south" },
        },
        required: ["id"],
      },
    },
    things: {
      type: "array",
      description: "물건 목록. 각 물건은 어느 장소(placeIds)에 놓이는지와 능력 칩(chips)을 가진다.",
      items: {
        type: "object",
        properties: {
          id: { type: "string" },
          label: { type: "string" },
          objectId: { type: "string", description: "get_concept_facility 의 vocabulary[].id" },
          placeIds: { type: "array", items: { type: "string" } },
          chips: {
            type: "array",
            items: { type: "string" },
            description: `내장 ${Object.entries(CONCEPT_PLAN_ENUMS.chipLabels).map(([id, label]) => `${id}=${label}`).join(" · ")} · 자유 칩(영문·숫자·-_·1~32자, 엔진 무동작 메모)도 된다`,
          },
          required: { type: "boolean", description: "자리가 없으면 경고를 내는 핵심 물건" },
        },
        required: ["objectId", "placeIds"],
      },
    },
  },
  required: ["places"],
};
