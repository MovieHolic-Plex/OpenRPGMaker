import { GOAL_CAMPAIGN_MARKER } from "./goalCommand";
import { declaredTurn } from "../v2/request/declaration";

/**
 * composePiTask 가 사용자 글과 의도 메모(모험 지침·참조 작품·시공 노트…) 사이에 끼우는 경계선.
 * 메모는 사용자 글이 아니다 — 경계선 뒤의 지침 텍스트는 사용자 의도 판정에서 제외한다.
 */
export const INTENT_NOTE_BOUNDARY = "\n\n[의도 메모 — 아래는 사용자 글이 아니라 시스템 지침]\n";

/**
 * 사용자 글 뒤에 우리가 조립한 지시(체크리스트·전투 화면 안내·장르 요령…)를 경계선 너머로 붙인다.
 */
export function withIntentNote(userText: string, note: string): string {
  const own = userText.trim(), memo = note.trim();
  return memo ? `${own}${INTENT_NOTE_BOUNDARY}${memo}` : own;
}

const GOAL_USER_HEAD = "\n\n사용자 목표:\n";

/**
 * 사용자 글만 돌려준다 — 경계선 뒤 의도 메모와 /goal 캠페인 계약을 뺀다.
 */
export function withoutIntentNote(task: string): string {
  let own = task;
  if (own.trimStart().startsWith(GOAL_CAMPAIGN_MARKER)) {
    const head = own.indexOf(GOAL_USER_HEAD);
    if (head >= 0) own = own.slice(head + GOAL_USER_HEAD.length);
  }
  const at = own.indexOf(INTENT_NOTE_BOUNDARY);
  return at < 0 ? own : own.slice(0, at);
}

const CONTEXT_FOOTER = "\n\n[컨텍스트]";

/** 기록에 남길 사용자 글 — 우리가 붙인 지침은 빼고, 패널이 끝에 붙인 [컨텍스트] 꼬리표(대상 맵)는 남긴다. */
export function auditedUserText(text: string): string {
  const own = withoutIntentNote(text);
  if (own === text) return text;
  const footer = text.lastIndexOf(CONTEXT_FOOTER);
  return footer >= 0 && !own.includes(CONTEXT_FOOTER) ? `${own.trimEnd()}${text.slice(footer)}` : own;
}

/**
 * 사용자 글과 우리가 붙인 지침(/goal 캠페인 계약·경계선 뒤 의도 메모)을 나눈다.
 */
export function splitIntentNote(task: string): { readonly own: string; readonly notes: string } {
  const own = withoutIntentNote(task);
  let head = "";
  if (task.trimStart().startsWith(GOAL_CAMPAIGN_MARKER)) {
    const at = task.indexOf(GOAL_USER_HEAD);
    if (at >= 0) head = task.slice(0, at);
  }
  const at = task.indexOf(INTENT_NOTE_BOUNDARY);
  const note = at < 0 ? "" : task.slice(at + INTENT_NOTE_BOUNDARY.length);
  return { own, notes: [head.trim(), note.trim()].filter(Boolean).join("\n\n") };
}

const MONSTER_HEADER_PREFIXES = ["장르 프리셋:", "선택한 시작 장르:"] as const;
const MONSTER_HEADER_TOKENS = ["monster-collect", "monster_collect", "몬스터 수집", "포켓몬", "pokemon"] as const;
const MONSTER_EXPLICIT_TOOLS = [
  "build_monster_game",
  "build_monster_tournament",
  "build_monster_expedition",
  "configure_monster_system",
  "configure_monster_campaign",
  "configure_monster_style",
  "define_monster_species",
  "define_monster_families",
  "place_monster_center",
  "place_trainer",
  "place_badge_gate",
  "give_starter_monsters",
] as const;

function hasCanonicalMonsterHeader(text: string): boolean {
  for (const rawLine of text.split("\n")) {
    let line = rawLine.trim();
    if (line.startsWith("/goal ")) line = line.slice("/goal ".length).trimStart();
    const prefix = MONSTER_HEADER_PREFIXES.find((p) => line.startsWith(p));
    if (!prefix) continue;
    const rest = line.slice(prefix.length).trim().toLowerCase();
    if (MONSTER_HEADER_TOKENS.some((tok) => rest.includes(tok))) return true;
  }
  return false;
}

function hasExplicitMonsterTool(text: string): boolean {
  return MONSTER_EXPLICIT_TOOLS.some((tool) => text.includes(tool));
}

function hasDeclaredMonsterTurn(rawTask: string): boolean {
  const turn = declaredTurn(rawTask) ?? declaredTurn(withoutIntentNote(rawTask));
  if (!turn) return false;
  return turn.genre === "monster"
    || turn.topics?.some((t) => t === "monsters" || t === "trainer") === true;
}

/**
 * 몬스터 수집·육성·대전 의도가 있는가 — 자연어 정규식 추측을 제거하고,
 * 구조화 선언(declare_turn.genre/topics) · 정본 장르 헤더 · 명시적 몬스터 도구 호출만 판정한다.
 */
export function hasMonsterCollectIntent(rawTask: string): boolean {
  if (hasDeclaredMonsterTurn(rawTask)) return true;
  const task = withoutIntentNote(rawTask);
  return hasCanonicalMonsterHeader(task) || hasExplicitMonsterTool(task);
}

export type MonsterGameRequestKind = 'campaign' | 'tournament' | 'expedition' | null;

/**
 * 몬스터 게임 제작 요청의 종류 — 구조화 선언·정본 헤더·명시적 빌드 도구 이름만 읽는다.
 */
export function classifyMonsterGameRequest(rawTask: string, _blank = false): MonsterGameRequestKind {
  const task = withoutIntentNote(rawTask);
  if (task.includes("build_monster_tournament")) return 'tournament';
  if (task.includes("build_monster_expedition")) return 'expedition';
  if (task.includes("build_monster_game")) return 'campaign';
  const turn = declaredTurn(rawTask) ?? declaredTurn(task);
  if (turn?.genre === "monster" && turn.scope === "wholeGame") return 'campaign';
  if (hasCanonicalMonsterHeader(task)) return 'campaign';
  return null;
}

/** 정본 몬스터 캠페인 제작 요청인가. */
export function requestsEmeraldMonsterGame(rawTask: string): boolean {
  return classifyMonsterGameRequest(rawTask) === 'campaign';
}

/** 요청에 적힌 캠페인 규모. 없으면 해당 키가 없다 — 없는 값을 지어내지 않는다. */
export interface MonsterCampaignRequestScale {
  /** 체육관(=배지) 수. 0이면 체육관 없음. */
  readonly gymCount?: number;
  readonly speciesCount?: number;
  readonly mapCount?: number;
}

function stripSectionBlock(text: string, marker: string): string {
  const start = text.indexOf(marker);
  if (start < 0) return text;
  const end = text.indexOf("\n\n", start);
  return end < 0 ? text.slice(0, start) : `${text.slice(0, start)}${text.slice(end + 2)}`;
}

function stripLineStartingWith(text: string, marker: string): string {
  const start = text.indexOf(marker);
  if (start < 0) return text;
  const end = text.indexOf("\n", start);
  return end < 0 ? text.slice(0, start) : `${text.slice(0, start)}${text.slice(end)}`;
}

function userText(task: string): string {
  const withoutBlock = stripSectionBlock(withoutIntentNote(task), "[전체 몬스터 게임 제작]");
  return stripLineStartingWith(withoutBlock, "[요청에서 읽은 규모]");
}

function parseExplicitIntParam(text: string, key: string): number | undefined {
  const low = text.toLowerCase();
  const keyLow = key.toLowerCase();
  let from = 0;
  while (from < low.length) {
    const at = low.indexOf(keyLow, from);
    if (at < 0) return undefined;
    let i = at + keyLow.length;
    while (i < text.length && (text[i] === " " || text[i] === "\t" || text[i] === '"' || text[i] === "'")) i += 1;
    if (text[i] !== ":" && text[i] !== "=") { from = at + 1; continue; }
    i += 1;
    while (i < text.length && (text[i] === " " || text[i] === "\t")) i += 1;
    let j = i;
    while (j < text.length && text[j]! >= "0" && text[j]! <= "9") j += 1;
    if (j > i) return Number(text.slice(i, j));
    from = at + 1;
  }
  return undefined;
}

/** 명시적 구조화 파라미터(gymCount/speciesCount/mapCount)만 읽는다 — 자연어 숫자 정규식 파싱을 제거했다. */
export function parseMonsterCampaignScale(taskInput: string): MonsterCampaignRequestScale {
  const task = userText(taskInput);
  const out: { gymCount?: number; speciesCount?: number; mapCount?: number } = {};
  const gyms = parseExplicitIntParam(task, "gymCount");
  if (gyms !== undefined) out.gymCount = Math.max(0, Math.min(8, gyms));
  const species = parseExplicitIntParam(task, "speciesCount");
  if (species !== undefined && species > 0) out.speciesCount = species;
  const maps = parseExplicitIntParam(task, "mapCount");
  if (maps !== undefined && maps > 0) out.mapCount = maps;
  return out;
}

/** 모델이 요청 문장 그대로 인자를 넘기도록 의도 메모 끝에 붙이는 한 줄. 읽은 값이 없으면 빈 문자열. */
export function monsterScaleNote(task: string): string {
  const s = parseMonsterCampaignScale(task);
  const parts = [s.gymCount !== undefined ? (s.gymCount === 0 ? 'gymCount:0(체육관 없음 — 관장·배지 없는 캠페인)' : `gymCount:${s.gymCount}(체육관·배지 정확히 ${s.gymCount}개)`) : '', s.speciesCount ? `speciesCount:${s.speciesCount}` : '', s.mapCount ? `mapCount:${s.mapCount}` : ''].filter(Boolean);
  return parts.length ? `\n[요청에서 읽은 규모] build_monster_game 에 ${parts.join(', ')} 를 그대로 넘긴다 — 빠뜨리면 첫 판 MVP(체육관 1·맵 5장)로 지어져 요청과 어긋나고 완료 검사가 막는다.` : '';
}

export const MONSTER_GAME_INITIAL_TOOLS = ['get_project_summary','read_game_systems','read_monster_game','configure_monster_style','build_monster_game','configure_monster_campaign','review_monster_game','review_game_systems','get_opening','review_opening','show_opening_image','find_tools','define_monster_families','rename_monster_species','place_trainer','place_monster_center','place_badge_gate','set_type_chart','set_encounter_table','upsert_skill','upsert_item','upsert_state','define_monster_species','place_field_obstacle','configure_fishing'] as const;
export const MONSTER_GAME_PRODUCTION_PROMPT = `[전체 몬스터 게임 제작]
포켓몬형 전체 게임 요청은 에메랄드 참고 프로필을 기본으로 사용한다. read_monster_game/read_game_systems로 실제 현재 내용을 읽고 configure_monster_style(reference:emerald)를 적용한다.
빈 프로젝트에는 build_monster_game(mode:create)를 사용한다. 기획서·요청에 고유명(지방·시작 마을·박사·첫 도로·첫 체육관·첫 관장·첫 배지, 게임 제목)이 있으면 title 과 names 로 그대로 넘긴다 — 넘기지 않으면 기본 이름(별싹 마을·천문박사·유림)이 남는다. 시작 마을이 사막·눈·바닷가·화산(용암·재·화산 섬)으로 적혀 있으면 startTheme(desert|snow|coast|volcano)도 넘긴다 — 빠뜨리면 사막 기획인데 풀밭 마을에서 시작한다. 체육관 이름·관장·배지·타입이 기획서에 있으면 names.gyms 에 1관부터 순서대로(타입은 바위→rock, 물→water…) 넘긴다 — 이름만 「바위 체육관」이고 관장이 풀 몬스터를 내보내지 않게. 첫 도로 트레이너 직업명은 names.firstRouteTrainers. 이미 캠페인이 있으면 mode:repair로 보수한다. 저작 게임을 전부 버린다고 명시한 요청만 replace:true로 전체를 교체한다. 새 게임의 기본은 첫 판 MVP 다(scale·gymCount 생략: 맵 5장 — 시작 마을·박사 연구소·1번길·다음 마을·체육관, 첫 배지가 끝 지점이고 엔딩은 만들지 않는다). 사용자가 큰 게임·전체 캠페인·여덟 체육관·리그를 분명히 청할 때만 scale:"full" 또는 gymCount 를 넘긴다. 더 키우는 것은 사용자가 이어서 청할 때 한다. 설정 도구만 실행하고 게임을 지었다고 보고하지 않는다.
요청이 규모를 말하면 인자로 넘긴다 — 체육관 수는 gymCount(0~8), 도감 종 수는 speciesCount. 빠뜨리면 첫 판 MVP(체육관 1·맵 5장)가 나와 요청과 어긋나고 완료 검사가 막는다. 이미 지은 캠페인의 체육관 수를 줄이라는 요청은 configure_monster_campaign 의 badgeCount 로(정의·관장 이벤트·잠금·서사가 함께 줄고, definition 배열만 줄이면 거부된다). 체육관 승리 때의 「배지 획득」 연출은 build_monster_game 이 이미 넣는다 — 직접 지은 관장·뺀 연출은 configure_monster_campaign 의 badgeCeremony 로 심고, 「배지 N개 필요한 길·문」은 place_badge_gate(조건 badgeCount, 넓은 길은 cells), 원작식 복종 레벨 상한은 configure_monster_campaign 의 obedienceLevelCaps. 배지 스위치는 mx_badge_N(campaign.badges[].switchId). 시작 마을 풍경 중 지원 밖 테마는 가까운 테마로 대체했다고 밝힌다.
공용 캠페인 생성기는 기본(규모 인자 없음)이면 첫 판 MVP 5맵을, scale:"full" 이면 72맵·60종·8체육관·리그·스토리·엔딩·후일담을, gymCount 가 있으면 그 수에 맞춘 캠페인을 실제 보통 Project로 만든다. 사용한 원본 캠페인/그림은 재사용했다고 밝히고, 새로운 세계를 직접 설계했다고 주장하지 않는다. 마을·체육관·실내는 공용 판을 쓰지만 길·필드·동굴·던전 맵은 생성기가 매번 새 씨앗(mapSeed, 결과 data.mapSeed)으로 새로 짠다 — 요청이 길의 길이·갈림길·물·절벽·명소를 말하면 fieldMaps(열쇠 river·forest·beach…)로 넘긴다. review_monster_game 의 templateCopies/warnings 는 참고 견본과 40% 이상 같은 필드 맵이다. 보수는 기존 타일·맵 연결·로스터·시작·플레이 세션·사용자 오프닝을 보존한다. 기존 오프닝을 에메랄드 교수 소개로 바꾸라는 명시 요청이면 replaceOpening:true를 함께 준다.
교수/몬스터 소개는 실제 Enter 확인 오프닝으로 게임의 시작과 동료 선택에 이어진다. 임의 왕국/그림책 소개로 바꾸거나 선택 전 이미 동료를 소유한 장면을 만들지 않는다. get_opening/show_opening_image로 실제 연결 그림을 확인한다.
에메랄드 도트 규격: 필드 그림은16×32 원본, 인물 잉크는 주인공14×20~21픽셀, 팔레트15불투명색+투명이다. 에디터24×32는 포장 칸이며 원본을 x4 투명여백에 그대로 넣는다.24×32 인물을 그리거나 늘리지 않는다. 전투 인물/교수 소개는64×64다. 공용 검수된 그림은 build_monster_game(mode:create|repair)의 캐스트를 우선 쓰고 새로운 걷기 그림은 pokemon-character-motion 하네스의 import→check→preview→review→gate→build를 거쳐 공유팩에 등록해야 한다. 구조 통과만으로 그림 품질 승인이나 실제 플레이 완료를 주장하지 않는다. 교수의 실제 눈·입·손 모션은 configure_opening_portrait_motion으로 연결하며 Enter 페이지와 음악의 재시작으로 움직임을 대신하지 않는다.
startTheme 는 시작 마을·1번길·전투 배경뿐 아니라 타이틀 키아트(그 풍경 그림이 설치돼 있으면)와 테마 주민 칩(사용자가 Allow 해 설치한 칩이 있을 때만, 없으면 기본 칩)도 고른다 — 조수가 타이틀이나 주민 그림을 따로 만들어 끼우지 않는다. 마을 빈터는 생성기가 쓰임(숲 덩이·꽃밭·눈놀이 터·선인장 밭·파라솔 쉼터…)으로 이미 채운다. 만든 뒤 「○○ 마을 왼쪽 아래 빈 곳 채워」 같은 이어 고치기는 build_monster_game 을 다시 부르지 말고 furnish_outdoor_area(mapId, region:bottom-left) 한 번 → show_map_region 으로 본다.
마지막 변경 뒤 read_monster_game 및 review_monster_game, read_game_systems 및 review_game_systems, review_opening을 실제로 실행한다. 완료 검사 문제는 도구로 해결하며 요청한 규모(기본은 첫 판 MVP 5맵, full 은 72맵/60종/8관)를 축소하지 않는다.
구조 검토는 플레이/청취/저장 검증이 아니다. 실제 이동·스타터·조우·포획·회복·상점 거래·배지·저장/Continue와 정본 저장 재로드는 별도로 확인하며 미검증 범위를 보고한다. 전투는 현재gen1 규칙이며 에메랄드의 모든 규칙을 구현했다고 말하지 않는다.
센터·병원을 더하라는 요청은 place_monster_center(간호사 한 호출: 맡김 선택→볼 줄→회복 음악·섬광→전원 회복→센터 기록, place_npc recoverAll 로 흉내 내지 않는다). 도로·체육관에 트레이너를 더하라는 요청은 place_trainer(시야선에 들면 「!」 후 배틀, 한 호출), 악·강철·페어리가 있는 18타입은 set_type_chart {preset:'gen3'|'gen6'}, 야생 레벨 범위·풀숲 칸에서만 나오는 조우는 set_encounter_table 의 levelMin/levelMax·conditions.terrainId('terrain_grass')로 한다.
울음·칼춤·연막 같은 능력 변화 기술은 upsert_skill 의 statStageEffects([{stat:'attack'|'defense'|'spAttack'|'spDefense'|'speed'|'accuracy'|'evasion', stages:-6~+6, chance?, target?:'self'}])로 한다 — 포켓몬식 단계(전투 한 번, 교체하면 초기화)이고 상태(state_attack_up)로 흉내 내지 않는다.
독·맹독·화상·수면·얼음·마비는 upsert_state 의 gen1MajorStatus('poison'|'toxic'|'burn'|'sleep'|'freeze'|'paralysis'), 혼란은 volatileStatus:'confusion'(removalCondition '전투 종료')로 정의하고, 거는 쪽은 upsert_skill stateEffects([{stateId, chance, operation:'add'}])로 한다 — 상태 이름만 「독」이라 붙이고 hpDamagePercentPerTurn 으로 흉내 내면 이중 피해다.
종마다 하나인 특성은 define_monster_species(또는 define_monster_families 의 각 종)의 ability {name(직접 지은 이름), kind:'immuneType'|'resistType'|'boostLowHp'|'immuneStatus'|'contactStatus'|'statMultiplier'|'endure', …}로 한다. 지닌 물건(열매·강화 도구·버티기·재생)은 upsert_item 의 heldEffect {kind:'healBelow'|'cureStatus'|'boostType'|'endureOnce'|'regen', …}로 한다 — 둘 다 type 은 system.typeChart.types 값이고, 틀린 종류·빠진 매개변수는 허용 값과 함께 거절된다.
날씨 기술(쾌청·비·모래바람·싸라기눈)은 upsert_skill 의 weather {kind:'sun'|'rain'|'sandstorm'|'hail', turns?:3~8}에 scope:'self'·effect {kind:'support'}·elementId 를 맞춰 정한다(맵·트룹의 날씨 설정이 아니다 — upsert_life_system 은 일상 날씨이고 전투 날씨가 아니다). 그물·퀵·타이머·리피트 볼 같은 조건부 포획볼은 upsert_item 의 captureProfile.condition {kind:'type'|'firstTurn'|'turns'|'repeat', multiplier, types?, step?}로 한다.
부활약은 upsert_item type:'medicine' + onlyEffectiveOnDeadActors:true + hpRecovery, PP 회복약은 ppRecovery {flat, percentMax}, 이상한 사탕은 type:'special' + careProfile {kind:'feed', friendshipDelta, levelUp:1}, 진화의 돌은 아이템을 만들고 종의 evolutions[].requires.itemId 로 가리키면 된다(별도 돌 필드 없음) — 모두 메뉴 「가방」에서 파티 몬스터를 골라 쓰고 가방 포켓(도구·볼·기술머신·지닌 도구·중요한 물건)은 자동 분류된다(필요하면 item.pocket).
길을 막는 비전머신(HM) 필드 기술은 place_field_obstacle(kind: tree|rock|water|waterfall|dark)로 하고, 길이 정말 닫히려면 도로 폭 전체를 막아야 한다 — 한 칸만 놓으면 우회로가 남으니 check_reachability 로 우회가 없는지 확인한다. 비전서는 giverX·giverY 를 주면 같은 호출이 상자까지 놓는다. 「배지 N개를 얻어야 쓸 수 있다」는 원작식 제한은 requiresBadge 로 한다(조사 때 「쓸까?」를 묻고, 배지가 없으면 안내만 한다). 기술머신을 배울 수 있는 종 제한은 define_monster_species 의 machineSkillIds 로 한다. 낚시는 configure_fishing 의 낚시터 catches 로 한다(fishId 는 database.fishSpecies 어종).
벌레퇴치는 upsert_item 의 repelSteps(걸음 수)+occasion:'field'+scope:'none' (repelBelowLead:true 면 선두보다 약한 야생만 막는다), 탈출 로프는 escapeTo:'entrance'(던전·동굴 mapRole dungeon 에서만, 마지막 입구로 나간다)로 만들고 도구점 shop·상자로 구한다. 도망 뒤 무적 걸음은 configure_monster_system 의 escapeGraceSteps(기본 4, 0=끔). 낚싯대는 configure_fishing 의 몬스터 어획(speciesId)+upsert_tool_action {action:'fish', itemId} 로 이어 물가를 바라보고 조사하면 낚는다 — 기본 캠페인에는 낚시꾼 NPC·낚시 구역·낚싯대가 이미 있다.
종 디자인 규칙(새 종·계통을 지을 때, 이름·설명·appearanceTags·그림 선택 모두): 종마다 **한 부위만 몸에 비해 과장한 시그니처**(꼬리 모양·침·갈기·귀·등껍질·뿔 등)를 정하고 설명 첫 문장에 적는다 — 「균형 잡힌 평범한 동물」은 종이 구별되지 않는다(외부 시험자 지적: 피카츄의 번개 꼬리처럼 어딘가 특출나야 한다). 1단계 종은 귀여운 비례(머리가 몸의 40~50%·큰 눈·짧고 통통한 몸), 진화할수록 시그니처가 커지거나 형태가 바뀌고 최종형은 위압감(이족·갈기·무기 같은 장식)을 준다. 검은 마스크 실루엣만 봐도 종이 구별되어야 하고, 한 종당 몸 색 3~4개 + 포인트 색 1개로 정한다. 눈은 64px 에서도 읽혀야 한다 — 앞모습 눈 둘(3/4 시점이면 가까운 눈이 더 큼), 눈동자 3×3 화소 이상(1~2단계는 더 크고 반짝이게) + 흰 하이라이트 필수(하이라이트 없는 어두운 구슬눈은 징그러워 안 된다), 밝은 얼굴 위에서 윤곽선과 떨어져 있고 털·잎·불꽃에 가려지지 않는다. 진화형도 눈을 가늘게 줄이지 않고 사나운 표정 대신 친근하고 용감한 얼굴로 둔다. 귀여움이 우선이다. 뒷모습에는 눈을 그리지 않는다. 원작 몬스터의 특징을 베끼지 않고, 그림은 이 설명에 맞는 외형을 고르거나 하네스(monster-collect-species)로 만든다.`;

export const MONSTER_FREE_CAMPAIGN_NOTE = `
[포켓몬 낱말 없는 몬스터 수집 요청]
요청에 포켓몬이라는 말이 없어도 몬스터를 모으고 체육관에 도전하는 게임이면 위 제작 경로가 맞다 — 자유 경로로 맵·칩셋을 따로 모으면 버들항·사막·숲이 섞인다. 몬스터 칩셋·gen1 룰은 build_monster_game 이 한 번에 깐다. 요청이 정한 풍경(화산 섬→volcano)·체육관 수·고유명은 도구 인자로 넘긴다.
도감 종 수를 요청이 정하면(예: 100종) 캠페인 기본 60종 뒤 부족분을 define_monster_families 로 계통 단위 한 번에 채운다(종마다 define_monster_species 를 부르지 않는다). 채운 종이 실제로 만나지도록 야생 조우·지급에 연결하고, 이름을 바꾸라는 요청은 rename_monster_species(적·무리·대사·도감 설명까지 함께 바뀐다)로 한다.
포획 없는 대회·대전 요청이면 이 경로가 아니라 build_monster_tournament 이다.`;

export const MONSTER_EXPEDITION_INITIAL_TOOLS = ['get_project_summary', 'read_game_systems', 'review_game_systems', 'build_monster_expedition', 'configure_monster_system', 'define_monster_families', 'rename_monster_species', 'get_database_records', 'get_opening', 'review_opening', 'show_opening_image', 'find_tools'] as const;

export const MONSTER_EXPEDITION_PROMPT = `[체육관 없는 도감 탐험형 몬스터 게임 제작]
타이틀 화면·오프닝은 생성기가 이미 만들어 두었다 — 사용자가 따로 요청하지 않았으면 generate_title_art·plan_opening·script_cutscene·시작 맵 컷신 이벤트를 새로 만들지 않는다(review_opening 으로 확인만).
요청이 체육관·배지 없이 야생 탐험과 도감 채우기가 중심인 몬스터 수집 게임이다. 8체육관 캠페인(build_monster_game)이 아니다 — 체육관을 만들었다가 지우거나 캠페인을 줄여서 쓰지 않는다.
빈 프로젝트에는 build_monster_expedition 을 쓴다. rounds=사냥터 수(마지막 사냥터가 보스, 기본 4), startTheme=요청 풍경(화산→volcano 등), names=지역·시작 마을·박사·라이벌 이름, title=제목. 사냥터마다 야생+조련사 둘, 라이벌은 연구소와 마지막 사냥터 앞에서 두 번, 마지막 사냥터에 보스, 엔딩까지 한 번에 만들어진다. 포획·도감은 켜져 있다.
도감 종 수를 요청이 정하면(예: 100종) 기본 60종 뒤 부족분을 define_monster_families 로 계통 단위 한 번에 채운다 — 종마다 define_monster_species 를 부르지 않는다. 계통 3~15개를 한 호출에 넣고 autoGraphics:true, spawn.mapIds 에 사냥터 맵 id(build 결과 data.groundMapIds)를 넘기면 새 종이 사냥터 야생에 실제로 나온다. 실패한 계통은 data.failed 의 이유대로 고쳐 다시 호출한다. 이름을 바꾸라는 요청은 rename_monster_species.
review_monster_game 은 72맵·8체육관 캠페인 기준이라 이 게임에 맞지 않는다 — 쓰지 않는다. 마지막에 read_game_systems 와 review_game_systems, review_opening 을 실행한다. 구조 검토는 플레이/저장 검증이 아니다 — 실제 이동·첫 동료·포획·회복·사냥터 연결·보스·엔딩·저장/Continue 와 정본 저장 재로드는 별도로 확인하고 미검증 범위를 보고한다.`;

export const MONSTER_TOURNAMENT_INITIAL_TOOLS = ['get_project_summary', 'read_game_systems', 'review_game_systems', 'build_monster_tournament', 'configure_monster_system', 'define_monster_families', 'rename_monster_species', 'get_database_records', 'get_opening', 'review_opening', 'show_opening_image', 'find_tools'] as const;

export const MONSTER_TOURNAMENT_PROMPT = `[포획 없는 대회형 몬스터 게임 제작]
타이틀 화면·오프닝은 생성기가 이미 만들어 두었다 — 사용자가 따로 요청하지 않았으면 generate_title_art·plan_opening·script_cutscene·시작 맵 컷신 이벤트를 새로 만들지 않는다(review_opening 으로 확인만).
요청이 몬스터를 데리고 싸우되 포획이 없는 트레이너 대전·대회형(토너먼트) 게임이다. 체육관·배지 캠페인(build_monster_game)이 아니다 — 8체육관·60종 캠페인을 만들거나 축소해서 쓰지 않는다.
빈 프로젝트에는 build_monster_tournament 를 쓴다. rounds=본선 회전 수(결승 포함, 요청에 숫자가 있으면 그대로), startTheme=요청 풍경(화산·용암→volcano, 사막→desert, 눈→snow, 바다→coast), names=요청에 있는 대회·마을·접수 담당·라이벌·결승 상대 이름, title=게임 제목. 이 도구가 monsterCollection=false(포획 안 함) + 몬스터 파티 전투를 선언하고, 몬스터 칩셋·gen1 룰·접수 → 연습장 → 본선 → 결승 → 우승 엔딩을 실제 맵·이벤트로 만든다.
포획 구슬·포획 안내·야생 포획 이벤트를 따로 넣지 않는다. 이미 있는 프로젝트에 대전 모드만 얹을 때는 configure_monster_system(enabled:true, capture:false) 를 쓴다 — capture:false 없이 enabled:true 만 부르면 포획 게임이 된다.
review_monster_game 은 72맵·8체육관 캠페인 기준이라 이 게임에 맞지 않는다 — 쓰지 않는다. 마지막에 read_game_systems 와 review_game_systems, review_opening 을 실제로 실행하고 결과의 문제는 도구로 해결한다. 도감을 더 채우려면 define_monster_families, 이름을 바꾸려면 rename_monster_species.
구조 검토는 플레이/저장 검증이 아니다. 실제 이동·첫 동료·연습·회전별 전투·회복·우승 엔딩·저장/Continue 와 정본 저장 재로드는 별도로 확인하고 미검증 범위를 보고한다.`;

export const MONSTER_FREE_KIT_NOTE = `[몬스터 수집 의도 — 몬스터 키트]
이 프로젝트의 몬스터 수집 작업은 몬스터 칩셋 계열(oprn-monster·monster_overworld 등 몬스터 키트)을 기본으로 이어 간다. 사용자가 다른 화풍·시트를 직접 요청했으면 그대로 새 맵(create_map)을 만들어도 된다. 종을 정의하면 define_monster_species(한 종) 대신 계통이 여럿이면 define_monster_families 를 쓴다. 포획 없는 대전 중심이면 configure_monster_system(enabled:true, capture:false).`;

/**
 * 이 사용자 요청 턴이 몬스터 수집(포켓몬식) 요청인가 — 구조화 선언·정본 헤더·명시적 도구 이름만 판정한다.
 */
export function isMonsterRequestTurn(rawTask: string): boolean {
  return hasMonsterCollectIntent(rawTask) || classifyMonsterGameRequest(rawTask, true) !== null;
}
