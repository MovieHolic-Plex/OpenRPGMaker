// ai/proposalCompleteness.ts
// Proposal-time completeness lint. Keep this conservative: deterministic BuildSpec
// coverage first, then only low-risk request/count heuristics when there is no spec.

import { affectedRegions, type AffectedRegion, type BuildSpec, type SpecAsset } from "./buildSpec";
import { stripContextFooter } from "./contextFooter";
import type { IntentDeclaration } from "./intentDeclaration";
import { QUICK_REPLY_MARKER } from "./interviewPrompt";
import type { ChangeSummary } from "@/editor/tools/types";
import type { Project } from "@/project/types";

export const PROPOSAL_COMPLETENESS_WARNING_PREFIX = "⚠ 미이행:";
export const PROPOSAL_SCOPE_WARNING_PREFIX = "⚠ 범위:";

export interface ProposalCompletenessCall {
  readonly name: string;
  readonly args: Record<string, unknown>;
  readonly result: {
    readonly ok: boolean;
    readonly diff?: ChangeSummary;
    readonly data?: unknown;
  };
}

export interface ProposalCompletenessInput {
  readonly requestText?: string;
  readonly assistantText?: string;
  readonly buildSpec?: BuildSpec | null;
  /** Plural session-owned selection; when supplied, supersedes the legacy single spec. */
  readonly buildSpecs?: readonly BuildSpec[];
  /**
   * 이번 턴의 의도 선언(모델이 읽은 것). 있으면 「변경을 기대하는 요청인가」「실내 신축인가」「수정인가」를
   * 선언 필드로 판정한다. 없을 때만(선언자 없는 세션·단독 테스트) 문장 휴리스틱으로 떨어진다.
   */
  readonly intent?: IntentDeclaration | null;
  readonly calls: readonly ProposalCompletenessCall[];
  /** Host-owned current tool-applied project (draft + applied milestones), never model claims. */
  readonly project?: Project;
}

export function proposalCompletenessWarnings(input: ProposalCompletenessInput): string[] {
  const intent = input.intent && input.intent.source === "llm" ? input.intent : null;
  // Both session gates and the runner must count user requests, not editor facts.
  const requestText = stripContextFooter(input.requestText ?? "");
  const specs = input.buildSpecs ?? (input.buildSpec ? [input.buildSpec] : []);
  const base = specs.length > 0
    ? specs.flatMap(spec => buildSpecCompletenessWarnings(spec, input.calls, input.buildSpecs !== undefined, input.project))
    : heuristicCompletenessWarnings(requestText, input.calls, input.assistantText ?? "", intent);
  return dedupe([
    ...base,
    ...interiorCompletenessWarnings(requestText, input.calls, intent),
    ...questGraphCompletenessWarnings(input.calls),
  ]);
}

export function proposalCompletenessWarningLines(
  calls: readonly ProposalCompletenessCall[],
  extraWarnings: readonly string[] = []
): string[] {
  return dedupe([
    ...calls.flatMap((call) => call.result.diff?.warnings ?? []),
    ...extraWarnings,
  ].filter(isProposalCompletenessWarning));
}

function isAllDigits(s: string): boolean {
  if (!s.length) return false;
  for (let i = 0; i < s.length; i += 1) {
    const c = s.charCodeAt(i);
    if (c < 48 || c > 57) return false;
  }
  return true;
}

function isLockedPreservedWarning(warning: string): boolean {
  const prefix = "잠긴 항목 ";
  const suffix = "개 보존됨";
  return warning.startsWith(prefix) && warning.endsWith(suffix)
    && isAllDigits(warning.slice(prefix.length, warning.length - suffix.length));
}

export function isProposalCompletenessWarning(warning: string): boolean {
  return (
    warning.startsWith(PROPOSAL_COMPLETENESS_WARNING_PREFIX) ||
    warning.startsWith(PROPOSAL_SCOPE_WARNING_PREFIX) ||
    isLockedPreservedWarning(warning)
  );
}

export function proposalScopeCarryoverWarning(planLabel: string): string {
  return `${PROPOSAL_SCOPE_WARNING_PREFIX} 이 제안에는 이전 계획(${planLabel})이 포함되어 있습니다.`;
}

export function proposalHasChangedMap(calls: readonly ProposalCompletenessCall[], mapId: string): boolean {
  return calls.some((call) => changedRegionsForCall(call).some((region) => region.mapId === mapId));
}

/**
 * 이 호출들이 실제로 바꾼 영역 — "⚠ 미이행" 경고가 밑그림 에셋 이행을 판정할 때 쓰는 그 신호다.
 *
 * 청사진 턴 정산(editor/agentBlueprintRegions.appliedBlueprintRegions)이 같은 함수를 쓴다.
 * 두 표면이 서로 다른 계산으로 "이 에셋은 지어졌나" 를 답하면 한 화면에서 채팅은 "미이행",
 * 맵은 "완료 ✓" 가 되어 사용자가 어느 쪽을 믿을지 알 수 없다.
 * Already-satisfied maintenance is checked separately and never enters these changed regions.
 */
export function proposalChangedRegions(calls: readonly ProposalCompletenessCall[]): AffectedRegion[] {
  return calls.flatMap(changedRegionsForCall);
}

/** 이 호출이 무언가를 바꿨는가 — 성공 + 의미 있는 diff. 영역을 못 뽑는 호출과 구분해야 한다. */
export function proposalCallChangedSomething(call: ProposalCompletenessCall): boolean {
  return call.result.ok && hasMeaningfulDiff(call.result.diff);
}

const ASCII_CHANGE_VERBS = ["create", "add", "place", "build", "paint", "draw", "decorate", "remove", "delete", "clear", "set", "make"] as const;
const KO_CHANGE_VERBS = ["해줘", "해주세요", "만들", "생성", "추가", "배치", "놓아", "놔", "꾸며", "장식", "칠해", "그려", "지어", "파줘", "깔아", "정리", "삭제", "수정", "바꿔", "설정"] as const;

function isWordAscii(ch: string | undefined): boolean {
  if (!ch) return false;
  const c = ch.charCodeAt(0);
  return (c >= 48 && c <= 57) || (c >= 65 && c <= 90) || (c >= 97 && c <= 122) || ch === "_";
}

function hasAsciiWord(lower: string, words: readonly string[]): boolean {
  for (const w of words) {
    let from = 0;
    while (from <= lower.length - w.length) {
      const at = lower.indexOf(w, from);
      if (at < 0) break;
      if (!isWordAscii(at > 0 ? lower[at - 1] : undefined) && !isWordAscii(lower[at + w.length])) return true;
      from = at + 1;
    }
  }
  return false;
}

export function requestLikelyExpectsChange(text: string): boolean {
  const normalized = text.trim().toLowerCase();
  if (!normalized) return false;
  if (hasAsciiWord(normalized, ASCII_CHANGE_VERBS)) return true;
  return KO_CHANGE_VERBS.some((v) => normalized.includes(v));
}

export function buildSpecCompletenessWarnings(buildSpec: BuildSpec, calls: readonly ProposalCompletenessCall[], qualifyMap = false, project?: Project): string[] {
  const touchedRegions = calls.flatMap(changedRegionsForCall);
  const missing = buildSpec.assets.filter((asset) => !(alreadySatisfiedPaintCoverage(buildSpec.mapId, asset, calls, project)
    ?? assetTouched(buildSpec.mapId, asset, touchedRegions)));
  if (missing.length === 0) return [];
  return [`${PROPOSAL_COMPLETENESS_WARNING_PREFIX} ${qualifyMap ? `${buildSpec.mapId}: ` : ""}${formatMissingSpecAssets(missing)}`];
}

/**
 * Explicit-cell terrain maintenance is placement coverage, not construction/change evidence.
 * Matching host-verified repairs may contribute exact cells, never an unrelated changed
 * rectangle or replacement tile. Other asset kinds and unbounded paint modes retain the old lint.
 */
function alreadySatisfiedPaintCoverage(mapId: string, asset: SpecAsset, calls: readonly ProposalCompletenessCall[], project?: Project): boolean | null {
  if (!project || asset.kind !== "terrain" || !asset.layer || (asset.shape && asset.shape !== "rect")) return null;
  const region = { mapId, x: asset.x, y: asset.y, w: asset.w, h: asset.h };
  const candidates = calls.filter(call => call.name === "paint_tiles" && call.args.mapId === mapId
    && call.args.mode === "cells" && call.result.diff?.tilesChanged === 0 && !hasMeaningfulDiff(call.result.diff)
    && Array.isArray(call.args.cells) && call.args.cells.some(cell => {
      const point = pointValue(cell);
      return point !== null && intersects(region, { mapId, ...point, w: 1, h: 1 });
    }));
  if (candidates.length === 0) return null;
  const map = project.maps[mapId];
  if (!map) return false;
  const repairs = calls.filter(call => call.name === "paint_tiles" && call.args.mapId === mapId
    && call.args.mode === "cells" && (call.result.diff?.tilesChanged ?? 0) > 0 && Array.isArray(call.args.cells));
  const covered = new Set<string>();
  const targets = new Set<number>();
  // Validate maintenance targets first so a real matching repair can recover partial coverage.
  for (const call of [...candidates, ...repairs]) {
    const data = isRecord(call.result.data) ? call.result.data : null;
    const tile = numberValue(call.args.tile);
    const requestedLayer = call.args.layer;
    if (!call.result.ok || data?.skippedClusterCells !== 0 || tile === null || !Number.isInteger(tile) || tile < 0
      || paintLayerGroup(requestedLayer) === null) continue;
    // Historical execution evidence, not requested layer or mutable tileset metadata.
    // 영수증은 "1".."4"(MZ 4층) 또는 옛 "lower"/"upper". 명세 에셋 층은 lower/upper 라 1·3층만 비교된다.
    const layer = paintLayerGroup(data.effectiveLayer);
    if (layer === null || layer !== asset.layer) continue;
    const cells = (call.args.cells as unknown[]).map(pointValue);
    if (cells.some(cell => cell === null || !Number.isInteger(cell.x) || !Number.isInteger(cell.y))) continue;
    const uniqueCells = new Set(cells.flatMap(cell => cell ? [`${cell.x},${cell.y}`] : []));
    if (typeof data.tilesTouched !== "number" || data.tilesTouched < uniqueCells.size) continue;
    if (call.result.diff?.tilesChanged === 0) targets.add(tile);
    else if (!targets.has(tile)) continue;
    const tiles = layer === "lower" ? map.lowerTiles : map.upperTiles;
    for (const cell of cells) {
      if (cell && cell.x >= 0 && cell.y >= 0 && cell.x < map.width && cell.y < map.height
        && tiles[cell.y * map.width + cell.x] === tile) covered.add(`${cell.x},${cell.y}`);
    }
  }
  for (let y = asset.y; y < asset.y + asset.h; y += 1) {
    for (let x = asset.x; x < asset.x + asset.w; x += 1) {
      if (!covered.has(`${x},${y}`)) return false;
    }
  }
  return true;
}

/** paint_tiles 층 인자·영수증 → 명세 층(lower/upper). 2·4층(겹침 층)은 명세 층이 아니라 null. */
function paintLayerGroup(value: unknown): "lower" | "upper" | null {
  if (value === "lower" || value === "1") return "lower";
  if (value === "upper" || value === "3") return "upper";
  return null;
}

function heuristicCompletenessWarnings(
  requestText: string,
  calls: readonly ProposalCompletenessCall[],
  assistantText: string,
  intent: IntentDeclaration | null,
): string[] {
  const changedCalls = calls.filter((call) => call.result.ok && hasMeaningfulDiff(call.result.diff));
  const requestedCount = requestedPlacementCount(requestText);
  if (changedCalls.length === 0) {
    // 의도 확인 질문(선택지)은 0-변경이 정상 — 미이행으로 보지 않는다.
    if (assistantTextLooksLikeIntentClarify(assistantText)) return [];
    const promised = endsWithProgressPromise(assistantText);
    if (promised) {
      return [`${PROPOSAL_COMPLETENESS_WARNING_PREFIX} 진행을 약속했지만 실제 변경이 없습니다(체인지셋 0건). 질문 대신 실행했어야 합니다.`];
    }
    const proceedInstruction = isProceedInstruction(requestText);
    const expectsChange = intent ? intent.mode === "create" || intent.mode === "modify" : requestLikelyExpectsChange(requestText);
    if (!proceedInstruction && !expectsChange && requestedCount === null) return [];
    const hint = proceedInstruction ? " 진행 지시였으므로 질문 대신 실행했어야 합니다." : "";
    return [`${PROPOSAL_COMPLETENESS_WARNING_PREFIX} 실제 변경이 없습니다(체인지셋 0건).${hint}`];
  }

  if (requestedCount === null) return [];
  const actualCount = actualPlacementCount(changedCalls);
  if (!isClearlyShort(requestedCount, actualCount)) return [];
  return [`${PROPOSAL_COMPLETENESS_WARNING_PREFIX} 요청 수량 ${requestedCount}개 대비 실제 배치 ${actualCount}개입니다.`];
}

const INTERIOR_ROOM_TOOL_NAMES = new Set([
  "build_hand_interior_room",
  "build_wizarding_space",
  "build_gothic_place",
]);

function interiorCompletenessWarnings(
  _requestText: string,
  calls: readonly ProposalCompletenessCall[],
  intent: IntentDeclaration | null,
): string[] {
  // 실내 신축 여부는 선언이 정한다. 선언이 없으면 이 경고를 내지 않는다 — 「여관」「침실」 낱말 정규식으로
  // 실내를 추측하던 경로가 수정 요청에 「새 실내 맵을 시공하세요」를 붙여 신축을 밀어붙였다(2026-08-29).
  if (!intent || intent.mode !== "create") return [];
  if (intent.space !== "interior") return [];
  const okCalls = calls.filter((call) => call.result.ok);
  if (okCalls.some((call) => INTERIOR_ROOM_TOOL_NAMES.has(call.name))) return [];
  const onlyEmptyMap =
    okCalls.length > 0
    && okCalls.every((call) => call.name === "create_map" || call.name === "generate_map" || call.name === "set_build_spec")
    && okCalls.some((call) => call.name === "create_map" || call.name === "generate_map");
  if (onlyEmptyMap) {
    return [`${PROPOSAL_COMPLETENESS_WARNING_PREFIX} 실내 요청인데 빈 맵만 만들었습니다. 실내 세션 툴로 방·가구까지 시공하세요.`];
  }
  return [];
}

function questGraphCompletenessWarnings(calls: readonly ProposalCompletenessCall[]): string[] {
  if (calls.some((call) => call.result.ok && call.name === "define_quest")) return [];
  const newStoryFlags = calls.filter((call) => {
    if (!call.result.ok || call.name !== "declare_story_flag") return false;
    const action = typeof call.args.action === "string" ? call.args.action : "declare";
    return action === "declare";
  }).length;
  if (newStoryFlags < 3) return [];
  return [`${PROPOSAL_COMPLETENESS_WARNING_PREFIX} 퀘스트 그래프 등록 권장 — 이번 턴에서 storyFlag ${newStoryFlags}개를 새로 등록했지만 define_quest가 없습니다.`];
}

function formatMissingSpecAssets(missing: readonly SpecAsset[]): string {
  const listed = missing.slice(0, 3).map(describeAsset);
  const suffix = missing.length > listed.length ? ` 외 ${missing.length - listed.length}개` : "";
  return `밑그림 에셋 ${listed.join(", ")}${suffix} 영역을 변경하지 않았습니다.`;
}

function describeAsset(asset: SpecAsset): string {
  return `'${asset.id}'(${asset.kind}) (${asset.x},${asset.y}) ${asset.w}×${asset.h}`;
}

function assetTouched(mapId: string, asset: SpecAsset, touchedRegions: readonly AffectedRegion[]): boolean {
  const assetRegion: AffectedRegion = { mapId, x: asset.x, y: asset.y, w: asset.w, h: asset.h };
  return touchedRegions.some((region) => intersects(assetRegion, region));
}

function changedRegionsForCall(call: ProposalCompletenessCall): AffectedRegion[] {
  if (!call.result.ok || !hasMeaningfulDiff(call.result.diff)) return [];
  const known = regionsFromKnownCall(call);
  if (known !== null) return known.filter(isNonEmptyRegion);
  return affectedRegions(call.name, call.args).filter(isNonEmptyRegion);
}

function regionsFromKnownCall(call: ProposalCompletenessCall): AffectedRegion[] | null {
  const mapId = stringValue(call.args.mapId);
  if (mapId === null) return null;

  // Explicit cells win over optional from/to: sparse rows are not their bounding box.
  if (call.name === "paint_tiles") {
    if (call.args.mode === "cells") {
      return Array.isArray(call.args.cells) ? call.args.cells.flatMap(cell => {
        const point = pointValue(cell);
        return point ? [{ mapId, ...point, w: 1, h: 1 }] : [];
      }) : [];
    }
    const from = call.args.from as unknown as { readonly x?: unknown; readonly y?: unknown } | undefined;
    const to = call.args.to as unknown as { readonly x?: unknown; readonly y?: unknown } | undefined;
    if (from && to && typeof from.x === "number" && typeof from.y === "number" && typeof to.x === "number" && typeof to.y === "number") {
      const rx = Math.min(from.x, to.x);
      const ry = Math.min(from.y, to.y);
      const rw = Math.abs(to.x - from.x) + 1;
      const rh = Math.abs(to.y - from.y) + 1;
      return [{ mapId, x: rx, y: ry, w: rw, h: rh }];
    }
    return [{ mapId, x: 0, y: 0, w: 1, h: 1 }]; // 유효 좌표가 없어도 같은 맵 쓰기는 carryover 대상
  }
  if (call.name === "paint_road" || call.name === "tile_road" || call.name === "lay_path") return roadRegions(mapId, call.args.points);
  // 타일 v3 공정 프리미티브(V3B): rect/자동 감지 영역은 result.data가 실측 영역을 준다.
  if (call.name === "build_wall") return rectRegion(mapId, call.args.rect);
  if (call.name === "build_roof") return v3DataRegion(mapId, call.result.data, "roofRegion") ?? rectRegion(mapId, call.args.wallRect);
  if (call.name === "place_door" || call.name === "place_window") {
    const at = pointValue(call.args.at);
    return at === null ? [] : [{ mapId, x: at.x, y: at.y, w: 1, h: 1 }];
  }
  if (call.name === "place_props") return scatterRegions(mapId, call.args, call.result.data);
  if (call.name === "fill_region" || call.name === "tile_erase") return rectRegion(mapId, call.args.rect);
  if (call.name === "build_house") return originRect(mapId, call.args, numberValue(call.args.width), numberValue(call.args.height));
  // 타일 v2: tile_structure는 kind로 v1 4종을 통합한다.
  if (call.name === "tile_structure") {
    const kind = stringValue(call.args.kind);
    if (kind === "house") return originRect(mapId, call.args, numberValue(call.args.width), numberValue(call.args.height));
    return originRect(mapId, call.args, 1, 1);
  }
  if (call.name === "scatter_object" || call.name === "tile_scatter") return scatterRegions(mapId, call.args, call.result.data);
  if (call.name === "place_npc" || call.name === "make_villager") return [actualPointRegion(mapId, call)];
  if (call.name === "place_battle_blocker") return pointRegion(mapId, call.args.x, call.args.y);

  // create_map/generate_map are intentionally not treated as fulfilling BuildSpec
  // assets: a full-map grass/wall initialization should not hide missing houses,
  // ponds, roads, or decorations.
  if (call.name === "create_map" || call.name === "generate_map") return [];
  return null;
}

function originRect(mapId: string, args: Record<string, unknown>, w: number | null, h: number | null): AffectedRegion[] {
  const origin = pointValue(args.origin);
  if (origin === null || w === null || h === null) return [];
  return [{ mapId, x: origin.x, y: origin.y, w, h }];
}

// {x,y,w,h} 값(인자 rect/데이터 영역)을 AffectedRegion으로. 형식이 아니면 빈 배열.
function rectRegion(mapId: string, value: unknown): AffectedRegion[] {
  if (!isRecord(value)) return [];
  const x = numberValue(value.x);
  const y = numberValue(value.y);
  const w = numberValue(value.w);
  const h = numberValue(value.h);
  return x === null || y === null || w === null || h === null ? [] : [{ mapId, x, y, w, h }];
}

// v3 프리미티브 result.data의 실측 영역(예: build_roof data.roofRegion). 없으면 null.
function v3DataRegion(mapId: string, data: unknown, key: string): AffectedRegion[] | null {
  if (!isRecord(data)) return null;
  const region = rectRegion(mapId, data[key]);
  return region.length > 0 ? region : null;
}

function scatterRegions(mapId: string, args: Record<string, unknown>, data: unknown): AffectedRegion[] {
  const placed = isRecord(data) && typeof data.placed === "number" ? data.placed : 1;
  if (placed <= 0) return [];
  const area = isRecord(args.area) ? args.area : null;
  if (area === null) return [];
  const x = numberValue(area.x);
  const y = numberValue(area.y);
  const w = numberValue(area.w);
  const h = numberValue(area.h);
  return x === null || y === null || w === null || h === null ? [] : [{ mapId, x, y, w, h }];
}

function actualPointRegion(mapId: string, call: ProposalCompletenessCall): AffectedRegion {
  const data = isRecord(call.result.data) ? call.result.data : null;
  const x = data ? numberValue(data.x) ?? call.args.x : call.args.x;
  const y = data ? numberValue(data.y) ?? call.args.y : call.args.y;
  return pointRegion(mapId, x, y)[0] ?? { mapId, x: 0, y: 0, w: 0, h: 0 };
}

function pointRegion(mapId: string, xValue: unknown, yValue: unknown): AffectedRegion[] {
  const x = numberValue(xValue);
  const y = numberValue(yValue);
  return x === null || y === null ? [] : [{ mapId, x, y, w: 1, h: 1 }];
}

function roadRegions(mapId: string, pointsValue: unknown): AffectedRegion[] {
  if (!Array.isArray(pointsValue)) return [];
  const points = pointsValue.map(pointValue);
  if (points.some((point) => point === null)) return [];
  const typed = points as { x: number; y: number }[];
  if (typed.length === 0) return [];
  const regions: AffectedRegion[] = [];
  for (let i = 0; i < typed.length; i += 1) {
    const cells = i === 0 ? [typed[0]] : lineCells(typed[i - 1], typed[i]);
    for (const cell of cells) regions.push({ mapId, x: cell.x, y: cell.y, w: 1, h: 1 });
  }
  return regions;
}

function lineCells(from: { x: number; y: number }, to: { x: number; y: number }): { x: number; y: number }[] {
  const cells: { x: number; y: number }[] = [];
  let x = from.x;
  let y = from.y;
  const dx = Math.abs(to.x - from.x);
  const dy = Math.abs(to.y - from.y);
  const sx = from.x < to.x ? 1 : -1;
  const sy = from.y < to.y ? 1 : -1;
  let err = dx - dy;
  while (true) {
    cells.push({ x, y });
    if (x === to.x && y === to.y) break;
    const e2 = err * 2;
    if (e2 > -dy) {
      err -= dy;
      x += sx;
    }
    if (e2 < dx) {
      err += dx;
      y += sy;
    }
  }
  return cells;
}

function hasMeaningfulDiff(diff: ChangeSummary | undefined): boolean {
  if (!diff) return false;
  return (
    diff.tilesChanged > 0 ||
    (diff.mapPropertiesChanged ?? 0) > 0 ||
    (diff.audioDescriptionsChanged ?? 0) > 0 ||
    (diff.monsterMetadataChanged ?? 0) > 0 ||
    diff.eventsAdded > 0 ||
    diff.eventsModified > 0 ||
    diff.eventsRemoved > 0 ||
    diff.mapsAdded > 0 ||
    diff.mapsRemoved > 0 ||
    diff.dbRecordsChanged > 0 ||
    diff.tilesetsChanged > 0 ||
    diff.switchesAdded > 0 ||
    diff.variablesAdded > 0 ||
    diff.worldEntitiesAdded > 0 ||
    diff.worldEntitiesModified > 0 ||
    diff.palettePresetsAdded > 0 ||
    diff.palettePresetsModified > 0 ||
    diff.endingsChanged > 0 ||
    diff.sessionChanged ||
    diff.systemChanged
  );
}

function stripFencesAndQuotes(text: string): string {
  let out = text;
  for (const fence of ["```", "~~~"] as const) {
    while (true) {
      const start = out.indexOf(fence);
      if (start < 0) break;
      const end = out.indexOf(fence, start + 3);
      out = end < 0 ? `${out.slice(0, start)} ` : `${out.slice(0, start)} ${out.slice(end + 3)}`;
    }
  }
  const lines = out.split("\n").map((line) => (line.trimStart().startsWith(">") ? " " : line));
  out = lines.join("\n");
  const pairs: readonly (readonly [string, string])[] = [
    ['"', '"'], ["'", "'"], ["“", "”"], ["‘", "’"], ["「", "」"], ["`", "`"],
  ];
  let clean = "";
  let i = 0;
  while (i < out.length) {
    const pair = pairs.find(([open]) => out[i] === open);
    if (pair) {
      const close = out.indexOf(pair[1], i + 1);
      const nl = out.indexOf("\n", i + 1);
      const allowNewline = pair[0] === "“" || pair[0] === "‘" || pair[0] === "「";
      if (close > i && (allowNewline || nl < 0 || close < nl)) {
        clean += " ";
        i = close + 1;
        continue;
      }
    }
    clean += out[i];
    i += 1;
  }
  return clean;
}

function stripDimensionPairs(text: string): string {
  let out = "";
  let i = 0;
  while (i < text.length) {
    if (text[i]! >= "0" && text[i]! <= "9") {
      let j = i;
      while (j < text.length && text[j]! >= "0" && text[j]! <= "9") j += 1;
      let k = j;
      while (k < text.length && text[k] === " ") k += 1;
      if (text[k] === "x" || text[k] === "X" || text[k] === "×") {
        let m = k + 1;
        while (m < text.length && text[m] === " ") m += 1;
        let end = m;
        while (end < text.length && text[end]! >= "0" && text[end]! <= "9") end += 1;
        if (end > m) { out += " "; i = end; continue; }
      }
    }
    out += text[i];
    i += 1;
  }
  return out;
}

const CLAUSE_BREAK_CHARS = new Set([".", "!", "?", ";", "\n"]);
const CLAUSE_BREAK_SUFFIXES = ["하고", "하며", "있고", "이고", "지만", "두고", "두며", "한 채", "한 뒤"] as const;
const PLACEMENT_ACTION_HEADS = ["배치", "추가", "생성", "설치"] as const;
const PLACEMENT_ACTION_TAILS = ["해", "하", "할", "부탁"] as const;
const PLACEMENT_DIRECT_KO = ["만들어", "만들자", "만들고", "지어", "심어", "놓아", "놔"] as const;
const PLACEMENT_DIRECT_EN = ["add", "place", "build", "create", "plant"] as const;
const PRESERVE_KO = ["보존", "유지", "그대로", "소비", "소모", "사용", "차감", "인벤토리", "소지", "보유"] as const;
const PRESERVE_EN = ["inventory", "consume", "keep", "preserve"] as const;
const COUNT_UNITS = ["개체", "그루", "송이", "마리", "채", "명", "곳", "개", "대"] as const;

function splitRequestClauses(text: string): string[] {
  const out: string[] = [];
  let cur = "";
  for (let i = 0; i < text.length; i += 1) {
    const ch = text[i]!;
    if (CLAUSE_BREAK_CHARS.has(ch)) {
      if (cur.trim()) out.push(cur);
      cur = "";
      continue;
    }
    cur += ch;
    if ((ch === " " || ch === "\t") && CLAUSE_BREAK_SUFFIXES.some((s) => cur.trimEnd().endsWith(s))) {
      out.push(cur.trimEnd());
      cur = "";
    }
  }
  if (cur.trim()) out.push(cur);
  return out;
}

function clauseIsPlacement(clause: string): boolean {
  const low = clause.toLowerCase();
  let hasAction = hasAsciiWord(low, PLACEMENT_DIRECT_EN) || PLACEMENT_DIRECT_KO.some((k) => clause.includes(k));
  if (!hasAction) {
    for (const head of PLACEMENT_ACTION_HEADS) {
      let from = 0;
      while (from <= clause.length - head.length) {
        const at = clause.indexOf(head, from);
        if (at < 0) break;
        const rest = clause.slice(at + head.length).trimStart();
        if (rest.length === 0 || PLACEMENT_ACTION_TAILS.some((t) => rest.startsWith(t))) { hasAction = true; break; }
        from = at + 1;
      }
      if (hasAction) break;
    }
  }
  if (!hasAction) return false;
  if (PRESERVE_KO.some((k) => clause.includes(k)) || hasAsciiWord(low, PRESERVE_EN)) return false;
  return true;
}

function extractUnitCounts(clause: string): number[] {
  const counts: number[] = [];
  let i = 0;
  while (i < clause.length) {
    if (clause[i]! >= "0" && clause[i]! <= "9") {
      let j = i;
      while (j < clause.length && clause[j]! >= "0" && clause[j]! <= "9") j += 1;
      const digits = clause.slice(i, j);
      if (digits.length >= 1 && digits.length <= 3) {
        let k = j;
        while (k < clause.length && (clause[k] === " " || clause[k] === "\t")) k += 1;
        const unit = COUNT_UNITS.find((u) => clause.startsWith(u, k));
        if (unit) {
          const val = Number.parseInt(digits, 10);
          if (Number.isInteger(val) && val > 0) counts.push(val);
          i = k + unit.length;
          continue;
        }
      }
      i = j;
      continue;
    }
    i += 1;
  }
  return counts;
}

function requestedPlacementCount(text: string): number | null {
  const request = stripDimensionPairs(stripFencesAndQuotes(text));
  const placements = splitRequestClauses(request).filter(clauseIsPlacement);
  const counts = placements.flatMap(extractUnitCounts);
  if (counts.length === 0) return null;
  return counts.reduce((total, count) => total + count, 0);
}

function actualPlacementCount(calls: readonly ProposalCompletenessCall[]): number {
  return calls.reduce((total, call) => total + actualPlacementCountForCall(call), 0);
}

function actualPlacementCountForCall(call: ProposalCompletenessCall): number {
  if (call.name === "scatter_object" || call.name === "tile_scatter" || call.name === "place_props") {
    const data = isRecord(call.result.data) ? call.result.data : null;
    return typeof data?.placed === "number" && data.placed > 0 ? data.placed : 0;
  }
  if (call.name === "place_npc" || call.name === "make_villager" || call.name === "place_battle_blocker") return call.result.diff?.eventsAdded ?? 1;
  if (call.name === "build_house" || call.name === "tile_structure" || call.name === "build_wall") return 1;
  if ((call.name === "paint_tiles" || call.name === "tile_paint") && call.args.mode === "cells" && Array.isArray(call.args.cells)) return call.args.cells.length;
  return 0;
}

const PROCEED_PHRASES = ["진행해", "진행하라고", "계속해", "계속 진행", "이어서 해", "이어 해", "그대로 해", "좋아 진행", "오케이 진행", "ok 진행", "정리하고 만들어"] as const;
const PROMISE_ENDINGS = ["잠시만 기다려 주세요", "잠시만요", "다시 설계하겠습니다", "설계하겠습니다", "진행하겠습니다", "처리하겠습니다", "만들겠습니다", "하겠습니다", "하겠어요"] as const;

function collapseSpaces(text: string): string {
  let out = "";
  let inSpace = true;
  for (const ch of text) {
    if (ch <= " " || ch === "\u00a0" || ch === "\u3000") {
      if (!inSpace) { out += " "; inSpace = true; }
    } else {
      out += ch;
      inSpace = false;
    }
  }
  return out.endsWith(" ") ? out.slice(0, -1) : out;
}

function isProceedInstruction(text: string): boolean {
  const normalized = collapseSpaces(text.normalize("NFKC").toLowerCase());
  if (!normalized) return false;
  return PROCEED_PHRASES.some((p) => normalized.includes(p));
}

function endsWithProgressPromise(text: string): boolean {
  let s = collapseSpaces(text);
  while (s.length > 0 && ".!?。… ".includes(s[s.length - 1]!)) s = s.slice(0, -1);
  return PROMISE_ENDINGS.some((ending) => s.endsWith(ending));
}

/** 집 vs 실내 등 의도 확인 턴 — 체인지셋 0건 경고 면제. */
function assistantTextLooksLikeIntentClarify(text: string): boolean {
  const trimmed = text.trim();
  if (!trimmed) return false;
  // 원탭 선택지를 붙인 되묻기(의도 선언의 clarify)는 변경 0건이 정상이다.
  return trimmed.includes(QUICK_REPLY_MARKER);
}

function isClearlyShort(expected: number, actual: number): boolean {
  if (actual >= expected) return false;
  if (expected <= 3) return expected - actual >= 1;
  return expected - actual >= 2 && actual < Math.ceil(expected * 0.6);
}

function intersects(a: AffectedRegion, b: AffectedRegion): boolean {
  if (a.mapId !== b.mapId) return false;
  return a.x < b.x + b.w && a.x + a.w > b.x && a.y < b.y + b.h && a.y + a.h > b.y;
}

function isNonEmptyRegion(region: AffectedRegion): boolean {
  return region.w > 0 && region.h > 0;
}

function pointValue(value: unknown): { x: number; y: number } | null {
  if (!isRecord(value)) return null;
  const x = numberValue(value.x);
  const y = numberValue(value.y);
  return x === null || y === null ? null : { x, y };
}

function stringValue(value: unknown): string | null {
  return typeof value === "string" && value.length > 0 ? value : null;
}

function numberValue(value: unknown): number | null {
  return typeof value === "number" && Number.isFinite(value) ? value : null;
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function dedupe(values: readonly string[]): string[] {
  return [...new Set(values)];
}
