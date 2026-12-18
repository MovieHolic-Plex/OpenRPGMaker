import { LOCATION_TRANSITION_TRIGGER_LABEL } from "@/editor/locationTriggerAuthoring";
import type { Command, Condition, EventAnimationType, EventPage, Project, Trigger } from "@/project/types";

export function collectNpcActivitySuggestions(project: Project): readonly string[] {
  const found = new Set<string>();
  for (const map of Object.values(project.maps)) {
    for (const event of map.events) {
      for (const entry of event.schedule ?? []) {
        const activity = entry.activity?.trim();
        if (activity) found.add(activity);
      }
    }
  }
  return [...found].sort((left, right) => left.localeCompare(right, "ko"));
}

export type SelectOption<T extends string> = {
  readonly value: T;
  readonly label: string;
  /** 드롭다운을 펼쳤을 때 라벨 아래에 한 줄로 붙는 설명. 닫힌 칸에는 라벨만 보인다. */
  readonly description?: string;
};
export type EventEditorTriggerKind = Exclude<Trigger["kind"], "touch">;

export type PageCommandButton = {
  readonly kind: Command["kind"];
  readonly testId: string;
  readonly label: string;
};

export const TRIGGER_OPTIONS = [
  // "결정키"는 게임패드 세대 용어라 초보가 못 알아듣는다 — 플레이어 행동 기준으로 서술.
  // description 은 펼친 목록의 한 줄 설명이다. 닫힌 칸과 <option> 텍스트는 label 만 쓴다.
  { value: "action", label: "말을 걸면", description: "눈앞의 사람에게 말을 걸면 실행해요" },
  { value: "playerTouch", label: "플레이어가 닿으면", description: "플레이어가 이 칸에 부딪히면 실행해요" },
  { value: "eventTouch", label: "이벤트가 닿으면", description: "이 이벤트가 움직이다가 플레이어에게 닿으면 실행해요" },
  { value: "auto", label: "나타나면 바로 실행", description: "이 맵에서 한 번만 바로 실행해요. 타이머 조건은 다시 맞으면 또 실행해요" },
  { value: "parallel", label: "뒤에서 계속 실행", description: "이 페이지가 켜진 동안 뒤에서 계속 반복해요" },
  // 구역(로케이션) 드나듦. 이 하나만 추가 필드(구역 · 들어옴/나감)를 갖고,
  // 그 필드 DOM 은 `editor/locationTriggerAuthoring.ts` 가 소유한다.
  { value: "locationTransition", label: LOCATION_TRANSITION_TRIGGER_LABEL, description: "지정한 구역에 들어가거나 나올 때 실행해요" },
] as const satisfies readonly SelectOption<EventEditorTriggerKind>[];

export const COMMAND_KIND_OPTIONS = [
  { value: "text", label: "문장 표시" },
  { value: "displayTextSettings", label: "문장 표시 설정" },
  { value: "changeFace", label: "얼굴 바꾸기" },
  { value: "choices", label: "선택지 표시" },
  { value: "presentItem", label: "아이템 제시" },
  { value: "fork", label: "조건 분기" },
  { value: "chance", label: "확률" },
  { value: "setSwitch", label: "스위치 조작" },
  { value: "setVariable", label: "변수 조작" },
  { value: "setStringVariable", label: "문자열 변수 조작" },
  { value: "timer", label: "타이머" },
  { value: "advanceTime", label: "시간 진행" },
  { value: "advanceCropGrowth", label: "작물 성장 진행" },
  { value: "setTime", label: "시간 설정" },
  { value: "sleepUntilMorning", label: "다음날 아침까지 취침" },
  { value: "inputNumber", label: "숫자 입력" },
  { value: "inputText", label: "암호 · 문자열 입력" },
  { value: "readDocument", label: "문서 · 쪽지 열람" },
  { value: "actionGauge", label: "시전 · 채집 게이지" },
  { value: "speechBubble", label: "필드 말풍선 대사" },
  { value: "toastNotification", label: "획득 · 알림 토스트" },
  { value: "inspectHotspot", label: "장면 포인트 조사" },
  { value: "combinationLock", label: "다이얼 · 자물쇠 퍼즐" },
  { value: "radialChoiceWheel", label: "4방향 행동 선택 휠" },
  { value: "inputWait", label: "키 입력 대기" },
  { value: "label", label: "라벨" },
  { value: "gotoLabel", label: "라벨 이동" },
  { value: "loop", label: "반복" },
  { value: "breakLoop", label: "반복 탈출" },
  { value: "transfer", label: "장소 이동" },
  { value: "moveEvent", label: "이벤트 이동" },
  { value: "pushPullObject", label: "오브젝트 밀기 · 당기기" },
  { value: "characterLeap", label: "점프 · 포물선 도약" },
  { value: "throwProjectile", label: "투사체 · 원거리 투척" },
  { value: "visionCone", label: "경비 시야각 콘 표시" },
  { value: "setEventGraphicPattern", label: "모습 바꾸기" },
  { value: "changeTile", label: "지형 변경" },
  { value: "callCommonEvent", label: "다른 이벤트 부르기" },
  { value: "callMapEvent", label: "맵 위 이벤트 부르기" },
  { value: "planSchedule", label: "일정표 짜기" },
  { value: "runSchedule", label: "일정표 실행" },
  { value: "script", label: "스크립트 (TypeScript)" },
  { value: "pluginCommand", label: "플러그인 명령" },
  { value: "battleProcessing", label: "전투" },
  { value: "learnSkill", label: "스킬 배우기" },
  { value: "changeExp", label: "경험치 변경" },
  { value: "changeLifeSkillExp", label: "생활 스킬 숙련도 변경" },
  { value: "spawnFieldEnemy", label: "필드 몬스터 등장" },
  { value: "despawnFieldEnemy", label: "필드 몬스터 제거" },
  { value: "tacticsBattle", label: "전술 전투(격자)" },
  { value: "changeLevel", label: "레벨 변경" },
  { value: "promoteActor", label: "승급" },
  { value: "changeEquipment", label: "장비 변경" },
  { value: "changeActorHp", label: "HP 변경" },
  { value: "changeActorMp", label: "MP 변경" },
  { value: "recoverAll", label: "모두 회복" },
  { value: "enterHeroName", label: "이름 입력" },
  { value: "changeGold", label: "소지금 변경" },
  { value: "changeItem", label: "아이템 변경" },
  { value: "craftRecipe", label: "제작" },
  { value: "openCraftShop", label: "제작 공방" },
  { value: "applyItemUpgrade", label: "업그레이드" },
  { value: "equipTool", label: "도구 장착" },
  { value: "openChest", label: "보관 상자" },
  { value: "changeFriendship", label: "호감도 변경" },
  { value: "setRelationship", label: "관계 설정" },
  { value: "changeFactionStance", label: "진영 태도 변경" },
  { value: "getFriendship", label: "호감도 읽기" },
  { value: "changeParty", label: "파티 변경" },
  { value: "giveMonster", label: "몬스터 지급" },
  { value: "moveMonster", label: "몬스터 이동" },
  { value: "evolveMonster", label: "몬스터 진화" },
  { value: "removeMonster", label: "몬스터 놓아주기" },
  { value: "tradeMonster", label: "몬스터 교환" },
  { value: "fuseMonsters", label: "몬스터 합성" },
  { value: "storeParty", label: "파티 저장" },
  { value: "recallParty", label: "파티 전환" },
  { value: "setDifficulty", label: "난이도 변경" },
  { value: "addFollower", label: "동료 추가" },
  { value: "removeFollower", label: "동료 제거" },
  { value: "setLighting", label: "조명 설정" },
  { value: "addLight", label: "빛 켜기" },
  { value: "removeLight", label: "빛 끄기" },
  { value: "setWeather", label: "날씨 설정" },
  { value: "showAnimation", label: "애니메이션 표시" },
  { value: "showEmote", label: "이모트 표시" },
  { value: "floatingText", label: "머리 위 문구 표시" },
  { value: "locationBanner", label: "장소 · 챕터 배너" },
  { value: "impactFrame", label: "타격 정지 · 임팩트 연출" },
  { value: "bossIntroCard", label: "보스 · 강적 등장 컷인" },
  { value: "scrollingText", label: "서사 · 스태프롤 스크롤" },
  { value: "crisisCountdown", label: "위기 탈출 카운트다운" },
  { value: "showPicture", label: "그림 표시" },
  { value: "erasePicture", label: "그림 지우기" },
  { value: "playAudio", label: "소리 재생" },
  { value: "stopAudio", label: "소리 정지" },
  { value: "playMovie", label: "동영상 재생" },
  { value: "cutsceneControl", label: "컷신 제어" },
  { value: "shop", label: "상점" },
  { value: "inn", label: "여관" },
  { value: "checkpointSave", label: "체크포인트 저장" },
  { value: "runControl", label: "탐험 제어" },
  { value: "killPlayer", label: "즉사" },
  { value: "triggerEnding", label: "엔딩" },
  { value: "gameOver", label: "게임 오버" },
  { value: "ending", label: "엔딩" },
  { value: "returnToTitle", label: "타이틀로 돌아가기" },
  { value: "openSaveMenu", label: "저장 메뉴 열기" },
  { value: "wait", label: "대기" },
  { value: "setFlag", label: "기억 설정" },
  { value: "setSelfSwitch", label: "이 이벤트 기억 설정" },
  { value: "m2Command", label: "기타 명령" },
] as const satisfies readonly SelectOption<Command["kind"]>[];

export const SELF_SWITCH_KEY_OPTIONS = [
  { value: "A", label: "A" },
  { value: "B", label: "B" },
  { value: "C", label: "C" },
  { value: "D", label: "D" },
] as const satisfies readonly SelectOption<"A" | "B" | "C" | "D">[];

export function commandKindLabel(kind: Command["kind"]): string {
  return COMMAND_KIND_OPTIONS.find((option) => option.value === kind)?.label ?? kind;
}

/** 화면에 겹친 그림의 자리. RM pictureId 를 숫자 칸으로 노출하지 않는다. */
export function pictureSlotCaption(pictureId: string | undefined): string {
  const id = pictureId?.trim() ?? "";
  return id ? `자리 ${id}` : "자리 없음";
}

export const PAGE_COMMAND_BUTTONS = [
  { kind: "text", testId: "command-add-text", label: "문장" },
  { kind: "choices", testId: "command-add-choice", label: "선택지" },
  { kind: "setSwitch", testId: "command-add-switch", label: "스위치" },
  { kind: "setVariable", testId: "command-add-variable", label: "변수" },
  { kind: "fork", testId: "command-add-branch", label: "분기" },
  { kind: "chance", testId: "command-add-chance", label: "확률" },
  { kind: "timer", testId: "command-add-timer", label: "타이머" },
  { kind: "advanceTime", testId: "command-add-advance-time", label: "시간" },
  { kind: "advanceCropGrowth", testId: "command-add-advance-crop-growth", label: "작물" },
  { kind: "transfer", testId: "command-add-transfer", label: "장소 이동" },
  { kind: "moveEvent", testId: "command-add-move-route", label: "이동" },
  { kind: "showPicture", testId: "command-add-picture", label: "그림" },
  { kind: "playAudio", testId: "command-add-audio", label: "소리" },
  { kind: "battleProcessing", testId: "command-add-battle", label: "전투" },
  { kind: "changeGold", testId: "command-add-gold", label: "돈" },
  { kind: "changeItem", testId: "command-add-item", label: "아이템" },
  { kind: "craftRecipe", testId: "command-add-craft", label: "제작" },
  { kind: "openCraftShop", testId: "command-add-craft-shop", label: "제작 공방" },
  { kind: "applyItemUpgrade", testId: "command-add-upgrade", label: "업그레이드" },
  { kind: "equipTool", testId: "command-add-equip-tool", label: "도구 장착" },
  { kind: "openChest", testId: "command-add-open-chest", label: "보관 상자" },
  { kind: "changeFriendship", testId: "command-add-friendship", label: "호감도" },
  { kind: "changeParty", testId: "command-add-party", label: "파티" },
  { kind: "giveMonster", testId: "command-add-give-monster", label: "몬스터" },
  { kind: "evolveMonster", testId: "command-add-evolve-monster", label: "진화" },
  { kind: "addFollower", testId: "command-add-follower", label: "동료" },
  { kind: "setLighting", testId: "command-add-set-lighting", label: "조명" },
  { kind: "setWeather", testId: "command-add-set-weather", label: "날씨" },
  { kind: "showAnimation", testId: "command-add-show-animation", label: "애니메이션" },
  { kind: "checkpointSave", testId: "command-add-checkpoint-save", label: "체크포인트" },
  { kind: "runControl", testId: "command-add-run-control", label: "탐험" },
  { kind: "killPlayer", testId: "command-add-kill-player", label: "즉사" },
  { kind: "triggerEnding", testId: "command-add-trigger-ending", label: "엔딩" },
  { kind: "ending", testId: "command-add-ending", label: "엔딩" },
  { kind: "gameOver", testId: "command-add-game-over", label: "게임 오버" },
] as const satisfies readonly PageCommandButton[];

export const EVENT_PRIORITY_OPTIONS = [
  // 기준을 "캐릭터"가 아니라 맵 레이어로 — 초보에게는 그리기 순서가 더 직관적이다.
  { value: "below", label: "맵 아래" },
  { value: "same", label: "캐릭터와 같은 층" },
  { value: "above", label: "맵 위" },
] as const satisfies readonly SelectOption<EventPage["priority"]>[];

export const EVENT_ANIMATION_TYPE_OPTIONS = [
  { value: "normal", label: "보통" },
  { value: "step", label: "정지 시 애니메이션" },
  { value: "fixedDirection", label: "방향 고정" },
  { value: "fixedDirectionStep", label: "방향 고정 + 정지 애니메이션" },
  { value: "fixedGraphic", label: "그래픽 고정" },
  { value: "fourFrame", label: "4프레임 애니메이션" },
] as const satisfies readonly SelectOption<EventAnimationType>[];

export const BOOLEAN_OPTIONS = [
  { value: "true", label: "켜짐" },
  { value: "false", label: "꺼짐" },
] as const satisfies readonly SelectOption<"true" | "false">[];

export const VARIABLE_OP_OPTIONS = [
  { value: "=", label: "이 값으로" },
  { value: "+=", label: "더하기" },
  { value: "-=", label: "빼기" },
  { value: "*=", label: "곱하기" },
  { value: "/=", label: "나누기" },
] as const satisfies readonly SelectOption<Extract<Command, { kind: "setVariable" }>["op"]>[];

export const TIMER_ACTION_OPTIONS = [
  { value: "set", label: "설정" },
  { value: "start", label: "시작" },
  { value: "stop", label: "정지" },
] as const satisfies readonly SelectOption<Extract<Command, { kind: "timer" }>["action"]>[];

export const TIMER_ID_OPTIONS = [
  { value: "timer1", label: "타이머 1" },
  { value: "timer2", label: "타이머 2" },
] as const satisfies readonly SelectOption<NonNullable<Extract<Command, { kind: "timer" }>["timerId"]>>[];

export const CONDITION_OP_OPTIONS = [
  { value: "==", label: "같음" },
  { value: ">=", label: "이상" },
  { value: "<=", label: "이하" },
  { value: ">", label: "초과" },
  { value: "<", label: "미만" },
  { value: "!=", label: "다름" },
] as const satisfies readonly SelectOption<Extract<Condition, { kind: "variable" }>["op"]>[];

/** 비교 연산자를 문장용 한국어로. 컨트롤 안 기호는 CONDITION_OP_OPTIONS 가 맡는다. */
export function compareAmountLabel(op: string, amount: number): string {
  switch (op) {
    case ">=":
      return `${amount} 이상`;
    case "<=":
      return `${amount} 이하`;
    case ">":
      return `${amount} 초과`;
    case "<":
      return `${amount} 미만`;
    case "==":
      return `${amount} 같을 때`;
    case "!=":
      return `${amount} 다를 때`;
    default:
      return String(amount);
  }
}

export function timerIdLabel(timerId: string): string {
  return timerId === "timer2" ? "타이머 2" : "타이머 1";
}

export function runResultLabel(result: string): string {
  switch (result) {
    case "completed":
      return "완료";
    case "failed":
      return "실패";
    case "abandoned":
      return "포기";
    default:
      return result;
  }
}

export function timePhaseLabel(phase: string): string {
  switch (phase) {
    case "morning":
      return "아침";
    case "day":
      return "낮";
    case "evening":
      return "저녁";
    case "night":
      return "밤";
    default:
      return phase;
  }
}

export function seasonLabel(season: string): string {
  switch (season) {
    case "spring":
      return "봄";
    case "summer":
      return "여름";
    case "fall":
      return "가을";
    case "winter":
      return "겨울";
    default:
      return season;
  }
}

export const LAYER_OPTIONS = [
  { value: "lower", label: "바닥(1층)" },
  { value: "lower2", label: "바닥 장식(2층)" },
  { value: "upper", label: "상위(3층)" },
  { value: "upper2", label: "상위 장식(4층)" },
] as const satisfies readonly SelectOption<Extract<Command, { kind: "changeTile" }>["layer"]>[];

export function optionValue<T extends string>(
  value: string,
  options: readonly SelectOption<T>[],
  fallback: T
): T {
  return options.some((option) => option.value === value) ? matchingValue(value, options, fallback) : fallback;
}

function matchingValue<T extends string>(
  value: string,
  options: readonly SelectOption<T>[],
  fallback: T
): T {
  for (const option of options) {
    if (option.value === value) return option.value;
  }
  return fallback;
}
