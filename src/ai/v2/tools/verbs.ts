// 조수 v2 동사 묶기 — 문맥(tools/context.ts)을 만들고 동사 공장(tools/verbs/*)을 불러 이 요청에 실을 도구 목록을 낸다.
// 동사마다: 명세 → 결정론 빌더 → 1배 그림 + 기계 검사 → 독립 비평가.
import { flattenWrapperTool } from "./flatWrapper";
import type { PiToolShape, PiToolExecResult } from "@/ai/piAgent/toolAdapter";
import { buildsWholeGame } from "../request/readers";
import { classifyRequest, readRequest } from "../request/intent";
import { blueprintProgressNote } from "../story/blueprint";
import type { PiAssistantV2Env } from "../shared/env";
import { createGameTools } from "../game";
import { wantsMusicTools, wantsStoreTools } from "../request/readers";
import { wantsPuzzle } from "../request/readers";
import { gameVariation } from "../request/world";
import { wantsTerrainTools } from "../request/readers";
import { audioOnly } from "../request/readers";
import { helpersOn } from "../shared/helpers";
import { isStoreCardRequest } from "@/editor/tools/storeTools";
import { makeGameOn } from "../story/makeGame";
import { wantsMakeGame } from "../request/readers";
import { createDungeonPartsVerb } from "../place/dungeonParts";
import { V2Session } from "../turn/session";
import { wantsEndingScene } from "../request/readers";
import { wantsBossEncounter } from "../request/readers";
import { text, recorded, PATH_LOW_LEVEL, BLUEPRINT_PROGRESS_VERBS } from "./support";
import { makeVerbContext } from "./context";
import { blueprintVerbs } from "./verbs/blueprint";
import { installSessionHooks } from "./sessionHooks";
import { retireSeedStart } from "../blankStart";
import { fastApplyTurn } from "../turn/fastApply";
import { SEED_START_MAP_ID } from "@/editor/tools/startOnBuiltMap";
import { extractInitialMapIntentNote } from "@/project/mapSettingIntent";
import { isUntouchedMap } from "@/project/projectBlankness";
import { placeVerbs } from "./verbs/place";
import { peopleVerbs } from "./verbs/people";
import { puzzleVerbs } from "./verbs/puzzle";
import { artVerbs } from "./verbs/art";
import { objectVerbs } from "./verbs/objects";
import { makeGameVerbs } from "./verbs/makeGame";
import { readVerbs } from "./verbs/read";
import { settleFoughtCopy } from "../story/foughtCopy";
import { assignStoreBgmToNewMaps } from "../place/autoStoreBgm";

export function createV2Tools(env: PiAssistantV2Env, session: V2Session): PiToolShape[] {
  const c = makeVerbContext(env, session);
  const { task, requestWorld } = c;
  // 사용자가 시드 시작 맵(map_blank_start) 위에서 직접 영역을 드래그해 시킨 턴이면 그 맵을 자리표시로 지우지 않는다.
  const regionOnSeedMap = fastApplyTurn(task, env.ctx.project) && (env.request.currentMapId === SEED_START_MAP_ID || env.request.mapIds.includes(SEED_START_MAP_ID));
  const seedWasStart = env.request.project.startMapId === SEED_START_MAP_ID && !regionOnSeedMap;
  const { readSpecs, roomPartsVerb, inspect, restoreEvent, askUser, askHelpers } = readVerbs(c);
  const { writeBlueprint, buildBlueprintPathVerb } = blueprintVerbs(c);
  installSessionHooks(c);
  const { buildWorld, makePlace, editPlace, reviewLayout, findPiecesVerb } = placeVerbs(c);
  const { addPeople, addBossEncounter, addEndingScene, addEvent, addScene, personItem, eventItem } = peopleVerbs(c);
  const { authorPuzzleChain, setObjectiveVerb, sealLockedRoomVerb } = puzzleVerbs(c);
  const { generateArtVerb, drawObjectVerb } = artVerbs(c);
  const { placeObject, dressRoomVerb, moveObject } = objectVerbs(c);
  const { makeGame } = makeGameVerbs({ ...c, personItem, eventItem });

  const PLACE_STAMP_VERBS = new Set(["make_place", "build_places", "make_game"]);
  // 기록 없이 끝난 실패(빌더 없음·맵 없음·상한)와 예외도 tool_end 에 ok:false·이유가 실리게 한다 — 안 그러면 편집기에 빈 「성공」 줄이 남는다.
  const guard = (tool: PiToolShape): PiToolShape => ({ ...tool, async execute(id, params, signal) {
    const beforeMaps = PLACE_STAMP_VERBS.has(tool.name) ? new Set(Object.keys(env.ctx.project.maps)) : undefined;
    const beforeUntouched = PLACE_STAMP_VERBS.has(tool.name)
      ? new Set(Object.values(env.ctx.project.maps).filter((m) => Boolean(m) && isUntouchedMap(m)).map((m) => m.id))
      : undefined;
    let result: PiToolExecResult;
    try { result = await tool.execute(id, params, signal); }
    catch (error) { result = text({ ok: false, summary: `${tool.name} 실패: ${error instanceof Error ? error.message : String(error)}` }); }
    const firstText = String((result.content.find((c) => c.type === "text") as { text?: string } | undefined)?.text ?? "");
    const verbSucceeded = !signal?.aborted && !/^\{"ok":false/u.test(firstText);
    if (beforeMaps && beforeUntouched && verbSucceeded) {
      const initialNote = extractInitialMapIntentNote(String(task ?? ""));
      if (initialNote) {
        let stampedNote = false;
        for (const map of Object.values(env.ctx.project.maps)) {
          if (!map || map.note) continue;
          if (!beforeMaps.has(map.id) || (beforeUntouched.has(map.id) && !isUntouchedMap(map))) {
            map.note = initialNote;
            stampedNote = true;
          }
        }
        if (stampedNote) await env.checkpoint("map_intent_note");
      }
    }
    // 짓는 단계마다 청사진과 대조한 진행을 덧붙인다(2026-10-28) — 모델이 어느 항목을 구현했고 무엇이 남았는지 매번 본다.
    if (BLUEPRINT_PROGRESS_VERBS.has(tool.name)) { const note = blueprintProgressNote(env.ctx.project); if (note) result = { ...result, content: [...result.content, { type: "text", text: note }] }; }
    result = await settleSeedStart(result);
    if (!recorded.get(env)?.has(id)) {
      const first = result.content.find((c) => c.type === "text") as { text: string } | undefined;
      let parsed: { ok?: boolean; summary?: string; notFailure?: boolean } = {};
      try { parsed = first ? JSON.parse(first.text) as { ok?: boolean; summary?: string; notFailure?: boolean } : {}; } catch { /* 글 */ }
      // «아직 짓지 않았다(실패 아님)»(설계 받기·땅 미리보기·굴 입구 되돌림)는 정상 흐름이다 — tool_end 를 실패(FAIL)로 남기지 않는다.
      const notFailure = parsed.notFailure === true || /\(실패 아님\)/u.test(String(parsed.summary ?? "").slice(0, 300));
      env.record({ toolCallId: id, name: tool.name, args: params, result: { ok: parsed.ok !== false || notFailure, summary: String(parsed.summary ?? (parsed.ok === false ? "실패" : `${tool.label} 완료`)), ...(notFailure && parsed.ok === false ? { notFailure: true } : {}) } as never });
    }
    return result;
  } });
  // 빈 시작 맵 치우기(blankStart.ts retireSeedStart): 쓰기 하나가 끝날 때마다 본다 — 실제 장소가 따로 생겼으면 시작을 그리로 옮기고 빈 맵을 지운다.
  // 지금 보는 맵이 그 빈 맵이었으면 새 장소로 바꾼다(다음 짓기가 빈 맵이 아니라 그 장소와 이어지게).
  // 자리표시 맵은 «이 요청이 시작될 때 게임이 시작하던 빈 맵» 뿐이다 — 시작이 다른 맵에 있던 프로젝트의 빈 맵(이름 붙인 둘째 맵)은 그 프로젝트의 것이다.
  const settleSeedStart = async (result: PiToolExecResult): Promise<PiToolExecResult> => {
    let settled: ReturnType<typeof retireSeedStart>;
    try { settled = retireSeedStart(c.run, seedWasStart); } catch { return result; }
    if (!settled.notes.length) return result;
    if (settled.to && !env.ctx.project.maps[env.ctx.currentMapId ?? ""]) (env.ctx as { currentMapId?: string }).currentMapId = settled.to;
    env.emit({ type: "execution_status", name: "v2.seed_start", ok: true, summary: `빈 시작 맵 정리: ${settled.notes.join(" · ")}` });
    await env.checkpoint("retire_seed_start");
    return { ...result, content: [...result.content, { type: "text", text: `[Start map] ${settled.notes.join("; ")}.` }] };
  };
  // 모델이 고친 적·무리가 실제 싸움에 쓰이게(story/foughtCopy.ts) — 길 맞춤 사본이 있는 원본을 고치면 사본을 걷고, 모의전에는 어느 무리가 싸우는지 알린다.
  const settleFought = async (name: string, params: unknown, result: PiToolExecResult): Promise<PiToolExecResult> => {
    if (!FOUGHT_COPY_TOOLS.has(name) || /^\{"ok":false/u.test(String((result.content[0] as { text?: string } | undefined)?.text ?? ""))) return result;
    let settled: ReturnType<typeof settleFoughtCopy>;
    try { settled = settleFoughtCopy(env.ctx.project, name, params); } catch { return result; }
    if (!settled) return result;
    if (settled.project !== env.ctx.project) { env.ctx.project = settled.project; await env.checkpoint("fought_copy"); }
    return { ...result, content: [...result.content, { type: "text", text: settled.note }] };
  };
  const settleNewMapStoreBgm = async (beforeMaps: ReadonlySet<string>, params: unknown, result: PiToolExecResult): Promise<PiToolExecResult> => {
    if (/^\{"ok":false/u.test(String((result.content[0] as { text?: string } | undefined)?.text ?? ""))) return result;
    const obj = params && typeof params === "object" ? (params as Record<string, unknown>) : undefined;
    if (obj && (obj.bgm !== undefined || (typeof obj.bgmResourceId === "string" && obj.bgmResourceId.trim()))) return result;
    const created = Object.keys(env.ctx.project.maps).filter((id) => !beforeMaps.has(id));
    if (!created.length) return result;
    const bgms = await assignStoreBgmToNewMaps(env, created, { task: String(task ?? "") });
    if (!bgms.length) return result;
    await env.checkpoint("auto_store_bgm");
    return { ...result, content: [...result.content, { type: "text", text: `[Store BGM] ${bgms.map((b) => `«${b.mapName}» ← 「${b.title}」(${b.resourceId})`).join(" · ")}.` }] };
  };
  const afterWrite = (tool: PiToolShape): PiToolShape => ({
    ...tool,
    async execute(id, params, signal) {
      const beforeMaps = new Set(Object.keys(env.ctx.project.maps));
      const raw = await tool.execute(id, params, signal);
      const withBgm = await settleNewMapStoreBgm(beforeMaps, params, raw);
      return settleSeedStart(await settleFought(tool.name, params, withBgm));
    },
  });
  // 변주 카드 구조 축이 이름 댄 동사는 요청에 그 낱말이 없어도 싣는다 — 카드가 «author_puzzle_chain 으로 지어라» 하는데 동사가 없으면 따를 수 없다
  // (2026-11-26 ci-full 45844823105 variationDecks «every tool a structure names exists»: 퍼즐 동사는 «퍼즐» 낱말이 있을 때만 실렸다).
  const cardTools = new Set(gameVariation(env.ctx.project, env.request.projectKey ? String(env.request.projectKey) : undefined, String(task ?? "")).variation?.structure?.tools ?? []);
  const cardNames = (name: string): boolean => cardTools.has(name);
  const canGenerateArt = env.canGenerateImages ?? Boolean(env.generateImage);
  const openingArtAllowed = canGenerateArt && classifyRequest(String(task ?? ""), env.ctx.project).topics.includes("opening");
  const verbs = [writeBlueprint, readSpecs, ...(requestWorld() ? [buildWorld] : []), buildBlueprintPathVerb, makePlace, ...(makeGameOn() && wantsMakeGame(String(task ?? "")) ? [makeGame] : []), editPlace, reviewLayout, findPiecesVerb, moveObject, dressRoomVerb, addPeople, addEvent, addScene, ...(wantsBossEncounter(String(task ?? "")) ? [addBossEncounter] : []), ...(wantsEndingScene(String(task ?? "")) ? [addEndingScene] : []), ...(wantsPuzzle(String(task ?? "")) || cardNames("author_puzzle_chain") ? [authorPuzzleChain] : []), sealLockedRoomVerb, setObjectiveVerb, drawObjectVerb, ...(buildsWholeGame(env.ctx.project, String(task ?? "")) || readRequest(String(task ?? "")).art || openingArtAllowed ? [generateArtVerb] : []), placeObject, inspect, roomPartsVerb, createDungeonPartsVerb(env, () => session.places.values(), session.nonce), restoreEvent, ...(helpersOn() ? [askHelpers] : []), askUser]
    // 음악만 바라는 요청은 맵·이벤트를 쓰는 동사를 싣지 않는다 — 보기·묻기만(2026-10-30 r12: 추격 음악 요청에 상자를 찍었다).
    .filter((tool) => !audioOnly(String(task ?? "")) || MUSIC_ONLY_VERBS.has(tool.name))
    .map((tool) => guard(flattenWrapperTool(tool)));
  // 게임 요소(퀘스트·아이템·전투·파티) 요청이면 v1 게임 도구를 덧붙인다 — 기록은 도구 묶음이 env.record 로 직접 남긴다.
  const t = String(task ?? "");
  // 스토어 음악 카드(사용자가 듣고 고른다)를 띄웠으면 사용자 질문과 같다 — 끝맺음 관문이 «음악을 안 걸었다»며 넣기를 재촉하지 않게 한다.
  const gameEnv: PiAssistantV2Env = { ...env, record: (r) => {
    if (r.name === "store_find_music" && r.result.ok && isStoreCardRequest(r.result.data)) session.questions.push("스토어 음악 카드: 사용자가 듣고 고른다");
    if (r.name === "store_find_sound" && r.result.ok && isStoreCardRequest(r.result.data)) session.questions.push("스토어 효과음 카드: 사용자가 듣고 고른다");
    env.record(r);
  } };
  // 같은 Command·페이지 스키마의 설명은 처음 한 번만 보낸다(매 턴 다시 가는 도구 목록이 21만 자였다).
  // 청사진이 있는 게임에서 이벤트·엔딩 하위 도구가 되풀이해 실패하면 build_blueprint_path 로 보낸다(mt2 Flash: upsert_event 6번 인자 실패).
  const escalate = (tool: PiToolShape): PiToolShape => !PATH_LOW_LEVEL.has(tool.name) ? tool : { ...tool, escalateHint: () => env.ctx.project.gameBlueprint
    ? `[상위 동사로] ${tool.name} 로 청사진 경로(단계 이벤트·조건·엔딩 호출)를 하나씩 맞추지 않는다 — build_blueprint_path 를 한 번 부르면 청사진 단계대로 함수가 짓는다(대사만 steps[{id,lines}]). 이 도구는 경로 밖의 작은 수정에만 쓴다.`
    : undefined };
  // 설명 걷기·영어 사본·필요할 때 싣기는 노출 단계(toolExposure.ts exposeV2Tools)가 한다 — 처음부터 싣는 도구만 기준으로 걷어야
  // 나중에 싣는 도구를 가리키는 «같은 모양» 표시가 생기지 않는다. 게임 요청은 v2 도구 묶음 전부(v2ToolPool)를 같은 감싸개로 만들어 둔다.
  // 게임 도구 묶음은 요청 글과 프로젝트를 같이 본 기록에서 읽는다(게임 하나를 잇는 «계속» 도 받는다).
  const intent = classifyRequest(t, env.ctx.project);
  const gameTools = intent.tools.game;
  const fastRegion = fastApplyTurn(t, env.ctx.project);
  const pool = (gameTools || fastRegion) && !audioOnly(t);
  // 이 요청의 묶음에 없는 v2 도구(끝맺음 관문이 고치는 법으로 이른 것)를 같은 감싸개로 하나 만들어 준다 — 처음 불릴 때 한 번만 묶음 전체를 짓는다.
  let poolTools: Map<string, PiToolShape> | undefined;
  session.repairTool = (name) => (poolTools ??= new Map(createGameTools(gameEnv, t, { pool: true }).map((tool) => [tool.name, afterWrite(escalate(flattenWrapperTool(tool, gameEnv.record)))] as const))).get(name);
  if (gameTools || fastRegion || wantsMusicTools(t) || wantsTerrainTools(t) || wantsStoreTools(t)) {
    return [...verbs, ...createGameTools(gameEnv, t, { pool }).map((tool) => afterWrite(escalate(flattenWrapperTool(tool, gameEnv.record))))];
  }
  if (intent.scope === "place" && !audioOnly(t)) {
    const hasBuiltMap = Object.values(env.ctx.project.maps).some((m) => Boolean(m) && !isUntouchedMap(m));
    const placeObjectTools = createGameTools(gameEnv, t, {
      onlyNames: hasBuiltMap
        ? ["list_spatial_designs", "stamp_object", "find_empty_ground", "create_transfer_pair", "set_map_door", "list_map_locations", "build_hand_interior_room", "build_region_place"]
        : ["list_spatial_designs", "stamp_object", "find_empty_ground"],
    });
    return [...verbs, ...placeObjectTools.map((tool) => afterWrite(escalate(flattenWrapperTool(tool, gameEnv.record))))];
  }
  return verbs;
}

const FOUGHT_COPY_TOOLS: ReadonlySet<string> = new Set(["upsert_enemy", "tune_enemy", "upsert_troop", "simulate_battle"]);

/** 음악만 바라는 요청에 남기는 v2 동사 — 맵 보기·사용자에게 묻기. 곡 걸기는 음악 묶음(set_game_audio)이 한다. */
const MUSIC_ONLY_VERBS: ReadonlySet<string> = new Set(["inspect", "ask_user"]);
