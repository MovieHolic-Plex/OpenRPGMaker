// 작은 일의 주제 — 작은 요청(고치기·질문·이어 하기)에 게임 카드의 어느 줄을, 어느 도구를 처음부터 실을지 정하는 낱말.
// 게임 하나를 짓는 요청은 이 표를 쓰지 않는다(카드·도구를 통째로 싣는다). 못 맞춘 주제의 도구도 load_tools·이름 호출로 닿는다.
import type { AudioAsk } from "./audio";
import {  type CombatAsk } from "./combat";
import { declaredKitTools, V2_DRESS_TOOLS, V2_TERRAIN_TOOLS, type ToolGroups } from "./toolGroups";
import { withoutClosedLifeToolNames } from "@/editor/tools/lifeSimClosure";

/** 게임 카드 줄의 주제. */
export const GAME_TOPICS = [
  "script", "items", "equipment", "affection", "time", "rename", "gates", "status", "weather", "staging", "examine", "maps", "battle", "boss", "flashback", "feelings", "ending", "snow", "forest", "search", "fieldEnemy", "replace", "opening", "readable", "vanish", "patrol", "door", "removeMap", "chest", "hero", "scene", "enemy", "save", "light", "start", "gameOver", "quest", "copy", "trap", "lockDoor", "storage", "farm", "fishing", "deadline", "readingAids", "actionCombat", "fieldCommand", "tacticsBattle", "monsters", "starter", "trainer", "codeLock", "gauge", "hidePush", "chase", "lifePetals", "craft", "sellPrice", "present", "timeLimit",
] as const;
export type GameTopic = typeof GAME_TOPICS[number];


/** 장치 하나를 짓는 도구가 따로 있는 주제 — 이 주제의 요청은 장소 낱말이 «어디에» 로만 나오면 장소 짓기가 아니다(intent.ts). */
export const DEVICE_TOPICS: ReadonlySet<GameTopic> = new Set(["trap", "lockDoor", "storage", "farm", "fishing", "deadline", "readingAids", "actionCombat", "fieldCommand", "tacticsBattle", "monsters", "starter", "trainer", "codeLock", "gauge", "hidePush", "chase", "lifePetals", "craft", "sellPrice", "affection", "present", "timeLimit"]);


export interface JobFacets {
  /** 사람을 새로 세워 달라고 한다(사람 카드가 필요하다). */ readonly people: boolean;
  /** 조건·대사·사건을 짜 달라고 한다(이벤트 카드·이벤트 쓰기 도구가 필요하다). */ readonly logic: boolean;
  /** 있는 것을 옮기거나 지우기만 한다(카드가 필요 없다). */ readonly moveOnly: boolean;
  /** 있는 것을 옮기거나 지우라고 한다(다른 일과 섞여도) — 옮기기·지우기 도구를 싣는다. */ readonly edits: boolean;
  /** 물건을 사고팔게 해 달라고 한다 — 진열 도구를 싣는다(「100골드를 얻게」「가격」만으로는 아니다). */ readonly sells: boolean;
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
  actionCombat: ["set_action_combat", "make_action_enemy", "upsert_equipment", "upsert_skill"],
  fieldCommand: ["author_field_command_scene", "set_field_command_combat", "upsert_field_skill", "configure_field_boss", "list_field_skill_catalog"],
  tacticsBattle: ["author_tactics_battle", "upsert_troop", "find_empty_ground"],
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
  gameOver: ["set_game_over", "generate_art"],
  chest: ["place_chest", "find_empty_ground"],
  save: ["place_savepoint", "set_map_properties"],
  maps: ["create_transfer_pair", "list_map_locations", "set_map_properties", "resize_map", "create_map", "lock_door"],
  weather: ["set_scene_mood"],
  light: ["set_scene_mood", "set_lighting_volume"],
  boss: ["place_battle_blocker", "author_boss_phases", "simulate_battle", "generate_battle_backdrop"],
  fieldEnemy: ["place_field_enemy", "find_empty_ground"],
  examine: ["place_examine_hotspots", "list_spatial_designs", "stamp_object", "find_empty_ground"],
  scene: ["add_scene", "generate_art"],
  ending: ["list_endings", "define_ending", "generate_art"],
  battle: ["upsert_troop", "simulate_battle", "upsert_skill", "upsert_class", "generate_battle_backdrop"],
  equipment: ["upsert_equipment"],
  enemy: ["upsert_enemy"],
  quest: ["create_quest"],
  items: ["upsert_item"],
  gates: ["upsert_item"],
  hero: ["upsert_actor"],
  opening: [
    "recommend_opening_engine",
    "compose_3d_opening",
    "compose_opening",
    "author_opening_stage",
    "make_opening_storybook",
    "get_opening",
    "edit_opening",
    "preview_opening_animatic",
    "review_opening",
    "list_opening_media",
    "set_title_screen",
    "generate_art",
  ],
  rename: ["set_map_properties", "replace_text_in_project", "upsert_actor"],
  chase: ["make_chase_scene"],
  script: ["author_script", "edit_script"],
  status: ["upsert_state"],
  snow: ["author_snow_route"],
  forest: ["author_forest_route"],
  search: ["place_search_containers", "find_empty_ground"],
  replace: ["replace_text_in_project"],
  readable: ["place_examine_hotspots", "find_empty_ground"],
  patrol: ["configure_npc_patrol"],
  door: ["create_transfer_pair", "lock_door", "place_door", "set_map_door"],
  removeMap: ["remove_map"],
  staging: ["set_project_settings"],
  flashback: ["script_cutscene", "add_scene", "generate_art"],
  feelings: ["add_scene", "set_npc_affection"],
  vanish: ["patch_event_page", "declare_story_flag"],
};
const SMALL_TOPIC_ORDER = Object.keys(SMALL_BY_TOPIC) as GameTopic[];
/** 기록을 고치는 주제 — 기록 읽기(get_database_records, 작다)를 주제 도구보다 먼저 싣는다. */
const RECORD_WORK: ReadonlySet<GameTopic> = new Set(["items", "gates", "equipment", "enemy", "battle", "status", "hero", "farm", "fishing", "craft", "sellPrice", "actionCombat", "fieldCommand", "tacticsBattle", "monsters", "starter", "trainer"]);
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
  const oneCall = (key: GameTopic): boolean => DEVICE_TOPICS.has(key) || key === "fieldEnemy" || key === "opening";
  const device = SMALL_TOPIC_ORDER.filter((key) => topics.includes(key) && oneCall(key)).flatMap((key) => SMALL_BY_TOPIC[key]!);
  const lists = SMALL_TOPIC_ORDER.filter((key) => topics.includes(key) && !oneCall(key)).map((key) => SMALL_BY_TOPIC[key]!);
  const byTopic = [...(combat.encounters ? ["set_encounter_table"] : []), ...(facets.sells ? ["set_shop_stock"] : []), ...lists.flatMap((list) => list.slice(0, 1)), ...lists.flatMap((list) => list.slice(1))];
  const dress = groups.dress ? [...V2_DRESS_TOOLS, "move_object"] : [];
  const terrain = groups.terrain
    ? ["audit_terrain", "repair_terrain", "sculpt_relief", "place_terrain_ramp", "lay_terrain_road", "design_terrain", "read_relief", "check_relief", "polish_terrain", "fill_region", "tile_erase", "stamp_object", "list_spatial_designs", "lay_beodeul_grass", "harmonize_beodeul_daylight"]
    : [];
  const sound = [...(audio.music ? ["recommend_bgm", "store_find_music", "store_install", "set_game_audio"] : []), ...(audio.sound ? ["store_find_sound", "store_install", "set_game_audio"] : [])];
  // declare_turn 으로 명시 선언한 FALLEN_TIERS 킷 도구(battle_guest·dialogue_polish·jp_city·modern_city·horror·store_assets 등)도 edit 범위에서 바로 실리게 한다.
  const declaredKits = declaredKitTools(groups).filter((name) => !terrain.includes(name) && !dress.includes(name) && !(groups.terrain && V2_TERRAIN_TOOLS.includes(name)));
  const store = groups.store ? groups.extra.filter((name) => name.startsWith("store_")) : [];
  const logic = facets.logic ? SMALL_LOGIC : [];
  // 소리를 말한 요청은 소리 도구가 주제 도구보다 먼저다 — 「엔딩 크레딧 음악 넣고 …」에서 곡 찾기·걸기가 글자 상한에 밀리지 않게.
  const records = topics.some((key) => RECORD_WORK.has(key)) ? ["get_database_records"] : [];
  const openingLead = topics.includes("opening") ? ["inspect", "read_specs", "ask_user"] : SMALL_BASE;
  const trailingBase = topics.includes("opening") ? SMALL_BASE.filter((name) => !openingLead.includes(name)) : [];
  const want = [...openingLead, ...(facets.edits ? SMALL_EDIT : []), ...device, ...logic.slice(0, 2), ...sound, ...records, ...declaredKits, ...byTopic, ...trailingBase, ...dress, ...terrain, ...(facets.people ? SMALL_PEOPLE : []), ...logic.slice(2), ...store, "create_transfer_pair"];
  return [...new Set(want)].slice(0, SMALL_MAX);
}
