import { PiTilesetReferenceGate } from "./tilesetReferenceGate";
import type { PiCharsetSelectionGate } from './charsetSelectionGate';
import { collectToolChosenGraphics } from '@/editor/tools/toolChosenGraphics';
import { NULLABLE_OPTIONAL_TOOLS, nullableOptionalParameters, omitUnusedOptionalArguments } from './optionalToolArguments';
import { spatialReferenceImages } from '@/editor/tools/spatialReferenceTools';
import { interiorPresetImages } from '@/editor/tools/interiorPresetExamples';
import { retroChoreographyPreviewImages } from '@/assets/retroChoreographyPreviewImage';
import { pixelFxPreviewImages } from '@/pixelfx/previewSheet';
import { cutscenePreviewImages } from '@/editor/tools/cutscenePreviewTools';
import { cutsceneArtImages } from '@/editor/tools/cutsceneArtTools';
import { pixelArtPreview } from '@/editor/tools/pixelArtTools';
import { presentationArtImages } from '@/editor/tools/presentationTools';
import { worldTerrainImages } from '@/editor/tools/worldTerrainTools';
import { worldAtlasReferenceImages } from '@/editor/tools/worldAtlasTools';
import { TILESET_REFERENCE_READ_TOOLS, TILESET_REFERENCE_WRITERS } from "@/editor/tools/tilesetReferenceTools";
// 레지스트리 툴 → Pi AgentTool 모양 어댑터. 순수 함수라 브라우저/Bun/Node 어디서나 같다.
//
// 설계 원칙: 툴 코드는 한 줄도 바꾸지 않는다. Pi 가 요구하는 것은 `execute` 가 실패 시 throw
// 하는 것뿐이므로, `runTool` 의 `ok:false` 를 예외로 옮기고 issues 를 본문에 실어 모델이
// 스스로 고치게 한다(기존 세션의 자가수정 루프와 같은 정보량).
//
// 이 파일은 @oh-my-pi 패키지를 import 하지 않는다. 그래서 vitest(Node)에서 검증되고,
// 원본 Pi 코어로 갈아탈 때도 이 모양은 그대로 쓸 수 있다(어댑터가 곧 퇴로다).

import { captureActivityVisuals, type ActivityVisual } from "@/ai/activityVisual";
import { TOOL_REGISTRY } from "@/editor/tools/toolRegistry";
import { runTool } from "@/editor/tools";
import { EVENT_COMMAND_ASSIST_TOOL } from "@/editor/tools/eventCommandAssistTool";
import { prepareTool, runToolAsync } from "@/editor/tools/asyncToolRunner";
import type { ToolContext, ToolResult } from "@/editor/tools/types";
import type { chatCompletion } from "@/ai/llmClient";
import { synthesizeToolConstructionLogs, withConstructionLog, type ConstructionLog } from "@/editor/tools/constructionLog";
import type { Project } from "@/project/types";
import { projectLint } from "@/project/lint/projectLint";
import { mapBundleMapSpill } from "./mapBundle";

export interface PiToolTextContent {
  readonly type: "text";
  readonly text: string;
}

export interface PiToolExecResult {
  readonly content: (PiToolTextContent | { readonly type: "image"; readonly data: string; readonly mimeType: string })[];
  readonly details?: unknown;
}

export interface PiToolShape {
  readonly name: string;
  readonly label: string;
  readonly description: string;
  readonly parameters: unknown;
  /** Pi core schedules shared calls together and treats exclusive calls as ordered barriers. */
  readonly concurrency?: "shared" | "exclusive";
  /** true 면 코어가 스키마 불일치에도 원래 인자를 넘긴다 — 실행기의 인자 고치기 층(argRepair)이 직접 검증한다. */
  readonly lenientArgValidation?: boolean;
  /**
   * 이 하위 도구가 되풀이해 실패할 때(인자 모양 오류·같은 거절 두 번째부터) 오류 끝에 붙일 «대신 부를 상위 동사» 한 줄.
   * 없거나 undefined 를 돌려주면 붙이지 않는다(2026-10-28 mt2 Flash: upsert_event 에 MV 모양을 6번 보냈다 — build_blueprint_path 로 보낸다).
   */
  readonly escalateHint?: () => string | undefined;
  execute(toolCallId: string, params: unknown, signal?: AbortSignal): Promise<PiToolExecResult>;
}

export interface PiToolCallRecord {
  readonly toolCallId?: string;
  readonly visuals?: readonly ActivityVisual[];
  readonly name: string;
  readonly args: unknown;
  readonly result: ToolResult;
  /** 쓰기 도구가 남긴 시공 단계(마을 짓기 등). 체크포인트에 실려 편집기 재생에만 쓰인다. */
  readonly constructionLogs?: readonly ConstructionLog[];
}

export interface CreatePiToolsetOptions {
  readonly charsetGate?: PiCharsetSelectionGate;
  readonly referenceGate?: PiTilesetReferenceGate;
  /** 노출 도메인. 비우면 살아 있는 레지스트리 전부. 도메인 없는(범용) 툴은 항상 포함. */
  readonly domains?: readonly string[];
  /** 읽기 툴만(검수 역할). */
  readonly readOnly?: boolean;
  /** 이름으로 딱 집어 노출(팀장 역할의 소수 읽기 툴). domains·readOnly 와 교집합. */
  readonly toolNames?: readonly string[];
  /** 툴 호출마다 호출. 이벤트 스트림·감사 로그용. */
  readonly onCall?: (record: PiToolCallRecord) => void;
  /** 읽기 툴 data 직렬화 상한(문자). 맵 전체 덤프가 컨텍스트를 삼키지 않게. */
  readonly maxDataChars?: number;
  /** 실패 본문에 실을 issues 상한. */
  readonly maxIssues?: number;
  /**
   * 맵 묶음 실행의 뿌리 맵들. 주면 쓰기 호출이 묶음 밖 기존 맵(`maps.<id>`)을 바꿀 때 그 호출을
   * 되돌리고 실패로 돌려준다 — 병합이 어차피 버릴 변경을 모델이 성공으로 믿지 않게.
   * 실측(run10): 묶음 밖 빈 시작 맵에 단 문이 병합에서 버려져 시작 맵→마을 길이 끊겼다.
   * 다른 키(mapTree·database 등)의 정책은 병합(`mergeMapBundles`)이 정한다 — 여기선 맵만 본다.
   */
  readonly scopeMapIds?: readonly string[];
  /** 묶음에서 빼는 맵(다른 팀원이 따로 맡은 세계 노드) — 병합(`MapBundleResult.independentMapIds`)과 같은 목록. */
  readonly scopeIndependentMapIds?: readonly string[];
  /** 평문 병합 실행(`piMapScopeGuard`) — 거부 문구가 「DB·시스템은 되고 다른 맵만 안 된다」고 말한다. */
  readonly scopeAllowsSystem?: boolean;
  /**
   * 이 실행이 실제로 부를 수 있는 이름인가 — find_tools 결과를 실행 경계로 거른다.
   * find_tools 는 레지스트리 전체를 찾는다. 경계(팀원 역할 등) 밖 이름을 그대로 보여 주면 모델이 부르고
   * 「Tool … not found」로 턴을 태운다(2026-10-05 스트레스 g-ember-mine: 빌더가 set_map_properties 를 찾고 연속 실패).
   */
  readonly findToolsCallable?: (name: string) => boolean;
  /**
   * event_command_assist 의 LLM 호출. 워커(Bun)에는 편집기 동반 서비스 주소가 없어 기본 경로(상대 `/v1`)가
   * 「fetch() URL is invalid」로 매번 실패했다(2026-10-05 스트레스 r4 p-inn·r7 g-ashen-chase). 워커가 자기 제공자로 채운다.
   */
  readonly eventAssistChat?: typeof chatCompletion;
}

const DEFAULT_MAX_DATA_CHARS = 12_000;
/**
 * 참고문서 읽기는 배치 관문이 **반드시** 읽게 하는 글이라 더 크게 싣는다 — 잘린 결과는 읽은 것으로 치지 않아(tilesetReferenceGate)
 * 12,000자에 맞추면 한꺼번에 읽기가 쪽 하나씩 나뉘고, 턴마다 전체 맥락이 다시 실린다. 실을 글의 총량은 같다.
 * 도구의 한꺼번에 읽기 상한(tilesetReferenceTools BUNDLE_DATA_BUDGET)이 이 값보다 작아야 한다.
 */
const REFERENCE_MAX_DATA_CHARS = 32_000;
const DEFAULT_MAX_ISSUES = 8;

export function selectPiToolDefinitions(
  domains?: readonly string[],
  options: { readonly readOnly?: boolean; readonly toolNames?: readonly string[] } = {},
) {
  const wanted = domains && domains.length > 0 ? new Set(domains) : null;
  const names = options.toolNames ? new Set(options.toolNames) : null;
  if (names && [...names].some(name => TILESET_REFERENCE_WRITERS.has(name))) TILESET_REFERENCE_READ_TOOLS.forEach(name => names.add(name));
  const seen = new Set<string>();
  return TOOL_REGISTRY.filter((tool) => {
    if (tool.deprecated || tool.supersededBy !== undefined || seen.has(tool.name)) return false;
    if (options.readOnly && tool.mode !== "read") return false;
    if (names && !names.has(tool.name)) return false;
    if (wanted && tool.domains?.length && !tool.domains.some(domain => wanted.has(domain))) return false;
    seen.add(tool.name);
    return true;
  });
}

type Issue = NonNullable<ToolResult["issues"]>[number];
/** 자리를 뺀 열쇠 — 이벤트를 옮기면 그 이벤트의 옛 검사 줄이 좌표만 바뀌어 다시 나온다. */
const looseKey = (issue: Issue): string => `${issue.code}|${issue.mapId ?? ""}|${issue.eventId ?? ""}|${issue.message}`;
const issueKey = (issue: Issue): string => `${looseKey(issue)}|${issue.x ?? ""},${issue.y ?? ""}`;
interface KnownIssues { readonly exact: ReadonlySet<string>; readonly loose: ReadonlyMap<string, number> }
function knownOf(issues: readonly Issue[]): KnownIssues {
  const loose = new Map<string, number>();
  for (const issue of issues) loose.set(looseKey(issue), (loose.get(looseKey(issue)) ?? 0) + 1);
  return { exact: new Set(issues.map(issueKey)), loose };
}
/** 프로젝트 객체마다, 그 상태에 있던 검사 줄. 쓰기 결과가 다음 호출의 «전» 이 된다. */
const KNOWN_ISSUES = new WeakMap<Project, KnownIssues>();
const MAX_WARNINGS = 12;

/**
 * 쓰기 도구의 성공 결과를 모델이 읽을 모양으로 고친다.
 *  - 도구가 이 변경에 남긴 알림(diff.warnings — 자리 자동 조정·기본 그림 붙임·「이 칸은 …가 맞습니다」)을 warnings 로 싣는다.
 *    러너는 쓰기 알림을 diff 에만 담는데 이 층은 result.warnings 만 실어, 도구가 쓴 알림이 모델에게 한 줄도 가지 않았다.
 *  - 이 변경 전부터 있던 프로젝트 검사 줄은 뺀다. 러너의 issues 는 프로젝트 전체 검사라, 지어진 게임에서는 어떤 쓰기든
 *    같은 8줄(다른 이벤트의 런타임 지원 경고 등)이 결과를 채웠다(2026-11-11 작은 일 둘째 묶음: upsert_item 다섯 번에 같은 8줄).
 *    같은 글의 줄 수가 늘지 않았으면 자리만 바뀐 옛 줄로 본다.
 */
export function writeResultForModel(result: ToolResult, before: Project, after: Project): ToolResult {
  if (!result.ok) return result;
  let known = KNOWN_ISSUES.get(before);
  if (!known) {
    // 클러스터 규칙은 타일이 바뀐 맵에서만 다시 도니(러너) 전 상태에서는 돌리지 않는다 — 그 줄은 이번 변경이 건드린 맵의 것이다.
    try { known = knownOf(projectLint(before, { skipRoundtrip: true, clusterMapIds: [] })); }
    catch { known = knownOf([]); }
    KNOWN_ISSUES.set(before, known);
  }
  const all = result.issues ?? [];
  const told = new Set(result.diff?.warnings ?? []);
  // 글이 같은 옛 줄의 남은 수 — 자리까지 같은 줄이 먼저 쓴다.
  const left = new Map(known.loose);
  for (const issue of all) if (known.exact.has(issueKey(issue))) left.set(looseKey(issue), (left.get(looseKey(issue)) ?? 0) - 1);
  const fresh: Issue[] = [];
  for (const issue of all) {
    if (known.exact.has(issueKey(issue))) continue;
    const spare = left.get(looseKey(issue)) ?? 0;
    if (spare > 0) { left.set(looseKey(issue), spare - 1); continue; }
    if (!told.has(issue.message)) fresh.push(issue);
  }
  if (after !== before) KNOWN_ISSUES.set(after, knownOf(all));
  const notes = [...new Set([...(result.warnings ?? []), ...(result.diff?.warnings ?? [])])];
  const warnings = notes.length > MAX_WARNINGS ? [...notes.slice(0, MAX_WARNINGS), `(+${notes.length - MAX_WARNINGS} more notes not shown)`] : notes;
  const { issues: _all, warnings: _own, ...rest } = result;
  return { ...rest, ...(warnings.length ? { warnings } : {}), ...(fresh.length ? { issues: fresh } : {}) };
}

function truncateJson(value: unknown, maxChars: number): { text: string; truncated: boolean } {
  const text = JSON.stringify(value);
  if (text === undefined) return { text: "null", truncated: false };
  if (text.length <= maxChars) return { text, truncated: false };
  return { text: text.slice(0, maxChars), truncated: true };
}

export function formatPiToolSuccess(result: ToolResult, maxDataChars = DEFAULT_MAX_DATA_CHARS): string {
  const body: Record<string, unknown> = { ok: true, summary: result.summary };
  if (result.warnings && result.warnings.length > 0) body.warnings = result.warnings;
  if (result.issues && result.issues.length > 0) body.issues = result.issues.slice(0, DEFAULT_MAX_ISSUES);
  if (result.data !== undefined) {
    const { text, truncated } = truncateJson(result.data, maxDataChars);
    if (truncated) {
      body.dataTruncated = true;
      // 쪽 커서(total·offset·nextOffset)는 잘려도 남긴다 — 다음 쪽을 읽을 길이 끊기지 않게(2026-11-16 db-review A F7).
      const data = result.data as Record<string, unknown> | null;
      if (data && typeof data === "object" && !Array.isArray(data)) for (const key of ["collection", "total", "offset", "nextOffset"]) if (key in data) body[key] = data[key];
      body.dataPreview = text;
      body.hint = "data was cut at the result limit (잘렸습니다). Read less at once: pass limit/offset (nextOffset is above when there is more), ids, or a narrower area/filter.";
    } else {
      body.data = result.data;
    }
  }
  return JSON.stringify(body);
}

export function formatPiToolFailure(result: ToolResult, maxIssues = DEFAULT_MAX_ISSUES): string {
  return JSON.stringify({
    ok: false,
    summary: result.summary,
    issues: (result.issues ?? []).slice(0, maxIssues),
    ...(result.warnings && result.warnings.length > 0 ? { warnings: result.warnings } : {}),
  });
}

/**
 * find_tools 실행 결과에서 호출 가능해진 후보 이름을 수확한다 — Pi 에스컬레이션의 입력.
 * 실패·data 없음이면 빈 배열. 반환된 이름은 아직 실행 경계를 거치지 않은 “후보”다.
 */
export function harvestFindToolsNames(result: ToolResult): string[] {
  if (!result.ok) return [];
  const matches = (result.data as { readonly matches?: unknown } | undefined)?.matches;
  if (!Array.isArray(matches)) return [];
  const names: string[] = [];
  for (const match of matches) {
    const name = match && typeof match === "object" ? (match as { name?: unknown }).name : undefined;
    if (typeof name === "string" && name) names.push(name);
  }
  return names;
}

export interface ResolvePiToolOptions {
  readonly charsetGate?: PiCharsetSelectionGate;
  readonly referenceGate?: PiTilesetReferenceGate;
  /** 읽기 전용 실행 — 쓰기 툴은 절대 셰이프가 되지 않는다. */
  readonly readOnly?: boolean;
  /** 실행의 하드 경계(팀 역할 제한 등). 설정되면 이 목록 안 이름만 만든다. */
  readonly toolNames?: readonly string[];
  readonly onCall?: (record: PiToolCallRecord) => void;
  readonly maxDataChars?: number;
  readonly scopeMapIds?: readonly string[];
  readonly scopeIndependentMapIds?: readonly string[];
  readonly scopeAllowsSystem?: boolean;
  readonly findToolsCallable?: (name: string) => boolean;
  readonly eventAssistChat?: typeof chatCompletion;
}

/**
 * find_tools 결과에서 이 실행이 부를 수 없는 후보를 빼고, 뺀 이름은 요약에 「범위 밖」으로만 남긴다.
 * 이름을 아예 숨기지 않는 까닭: 모델이 필요한 도구가 없다는 사실을 알아야 보고로 넘긴다 — 숨기면 다른 말로 다시 찾는다.
 */
export function scopeFindToolsResult(result: ToolResult, callable: (name: string) => boolean): ToolResult {
  if (!result.ok) return result;
  const data = result.data as { readonly matches?: unknown } | undefined;
  if (!data || !Array.isArray(data.matches)) return result;
  const nameOf = (match: unknown): string | undefined => {
    const name = match && typeof match === "object" ? (match as { name?: unknown }).name : undefined;
    return typeof name === "string" ? name : undefined;
  };
  const inside = data.matches.filter(match => { const name = nameOf(match); return name === undefined || callable(name); });
  const outside = data.matches.map(nameOf).filter((name): name is string => name !== undefined && !callable(name));
  if (outside.length === 0) return result;
  const note = `범위 밖(이 실행에서는 호출할 수 없음 — 꼭 필요하면 결과 보고에 적어 넘기세요): ${outside.join(", ")}`;
  const missingNames = Array.isArray((data as { missingNames?: unknown }).missingNames)
    ? ((data as { missingNames: unknown[] }).missingNames).filter((n): n is string => typeof n === "string" && n.length > 0)
    : [];
  const missingIdx = result.summary.indexOf(". 없는 툴 이름: ");
  const missing = missingNames.length > 0
    ? `. 없는 툴 이름: ${missingNames.join(", ")}`
    : missingIdx >= 0 ? result.summary.slice(missingIdx) : "";
  return {
    ...result,
    summary: inside.length > 0
      ? `편집기 툴 ${inside.length}개 발견: ${inside.map((match) => { const name = nameOf(match); const why = match && typeof match === "object" ? (match as { why?: unknown }).why : undefined; return name && typeof why === "string" && why ? `${name} [${why}]` : name; }).filter(Boolean).join(", ")}${missing}. ${note}`
      : `이 실행에서 호출할 수 있는 툴 중 맞는 것이 없습니다${missing}. ${note}`,
    data: { ...data, matches: inside },
  };
}

/**
 * 이름 하나의 실행 셰이프 — 에스컬레이션(find_tools 수확)·폴백(미노출 호출 구제)이 공유하는 해석기.
 * 레지스트리에 없거나 경계 밖(readOnly 중 쓰기·toolNames 목록 외·deprecated)이면 undefined —
 * 호출자는 undefined 를 “이 실행에서는 못 쓰는 툴”로 흘려 모델의 자가수정 루프에 태운다.
 */
export function resolvePiToolShape(ctx: ToolContext, name: string, options: ResolvePiToolOptions = {}): PiToolShape | undefined {
  if (options.toolNames && !options.toolNames.includes(name) && !(TILESET_REFERENCE_READ_TOOLS.some(n => n === name) && options.toolNames.some(n => TILESET_REFERENCE_WRITERS.has(n)))) return undefined;
  return createPiToolset(ctx, {
    toolNames: [name],
    charsetGate: options.charsetGate,
    referenceGate: options.referenceGate,
    readOnly: options.readOnly,
    onCall: options.onCall,
    scopeMapIds: options.scopeMapIds,
    scopeIndependentMapIds: options.scopeIndependentMapIds,
    scopeAllowsSystem: options.scopeAllowsSystem,
    findToolsCallable: options.findToolsCallable,
    eventAssistChat: options.eventAssistChat,
    ...(options.maxDataChars === undefined ? {} : { maxDataChars: options.maxDataChars }),
  }).find(tool => tool.name === name);
}

/**
 * 묶음 밖 기존 맵을 바꾼 호출이면 거부 결과를, 아니면 null. 묶음 밖에 **새로** 생긴 맵은 여기서 막지
 * 않는다 — 다음 호출에서 묶음 아래로 옮겨질 수 있다. 대신 `scopeNewMapWarnings` 가 경고를 붙인다.
 */
function scopeViolation(before: Project, after: Project, scopeMapIds: readonly string[], toolName: string, allowsSystem: boolean, independent: readonly string[] = []): ToolResult | null {
  const outside = mapBundleMapSpill(before, after, scopeMapIds, independent)
    .map(key => key.slice("maps.".length))
    .filter(id => before.maps[id] !== undefined);
  if (outside.length === 0) return null;
  const names = outside.map(id => `${before.maps[id]!.name ?? id}(${id})`).join(", ");
  return {
    ok: false,
    summary: `${toolName} 호출을 되돌렸습니다: ${names} 은(는) 이번 작업 범위(${scopeMapIds.join(", ")}와 그 실내 맵) 밖이라 이 변경은 병합 때 버려집니다.`
      + (allowsSystem ? " DB·시스템(데이터베이스·설정·스위치 등)은 이번 작업에서도 편집할 수 있지만, 다른 맵은 바꿀 수 없습니다." : "")
      + ` 범위 밖 맵에 문·이벤트·타일을 달지 마세요. 게임 시작 지점이 범위 밖 맵이면 set_start_position 으로 시작 위치를 범위 안 맵(${scopeMapIds[0]})으로 옮기고,`
      + " 맵 사이 연결은 범위 안 맵끼리(실내는 build_hand_interior_room 으로 범위 안에 만든다) 만드세요.",
  };
}

/** 이 호출로 묶음 밖에 새로 생긴 맵마다 경고 — 묶음 아래로 달지 않으면 끝날 때 병합이 버린다. */
function scopeNewMapWarnings(before: Project, after: Project, scopeMapIds: readonly string[], independent: readonly string[] = []): string[] {
  return mapBundleMapSpill(before, after, scopeMapIds, independent)
    .map(key => key.slice("maps.".length))
    .filter(id => before.maps[id] === undefined && after.maps[id] !== undefined)
    .map(id => `맵 ${after.maps[id]!.name ?? id}(${id}) 는 작업 범위(묶음 ${scopeMapIds.join(", ")}) 밖에 생겼습니다.`
      + ` 묶음 맵 아래로 달지 않으면 끝날 때 버려집니다 — manage_map_tree 로 ${scopeMapIds[0]} 아래에 다세요.`);
}

export function createPiToolset(ctx: ToolContext, options: CreatePiToolsetOptions = {}): PiToolShape[] {
  const referenceGate = options.referenceGate ?? new PiTilesetReferenceGate();
  const maxDataChars = options.maxDataChars ?? DEFAULT_MAX_DATA_CHARS;
  const maxIssues = options.maxIssues ?? DEFAULT_MAX_ISSUES;
  return selectPiToolDefinitions(options.domains, { readOnly: options.readOnly, toolNames: options.toolNames }).map((tool) => ({
    name: tool.name,
    label: tool.name,
    description: tool.description,
    parameters: NULLABLE_OPTIONAL_TOOLS.has(tool.name) ? nullableOptionalParameters(tool.parameters) : tool.parameters,
    concurrency: tool.mode === "read" ? "shared" as const : "exclusive" as const,
    async execute(_toolCallId, params, signal) {
      const raw = params && typeof params === "object" ? params as Record<string, unknown> : {};
      const args = NULLABLE_OPTIONAL_TOOLS.has(tool.name)
        ? omitUnusedOptionalArguments(tool.parameters, raw) as Record<string, unknown> : raw;
      const before = tool.mode === "write" ? captureActivityVisuals(ctx.project, tool.name, args, undefined, "before") : [];
      const gate = tool.mode === "write" ? referenceGate.beforeWrite(ctx.project, tool.name, args) : null;
      const beforeProject = ctx.project;
      if (!gate && tool.prepare) await prepareTool(tool.name, args, ctx.project);
      let constructionLogs: readonly ConstructionLog[] = [];
      const writeStarted = Date.now();
      // 도구가 모델 대신 고른 칩(그림 없는 대화 페이지의 주민 기본 칩 등)을 모아 아래 칩 관문에서 면제한다.
      const { value: ran, chosen: toolChosenGraphics } = await collectToolChosenGraphics(async () => gate ?? (tool.name === EVENT_COMMAND_ASSIST_TOOL
        ? await runToolAsync(ctx, tool.name, args, { signal, ...(options.eventAssistChat ? { chat: options.eventAssistChat } : {}) })
        : tool.mode === "write"
          ? (({ value, logs }) => { constructionLogs = logs; return value; })(withConstructionLog(tool.name, () => runTool(ctx, tool.name, args)))
          : runTool(ctx, tool.name, args)));
      let result = ran;
      if (tool.name === "find_tools" && options.findToolsCallable) result = scopeFindToolsResult(result, options.findToolsCallable);
      const ownGraphic = typeof tool.choosesOwnGraphic === 'function' ? tool.choosesOwnGraphic(args) : tool.choosesOwnGraphic === true;
      if (tool.mode === 'write' && result.ok && options.charsetGate && !tool.placesCuratedCast && !ownGraphic) {
        const violation = options.charsetGate.afterWrite(beforeProject, ctx.project, toolChosenGraphics);
        if (violation) { ctx.project = beforeProject; result = violation; }
      }
      // 러너는 draft 를 새로 만들어 ctx.project 를 갈아 끼운다 — 되돌리기는 이전 참조 복원이면 된다.
      if (tool.mode === "write" && result.ok && options.scopeMapIds?.length && ctx.project !== beforeProject) {
        const violation = scopeViolation(beforeProject, ctx.project, options.scopeMapIds, tool.name, options.scopeAllowsSystem === true, options.scopeIndependentMapIds);
        if (violation) {
          ctx.project = beforeProject;
          result = violation;
        } else {
          const warnings = scopeNewMapWarnings(beforeProject, ctx.project, options.scopeMapIds, options.scopeIndependentMapIds);
          if (warnings.length > 0) result = { ...result, warnings: [...(result.warnings ?? []), ...warnings] };
        }
      }
      // 시공 기록이 없는 쓰기 도구도 실제 변경을 아래층 → 위층 순서로 맵 위에서 다시 튼다(예전 밑그림, 2026-10-04).
      if (tool.mode === "write" && result.ok && ctx.project !== beforeProject) {
        constructionLogs = [...constructionLogs, ...synthesizeToolConstructionLogs(tool.name, beforeProject, ctx.project, constructionLogs, Date.now() - writeStarted)];
      }
      const after = captureActivityVisuals(ctx.project, tool.name, args, result, !result.ok ? "failed" : tool.mode === "write" ? "draft" : "read");
      options.onCall?.({ toolCallId: _toolCallId, name: tool.name, args, result, visuals: [...before, ...after],
        ...(result.ok && constructionLogs.length ? { constructionLogs } : {}) });
      if (!result.ok) throw new Error(formatPiToolFailure(result, maxIssues));
      const expandedRead = ['read_tileset_reference', 'read_worldmap_structure_reference', 'list_npc_graphics'].includes(tool.name) || tool.name === 'list_resources' && args.kind === 'charset';
      const shown = tool.mode === "write" ? writeResultForModel(result, beforeProject, ctx.project) : result;
      const content: PiToolExecResult["content"] = [{ type: "text", text: formatPiToolSuccess(shown, expandedRead ? Math.max(maxDataChars, REFERENCE_MAX_DATA_CHARS) : maxDataChars) }];
      if (tool.name === "read_tileset_reference") {
        for (const image of await referenceGate.read(ctx.project, result)) {
          const comma = image.dataUrl.indexOf(",");
          content.push({ type: "image", mimeType: image.dataUrl.slice(5, image.dataUrl.indexOf(";")), data: image.dataUrl.slice(comma + 1) });
        }
        if (referenceGate.skippedImages.length) content.push({ type: "text", text: `이 실행에서 이미 받은 참고 그림이라 다시 싣지 않았습니다(앞의 도구 결과를 보세요): ${referenceGate.skippedImages.join(", ")}` });
      }
      if (tool.name === 'show_title_opening') {
        for (const image of presentationArtImages(ctx.project)) {
          content.push({ type: 'text', text: `${image.resourceId}: ${image.label}` });
          content.push({ type: 'image', mimeType: image.dataUrl.slice(5, image.dataUrl.indexOf(';')), data: image.dataUrl.slice(image.dataUrl.indexOf(',') + 1) });
        }
      }
      if (tool.name === 'read_spatial_reference') for (const image of await spatialReferenceImages(ctx.project,args,result.data)) {
        content.push({type:'image',mimeType:image.dataUrl.slice(5,image.dataUrl.indexOf(';')),data:image.dataUrl.slice(image.dataUrl.indexOf(',')+1)});
      }
      if (tool.name === 'read_worldmap_structure_reference') for (const image of await worldAtlasReferenceImages(result.data)) {
        content.push({type:'image',mimeType:image.dataUrl.slice(5,image.dataUrl.indexOf(';')),data:image.dataUrl.slice(image.dataUrl.indexOf(',')+1)});
      }
      if (tool.name === 'get_concept_facility') for (const image of await interiorPresetImages(result.data)) {
        content.push({type:'image',mimeType:image.dataUrl.slice(5,image.dataUrl.indexOf(';')),data:image.dataUrl.slice(image.dataUrl.indexOf(',')+1)});
      }
      if (tool.name === 'read_world_terrain' || tool.name === 'edit_world_terrain' || tool.name === 'derive_world_variant') for (const image of worldTerrainImages(tool.name)) {
        content.push({type:'image',mimeType:image.dataUrl.slice(5,image.dataUrl.indexOf(';')),data:image.dataUrl.slice(image.dataUrl.indexOf(',')+1)});
      }
      if (tool.name === 'generate_cutscene_art') for (const image of cutsceneArtImages(ctx.project, result.data)) {
        content.push({type:'image',mimeType:image.dataUrl.slice(5,image.dataUrl.indexOf(';')),data:image.dataUrl.slice(image.dataUrl.indexOf(',')+1)});
      }
      if (tool.name === 'author_pixel_art') { const image = pixelArtPreview(result.data); if (image) { content.push({ type: 'text', text: image.label }); content.push({type:'image',mimeType:image.dataUrl.slice(5,image.dataUrl.indexOf(';')),data:image.dataUrl.slice(image.dataUrl.indexOf(',')+1)}); } }
      if (tool.name === 'preview_cutscene') for (const image of await cutscenePreviewImages(ctx.project, args)) {
        content.push({type:'image',mimeType:image.dataUrl.slice(5,image.dataUrl.indexOf(';')),data:image.dataUrl.slice(image.dataUrl.indexOf(',')+1)});
      }
      if (tool.name === 'preview_choreography') for (const image of await retroChoreographyPreviewImages(result.data)) {
        content.push({type:'image',mimeType:image.dataUrl.slice(5,image.dataUrl.indexOf(';')),data:image.dataUrl.slice(image.dataUrl.indexOf(',')+1)});
      }
      if (tool.name === 'preview_pixel_fx') for (const image of await pixelFxPreviewImages(result.data)) {
        content.push({ type: 'text', text: image.label });
        content.push({type:'image',mimeType:image.dataUrl.slice(5,image.dataUrl.indexOf(';')),data:image.dataUrl.slice(image.dataUrl.indexOf(',')+1)});
      }
      return { content, details: result };
    },
  }));
}
