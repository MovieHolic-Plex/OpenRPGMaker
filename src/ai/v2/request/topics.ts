// 작은 일의 주제 — 작은 요청(고치기·질문·이어 하기)에 게임 카드의 어느 줄을, 어느 도구를 처음부터 실을지 정하는 낱말.
// 게임 하나를 짓는 요청은 이 표를 쓰지 않는다(카드·도구를 통째로 싣는다). 못 맞춘 주제의 도구도 load_tools·이름 호출로 닿는다.
import { SHAKE_WORDS, FLASH_WORDS, WEATHER_WORDS } from "./asks";
import type { AudioAsk } from "./audio";
import { STATE_WORDS, type CombatAsk } from "./combat";
import { kw, kwEnd } from "./text";
import { LINK_MAPS_WORDS } from "./scope";
import { ENDING_WORK_WORDS, QUEST_WORDS, SCRIPT_TIER, SHOP_NOUN, SHOP_WORDS, V2_DRESS_TOOLS, type ToolGroups } from "./toolGroups";
import { withoutClosedLifeToolNames } from "@/editor/tools/lifeSimClosure";

/** 게임 카드 줄의 주제. */
export const GAME_TOPICS = [
  "script", "items", "equipment", "affection", "time", "rename", "gates", "status", "weather", "staging", "examine", "maps", "battle", "boss", "flashback", "feelings", "ending", "snow", "forest", "search", "fieldEnemy", "replace", "opening", "readable", "vanish", "patrol", "door", "removeMap", "chest", "hero", "scene", "enemy", "save", "light", "start", "gameOver", "quest", "copy", "trap", "lockDoor", "storage", "farm", "fishing", "deadline", "readingAids", "actionCombat", "monsters", "starter", "trainer", "codeLock", "gauge", "hidePush", "chase", "lifePetals", "craft", "sellPrice", "present", "timeLimit",
] as const;
export type GameTopic = typeof GAME_TOPICS[number];

const TOPIC_WORDS: readonly (readonly [GameTopic, RegExp])[] = [
  ["script", SCRIPT_TIER.words],
  ["items", new RegExp(`${SHOP_WORDS.source}|아이템|회복약|포션|회복량|가격`, "iu")],
  ["equipment", new RegExp(String.raw`장비|무기|방어구|갑옷|방패|${kw("검")}|${kw("칼")}|${kw("활")}|공격력|방어력|피해량|데미지|치명타|equipment|weapon|armou?r`, "iu")],
  ["affection", /호감|신뢰|평판|친밀|우호도|선물[을할하]|고백|affection|trust|reputation|\bgifts?\b|\bconfess/iu],
  ["time", new RegExp(String.raw`${kw("낮")}|${kw("밤")}|아침|저녁|새벽|시간대|타이머|제한\s*시간|초\s*안에|분\s*안에|time of day|timer`, "iu")],
  ["rename", /이름|호칭|rename/iu],
  ["gates", /암호|비밀번호|통행료|자물쇠|열쇠|잠긴|잠겨|문지기|보여\s*주|건네|내밀|password|toll|lock/iu],
  ["status", new RegExp(`${STATE_WORDS.source}|상태|화상|기절|내성|속성`, "iu")],
  ["weather", WEATHER_WORDS],
  ["staging", new RegExp(`${SHAKE_WORDS.source}|${FLASH_WORDS.source}`, "iu")],
  // 줍는 물건도 같은 도구(place_chest look:"item")다. 조사보다 앞에 둔다 — 줍기 요청은 «조사하면» 도 말하는데, 처음 싣는 도구 수 상한에서 딱 그 일의 도구가 먼저 들어야 한다.
  ["chest", /상자|보물|떨어져 있|떨어뜨|주[워울운]|줍[게는기다]|chest|treasure|pick(?:s|ed)?\s?up|lying on/iu],
  ["examine", /조사|살펴|비석|묘비|이동석|분수|약초|광맥|표지판|팻말|덤불|우물|망원경|examine/iu],
  ["maps", new RegExp(`새\\s*맵|입구|출구|들어가면|나가면|문을|문으로|가게\\s*이어|transfer|${LINK_MAPS_WORDS.source}`, "iu")],
  ["flashback", /회상|과거\s*장면|옛날\s*장면|플래시백|flashback/iu],
  ["feelings", /표정|웃으|걱정|화난|놀란|감정|느낌표|따라오|따라와|동료가\s*되|합류/iu],
  ["ending", ENDING_WORK_WORDS],
  ["snow", /설원|눈길|눈보라|눈 덮인|고갯길|서리|얼음 틈|빙판|북방|snow|blizzard|frozen/iu],
  ["forest", new RegExp(String.raw`${kwEnd("숲", "속|길")}|들판|필드|초원|forest|woods?\b|field|meadow`, "iu")],
  ["search", /뒤지|뒤져|뒤질|수납|항아리|서랍|옷장|들키|들켜|몰래|search/iu],
  ["fieldEnemy", /보이는\s*적|돌아다니는\s*(?:적|몬스터)|쫓아\s*오|시야|field enemy/iu],
  ["replace", /전부|모두|일괄|모든|every|all the/iu],
  ["opening", /오프닝|시작할 때|게임 시작|타이틀|제목|영화처럼|opening|title/iu],
  ["readable", /책장|일지|편지|쪽지|읽으면|읽을|journal|letter|book/iu],
  ["vanish", /연기|사라지|vanish/iu],
  ["patrol", /순찰|돌아다|뛰어다|걸어 다|patrol/iu],
  ["door", /문을 열|문 열|성문|창고 문|뒷문|자동문|미닫이|셔터|문 효과|door/iu],
  ["removeMap", /맵[^.!?\n]{0,8}(?:지워|지우|삭제|없애)|안\s*쓰는\s*맵|중복\s*맵|remove.*map/iu],
  ["hero", /주인공|파티|동료|직업|레벨|능력치|hero|party/iu],
  ["scene", /장면|컷신|컷씬|연출|scene|cutscene/iu],
  // 아래는 게임 카드 줄이 없는 주제 — 작은 일에 그 일을 하는 도구를 처음부터 싣는 데만 쓴다.
  ["enemy", /쓰러뜨리|처치하|물리치면|전리품|드롭|enemy|monster/iu],
  ["save", /세이브|저장|save\s?point/iu],
  ["light", /어둡|어두운|밝게|밝혀|캄캄|컴컴|조명|\b(?:dark|dim|bright)/iu],
  ["start", /시작\s*(?:위치|지점|자리|장소|맵)|시작하게|시작할\s*때|start(?:ing)?\s+(?:position|point|map|items?|gold)/iu],
  ["gameOver", /게임\s*오버|game\s*over/iu],
  ["quest", QUEST_WORDS],
  ["copy", /똑같은|복사|복제|\b(?:copy|duplicate)/iu],
  // JRPG 가 아닌 게임의 장치(2026-11-11 작은 일 셋째 묶음) — 그 장치를 짓는 도구 하나를 처음부터 싣는 데만 쓴다. 장치 낱말만 좁게 든다(장르 이름은 들지 않는다).
  ["trap", /함정|밟으면[^.!?\n]{0,12}(?:죽|게임\s*오버)|즉사|\btraps?\b/iu],
  ["lockDoor", /잠가|잠그|잠긴\s*문|문[^.!?\n]{0,12}(?:잠[가그기겨긴]|못\s*(?:지나|들어|나가))|(?:있어야|없으면)[^.!?\n]{0,16}(?:문|지나|들어갈|나갈)|lock(?:ed)?\s+(?:the\s+)?door/iu],
  ["storage", /보관|맡겨|맡길|넣어\s*두|넣었다|꺼낼|꺼내\s*쓸|\bstorage\b/iu],
  ["farm", new RegExp(String.raw`${kw("밭")}|텃밭|농장|작물|씨앗|수확|경작|괭이|\b(?:farm|crop|seeds?|harvest)\b`, "iu")],
  ["fishing", /낚시|낚을|낚이|낚게|물고기|\bfish(?:ing)?\b/iu],
  ["deadline", /(?:\d+\s*일|사흘|나흘|닷새|엿새|이레|일주일|한\s*달)[^.!?\n]{0,24}(?:끝나|끝내|엔딩|결말)|(?<![가-힣])(?:기한|마감)|\bdeadline\b/iu],
  ["readingAids", /백로그|대사\s*기록|지난\s*대사|대화\s*기록|오토\s*(?:모드|진행)|자동\s*넘김|스킵|\b(?:backlog|auto-?advance|skip)\b/iu],
  ["actionCombat", /액션\s*전투|실시간\s*(?:전투|액션)|덤벼드|덤비|\b(?:action combat|real-?time)\b/iu],
  ["monsters", /포획|몬스터[^.!?\n]{0,10}(?:잡|모으|모아|수집)|\bcapture\b/iu],
  ["starter", /스타팅|첫\s*몬스터|몬스터[^.!?\n]{0,12}(?:중에|가운데)[^.!?\n]{0,10}(?:골라|고르|택)|\bstarter\b/iu],
  ["trainer", /트레이너|눈이\s*마주치|\btrainers?\b/iu],
  ["codeLock", /암호|비밀번호|번호\s*자물쇠|다이얼|\b(?:password|passcode|code\s*lock|combination)\b/iu],
  ["gauge", /게이지|배고픔|허기|갈증|체온|산소|수치|\b(?:gauge|hunger|thirst)\b/iu],
  ["hidePush", new RegExp(String.raw`숨을|숨는|숨어|숨게|은신|${kw("밀")}\s*수|밀어서|밀면|밀\s*수\s*있|\b(?:hid(?:e|ing)|push(?:able)?)\b`, "iu")],
  ["chase", /추격|쫓아|쫓기|닿으면[^.!?\n]{0,10}게임\s*오버|잡히면|\bchas(?:e|es|ing)\b/iu],
  ["lifePetals", /꽃잎|목숨|라이프|\blives\b|life (?:petal|flower)/iu],
  ["craft", /제작대|작업대|제작법|조합법|\d+\s*(?:개|장|병)로[^.!?\n]{0,20}만들|재료로[^.!?\n]{0,14}만들|\b(?:craft(?:ing)?|recipe)\b/iu],
  ["sellPrice", /판매가|팔\s*때|팔면|되팔|파는\s*값|\bsell(?:ing)? price/iu],
  ["present", /내밀|들이밀|제시|증거|보여\s*주면|\b(?:present|show)(?:s|ing)?\s+(?:an?\s+|the\s+)?(?:item|evidence)/iu],
  ["timeLimit", /제한\s*시간|\d+\s*(?:초|분)\s*(?:안에|내에|제한)|카운트다운|\b(?:time limit|countdown)\b/iu],
];

/** 장치 하나를 짓는 도구가 따로 있는 주제 — 이 주제의 요청은 장소 낱말이 «어디에» 로만 나오면 장소 짓기가 아니다(intent.ts). */
export const DEVICE_TOPICS: ReadonlySet<GameTopic> = new Set(["trap", "lockDoor", "storage", "farm", "fishing", "deadline", "readingAids", "actionCombat", "monsters", "starter", "trainer", "codeLock", "gauge", "hidePush", "chase", "lifePetals", "craft", "sellPrice", "affection", "present", "timeLimit"]);

/** 데이터베이스 기록 종류 → 그 기록을 고치는 주제. */
const RECORD_TOPICS: readonly (readonly ["items" | "equipment" | "enemies", GameTopic])[] = [["items", "items"], ["equipment", "equipment"], ["enemies", "enemy"]];
/**
 * 요청 글이 이름으로 부른 기록의 주제 — 「철 검의 공격력을 12로」의 철 검(장비), 「얼음의 파수꾼의 HP를 두 배로」의 얼음의 파수꾼(적), 「해독초는 팔지 않게」의 해독초(아이템).
 * 낱말로는 무슨 기록인지 알 수 없는 글도 프로젝트의 기록 이름으로는 안다(띄어쓰기 무시, 두 글자 이상).
 */
export function recordTopicsNamed(own: string, database: Partial<Record<"items" | "equipment" | "enemies", readonly { readonly name?: string }[]>> | undefined): readonly GameTopic[] {
  if (!database) return [];
  const flat = own.replace(/\s+/gu, "");
  return RECORD_TOPICS.filter(([kind]) => (database[kind] ?? []).some((record) => { const name = (record.name ?? "").replace(/\s+/gu, ""); return name.length >= 2 && flat.includes(name); })).map(([, topic]) => topic);
}

/** 한 요청의 주제 — 이름·대사를 가린 글과 이미 정한 전투 판정을 받는다. */
export function gameTopics(topic: string, combat: CombatAsk): readonly GameTopic[] {
  const hit = new Set<GameTopic>(TOPIC_WORDS.filter(([, words]) => words.test(topic)).map(([key]) => key));
  if (combat.mentioned || combat.encounters || combat.foes) hit.add("battle");
  if (combat.boss) hit.add("boss");
  if (combat.foes) hit.add("fieldEnemy");
  return [...hit];
}

const PERSON = String.raw`npc|주민|주인|상인|점원|경비|병사|촌장|손님|사람|아이|노인|동료|행인|학생|선생|직원|한\s*명|두\s*명|세\s*명|몇\s*명`;
const ADD = String.raw`세워|세우|추가|배치|두어|둬\s*줘|놓아|넣어|만들|등장|서\s*있게`;
const ADD_PERSON = new RegExp(`(?:${PERSON})[^.!?\\n]{0,14}(?:${ADD})`, "iu");
const SELLS = new RegExp(String.raw`상점|잡화점|${SHOP_NOUN}|팔게|팔기|팔지|파는|팔아|판매|구입|살\s*수|사게|\b(?:shop|sell|sells|selling)\b`, "iu");
const MOVE_OR_REMOVE = /옮겨|옮기|이동시|치워|지워|지우|삭제|없애|빼\s*줘/u;
/** 조건·대사·사건을 짜 달라는 낱말 — 이벤트 카드와 이벤트 쓰기 도구가 필요하다. */
const LOGIC = /하면|으면|[가-힣]면\s|되게|하게|받게|주게|열리|조건|스위치|변수|퀘스트|의뢰|이벤트|대사|대화|말\s*걸|말을\s*걸|선택지|전투|싸우|잠긴|퍼즐|컷신|장면|회상|엔딩|script|event|dialogue|quest/iu;

export interface JobFacets {
  /** 사람을 새로 세워 달라고 한다(사람 카드가 필요하다). */ readonly people: boolean;
  /** 조건·대사·사건을 짜 달라고 한다(이벤트 카드·이벤트 쓰기 도구가 필요하다). */ readonly logic: boolean;
  /** 있는 것을 옮기거나 지우기만 한다(카드가 필요 없다). */ readonly moveOnly: boolean;
  /** 있는 것을 옮기거나 지우라고 한다(다른 일과 섞여도) — 옮기기·지우기 도구를 싣는다. */ readonly edits: boolean;
  /** 물건을 사고팔게 해 달라고 한다 — 진열 도구를 싣는다(「100골드를 얻게」「가격」만으로는 아니다). */ readonly sells: boolean;
}
export function jobFacets(topic: string): JobFacets {
  const people = ADD_PERSON.test(topic), logic = LOGIC.test(topic);
  const edits = MOVE_OR_REMOVE.test(topic);
  return { people, logic, edits, sells: SELLS.test(topic), moveOnly: edits && !people && !logic && !new RegExp(ADD, "u").test(topic) };
}

/**
 * 작은 일에 늘 처음부터 싣는 도구 — 보고(inspect·find_events·get_event), 고치고(patch_event_page·move_event), 세우고(add_event·add_people), 모르면 묻는다(ask_user).
 * 실측(2026-11-11 Terra 작은 일 30건): place_object·restore_event·remove_event·declare_story_flag 는 처음부터 실렸지만 한 번도 불리지 않았고,
 * run_scene_test·find_empty_ground·get_database_records 는 안 실려서 load_tools 로 불러 썼다 — 그래서 앞의 것은 필요할 때로, 뒤의 것은 그 일에 처음부터.
 * (이 실측은 옛 기본 모델 Terra 의 판이다. 출하 기본 Sonnet 5.5 high 로는 아직 다시 재지 않았다 — 목록을 바꿀 때 같은 30건을 그 모델로 다시 잔다. assistant-prompt-review F11)
 * ask_user 도 30건에서 불리지 않았지만 늘 싣는다 — 「크레딧에 내 이름도 넣어 줘」처럼 물어야 풀리는 일에서 글자 상한에 밀리면 안 된다.
 */
const SMALL_BASE: readonly string[] = ["inspect", "find_events", "get_event", "patch_event_page", "move_event", "add_event", "add_people", "read_specs", "ask_user"];
/** 있는 것을 옮기거나 지우는 일의 도구. */
const SMALL_EDIT: readonly string[] = ["move_object", "remove_event", "restore_event", "place_object"];
/** 사건을 짜는 일의 도구 — 쓰고(upsert_event) 돌려 본다(run_scene_test). 쪽 더하기는 자리가 남을 때. */
const SMALL_LOGIC: readonly string[] = ["upsert_event", "run_scene_test", "add_event_page"];
const SMALL_PEOPLE: readonly string[] = ["list_npc_graphics", "read_npc_layout"];
/**
 * 주제가 부르는 도구 — 첫째가 그 일을 하는 도구, 나머지는 받침(읽기·자리 찾기).
 * 줄의 차례가 싣는 차례다: 작은 놓기·맵 도구(수백~2천 자)가 먼저, 이름을 댄 기록을 고치는 도구(4천~8천 자)가 다음, 넓은 낱말로 맞는 무거운 도구가 마지막.
 * 글자 상한에서 큰 도구 하나가 작은 도구 여럿을 밀어내지 않게 한다(실측: 「새 아이템 … 가격은 30G」에서 author_script 가 upsert_item 을 밀어냈다).
 */
const SMALL_BY_TOPIC: Readonly<Partial<Record<GameTopic, readonly string[]>>> = {
  start: ["set_start_position", "set_session_start"],
  // 장치 하나를 짓는 작은 도구들 — 그 장치 낱말이 맞을 때만.
  trap: ["place_trap"],
  lockDoor: ["lock_door", "list_map_locations"],
  storage: ["place_storage_chest", "find_empty_ground"],
  // 밭·작물·낚시 도구는 생활 시스템이 닫혀 있는 동안 빠진다 — 주제 낱말은 그대로라 닫힘 안내 카드(lifeSimClosedCard)가 붙는다.
  farm: withoutClosedLifeToolNames(["create_farm_plot", "define_crop", "upsert_item", "find_empty_ground"]),
  fishing: withoutClosedLifeToolNames(["configure_fishing", "upsert_fish_species", "upsert_item"]),
  deadline: ["set_deadline_ending", "configure_time_system"],
  time: ["configure_time_system", "set_npc_schedule"],
  readingAids: ["set_dialogue_system"],
  actionCombat: ["set_action_combat", "make_action_enemy"],
  monsters: ["configure_monster_system"],
  starter: ["give_starter_monsters"],
  trainer: ["place_trainer"],
  codeLock: ["compile_puzzle"],
  hidePush: ["configure_object_behavior", "find_empty_ground"],
  lifePetals: ["set_life_flower"],
  craft: ["upsert_craft_recipe", "upsert_item"],
  sellPrice: ["set_sell_prices"],
  gauge: ["add_hud_gauge", "manage_flag_slot"],
  affection: ["set_npc_affection"],
  present: ["set_present_reactions"],
  timeLimit: ["set_time_limit"],
  copy: ["duplicate_event"],
  gameOver: ["set_game_over"],
  chest: ["place_chest", "find_empty_ground"],
  save: ["place_savepoint", "set_map_properties"],
  maps: ["create_transfer_pair", "list_map_locations"],
  weather: ["set_scene_mood"],
  light: ["set_scene_mood"],
  boss: ["place_battle_blocker"],
  fieldEnemy: ["place_field_enemy", "find_empty_ground"],
  examine: ["place_examine_hotspots", "list_spatial_designs", "stamp_object", "find_empty_ground"],
  scene: ["add_scene"],
  ending: ["list_endings", "define_ending"],
  battle: ["upsert_troop", "simulate_battle"],
  equipment: ["upsert_equipment"],
  enemy: ["upsert_enemy"],
  quest: ["create_quest"],
  items: ["upsert_item"],
  gates: ["upsert_item"],
  hero: ["upsert_actor"],
  opening: ["set_title_screen", "set_project_settings"],
  rename: ["set_map_properties", "replace_text_in_project", "upsert_actor"],
  chase: ["make_chase_scene"],
  script: ["author_script", "edit_script"],
};
const SMALL_TOPIC_ORDER = Object.keys(SMALL_BY_TOPIC) as GameTopic[];
/** 기록을 고치는 주제 — 기록 읽기(get_database_records, 작다)를 주제 도구보다 먼저 싣는다. */
const RECORD_WORK: ReadonlySet<GameTopic> = new Set(["items", "gates", "equipment", "enemy", "battle", "status", "hero", "farm", "fishing", "craft", "sellPrice", "actionCombat", "monsters", "starter", "trainer"]);
/** 작은 일의 처음 싣는 도구는 이 수를 넘기지 않는다 — load_tools 와 todo 두 자리를 더해 20개다. */
const SMALL_MAX = 18;

/**
 * 작은 일에 처음부터 실을 도구 이름(앞이 먼저) — 늘 싣는 것, 옮기기·지우기 도구, 사건 쓰기·돌려 보기, 소리 도구, 주제가 부른 것, 사람 도구 순. 넘치면 뒤를 자른다.
 * 여기 없는 도구는 필요할 때 싣는다(load_tools 설명에 이름이 뜨고, 이름으로 부르면 그 자리에서 실린다).
 */
export function smallJobTools(topics: readonly GameTopic[], facets: JobFacets, groups: ToolGroups, audio: AudioAsk, combat: CombatAsk): readonly string[] {
  // 무작위 조우를 말했으면 조우 표가, 가게를 말했으면 진열 도구가 먼저다.
  // 주제마다 첫 도구(그 일을 하는 도구)를 먼저 모으고 받침 도구는 그 뒤에 — 주제가 여럿이어도 상자의 place_chest 가 다른 주제의 받침 도구에 밀리지 않는다.
  // 장치 주제(DEVICE_TOPICS)의 도구는 사건 쓰기(upsert_event, 1.2만 자)보다 먼저다 — 그 장치를 한 호출로 짓는 도구가 글자 상한에서 밀리면 모델은 이벤트 명령으로 손 조립한다.
  // 돌아다니는 적(fieldEnemy)도 한 호출로 짓는 도구(place_field_enemy)가 있어 이 순서만 같이 탄다 — 장소 가르기(DEVICE_TOPICS)는 그대로.
  const oneCall = (key: GameTopic): boolean => DEVICE_TOPICS.has(key) || key === "fieldEnemy";
  const device = SMALL_TOPIC_ORDER.filter((key) => topics.includes(key) && oneCall(key)).flatMap((key) => SMALL_BY_TOPIC[key]!);
  const lists = SMALL_TOPIC_ORDER.filter((key) => topics.includes(key) && !oneCall(key)).map((key) => SMALL_BY_TOPIC[key]!);
  const byTopic = [...(combat.encounters ? ["set_encounter_table"] : []), ...(facets.sells ? ["set_shop_stock"] : []), ...lists.flatMap((list) => list.slice(0, 1)), ...lists.flatMap((list) => list.slice(1))];
  const dress = groups.dress ? [...V2_DRESS_TOOLS, "move_object"] : [];
  const terrain = groups.terrain ? ["list_spatial_designs", "stamp_object", "fill_region"] : [];
  const sound = [...(audio.music ? ["recommend_bgm", "store_find_music", "store_install", "set_game_audio"] : []), ...(audio.sound ? ["store_find_sound", "store_install", "set_game_audio"] : [])];
  const store = groups.store ? groups.extra.filter((name) => name.startsWith("store_")) : [];
  const logic = facets.logic ? SMALL_LOGIC : [];
  // 소리를 말한 요청은 소리 도구가 주제 도구보다 먼저다 — 「엔딩 크레딧 음악 넣고 …」에서 곡 찾기·걸기가 글자 상한에 밀리지 않게.
  const records = topics.some((key) => RECORD_WORK.has(key)) ? ["get_database_records"] : [];
  const want = [...SMALL_BASE, ...(facets.edits ? SMALL_EDIT : []), ...device, ...logic.slice(0, 2), ...sound, ...records, ...byTopic, ...dress, ...terrain, ...(facets.people ? SMALL_PEOPLE : []), ...logic.slice(2), ...store];
  return [...new Set(want)].slice(0, SMALL_MAX);
}
