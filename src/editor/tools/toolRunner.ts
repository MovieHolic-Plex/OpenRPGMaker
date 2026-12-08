import { stripResourceSearchIdPrefixes } from "./resourceSearchIdArgs";
import { assistantInventedPortraitError } from "@/editor/assistantPortraitPolicy";
import { DB_UPSERT_TOOLS, afterDbUpsert, beforeDbUpsert } from "./dbUpsertEnvelope";
import { NOT_IN_RECORD, changesStored, storedAt, storedRecordFor } from "./dbRecordStored";
import { adoptBuiltMapAsStart, seedMapPlacementNote } from "./startOnBuiltMap";
import { DEADLINE_ENDING_COMMON_EVENT_ID, syncHeroineDeadline } from "@/project/deadlineEnding";
import { normalizePlaceToolArgs } from "./spatialPlaceContract";
// editor/tools/toolRunner.ts
// 툴 실행기. runTool(ctx, name, args, {dryRun}) → ToolResult.
// - 인자를 JSON Schema로 최소 검증.
// - 읽기 툴: project를 읽기만 하고 data 반환.
// - 쓰기 툴: draft(구조적 복제)에 적용 → diff 요약 → commitChangeset(projectLint 게이트).
//   차단 error가 있으면 반영 거부(ok:false). cluster-rule hard error는 issues로 보고하되 통과한다.
//   dryRun이면 통과해도 ctx.project를 갱신하지 않는다.

import type { LintIssue } from "@/project/lint/projectLint";
import type { Project } from "@/project/types";
import { tilesetFamily } from "@/project/tilesetFamily";
import { markMonsterGenre, monsterMarkerTool } from "@/project/genreLock";
import { withGraphicResolveProject } from "./eventCompile";
import { withKitLook } from "@/project/kitLook";
import { projectTilesetLook, settleProjectLook } from "@/project/tilesetLook";
import { pruneBeodeulGrassGrain } from "./beodeulGrassGrain";
import { guardWholeRecordRewrite } from "./assistantRewriteGuard";
import { familyBaselineMap } from "@/project/tilesetBaseline";
import { beginSpatialToolProposal, sealSpatialToolProposal } from "./spatialToolState";
import { verifyPostTilePlacement } from "@/project/lint/postTileVerify";
import { newScenePolishIssues } from "@/project/lint/scenePolishLint";
import { compactMapLayers, EXTRA_LAYER_KEYS, hasExtraLayers } from "@/project/mapLayers";
import { formatTreePairRepairSummary, repairTreePairsOnMap } from "@/project/lint/repairTreePairs";
import { resolveForestCanopyReplacementExemptTileIds } from "./forestComposition";
import { commitChangeset, createDraft, finishDraftMaps, finishDraftTilesets, readOnlyProjectView, shareUnchangedTilesets, summarizeChanges, tileBuffersDiffer, tileChangedMapIds } from "./changeset";
import { readTileset } from "@/project/lazyTilesetRead";
import { normalizeArgsForSchema, validateArgs } from "./jsonSchema";
import { applyArgAliases, describeArgError } from "./argRepair";
import { isParallelWrapperToolName, PARALLEL_WRAPPER_REJECTION_HINT } from "@/ai/parallelToolCallUnpack";
import { getTool } from "./toolRegistry";
import { formatTerrainFrameViolations, terrainFrameViolations } from "@/project/terrainFrame";
import { ToolError, withActiveToolLockRegion, withToolRunFlags, type JsonSchema, type ToolContext, type ToolDefinition, type ToolResult } from "./types";
import { LIFE_SIM_ENABLED } from "../../../electron/shared/lifeSim";
import { lifeRecordCollectionsChanged, lifeSimWriteRefusal } from "./lifeSimClosure";
import { settleStepPages } from "@/project/blueprintStepPages";
import { commitCarried, hasCarriedWrites, settleCarriedWrites } from "./keptWrites";
import { assertHouseProtection, captureHouseProtection, newlyBuiltHouseSnapshots, type HouseSnapshot } from "./houseProtection";

export interface RunToolOptions {
  readonly dryRun?: boolean;
  /**
   * false 면 프로젝트를 바꾸지 않는 조언 단계(변경 요약 diff, 장면 다듬기 scene-* 경고)를 건너뛴다. 기본 true.
   * 결과를 읽지 않고 프로젝트만 쓰는 데모 굽기용이다(2026-11-25 dev-bottlenecks 프로파일: chrono-bell 굽기 940초 중
   * newScenePolishIssues 169초·summarizeChanges 41초). 커밋 거부 검사(commitChangeset)는 그대로 돈다.
   */
  readonly advisory?: boolean;
  /**
   * false 면 매 도구 호출마다의 전체 projectLint 검사를 건너뛴다(assertSpatialToolChange 는 그대로 돈다). 기본 true.
   * 수백 회 연속 도구를 부르는 데모 굽기용 — 데모 빌더 끝에서 serialize/deserialize·검증이 전체 프로젝트를 검사한다.
   */
  readonly commitLint?: boolean;
  /**
   * true 면 `createDraft` 가 도구가 실제로 읽는 맵만 지연 복제하고, 건드리지 않은 맵은 원본 참조를 공유한다.
   * 호출자가 커밋 뒤 이전 `project` 를 즉시 폐기하는 데모 굽기(`assistantRun: false`) 전용. 기본 false.
   */
  readonly shareUnchangedMaps?: boolean;
}

/**
 * 사용자가 올린 타일셋을 쓰던 기존 맵의 칩셋을 도구가 말없이 바꾸면 거부한다.
 * 실측(2026-09-25): Rasak 얼음 동굴 요청에 조수가 run_dungeon_room_pipeline 을 불러 맵이
 * easyrpg_chipset_dungeon 으로 바뀌었고, 사용자 타일셋과 그 참고문서는 한 번도 쓰이지 않았다.
 * 칩셋을 일부러 바꾸는 호출은 인자에 새 tilesetId 를 적으므로 통과한다.
 * 프로젝트를 통째로 되돌리거나 갈아 끼우는 도구는 ToolDefinition.allowsTilesetChange 로 빠진다(호출부에서 거른다).
 */
function rejectUploadedTilesetSwap(before: Project, draft: Project, name: string, args: Record<string, unknown>): void {
  for (const [id, previous] of Object.entries(before.maps)) {
    const next = draft.maps[id];
    if (!next || next.tilesetId === previous.tilesetId) continue;
    const tileset = readTileset(before.tilesets, previous.tilesetId);
    if (tileset?.image.type !== "uploaded" || args.tilesetId === next.tilesetId) continue;
    throw new ToolError(
      `맵 ${id} 은 업로드 타일셋 「${tileset.name}」(${tileset.id}) 을 쓴다 — ${name} 이 칩셋을 ${next.tilesetId} 로 바꾸므로 거부했다. `
      + `이 타일셋의 참고문서(list_tileset_references)를 읽고 paint_tiles·stamp_layer_block 으로 직접 깔아라. 칩셋을 정말 바꾸려면 tilesetId 를 명시하라.`,
      { code: "uploaded-tileset-replaced", mapId: id },
    );
  }
}


/**
 * 게임 열쇠(ctx.lookKey)와 첫 맵 겉모습(projectTilesetLook)을 동기 도구 실행 구간에만 연다.
 * 구형 모델용 장르·몬스터·사람칩 카탈로그 차단 가드는 2026-11-29 부로 deprecated 및 제거됐다.
 */
function withToolLook<T>(ctx: ToolContext, project: Project, run: () => T): T {
  const pending = new Map<string, ReturnType<typeof projectTilesetLook>>();
  // 드래그 영역 잠금(ctx.lockRegion) 실행은 기존 겉모습만 읽고, 빈 맵 첫 편집이라고 공유 타일셋의 새 겉모습을 즉흥 확정하지 않는다.
  const lookOf = (tilesetId: string) => {
    if (!pending.has(tilesetId)) pending.set(tilesetId, projectTilesetLook(project, tilesetId, ctx.lockRegion ? undefined : ctx.lookKey, ctx.lookTaken));
    return pending.get(tilesetId);
  };
  return withKitLook(ctx.assistantRun ? ctx.lookKey : undefined, run, lookOf);
}

/**
 * tilesetId 없이 불린 create_map 류 도구에 지금 보는 맵의 칩셋을 채운다(ToolDefinition.defaultTilesetId 주석).
 * 도구 기본값이 지금 보는 맵과 같은 계열이면 그대로 둔다.
 */
function argsWithCurrentMapTileset(ctx: ToolContext, tool: ToolDefinition, args: Record<string, unknown>): Record<string, unknown> {
  if (tool.fillsCurrentMapId && ctx.currentMapId && !(typeof args.mapId === "string" && args.mapId.trim().length > 0)) {
    args = { ...args, mapId: ctx.currentMapId };
  }
  if (tool.fillsCurrentMapIdAs && ctx.currentMapId && args[tool.fillsCurrentMapIdAs] === undefined) {
    args = { ...args, [tool.fillsCurrentMapIdAs]: ctx.currentMapId };
  }
  if (!tool.defaultTilesetId || !ctx.currentMapId) return args;
  // themeScene 은 자기 칩셋을 정한다 — 보는 맵의 칩셋을 덮어 넣지 않는다(계열이 다르면 실행기 계열 검사가 사용자에게 묻게 한다).
  if (typeof args.themeScene === "string" && args.themeScene.trim().length > 0) return args;
  if (typeof args.tilesetId === "string" && args.tilesetId.trim().length > 0) return args;
  const viewed = ctx.project.maps[ctx.currentMapId];
  const currentMap = viewed ? familyBaselineMap(ctx.project, viewed) : undefined;   // 빈 시작 맵·세계 지도는 채울 칩셋의 기준이 아니다
  if (!currentMap || !ctx.project.tilesets[currentMap.tilesetId]) return args;
  const own = tool.defaultTilesetId(ctx.project);
  if (tilesetFamily(ctx.project, own) === tilesetFamily(ctx.project, currentMap.tilesetId)) return args;
  return { ...args, tilesetId: currentMap.tilesetId };
}

/**
 * 2·4층·그림자가 모두 비면 키를 뺀다(옛 맵 모양으로). setLower 처럼 여러 도구가 공유하는 헬퍼가 칸을 비우므로
 * 도구마다가 아니라 실행기에서 한 번 정리한다. 선택 칸이 있는 맵만 훑는다 — 옛 맵은 비용 없음.
 * 이 도구가 건드린 맵만 정리한다: 새 맵, 칸이 바뀐 맵, 이번에 선택 칸 키가 새로 생긴 맵(썼다가 다 비운 경우 —
 * tileBuffersDiffer 는 없는 칸 = 빈칸으로 봐서 같다고 한다). 손대지 않은 맵의 빈 배열은 그대로 둔다 —
 * 지우면 event_command_assist 의 "명령 외의 변경" 비교와 맵 단위 되돌리기 스냅샷이 어긋난다.
 */
function compactTouchedMapLayers(before: Project, draft: Project): void {
  for (const [id, map] of Object.entries(draft.maps)) {
    const previous = before.maps[id];
    if (previous === map) continue;
    if (!hasExtraLayers(map)) continue;
    const touched = !previous
      || EXTRA_LAYER_KEYS.some((key) => map[key] !== undefined && previous[key] === undefined)
      || tileBuffersDiffer(previous, map);
    // 풀 결(버들항 겉모습 grain)은 풀 바닥의 한 부분 — 이 도구가 바닥을 길·밭·물로 바꿔 쓴 칸의 결을 걷는다(beodeulGrassGrain.ts)
    if (touched) { pruneBeodeulGrassGrain(draft, map); compactMapLayers(map); }
  }
}

function safeScenePolish(before: Project, after: Project): LintIssue[] {
  try { return newScenePolishIssues(before, after); } catch { return []; }
}

/**
 * 커밋 거부 요약에 첫 위반 사유를 싣는다. 예전에는 어느 lint 가 터졌든 `'<tool>' 커밋 거부(무결성 오류)`
 * 로 고정이라 DB AI 바·채팅 로그·모델 응답 어디에도 이유가 보이지 않았다(issues 에만 있었다 —
 * 2026-09-03 실측: `skill does not exist: skill_0001` 을 알아내려면 하네스를 뒤져야 했다).
 * 접두어는 그대로 둔다(기존 테스트·진단이 `커밋 거부` 로 잡는다).
 */
function commitRejectionSummary(name: string, blocking: readonly LintIssue[]): string {
  const base = `'${name}' 커밋 거부(무결성 오류)`;
  const head = blocking[0]?.message.split("\n")[0]?.trim();
  if (!head) return base;
  const clipped = head.length > 160 ? `${head.slice(0, 159)}…` : head;
  const rest = blocking.length - 1;
  return `${base} — ${clipped}${rest > 0 ? ` (+${rest}건)` : ""}`;
}

function issueFromError(cause: unknown): LintIssue {
  if (cause instanceof ToolError) {
    return { severity: "error", code: cause.code, mapId: cause.mapId, x: cause.x, y: cause.y, message: cause.message };
  }
  return { severity: "error", code: "tool-exception", message: cause instanceof Error ? cause.message : String(cause) };
}

// 실패 요약에 원인 한 줄을 포함한다 — 감사 로그만 보고도 원인을 알 수 있고,
// 모델도 summary 단계에서 바로 자가 수정 신호를 받는다.
function failureSummary(name: string, cause: unknown): string {
  const issue = issueFromError(cause);
  const message = issue.message.length > 200 ? `${issue.message.slice(0, 200)}…` : issue.message;
  return `'${name}' 실행 실패: ${message}`;
}

function postprocessFailureSummary(name: string, cause: unknown): string {
  const message = cause instanceof Error ? cause.message : String(cause);
  const compact = message.length > 200 ? `${message.slice(0, 200)}…` : message;
  return `'${name}' 후처리 실패: ${compact}`;
}

function argErrorMessage(message: string, example: Record<string, unknown> | undefined, hint: string | undefined): string {
  const withHint = hint ? `${message} — ${hint}` : message;
  return example ? `${withHint} — 다시 보낼 형식 예시: ${JSON.stringify(example)}` : withHint;
}

// 인자 모양 오류는 스키마 검증(실행 전)과 툴 내부 검사(실행 중) 두 곳에서 나오는데, 교정 예시·힌트·repair 는
// 실행 전 경로에만 붙어 있었다. 그래서 `upsert_event` · `set_scene_mood` 의 "커맨드 형식 오류" 는 고칠 본을
// 받지 못해 같은 인자로 재시도되었다(F1). 거부는 그대로고, 동일한 교정 정보만 둘 다 실어 보낸다.

/**
 * 조수가 빈 값으로 채운 「선택」 칸을 뺀다. gpt-6.1-sol 은 스키마의 선택 칸을 거의 다 채우고, 정할 것이 없으면 "" 나 null 을 넣는다
 * (2026-10-07 장르 시험: 레이어 id:"", 오프닝 text 장면의 composition:{} 같은 거부가 반복됐다). 필수 칸·빈 배열·0 은 건드리지 않는다 —
 * 빈 배열은 「해제」 뜻으로 쓰는 도구가 있다.
 */
/**
 * 모르는 최상위 인자를 말없이 버리지 않는다(2026-10-16 연애 감사). place_npc 는 선언 밖 키(talkFriendship·friendshipUnlock·schedule 등)를
 * 그냥 무시해서 「호감 대화를 켰다」고 믿은 NPC 가 아무 호감도 못 줬다. 조수 실행에서만 거부한다 — 편집기·콘텐츠 스크립트 호출은 그대로.
 * 이 목록은 선택 적용이다: 키를 아는 도구만 올린다(그 외 도구는 기존대로 관대).
 */
const STRICT_TOP_LEVEL_ARG_TOOLS: ReadonlyMap<string, readonly string[]> = new Map([
  // run() 이 직접 읽지만 스키마에는 없는 별칭 두 개.
  ["place_npc", ["dialogue", "commands"]],
]);

function unknownTopLevelArgKeys(tool: { name: string; parameters: JsonSchema }, args: Record<string, unknown>): string[] {
  const extra = STRICT_TOP_LEVEL_ARG_TOOLS.get(tool.name);
  if (!extra) return [];
  const declared = new Set([...Object.keys(tool.parameters.properties ?? {}), ...extra]);
  return Object.keys(args).filter((key) => !declared.has(key) && args[key] !== undefined);
}

function unknownArgKeysMessage(toolName: string, keys: readonly string[]): string {
  const hint = toolName === "place_npc"
    ? " 호감·선물·상점·시간표·friendshipUnlock 같은 인물 옵션은 make_villager 에 있고, place_npc 는 talkFriendship(호감 대화 켜기)만 받는다. 인물 옵션이 필요하면 make_villager 로 만들거나 place_npc 뒤에 update_event 로 고쳐라."
    : "";
  return `${toolName} 은 선언되지 않은 인자 ${keys.map((key) => `'${key}'`).join(", ")} 를 받지 않는다 — 말없이 버리면 저작한 내용이 사라진 채 성공처럼 보이므로 거부했다.${hint}`;
}

/** 이 호출이 고치는 기존 자료집 레코드의 저장값 읽기(dbRecordStored.ts) — 없으면 undefined. */
function storedRecordReader(project: Project, args: Record<string, unknown>): ((path: string) => unknown) | undefined {
  const target = storedRecordFor(project, args);
  return target ? (path) => storedAt(target, path) : undefined;
}

function pruneEmptyOptionalArgs(schema: JsonSchema | undefined, value: unknown, path: string, dropped: string[], stored?: (path: string) => unknown): unknown {
  if (!schema || value === null || typeof value !== "object") return value;
  if (Array.isArray(value)) {
    const items = schema.items;
    return items ? value.map((entry, index) => pruneEmptyOptionalArgs(items, entry, `${path}[${index}]`, dropped)) : value;
  }
  const properties = schema.properties ?? {};
  const required = new Set(schema.required ?? []);
  const out: Record<string, unknown> = {};
  for (const [key, inner] of Object.entries(value as Record<string, unknown>)) {
    const here = path ? `${path}.${key}` : key;
    const emptyObject = !!inner && typeof inner === "object" && !Array.isArray(inner) && Object.keys(inner).length === 0;
    // 이미 있는 자료집 레코드의 저장값을 비우는 빈 글("")은 채움이 아니라 「지워 줘」다(2026-11-16 db-review) — 저장값이 있으면 그대로 보낸다.
    if (!required.has(key) && inner === "" && key in properties) { const was = stored?.(here); if (was !== NOT_IN_RECORD && was !== undefined && changesStored(inner, was)) { out[key] = inner; continue; } }
    if (!required.has(key) && (inner === "" || inner === null || emptyObject) && key in properties) { dropped.push(here); continue; }
    // 선택 객체인데 그 객체의 필수 칸이 비었으면 객체째 뺀다 — itemCost:{itemId:"",amount:1} 같은 「쓸 생각 없는」 칸.
    const innerSchema = properties[key];
    if (!required.has(key) && innerSchema?.required?.length && inner && typeof inner === "object" && !Array.isArray(inner)
      && innerSchema.required.some((name) => { const v = (inner as Record<string, unknown>)[name]; return v === "" || v === null; })) { dropped.push(here); continue; }
    out[key] = pruneEmptyOptionalArgs(innerSchema, inner, here, dropped, stored);
  }
  return out;
}

function withoutListPosition(name: string, args: Record<string, unknown>): Record<string, unknown> {
  const key = DB_UPSERT_TOOLS[name]?.arg;
  const rec = key ? args[key] : undefined;
  if (!rec || typeof rec !== "object" || Array.isArray(rec) || typeof (rec as Record<string, unknown>).position !== "number") return args;
  const { position: _position, ...rest } = rec as Record<string, unknown>;
  return { ...args, [key!]: rest };
}

function issueFromToolError(tool: ToolDefinition, normalizedArgs: Record<string, unknown>, cause: unknown): LintIssue {
  const issue = issueFromError(cause);
  // 이미 교정본을 실어 보내는 문구는 그대로 둔다. 모델도 테스트도 그 메시지의 JSON 을 끝까지 읽어 그대로
  // 다시 부르므로(`test/aiNativePageContract.test.ts`), 뒤에 무엇을 붙이든 그 예시를 깨뜨린다.
  if (issue.code !== "invalid-args" || issue.message.includes("repair: ") || issue.message.includes('{"')) return issue;
  const repair = tool.invalidArgsRepair?.(normalizedArgs);
  return { ...issue, message: argErrorMessage(issue.message, tool.invalidArgsExample, tool.invalidArgsHint)
    + (repair ? `\nrepair: ${JSON.stringify(repair)}` : "") };
}

export function normalizeToolArgs(name: string, args: Record<string, unknown>): Record<string, unknown> {
  const tool = getTool(name);
  if (!tool) return args;
  return normalizeArgsForSchema(tool.parameters, normalizePlaceToolArgs(tool.name, applyArgAliases(tool.name, tool.parameters, args).args)) as Record<string, unknown>;
}

export function runTool(
  ctx: ToolContext,
  name: string,
  args: Record<string, unknown>,
  options: RunToolOptions = {}
): ToolResult {
  const tool = getTool(name);
  if (!tool) {
    const message = isParallelWrapperToolName(name)
      ? `등록되지 않은 툴: ${name}. ${PARALLEL_WRAPPER_REJECTION_HINT}`
      : `등록되지 않은 툴: ${name}`;
    return { ok: false, summary: `알 수 없는 툴: ${name}`, issues: [{ severity: "error", code: "unknown-tool", message }] };
  }

  return runToolDefinition(ctx, tool, args, options);
}

export function runToolDefinition(
  ctx: ToolContext,
  tool: ToolDefinition,
  args: Record<string, unknown>,
  options: RunToolOptions = {},
): ToolResult {
  const name = tool.name;

  const prunedPaths: string[] = [];
  // 모호하지 않은 인자 별칭(table→collection 등)은 옮기고 「X 는 Y 입니다」 경고를 남긴다(argRepair.ts) — 조용한 교정 금지.
  const aliased = applyArgAliases(name, tool.parameters, args);
  const filledArgs = argsWithCurrentMapTileset(ctx, tool,
    normalizeArgsForSchema(tool.parameters, normalizePlaceToolArgs(tool.name, stripResourceSearchIdPrefixes(
      ctx.assistantRun ? pruneEmptyOptionalArgs(tool.parameters, aliased.args, "", prunedPaths, storedRecordReader(ctx.project, aliased.args)) as Record<string, unknown> : aliased.args))) as Record<string, unknown>);
  // get_database_records 가 붙인 목록 번호(position)는 레코드 칸이 아니다 — 읽은 레코드를 그대로 돌려보내도 말없이 뺀다(2026-11-16).
  const normalizedArgs = withoutListPosition(tool.name, filledArgs);
  const prunedNote = [
    ...aliased.notes,
    ...(prunedPaths.length
      ? [`Not applied: optional fields sent empty ("" · null · {}) were treated as not sent — ${prunedPaths.slice(0, 8).join(", ")}${prunedPaths.length > 8 ? " …" : ""}. To clear a stored value send the empty value only for a record that has one (or use the tool's clear option).`]
      : []),
  ].join("\n") || null;
  const unknownKeys = ctx.assistantRun ? unknownTopLevelArgKeys(tool, normalizedArgs) : [];
  if (unknownKeys.length > 0) {
    return {
      ok: false,
      summary: `'${name}' 인자 검증 실패`,
      issues: [{ severity: "error", code: "invalid-args", message: unknownArgKeysMessage(name, unknownKeys) }],
    };
  }
  const argErrors = validateArgs(tool.parameters, normalizedArgs);
  if (argErrors.length > 0) {
    const repair = tool.invalidArgsRepair?.(normalizedArgs);
    return {
      ok: false,
      summary: `'${name}' 인자 검증 실패`,
      issues: argErrors.map((message) => ({
        severity: "error",
        code: "invalid-args",
        message: argErrorMessage(describeArgError(message, tool.parameters, normalizedArgs, tool.invalidArgsExample !== undefined), tool.invalidArgsExample, tool.invalidArgsHint)
          + (repair ? `\nrepair: ${JSON.stringify(repair)}` : ""),
      })),
    };
  }

  if (tool.mode === "read") {
    try {
      const exec = withActiveToolLockRegion(ctx.project, ctx.lockRegion, () =>
        withGraphicResolveProject(ctx.project, () =>
          withToolLook(ctx, ctx.project, () => tool.run(ctx.project, normalizedArgs))));
      const warnings = [...(prunedNote ? [prunedNote] : []), ...(exec.warnings ?? [])];
      return {
        ok: true,
        summary: exec.summary,
        ...(exec.issues && exec.issues.length > 0 ? { issues: exec.issues } : {}),
        ...(warnings.length > 0 ? { warnings } : {}),
        data: exec.data,
      };
    } catch (cause) {
      const error = cause instanceof Error ? cause : new ToolError(String(cause), { code: "tool-exception" });
      return { ok: false, summary: failureSummary(name, error), issues: [issueFromToolError(tool, normalizedArgs, error)] };
    }
  }

  // 쓰기 툴: draft에 적용.
  if (ctx.assistantRun && name === "upsert_resource") {
    const resource = (normalizedArgs.resource ?? {}) as { kind?: unknown; dataUrl?: unknown };
    const invented = assistantInventedPortraitError(resource.kind, resource.dataUrl);
    if (invented) {
      return { ok: false, summary: invented, issues: [{ severity: "error", code: "placeholder-forbidden", message: invented }] };
    }
  }
  const before = ctx.project;
  const advisory = options.advisory !== false;
  const commitLint = options.commitLint !== false;
  const lazyMaps = Boolean(options.shareUnchangedMaps && !ctx.assistantRun && !options.dryRun && !hasCarriedWrites(ctx));
  const draft = createDraft(before, lazyMaps ? { lazyMaps: true } : undefined);
  let exec;
  let protectedHouses: HouseSnapshot[];
  let touchedHouseMapIds: Set<string> | undefined;
  let carried: ReturnType<typeof settleCarriedWrites> = { notes: [], next: [] };
  try {
    protectedHouses = lazyMaps ? [] : captureHouseProtection(before);
    // 조수만: 기존 레코드를 통째로 다시 보내면 이벤트 페이지는 바뀐 commands 만(페이지 수가 같을 때, 아니면 거부), DB 레코드는 바뀐 칸만 남긴다(assistantRewriteGuard.ts).
    const guarded = ctx.assistantRun ? guardWholeRecordRewrite(before, name, normalizedArgs) : undefined;
    beginSpatialToolProposal(draft, before);
    // 자료집 upsert(조수만): 모르는 칸은 빼고 알리고, listOps 를 풀고, 결과 글이 새로 만들었나/고쳤나·줄어든 목록을 말한다(dbUpsertEnvelope.ts).
    // listOps 는 모든 호출자에게 푼다(스키마가 모두에게 내놓는다 — 조수 밖에서 보내면 말없이 무시되던 자리).
    const dbEnvelope = DB_UPSERT_TOOLS[name] && (ctx.assistantRun || (guarded?.args ?? normalizedArgs as Record<string, unknown>)?.listOps !== undefined)
      ? beforeDbUpsert(before, name, (guarded?.args ?? normalizedArgs) as Record<string, unknown>, (tool.parameters.properties?.[DB_UPSERT_TOOLS[name]?.arg ?? ""]), !!ctx.assistantRun) : undefined;
    exec = withToolRunFlags(draft, { advisory, commitLint }, () =>
      withActiveToolLockRegion(draft, ctx.lockRegion, () =>
        withGraphicResolveProject(draft, () =>
          withToolLook(ctx, before, () => tool.run(draft, dbEnvelope?.args ?? guarded?.args ?? normalizedArgs)))));
    if (dbEnvelope && ctx.assistantRun) { const told = afterDbUpsert(before, draft, dbEnvelope); exec = { ...exec, summary: `${told.head} ${exec.summary}`, warnings: [...told.warnings, ...(exec.warnings ?? [])] }; }
    // 몬스터 수집 전용 도구가 성공하면 장르 표지(system.genre)를 남긴다.
    if (monsterMarkerTool(name, normalizedArgs)) markMonsterGenre(draft);
    // 연애: 호감 대화 인물이 둘 이상이 되면 프리셋이 깔아 둔 기한 판정에 인물별 엔딩을 얹는다(rom-c·rom-a: 모델이 set_deadline_ending 을 안 불러 인물 엔딩이 영영 없었다).
    if ((name === "place_npc" || name === "make_villager" || name === "upsert_event" || name === "patch_event_page" || name === "define_ending" || name === "set_deadline_ending")
      && readOnlyProjectView(draft).commonEvents.some((entry) => entry.id === DEADLINE_ENDING_COMMON_EVENT_ID)) {
      const made = syncHeroineDeadline(draft);
      if (made.length) exec = { ...exec, warnings: [`호감 대화 인물이 둘 이상이라 기한 판정에 인물 엔딩 ${made.join(", ")} 을(를) 얹었습니다(기본 에필로그) — define_ending 으로 같은 id 의 에필로그를 그 인물에 맞게 다시 쓰세요.`, ...(exec.warnings ?? [])] };
    }
    // 조수의 모든 쓰기 도구가 지나는 한 곳: 청사진 단계의 이벤트에 무엇을 얹었든 그 단계의 연 페이지를 가리지 못한다(blueprintStepPages — 의뢰·덧붙인 페이지).
    const heldPages = ctx.assistantRun && draft.gameBlueprint ? settleStepPages(draft) : [];
    const runnerWarnings = [...(prunedNote ? [prunedNote] : []), ...(guarded?.warnings ?? []), ...heldPages];
    if (runnerWarnings.length) exec = { ...exec, warnings: [...runnerWarnings, ...(exec.warnings ?? [])] };
    if (lazyMaps) finishDraftMaps(draft);
    compactTouchedMapLayers(before, draft);
    // 게임마다 한 가지 겉모습: 이 호출이 그 칩셋의 첫 맵을 지었으면 바닥·길·나무 겉모습을 게임 열쇠로 골라 타일셋에 적는다(project/tilesetLook.ts — 칸 번호는 그대로, 그림만).
    // 단, 드래그 영역 잠금(ctx.lockRegion) 편집은 선택 박스 안만 고치는 국소 작업이므로 공유 타일셋 전체 겉모습을 바꾸지 않는다.
    if (ctx.assistantRun && !ctx.lockRegion) settleProjectLook(before, draft, ctx.lookKey, ctx.lookTaken);
    // 생활(농사·낚시·동물) 시스템이 닫혀 있는 동안 조수는 어느 도구로도 생활 컬렉션을 쓰지 못한다 — 범용 기록 도구(delete·duplicate·reorder·bulk_edit·prune)도 여기서 막힌다. 읽기는 이 줄을 지나지 않는다.
    if (ctx.assistantRun && !LIFE_SIM_ENABLED) {
      const touched = lifeRecordCollectionsChanged(before, draft);
      if (touched.length > 0) throw new ToolError(lifeSimWriteRefusal(touched), { code: "life-sim-closed" });
    }
    if (!tool.allowsTilesetChange) {
      rejectUploadedTilesetSwap(before, draft, name, normalizedArgs);
    }
    // 앞 호출이 지켜 되붙인 쓰기(keptWrites)를 이번 호출이 다른 곳에 새로 만들었으면 되붙인 사본을 걷는다 — 옮기기가 두 번 주기가 되지 않게.
    carried = settleCarriedWrites(ctx, before, draft);
    if (carried.notes.length) exec = { ...exec, summary: `${exec.summary} ${carried.notes.join(" ")}`, warnings: [...(exec.warnings ?? []), ...carried.notes] };
    if (lazyMaps) {
      touchedHouseMapIds = new Set<string>();
      for (const [id, map] of Object.entries(draft.maps)) {
        if (before.maps[id] !== map) touchedHouseMapIds.add(id);
      }
      protectedHouses = touchedHouseMapIds.size > 0 ? captureHouseProtection(before, touchedHouseMapIds) : [];
    }
  } catch (cause) {
    const error = cause instanceof Error ? cause : new ToolError(String(cause), { code: "tool-exception" });
    return { ok: false, summary: failureSummary(name, error), issues: [issueFromToolError(tool, normalizedArgs, error)] };
  }

  try {
    const builtHouses = newlyBuiltHouseSnapshots(draft, protectedHouses, touchedHouseMapIds);
    // Capture the tool's raster changes BEFORE either repair can add changes.
    // Event/DB/name edits must not normalize trees in this or any other map.
    let treeRepairNote: string | null = null;
    if (draft.spatialAuthoring === undefined && tool.preservesAuthoredRaster !== true) {
      const rasterMapIds = tileChangedMapIds(before, draft);
      const repaired = { canopiesPlaced: 0, orphanTrunksRemoved: 0 };
      const repairOptions = rasterMapIds.length ? {
        canopyReplacementExemptTileIds: resolveForestCanopyReplacementExemptTileIds(draft),
      } : {};
      for (const id of rasterMapIds) {
        const map = draft.maps[id];
        if (!map) continue;
        const trees = repairTreePairsOnMap(map, readTileset(draft.tilesets, map.tilesetId), repairOptions);
        repaired.canopiesPlaced += trees.canopiesPlaced;
        repaired.orphanTrunksRemoved += trees.orphanTrunksRemoved;
      }
      treeRepairNote = formatTreePairRepairSummary(repaired);
    }
    const allowedDemolishRegion = ctx.lockRegion
      && ((name === "tile_erase" && normalizedArgs.includeHouses === true)
        || (name === "stamp_object" && normalizedArgs.onOverlap === "replace"))
      ? ctx.lockRegion
      : null;
    assertHouseProtection(
      protectedHouses,
      draft,
      builtHouses,
      touchedHouseMapIds,
      allowedDemolishRegion ? { allowedDemolishRegion } : undefined,
    );
    // 새 프로젝트의 빈 시드 맵에 시작이 남은 채 새 맵만 지었으면 시작을 그 맵으로 옮긴다(startOnBuiltMap.ts).
    const startNote = ctx.assistantRun && tool.mode === "write" && name !== "set_start_position" ? adoptBuiltMapAsStart(before, draft) : null;
    // 경고 목록 끝에만 두면 긴 요약 뒤에서 잘려 조수가 못 보고 「시작 맵은 빈 맵」이라고 잘못 보고했다(2026-10-22 성벽 마을 r3) — 요약 머리에도 둔다.
    if (startNote) exec = { ...exec, summary: `${startNote} ${exec.summary}`, warnings: [...(exec.warnings ?? []).filter((w) => !w.startsWith("게임 시작 위치가 아직 빈 시드 맵")), startNote] };
    const seedNote = ctx.assistantRun && tool.mode === "write" ? seedMapPlacementNote(before, draft) : null;
    if (seedNote) exec = { ...exec, warnings: [...(exec.warnings ?? []), seedNote] };

    const frame = terrainFrameViolations(before, draft);
    if (frame.length > 0) {
      const message = `땅 모양 잠금(높이·경사로·물·잠긴 칸)을 바꾸는 쓰기는 거부합니다 — ${formatTerrainFrameViolations(frame)}. 그 칸을 피해서 다시 호출하세요.`;
      return { ok: false, summary: `'${name}' 땅 모양 잠금으로 거부`, issues: [{ severity: "error", code: "terrain-frame-locked", message }] };
    }
    // 지연 타일셋 사전을 확정한다 — 아래 비교·커밋은 모든 타일셋을 훑으므로, 확정 전이면 전부 복제된다.
    finishDraftTilesets(draft);
    const diff = advisory ? summarizeChanges(before, draft) : undefined;
    if (diff && exec.warnings) diff.warnings.push(...exec.warnings);
    if (diff && treeRepairNote) diff.warnings.push(treeRepairNote);

    // baseline(before)을 넘겨 "이 변경이 새로 만든" 오류만 커밋을 막는다 — 선재 오류 프로젝트 편집 허용.
    // 타일 도구는 호출마다 프로젝트를 통째로 직렬화하고 모든 맵의 클러스터 규칙을 다시 훑었다.
    // 왕복은 적용 커밋에 남기고, 클러스터는 타일이 바뀐 맵만 본다.
    const commit = commitChangeset(draft, before, {
      skipRoundtrip: true,
      ...(options.commitLint === false
        ? { skipLint: true }
        : { clusterMapIds: tileChangedMapIds(before, draft) }),
    });
    if (!commit.ok) {
      const blocking = commit.blocking.length > 0 ? commit.blocking : commit.issues;
      return {
        ok: false,
        summary: commitRejectionSummary(name, blocking),
        diff,
        issues: [...(exec.issues ?? []), ...blocking],
      };
    }

    sealSpatialToolProposal(draft);
    if (!options.dryRun) {
      shareUnchangedTilesets(before, draft);
      ctx.project = draft;
      commitCarried(ctx, carried.next, { project: draft, mapId: normalizedArgs.mapId, data: exec.data });
    }
    const postTile = verifyPostTilePlacement(draft, { name, args: normalizedArgs, data: exec.data });
    if (diff && postTile.length > 0) diff.warnings.push(...postTile.map((issue) => issue.message));
    // 장면 다듬기(scene-*): 이번 변경이 새로 만든 것만 — 앞에 싣는다(모델에는 issues 앞 8건만 간다). 규칙은 game-scene-polish 스킬.
    const scene = advisory && tool.mode === "write" ? safeScenePolish(before, draft) : [];
    if (diff && scene.length > 0) diff.warnings.push(...scene.map((issue) => issue.message));
    const issues = [...(exec.issues ?? []), ...scene, ...commit.issues, ...postTile];
    const summary = treeRepairNote ? `${exec.summary} · ${treeRepairNote}` : exec.summary;
    return {
      ok: true,
      summary,
      diff,
      issues: issues.length > 0 ? issues : undefined,
      data: exec.data,
    };
  } catch (cause) {
    return {
      ok: false,
      // Expected invariant rejections are tool failures, not postprocessor crashes.
      summary: cause instanceof ToolError ? failureSummary(name, cause) : postprocessFailureSummary(name, cause),
      issues: [cause instanceof ToolError ? issueFromError(cause)
        : { severity: "error", code: "tool-postprocess", message: cause instanceof Error ? cause.message : String(cause) }],
    };
  }
}
