// 명령 필드 표기 흔들림(op ↔ action)을 정본으로 되돌린다.
//
// 모델은 수치 명령(changeGold/changeItem/changeExp …)의 `op:"+="` 를 파티 편성에도 그대로 썼다
// (2026-09-23 도그푸딩: `{kind:"changeParty",actorId,op:"+="}`). 스키마는 `action:"add"|"remove"` 라
// 검증기는 배우만 보고 통과시켰고, 런타임은 action 이 "add" 가 아니면 **제외**로 처리해 동료가
// 합류하지 않았다. 반대 방향(수치 명령에 action:"add")도 같은 뿌리라 함께 정리한다.
//
// 뜻이 하나로 정해지는 표기만 옮긴다. 정해지지 않으면 그대로 두고 호출자(도구 검증)가 거부한다.

import type { Command } from "@/project/types";
import { nestedCommandLists } from "@/project/authoredCommandIndex";
import { m2CommandById } from "./m2Catalog";

type RecordValue = Record<string, unknown>;

const ADD_WORDS = new Set(["add", "join", "+", "+=", "합류", "추가", "gain", "increase"]);
const REMOVE_WORDS = new Set(["remove", "leave", "-", "-=", "이탈", "제외", "lose", "decrease"]);

const AMOUNT_OP_KINDS = new Set([
  "changeGold", "changeItem", "changeExp", "changeLevel", "changeActorHp", "changeActorMp", "changeLifeSkillExp",
]);

const CHOICE_OPTIONS_ALIASES = ["choices", "items", "answers"] as const;
const CHOICE_BRANCH_ALIASES = ["commands", "then", "actions"] as const;
const TRANSFER_DIRECTION_ALIASES = ["facing", "dir", "faceDirection"] as const;
const TRANSFER_DIRECTIONS = new Set(["retain", "up", "down", "left", "right"]);
const TEXT_BODY_ALIASES = ["text", "message", "content", "line", "dialogue"] as const;

function direction(value: unknown): "add" | "remove" | undefined {
  if (typeof value !== "string") return undefined;
  const word = value.trim().toLowerCase();
  if (ADD_WORDS.has(word)) return "add";
  if (REMOVE_WORDS.has(word)) return "remove";
  return undefined;
}

// 동료 합류를 몬스터 지급(giveMonster)처럼 `speciesId`+`level` 로 쓴 사례(2026-09-24 등대지기 3차:
// `{kind:"changeParty",speciesId:"actor_scout",level:1,action:"add"}`) — actorId 가 비어 런타임 파티에
// null 이 들어가고 보스전이 「Missing actor: undefined」로 멈췄다. changeParty 가 가리킬 수 있는 것은 배우뿐이라
// actorId 가 없을 때 별칭 하나의 문자열을 actorId 로 옮긴다. 그 값이 실제 배우인지는 DB 를 아는 호출자
// (도구의 assertPartyActorReferences, 런타임 changeParty)가 판정한다.
const PARTY_ACTOR_ALIASES = ["speciesId", "actor", "characterId", "memberId", "partyMemberId"] as const;
const PARTY_STRAY_FIELDS = ["level", "nickname"] as const;

function canonicalizePartyActorAlias(command: RecordValue): string | undefined {
  const fixes: string[] = [];
  if (typeof command.actorId !== "string" || !command.actorId.trim()) {
    const aliases = PARTY_ACTOR_ALIASES.filter(key => typeof command[key] === "string" && (command[key] as string).trim());
    if (aliases.length === 1) {
      const alias = aliases[0]!;
      command.actorId = (command[alias] as string).trim();
      delete command[alias];
      fixes.push(`changeParty.${alias} 를 actorId:${JSON.stringify(command.actorId)} 로 옮겼습니다(파티 편성은 배우만 받는다).`);
    }
  }
  const stray = PARTY_STRAY_FIELDS.filter(key => key in command);
  if (stray.length > 0 && typeof command.actorId === "string") {
    for (const key of stray) delete command[key];
    fixes.push(`changeParty 에 쓰이지 않는 ${stray.join("·")} 를 지웠습니다.`);
  }
  return fixes.length > 0 ? fixes.join(" ") : undefined;
}

// 보스전 명령에 부대 ID 를 `commandId` 로 쓴 사례(2026-09-24 헤드리스 「등대지기의 겨울」:
// `{kind:"battleProcessing",commandId:"troop_blizzard_spirit"}`) — 「troopId가 문자열이 아닙니다」로 이벤트가
// 통째로 거부됐고, 모델은 보스를 대사만 있는 NPC 로 다시 놓아 보스전이 사라졌다. battleProcessing 이 가리킬
// 수 있는 것은 부대뿐이라 troopId 가 없을 때 별칭 하나의 문자열을 옮긴다. 부대 실재 판정은 호출자 몫이다.
const BATTLE_TROOP_ALIASES = ["commandId", "troop", "troopRef", "battleId", "encounterId", "enemyGroupId"] as const;

// 같은 호출은 canEscape·canLose 도 비어 있었다 — 별칭만 고치면 다음 거부가 그 둘이다. 편집기 새 명령과 같은
// 기본값(도망 가능·패배=게임 오버, eventCommandFactory)을 채우고 알린다.
const BATTLE_FLAG_DEFAULTS = { canEscape: true, canLose: false } as const;

// 보스전 결과 분기를 선택지 모양(`options:[{text:"승리",branch:[…]}]`)으로 쓴 사례(2026-09-24 헤드리스 r0735
// 「등대지기의 겨울」) — 런타임은 battleProcessing.options 를 읽지 않아 승리 분기의 setSwitch·setSelfSwitch 가
// 한 번도 실행되지 않았고 엔딩 페이지가 영영 열리지 않았다. 결과 분기의 정본은 branchOnResult:true +
// victoryBranch/defeatBranch/escapeBranch 다. 선택지 문구로 결과를 알아볼 수 있으면 옮긴다.
type BattleBranchKey = "victoryBranch" | "defeatBranch" | "escapeBranch";
const BATTLE_OPTION_WORDS: readonly (readonly [BattleBranchKey, RegExp])[] = [
  ["victoryBranch", /승리|이기|이겼|이김|격파|처치|win|victor|success/i],
  ["defeatBranch", /패배|졌|지면|짐$|전멸|lose|lost|loss|defeat|fail|game\s*over/i],
  ["escapeBranch", /도주|도망|탈출|후퇴|escape|flee|fled|run\s*away|retreat/i],
];
const BATTLE_BRANCH_LABEL: Record<BattleBranchKey, string> = { victoryBranch: "승리", defeatBranch: "패배", escapeBranch: "도주" };

function battleOptionBranchKey(text: unknown): BattleBranchKey | undefined {
  if (typeof text !== "string" || !text.trim()) return undefined;
  const hits = BATTLE_OPTION_WORDS.filter(([, pattern]) => pattern.test(text)).map(([key]) => key);
  return hits.length === 1 ? hits[0] : undefined;
}

function optionCommands(option: RecordValue): unknown[] | undefined {
  for (const key of ["branch", ...CHOICE_BRANCH_ALIASES] as const) {
    if (Array.isArray(option[key])) return option[key] as unknown[];
  }
  return undefined;
}

function canonicalizeBattleResultOptions(command: RecordValue): string | undefined {
  if (!Array.isArray(command.options)) return undefined;
  const options = command.options.filter((option): option is RecordValue => option !== null && typeof option === "object" && !Array.isArray(option));
  if (options.length === 0) { delete command.options; return "battleProcessing.options 는 쓰이지 않아 지웠습니다(결과 분기는 branchOnResult:true + victoryBranch/defeatBranch/escapeBranch)."; }
  const plan: { key: BattleBranchKey; commands: unknown[]; text: string; guessed: boolean }[] = [];
  for (const option of options) {
    const key = battleOptionBranchKey(option.text) ?? (options.length === 1 ? "victoryBranch" : undefined);
    const commands = optionCommands(option);
    if (!key || !commands) {
      return "battleProcessing 에 options 가 있지만 런타임은 이를 읽지 않습니다 — 선택지 문구로 승리/패배/도주를 알아볼 수 없어 옮기지 않았습니다. "
        + "전투 결과 분기는 {kind:\"battleProcessing\",troopId,branchOnResult:true,victoryBranch:[…],defeatBranch:[…],escapeBranch:[…]} 로 쓰세요.";
    }
    if (plan.some(entry => entry.key === key) || (Array.isArray(command[key]) && (command[key] as unknown[]).length > 0)) {
      return `battleProcessing 에 options 가 있지만 런타임은 이를 읽지 않습니다 — ${BATTLE_BRANCH_LABEL[key]} 분기가 겹쳐 옮기지 않았습니다. `
        + "전투 결과 분기는 branchOnResult:true + victoryBranch/defeatBranch/escapeBranch 로 쓰세요.";
    }
    plan.push({ key, commands, text: typeof option.text === "string" ? option.text : "", guessed: battleOptionBranchKey(option.text) === undefined });
  }
  const notes: string[] = [];
  for (const entry of plan) {
    command[entry.key] = entry.commands;
    notes.push(`options「${entry.text}」→ ${entry.key}${entry.guessed ? "(문구로 결과를 알 수 없어 하나뿐인 분기를 승리로 봤습니다)" : ""}`);
  }
  delete command.options;
  command.branchOnResult = true;
  if (plan.some(entry => entry.key === "defeatBranch") && command.canLose !== true) { command.canLose = true; notes.push("패배 분기가 있어 canLose:true"); }
  if (plan.some(entry => entry.key === "escapeBranch") && command.canEscape !== true) { command.canEscape = true; notes.push("도주 분기가 있어 canEscape:true"); }
  return `battleProcessing 결과 분기를 선택지 모양(options)으로 받아 전투 결과 분기로 옮겼습니다: ${notes.join(", ")}, branchOnResult:true. `
    + "런타임은 battleProcessing.options 를 읽지 않습니다 — 다음부터 branchOnResult:true + victoryBranch/defeatBranch/escapeBranch 로 쓰세요.";
}

function canonicalizeBattleCommand(command: RecordValue): string | undefined {
  const fixes: string[] = [];
  const optionFix = canonicalizeBattleResultOptions(command);
  if (optionFix) fixes.push(optionFix);
  const hasTroop = typeof command.troopId === "string" && command.troopId.trim();
  if (!hasTroop && command.troopSource !== "variable") {
    const aliases = BATTLE_TROOP_ALIASES.filter(key => typeof command[key] === "string" && (command[key] as string).trim());
    if (aliases.length === 1) {
      const alias = aliases[0]!;
      command.troopId = (command[alias] as string).trim();
      delete command[alias];
      fixes.push(`battleProcessing.${alias} 를 troopId:${JSON.stringify(command.troopId)} 로 옮겼습니다(전투 명령은 부대 ID 를 troopId 로 받는다).`);
    }
  }
  // 전투 설정을 같은 이름 칸 안에 한 번 더 감싼 사례(2026-10-06 몬스터 r2: `{kind:"battleProcessing",…,battleProcessing:{troopId,canLose}}`)
  // — 런타임은 무시하고 검사는 모르는 필드로만 남긴다. 바깥에 없는 값만 옮기고 지운다.
  if (isRecordValue(command.battleProcessing)) {
    const nested = command.battleProcessing;
    const moved = Object.keys(nested).filter(key => key !== "kind" && command[key] === undefined);
    for (const key of moved) command[key] = nested[key];
    delete command.battleProcessing;
    fixes.push(`battleProcessing 안의 battleProcessing 객체를 풀었습니다${moved.length ? `(${moved.join(", ")} 옮김)` : ""}.`);
  }
  // onWin/onLose/onEscape 등 흔한 전투 결과 분기 별칭을 정본 victoryBranch/defeatBranch/escapeBranch 로 옮긴다.
  const branchAliases: readonly (readonly [string, "victoryBranch" | "defeatBranch" | "escapeBranch"])[] = [
    ["onWin", "victoryBranch"],
    ["onVictory", "victoryBranch"],
    ["winBranch", "victoryBranch"],
    ["onLose", "defeatBranch"],
    ["onDefeat", "defeatBranch"],
    ["loseBranch", "defeatBranch"],
    ["onEscape", "escapeBranch"],
    ["onFlee", "escapeBranch"],
  ];
  for (const [alias, canonical] of branchAliases) {
    if (command[canonical] === undefined && Array.isArray(command[alias])) {
      command[canonical] = command[alias];
      delete command[alias];
      fixes.push(`battleProcessing.${alias} 를 ${canonical} 로 옮겼습니다.`);
    }
  }
  // 결과 분기를 써 놓고 branchOnResult 를 빠뜨린 사례(같은 r2: 첫 관장의 승리 분기에 배지·엔딩) — 런타임은 branchOnResult 가
  // 참일 때만 분기를 돌려 배지도 엔딩도 나오지 않았다. 분기에 명령이 있으면 분기하려는 뜻이다.
  if (command.branchOnResult === undefined && (["victoryBranch", "defeatBranch", "escapeBranch"] as const).some(key => Array.isArray(command[key]) && (command[key] as unknown[]).length > 0)) {
    command.branchOnResult = true;
    fixes.push("battleProcessing 에 결과 분기가 있어 branchOnResult:true 를 채웠습니다.");
  }
  if (command.canLose === undefined && Array.isArray(command.defeatBranch) && command.defeatBranch.length > 0) {
    command.canLose = true;
    fixes.push("battleProcessing 에 패배 분기(defeatBranch)가 있어 canLose:true 를 채웠습니다.");
  }
  const filled = (Object.keys(BATTLE_FLAG_DEFAULTS) as (keyof typeof BATTLE_FLAG_DEFAULTS)[]).filter(key => command[key] === undefined);
  for (const key of filled) command[key] = BATTLE_FLAG_DEFAULTS[key];
  if (filled.length > 0) fixes.push(`battleProcessing 에 빠진 ${filled.map(key => `${key}:${BATTLE_FLAG_DEFAULTS[key]}`).join(", ")} 기본값을 채웠습니다.`);
  return fixes.length > 0 ? fixes.join(" ") : undefined;
}

// 조건 분기를 페이지 조건처럼 `conditions:[…]` 로 쓴 사례(2026-09-24 연애 도그푸딩:
// `{kind:"fork",conditions:[{kind:"variable",variableId:"var_day",op:">=",value:6}],then:[…]}`) —
// 「condition가 객체가 아닙니다」로 이벤트 전체가 거부됐다. 조건 하나면 그대로, 여럿이면 all 로 묶는다.
const FORK_THEN_ALIASES = ["thenBranch", "branch", "ifTrue", "commands"] as const;
const FORK_ELSE_ALIASES = ["elseBranch", "otherwise", "ifFalse"] as const;

function isRecordValue(value: unknown): value is RecordValue {
  return value !== null && typeof value === "object" && !Array.isArray(value);
}

function moveSingleAlias(command: RecordValue, target: "then" | "else", aliases: readonly string[]): string | undefined {
  if (Array.isArray(command[target])) return undefined;
  const present = aliases.filter(key => Array.isArray(command[key]));
  if (present.length !== 1) return undefined;
  command[target] = command[present[0]!];
  delete command[present[0]!];
  return `fork.${present[0]} 를 ${target} 로 옮겼습니다.`;
}

function canonicalizeForkCommand(command: RecordValue): string | undefined {
  const fixes: string[] = [];
  if (!isRecordValue(command.condition) && Array.isArray(command.conditions)) {
    const conditions = command.conditions.filter(isRecordValue);
    if (conditions.length > 0 && conditions.length === command.conditions.length) {
      command.condition = conditions.length === 1 ? conditions[0] : { kind: "all", conditions };
      delete command.conditions;
      fixes.push(`fork.conditions(배열 ${conditions.length}개)를 condition${conditions.length > 1 ? `:{kind:"all"}` : ""} 로 옮겼습니다(조건 분기는 condition 객체 하나).`);
    }
  }
  const thenFix = moveSingleAlias(command, "then", FORK_THEN_ALIASES);
  if (thenFix) fixes.push(thenFix);
  const elseFix = moveSingleAlias(command, "else", FORK_ELSE_ALIASES);
  if (elseFix) fixes.push(elseFix);
  return fixes.length > 0 ? fixes.join(" ") : undefined;
}

function joinFixes(...fixes: (string | undefined)[]): string | undefined {
  const present = fixes.filter((fix): fix is string => Boolean(fix));
  return present.length > 0 ? present.join(" ") : undefined;
}

/** wait 의 시간 별칭과 밀리초 환산 배율. 초·프레임(1/60초) 표기도 받는다. */
const WAIT_MS_ALIASES: readonly (readonly [string, number])[] = [
  ["durationMs", 1], ["duration", 1], ["milliseconds", 1], ["time", 1],
  ["seconds", 1000], ["sec", 1000], ["frames", 1000 / 60],
];

// NPC 이동 경로를 `moves:["down","down"]`(문자열 방향 목록)이나 `route:[…]`(배열)로 쓴 사례
// (2026-10-22 조수 장면 교훈 시험 npc-walk-out: Sonnet 5.5 가 같은 이벤트를 두 번 「route가 객체가 아닙니다」로 반려당하고
// 세 번째에야 맞췄다). 이동 경로의 정본은 route:{moves:[{kind:"move",dir}],repeat:false}. 뜻이 하나인 표기만 옮긴다.
const MOVE_DIRS = new Set(["up", "down", "left", "right"]);
const ROUTE_FLAG_KEYS = ["wait", "repeat", "skippable"] as const;

// 걸음 kind 에 방향을 붙여 쓴 객체(2026-11-03 조수 대조 B1 Opus: {kind:"turnUp"} 로 컷신 전체가 「알 수 없는 move command kind」로 거절).
//   RPG Maker 의 「위로 이동」·「위를 본다」 표기다. 뜻이 하나인 move·turn·step·face 뒤 방향만 {kind,dir} 로 옮긴다.
const DIRECTED_STEP_KIND = /^(move|step|walk|turn|face)_?(up|down|left|right)$/u;

function directedStepObject(raw: RecordValue): RecordValue | undefined {
  if (typeof raw.kind !== "string" || raw.dir !== undefined) return undefined;
  const hit = DIRECTED_STEP_KIND.exec(raw.kind.trim().replace(/[\s-]+/gu, "_").replace(/([a-z])([A-Z])/gu, "$1_$2").toLowerCase());
  if (!hit) return undefined;
  const kind = hit[1] === "turn" || hit[1] === "face" ? "turn" : "move";
  return { ...raw, kind, dir: hit[2] };
}

function moveStep(raw: unknown): unknown {
  if (raw !== null && typeof raw === "object" && !Array.isArray(raw)) return directedStepObject(raw as RecordValue) ?? raw;
  if (typeof raw !== "string") return raw;
  const word = raw.trim().toLowerCase().replace(/[\s-]+/gu, "_");
  if (MOVE_DIRS.has(word)) return { kind: "move", dir: word };
  const turn = word.match(/^(?:turn|face)_?(up|down|left|right)$/u);
  if (turn) return { kind: "turn", dir: turn[1] };
  const move = word.match(/^(?:move|step|walk)_?(up|down|left|right)$/u);
  if (move) return { kind: "move", dir: move[1] };
  return undefined;
}

function canonicalizeMoveEventRoute(command: RecordValue): string | undefined {
  let source: unknown = command.route;
  let from = "route";
  if (typeof source === "string") {
    try { source = JSON.parse(source); } catch { return undefined; }
    from = "route(문자열 JSON)";
  }
  if (source === undefined && Array.isArray(command.moves)) { source = command.moves; from = "moves"; }
  if (source && typeof source === "object" && !Array.isArray(source) && Array.isArray((source as RecordValue).moves)) {
    const moves = ((source as RecordValue).moves as unknown[]).map(moveStep);
    if (moves.some((step) => step === undefined || step === null || typeof step !== "object")) return undefined;
    command.route = { repeat: false, ...(source as RecordValue), moves };
    return `moveEvent.${from} 를 route 객체로 옮겼습니다(문자열 방향·turnUp 같은 방향 붙은 걸음은 {kind:"move"|"turn",dir} 로).`;
  }
  if (!Array.isArray(source)) return undefined;
  const moves = source.map(moveStep);
  if (moves.some((step) => step === undefined || step === null || typeof step !== "object")) return undefined;
  const route: RecordValue = { moves, repeat: false };
  for (const key of ROUTE_FLAG_KEYS) {
    if (typeof command[key] === "boolean") { route[key] = command[key]; delete command[key]; }
  }
  command.route = route;
  if (from === "moves") delete command.moves;
  return `moveEvent.${from} 방향 목록을 route:{moves:[{kind:"move",dir}…],repeat:false} 로 옮겼습니다(이동 경로의 정본 모양).`;
}

// 대화창 위치만 정하려고 `{kind:"displayTextSettings",position:"bottom"}` 만 쓴 사례(2026-10-22 장면 교훈 시험 2건) —
// 「format가 문자열이 아닙니다」로 이벤트 전체가 반려됐다. 나머지 칸은 편집기 새 명령과 같은 기본값으로 채우되,
// preventObscuringPlayer 는 장면 다듬기 규칙(§4-1: 창이 주인공을 피해 위로 뒤집히지 않게)대로 false 로 둔다.
function fillDisplayTextSettings(command: RecordValue): string | undefined {
  const filled: string[] = [];
  // 실측(2026-10-22 흉상 카페): format:"default" — 형식 값은 normal·transparent 둘뿐이라 거부됐다. 모르는 값은 normal.
  if (command.format !== "normal" && command.format !== "transparent") {
    filled.push(command.format === undefined ? 'format:"normal"' : `format:${JSON.stringify(command.format)}→"normal"`);
    command.format = "normal";
  }
  if (command.position !== "top" && command.position !== "center" && command.position !== "bottom") {
    filled.push(command.position === undefined ? 'position:"bottom"' : `position:${JSON.stringify(command.position)}→"bottom"`);
    command.position = "bottom";
  }
  if (typeof command.preventObscuringPlayer !== "boolean") { command.preventObscuringPlayer = false; filled.push("preventObscuringPlayer:false"); }
  if (typeof command.allowEventMovementDuringWait !== "boolean") { command.allowEventMovementDuringWait = false; filled.push("allowEventMovementDuringWait:false"); }
  return filled.length > 0 ? `displayTextSettings 의 빠진 칸을 채웠습니다(${filled.join(", ")}).` : undefined;
}

/**
 * changeFace 는 FaceGraphic 칸(resourceId·position·flipHorizontally)을 명령에 바로 둔다.
 * 실측(2026-10-22 아래 서술창): {kind:"changeFace",face:{resourceId:"…"},position:"left"} — 대사(text)의 face 칸 모양을
 * 그대로 옮겨 적어 resourceId 가 없다고 거부됐다. face 객체를 펼치고 빠진 위치·뒤집기를 기본값으로 채운다.
 */
function canonicalizeChangeFace(command: RecordValue): string | undefined {
  const fixed: string[] = [];
  const nested = command.face;
  if (typeof command.resourceId !== "string" && nested && typeof nested === "object" && !Array.isArray(nested)) {
    for (const [key, value] of Object.entries(nested as RecordValue)) if (command[key] === undefined) command[key] = value;
    delete command.face;
    fixed.push("face:{…} 를 명령 칸으로 펼침");
  }
  if (typeof command.resourceId !== "string") return fixed.length ? `changeFace: ${fixed.join(", ")}.` : undefined;
  if (command.position !== "left" && command.position !== "right") { command.position = "left"; fixed.push('position:"left"'); }
  if (typeof command.flipHorizontally !== "boolean") { command.flipHorizontally = false; fixed.push("flipHorizontally:false"); }
  return fixed.length ? `changeFace: ${fixed.join(", ")}.` : undefined;
}

/**
 * 다른 엔진식 한 걸음 명령 → moveEvent 한 칸 경로(2026-11-03 조수 대조 B1 Argon: 시작 컷신 upsert_event 가
 * {kind:"moveActor",target:"@player",action:"turn",dir} 와 {kind:"setEventLocation",eventId,x,y} 로 「알 수 없는 kind」 거절 →
 * 다시 보내다 첫 응답 시간 초과로 턴이 끝나 빵·열쇠·순찰이 하나도 안 생겼다). 뜻이 하나인 모양만 옮긴다:
 *  - moveActor/moveCharacter {target|eventId, action:"turn"|"move"|"face"|"step", dir} → moveEvent route [{kind:"turn"|"move",dir}]
 *  - setEventLocation/setEventPosition {eventId, x, y} → moveEvent route [{kind:"placeAt",x,y}] (같은 맵 순간 이동)
 */
function canonicalizeForeignStepCommand(command: RecordValue): string | undefined {
  const kind = typeof command.kind === "string" ? command.kind : "";
  const target = typeof command.target === "string" ? command.target : typeof command.eventId === "string" ? command.eventId : undefined;
  if ((kind === "moveActor" || kind === "moveCharacter") && target !== undefined) {
    const action = typeof command.action === "string" ? command.action.toLowerCase() : "move";
    const dir = typeof command.dir === "string" ? command.dir : typeof command.direction === "string" ? command.direction : undefined;
    if (!dir || !MOVE_DIRS.has(dir) || !["turn", "face", "move", "step", "walk"].includes(action)) return undefined;
    const step = { kind: action === "turn" || action === "face" ? "turn" : "move", dir };
    for (const key of Object.keys(command)) delete command[key];
    Object.assign(command, { kind: "moveEvent", eventId: target, route: { moves: [step], repeat: false, wait: true } });
    return `${kind} 를 moveEvent(route 한 칸 ${step.kind} ${dir}) 로 옮겼습니다 — 걷기·돌기는 moveEvent.route.moves 입니다(주인공은 eventId "@player").`;
  }
  if ((kind === "setEventLocation" || kind === "setEventPosition") && target !== undefined
    && typeof command.x === "number" && typeof command.y === "number" && command.mapId === undefined) {
    const at = { x: command.x, y: command.y };
    for (const key of Object.keys(command)) delete command[key];
    Object.assign(command, { kind: "moveEvent", eventId: target, route: { moves: [{ kind: "placeAt", ...at }], repeat: false, wait: true } });
    return `${kind} 를 moveEvent(route placeAt (${at.x},${at.y})) 로 옮겼습니다 — 같은 맵 순간 이동은 route 의 placeAt 입니다.`;
  }
  return undefined;
}

/** 명령 하나(중첩 분기 제외)를 제자리에서 고친다. 무엇을 고쳤는지 문장으로 돌려준다. */
export function canonicalizeCommandFieldAlias(raw: unknown): string | undefined {
  if (raw === null || typeof raw !== "object" || Array.isArray(raw)) return undefined;
  const command = raw as RecordValue;
  const foreign = canonicalizeForeignStepCommand(command);
  if (foreign) return foreign;
  // m2 명령의 글자 칸(text·select)에 숫자를 주면 모양 검사가 「fields.value가 문자열」로 거절했다(2026-10-24 g3-boss-heal) — 글자로 바꿔 받는다.
  if (command.kind === "m2Command" && typeof command.commandId === "string" && command.fields && typeof command.fields === "object") {
    const spec = m2CommandById(command.commandId);
    const fields = command.fields as RecordValue;
    const fixed: string[] = [];
    for (const f of spec?.fields ?? []) {
      const v = fields[f.key];
      if ((f.type === "text" || f.type === "textarea" || f.type === "select") && (typeof v === "number" || typeof v === "boolean")) { fields[f.key] = String(v); fixed.push(f.key); }
    }
    // 고르기 칸에 선택지 밖 값(2026-10-25 장난감 가게 G29·G30: color "#ffffff"·"sepia")을 주면 이벤트 전체가 거절됐다.
    //   대소문자·한글 이름이 맞으면 그 선택지로, 색 칸의 색 값(hex·r,g,b·이름)은 같은 명령의 value 칸으로 옮긴다(런타임은 value 를 먼저 읽는다).
    const moved: string[] = [];
    for (const f of spec?.fields ?? []) {
      const v = fields[f.key];
      if (f.type !== "select" || !f.options?.length || typeof v !== "string" || f.options.some((o) => o.value === v)) continue;
      const hit = f.options.find((o) => o.value.toLowerCase() === v.trim().toLowerCase() || o.label === v.trim());
      if (hit) { fields[f.key] = hit.value; moved.push(`${f.key}:"${v}"→"${hit.value}"`); continue; }
      const valueSpec = spec?.fields.find((x) => x.key === "value" && x.type === "text");
      if (f.key === "color" && valueSpec && (fields.value === undefined || fields.value === "")) {
        fields.value = v.trim(); fields.color = String(f.defaultValue ?? f.options[0]!.value);
        moved.push(`color:"${v}" 를 value 로 옮김`);
      }
    }
    if (fixed.length || moved.length) return `m2Command ${command.commandId}: ${[...(fixed.length ? [`${fixed.join(",")} 숫자를 글자로 바꿈`] : []), ...moved].join(", ")}.`;
  }
  // 함정·독초 이벤트가 showAnimation/showEmote 에 target 을 빠뜨려 「target가 객체가 아닙니다」로 거절됐다(2026-10-24 g2-poison-trap·g3-sleep-gas).
  //   빠졌거나 "party"·"hero" 같은 주인공 낱말이면 주인공("player")으로 받는다. showEmote 의 text 는 emote 별칭.
  if ((command.kind === "showAnimation" || command.kind === "showEmote") && (command.target === undefined || (typeof command.target === "string" && command.target !== "player"))) {
    const was = command.target;
    if (was === undefined || /^(party|hero|actor|주인공|파티|self|me)$/iu.test(String(was))) {
      command.target = "player";
      const emoteFix = command.kind === "showEmote" && command.emote === undefined && typeof command.text === "string" ? (command.emote = command.text, delete command.text, " text 를 emote 로 옮겼습니다.") : "";
      return `${command.kind}.target ${was === undefined ? "이 없어" : `"${String(was)}" 를`} 주인공("player")으로 받았습니다.${emoteFix}`;
    }
  }
  // fork 조건에 setVariable 피연산자 모양 {kind:'var',id,...} 을 쓴 사례(2026-10-24 g3-number-lock·h-fishing-spot) — 조건의 kind 는 variable·variableId 다.
  if (command.kind === "fork" && command.condition && typeof command.condition === "object") {
    const party = fixActorPartyConditions(command.condition);
    const fixed = fixVarConditions(command.condition);
    if (fixed || party) return joinFixes(fixed ? `fork 조건의 {kind:"var",id} 를 {kind:"variable",variableId} 로 고쳤습니다(${fixed}곳).` : undefined,
      party ? `fork 조건의 「파티에 있다」(${party}곳)를 {kind:"actor",actorId,present} 로 고쳤습니다.` : undefined);
  }
  // 전직 명령에 classId 로 쓴 사례(2026-10-24 g3-class-change) — 런타임은 toClassId 만 읽어 기본 전직으로 갔다.
  if (command.kind === "promoteActor" && command.toClassId === undefined && typeof command.classId === "string") {
    command.toClassId = command.classId; delete command.classId;
    return "promoteActor.classId 를 toClassId 로 옮겼습니다(전직할 직업 칸은 toClassId).";
  }
  if (command.kind === "changeParty") {
    const actorFix = canonicalizePartyActorAlias(command);
    if (command.action === "add" || command.action === "remove" || command.action === "lead") {
      if ("op" in command) { delete command.op; return joinFixes(actorFix, `changeParty.op 는 쓰이지 않아 지웠습니다(action:"${command.action}" 유지).`); }
      return actorFix;
    }
    const resolved = direction(command.action) ?? direction(command.op) ?? direction(command.mode) ?? direction(command.type);
    if (!resolved) return actorFix;
    const from = command.action !== undefined ? `action:${JSON.stringify(command.action)}` : command.op !== undefined ? `op:${JSON.stringify(command.op)}` : "별칭";
    delete command.op; delete command.mode; delete command.type;
    command.action = resolved;
    return joinFixes(actorFix, `changeParty ${from} 를 action:"${resolved}"(${resolved === "add" ? "합류" : "이탈"}) 로 고쳤습니다.`);
  }
  if (command.kind === "transfer" && command.direction === undefined) {
    // 도착 방향을 `facing`/`dir` 로 쓴 사례(2026-09-24 JRPG ember-4: 보스 처치 뒤 귀환 transfer 에 facing:"down")
    // — 런타임은 direction 만 읽어 방향이 조용히 버려졌다. 값이 방향 하나일 때만 옮긴다.
    const aliases = TRANSFER_DIRECTION_ALIASES.filter(key => typeof command[key] === "string" && TRANSFER_DIRECTIONS.has(command[key] as string));
    if (aliases.length === 1) {
      const alias = aliases[0]!;
      command.direction = command[alias];
      delete command[alias];
      return `transfer.${alias} 를 direction 으로 옮겼습니다(장소 이동의 도착 방향 칸은 direction).`;
    }
    return undefined;
  }
  // 대기 칸을 route 밖 명령 머리에 둔 사례(2026-10-22 장면 교훈 r2 npc-walk-out): 런타임은 route.wait 만 읽어 걸음을
  // 기다리지 않고 다음 명령(셀프 스위치 → 투명 페이지)으로 넘어갔다 — 여관 주인이 걷기 시작하자마자 제자리에서 사라졌다.
  if (command.kind === "moveEvent" && command.route !== null && typeof command.route === "object" && !Array.isArray(command.route)
    && ROUTE_FLAG_KEYS.some((key) => typeof command[key] === "boolean" && (command.route as RecordValue)[key] === undefined)) {
    const moved: string[] = [];
    for (const key of ROUTE_FLAG_KEYS) {
      if (typeof command[key] !== "boolean" || (command.route as RecordValue)[key] !== undefined) continue;
      (command.route as RecordValue)[key] = command[key]; delete command[key]; moved.push(key);
    }
    const more = canonicalizeCommandFieldAlias(command);
    return `moveEvent.${moved.join("·")} 를 route.${moved.join("·")} 로 옮겼습니다(이동 대기·반복은 route 안의 칸입니다).${more ? ` ${more}` : ""}`;
  }
  if (command.kind === "moveEvent" && (command.route === undefined || Array.isArray(command.route) || typeof command.route === "string"
    || (command.route !== null && typeof command.route === "object" && Array.isArray((command.route as RecordValue).moves)
      && ((command.route as RecordValue).moves as unknown[]).some((step) => typeof step === "string"
        || (step !== null && typeof step === "object" && !Array.isArray(step) && directedStepObject(step as RecordValue) !== undefined))))) {
    return canonicalizeMoveEventRoute(command);
  }
  if (command.kind === "displayTextSettings") return fillDisplayTextSettings(command);
  if (command.kind === "changeFace") return canonicalizeChangeFace(command);
  if (command.kind === "wait" && typeof command.ms !== "number") {
    // 기다리기를 카메라·페이드 비트처럼 durationMs 로 쓴 사례(2026-09-24 꿈 세계 r3). 런타임은 ms 만 읽어
    // setTimeout(NaN) 으로 즉시 넘어갔다 — 컷신의 뜸이 통째로 사라졌다.
    const alias = WAIT_MS_ALIASES.find(([key]) => typeof command[key] === "number" && Number.isFinite(command[key]));
    if (!alias) return undefined;
    const [key, toMs] = alias;
    command.ms = Math.max(0, Math.round((command[key] as number) * toMs));
    delete command[key];
    return `wait.${key} 를 ms(밀리초 ${command.ms}) 로 옮겼습니다(기다리기의 시간 칸은 ms).`;
  }
  if (command.kind === "battleProcessing") return canonicalizeBattleCommand(command);
  if (command.kind === "fork") return canonicalizeForkCommand(command);
  if (command.kind === "setVariable" && command.value === undefined && typeof command.amount === "number") {
    // 변수 대입을 수치 명령(changeGold·changeItem)처럼 amount 로 쓴 사례(2026-09-24 갤러리 호러 r3:
    // `{kind:"setVariable",variableId,op:"=",amount:5}`) — 「value가 객체가 아닙니다」로 공용 이벤트가 통째로 거부됐다.
    command.value = command.amount;
    delete command.amount;
    return "setVariable.amount 를 value 로 옮겼습니다(변수 명령의 값 칸은 value).";
  }
  if (command.kind === "inputNumber" && typeof command.digits !== "number") {
    // 숫자 입력 자릿수를 amount·length 로 쓴 사례(2026-09-24 추격 호러 r5: `{kind:"inputNumber",variableId,amount:4}`)
    // — 「digits가 숫자가 아닙니다」로 금고 이벤트가 거부됐고, 모델은 정답을 적은 선택지로 물러났다.
    const alias = (["amount", "length", "maxDigits", "digitCount", "size"] as const).find(key => typeof command[key] === "number");
    if (alias) {
      command.digits = Math.max(1, Math.min(6, Math.trunc(command[alias] as number)));
      delete command[alias];
      return `inputNumber.${alias} 를 digits(자릿수) 로 옮겼습니다.`;
    }
    return undefined;
  }
  if (command.kind === "shop" && !Array.isArray(command.itemIds) && Array.isArray(command.stock) && command.stock.length > 0) {
    // 품목을 stock 에만 적은 사례(2026-11-30 들판 행상인: `{kind:"shop",stock:[…]}`) — stock 은 정본 칸인데 itemIds 가 없다고 반려됐다.
    // stock 줄의 itemId(또는 품목 ID 글)를 itemIds 로 모은다. 글만 적은 stock 은 정본 모양이 아니라 itemIds 로 옮기고 지운다.
    const stock = command.stock as unknown[];
    const ids = stock.map(entry => typeof entry === "string" ? entry : (entry as { itemId?: unknown } | null)?.itemId);
    if (!ids.every((id): id is string => typeof id === "string" && id.trim().length > 0)) return undefined;
    command.itemIds = [...new Set(ids.map(id => id.trim()))];
    if (stock.every(entry => typeof entry === "string")) {
      delete command.stock;
      return "shop.stock(품목 ID 글) 을 itemIds 로 옮겼습니다.";
    }
    return "shop.stock 의 itemId 로 itemIds 를 채웠습니다(stock 의 계절·가격은 그대로).";
  }
  if (command.kind === "text") {
    const textFixes: string[] = [];
    if (typeof command.body !== "string") {
      // 대사 본문을 `text` 로 쓴 사례 — body 가 없고 별칭 하나에만 문자열이 있으면 옮긴다.
      const aliases = TEXT_BODY_ALIASES.filter(key => typeof command[key] === "string");
      if (aliases.length === 1) {
        const alias = aliases[0]!;
        command.body = command[alias];
        delete command[alias];
        textFixes.push(`text.${alias} 를 body 로 옮겼습니다(문장 명령의 본문 칸은 body).`);
      }
    } else if (typeof command.text === "string") {
      delete command.text;
      textFixes.push("text 의 중복 text 필드를 정리했습니다(정본은 body).");
    }
    // 말풍선/화자 앵커 별칭(speakerEventId·target·actor·actorId·eventId·balloonTarget·speakerTarget·targetEventId·bubbleTarget)을 정본 speakerActor 로 옮긴다.
    const SPEAKER_ACTOR_ALIASES = ["speakerEventId", "target", "actor", "actorId", "eventId", "balloonTarget", "speakerTarget", "targetEventId", "bubbleTarget"] as const;
    for (const alias of SPEAKER_ACTOR_ALIASES) {
      if (typeof command[alias] === "string" && (command[alias] as string).trim()) {
        if (typeof command.speakerActor !== "string" || !command.speakerActor.trim()) {
          const val = (command[alias] as string).trim();
          command.speakerActor = val === "player" || val === "hero" ? "@player" : val;
          textFixes.push(`text.${alias} 를 speakerActor:${JSON.stringify(command.speakerActor)} 로 옮겼습니다.`);
        }
        delete command[alias];
      } else if (alias in command) {
        delete command[alias];
      }
    }
    if (textFixes.length > 0) return textFixes.join(" ");
  }
  let optionsFix: string | undefined;
  let promptFix: string | undefined;
  if (command.kind === "choices" && command.prompt === undefined && typeof command.text === "string" && command.text.trim()) {
    // 선택지 질문을 text 로 쓴 사례(2026-09-24 회상 스토리: 기억의 문 `{kind:"choices",text:"다이브하시겠습니까?",options}`).
    // 질문 칸은 prompt 라 런타임은 text 를 버리고, 검사는 모르는 필드로만 남긴다.
    command.prompt = command.text.trim();
    delete command.text;
    promptFix = "choices.text 를 prompt 로 옮겼습니다(선택지 질문의 정본 키는 prompt).";
  }
  if (command.kind === "choices" && command.prompt === undefined && typeof command.body === "string" && command.body.trim()) {
    // 선택지 질문을 text 명령의 본문 칸인 body 로 쓴 사례(2026-09-24 갤러리 호러 r3: 레버·초상화 3점·엔딩 등
    // 선택지 6건이 `{kind:"choices",body:"당겨보겠습니까?",options}` — upsert_event 는 받았지만 런타임이 body 를
    // 버려 플레이어는 물음 없는 선택지만 보았다). 질문 칸은 prompt 라 옮긴다.
    command.prompt = command.body.trim();
    delete command.body;
    promptFix = "choices.body 를 prompt 로 옮겼습니다(선택지 질문의 정본 키는 prompt).";
  }
  if (command.kind === "choices" && !Array.isArray(command.options)) {
    // 보기 목록을 `choices` 로 쓴 사례(2026-09-24 JRPG 도그푸딩: 여관 주인 `{kind:"choices",choices:[{text,branch}]}`)
    // — place_npc 가 「command.options is not iterable」 TypeError 로 죽었다. 보기 목록 칸은 options 하나라 옮긴다.
    const aliases = CHOICE_OPTIONS_ALIASES.filter(key => Array.isArray(command[key]));
    if (aliases.length === 1) {
      const alias = aliases[0]!;
      command.options = command[alias];
      delete command[alias];
      optionsFix = `choices.${alias} 를 options 로 옮겼습니다(선택지 보기 목록의 정본 키는 options).`;
    }
  }
  if (command.kind === "choices" && Array.isArray(command.options)) {
    // 네이티브 선택지 분기는 `branch` 다. SimplePage 선택지(`commands`)나 fork(`then`) 표기가 섞이면
    // 분기가 비거나 검증에서 거부됐다. branch 가 비어 있고 별칭 하나에만 명령이 있으면 옮긴다.
    const moved: string[] = [];
    for (const [index, rawOption] of command.options.entries()) {
      if (rawOption === null || typeof rawOption !== "object" || Array.isArray(rawOption)) continue;
      const option = rawOption as RecordValue;
      if (Array.isArray(option.branch) && option.branch.length > 0) continue;
      const aliases = CHOICE_BRANCH_ALIASES.filter(key => Array.isArray(option[key]) && (option[key] as unknown[]).length > 0);
      if (aliases.length !== 1) continue;
      const alias = aliases[0]!;
      option.branch = option[alias];
      delete option[alias];
      moved.push(`options[${index}].${alias}`);
    }
    return joinFixes(promptFix, optionsFix, moved.length > 0 ? `choices ${moved.join(", ")} 를 branch 로 옮겼습니다(선택지 분기의 정본 키는 branch).` : undefined);
  }
  if (promptFix) return promptFix;
  if (typeof command.kind === "string" && AMOUNT_OP_KINDS.has(command.kind)) {
    // 수치 명령의 양을 value·count·delta 로 쓴 사례(2026-10-31 씬 벤치 terra 흥정: `{kind:"changeGold",op:"-=",value:25}`)
    // — 「amount가 객체가 아닙니다」로 흥정 이벤트 전체가 두 번 거부됐다. 양 칸은 amount 하나다.
    const amountFix = canonicalizeAmountField(command);
    if (amountFix) return amountFix;
  }
  if (typeof command.kind === "string" && AMOUNT_OP_KINDS.has(command.kind) && typeof command.op !== "string") {
    const opAliasKey = command.action !== undefined ? "action" : command.operation !== undefined ? "operation" : undefined;
    const resolved = opAliasKey ? direction(command[opAliasKey]) : undefined;
    if (!resolved) {
      // op 없이 부호 있는 양만 준 사례(같은 판: `{kind:"changeGold",amount:-25}` → 「op가 문자열이 아닙니다」). 부호가 방향이다.
      if (opAliasKey === undefined && typeof command.amount === "number" && command.amount !== 0) {
        command.op = command.amount < 0 ? "-=" : "+=";
        command.amount = Math.abs(command.amount);
        return `${command.kind} 의 부호 있는 amount 를 op:"${command.op}" amount:${command.amount} 로 고쳤습니다.`;
      }
      return undefined;
    }
    delete command[opAliasKey!];
    command.op = resolved === "add" ? "+=" : "-=";
    return `${command.kind} ${opAliasKey} 을 op:"${command.op}" 로 고쳤습니다.`;
  }
  if (typeof command.kind === "string" && AMOUNT_OP_KINDS.has(command.kind)) {
    const cleaned: string[] = [];
    if (command.operation !== undefined) { delete command.operation; cleaned.push("operation"); }
    if (command.delta !== undefined && command.amount !== undefined) { delete command.delta; cleaned.push("delta"); }
    if (cleaned.length > 0) return `${command.kind} 의 중복 ${cleaned.join("·")} 필드를 정리했습니다.`;
  }
  if (command.kind === "showEmote") {
    const fixes: string[] = [];
    if ("eventId" in command) {
      if ((command.target === undefined || command.target === null) && typeof command.eventId === "string" && command.eventId.trim()) {
        command.target = command.eventId.trim();
        fixes.push("eventId→target");
      }
      delete command.eventId;
    }
    // showEmote.target 정규화: "player" | { eventId: string } — 문자열 이벤트 ID·"self"·"@player"·누락을 정본으로 변환.
    const rawTarget = command.target;
    if (rawTarget === undefined || rawTarget === null) {
      command.target = { eventId: "" };
      fixes.push("target→{eventId:\"\"}");
    } else if (typeof rawTarget === "string") {
      const trimmed = rawTarget.trim();
      if (/^@?(?:player|hero|주인공)$/iu.test(trimmed)) {
        if (trimmed !== "player") { command.target = "player"; fixes.push(`target:${trimmed}→"player"`); }
      } else if (/^@?(?:self|this|현재)$/iu.test(trimmed) || !trimmed) {
        command.target = { eventId: "" };
        fixes.push(`target:${trimmed || "empty"}→{eventId:""}`);
      } else {
        command.target = { eventId: trimmed };
        fixes.push(`target:${trimmed}→{eventId:${JSON.stringify(trimmed)}}`);
      }
    } else if (isRecordValue(rawTarget) && typeof rawTarget.eventId !== "string") {
      const id = typeof rawTarget.id === "string" ? rawTarget.id.trim() : typeof rawTarget.target === "string" ? rawTarget.target.trim() : "";
      if (/^@?(?:player|hero)$/iu.test(id)) { command.target = "player"; fixes.push("target.id→\"player\""); }
      else { command.target = { eventId: id }; fixes.push(`target→{eventId:${JSON.stringify(id)}}`); }
    }
    if (typeof command.emote === "string") {
      const em = command.emote.trim().toLowerCase();
      const EMOTE_ALIASES: Record<string, string> = {
        "!": "exclamation", exclaim: "exclamation", surprise: "exclamation", shock: "exclamation",
        "?": "question", confused: "question",
        "...": "ellipsis", dots: "ellipsis", silence: "ellipsis",
        angry: "anger", mad: "anger",
        happy: "smile",
        note: "music",
        love: "heart",
        sweatdrop: "sweat", nervous: "sweat",
      };
      if (em in EMOTE_ALIASES) {
        command.emote = EMOTE_ALIASES[em];
        fixes.push(`emote:${em}→${command.emote}`);
      }
    }
    if (command.durationMs === undefined && typeof command.ms === "number" && Number.isFinite(command.ms)) {
      command.durationMs = Math.max(100, Math.round(command.ms));
      fixes.push("ms→durationMs");
    }
    if (command.durationMs === undefined && typeof command.frames === "number" && Number.isFinite(command.frames)) {
      command.durationMs = Math.max(100, Math.round(command.frames * (1000 / 60)));
      fixes.push("frames→durationMs");
    }
    for (const stray of ["ms", "frames", "wait"] as const) {
      if (stray in command) { delete command[stray]; if (!fixes.some(f => f.startsWith(`${stray}→`))) fixes.push(`strip ${stray}`); }
    }
    if (fixes.length > 0) return `showEmote 필드 정리(${fixes.join(", ")}).`;
  }
  if (command.kind === "impactFrame") {
    const fixes: string[] = [];
    if (command.flashColor === undefined && typeof command.color === "string" && command.color.trim()) {
      command.flashColor = command.color.trim();
      fixes.push("color→flashColor");
    }
    if ("color" in command) delete command.color;
    if (command.durationMs === undefined && typeof command.ms === "number" && Number.isFinite(command.ms)) {
      command.durationMs = Math.max(100, Math.round(command.ms));
      fixes.push("ms→durationMs");
    }
    if ("ms" in command) delete command.ms;
    if (fixes.length > 0) return `impactFrame 필드 정리(${fixes.join(", ")}).`;
  }
  if (command.kind === "changeEquipment") {
    if (command.equipmentId === undefined && typeof command.itemId === "string" && command.itemId.trim()) {
      command.equipmentId = command.itemId.trim();
      delete command.itemId;
      return "changeEquipment.itemId 를 equipmentId 로 옮겼습니다.";
    }
    if ("itemId" in command && command.equipmentId !== undefined) {
      delete command.itemId;
      return "changeEquipment 의 중복 itemId 필드를 정리했습니다.";
    }
  }
  if (command.kind === "setLighting" && "sources" in command) {
    delete command.sources;
    return "setLighting 의 미지원 sources 필드를 정리했습니다(맵 광원은 set_map_lighting 사용).";
  }
  if (command.kind === "stopAudio" && ("ms" in command || "fadeMs" in command)) {
    const rawMs = typeof command.ms === "number" ? command.ms : typeof command.fadeMs === "number" ? command.fadeMs : undefined;
    if (command.fadeOutMs === undefined && rawMs !== undefined && Number.isFinite(rawMs)) {
      command.fadeOutMs = Math.max(0, Math.round(rawMs));
    }
    delete command.ms;
    delete command.fadeMs;
    return "stopAudio.ms/fadeMs 를 fadeOutMs 로 옮겼습니다.";
  }
  if (command.kind === "showPicture") {
    const picFixes: string[] = [];
    const dropped = (["width", "height", "fit"] as const).filter((k) => k in command);
    for (const k of dropped) delete command[k];
    if (dropped.length > 0) picFixes.push(`미지원 ${dropped.join("·")} 제거`);
    // showPicture.scale 은 백분율(기본 100 = 1.0배)이다 — 모델이 배율 1(또는 0.5~4)로 보내 CG가 14×8px 점으로 쪼그라드는 사고 방지(rom4-22).
    if (typeof command.scale === "number" && Number.isFinite(command.scale) && command.scale > 0 && command.scale <= 4) {
      const prev = command.scale;
      command.scale = Math.round(prev * 100);
      picFixes.push(`scale ${prev}→${command.scale}%`);
    }
    if (picFixes.length > 0) return `showPicture 의 ${picFixes.join(" · ")} 를 정리했습니다.`;
  }
  if (command.kind === "text" && "anchor" in command) {
    delete command.anchor;
    return "text 의 미지원 anchor 필드를 정리했습니다(말풍선 화자는 bubbleTarget 사용).";
  }
  if (command.kind === "choices" && "cancelIndex" in command) {
    delete command.cancelIndex;
    return "choices 의 미지원 cancelIndex 필드를 정리했습니다.";
  }
  if (command.kind === "inn" && "cost" in command) {
    if (command.price === undefined && typeof command.cost === "number") command.price = command.cost;
    delete command.cost;
    return "inn.cost 를 정본 price 로 옮겼습니다.";
  }
  if ((command.kind === "changeActorHp" || command.kind === "battleProcessing") && "allowDeath" in command) {
    if (command.kind === "changeActorHp" && command.allowKnockout === undefined && typeof command.allowDeath === "boolean") {
      command.allowKnockout = command.allowDeath;
    }
    delete command.allowDeath;
    return `${String(command.kind)} 의 미지원 allowDeath 필드를 정리했습니다.`;
  }
  if (command.kind === "moveEvent" && Array.isArray(command.moves) && (command.route === undefined || command.route === null)) {
    // moveEvent 의 평면 moves 배열을 정본 route:{moves} 로 감싼다(rom4-23).
    command.route = {
      moves: command.moves,
      ...(typeof command.repeat === "boolean" ? { repeat: command.repeat } : {}),
      ...(typeof command.skippable === "boolean" ? { skippable: command.skippable } : {}),
    };
    delete command.moves;
    delete command.repeat;
    delete command.skippable;
    return "moveEvent.moves 를 정본 route:{moves} 로 옮겼습니다.";
  }
  if (command.kind === "flash" || command.kind === "flashScreen") {
    const flFixes: string[] = [];
    if (command.kind === "flash") {
      command.kind = "flashScreen";
      flFixes.push('kind:"flash"→"flashScreen"');
    }
    if (command.flashColor !== undefined) {
      if (command.color === undefined && typeof command.flashColor === "string" && command.flashColor.trim()) {
        command.color = command.flashColor.trim();
        flFixes.push("flashColor→color");
      }
      delete command.flashColor;
      if (!flFixes.includes("flashColor→color")) flFixes.push("strip flashColor");
    }
    if (flFixes.length > 0) return `flashScreen 필드 정리(${flFixes.join("·")}).`;
  }
  if (command.kind === "fadeScreen" && typeof command.mode !== "string") {
    const raw = (["direction", "fade", "type"] as const).map((k) => command[k]).find((v) => typeof v === "string" && v.trim()) as string | undefined;
    if (raw) {
      command.mode = /in|밝|열|복귀/iu.test(raw) ? "in" : "out";
      delete command.direction; delete command.fade; delete command.type;
      return `fadeScreen.mode 를 "${String(command.mode)}" 로 정리했습니다.`;
    }
    if (typeof command.mode === "number" || typeof command.mode === "boolean") {
      command.mode = command.mode ? "out" : "in";
      return `fadeScreen.mode 를 문자열 "${String(command.mode)}" 로 정리했습니다.`;
    }
  }
  if (command.kind === "changeFace") {
    const cfFixes: string[] = [];
    const alias = (["portraitResourceId", "bustResourceId", "faceResourceId"] as const).find(
      (k) => typeof command[k] === "string" && (command[k] as string).trim(),
    );
    if (alias) {
      if (typeof command.resourceId !== "string" || !command.resourceId.trim()) {
        command.resourceId = (command[alias] as string).trim();
      }
      delete command[alias];
      cfFixes.push(`${alias}→resourceId`);
    }
    // appearanceId 와 resourceId 를 동시에 보내면 resourceId 가 외형 초상을 가려 말풍선 아바타가 빠진다(rom5-22).
    if (typeof command.appearanceId === "string" && command.appearanceId.trim() && typeof command.resourceId === "string" && command.resourceId.trim()) {
      delete command.resourceId;
      cfFixes.push("appearanceId 우선(중복 resourceId 정리)");
    }
    if ("slot" in command) {
      const slotVal = typeof command.slot === "string" ? command.slot.trim() : "";
      if (!command.presentation && (slotVal === "face" || slotVal === "bust" || slotVal === "full")) {
        command.presentation = slotVal;
      }
      delete command.slot;
      cfFixes.push("slot→presentation");
    }
    if (cfFixes.length > 0) return `changeFace 의 ${cfFixes.join("·")} 필드를 정리했습니다.`;
  }
  // recoverAll 은 actorId?(선택)만 받는다 — 모델이 {kind:"recoverAll", target:"party"} 처럼 target 을 보내면 런타임 경고가 쌓인다.
  if (command.kind === "recoverAll" && "target" in command) {
    const rawTarget = typeof command.target === "string" ? command.target.trim() : "";
    if (rawTarget && !/^(?:party|all|entire|everyone|전원|파티)$/iu.test(rawTarget) && typeof command.actorId !== "string") {
      command.actorId = rawTarget;
    }
    delete command.target;
    return "recoverAll 의 target 필드를 정본(파티 전원/actorId)으로 정리했습니다.";
  }
  // addLight 는 {kind:"addLight", source:{id, at, radius, color, intensity, flicker}} 꼴이 정본이다.
  // 모델이 평탄한 필드({kind:"addLight", id, x, y, color, radius, intensity})를 보내면 런타임이 통째로 무시한다 — source 로 묶고 픽셀 착각 반경(>20)도 칸으로 환산한다.
  if (command.kind === "addLight") {
    if (!isRecordValue(command.source) && isRecordValue(command.light)) {
      command.source = command.light;
      delete command.light;
      if (typeof (command.source as RecordValue).radius === "number" && ((command.source as RecordValue).radius as number) > 20) {
        (command.source as RecordValue).radius = Math.max(2, Math.min(12, Math.round(((command.source as RecordValue).radius as number) / 16)));
      }
      return "addLight.light 를 정본 source 로 옮겼습니다.";
    }
    const FLAT_KEYS = ["id", "at", "x", "y", "eventId", "radius", "intensity", "color", "flicker", "edge", "cone"] as const;
    const hasFlat = FLAT_KEYS.some((k) => k in command);
    if (!isRecordValue(command.source) && hasFlat) {
      const at = isRecordValue(command.at)
        ? command.at
        : typeof command.eventId === "string" && command.eventId.trim()
          ? { eventId: command.eventId.trim() }
          : typeof command.x === "number" && typeof command.y === "number"
            ? { x: command.x, y: command.y }
            : { kind: "player" };
      const rawRadius = typeof command.radius === "number" && Number.isFinite(command.radius) ? Math.max(0, command.radius) : 4;
      const radius = rawRadius > 20 ? Math.max(2, Math.min(12, Math.round(rawRadius / 16))) : rawRadius;
      const source: RecordValue = {
        id: typeof command.id === "string" && command.id.trim() ? command.id.trim() : "light",
        at,
        radius,
        ...(typeof command.intensity === "number" && Number.isFinite(command.intensity) ? { intensity: Math.max(0, Math.min(1, command.intensity)) } : {}),
        ...(typeof command.color === "string" && command.color.trim() ? { color: command.color.trim() } : {}),
        ...(command.flicker === true ? { flicker: true } : {}),
        ...(command.edge === "hard" ? { edge: "hard" } : {}),
        ...(isRecordValue(command.cone) ? { cone: command.cone } : {}),
      };
      for (const k of FLAT_KEYS) delete command[k];
      command.source = source;
      return "addLight 의 평탄 필드를 정본 source 객체로 정리했습니다.";
    }
    if (isRecordValue(command.source) && typeof command.source.radius === "number" && command.source.radius > 20) {
      command.source.radius = Math.max(2, Math.min(12, Math.round(command.source.radius / 16)));
      return "addLight.source.radius 의 픽셀 단위 착각 값을 타일 반경으로 보정했습니다.";
    }
  }
  // label / gotoLabel 은 name 필드가 정본이다 — 모델이 {kind:"label", label:"..."} / {kind:"gotoLabel", label:"..."} 로 쓰면
  // 런타임이 label 을 무시해 라벨 점프·수수께끼 루프가 통째로 깨진다(Round 11 실측).
  if ((command.kind === "label" || command.kind === "gotoLabel") && typeof command.name !== "string") {
    const aliasKey = (["label", "target", "id"] as const).find((k) => typeof command[k] === "string" && (command[k] as string).trim().length > 0);
    if (aliasKey) {
      command.name = (command[aliasKey] as string).trim();
      delete command[aliasKey];
      return `${String(command.kind)}.${aliasKey} 를 정본 name:${JSON.stringify(command.name)} 으로 옮겼습니다.`;
    }
  }
  return undefined;
}

const AMOUNT_ALIASES = ["value", "count", "delta", "quantity", "gold"] as const;
function canonicalizeAmountField(command: RecordValue): string | undefined {
  if (command.amount !== undefined) return undefined;
  const aliases = AMOUNT_ALIASES.filter(key => typeof command[key] === "number");
  if (aliases.length !== 1) return undefined;
  const key = aliases[0]!;
  command.amount = command[key];
  delete command[key];
  return `${String(command.kind)}.${key} 를 amount 로 옮겼습니다(수치 명령의 양 칸은 amount).`;
}

const INLINE_TEXT_FACE_KEYS = ["face", "faceResourceId", "portrait", "portraitResourceId", "bust", "bustResourceId", "appearanceId"] as const;
const INLINE_TEXT_FACE_META_KEYS = ["facePosition", "portraitMode", "portraitPosition"] as const;

function liftInlineTextFace(command: RecordValue): { changeFace: RecordValue; note: string } | undefined {
  if (command.kind !== "text") return undefined;
  const present = INLINE_TEXT_FACE_KEYS.filter((k) => k in command);
  const metaPresent = INLINE_TEXT_FACE_META_KEYS.filter((k) => k in command);
  if (present.length === 0) {
    for (const k of metaPresent) delete command[k];
    return undefined;
  }
  const rawPos = command.facePosition ?? command.portraitPosition;
  let position: "left" | "right" = rawPos === "right" ? "right" : "left";
  const rawMode = command.portraitMode;
  let presentation: "face" | "bust" | "full" | undefined =
    rawMode === "face" || rawMode === "bust" || rawMode === "full" ? rawMode : undefined;
  let resourceId = "";
  let appearanceId: string | undefined;
  let expression: string | undefined;
  let flipHorizontally = false;

  const primary = command.face ?? command.portrait ?? command.bust ?? command.faceResourceId ?? command.portraitResourceId ?? command.bustResourceId;
  if (primary === null || primary === "") {
    resourceId = "";
  } else if (typeof primary === "string" && primary.trim()) {
    const trimmed = primary.trim();
    if (/^(?:none|clear|off)$/iu.test(trimmed)) resourceId = "";
    else resourceId = trimmed;
  } else if (isRecordValue(primary)) {
    const rid = primary.resourceId ?? primary.id ?? primary.faceResourceId ?? primary.portraitResourceId ?? primary.bustResourceId;
    if (typeof rid === "string" && rid.trim()) resourceId = rid.trim();
    if (typeof primary.appearanceId === "string" && primary.appearanceId.trim()) appearanceId = primary.appearanceId.trim();
    if (typeof primary.expression === "string" && primary.expression.trim()) expression = primary.expression.trim();
    if (primary.position === "right") position = "right";
    else if (primary.position === "left") position = "left";
    if (primary.presentation === "face" || primary.presentation === "bust" || primary.presentation === "full") presentation = primary.presentation;
    if (typeof primary.flipHorizontally === "boolean") flipHorizontally = primary.flipHorizontally;
    else if (typeof primary.mirror === "boolean") flipHorizontally = primary.mirror;
  }
  if (!appearanceId && typeof command.appearanceId === "string" && command.appearanceId.trim()) {
    appearanceId = command.appearanceId.trim();
  }
  if (!presentation && ("bust" in command || "bustResourceId" in command) && (resourceId || appearanceId)) {
    presentation = "bust";
  }
  for (const k of present) delete command[k];
  for (const k of metaPresent) delete command[k];

  const changeFace: RecordValue = {
    kind: "changeFace",
    resourceId,
    ...(appearanceId ? { appearanceId } : {}),
    ...(expression ? { expression } : {}),
    ...(presentation ? { presentation } : {}),
    position,
    flipHorizontally,
  };
  return {
    changeFace,
    note: `text.${present.join("+")} 를 앞선 changeFace(${appearanceId || resourceId || "해제"}) 명령으로 승격했습니다.`,
  };
}

function expandTextLines(command: RecordValue): { extras: RecordValue[]; note: string } | undefined {
  if (command.kind !== "text" || !Array.isArray(command.lines)) return undefined;
  const rawLines = (command.lines as unknown[])
    .filter((entry): entry is string => typeof entry === "string" && entry.trim().length > 0);
  delete command.lines;
  if (typeof command.body === "string" && command.body.trim().length > 0) {
    return { extras: [], note: "text 의 중복 lines 필드를 정리했습니다(정본은 body)." };
  }
  if (rawLines.length === 0) return undefined;
  command.body = rawLines[0]!;
  const extras = rawLines.slice(1).map((line) => ({ ...command, body: line }));
  return { extras, note: `text.lines(${rawLines.length}줄) 를 순차 text 명령으로 펼쳤습니다.` };
}

/** 명령 목록과 모든 중첩 분기를 제자리에서 고친다. */
export function canonicalizeCommandFieldAliases(commands: readonly unknown[] | undefined, onFix?: (message: string) => void): void {
  if (!Array.isArray(commands)) return;
  const list = commands as unknown[];
  for (let i = 0; i < list.length; i += 1) {
    const command = list[i];
    if (isRecordValue(command) && command.kind === "text") {
      const lifted = liftInlineTextFace(command);
      if (lifted) {
        list.splice(i, 0, lifted.changeFace);
        i += 1;
        onFix?.(lifted.note);
      }
      const expanded = expandTextLines(command);
      if (expanded) {
        if (expanded.extras.length > 0) list.splice(i + 1, 0, ...expanded.extras);
        onFix?.(expanded.note);
      }
    }
    const fixed = canonicalizeCommandFieldAlias(command);
    if (fixed) onFix?.(fixed);
    if (command && typeof command === "object" && typeof (command as RecordValue).kind === "string") {
      let branches: readonly (readonly Command[])[] = [];
      try { branches = nestedCommandLists(command as Command); } catch { branches = []; }
      for (const branch of branches) canonicalizeCommandFieldAliases(branch as readonly unknown[], onFix);
    }
  }
}

/** 조건 나무 안의 {kind:"var", id} → {kind:"variable", variableId}(all·any·not 안쪽까지). 고친 수를 돌려준다. */
// 「이 동료가 파티에 있다」를 다른 엔진식 이름으로 쓴 사례(2026-11-03 조수 대조 B7 설원 Argon:
// {kind:"actorInParty",actorId,present:true} 페이지 조건 넷이 「알 수 없는 condition kind」로 이벤트째 거절됐다) — 정본은 {kind:"actor",actorId,present}.
const ACTOR_IN_PARTY_KIND = /^(actor_?in_?party|in_?party|party_?has(_?actor)?|party_?member|has_?actor|party_?includes)$/iu;
export function fixActorPartyConditions(node: unknown): number {
  if (Array.isArray(node)) return node.reduce((n: number, c) => n + fixActorPartyConditions(c), 0);
  if (!node || typeof node !== "object") return 0;
  const c = node as RecordValue;
  let n = 0;
  // {kind:"actor",actorId} 에 present 를 빼먹은 사례(같은 날 B7 Opus: 「condition.present가 boolean이 아닙니다」) — 「있다」로 읽는다.
  if (c.kind === "actor" && typeof c.actorId === "string" && c.present === undefined) { c.present = c.value === false ? false : true; delete c.value; n++; }
  if (typeof c.kind === "string" && ACTOR_IN_PARTY_KIND.test(c.kind) && (typeof c.actorId === "string" || typeof c.actor === "string")) {
    c.kind = "actor";
    if (c.actorId === undefined) { c.actorId = c.actor; delete c.actor; }
    if (typeof c.present !== "boolean") c.present = c.value === false || c.inParty === false ? false : true;
    delete c.value; delete c.inParty;
    n++;
  }
  if (Array.isArray(c.conditions)) n += fixActorPartyConditions(c.conditions);
  if (c.condition) n += fixActorPartyConditions(c.condition);
  return n;
}

export function fixVarConditions(node: unknown): number {
  if (Array.isArray(node)) return node.reduce((n: number, c) => n + fixVarConditions(c), 0);
  if (!node || typeof node !== "object") return 0;
  const c = node as RecordValue;
  let n = 0;
  if (c.kind === "var" && (typeof c.id === "string" || typeof c.variableId === "string") && (c.op !== undefined || c.value !== undefined)) {
    c.kind = "variable";
    if (c.variableId === undefined) { c.variableId = c.id; delete c.id; }
    if (c.op === undefined) c.op = "==";
    n++;
  }
  if (Array.isArray(c.conditions)) n += fixVarConditions(c.conditions);
  if (c.condition) n += fixVarConditions(c.condition);
  return n;
}
