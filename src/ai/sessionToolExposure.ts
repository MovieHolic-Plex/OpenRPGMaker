// ai/sessionToolExposure.ts
//
// Shared by the Pi chat entry point and the legacy AssistantSession.
// The editor assistant keeps a small control plane in the first request and
// expands it with tools named by intent, the active plan, read contracts and
// discovery results. The complete catalog remains an explicit fallback for
// neutral/failed routing and for a discovery miss. This keeps capability
// reachability without paying for every editor schema on every turn.

import { regionPlaceRequest } from "./regionPlaceIntent";
import { adventureToolNames, type AdventureRequirements } from "./adventureCompletion";
import { capabilityEscalationSchemas } from "./capabilityEscalation";
import { mentionedToolSchemas, planRequiredToolSchemas, toolSchemasForNames } from "./planToolExposure";
import type { IntentDeclaration } from "./intentDeclaration";
import { toOpenAiTools, type OpenAiTool } from "@/editor/tools";
import type { WorkPlan } from "./workPlan";
import { DEFAULT_COMPACTION_SETTINGS, estimateContextTokens } from "./contextCompaction";

/** Read/control tools that must remain reachable before any search round. */
export const DISCOVERY_CONTROL_TOOL_NAMES: readonly string[] = [
  "find_tools",
  "list_authoring_presets",
  "read_authoring_preset",
  "read_project_wiki",
  "get_project_summary",
  "get_map_region",
  "find_events",
  "get_event",
  "find_layout_regions",
  "get_database_records",
  "list_resources",
  "focus_editor_view",
];

export interface SessionToolExposureInput {
  readonly requestText: string;
  readonly intent: IntentDeclaration | null;
  readonly discoveredToolNames?: readonly string[];
  readonly requiredReadTools?: readonly string[];
  readonly workPlan?: WorkPlan | null;
  readonly fullCatalogFallback?: boolean;
  /**
   * 이 요청을 받을 모델의 컨텍스트 창. 주면 전체 카탈로그가 창에 안 들어갈 때 폴백도 좁힌 목록(코어+발견 도구)을 쓴다.
   * 실측(2026-10-02): 전체 카탈로그 약 189,000 토큰 + 예비분 16,384 가 claude·glm(200,000)·미지 모델(128,000) 창을 넘어
   * 폴백 턴이 요청 조립에서 죽었다.
   */
  readonly contextWindow?: number;
  /**
   * 이 이름을 조수에게 보이지 않는다 — 몬스터 자산 역방향 잠금(genreLockMonsterAssets.ts)이 몬스터 프로젝트가 아닌 곳의 포켓몬식 도구를 가린다.
   * 전체 카탈로그 폴백·발견 결과·의도 선언·플랜 노출 어디서 왔든 마지막에 한 번 거른다.
   */
  readonly hideTool?: (toolName: string) => boolean;
}

/** 폴백으로 전체 카탈로그를 보내도 대화가 쓸 자리(약 13,000 토큰)가 남는가. */
const CONVERSATION_FLOOR_TOKENS = 13_000;
let fullCatalogTokenCache: { readonly count: number; readonly tokens: number } | undefined;
export function fullCatalogFitsWindow(full: readonly OpenAiTool[], contextWindow: number): boolean {
  if (fullCatalogTokenCache?.count !== full.length) {
    fullCatalogTokenCache = { count: full.length, tokens: estimateContextTokens([{ role: "system", content: JSON.stringify(full) }]) };
  }
  return fullCatalogTokenCache.tokens + DEFAULT_COMPACTION_SETTINGS.reserveTokens + CONVERSATION_FLOOR_TOKENS <= contextWindow;
}

function appendUnique(target: OpenAiTool[], seen: Set<string>, schemas: readonly OpenAiTool[]): void {
  for (const schema of schemas) {
    const name = schema.function.name;
    if (seen.has(name)) continue;
    seen.add(name);
    target.push(schema);
  }
}

function schemasForIntent(intent: IntentDeclaration | null): OpenAiTool[] {
  if (!intent) return [];
  const names = [
    ...intent.tools,
    ...(intent.adventure ? adventureToolNames(intent.adventure as AdventureRequirements) : []),
  ];
  // 마을 시공 도구를 고른 요청에는 버들항 조립 도구·검사 도구를 함께 보인다 — 선언이 고른 도구 8개 안에 검사 도구가 없으면
  // 모델이 존재를 모른다(2026-10-01). 옛 이름 author_village 를 선언해도 같은 묶음을 보인다(숲마을 시공기는 2026-10-07 삭제).
  if (names.includes("author_village") || names.includes("author_beodeul_town")) {
    names.push("author_beodeul_town", "check_city_form", "check_reachability");
  }
  // 던전 시공 도구를 고른 요청에는 시공 뒤 확인 도구를 함께 보인다(받침·도달은 도구가 스스로 검사하지만 이벤트 배치 뒤 확인이 필요하다).
  if (names.includes("author_dungeon") || names.includes("author_beodeul_dungeon")) names.push("author_dungeon", "link_world_entrance", "check_reachability", "show_map_region", "run_lint");
  // JRPG 한 장 시공기는 여러 맵을 한 번에 짓는다 — 지은 뒤 통행·그림을 확인할 도구를 함께 보인다.
  if (names.includes("author_jrpg_chapter")) names.push("author_jrpg_chapter", "check_reachability", "show_map_region", "run_lint");
  if (names.some(n => ["author_map_puzzle", "list_puzzle_presets", "compile_puzzle"].includes(n))) names.push("list_puzzle_presets", "author_map_puzzle", "compile_puzzle", "check_reachability", "show_map_region", "run_lint");
  // 퀘스트 저작 도구를 고른 요청에는 같은 묶음과 완료 검사 verify_quest 를 함께 보인다 — 프롬프트는 verify_quest 통과를
  // 완료 기준으로 삼으라고 하는데(promptPolicies), 선언이 create_quest 만 고르면 모델이 검사 도구를 모른다.
  if (names.some(n => ["create_quest", "define_quest", "verify_quest"].includes(n))) names.push("define_quest", "create_quest", "verify_quest", "find_quest_candidates", "register_quest_candidate");
  if (names.includes("stamp_object")) names.push("list_spatial_designs", "show_map_region");
  if (names.some(n => ["place_npc", "make_villager", "upsert_event", "list_npc_graphics"].includes(n))) names.push("place_npc", "list_npc_graphics");
  if (names.some(n => ["generate_character_appearance", "upsert_character_appearance", "generate_walk_chip"].includes(n))) {
    names.push("upsert_character_appearance", "generate_character_appearance", "upsert_actor", "list_resources", "list_assistant_skills", "read_assistant_skill");
  }
  const declared = intent.tools;
  if (declared.some(n => ["sculpt_relief", "design_terrain", "inspect_terrain", "lay_terrain_road", "audit_terrain", "repair_terrain", "polish_terrain"].includes(n))) {
    names.push("audit_terrain", "repair_terrain", "polish_terrain", "read_relief", "sculpt_relief", "check_relief", "design_terrain",
      "inspect_terrain", "place_terrain_house", "lay_terrain_road", "place_terrain_ramp", "resize_terrain_house_roof", "check_terrain_access", "show_map_region");
  }
  if (declared.some(n => ["read_world_terrain", "edit_world_terrain", "author_worldmap_structure", "stamp_worldmap_icon", "list_worldmap_icons"].includes(n))) {
    names.push("fill_region", "lay_path", "tile_erase", "list_tileset_references", "read_tileset_reference",
      "list_worldmap_icons", "stamp_worldmap_icon", "inspect_worldmap_icon",
      "list_worldmap_structures", "read_worldmap_structure_reference", "author_worldmap_structure", "inspect_worldmap_structure",
      "list_worldmap_themes", "read_world_terrain", "edit_world_terrain", "derive_world_variant", "link_world_entrance",
      "show_map_region", "check_reachability");
  }
  if (declared.includes("stage_map_reveal")) {
    names.push("stage_map_reveal", "list_spatial_designs", "find_events", "get_event", "show_map_region");
  }
  if (declared.some(n => ["set_encounter_table", "tune_field_enemies", "place_field_enemy"].includes(n))) {
    names.push("set_encounter_table", "tune_field_enemies", "place_field_enemy", "upsert_troop");
  }
  if (names.some(n => [
    "recommend_opening_engine", "compose_3d_opening", "compose_opening", "author_opening_stage",
    "make_opening_storybook", "set_opening", "edit_opening", "get_opening", "plan_opening",
    "create_opening_animatic_shot", "generate_opening_image",
  ].includes(n))) {
    names.push(
      "recommend_opening_engine", "compose_3d_opening", "compose_opening", "author_opening_stage",
      "make_opening_storybook", "get_opening", "edit_opening", "preview_opening_animatic",
      "review_opening", "list_opening_media",
    );
  }
  if (names.some(n => ["define_ending", "compose_ending", "list_endings", "set_deadline_ending"].includes(n))) {
    names.push("define_ending", "compose_ending", "list_endings");
  }
  return toolSchemasForNames(names) as OpenAiTool[];
}

/**
 * Build the registry portion of one AssistantSession request.
 *
 * `fullCatalogFallback` is deliberately explicit. A missing declaration or a
 * search miss must never make a real editor capability unreachable; callers can
 * flip it for the next round without changing execution/approval policy.
 */
export function buildSessionRegistryTools(input: SessionToolExposureInput): OpenAiTool[] {
  const tools = buildSessionRegistryToolsUnfiltered(input);
  return input.hideTool ? tools.filter((tool) => !input.hideTool!(tool.function.name)) : tools;
}

function buildSessionRegistryToolsUnfiltered(input: SessionToolExposureInput): OpenAiTool[] {
  if (input.fullCatalogFallback || input.intent === null || input.intent.source === "fallback") {
    const full = toOpenAiTools() as OpenAiTool[];
    // 창이 좁으면 전체를 밀어 넣지 않고 아래 좁힌 목록으로 간다 — 발견 도구가 나머지를 찾아 준다.
    if (input.contextWindow === undefined || fullCatalogFitsWindow(full, input.contextWindow)) return full;
  }

  const tools: OpenAiTool[] = [];
  const seen = new Set<string>();
  const core = toOpenAiTools(undefined, { domains: new Set(["core"]) });
  appendUnique(tools, seen, core);
  appendUnique(tools, seen, toolSchemasForNames(DISCOVERY_CONTROL_TOOL_NAMES) as OpenAiTool[]);
  appendUnique(tools, seen, schemasForIntent(input.intent));
  // 「여기 상점 만들어 줘」 — 외관·실내·문·주인을 한 번에 짓는 레시피(regionPlaceTools). 선언이 다른 도구를 골라도 보인다.
  if (regionPlaceRequest(input.requestText)) {
    appendUnique(tools, seen, toolSchemasForNames(["build_region_place", "set_shop_stock", "show_map_region", "check_reachability"]) as OpenAiTool[]);
  }
  appendUnique(tools, seen, mentionedToolSchemas(input.requestText) as OpenAiTool[]);
  appendUnique(tools, seen, input.discoveredToolNames
    ? toolSchemasForNames(input.discoveredToolNames) as OpenAiTool[]
    : []);
  appendUnique(tools, seen, input.requiredReadTools
    ? toolSchemasForNames(input.requiredReadTools) as OpenAiTool[]
    : []);
  appendUnique(tools, seen, input.workPlan
    ? planRequiredToolSchemas(input.workPlan) as OpenAiTool[]
    : []);

  // 선언 모델이 이미 도구를 골랐으면 낱말 일치 승격을 얹지 않는다. 승격은 요청 낱말과 설명 낱말의 겹침이라
  // 설명이 긴 도구가 늘 이긴다 — 실측(2026-10-07 조수 시험 12과제): 「아이템 가격만 바꿔」에 edit_world_terrain·author_village,
  // 「NPC 이동」에 make_villager(73k자)·upsert_event(69k자)가 붙어 과제마다 평균 6만 자, 최대 18만 자가 매 호출 실렸다.
  // 빠진 도구는 find_tools 와 이름 호출 구제로 여전히 잡힌다.
  if (input.intent?.source === "llm" && input.intent.tools.length > 0) return tools;
  const capability = capabilityEscalationSchemas(input.requestText, seen);
  appendUnique(tools, seen, capability as OpenAiTool[]);
  return tools;
}
