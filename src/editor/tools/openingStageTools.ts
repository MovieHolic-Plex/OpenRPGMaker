// 엔진 무대 오프닝 저작 — 오프닝의 인물 움직임을 그림 레이어가 아니라 실제 맵 위의 엔진으로 연출한다.
// 오너 2026-11-05: 「오프닝 만들 때, 캐릭들이 움직이는 걸 넣는 건 좋은데, 게임 엔진을 너무 무시하는데」.
// 무대 = system.opening.stage(src/project/openingStage.ts). 새 게임이 무대 맵의 그 칸에서 열리고, 무대 컷신(자동 실행·한 번·건너뛰기 가능)이
// 맵의 조명·날씨·BGM 그대로 인물을 이동 경로로 걷게 하며, 끝(건너뛰기로도)은 프로젝트 시작 위치로 옮긴다.
import { clearOpeningStageCommand } from "@/project/openingStage";
import { defaultOpeningSequence } from "@/project/defaults/defaultOpeningSequence";
import { inBounds, isPassable } from "@/project/collision";
import { compileCutscene, type CutsceneBeat } from "@/editor/cutscene";
import { resolveWhere } from "@/ai/v2/place/where";
import { BLUEPRINT_OPENING_SHOT_PREFIX } from "./blueprintOpening";
import { EVENT_TOOLS } from "./eventTools";
import { requireMap } from "./mapHelpers";
import { CUTSCENE_BEAT_SCHEMA } from "./schemaShapes";
import { ToolError, type ToolDefinition, type ToolExecResult } from "./types";

const SCRIPT_CUTSCENE = EVENT_TOOLS.find((tool) => tool.name === "script_cutscene");

const authorOpeningStage: ToolDefinition = {
  name: "author_opening_stage",
  description:
    "게임 오프닝을 «실제 맵 위 엔진 연출»로 만든다 — 인물이 움직이는 오프닝은 이것이 기본이다. 그림 레이어로 걷는 캐릭터(place_opening_charset_actor·animatic walk)를 만들지 말고 이 도구를 쓴다. " +
    "새 게임을 누르면 (그림 장면 system.opening.scenes 가 있으면 그 뒤에) mapId 의 x,y 에서 게임이 시작되고, beats 컷신이 자동으로 한 번 재생된 뒤 프로젝트 시작 위치(startMapId·startPos)로 옮긴다. Esc 로 건너뛰어도 옮긴다. " +
    "beats 는 script_cutscene 과 같다(자막 say 가 있으면 letterbox 는 쓰지 않는다) — look{target:'player',alpha:0}(주인공 숨기기; 도구가 맨 앞에 자동으로 넣는다), camera{mode:'pan',x,y,durationMs}, moveActor{eventId,moves|route}(맵 NPC 가 이동 경로로 걷는다), approach, weather, particles{preset:'petals'}, emote, say{context:'narration',text}(자막처럼 쓰는 내레이션), fade, wait, parallel. " +
    "걷는 사람은 맵에 이벤트로 먼저 둔다(place_npc·upsert_event, 그래픽=캐릭터셋). 그 맵의 다른 자동·병렬 이벤트는 오프닝 동안 멈춘다(본편 도입 컷신과 겹치지 않는다). " +
    "그림 장면은 엔진이 못 보여 주는 것(큰 흉상·클로즈업 CG·제목 카드)만 set_opening/create_opening_animatic_shot 으로 남긴다. 끝나면 preview_cutscene 으로 확인한다.",
  mode: "write",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string", description: "무대 맵(실제 게임 맵 — 거리·마을·역)." },
      x: { type: "integer", description: "무대에서 게임이 열리는 칸(주인공은 숨겨지지만 카메라의 출발점). 걸을 수 있는 칸. x,y 를 생략하면 도구가 고른다 — 시작 맵이면 시작 위치, 다른 맵이면 맵 가운데에서 가장 가까운 걸을 수 있는 빈 칸." },
      y: { type: "integer" },
      eventId: { type: "string", description: "무대 컷신 이벤트 id. 생략하면 ev_opening_stage." },
      beats: { type: "array", description: "CutsceneBeat[] — script_cutscene 과 같은 비트.", items: CUTSCENE_BEAT_SCHEMA },
      skippable: { type: "boolean", description: "기본 true(Esc 두 번으로 건너뛰기)." },
    },
    required: ["mapId", "beats"],
  },
  run(draft, args): ToolExecResult {
    if (!SCRIPT_CUTSCENE) throw new ToolError("script_cutscene 도구를 찾지 못했습니다.", { code: "tool-missing" });
    const map = requireMap(draft, args.mapId as string);
    const startMap = draft.maps[draft.startMapId];
    if (!startMap) throw new ToolError("프로젝트 시작 맵이 없습니다 — 무대가 끝난 뒤 옮길 곳이 필요합니다.", { code: "opening-stage-invalid" });
    // 시작 좌표가 맵 밖이거나 통행 불가 타일일 때만 가장 가까운 통행 가능 칸으로 보정해 커밋 거부 루프를 막는다.
    if (!inBounds(startMap, draft.startPos.x, draft.startPos.y) || !isPassable(draft, startMap, draft.startPos.x, draft.startPos.y)) {
      const dest = resolveWhere(draft, startMap, undefined, { at: { x: draft.startPos.x, y: draft.startPos.y } }).cell;
      if (inBounds(startMap, dest.x, dest.y) && isPassable(draft, startMap, dest.x, dest.y)) {
        draft.startPos = { x: dest.x, y: dest.y };
      }
    }
    // 칸을 안 주면 도구가 고른다(좌표를 얻으려고 맵을 다시 읽는 호출을 없앤다): 시작 맵이면 시작 위치, 아니면 맵 가운데에서 가까운 빈 칸.
    const given = args.x !== undefined && args.y !== undefined;
    const picked = given ? undefined : map.id === draft.startMapId ? draft.startPos
      : resolveWhere(draft, map, undefined, { at: { x: Math.floor(map.width / 2), y: Math.floor(map.height / 2) } }).cell;
    const x = Math.trunc(Number(picked?.x ?? args.x)), y = Math.trunc(Number(picked?.y ?? args.y));
    if (!Number.isInteger(x) || !Number.isInteger(y) || x < 0 || y < 0 || x >= map.width || y >= map.height) {
      throw new ToolError(`무대 칸 (${args.x},${args.y}) 이 맵 ${map.id}(${map.width}×${map.height}) 밖입니다.`, { code: "opening-stage-invalid", mapId: map.id });
    }
    if (!Array.isArray(args.beats) || args.beats.length === 0) throw new ToolError("beats 가 비었습니다 — 무대에서 무엇이 움직이는지 비트로 적으세요.", { code: "opening-stage-invalid" });
    const eventId = typeof args.eventId === "string" && args.eventId.trim() ? args.eventId.trim() : "ev_opening_stage";
    // 다시 지을 때 예전 무대 이벤트를 걷어 낸다 — 남으면 본편에서 그 맵에 들어서는 순간 자동 실행되어 시작 위치로 되돌려 보낸다.
    const previous = draft.system.opening?.stage;
    if (previous && (previous.mapId !== map.id || previous.eventId !== eventId)) {
      const oldMap = draft.maps[previous.mapId];
      if (oldMap) oldMap.events = oldMap.events.filter((event) => event.id !== previous.eventId);
    }
    const authored = (args.beats as CutsceneBeat[]).filter((beat) => beat?.kind !== "transfer");
    // 레터박스 속 대사는 대화창을 띠 위로 밀어 올려 화면을 가린다(린트 scene-letterbox-dialogue, 첫사랑 r9 오너 지적). 무대에 대사·자막이 있으면 막는다.
    if (authored.some((beat) => beat?.kind === "letterbox" && beat.show !== false) && authored.some((beat) => beat?.kind === "say")) {
      throw new ToolError("무대에 대사·자막(say)이 있으면 레터박스를 켜지 마세요 — 대화창이 띠를 피해 올라가 화면을 가립니다. letterbox 비트를 빼고 페이드·카메라로 연출하세요.", { code: "opening-stage-invalid" });
    }
    const hidesPlayer = authored.some((beat) => beat?.kind === "look" && (beat.target === "player" || beat.target === undefined) && typeof beat.alpha === "number" && beat.alpha <= 0.05);
    const beats: CutsceneBeat[] = [
      ...(hidesPlayer ? [] : [{ kind: "look", target: "player", alpha: 0 } as CutsceneBeat]),
      ...authored,
      { kind: "transfer", mapId: draft.startMapId, x: draft.startPos.x, y: draft.startPos.y, facing: "retain", fade: "black" },
    ];
    const cut = SCRIPT_CUTSCENE.run(draft, { mapId: map.id, eventId, x, y, trigger: "auto", once: true, skippable: args.skippable !== false, beats });
    // 무대 표 내리기는 건너뛰기 착지 뒤(맵 이동 바로 앞)에 둔다 — 건너뛰어도 표가 남아 무대 맵의 다른 이벤트가 영영 멈추는 일이 없게.
    const event = map.events.find((entry) => entry.id === eventId);
    const page = event?.pages?.find((entry) => entry.name === "컷신");
    const transferIndex = page ? page.commands.map((command) => command.kind).lastIndexOf("transfer") : -1;
    if (!page || transferIndex < 0) throw new ToolError("무대 컷신을 만들지 못했습니다(맵 이동 줄 없음).", { code: "opening-stage-invalid", mapId: map.id });
    // 주인공 모습 되돌리기(look reset)도 여기 둔다 — 세션에 남는 상태라 건너뛰기로 head 를 건너면 숨은 채 본편이 시작됐다.
    // 무대가 모습을 바꾼 대상(주인공·숨긴 행인 등)을 모두 되돌린다.
    const lookTargets = new Map<string, CutsceneBeat>([["player", { kind: "look", target: "player", reset: true }]]);
    for (const beat of authored) if (beat?.kind === "look") {
      const id = (beat.eventId ?? beat.target ?? "player").trim() || "player";
      if (!lookTargets.has(id) && id !== "this-event") lookTargets.set(id, { kind: "look", ...(id === "player" ? { target: "player" } : { eventId: id }), reset: true } as CutsceneBeat);
    }
    const reset = [...lookTargets.values()].flatMap((beat) => compileCutscene([beat]).filter((command) => command.kind === "m2Command").slice(0, 1));
    page.commands.splice(transferIndex, 0, clearOpeningStageCommand(map.id, eventId), ...reset);
    // 맵 이벤트는 장소 이동에서 끝난다 — 이동 뒤의 명령(컷신 끝 표시 등)은 돌지 않고 린트 scene-commands-after-transfer 를 낸다.
    // 컷신 제어는 이벤트가 끝날 때 엔진이 풀어 준다(releaseCutsceneControlForOwner). 끝 이동 뒤는 비운다.
    const lastTransfer = page.commands.map((command) => command.kind).lastIndexOf("transfer");
    page.commands.splice(lastTransfer + 1);
    const opening = draft.system.opening ?? { enabled: true, skippable: true, scenes: [] };
    // 끝맺음이 스스로 깐 맵 조각 장면(bp-open-*)과 프로젝트 공장 기본 왕국 오프닝 장면만 걷어내고, 사용자가 덧붙인 글·타이틀·그림 장면은 보존한다.
    const sceneSig = (sc: (typeof opening.scenes)[number]): string =>
      JSON.stringify([sc.kind, "resourceId" in sc ? sc.resourceId ?? null : null, sc.narration ?? ""]);
    const candidateTitles = new Set<string>([
      "새 프로젝트",
      "새 게임",
      ...(draft.meta?.title ? [draft.meta.title] : []),
      ...(draft.system?.titleScreen?.title ? [draft.system.titleScreen.title] : []),
    ]);
    const factorySceneSigs = new Set<string>();
    for (const t of candidateTitles) {
      for (const sc of defaultOpeningSequence(t).scenes) factorySceneSigs.add(sceneSig(sc));
    }
    const scenes = opening.scenes.filter((scene) =>
      !String(scene.id ?? "").startsWith(BLUEPRINT_OPENING_SHOT_PREFIX)
      && !(scene as { isDefault?: boolean }).isDefault
      && !factorySceneSigs.has(sceneSig(scene)));
    const replaced = opening.scenes.length - scenes.length;
    draft.system.opening = { ...opening, scenes, enabled: true, stage: { mapId: map.id, x, y, eventId } };
    delete draft.meta.oprnOpeningBook;
    return {
      summary: `엔진 무대 오프닝 — ${map.name}(${x},${y}) 에서 컷신 '${eventId}' 재생 후 시작 위치(${draft.startMapId} ${draft.startPos.x},${draft.startPos.y})로 이동. 그림 장면 ${draft.system.opening.scenes.length}개가 앞에 남아 있다.${replaced ? ` Replaced the automatic map-still opening (${replaced} scenes).` : ""}${picked ? ` Stage cell picked by the tool: (${x},${y}).` : ""}`,
      data: { mapId: map.id, x, y, eventId, pictureScenes: draft.system.opening.scenes.length, replacedDefaultScenes: replaced, ...(cut.data as object | undefined) },
      ...(cut.warnings && cut.warnings.length > 0 ? { warnings: cut.warnings } : {}),
    };
  },
};

export const OPENING_STAGE_TOOLS: readonly ToolDefinition[] = [authorOpeningStage];
