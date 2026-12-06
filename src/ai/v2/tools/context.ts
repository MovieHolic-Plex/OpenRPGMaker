// v2 동사들이 함께 쓰는 문맥 — 한 실행의 요청 글·빌드 실행기·지식 카드 관문·청사진 관문·짓기 결과 마무리(finishPlace·finishContent)·장소 잇기.
// createV2Tools 가 한 번 만들고 동사 공장들(tools/verbs/*)에 넘긴다. 2026-11-11 리팩토링 R2c: 1,662줄 함수의 지역 상태였다.
import type { PiAssistantV2Env } from "../shared/env";
import { settleSpeakerBustsIn } from "../story/speakerBust";
import type { V2Session } from "../turn/session";
import { classifyRequest } from "../request/intent";
import type { PiToolExecResult } from "@/ai/piAgent/toolAdapter";
import { buildsWholeGame } from "../request/readers";
import { applyBlueprintAssembly } from "@/project/blueprintAssembly";
import { designBlueprint, walkBlueprint } from "../story/blueprint";
import { blueprintDesignerFromEnv } from "../shared/env";
import { smallJobCardKinds, stylePromptCards } from "../prompt/systemPrompt";
import { projectBrief } from "../prompt/projectBrief";
import { placeSpecCards, STYLE_SPEC_KINDS, type PlaceSpecKind } from "../prompt/placeSpecs";
import { leanPromptFor } from "../request/readers";
import { createBuildRun } from "../shared/buildRun";
import { localizeVillagePoolSpec } from "../../villageChipsetPool";
import { builderFor } from "../place/builders";
import { stableHash } from "../place/builders/joseon";
import { placeStyleOf } from "../place/placeStyles";
import { namedVillageSpec } from "../place/builders/village";
import { layoutGiven } from "../place/interiorLayout";
import { parseWorldStyle, type WorldSetting } from "../place/world";
import { worldForRequest } from "../request/world";
import { isFreshProject } from "../request/scope";
import { fixPlayerStart, type MachineCheck } from "../judge/machineChecks";
import { roadEntranceStart } from "../place/startSpot";
import type { CriticVerdict } from "@/ai/piAgent/featureReview";
import type { ContentBuildResult, PlaceBuildResult, PlaceRecord, PlaceSpec } from "../shared/types";
import { mapBundleIds } from "@/ai/piAgent/mapBundle";
import { buildBlueprintPath } from "../story/blueprintPath";
import { type PathStepText } from "../story/blueprintPathNames";
import { spreadCrowdedPeople } from "../place/reachRepairs";
import { assignStoreBgmToNewMaps } from "../place/autoStoreBgm";
import { dungeonGateSpot, pickTransferSpot, stairWay } from "../place/transferSpot";
import { critiqueStaging } from "../judge/critic";
import { edgeCell, isInside, isOutdoor, oppositeSide, pickDoor, villageDoors } from "../story/makeGame";
import { stampRoomStairs, stampWayDown } from "../place/stairLinks";
import { hangWallDoor } from "../place/wallDoors";
import { kitOf } from "../place/exitDress";
import { type EventBuildResult } from "../story/events";
import { pickStageFrames, stageFrameProject } from "../story/eventStage";
import { LAYOUT_CRITIQUE_ROUNDS, layoutSession, type LayoutPlaceState } from "../place/builders/placeLayout";
import { settleDungeonGates } from "../place/dungeonGates";
import { requestedDungeonSide } from "../request/place";
import { type Seen } from "../turn/session";
import { zoneStatusLines } from "../loop/roomZones";
import { stageOpensBattle } from "../story/stageBattle";
import { V2_MAX_REPAIR_ROUNDS } from "../turn/session";
import { hasRoomKit } from "../judge/placeFix";
import { linkAtRoadMouths } from "../place/roadMouths";
import { LINK_SIDES, repairCap, text, see, seenPayload, withImages, recordWrite, nextStep } from "./support";
import { keepRelaidMapId, renameIdIn } from "../place/keepMapId";
import { chipsetCatalog, chipsetCatalogForSpec, effectiveSpec, interiorTilesetFor } from "../place/interiorCatalog";
import { HAND_INTERIOR_SPECS, HAND_INTERIOR_TILESET_ID } from "@/editor/handInterior/builder";
import { hasVillageCanvas } from "../place/builders/villageCanvas";
import { summarizeMapEntrances } from "../place/doorHouse";
import { detectContiguousOpeningSpan } from "@/editor/tools/mapDoorTools";

/** createV2Tools 에서 뗀 것 — task · run · localizeNewPlace · requestWorld · freshStart · lean · epoch · specShown …. (makeVerbContext) */
export function makeVerbContext(env: PiAssistantV2Env, session: V2Session) {
  const task = env.request.task;
  const run = createBuildRun(env.ctx);
  // 새 장소 명세 다듬기 — 모델이 고른 화풍·판(style·preset·hints.kind)은 그대로 두고, 요청·이름 낱말로 화풍을 덧붙이지 않는다(2026-11-30 오너 «LLM 이 judge»).
  // 하는 일: 조선·마법 학교 판에 요청 열쇠(같은 요청 = 같은 판), 버들항 마을 종류의 바닷가 맞춤, 화풍을 비운 마을의 칩셋 풀.
  const localizeNewPlace = (spec: PlaceSpec): PlaceSpec => {
    const taskText = String(task ?? "");
    const style = placeStyleOf(spec);
    const seedBasis = `${env.request.projectKey ?? ""}|${taskText || spec.name}|${spec.salt ?? 0}`;
    const keyed = style === "joseon" || style === "wizarding" || style === "steampunk" || style === "cyberpunk" ? { ...spec, hints: { ...(spec.hints ?? {}), requestKey: stableHash(seedBasis) } } : spec;
    if (keyed.type !== "village") return keyed;
    // 한국 현대 화풍 마을은 버들항 종류 표를 쓰지 않는다(마을 빌더가 받아도 버들항 종류 이름을 붙이지 않는다).
    const beodeul = builderFor(keyed)?.id === "village" && style !== "kr-modern";
    const named = beodeul ? namedVillageSpec(keyed) : undefined;
    return named ?? localizeVillagePoolSpec(keyed, run.ctx.project, String(env.request.projectKey ?? env.ctx.project.meta.title ?? ""));
  };
  // 이 게임의 세계(world.ts) — 청사진이 있으면 청사진이 정한 것, 없으면 요청·프로젝트 열쇠로 고른 것. 지시문(prompt.ts)의 세계 카드와 같은 답이다.
  const requestWorld = (): WorldSetting | undefined => worldForRequest(env.ctx.project, env.request.projectKey ? String(env.request.projectKey) : undefined, String(task ?? ""));
  // 이 차례를 시작할 때 빈 프로젝트였나 — 첫 장소를 짓는 요청은 「게임」 낱말이 없어도 게임 시작으로 보고 장르 기본값을 깐다(G51).
  const freshStart = isFreshProject(env.ctx.project);
  // 가벼운 지시문(prompt.ts leanPromptFor — 지은 맵에 로직만 넣는 요청): 장소 카드는 read_specs 나 그 종류의 첫 짓기 호출이 기록으로 준다.
  // 이 대화에서 이미 줬으면 다시 주지 않는다. 판정은 이 차례를 시작할 때의 프로젝트로 한다(지시문과 같게).
  const lean = leanPromptFor(env.ctx.project, String(task ?? ""));
  const epoch = () => env.contextEpoch?.() ?? 0;
  // 실행기(대화 번호를 주는 env)에서만 막는다 — 모델 없는 시험·덤프 도구는 예전처럼 바로 짓는다.
  // 지시문이 이미 실은 카드(작은 일의 사람 카드)는 준 것으로 센다 — 전에는 «상점 주인 세워 줘» 의 첫 add_people 이 같은 카드를 돌려주느라 한 번을 버렸다.
  const inPrompt = new Set<PlaceSpecKind>(lean ? smallJobCardKinds(env.ctx.project, String(task ?? "")) : []);
  let readCard: { id: string; epoch: number } | undefined;
  const specShown = (kind: PlaceSpecKind) => !lean || !env.contextEpoch || inPrompt.has(kind)
    || smallJobCardKinds(env.ctx.project, String(task ?? "")).includes(kind)
    || session.specsShown.get(kind) === epoch();
  const showSpecs = (kinds: readonly PlaceSpecKind[]): string => {
    for (const kind of kinds) session.specsShown.set(kind, epoch());
    const readId = kinds.includes("interior") ? interiorTilesetFor(env.ctx.project, env.ctx.currentMapId)?.id : undefined;
    if (readId) readCard = { id: readId, epoch: epoch() };
    return kinds.flatMap((kind) => placeSpecCards(kind, env.ctx.project, env.ctx.currentMapId, String(task ?? ""), String(env.request.projectKey ?? ""))).join("\n\n");
  };
  // 실내 목록 카드: 지시문은 턴을 시작할 때의 맵으로 카드를 고른다(빈 프로젝트면 v5) — 그 턴에 버들항 마을을 지으면 그 문 뒤 집 안은 버들항 표로 검사된다.
  // 모델이 실제로 받은 카드의 칩셋을 적어 두고, 다른 표로 검사될 장소에는 그 표의 카드를 먼저 준다(2026-11-16 r6: 첫 두 장소가 v5 낱말로 세 번 거절됐다).
  const startMap = env.ctx.project.maps[env.ctx.currentMapId ?? env.ctx.project.startMapId];
  const promptCardTileset = !lean && startMap?.tilesetId === HAND_INTERIOR_TILESET_ID ? interiorTilesetFor(env.ctx.project, env.ctx.currentMapId)?.id : undefined;
  // 모델이 본 실내 목록의 칩셋 — 지시문이 실은 것, 없으면 이번 대화에 read_specs interior 로 읽은 것(그때의 맵 기준).
  const shownCardTileset = (): string | undefined => promptCardTileset ?? (readCard?.epoch === epoch() ? readCard.id : undefined);
  const interiorCardShown = (tilesetId: string): boolean => tilesetId === shownCardTileset() || session.interiorCards.get(tilesetId) === epoch();
  /** 그 칩셋의 목록 카드 글 — 준 것으로 적는다. 프로젝트에 아직 없는 번들 실내 칩셋(빈 프로젝트)도 사양에서 바로 만든다. */
  const showInteriorCard = (tilesetId: string): string | undefined => {
    const card = chipsetCatalog(env.ctx.project.tilesets[tilesetId], String(task ?? ""), String(env.request.projectKey ?? ""))
      ?? chipsetCatalogForSpec(tilesetId, HAND_INTERIOR_SPECS[tilesetId], String(task ?? ""), String(env.request.projectKey ?? ""));
    if (card) session.interiorCards.set(tilesetId, epoch());
    return card;
  };
  /** 판정 JSON 한 덩이 + 카드 원문(JSON 따옴표 없이 — 지시문에 있던 모양 그대로). */
  const withSpecText = (head: Record<string, unknown>, cards: string): PiToolExecResult => ({ content: [{ type: "text", text: JSON.stringify(head) }, { type: "text", text: cards }] } as PiToolExecResult);
  /** 이 종류의 카드를 아직 안 줬으면 짓지 않고 카드를 돌려준다(실패 아님) — 모델이 카드대로 다시 부른다. */
  const specGate = (verb: string, kind: PlaceSpecKind | undefined) => {
    if (!kind || specShown(kind)) return undefined;
    return withSpecText({ ok: false, notFailure: true, summary: `Not done yet (not a failure): this is your first ${verb} for «${kind}» in this conversation, so its spec follows. Read it, then call ${verb} again following it. Next time read specs up front with read_specs.` }, showSpecs([kind]));
  };
  // 화풍 관문: 모델이 조선·마법 학교 화풍을 처음 고르면 그 화풍의 판 목록(preset id)을 먼저 준다 — 판을 고르는 것은 모델이고, 목록은 낱말이 아니라 고른 화풍이 부른다.
  // 지시문이 이미 실었으면(지금 맵이 그 칩셋) 준 것으로 센다. 대화 번호를 주는 실행기에서만 막는다(모델 없는 시험은 바로 짓는다).
  const promptStyles = stylePromptCards(env.ctx.project, env.ctx.currentMapId);
  const styleGate = (verb: string, style: string | undefined, spec?: Partial<PlaceSpec>) => {
    const kind = STYLE_SPEC_KINDS.find((k) => k === style);
    // 이미 spec.layout 이나 spec.villageCanvas 를 작성해 보냈으면(또는 kr-modern interior 를 직접 설계하려는 경우) 프리셋 목록으로 되돌려 보내지 않는다.
    if (spec && (layoutGiven(spec.layout) || hasVillageCanvas(spec) || (kind === "kr-modern" && spec.type === "interior" && !spec.preset))) return undefined;
    // 한국·일본 현대 판 목록은 street 카드(read_specs·specGate)에도 들어 있다 — 그걸 받았으면 준 것으로 센다.
    const viaStreet = (kind === "kr-modern" || kind === "jp-modern") && session.specsShown.get("street") === epoch();
    if (!kind || !env.contextEpoch || (promptStyles as ReadonlySet<string>).has(kind) || viaStreet || session.specsShown.get(kind) === epoch()) return undefined;
    return withSpecText({ ok: false, notFailure: true, summary: `Not done yet (not a failure): this is your first ${verb} with style «${kind}» in this conversation, so its catalog and presets follow. For outdoor village/street maps, author a bespoke layout in spec.villageCanvas using the chipset's terrain & kit catalog below so every map is genuinely distinct (use spec.preset ONLY if the user explicitly asked for a built-in static reference map). For interiors, call find_pieces({style:"${kind}"}) and pass spec.layout.` }, showSpecs([kind]));
  };
  const problemCount = (seen: Seen | undefined, mapIds: readonly string[], reviewLayoutSpace: boolean) => !seen ? Infinity
    : seen.checks.filter((c) => !c.ok && mapIds.includes(c.mapId) && (!reviewLayoutSpace || c.id !== "bare-floor")).length
    + seen.critics.filter((v) => mapIds.includes(v.mapId)).reduce((n, v) => n + v.majors.length, 0);
  // 게임을 깨는 실패만 — 걸어 닿지 못함 · 갈 곳 없는 출구 · 갇히는 도착 칸 · 말을 걸 수 없는 사람 · 맵이 없음 · 청한 물건을 못 놓음.
  // 비평 major 나 맨바닥·빈칸 같은 꾸밈 문제는 늘어도 되돌리지 않는다(오너 원칙: 거절은 게임이 깨질 때만 — 2026-11-17 r8 D4: 생선 바구니 더하기 · 소금통 빼기 ·
  // 계단 빼기 · 침대 더하기가 «문제 수가 늘었다» 로 다섯 번 되돌려졌다).
  const BREAKING = new Set(["exists", "reach", "exit-target", "exit-landing", "exit-reachable", "npc-reachable", "anchor-missing"]);
  const breakingCount = (seen: Seen | undefined, mapIds: readonly string[]) => !seen ? Infinity : seen.checks.filter((c) => !c.ok && mapIds.includes(c.mapId) && BREAKING.has(c.id)).length;
  const outsideBuilt = (mapId: string): boolean => { const r = session.places.get(mapId); return !!r && isOutdoor(r.spec); };
  /** 칸 배치로 지은 장소를 자기 비평·할 일 확인 목록에 올린다(placeLayout.ts). */
  const noteLayoutPlace = (spec: PlaceSpec, result: PlaceBuildResult): void => {
    const st = result.state as { bbox?: "dungeon" | "village"; graph?: LayoutPlaceState["graph"] } | undefined;
    const mapId = result.mapIds[0];
    if (!result.ok || !st?.bbox || !mapId || !env.ctx.project.maps[mapId]) return;
    const ls = layoutSession(session); const prev = ls.byMap.get(mapId);
    ls.byMap.set(mapId, { kind: st.bbox, name: spec.name, critiqueRounds: prev?.critiqueRounds ?? 0, rejects: ls.rejects.get(spec.name) ?? 0, ...(st.graph ? { graph: st.graph } : {}) });
    env.emit({ type: "execution_status", name: "v2.bbox", ok: true, summary: `${spec.name}: ${st.bbox} laid from the model layout (critique ${prev?.critiqueRounds ?? 0}/${LAYOUT_CRITIQUE_ROUNDS}, rejects ${ls.rejects.get(spec.name) ?? 0})`, data: { mapId, kind: st.bbox, graph: st.graph ?? null, critiqueRounds: prev?.critiqueRounds ?? 0, rejects: ls.rejects.get(spec.name) ?? 0 } });
  };
  const finishPlace = async (toolCallId: string, verb: string, args: unknown, spec: PlaceSpec, builderId: string, built: PlaceBuildResult, rounds: number,
    before?: { project: typeof env.ctx.project; record: PlaceRecord; seen: Map<string, Seen> }): Promise<PiToolExecResult> => {
    let result = built;
    recordWrite(env, run, toolCallId, verb, args, result.ok, result.summary, { mapIds: result.mapIds });
    for (const m of result.missingArt) session.missingArt.add(m);
    // 칸 배치 거절은 글에 고칠 호출이 들어 있다 — «다른 type·style» 을 이르면 모델이 배치를 버렸다.
    if (!result.ok) return text({ ok: false, summary: result.summary, warnings: result.warnings, missingArt: result.missingArt, ...(layoutGiven(spec.layout) ? {} : { next: "명세를 바꿔 다시 하거나(다른 type·style), 할 수 없으면 사용자에게 그대로 알린다." }) });
    // 맵 범위가 있는 실행은 체크포인트가 범위 맵의 «트리 묶음»만 싣는다 — 트리 맨 위에 따로 생긴 새 맵(마을 옆 들판)은
    // 다음 체크포인트에서 통째로 사라졌다(2026-10-24 g3-random-field: make_place 성공 → 맵 목록에 없음 → 잇기·조우 모두 실패).
    // 새 맵을 범위 맵 아래로 옮겨 묶음에 넣는다.
    {
      const roots = [...(env.toolsetOptions?.scopeMapIds ?? (env.request as { mapIds?: readonly string[] }).mapIds ?? [])].filter((id) => env.ctx.project.maps[id]);
      const parent = roots[0];
      if (parent) {
        const inBundle = new Set(roots.flatMap((r) => mapBundleIds(env.ctx.project, r)));
        for (const mapId of result.mapIds) {
          if (inBundle.has(mapId) || !env.ctx.project.maps[mapId]) continue;
          const moved = run.call("manage_map_tree", { operation: "move", mapId, parentId: parent });
          if (!moved.ok) result = { ...result, warnings: [...result.warnings, `새 맵 ${mapId} 를 ${parent} 아래로 옮기지 못했다 — 저장에서 빠질 수 있다: ${String(moved.summary).slice(0, 120)}`] };
        }
      }
    }
    // 실내·집도 시작 칸을 본다(2026-10-28 interior 장부 5): 방을 줄여 다시 짓거나 dress_room·stamp 뒤에 시작 칸이 가구·벽면 밑에 남을 수 있다.
    // 시작 맵이 이번에 지은 맵이고 시작 칸이 큰 땅(걸어 닿는 가장 큰 덩이) 밖일 때만 옮긴다 — 문 안쪽 시작 칸은 그대로다.
    {
      const fixed = fixPlayerStart(env.ctx.project, result.mapIds);
      if (fixed.note) { env.ctx.project = fixed.project; result = { ...result, warnings: [...result.warnings, fixed.note], ...(result.entrance && result.entrance.mapId === fixed.project.startMapId ? { entrance: { mapId: fixed.project.startMapId, x: fixed.project.startPos.x, y: fixed.project.startPos.y } } : {}) }; }
    }
    // 새 프로젝트의 첫 바깥 장소: 시작은 그 장소로 들어오는 길 끝이다(place/startSpot.ts) — 마을 도구가 고른 «가까운 트인 칸» 은 지붕 뒤일 수 있다.
    if (freshStart && isOutdoor(spec) && result.mapIds.includes(env.ctx.project.startMapId)) {
      const map = env.ctx.project.maps[env.ctx.project.startMapId]!;
      const at = roadEntranceStart(env.ctx.project, map);
      const s = env.ctx.project.startPos;
      if (at && (at.x !== s.x || at.y !== s.y)) {
        env.ctx.project = { ...env.ctx.project, startPos: { ...s, x: at.x, y: at.y } };
        result = { ...result, warnings: [...result.warnings, `The game starts at (${at.x},${at.y}), on the road where it enters «${map.name}» (the start was at (${s.x},${s.y})).`], ...(result.entrance && result.entrance.mapId === map.id ? { entrance: { mapId: map.id, x: at.x, y: at.y } } : {}) };
      }
    }
    // 바깥 마을·거리 → 던전 문은 하나, 던전이 놓인 세계 방향 가장자리의 길 칸에(dungeonGates.ts — 짓기 기본 출구·다시 짓기 재연결이 문을 둘 남겼다).
    if (builderId === "dungeon") {
      const gates = settleDungeonGates(run, result.mapIds, outsideBuilt, requestedDungeonSide(String(task ?? "")));
      if (gates.length) result = { ...result, warnings: [...result.warnings, ...gates] };
    }
    // 다시 짓기(edit_place) 뒤 바닥이 바뀌어 앞서 둔 사람이 문 곁·가구 접근 칸·큰 양탄자 위에 남을 수 있다 — 방 하나만 짓는 판은 끝맺음(clearLanes)이
    // 돌지 않으므로 여기서도 spreadCrowdedPeople 을 부른다.
    for (const mapId of result.mapIds) {
      const settled = spreadCrowdedPeople(run, mapId);
      if (settled.length) result = { ...result, warnings: [...result.warnings, `사람 자리: ${settled.join(" · ")}`] };
    }
    const record: PlaceRecord = { builder: builderId, spec, result, rounds };
    for (const mapId of result.mapIds) session.places.set(mapId, record);
    // 다시 짓기로 사라진 층(새 id 로 바뀐 위층)은 기록·검사에서 뺀다 — 남겨 두면 없는 맵의 옛 major 를 「남은 문제」로 들고 다닌다.
    for (const mapId of [...session.places.keys()]) if (!env.ctx.project.maps[mapId]) { session.places.delete(mapId); session.seen.delete(mapId); }
    // 새로 지은 맵이면 스토어 음악 팩에서 장면·장르에 맞는 BGM 1곡을 자동 설치·배정한다(미연결·먼저 묻기 시 내장 곡 유지).
    if (verb === "make_place" && !before) {
      const hints = Object.fromEntries(result.mapIds.map((mapId) => [mapId, { specType: spec.type }]));
      const bgms = await assignStoreBgmToNewMaps(env, result.mapIds, { hints, task: String(task ?? "") });
      if (bgms.length) {
        const bgmLine = `BGM: ${bgms.map((b) => `${b.mapName} ← 「${b.title}」(스토어)`).join(" · ")}.`;
        result = { ...result, summary: `${result.summary} ${bgmLine}` };
      }
    }
    // 첫 짓기를 비평 전에 편집기에 싣는다 — 사용자는 비평을 기다리지 않고 지어지는 것을 본다.
    await env.checkpoint(verb);
    const seen0 = await see(env, session, task, spec.type, result.mapIds, result.entrance, true);
    // 요청한 주인공 물건이 못 놓였거나 밀려났으면 기계 실패로 센다 — 되돌리기·끝맺음 관문이 이것을 본다(「큰 망원경」이 빠진 채 끝났다).
    const anchorFails: MachineCheck[] = result.missingArt.filter((m) => m.includes("놓을 빈 자리가 없다") || m.includes("최종 맵에 없다")).map((m) => ({ id: "anchor-missing", mapId: result.mapIds[0]!, ok: false, detail: m }));
    const seen: Seen = anchorFails.length ? { ...seen0, checks: [...seen0.checks, ...anchorFails] } : seen0;
    for (const mapId of result.mapIds) session.seen.set(mapId, seen);
    if (before) {
      const oldIds = before.record.result.mapIds;
      const oldSeen = before.seen.get(oldIds[0]!);
      // Leave bare-floor findings to review_layout when converting a template into an authored layout.
      const reviewLayoutSpace = layoutGiven(spec.layout) && !layoutGiven(before.record.spec.layout);
      const was = problemCount(oldSeen, oldIds, reviewLayoutSpace);
      const now = problemCount(seen, result.mapIds, reviewLayoutSpace);
      const brokeWas = breakingCount(oldSeen, oldIds), brokeNow = breakingCount(seen, result.mapIds);
      if (now > was && brokeNow <= brokeWas) {
        // 꾸밈 문제만 늘었다 — 고친 것을 남기고 알린다(되돌리지 않는다).
        result = { ...result, warnings: [...result.warnings, `Kept this change: the review now lists ${now} problem(s) (was ${was}), but none of the new ones breaks the game (nothing became unreachable). Fix what you think matters with one more small patch, or report it.`] };
      }
      if (now > was && brokeNow > brokeWas) {
        env.ctx.project = before.project;
        for (const mapId of result.mapIds) { session.places.delete(mapId); session.seen.delete(mapId); }
        // 첫 되돌림은 한 번 더 기회를 준다 — 큰 패치가 바닥 무늬를 더 어지럽혀 되돌렸고, 비평 메모(바닥 무늬·복도 나무 타일·벽 밖 러그)는
        // 그대로 남아 보고만 됐다(2026-10-25 G28 장난감 가게). 다음 시도는 비평 하나씩, 좌표가 있는 것만 작게.
        const reverts = (before.record.reverts ?? 0) + 1;
        const keptRounds = reverts === 1 ? before.record.rounds : rounds;
        const kept: PlaceRecord = { ...before.record, rounds: keptRounds, reverts };
        for (const mapId of oldIds) { session.places.set(mapId, kept); const old = before.seen.get(mapId); if (old) session.seen.set(mapId, old); }
        env.record({ toolCallId, name: verb, args, result: { ok: false, summary: `고친 결과가 더 나빠(문제 ${was}→${now}) 되돌렸다` } });
        await env.checkpoint(`${verb}-revert`);
        return withImages({ ok: false, reverted: true, summary: `고친 결과의 문제(${now})가 앞(${was})보다 많아 앞 상태로 되돌렸다 — 이 패치는 버렸다.`, triedResult: { ...seenPayload(seen), summary: result.summary.slice(0, 300) }, round: rounds,
          next: keptRounds >= repairCap(before.record.spec) ? "고치기 상한 — 남은 문제를 보고한다." : "더 작은 패치로 한 번 더 고친다 — 비평 major 중 좌표가 있는 것 하나·둘만 그 칸 범위로 고치고(바닥 전체·방 구조는 건드리지 않는다), 나머지는 보고한다." }, before.seen.get(oldIds[0]!));
      }
    }
    // 집 보호 때문에 새 id 로 다시 지은 마을은 옛 id 로 되돌린다(place/keepMapId.ts) — 되돌림 판정이 끝난 뒤에(되돌리면 옛 맵이 그 id 로 돌아온다).
    // 이 장소의 기록·본 것도 옛 id 로 옮긴다.
    let seenNow = seen;
    if (result.relaidFrom) {
      const laidAs = result.mapIds[0]!;
      result = await keepRelaidMapId(env, session, verb, result);
      const now = result.mapIds[0]!;
      if (now !== laidAs) {
        seenNow = renameIdIn(seen, laidAs, now);
        session.places.delete(laidAs); session.seen.delete(laidAs);
        session.places.set(now, { builder: builderId, spec, result, rounds });
        session.seen.set(now, seenNow);
      }
    }
    // 설계 실내면 할 일 확인 room_zones 와 같은 판정을 결과에 싣는다(구역 수·초점·갈 이유·반복 — loop/roomZones.ts).
    const zones = zoneStatusLines(env.ctx.project, result.mapIds, String(task ?? ""));
    // 엄격 스키마가 채운 빈 dungeonDesign({rooms:[]})은 설계가 아니다 — 마을 결과에 «네 dungeonDesign 대로 지었다» 가 붙었다.
    const designedFloor = (spec.type === "dungeon" || spec.type === "cave") && (spec.dungeonDesign?.rooms?.length ?? 0) >= 2;
    // 집 안도 짓는 바깥 칩셋(버들항)의 마을을 지었는데 지시문의 실내 카드가 다른 칩셋의 것이면, 이 마을의 문 뒤 집 안이 쓰는 표의 카드를 여기서 준다 —
    // 모델이 첫 실내를 쓰기 전에 닿는다. 지시문에 실내 카드가 없던 턴은 첫 실내 make_place 가 준다(verbs/place.ts).
    const builtTileset = isOutdoor(spec) ? env.ctx.project.tilesets[env.ctx.project.maps[result.mapIds[0] ?? ""]?.tilesetId ?? ""] : undefined;
    const shown = shownCardTileset();
    const houseCard = builtTileset && shown && builtTileset.id !== shown && effectiveSpec(builtTileset)?.looks && !interiorCardShown(builtTileset.id) ? showInteriorCard(builtTileset.id) : undefined;
    const primaryMap = env.ctx.project.maps[result.mapIds[0] ?? ""];
    const entranceInfo = summarizeMapEntrances(env.ctx.project, primaryMap);
    const hasEntranceInfo = Boolean(entranceInfo.buildingDoors?.length || entranceInfo.roomExits?.length || entranceInfo.edgeRoads?.length || entranceInfo.transfers?.length);
    const done = withImages({
      ok: true,
      mapIds: result.mapIds,
      ...(result.entrance ? { entrance: result.entrance } : {}),
      ...(hasEntranceInfo ? { entrances: entranceInfo } : {}),
      summary: result.summary,
      warnings: result.warnings,
      missingArt: result.missingArt,
      ...seenPayload(seenNow),
      ...(zones.length ? { zones } : {}),
      round: rounds,
      next: nextStep(seenNow, rounds, designedFloor ? "dungeon" : (spec.zones ?? []).some((z) => !!z.design), repairCap(spec), result.mapIds.some((id) => hasRoomKit(env.ctx.project, id))),
    }, seenNow);
    if (houseCard) done.content.splice(1, 0, { type: "text", text: `Interiors behind this place's doors are checked against chipset ${builtTileset!.id}, not the [Interior catalog] card in your instructions — that card's floor, wall and piece ids are rejected here. Write every spec.layout for these houses with the ids of this card:\n${houseCard}` });
    return done;
  };
  const finishContent = async (toolCallId: string, verb: string, args: unknown, result: ContentBuildResult): Promise<PiToolExecResult> => {
    // 방금 지은 이벤트의 대사에 화자 흉상을 건다(story/speakerBust) — 사람·사슬·경로·장면 어느 빌더든 같은 규칙.
    if (result.ok && result.eventIds?.length) settleSpeakerBustsIn(env.ctx.project, result.eventIds);
    recordWrite(env, run, toolCallId, verb, args, result.ok, result.summary, result.card !== undefined ? result.card : { eventIds: result.eventIds });
    session.content.push({ verb, result });
    for (const m of result.missingArt) session.missingArt.add(m);
    if (result.ok) await env.checkpoint(verb);
    const mapIds = result.mapIds.length ? result.mapIds : [];
    const stage = (result as EventBuildResult).stage;
    // 컷신: 끝 그림 한 장이 아니라 장면을 따라 그린 틀 여러 장 + 무대 검사(걸음 길이·도착·대사 거리) + 연출 비평가.
    if (result.ok && stage) {
      const map = env.ctx.project.maps[stage.mapId];
      const frames: { label: string; image: string; crop: { x: number; y: number; w: number; h: number } }[] = [];
      if (map && env.render) {
        for (const frame of pickStageFrames(stage, 5)) {
          const { project: framed, crop } = stageFrameProject(env.ctx.project, stage, frame);
          const saved = env.ctx.project;
          try {
            env.ctx.project = framed; // render 는 그 순간의 ctx.project 를 그린다
            frames.push({ label: frame.label, image: await env.render(stage.mapId, crop.x, crop.y, crop.w, crop.h), crop });
          } catch { /* 그림 경로 없음 */ } finally { env.ctx.project = saved; }
        }
      }
      const critics: CriticVerdict[] = [];
      if (map && frames.length) {
        env.emit({ type: "execution_status", name: "v2.critic", ok: true, summary: `다른 눈(연출 비평가)이 컷신 장면 ${frames.length}장을 보는 중` });
        const notes = [
          ...(stage.letterbox ? ["the scene starts by sliding in cinematic letterbox bars and removes them at the end"] : []),
          ...stage.walks.map((w) => `${w.who} walks ${w.steps} cells from (${w.from.x},${w.from.y}) to (${w.goal.x},${w.goal.y})${w.onRoad ? `, ${w.onRoad} of them on road tiles` : ""}`),
          "after walking up, the two characters turn to face each other; each spoken line is shown in a dialogue box with the speaker's portrait",
          ...(stage.effects?.length ? ["these frames are plain map renders: screen tint, sprite silhouettes and camera moves are NOT drawn in them but do happen in the game", ...stage.effects] : []),
          ...(stageOpensBattle(env.ctx.project, stage.mapId, result.eventIds?.map((e) => e.eventId)) ? ["after the dialogue the scene starts a battle (the battle screen is a separate scene and is NOT drawn in these frames — do not report the fight as missing)"] : []),
        ];
        try {
          const ran = await critiqueStaging({ task, map: { id: map.id, name: map.name }, frames, notes, sideChat: env.sideChat, ...(env.signal ? { signal: env.signal } : {}) });
          session.criticCalls++; session.criticMs += ran.ms;
          critics.push(ran.verdict);
        } catch (error) {
          critics.push({ mapId: map.id, majors: [], problem: `연출 비평 호출 실패: ${error instanceof Error ? error.message : String(error)}` });
        }
      }
      const seen = mapIds.length ? await see(env, session, task, "content", mapIds, undefined, false) : undefined;
      const npcProblems = seen?.checks.filter((c) => !c.ok && (c.id === "npc-reachable" || c.id.startsWith("exit"))) ?? [];
      const stageBad = stage.checks.filter((c) => !c.ok);
      const majors = critics.reduce((n, v) => n + v.majors.length, 0);
      // 고친 횟수 = 같은 맵 컷신을 다시 부른 횟수(첫 짓기는 빼고). 첫 짓기를 세면 상한 1 에서 고치기가 한 번도 없었다(2026-10-25 G39).
      const rounds = session.content.filter((c) => c.verb === verb && (c.result as EventBuildResult).stage?.mapId === stage.mapId).length - 1;
      const clean = !stageBad.length && !npcProblems.length && !majors && !critics.some((v) => v.problem);
      session.stages.set(stage.mapId, { name: map?.name ?? stage.mapId, rounds, eventIds: result.eventIds?.map((e) => e.eventId), problems: clean ? [] : [
        ...stageBad.map((c) => `[무대 ${c.id}] ${c.detail}`),
        ...critics.flatMap((v) => v.majors.map((m) => `[연출 비평] ${m.what}${m.fix ? ` → ${m.fix}` : ""}`)),
      ] });
      const payload = {
        ok: true, summary: result.summary, warnings: result.warnings, missingArt: result.missingArt, eventIds: result.eventIds,
        machineChecks: [...stage.checks.map((c) => `[${c.id}] ${c.ok ? "통과" : "문제"} — ${c.detail}`), ...(npcProblems.length ? npcProblems.map((c) => c.detail) : ["사람·출입 검사 통과"])],
        critic: critics.map((v) => ({ mapId: v.mapId, score: v.score, majors: v.majors, ...(v.problem ? { problem: v.problem } : {}) })),
        round: rounds,
        next: clean ? "통과 — 무대 검사·연출 비평 major 0. 다른 요청 부분이 남았으면 이어서, 아니면 보고한다."
          : rounds >= V2_MAX_REPAIR_ROUNDS ? `고치기 상한(${V2_MAX_REPAIR_ROUNDS}번)에 닿았다 — 남은 문제를 보고한다.`
          : `Problems found — fix them in ONE more add_event call with redo:'${result.eventIds?.[0]?.eventId ?? "<scene event id>"}' (rewrites this scene in place; the people it stood up are reused). Change the spot words, appear where and beat order the problems point at. Cell numbers only where the critic gave a cell.`,
      };
      const shots: Seen = { checks: [...stage.checks], critics, images: frames.map((f) => ({ mapId: stage.mapId, dataUrl: f.image })) };
      return withImages(payload, shots.images.length ? shots : seen, 3);
    }
    const seen = mapIds.length ? await see(env, session, task, "content", mapIds, undefined, false) : undefined;
    const npcProblems = seen?.checks.filter((c) => !c.ok && (c.id === "npc-reachable" || c.id.startsWith("exit"))) ?? [];
    const zones = result.ok ? zoneStatusLines(env.ctx.project, mapIds, String(task ?? "")) : [];
    return withImages({ ok: result.ok, summary: result.summary, warnings: result.warnings, missingArt: result.missingArt, eventIds: result.eventIds, ...(zones.length ? { zones } : {}),
      ...(seen ? { machineChecks: npcProblems.length ? npcProblems.map((c) => c.detail) : "사람·출입 검사 통과" } : {}),
      next: result.ok ? (npcProblems.length ? "where 낱말이나 at 칸을 바꿔 다시 부른다." : "통과.")
        : "명세를 고쳐 다시 부르거나 못 하는 것을 보고한다." }, seen, 1);
  };
  // 청사진 먼저(2026-10-28): 게임 하나를 만드는 요청이면 짓기 전에 write_blueprint 로 목표·핵심 경로·엔딩을 쓴다.
  // 설계자가 따로 정해진 실행(비교 C: Argon 설계 + Flash 실행)은 설계자가 처음에 한 번 쓰고, 실행 모델은 그 청사진대로 짓는다.
  const needsBlueprint = buildsWholeGame(env.ctx.project, String(task ?? "")) && !env.ctx.project.gameBlueprint;
  const designer = needsBlueprint ? blueprintDesignerFromEnv() : undefined;
  const designed = designer && env.roleChat ? (() => {
    env.emit({ type: "execution_status", name: "v2.blueprint", ok: true, summary: `설계자(${designer.model})가 청사진을 쓰는 중` });
    return designBlueprint((messages, signal) => env.roleChat!(designer, messages, signal), String(task ?? ""), projectBrief(env.ctx.project, env.ctx.currentMapId), env.signal);
  })() : undefined;
  let designerNoted = false;
  const noteAssembly = (applied: string[]): void => {
    if (applied.length) env.emit({ type: "execution_status", name: "v2.assembly", ok: true, summary: `청사진 조립 기본값: ${applied.join(" · ")}` });
  };
  const blueprintGate = async (): Promise<{ ok: false; summary: string } | undefined> => {
    if (env.ctx.project.gameBlueprint || !buildsWholeGame(env.ctx.project, String(task ?? ""))) return undefined;
    if (designed) {
      const result = await designed;
      if ("blueprint" in result) {
        env.ctx.project.gameBlueprint = result.blueprint;
        noteAssembly(applyBlueprintAssembly(env.ctx.project));
        await env.checkpoint("write_blueprint");
        env.emit({ type: "execution_status", name: "v2.blueprint", ok: true, summary: `설계자 청사진 ${result.blueprint.steps.length}단계` });
        return { ok: false, summary: `설계자가 이 게임의 청사진을 썼다 — 이 명세는 짓지 않았다. 청사진의 장소·이벤트 이름 그대로 다시 부른다.\n${walkBlueprint(env.ctx.project).lines.join("\n")}\n${result.blueprint.steps.map((st) => `${st.id} 「${st.place}」 「${st.event}」: ${st.action} → ${st.gives}`).join("\n")}` };
      }
      if (!designerNoted) { designerNoted = true; env.emit({ type: "execution_status", name: "v2.blueprint", ok: false, summary: result.error }); }
    }
    return { ok: false, summary: "게임 하나를 만드는 요청이다 — 짓기 전에 write_blueprint 로 이 게임의 청사진(playerGoal·핵심 경로 steps·ending)을 먼저 쓴다. 그다음 청사진의 장소 이름 그대로 짓는다." };
  };
  // 청사진 경로 짓기(2026-10-28 mt2): 단계(place·event·needs·gives)와 엔딩에서 이벤트·조건·스위치·아이템·엔딩 호출을 함수가 짓는다.
  /** 싸움이 있어야 하는 게임인가 — declare_turn 의 전투 선언·장르 명시 필드만 본다(키워드 정규식 제거). */
  const BATTLE_GENRES = new Set(["adventure", "monster", "모험"]);
  const wantsBattle = (genre: string): boolean => {
    const intent = classifyRequest(String(task ?? ""), env.ctx.project);
    if (intent.combat.mentioned) return true;
    if (intent.turn.genre && BATTLE_GENRES.has(intent.turn.genre)) return true;
    return BATTLE_GENRES.has(genre.trim().toLowerCase());
  };
  const runBlueprintPath = (steps: readonly PathStepText[]) => {
    const result = buildBlueprintPath(run, steps);
    return result;
  };
  const hasTransferTo = (fromId: string, toId: string): boolean => {
    const walk = (node: unknown): boolean => Array.isArray(node) ? node.some(walk) : !!node && typeof node === "object" && (((node as { kind?: string; mapId?: string }).kind === "transfer" && (node as { mapId?: string }).mapId === toId) || Object.values(node).some(walk));
    return (env.ctx.project.maps[fromId]?.events ?? []).some((e) => walk(e.commands ?? []) || walk(e.pages ?? []));
  };
  // 부모 맵 ↔ 새로 지은 자식 장소 잇기(make_game 과 끝맺음 자동 짓기가 같이 쓴다): 실내는 마을 집 문, 던전은 입구, 바깥끼리는 가장자리, 못 하면 이동 칸.
  const linkChild = (parentMap: string, parentSpec: PlaceSpec | undefined, parentResult: PlaceBuildResult | undefined, spec: PlaceSpec, result: PlaceBuildResult, side?: "north" | "south" | "east" | "west", givenDoor?: { x: number; y: number; kit?: string }): string => {
    const notes: string[] = [];
    const childMap = result.mapIds[0]!;
        const pName = env.ctx.project.maps[parentMap]?.name ?? parentMap, cName = env.ctx.project.maps[childMap]?.name ?? childMap;
        if (hasTransferTo(parentMap, childMap)) return `${pName} ↔ ${cName}: 짓기에서 이어짐`;
        const usedDoors = new Set<string>((env.ctx.project.maps[parentMap]?.events ?? []).map((e) => `${e.x},${e.y + 1}`));
        let linked = false;
        if (isInside(spec) && result.entrance) {
          // 실내가 2~3칸 폭 출구 틈을 가지면 create_transfer_pair 에 width/height 를 명시해 전 칸이 1:1로 이어지게 한다.
          const childEnd = (() => {
            const cm = env.ctx.project.maps[childMap];
            const sp = cm ? detectContiguousOpeningSpan(env.ctx.project, cm, result.entrance!) : null;
            return sp
              ? { mapId: childMap, x: sp.x, y: sp.y, ...(sp.width > 1 ? { width: sp.width } : {}), ...(sp.height > 1 ? { height: sp.height } : {}) }
              : { mapId: childMap, x: result.entrance!.x, y: result.entrance!.y };
          })();
          const door = givenDoor ?? pickDoor(villageDoors(parentResult ?? ({ state: undefined } as unknown as PlaceBuildResult)), spec.name, usedDoors, env.ctx.project.maps[parentMap]!);
          // 땅 밑이라고 적힌 방(종류의 below)은 바깥에서 내려가는 길로 들어간다 — 그 방 건물의 문 곁에 해치를 얹는다. 그런 키트가 없으면 아래 건물 문.
          const beforeDown = env.ctx.project;
          const down = parseWorldStyle(spec.style)?.kind.below && !!parentSpec && isOutdoor(parentSpec) ? stampWayDown(run, parentMap, door) : undefined;
          if (down) {
            const r = run.call("create_transfer_pair", { a: { mapId: parentMap, x: down.x, y: down.y }, b: childEnd });
            linked = r.ok && hasTransferTo(parentMap, childMap);
            if (linked) notes.push(`${pName} ${down.note} ↔ ${cName}`);
            else env.ctx.project = beforeDown;
          }
          if (linked) { /* 내려가는 길로 이었다 */ } else if (door) {
            const r = run.call("create_transfer_pair", { a: { mapId: parentMap, x: door.x, y: door.y, doorAt: { x: door.x, y: door.y - 1 } }, b: childEnd });
            linked = r.ok; notes.push(r.ok ? `${pName} 집 문(${door.x},${door.y - 1}${door.kit ? ` ${door.kit}` : ""}) ↔ ${cName}` : `${pName} 집 문 잇기 실패: ${r.summary.slice(0, 160)}`);
          } else {
            // 지은 결과의 집 문 목록이 없으면(모델이 지은 부모 맵) 그 맵의 문 그림·계단·길 끝, 없으면 칩셋 문을 벽에 깔아 그 앞으로.
            // 방에서 방으로: 그 방의 쓰지 않은 계단 그림(위·아래층일 때), 없으면 칩셋의 벽 문 키트를 뒷벽에 걸고(place/wallDoors), 그것도 없으면 계단 키트를 벽 앞에 찍는다(place/stairLinks) — 맨바닥 이동 칸으로 잇지 않는다.
            // 벽 문 조각이 있는 방 키트(손 도트 실내)의 같은 층 방끼리는 끝맺음이 벽에 문을 낸다(door-floor-transfers) — 계단은 위·아래층이거나 문 조각이 없는 방(구성기 방)에만.
            const roomParent = !!parentSpec && isInside(parentSpec);
            const way = stairWay(cName, pName);
            const byStairs = roomParent && (!!way || !kitOf(env.ctx.project, env.ctx.project.maps[parentMap]!));
            const spot = pickTransferSpot(run, parentMap, { side: side ?? "north", outdoor: !!parentSpec && isOutdoor(parentSpec), otherName: cName, buildingDoor: isInside(spec), ...(byStairs ? { vertical: true } : {}) });
            const before = env.ctx.project;
            // 칩셋에 벽 문 키트(place/wallDoors — 예: sp-room-door)가 있으면 뒷벽에 걸고, 없으면 손 도트 실내는 끝맺음이 방 키트의 문을 낸다.
            const wallDoor = !spot && roomParent ? hangWallDoor(run, parentMap) : undefined;
            if (wallDoor) {
              const { note, ...a } = wallDoor;
              const r = run.call("create_transfer_pair", { a: { mapId: parentMap, ...a }, b: childEnd });
              linked = r.ok && hasTransferTo(parentMap, childMap);
              if (linked) notes.push(`${pName} ${note} ↔ ${cName}`);
              else env.ctx.project = before;
            }
            const stairs = !spot && !linked && byStairs ? stampRoomStairs(run, parentMap, way) : undefined;
            if (linked) { /* 벽 문으로 이었다 */ } else if (spot) {
              const { note, ...a } = spot;
              const r = run.call("create_transfer_pair", { a: { mapId: parentMap, ...a }, b: childEnd });
              linked = r.ok; notes.push(r.ok ? `${pName} ${note} ↔ ${cName}` : `${pName} ${note} 잇기 실패: ${r.summary.slice(0, 160)}`);
            } else if (stairs) {
              const r = run.call("create_transfer_pair", { a: { mapId: parentMap, x: stairs.x, y: stairs.y }, b: childEnd });
              linked = r.ok && hasTransferTo(parentMap, childMap);
              if (linked) notes.push(`${pName} ${stairs.note} ↔ ${cName}`);
              else env.ctx.project = before;
            }
          }
        } else if (spec.type === "dungeon" || spec.type === "cave") {
          // 던전: 부모 맵의 걸어 닿는 칸 ↔ 던전 입구 계단(자리표시 출구가 있으면 그것을 바꾼다).
          // 문 자리는 정본 하나(transferSpot.dungeonGateSpot = dungeonLinkTools.pickDungeonGateSpot): 갱구가 맞는 길 곁 칸 → 갱구 자리 → 가장자리 길 끝 → 가장자리.
          // 못 찾으면 예전처럼 걸어 닿는 가장자리 칸.
          const pm = env.ctx.project.maps[parentMap]!;
          const gate = dungeonGateSpot(env.ctx.project, pm, side ?? "north");
          const at = gate ? { x: gate.x, y: gate.y } : edgeCell(env.ctx.project, pm, side ?? "north");
          const r = at ? run.call("link_world_entrance", { worldMapId: parentMap, links: [{ x: at.x, y: at.y, toMapId: childMap }] }) : undefined;
          linked = !!r?.ok && hasTransferTo(parentMap, childMap);
          if (linked) notes.push(`${pName}(${at!.x},${at!.y}) ↔ ${cName} 입구`);
        } else if (isOutdoor(spec) && !!parentSpec && isOutdoor(parentSpec)) {
          // 바깥끼리는 가장자리로 잇는다 — 그 변이 막혔으면(물·절벽) 다른 변을 차례로 해 본다. 다 안 되면 아래 이동 칸(집 문 그림이 바깥 맵 사이 문이 되지 않게 먼저 변을 다 쓴다).
          const first = side ?? "north";
          // 길이 맵 끝에 닿는 자리끼리 먼저 — 가장자리 한가운데는 길도 문도 없는 맨땅일 때가 많다.
          const cellOn = (entrance: PlaceBuildResult["entrance"], mapId: string) => (entrance && entrance.mapId === mapId ? { x: entrance.x, y: entrance.y } : undefined);
          const viaRoads = linkAtRoadMouths(run, parentMap, childMap, first, {
            parent: cellOn(parentResult?.entrance, parentMap), child: cellOn(result.entrance, childMap),
            parentDoors: parentResult ? villageDoors(parentResult) : [], childDoors: villageDoors(result),
          });
          if (viaRoads?.ok) { linked = true; notes.push(viaRoads.note); }
          for (const dir of linked ? [] : [first, ...LINK_SIDES.filter((d) => d !== first)]) {
            const r = run.call("link_maps", { from: { mapId: parentMap, exit: { side: dir } }, to: { mapId: childMap, entry: { side: oppositeSide(dir) } } });
            if (!r.ok) continue;
            linked = true; notes.push(`${pName} ${dir} 가장자리 ↔ ${cName}`);
            break;
          }
        }
        if (!linked) {
          // 대신 걸어 닿는 칸끼리 문을 둔다(그림 없는 이동 칸) — 못 이은 채 두지 않는다.
          // 문 그림·계단·길 끝을 먼저 고르고(없으면 칩셋 문을 벽에 깐다), 그래도 없을 때만 그림 없는 가장자리 칸.
          const dir = side ?? "north";
          const spotA = pickTransferSpot(run, parentMap, { side: dir, outdoor: !parentSpec || isOutdoor(parentSpec), otherName: cName, buildingDoor: isInside(spec) });
          const a = spotA ? { x: spotA.x, y: spotA.y, ...(spotA.doorAt ? { doorAt: spotA.doorAt } : {}) } : edgeCell(env.ctx.project, env.ctx.project.maps[parentMap]!, dir);
          // 바깥 맵의 «들어서는 칸» 은 맵 한가운데일 수 있다(구성기의 시작 칸) — 그 칸을 문으로 쓰면 열린 길 위에 돌아가는 칸이 선다. 맵 가장자리에 닿을 때만 쓴다.
          const cm = env.ctx.project.maps[childMap]!;
          const given = result.entrance && result.entrance.mapId === childMap && (!isOutdoor(spec) || result.entrance.x === 0 || result.entrance.y === 0 || result.entrance.x === cm.width - 1 || result.entrance.y === cm.height - 1) ? result.entrance : undefined;
          const spotB = given ? undefined : pickTransferSpot(run, childMap, { side: oppositeSide(dir), outdoor: isOutdoor(spec), otherName: pName, buildingDoor: !!parentSpec && isInside(parentSpec) });
          const b = given ? { x: given.x, y: given.y } : spotB ? { x: spotB.x, y: spotB.y, ...(spotB.doorAt ? { doorAt: spotB.doorAt } : {}) } : edgeCell(env.ctx.project, env.ctx.project.maps[childMap]!, oppositeSide(dir));
          const r = a && b ? run.call("create_transfer_pair", { a: { mapId: parentMap, ...a }, b: { mapId: childMap, ...b } }) : undefined;
          const how = [spotA?.note, spotB?.note].filter(Boolean).join(" · ");
          if (r?.ok) notes.push(`${pName}(${a!.x},${a!.y}) ↔ ${cName}(${b!.x},${b!.y}) — ${how || "문 그림 없이 이동 칸으로 이었다"}`);
          else notes.push(`${pName} ↔ ${cName}: 잇지 못했다(${r?.summary.slice(0, 120) ?? "걸어 닿는 칸이 없다"})`);
        }
    return notes.join(" / ");
  };
  return { env, session, task, run, localizeNewPlace, requestWorld, freshStart, lean, interiorCardShown, showInteriorCard, specShown, showSpecs, withSpecText, specGate, styleGate, outsideBuilt, noteLayoutPlace, finishPlace, finishContent, designed, noteAssembly, blueprintGate, wantsBattle, runBlueprintPath, linkChild };
}

export type VerbContext = ReturnType<typeof makeVerbContext>;
