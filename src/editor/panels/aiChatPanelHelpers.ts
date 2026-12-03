// editor/panels/aiChatPanelHelpers.ts
// aiChatPanel 순수 헬퍼·타입·감사 로그 유틸. DOM 클로저 밖 재사용 가능 로직만 둔다.

import {
  AssistantSession,
  METADATA_ONLY_TOOLS,
  type AuditEntry,
  type ProposedCall,
  type SessionEvent,
} from "@/ai/assistantSession";
import { isAssistantEndpointReady, type AssistantConnectionReadiness } from "@/ai/assistantEndpoint";
import { loadAiConfig } from "@/ai/llmClient";
import type { AiConfig } from "@/ai/llmClient";
import { editorState } from "@/editor/editorState";
import { clearAgentBlueprint } from "@/editor/agentBlueprint";
import { clearAgentGhostPreview, replaceAgentGhostPreviewFromProjectDiff, setAgentGhostDraftMapProvider } from "@/editor/agentGhostPreview";
import { regionPreviewProject } from "@/editor/regionTask/regionPreviewSelection";
import type { PendingRegionApply } from "@/editor/regionTask/pendingRegionApply";
import { getTool } from "@/editor/tools";
import { showConfirm } from "@/editor/ui/modal";
export { showConfirm };
import { store } from "@/project/store";
import { hasExtraLayers, layerTileAt, shadowAt } from "@/project/mapLayers";
import type { GameMap, Project } from "@/project/types";
import { editorIntlLocale, type SupportedLocale } from "@/i18n/locale";
import { getLocale } from "@/i18n";
import { el } from "@/util/dom";
import {
  mapIdCreatedByCall,
  mapIdsReferencedByCall,
  positive,
} from "./aiProposalSummary";

export const SESSION_BACKUP_KEY = "oprn:ai-session-backup";
export const VOLATILE_OVERLAY_IDLE_MS = 12000;
export const STUDIO_MODE_KEY = "oprn:ai-studio";

export const MAP_TILE_TOOLS = new Set([
  "design_terrain", "place_terrain_house", "lay_terrain_road", "place_terrain_ramp", "resize_terrain_house_roof",
  "paint_tiles", "paint_road", "scatter_object", "build_house", "clear_region", "resize_map",
  "tile_paint", "tile_road", "tile_scatter", "tile_structure",
  "build_wall", "build_roof", "place_door", "place_window", "lay_path", "place_props", "fill_region", "tile_erase",
  "stamp_layer_block", "paint_shadow",
]);

export function isWriteTool(name: string): boolean {
  return getTool(name)?.mode === "write";
}

// 준비 판정의 선언 지점은 ai/assistantEndpoint 다. 이 이름은 패널·모달 여덟 군데가 쓰고 있어
// 그대로 남기고 위임한다 — 판정 규칙을 여기 다시 적으면 표면마다 갈라지던 원래 문제로 돌아간다.
export function isAiConfigReady(
  config: AiConfig,
  connectionStatus?: AssistantConnectionReadiness,
): boolean {
  return isAssistantEndpointReady(config, connectionStatus);
}

export function phaseStatusText(phase: Extract<SessionEvent, { type: "phase" }>["value"]): string {
  // 모델 코드는 상태줄 노이즈 — 사용자에게는 단계만.
  if (phase === "plan") return "계획 중";
  if (phase === "execute") return "실행 중";
  return "검수 중";
}

/** 채팅 말풍선으로 올릴 가치가 있는 status 문구인지. 대부분은 상태줄만으로 충분. */
export function shouldShowStatusInChat(text: string): boolean {
  const t = text.trim();
  if (!t) return false;
  // 재시도·예산 소진·사용자 중단처럼 행동 변경이 필요할 때만 로그에 남긴다.
  if (/재시도|중단|오류|실패|토큰|예산|API 키|인증|일부만 제안|이어서 요청|요청이 커서/u.test(t)) return true;
  return false;
}

/** 조회성(읽기) 툴 — 펼친 도구 목록에서 줄여 보여 쓰기 작업 위주로 읽히게 한다. */
export function isReadOnlyToolNoise(name: string): boolean {
  return /^(get_|list_|show_|query_|analyze_|tile_query|lint_|inspect_worker$|delegate_worker$|cancel_worker$)/u.test(name);
}

export function displayUserAuditText(text: string): string {
  return text.split(/\n\n\[컨텍스트\]/u)[0] ?? text;
}

// 세션 시작 시 프로젝트 스냅샷 1회 백업(기존 자동저장과 별도 슬롯). 용량 초과 시 조용히 생략.
export function backupProjectSnapshot(): void {
  if (typeof localStorage === "undefined") return;
  try {
    localStorage.setItem(
      SESSION_BACKUP_KEY,
      JSON.stringify({ at: new Date().toISOString(), project: store.getCurrent() })
    );
  } catch {
    /* quota 초과 등 — 백업 실패는 치명적이지 않으므로 무시 */
  }
}

export function proposalHasMapTileChanges(calls: readonly ProposedCall[]): boolean {
  return calls.some((call) => MAP_TILE_TOOLS.has(call.name) && positive(call.result.diff?.tilesChanged) > 0);
}

/** 2층·4층·그림자 칸 비교. 없는 칸 = 빈칸(layerTileAt·shadowAt 이 그렇게 읽는다). */
function sameExtraLayers(base: GameMap, next: GameMap, cells: number): boolean {
  if (!hasExtraLayers(base) && !hasExtraLayers(next)) return true;
  for (let i = 0; i < cells; i += 1) {
    if (layerTileAt(base, 2, i) !== layerTileAt(next, 2, i) || layerTileAt(base, 4, i) !== layerTileAt(next, 4, i)) return false;
    if (shadowAt(base, i) !== shadowAt(next, i)) return false;
  }
  return true;
}

export function firstMapWithTileDiff(before: Project, after: Project): string | null {
  const ids = new Set([...Object.keys(before.maps), ...Object.keys(after.maps)]);
  for (const mapId of ids) {
    const base = before.maps[mapId];
    const next = after.maps[mapId];
    if (!base || !next) return mapId;
    if (base.width !== next.width || base.height !== next.height) return mapId;
    const cells = Math.min(base.lowerTiles.length, next.lowerTiles.length);
    for (let i = 0; i < cells; i += 1) {
      if (base.lowerTiles[i] !== next.lowerTiles[i] || base.upperTiles[i] !== next.upperTiles[i]) return mapId;
    }
    // 2층·4층·그림자만 바뀐 제안도 미리보기 맵을 갖는다(옛 맵은 셋 다 없어 바로 넘어간다).
    if (!sameExtraLayers(base, next, cells)) return mapId;
  }
  return null;
}

export function proposalPreviewMapId(calls: readonly ProposedCall[], before: Project, after: Project): string | null {
  if (proposalHasMapTileChanges(calls)) {
    for (const call of calls) {
      for (const mapId of mapIdsReferencedByCall(call)) {
        if (before.maps[mapId] || after.maps[mapId]) return mapId;
      }
      const created = mapIdCreatedByCall(call);
      if (created && after.maps[created]) return created;
    }
    return after.startMapId && after.maps[after.startMapId] ? after.startMapId : null;
  }
  return firstMapWithTileDiff(before, after);
}

export function hasDestructiveCall(calls: readonly ProposedCall[]): boolean {
  return calls.some((call) => call.destructive);
}

export function aiHistoryLabel(calls: readonly ProposedCall[]): string {
  const first = calls[0];
  const summary = first?.summary.trim() || first?.name || "변경";
  const short = summary.length > 28 ? `${summary.slice(0, 28)}…` : summary;
  return calls.length > 1 ? `AI: ${short} 외 ${calls.length - 1}건` : `AI: ${short}`;
}

export function currentHistoryMapId(): string | null {
  const project = store.getCurrent();
  return editorState.get().currentMapId ?? project.startMapId ?? null;
}

// 타일 지식(메타데이터) 전용 툴 목록은 assistantSession과 공유한다(제안 카드 없이 즉시 반영되는 계열).
export function isMetadataOnlyProposal(calls: readonly ProposedCall[]): boolean {
  return calls.length > 0 && calls.every((call) => METADATA_ONLY_TOOLS.has(call.name));
}

/** 클러스터 AI 모달 본문이 이미 확인 UI인 경고 — 이중 「승인 확인」 모달을 띄우지 않는다. */
export function isCardLevelApprovalWarning(warning: string): boolean {
  return (
    warning.includes("이대로 적용")
    || warning.includes("맵만 적용")
    || warning.includes("재료 합의")
    || warning.includes("맵 배치 초안")
    || warning.includes("목업")
    || warning.includes("자동 적용되지 않습니다")
    || warning.includes("맵에 이렇게 놓습니다")
  );
}

// 확인 모달 없음(2026-09: 변경 확인 팝업을 띄우지 않는 정책) — 경고가 있어도 바로 적용하고
// 복구는 되돌리기다. 동기 true를 돌려 수락 경로가 마이크로태스크로 미뤄지지 않게 한다
// (적용 직후 상태를 읽는 흐름 보존). 호출부는 `await confirmRuleApproval(...)` 그대로 둬도 된다.
export function confirmRuleApproval(warnings: readonly string[]): true {
  void warnings;
  return true;
}

export function attachCompletenessWarnings(calls: readonly ProposedCall[], warnings: readonly string[]): void {
  if (warnings.length === 0) return;
  const diff = calls.find((call) => call.result.diff)?.result.diff;
  if (!diff) return;
  for (const warning of warnings) {
    if (!diff.warnings.includes(warning)) diff.warnings.push(warning);
  }
}

// UI 상태 배지 전이 기록(결함 ⑬) — 적용 실패 같은 멈춤을 export 로그로 진단한다.
export interface StatusTransition {
  readonly at: string;
  readonly status: string;
}

// 누적 히스토리 + 현재 세션의 감사 항목(타임스탬프 포함) + UI 상태 전이 타임라인을 합쳐
// 내보내기 JSON을 만든다. 비었으면 null. (결함 ⑬ — 구조화 세션 로그 export)
export function combineAuditJson(
  history: readonly AuditEntry[],
  session: AssistantSession | null,
  model: string,
  statusTimeline: readonly StatusTransition[] = [],
  extra?: Record<string, unknown>
): string | null {
  const entries = [...history, ...(session?.getAuditEntries() ?? [])];
  if (entries.length === 0 && statusTimeline.length === 0 && !extra) return null;
  const payload: Record<string, unknown> = { model, exportedAt: new Date().toISOString(), entries, statusTimeline };
  if (extra) Object.assign(payload, extra);
  return JSON.stringify(payload, null, 2);
}

export interface ChatController {
  session: AssistantSession | null;
  // 폐기된(수락/거부) 세션들의 감사 항목 누적 — 내보내기가 세션 폐기 후에도 동작해야 한다.
  auditHistory: AuditEntry[];
  // UI 상태 배지 전이 타임라인(결함 ⑬) — 로그 export에 포함된다.
  statusTimeline: StatusTransition[];
}

export function exportCombinedAudit(controller: ChatController): string | null {
  return combineAuditJson(controller.auditHistory, controller.session, loadAiConfig().model, controller.statusTimeline);
}

// 세션을 버리기 전에 감사 항목을 회수한다.
export function dropSession(controller: ChatController, pendingRegion: PendingRegionApply | null = null): void {
  if (controller.session) controller.auditHistory.push(...controller.session.getAuditEntries());
  controller.session = null;
  clearAgentGhostPreview();
  // The caller owns the project boundary. Only a surviving independent region gets the surface back.
  // 그릴 대상은 전체 결과가 아니라 **지금 선택된 청크만 합성한 결과**다 — 검토 중 청크를 빼면
  // 캔버스도 그 칸을 원본으로 되돌려야 체크리스트와 같은 말을 한다(활성 투영이 없으면 전체 결과).
  // 공급자는 클로저라 호출 시점의 선택을 읽어야 한다 — 스냅숏을 잡으면 토글이 반영되지 않는다.
  setAgentGhostDraftMapProvider(pendingRegion ? (mapId) => regionPreviewProject(pendingRegion).maps[mapId] : null);
  if (pendingRegion) {
    replaceAgentGhostPreviewFromProjectDiff(pendingRegion.baseProject, regionPreviewProject(pendingRegion));
  }
  // 세션이 사라지면 그 세션의 밑그림(BuildSpec)도 사라진다 — 청사진의 수명은 스펙에 매여 있고
  // 새 대화·대화 복원·프로젝트 전환이 모두 이 함수를 지나간다.
  clearAgentBlueprint();
}

export function downloadJson(filename: string, json: string): void {
  const blob = new Blob([json], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const anchor = el("a", { attrs: { href: url, download: filename } });
  document.body.append(anchor);
  anchor.click();
  anchor.remove();
}

// 0건 프로포절 — 침묵 실패는 "완료"가 아니다. 별도 배너 + 다음 행동으로 승격.
export const EMPTY_PROPOSAL_NOTICE_DISMISS_MS = 12000;

export function renderEmptyProposalNotice(lines: readonly string[], onDismiss: () => void): HTMLElement {
  const retry = () => {
    const input = document.querySelector<HTMLTextAreaElement>(".ai-chat-input");
    input?.focus();
    // 되묻기 힌트를 입력창에 주입
    if (input && !input.value) input.placeholder = "예: 영역을 드래그로 지정한 뒤 '여기에 집 2채' 라고 해보세요";
  };
  return el("div", {
    class: "ai-proposal-card ai-proposal-empty ai-silenced-banner",
    dataset: { testid: "ai-proposal-empty-notice" },
    children: [
      el("div", {
        class: "ai-proposal-lines",
        children: [
          el("div", { class: "ai-proposal-title", text: "변경 없음 — 이유를 확인하세요" }),
          ...(lines.length > 0
            ? [el("div", {
                class: "ai-proposal-lines",
                children: lines.map((line) => el("div", { class: "ai-proposal-line", text: line })),
              })]
            : [el("div", { class: "ai-proposal-line", text: "모델이 변경 없이 종료했습니다. 영역 지정/스킬 선택 후 다시 시도하세요." })]),
        ],
      }),
      el("div", {
        class: "ai-proposal-actions",
        children: [
          el("button", { class: "ai-assistant-action", text: "되묻기", attrs: { type: "button", title: "입력창으로 이동" }, on: { click: retry } }),
          el("button", { class: "ai-assistant-action", text: "닫기", attrs: { type: "button" }, dataset: { testid: "ai-proposal-dismiss" }, on: { click: onDismiss } }),
        ],
      }),
    ],
  });
}

// show_tile_grid 툴 결과 페이로드(패널 렌더 계약).
export interface TileGridData {
  tilesetId: string;
  x: number;
  y: number;
  w: number;
  h: number;
  lower: number[][];
  upper: number[][];
}

export type AiAssistDetail =
  | { readonly kind: "cluster-edit"; readonly tilesetId: string; readonly groupId: string }
  | { readonly kind: "unclassified-analysis"; readonly tilesetId: string; readonly sampleTiles: readonly number[]; readonly total: number };

export function isAiAssistDetail(value: unknown): value is AiAssistDetail {
  if (typeof value !== "object" || value === null) return false;
  const detail = value as Partial<AiAssistDetail>;
  if (detail.kind === "cluster-edit") {
    return typeof detail.tilesetId === "string" && typeof detail.groupId === "string";
  }
  if (detail.kind !== "unclassified-analysis") return false;
  return (
    typeof detail.tilesetId === "string" &&
    Array.isArray(detail.sampleTiles) &&
    detail.sampleTiles.every((tile) => Number.isInteger(tile)) &&
    typeof detail.total === "number" &&
    Number.isInteger(detail.total)
  );
}

/** 상태 배지·접힘 FAB 점과 맞추는 톤. UI 폴리시(제안 6). */
export type AiStatusTone = "idle" | "running" | "error" | "ok";

export function statusToneOf(text: string): AiStatusTone {
  const t = text.trim();
  if (!t) return "idle";
  if (
    t === "오류" ||
    t.startsWith("오류") ||
    t.includes("실패") ||
    t.includes("마치지 못했") ||
    t.includes("끝내지 못했")
  ) {
    return "error";
  }
  if (t.includes("중단했") || t.includes("중단됨")) return "idle";
  if (
    t === "적용됨" ||
    t === "완료" ||
    t.startsWith("완료") ||
    t.includes("밑그림 확정") ||
    t.includes("대화 복원")
  ) {
    return "ok";
  }
  if (
    t.includes("초") ||
    t.includes("도구") ||
    t.includes("계획") ||
    t.includes("실행") ||
    t.includes("검수") ||
    t.includes("생각") ||
    t.includes("작업") ||
    t.includes("읽는") ||
    t.includes("준비") ||
    t.includes("중단 중") ||
    t.endsWith("중") ||
    t.endsWith("중…") ||
    t.endsWith("중...")
  ) {
    return "running";
  }
  // 대기 / 새 대화 / 이전 대화 등
  return "idle";
}

export function aiDayKey(date: Date): string {
  const y = date.getFullYear();
  const m = String(date.getMonth() + 1).padStart(2, "0");
  const d = String(date.getDate()).padStart(2, "0");
  return `${y}-${m}-${d}`;
}

export function formatAiDayLabel(date: Date, locale: SupportedLocale = getLocale()): string {
  try {
    return date.toLocaleDateString(editorIntlLocale(locale), {
      year: "numeric",
      month: "long",
      day: "numeric",
      weekday: "short",
    });
  } catch {
    return aiDayKey(date);
  }
}

export function parseAiDayDate(at?: Date | string | null): Date {
  if (at instanceof Date && !Number.isNaN(at.getTime())) return at;
  if (typeof at === "string" && at.trim()) {
    const parsed = new Date(at);
    if (!Number.isNaN(parsed.getTime())) return parsed;
  }
  return new Date();
}
