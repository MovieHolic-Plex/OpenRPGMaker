// 조수 v2 시스템 지시문 — 역할·고리·규칙 한 쪽 + 요청 종류별 지식 카드 + 지금 프로젝트 요약. 전체 8k 토큰 안(카드 합 ≈ 6천 자).
// 2026-10-30: 모델이 읽는 글은 영어다(싼 모델 gpt-6.1-terra 가 영어 지시를 더 잘 따른다). 코드가 맞추는 한국어 낱말·사용자 글 예시만 한국어로 남긴다.
// 2026-11-23: 이 근거는 Terra 때 것이다. 조수 출하 기본이 Claude Sonnet 5.5 high 로 바뀐 뒤 언어 결정은 다시 재지 않았다(assistant-prompt-review F9·F11) —
// 바꿀 때는 작은 일 30가지 전/후(openwiki/harnesses/assistant-capability.md)로 잔다. 그전까지 영어를 유지한다.
// 바뀐 글은 scripts/qa/assistant-v2/dumpPrompt.mts 로 통째 본다.
import type { Project } from "@/project/types";
import { HAND_INTERIOR_TILESET_ID } from "@/editor/handInterior/builder";
import { JOSEON_CARD } from "../place/builders/joseon";
import { WIZARDING_CARD } from "../place/builders/wizarding";
import { STEAMPUNK_CARD } from "../place/builders/steampunk";
import { CYBERPUNK_CARD } from "../place/builders/cyberpunk";
import { PEOPLE_CARD, peopleCardFor } from "../place/people";
import { EVENT_CARD } from "../story/events";
import { MONSTER_TOWN_CARD } from "../place/builders/monsterTown";
import { SCENE_CARD } from "../story/scene";
import { DRESS_CARD, TERRAIN_CARD } from "./mapEditCards";
import { gameCard } from "./gameCard";
import { MAKE_GAME_CARD, makeGameOn } from "../story/makeGame";
import { BLUEPRINT_CARD, blueprintPin } from "../story/blueprint";
import type { TodoStore } from "../loop/todoStore";
import { isComposedWorld, worldCard } from "../place/world";
import { gameVariation, worldForRequest } from "../request/world";
import { variationCard } from "@/ai/variation/card";
import { MUSIC_TIER, SOUND_TIER, fallenCard, storeCard } from "../request/toolGroups";
import { resolveOpeningPolicy, type OpeningAuthoringPolicy } from "../request/openingPolicy";
import { leanPromptFor } from "../request/readers";
import { classifyRequest, type RequestIntent } from "../request/intent";
import { directV2Turn, fastApplyTurn } from "../turn/fastApply";
import { V2_CORE_PROMPT, V2_DIRECT_CORE_PROMPT, V2_FAST_REGION_CORE_PROMPT, WORLD_MAP_CONCEPT, WORLD_MAP_LINE } from "./core";
import { isWorldPaceMap } from "@/project/worldMapPace";
import { v2Cards, PlaceSpecKind, PLACE_SPEC_INDEX, interiorCatalogCard } from "./placeSpecs";
import { projectBrief } from "./projectBrief";
import { assetCatalogCardsFor } from "./assetCatalogs";
import { lifeSimClosedCard } from "@/editor/tools/lifeSimClosure";
import { storeAutoSearchActive } from "@/assetStore/storeAccess";

const STORE_AUTO_SEARCH_CARD =
  "[Asset store auto-search: ON] When the project lacks a fitting character, portrait, object kit or tileset for the user's request, proactively search the asset store with store_search{query, kind} (load via load_tools or declare kit 'store_assets') before settling for an ill-fitting stand-in, and install a matching pack with store_install{slug} when appropriate.";
const GENERATIVE_ART_CARD =
  "[Bespoke generative art: AVAILABLE] Image generation IS active in this run. Do NOT settle for generic bundled stills, map screenshots, or mismatched stand-ins for focal visuals — actively craft story-specific art in cohesive 16-bit/32-bit pixel-art style (pass referenceResourceId from your first generated CG to keep palette & craft unified; only switch medium when asked): "
  + "(1) Title, opening CGs, ending art, dramatic cutscene/flashback CGs, game-over art, and custom battle backdrops → generate_art{target:'title'|'opening'|'ending'|'cg'|'gameOver'|'battleBackdrop', prompt, name?, referenceResourceId?, mapId?, troopId?}. "
  + "(2) Map-matched pixelized side-view battle backdrops (320×180 locked to map palette) → generate_battle_backdrop{mapId, troopId?, target?, note?}. "
  + "(3) Key cast portraits (protagonist, companions, main boss, or user-described looks) → generate_character_appearance{name, description, slot:'bust', portraitStyle?:'pixel-hd'|'smooth', expressions?, actorIds?, replace:true}. "
  + "(4) For dedicated art/CG/backdrop edit turns, declare kit 'art_gen'. Keep 16px map tiles, walk chips, icons, audio, and battle enemy sprites on existing catalogs/dot tools (never generate those with image models).";
export interface V2PromptOptions {
  readonly model?: string | null;
  readonly canGenerateImages?: boolean;
}

/** 지시문이 처음부터 싣는 화풍 판 카드 — 지금 맵(없으면 시작 맵)의 칩셋이 그 화풍일 때. make_place 의 화풍 관문(tools/context.ts styleGate)이 같은 답을 쓴다. */
export function stylePromptCards(project: Project, currentMapId?: string): ReadonlySet<"joseon" | "wizarding" | "steampunk" | "cyberpunk" | "monster"> {
  const id = project.maps[currentMapId ?? project.startMapId]?.tilesetId;
  const monster = (project.tilesets?.[id ?? ""]?.family ?? "").startsWith("oprn-monster");
  return new Set(id === "joseon_baram" ? ["joseon"] : id === "wizarding_world" ? ["wizarding"] : id === "steampunk_city" ? ["steampunk"] : id === "cyberpunk_city" ? ["cyberpunk"] : monster ? ["monster"] : []);
}

/** 요청·프로젝트가 맞을 때만 싣는 카드. lean 이면(장소를 짓지 않는 요청·구성기 세계) 실내 칩셋 목록은 싣지 않는다 — read_specs 가 준다. */
export function conditionalCards(project: Project, currentMapId?: string, task = "", lean = false, key = "", options?: V2PromptOptions): string[] {
  const intent = classifyRequest(task, project);
  const openingPolicy = options ? resolveOpeningPolicy(options) : undefined;
  const { audio, tools } = intent;
  const tileset = project.tilesets[project.maps[currentMapId ?? project.startMapId]?.tilesetId ?? ""];
  // 카드는 프로젝트 상태로만 싣는다 — 요청 낱말로 싣지 않는다(2026-11-30 하네스 걷기). 필요한 카드는 모델이 read_specs 로 꺼낸다.
  const promptStyles = stylePromptCards(project, currentMapId);
  const monster = promptStyles.has("monster");
  const contract = project.gameDesignBrief?.implementation?.harnessId === "romance-scene";
  // 조선·마법 학교·스팀펑크·사이버펑크 판 목록은 지금 맵이 그 칩셋일 때만 싣는다 — 요청 낱말로 싣지 않는다. 모델이 그 화풍을 처음 고르면 make_place 가 카드를 돌려준다(styleGate).
  const joseon = promptStyles.has("joseon");
  const wizarding = promptStyles.has("wizarding");
  const steampunk = promptStyles.has("steampunk");
  const cyberpunk = promptStyles.has("cyberpunk");
  // 실내 칩셋 목록(약 1.6만 자)은 지금 맵이 손 도트 실내일 때만 싣는다. 그 밖에는 read_specs{names:["interior"]}·make_place 실내 관문이 준다.
  const interior = !lean && tileset?.id === HAND_INTERIOR_TILESET_ID;
  const soundCard = audio.sound ? [`[Sound-effect request — use these tools]\n${SOUND_TIER.card}`] : [];
  const byRequest = audio.only
    ? [`[${audio.musicOnly ? "Music" : "Sound-effect"}-only request — only find, install and assign sounds. Do not change maps, events or objects (mention existing problems in the report as notes only)]`, ...(audio.music ? [MUSIC_TIER.card] : []), ...(audio.sound ? [SOUND_TIER.card] : [])]
    : tools.game ? [gameCardFor(intent, openingPolicy), ...[fallenCard(tools, openingPolicy)].filter(Boolean), ...soundCard]
      : [...(audio.music ? [`[Music request — use these tools]\n${MUSIC_TIER.card}`] : []), ...soundCard];
  return [
    ...(interior ? [interiorCatalogCard(project, currentMapId, task, key)] : []), ...(monster ? [MONSTER_TOWN_CARD] : []), ...(joseon ? [JOSEON_CARD] : []), ...(wizarding ? [WIZARDING_CARD] : []), ...(steampunk ? [STEAMPUNK_CARD] : []), ...(cyberpunk ? [CYBERPUNK_CARD] : []),
    ...(contract ? [SCENE_CARD] : []), ...byRequest,
    ...assetCatalogCardsFor(project, intent, currentMapId),
    ...(tools.terrain && !audio.only ? [TERRAIN_CARD] : []), ...(tools.dress && !audio.only ? [DRESS_CARD] : []), ...(tools.store ? [storeCard(tools)] : []),
    ...(storeAutoSearchActive() && !audio.only ? [STORE_AUTO_SEARCH_CARD] : []),
    ...(openingPolicy?.canGenerateImages && !audio.only && intent.scope !== "question" ? [GENERATIVE_ART_CARD] : []),
    ...(makeGameOn() && intent.makeGame ? [MAKE_GAME_CARD] : []),
    // 농사·낚시를 말한 요청 — 생활 시스템이 닫혀 있으면 흉내 내지 않고 알린다(editor/tools/lifeSimClosure.ts).
    ...lifeSimClosedCard(intent.topics),
  ];
}
/** 게임 카드 — 게임 하나를 짓는 요청은 전부, 그 밖의 요청은 늘 싣는 줄과 요청이 말한 주제의 줄만. */
function gameCardFor(intent: RequestIntent, openingPolicy?: OpeningAuthoringPolicy): string {
  return intent.wholeGame ? gameCard(undefined, openingPolicy) : gameCard(intent.topics, openingPolicy);
}
/**
 * 작은 일(장소를 짓지 않는 요청)의 카드 — 그 일이 쓰는 것만. 사람을 세우면 사람 카드, 사건·대사를 짜면 이벤트 카드, 옮기기·지우기·소리·질문이면 없음.
 * 장소 카드는 색인 한 줄(PLACE_SPEC_INDEX)로 두고 read_specs 가 준다. 이어 하기가 게임 하나를 잇는 턴은 이벤트 카드를 늘 싣는다.
 */
/** 작은 일의 지시문이 이미 싣고 있는 카드 종류 — 동사가 «이 카드를 아직 안 줬다» 며 같은 카드를 한 번 더 돌려주지 않게(tools/context.ts specShown). */
export function smallJobCardKinds(project: Project, task: string): readonly PlaceSpecKind[] {
  const intent = classifyRequest(task, project);
  return intent.scope !== "audio" && intent.job.people ? ["people"] : [];
}
function smallJobCards(intent: RequestIntent, project: Project, currentMapId?: string): string[] {
  if (intent.scope === "audio") return [];
  const events = intent.wholeGame || (!intent.job.moveOnly && (intent.scope !== "question" || intent.job.logic));
  return [...(intent.job.people ? [peopleCardFor(project, currentMapId)] : []), ...(events ? [EVENT_CARD] : []), PLACE_SPEC_INDEX];
}

function worldCards(project: Project, currentMapId?: string, includePeopleCatalog = false): readonly string[] {
  return [includePeopleCatalog ? peopleCardFor(project, currentMapId) : PEOPLE_CARD, EVENT_CARD];
}

/**
 * 지식 카드 — 청사진 쓰는 법·세계·변주·요청 종류별 카드·조건 카드. 지시문(buildV2SystemPrompt)과 선언 뒤 카드(turn/declare.ts)가 같은 함수를 쓴다:
 * 지시문은 턴 시작(선언 전)에 한 번 지어지므로, 선언 뒤 이 목록에 새로 든 카드는 declare_turn 결과로 간다(하네스 걷기 3.5).
 */
export function knowledgeCards(project: Project, currentMapId?: string, task?: string, projectKey?: string, options?: V2PromptOptions): string[] {
  const intent = classifyRequest(task, project);
  const lean = leanPromptFor(project, task);
  const includePeopleCatalog = intent.wholeGame || intent.job.people || intent.topics.includes("hero");
  // 이 게임의 세계(게임마다 다른 칩셋 한 벌) — 청사진 카드 바로 뒤에 싣는다. 구성기 세계면 장소 설계 카드는 싣지 않는다.
  const world = worldForRequest(project, projectKey, task);
  const composed = isComposedWorld(world);
  const cards = lean ? smallJobCards(intent, project, currentMapId) : composed ? worldCards(project, currentMapId, includePeopleCatalog) : v2Cards(projectKey, task, project, currentMapId, includePeopleCatalog);
  // 청사진은 핵심 지시 바로 뒤에 박아 매 모델 차례가 대조하게 한다. 청사진 쓰는 법(카드)은 게임 하나를 짓는 턴과 장소를 짓는 턴에만 싣는다.
  const blueprintCard = intent.wholeGame || (!!project.gameBlueprint && !lean);
  // 이 게임의 변주 — 첫 게임 하나를 짓는 턴에만(청사진이 있으면 장소는 이미 정해졌다). 세계 카드 바로 뒤.
  const picked = intent.wholeGame ? gameVariation(project, projectKey, task).variation : undefined;
  const variation = picked ? variationCard(picked, { lang: "en" }) : undefined;
  return [...(blueprintCard ? [BLUEPRINT_CARD] : []), ...(world ? [worldCard(world)] : []), ...(variation ? [variation] : []), ...cards, ...conditionalCards(project, currentMapId, task, lean || composed, projectKey ?? "", options)];
}

/** 선언을 부르는 한 줄 — 지시문(선택 영역 직행 턴 밖)과 declare_turn 설명이 같은 뜻을 쓴다. */
export const DECLARE_TURN_LINE = "First call: declare_turn{scope, …} — say what this request is. The tools and knowledge cards for it load from that declaration (nothing is guessed from the request words); undeclared means scope edit with a small tool set.";

export function buildV2SystemPrompt(project: Project, currentMapId?: string, task?: string, todo?: TodoStore, projectKey?: string, options?: V2PromptOptions): string[] {
  // «계속» 을 선언해 앞 실행의 할 일을 이어 받았으면 그 목록을 싣는다 — init 하지 말고 이어서 진행한다.
  const carried = todo?.initialized && todo.items.length ? [`[Todo carried over from the previous run — do not todo init; continue from the open items]\n${todo.view(40, true)}`] : [];
  const fast = !todo?.initialized && fastApplyTurn(task, project);
  const core = fast
    ? V2_FAST_REGION_CORE_PROMPT
    : !todo?.initialized && directV2Turn(project, task)
      ? V2_DIRECT_CORE_PROMPT
      : V2_CORE_PROMPT;
  // 앞 실행이 남긴 열린 할 일 — «계속» 은 낱말로 알아보지 않는다. 이어 하는 요청이면 모델이 scope continue 를 선언하고, 그때 목록이 되살아난다.
  const offer = !fast && !todo?.initialized && hasOpenPriorTodo(project) ? ["[Unfinished list from the previous run] If this request carries on that work, declare scope continue — the open items come back (a blocked item stays blocked; reopen one the user asks about again with todo(op:\"start\", task:<id>))."] : [];
  // 월드맵 개념 전체는 월드맵이 있는 프로젝트에만 — 그 밖에는 한 줄(core.ts WORLD_MAP_LINE, read_specs world_map 으로 꺼낸다).
  const worldMap = Object.values(project.maps ?? {}).some(isWorldPaceMap) ? WORLD_MAP_CONCEPT : WORLD_MAP_LINE;
  return [core, ...(fast ? [] : [DECLARE_TURN_LINE]), worldMap, ...carried, ...offer, ...blueprintPin(project), "[Knowledge cards]", ...knowledgeCards(project, currentMapId, task, projectKey, options), projectBrief(project, currentMapId)];
}

/** 앞 실행이 열린(또는 막힌) 할 일을 남겼나 — 프로젝트 자료(assistantTodo)만 본다. */
function hasOpenPriorTodo(project: Project): boolean {
  const items = (project as { assistantTodo?: { items?: readonly { status?: string }[] } }).assistantTodo?.items;
  return Array.isArray(items) && items.some((i) => i?.status === "pending" || i?.status === "in_progress" || i?.status === "blocked");
}
