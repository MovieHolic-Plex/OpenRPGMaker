export type AiActivityPhase = "plan" | "execute" | "review";

export interface AiActivityNarrationInput {
  readonly toolName: string;
  readonly args?: Record<string, unknown>;
  readonly phase?: AiActivityPhase;
  readonly done?: boolean;
  readonly ok?: boolean;
  readonly summary?: string;
  readonly mapName?: string;
}

export interface AiActivityNarration {
  readonly action: string;
  readonly target: string;
  readonly line: string;
}

interface ActionForms {
  readonly running: string;
  readonly done: string;
  readonly failed: string;
}

const forms = (running: string, done: string, failed: string): ActionForms => ({ running, done, failed });

const ACTIONS = {
  work: forms("작업을 진행하는 중", "작업을 마쳤어요", "작업을 마치지 못했어요"),
  inspect: forms("정보를 살펴보는 중", "정보를 살펴봤어요", "정보를 살펴보지 못했어요"),
  inspectMap: forms("맵을 살펴보는 중", "맵을 살펴봤어요", "맵을 살펴보지 못했어요"),
  inspectTile: forms("타일을 살펴보는 중", "타일을 살펴봤어요", "타일을 살펴보지 못했어요"),
  inspectReference: forms("참고문서를 읽는 중", "참고문서를 읽었어요", "참고문서를 읽지 못했어요"),
  inspectEvent: forms("이벤트를 살펴보는 중", "이벤트를 살펴봤어요", "이벤트를 살펴보지 못했어요"),
  inspectVillage: forms("마을을 살펴보는 중", "마을을 살펴봤어요", "마을을 살펴보지 못했어요"),
  inspectQuality: forms("완성도를 점검하는 중", "완성도를 점검했어요", "완성도를 점검하지 못했어요"),
  inspectQuest: forms("퀘스트를 점검하는 중", "퀘스트를 점검했어요", "퀘스트를 점검하지 못했어요"),
  road: forms("길을 그리는 중", "길을 그렸어요", "길 그리기를 실패했어요"),
  paint: forms("타일을 칠하는 중", "타일을 칠했어요", "타일 칠하기를 실패했어요"),
  fill: forms("영역을 채우는 중", "영역을 채웠어요", "영역 채우기를 실패했어요"),
  erase: forms("영역을 지우는 중", "영역을 지웠어요", "영역 지우기를 실패했어요"),
  // 파괴 규모가 큰 툴은 「영역」「정리」「조정」 같은 부드러운 말로 숨기지 않는다.
  wipeMap: forms("맵 전체를 지우는 중", "맵 전체를 지웠어요", "맵 전체 지우기를 실패했어요"),
  resetProject: forms("프로젝트를 초기화하는 중", "프로젝트를 초기화했어요", "프로젝트 초기화를 실패했어요"),
  deleteResource: forms("리소스를 지우는 중", "리소스를 지웠어요", "리소스 지우기를 실패했어요"),
  scatter: forms("오브젝트를 흩어 놓는 중", "오브젝트를 흩어 놓았어요", "오브젝트 배치를 실패했어요"),
  structure: forms("구조물을 만드는 중", "구조물을 만들었어요", "구조물 만들기를 실패했어요"),
  house: forms("집을 만드는 중", "집을 만들었어요", "집 만들기를 실패했어요"),
  village: forms("마을을 만드는 중", "마을을 만들었어요", "마을 만들기를 실패했어요"),
  person: forms("사람을 만드는 중", "사람을 만들었어요", "사람 만들기를 실패했어요"),
  event: forms("이벤트를 만드는 중", "이벤트를 만들었어요", "이벤트 만들기를 실패했어요"),
  deleteEvent: forms("이벤트를 지우는 중", "이벤트를 지웠어요", "이벤트 지우기를 실패했어요"),
  database: forms("데이터를 정리하는 중", "데이터를 정리했어요", "데이터 정리를 실패했어요"),
  deleteDatabase: forms("데이터를 지우는 중", "데이터를 지웠어요", "데이터 지우기를 실패했어요"),
  createMap: forms("맵을 만드는 중", "맵을 만들었어요", "맵 만들기를 실패했어요"),
  resizeMap: forms("맵 크기를 바꾸는 중", "맵 크기를 바꿨어요", "맵 크기 바꾸기를 실패했어요"),
  deleteMap: forms("맵을 지우는 중", "맵을 지웠어요", "맵 지우기를 실패했어요"),
  editMap: forms("맵을 다듬는 중", "맵을 다듬었어요", "맵 다듬기를 실패했어요"),
  validate: forms("문제를 점검하는 중", "문제를 점검했어요", "문제를 점검하지 못했어요"),
  document: forms("문서를 작성하는 중", "문서를 작성했어요", "문서 작성을 실패했어요"),
  plan: forms("계획을 세우는 중", "계획을 세웠어요", "계획 세우기를 실패했어요"),
  configure: forms("설정을 조정하는 중", "설정을 조정했어요", "설정 조정을 실패했어요"),
  quest: forms("퀘스트를 만드는 중", "퀘스트를 만들었어요", "퀘스트 만들기를 실패했어요"),
  story: forms("이야기를 구성하는 중", "이야기를 구성했어요", "이야기 구성을 실패했어요"),
  battle: forms("전투를 구성하는 중", "전투를 구성했어요", "전투 구성을 실패했어요"),
  world: forms("월드를 구성하는 중", "월드를 구성했어요", "월드 구성을 실패했어요"),
  resource: forms("리소스를 정리하는 중", "리소스를 정리했어요", "리소스 정리를 실패했어요"),
  appearance: forms("외형 그림 후보를 요청하는 중", "외형 그림 후보를 요청했어요", "외형 그림 후보를 요청하지 못했어요"),
  // 이 묶음에 든 툴은 파일을 만들지 않는다 — 「내보냈어요」는 거짓 완료 보고였다(2026-09-17 실측).
  export: forms("내보내기 준비를 점검하는 중", "내보낼 준비를 점검했어요", "내보내기 점검을 마치지 못했어요"),
  play: forms("게임을 시험하는 중", "게임을 시험했어요", "게임 시험을 실패했어요"),
  history: forms("편집 내용을 되돌리는 중", "편집 내용을 되돌렸어요", "편집 내용 되돌리기를 실패했어요"),
  askMissingTiles: forms("없는 타일을 어떻게 할지 묻는 중", "없는 타일을 어떻게 할지 물었어요", "없는 타일을 묻지 못했어요"),
  objectGen: forms("없는 기물 그리기를 준비하는 중", "없는 기물 그리기 카드를 띄웠어요", "없는 기물 그리기를 준비하지 못했어요"),
  storeSearch: forms("스토어에서 찾는 중", "스토어에서 찾았어요", "스토어에서 찾지 못했어요"),
  storeInstall: forms("스토어 상품을 넣는 중", "스토어 상품을 넣었어요", "스토어 상품을 넣지 못했어요"),
  storePropose: forms("스토어 확인 카드를 준비하는 중", "스토어 확인 카드를 띄웠어요", "스토어 확인 카드를 띄우지 못했어요"),
  askTileset: forms("타일 느낌을 바꿔도 될지 묻는 중", "타일 느낌을 바꿔도 될지 물었어요", "타일 느낌 변경을 묻지 못했어요"),
  focusView: forms("화면을 옮기는 중", "화면을 옮겼어요", "화면을 옮기지 못했어요"),
  opening: forms("오프닝을 만드는 중", "오프닝을 만들었어요", "오프닝 만들기를 실패했어요"),
  removeOpening: forms("오프닝을 지우는 중", "오프닝을 지웠어요", "오프닝 지우기를 실패했어요"),
  titleArt: forms("타이틀 화면을 그리는 중", "타이틀 화면을 그렸어요", "타이틀 화면 그리기를 실패했어요"),
  itemIcon: forms("이름에 맞는 아이콘을 그리는 중", "이름에 맞는 아이콘을 그려 붙였어요", "아이콘 그리기를 실패했어요"),
  mapBackgroundImage: forms("맵 배경 그림을 만드는 중", "맵 배경 그림을 만들어 연결했어요", "맵 배경 그림 만들기를 실패했어요"),
  openingImage: forms("오프닝 그림을 만드는 중", "오프닝 그림을 만들었어요", "오프닝 그림 만들기를 실패했어요"),
} as const;

const READ_ONLY_MAP = new Set([
  "get_map_region", "get_project_summary", "show_map_region", "highlight_map_region",
  "find_layout_regions", "check_reachability", "analyze_map_tile_usage",
  "survey_layout_adoption", "read_region_reference",
]);
const READ_ONLY_TILE = new Set([
  "tile_query", "query_tiles", "get_tile_info", "find_similar_tiles", "find_unclassified_tiles",
  "list_unclassified_tiles", "render_group_sample", "show_tile_grid", "show_tiles",
  "suggest_group_from_range", "list_structure_kits",
]);
const READ_ONLY_EVENT = new Set([
  "find_events", "get_event", "find_switch_usage", "find_flag_usage", "explain_event", "read_event_run_log",
  "list_npc_graphics", "get_story_state", "list_puzzle_presets",
]);
const READ_ONLY_VILLAGE = new Set([
  "look_at_houses",
]);
const READ_ONLY_QUALITY = new Set([
  "evaluate_game_quality", "run_lint",
  "lint_world", "analyze_map_tile_usage",
  "run_game_qa", "control_test_play",
]);
const READ_ONLY_QUEST = new Set(["lint_quest", "verify_quest"]);

const FAMILY_BY_TOOL = new Map<string, ActionForms>();

function addFamily(action: ActionForms, names: string): void {
  for (const name of names.split(" ")) FAMILY_BY_TOOL.set(name, action);
}

addFamily(ACTIONS.road, "paint_road lay_path");
addFamily(ACTIONS.paint, "paint_tiles set_tile_grafts set_tile_metadata set_tile_rules set_group_overlay set_group_junction set_animation_strips");
addFamily(ACTIONS.fill, "fill_region arrange_rows mirror_region copy_map_region import_region_reference");
addFamily(ACTIONS.erase, "tile_erase clear_region");
addFamily(ACTIONS.wipeMap, "clear_map");
addFamily(ACTIONS.resetProject, "reset_project");
addFamily(ACTIONS.scatter, "scatter_object place_props");
addFamily(ACTIONS.structure, "stamp_object build_wall build_roof place_door place_window register_structure_kit");
addFamily(ACTIONS.house, "build_house preview_house make_gallery_room apply_spatial_build upsert_spatial_design edit_spatial_occurrence");
addFamily(ACTIONS.person, "place_npc make_villager author_npc_cast upsert_actor upsert_character_profile add_companion set_npc_schedule configure_companion_rules");
addFamily(ACTIONS.event, "upsert_event stage_map_reveal duplicate_event move_event create_transfer_pair create_time_gate lock_door tile_change_effect place_vehicle place_battle_blocker place_field_enemy tune_field_enemies place_trainer place_monster_center place_monster_pc place_field_obstacle place_trap place_chest place_storage_chest place_savepoint place_examine_hotspots compile_puzzle author_map_puzzle make_chase_scene configure_object_behavior script_cutscene script_cutscene_preset script_cutscene_impact script_cutscene_staged upsert_common_event upsert_troop_battle_page author_boss_phases");
addFamily(ACTIONS.deleteEvent, "remove_event delete_troop_battle_page");
addFamily(ACTIONS.database, "duplicate_database_record upsert_database_utility upsert_item upsert_enemy upsert_troop define_monster_species define_crop set_type_chart give_starter_monsters upsert_skill upsert_equipment upsert_equipment_slot upsert_class define_promotion upsert_state set_session_start set_title_screen upsert_battle_animation upsert_craft_recipe upsert_item_upgrade upsert_tool_action upsert_life_skill upsert_life_system upsert_fish_species upsert_farm_building_type upsert_home_decoration_type upsert_farm_animal_building define_ending set_shop_stock set_sell_prices");
addFamily(ACTIONS.deleteDatabase, "delete_database_record delete_craft_recipe delete_fish_species");
addFamily(ACTIONS.createMap, "create_map duplicate_map derive_map_variant generate_map expand_jrpg_campaign_volume author_jrpg_chapter");
addFamily(ACTIONS.resizeMap, "resize_map");
addFamily(ACTIONS.deleteMap, "remove_map");
addFamily(ACTIONS.editMap, "manage_map_tree set_map_properties shift_map move_region set_start_position set_tile_passability set_encounter_table author_wild_route build_sheer_terrain create_farm_plot make_hunting_ground remove_field_spawn configure_roguelike_room upsert_map_connection delete_map_connection link_maps adopt_layout_regions create_map_location delete_map_location update_map_location resolve_map_location");
addFamily(ACTIONS.validate, "lint_world lint_quest run_lint verify_quest evaluate_game_quality");
addFamily(ACTIONS.document, "present_doc upsert_village_document delete_village_document generate_walkthrough");
addFamily(ACTIONS.plan, "plan_world propose_tile_vocabulary");
addFamily(ACTIONS.quest, "create_quest create_quest_flags define_quest declare_story_flag define_ending");
addFamily(ACTIONS.story, "author_story_arc make_horror_loop set_life_flower script_cutscene script_cutscene_preset author_stage_performance");
addFamily(ACTIONS.battle, "set_action_combat make_action_enemy set_factions simulate_battle tune_enemy author_boss_phases add_battle_guest");
addFamily(ACTIONS.world, "build_world link_maps author_world_bridge author_world_mountain");
addFamily(ACTIONS.deleteResource, "delete_resource delete_resource_profile delete_autotile_group delete_tile_group");
addFamily(ACTIONS.resource, "upsert_resource upsert_resource_profile create_tileset set_tileset_properties upsert_autotile_group upsert_palette_preset upsert_tile_group set_audio_description");
addFamily(ACTIONS.appearance, "generate_character_appearance generate_walk_chip");
addFamily(ACTIONS.export, "export_game check_export_readiness");
addFamily(ACTIONS.play, "play_walkthrough run_scene_test run_action_combat_test");
addFamily(ACTIONS.history, "revert_last_edit");
addFamily(ACTIONS.focusView, "focus_editor_view");
addFamily(ACTIONS.askTileset, "ask_tileset_change");
addFamily(ACTIONS.askMissingTiles, "ask_missing_tiles");
addFamily(ACTIONS.objectGen, "generate_missing_object");
addFamily(ACTIONS.storeSearch, "store_search store_find_music store_find_sound store_my_items store_game_changes store_game_reviews");
addFamily(ACTIONS.storeInstall, "store_install");
addFamily(ACTIONS.storePropose, "store_publish store_set_visibility store_game_post store_review_reply");
addFamily(ACTIONS.opening, "set_opening edit_opening");
addFamily(ACTIONS.openingImage, "generate_opening_image");
addFamily(ACTIONS.mapBackgroundImage, "generate_map_background");
addFamily(ACTIONS.itemIcon, "generate_item_icon");
addFamily(ACTIONS.titleArt, "generate_title_art");
addFamily(ACTIONS.removeOpening, "remove_opening");

function readOnlyAction(toolName: string): ActionForms | undefined {
  if (["list_tileset_references", "read_tileset_reference", "read_spatial_reference", "read_region_reference"].includes(toolName)) return ACTIONS.inspectReference;
  if (READ_ONLY_MAP.has(toolName)) return ACTIONS.inspectMap;
  if (READ_ONLY_TILE.has(toolName)) return ACTIONS.inspectTile;
  if (READ_ONLY_EVENT.has(toolName)) return ACTIONS.inspectEvent;
  if (READ_ONLY_VILLAGE.has(toolName)) return ACTIONS.inspectVillage;
  if (READ_ONLY_QUALITY.has(toolName)) return ACTIONS.inspectQuality;
  if (READ_ONLY_QUEST.has(toolName)) return ACTIONS.inspectQuest;
  // `check_` 로 시작하므로 아래 일반 규칙이 먼저 삼킨다 — 내보내기 점검은 「정보를 살펴봤어요」가 아니다.
  if (toolName === "check_export_readiness" || toolName === "export_game") return ACTIONS.export;
  if (/^(?:get|read|list|show|query|analyze|find|suggest|preview|render|explain|check|evaluate)_/.test(toolName)) {
    return ACTIONS.inspect;
  }
  if (/^(?:lint)_/.test(toolName) || toolName === "tile_query" || toolName === "run_lint") {
    return ACTIONS.validate;
  }
  return undefined;
}

function fallbackAction(toolName: string): ActionForms {
  // author_beodeul_town 처럼 칩셋별 마을 시공기가 늘어난다 — 「author_」 일반 규칙(이야기)에 먼저 삼켜지지 않게 한다.
  if (/^author_[a-z0-9_]*(?:town|village|city)$/.test(toolName)) return ACTIONS.village;
  if (/^(?:create|duplicate|resize|remove|shift|manage)_map(?:_|$)/.test(toolName)) return ACTIONS.editMap;
  if (/^(?:upsert|define|duplicate)_/.test(toolName)) return ACTIONS.database;
  if (/^(?:delete|remove|prune)_/.test(toolName)) return ACTIONS.deleteDatabase;
  if (/^(?:plan|propose|revise)_/.test(toolName)) return ACTIONS.plan;
  if (/^(?:author|script|declare)_/.test(toolName)) return ACTIONS.story;
  if (/^(?:configure|set|manage|tune|rename|reset)_/.test(toolName)) return ACTIONS.configure;
  if (/^(?:build|make|materialize|furnish|stamp|place|arrange|compile)_/.test(toolName)) return ACTIONS.structure;
  if (/^(?:paint|fill|lay|scatter|plant|clear|mirror|copy)_/.test(toolName)) return ACTIONS.paint;
  if (/^(?:start|advance|run|give|add|register|link|move)_/.test(toolName)) return ACTIONS.work;
  if (/^(?:export)_/.test(toolName)) return ACTIONS.export;
  if (/^(?:play|simulate)_/.test(toolName)) return ACTIONS.play;
  if (/^(?:present|generate)_/.test(toolName)) return ACTIONS.document;
  return ACTIONS.work;
}

export type AiActivityFamilySource = "read-only" | "mapped" | "fallback" | "generic";

export function aiActivityFamilySource(toolName: string): AiActivityFamilySource {
  if (readOnlyAction(toolName)) return "read-only";
  if (FAMILY_BY_TOOL.has(toolName)) return "mapped";
  return fallbackAction(toolName) === ACTIONS.work ? "generic" : "fallback";
}

/** label: 그 도구의 사람 이름표(aiToolLabels). 일반 문구(«작업을 진행하는 중»)로 떨어질 도구는 이름표로 말한다 — 이 모듈은 import 가 없어야 해서 호출자가 넘긴다. */
function actionForms(toolName: string, label?: string): ActionForms {
  const action = readOnlyAction(toolName) ?? FAMILY_BY_TOOL.get(toolName) ?? fallbackAction(toolName);
  return action === ACTIONS.work && label && label !== toolName.replace(/_/gu, " ") ? labelActionForms(label) : action;
}

const HANGUL_BASE = 0xac00;
const JONG_RIEUL = 8;
const SINO_ACTION = /(?:수정|추가|설정|조정|확인|변경|생성|삭제|배치|정리|실행|검사|등록)$/u;

/**
 * 이름표(«사람 두기»·«세계 짓기»·«엔딩 장면 넣기»)의 «~기» 를 «~는 중» 으로 푼다. ㄹ 받침 줄기는 ㄹ을 떼다(만들기→만드는 중).
 * «작업을 진행하는 중» 대신 그 도구가 하는 일을 말한다(qa1124: 머리줄 35개가 일반 문구였다).
 */
export function labelRunningForm(label: string): string {
  const verb = /^(.*?)([가-힣])기$/u.exec(label);
  if (verb) {
    const code = verb[2]!.charCodeAt(0);
    const stem = (code - HANGUL_BASE) % 28 === JONG_RIEUL ? String.fromCharCode(code - JONG_RIEUL) : verb[2]!;
    return `${verb[1]}${stem}는 중`;
  }
  return SINO_ACTION.test(label) ? `${label}하는 중` : `${label} 작업 중`;
}

function labelActionForms(label: string): ActionForms {
  return forms(labelRunningForm(label), `${label} 끝`, `${label} 실패`);
}

export function aiActivityActionLabel(toolName: string, done = false, label?: string): string {
  const action = actionForms(toolName, label);
  return done ? action.done : action.running;
}

function finiteNumber(value: unknown): number | undefined {
  return typeof value === "number" && Number.isFinite(value) ? value : undefined;
}

function targetLabel(input: AiActivityNarrationInput): string {
  const args = input.args;
  const nestedRegion = args?.region;
  const region = nestedRegion && typeof nestedRegion === "object" && !Array.isArray(nestedRegion)
    ? nestedRegion as Record<string, unknown>
    : args;
  const x = finiteNumber(region?.x);
  const y = finiteNumber(region?.y);
  const width = finiteNumber(region?.width) ?? finiteNumber(region?.w);
  const height = finiteNumber(region?.height) ?? finiteNumber(region?.h);
  const coordinate = x === undefined || y === undefined ? "" : `(${x},${y})`;
  const size = coordinate && width !== undefined && height !== undefined ? `${width}×${height}` : "";
  const argsMapName = typeof args?.mapName === "string" ? args.mapName.trim() : "";
  return [input.mapName?.trim() || argsMapName, coordinate, size].filter((part): part is string => Boolean(part)).join(" ");
}

export function narrateAiActivity(input: AiActivityNarrationInput): AiActivityNarration {
  const actionSet = actionForms(input.toolName);
  const summary = input.summary?.trim();
  const action = input.done
    ? input.ok === false
      ? actionSet.failed
      : summary || actionSet.done
    : actionSet.running;
  const target = targetLabel(input);
  return {
    action,
    target,
    line: target ? `${action} — ${target}` : action,
  };
}
