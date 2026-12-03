import type Phaser from "phaser";
import { prefersReducedMotion } from "@/util/reducedMotion";
import { isAiLiveCanvasEnabled } from "@/editor/aiLiveCanvas";
import { editorMapTileSize } from "@/editor/mapGeometry";
import { narrateAiActivity } from "@/editor/aiActivityNarration";
import { placeAiActivityChip } from "@/editor/aiActivityChipPlacement";
import type { AgentFocusBounds, AgentFocusTarget } from "@/editor/agentFocus";
import {
  agentGhostPreviewsForMap,
  buildGhostRevealSchedule,
  getAgentGhostDraftMap,
  getAgentGhostPreviewState,
  GHOST_WIPE_HOLD_MS,
  type AgentGhostPreviewState,
  isAgentGhostPreviewHidden,
  type AgentGhostBounds,
  type AgentGhostCell,
  type AgentGhostPreview,
  type GhostRevealStep,
} from "@/editor/agentGhostPreview";
import { buildInlineApprovalToolbar, getInlineProposalActions } from "@/editor/proposalInlineApproval";
import { createChipsetTileObject } from "@/editor/chipsetTileRender";
import { ensureTilesetTexture } from "@/editor/tilesetImage";
import { TILE } from "@/project/defaults/constants";
import { store } from "@/project/store";
import type { MapId } from "@/project/types";

const AGENT_FOCUS_MAX_CELL_RECTS = 256;
/** 바뀐 칸 강조가 또렷하게 머무는 시간, 그 뒤 걷히는 시간(목업 v4: 약 0.6초). */
export const AGENT_FOCUS_HOLD_MS = 600;
const AGENT_FOCUS_FADE_MS = 200;
/** 찍기 = --accent(#1F6FC5), 지우기 = --danger(#B5302E). Phaser 그래픽은 CSS 변수를 못 읽어 같은 값을 숫자로 쓴다. */
const AGENT_FOCUS_STAMP_COLOR = 0x1f6fc5;
const AGENT_FOCUS_CLEAR_COLOR = 0xb5302e;
export const AGENT_GHOST_MAX_CELL_RECTS = 256;
const AGENT_GHOST_FILL_COLOR = 0x687864;
const AGENT_GHOST_STROKE_COLOR = 0x62715f;
const GHOST_SPRITE_ALPHA = 0.92;

/** 와이프 셀 상태 — 선단이 지나기 전(pending)이거나 지나간 뒤(revealed) 둘뿐이다. */
export type CellPhase = "pending" | "revealed";

export interface GhostCellAnimState {
  readonly phase: CellPhase;
}

export interface GhostAnimationState {
  readonly cellStates: readonly GhostCellAnimState[];
  readonly isScheduleComplete: boolean;
  readonly revealedCount: number;
}

/**
 * 좌→우 와이프의 상태 — 셀당 팝·링·잔광·스파크가 아니라 "이미 드러났는가"만 다룬다.
 * 마지막 열이 드러난 뒤 GHOST_WIPE_HOLD_MS 가 지나면 완료로 본다(0ms 에 바로 완료로 뜨지 않게).
 */
export function computeGhostAnimationState(
  schedule: readonly GhostRevealStep[],
  elapsedMs: number
): GhostAnimationState {
  if (schedule.length === 0) {
    return { cellStates: [], isScheduleComplete: true, revealedCount: 0 };
  }
  let revealedCount = 0;
  const cellStates: GhostCellAnimState[] = schedule.map((step) => {
    if (elapsedMs < step.startMs) return { phase: "pending" as const };
    revealedCount += 1;
    return { phase: "revealed" as const };
  });

  const lastStepStart = schedule[schedule.length - 1].startMs;
  return {
    cellStates,
    isScheduleComplete: elapsedMs >= lastStepStart + GHOST_WIPE_HOLD_MS,
    revealedCount,
  };
}

/** 프로젝트 diff 로 합성된 프리뷰가 쓰는 가짜 도구명 — 칩 라벨로는 쓸모가 없다. */
export const GHOST_DIFF_PSEUDO_TOOL = "live_project_diff";

/**
 * 칩에 쓸 도구명을 고른다. diff 프리뷰의 가짜 도구명(live_project_diff)보다
 * tool_started 로 들어온 실제 도구명을 우선한다.
 */
export function preferredGhostToolName(previewToolName: string, runningToolName: string): string {
  if (previewToolName && previewToolName !== GHOST_DIFF_PSEUDO_TOOL) return previewToolName;
  if (runningToolName) return runningToolName;
  return previewToolName;
}

export function koreanToolLabel(toolName: string): string {
  return narrateAiActivity({ toolName }).action;
}

export interface PhaseChipInfo {
  readonly koreanLabel: string;
  readonly text: string;
  readonly spinner: boolean;
}

export function ghostPhaseChipInfo(options: {
  readonly toolName?: string;
  readonly revealedCount: number;
  readonly totalCount: number;
  readonly isScheduleComplete: boolean;
  readonly runningToolName?: string;
}): PhaseChipInfo {
  if (options.isScheduleComplete && !options.runningToolName) {
    return {
      koreanLabel: "초안 완성",
      text: "초안 완성",
      spinner: false,
    };
  }

  const narration = narrateAiActivity({ toolName: options.toolName ?? "" });
  // 셀 수를 아직 모르는 구간(도구 시작 직후의 빈 프리뷰)에서는 분수를 아예 쓰지 않는다 —
  // "0/0 셀" 은 진행 상태가 아니라 계측 실패로 읽힌다.
  const hasCount = options.totalCount > 0;
  return {
    koreanLabel: narration.action,
    text: hasCount ? `${narration.action} · ${options.revealedCount}/${options.totalCount} 셀` : narration.action,
    spinner: true,
  };
}

/** 같은 셀 집합인지 판별하는 지문 — 셀 순서까지 같아야 같은 스케줄로 본다. */
function ghostScheduleKey(schedule: readonly GhostRevealStep[]): string {
  return schedule.map((step) => `${step.cell.x},${step.cell.y},${step.cell.layer ?? ""},${step.cell.tileId ?? ""}`).join("|");
}

type SceneWithPhaserObjects = Phaser.Scene & {
  readonly add: Phaser.GameObjects.GameObjectFactory;
  readonly cameras: Phaser.Cameras.Scene2D.CameraManager;
  readonly game: Phaser.Game;
  readonly tweens: Phaser.Tweens.TweenManager;
  readonly events: Phaser.Events.EventEmitter;
};

export interface AgentGhostPreviewRendererOptions {
  readonly clock?: () => number;
}

export class AgentGhostPreviewRenderer {
  private readonly domMarkers: HTMLElement[] = [];
  private domMarkerHost: HTMLElement | null = null;
  private domMarkerSig = "";
  private phaseChip: HTMLElement | null = null;
  private clock: () => number;
  private startTime: number | null = null;
  private schedule: readonly GhostRevealStep[] = [];
  private tileLayer: Phaser.GameObjects.Container | null = null;
  private boundsLayer: Phaser.GameObjects.Container | null = null;
  private tileObjectKeys: string[] = [];
  /** 이미 내려앉아 보이는 칸의 다음 인덱스. 프레임은 이 앞을 다시 건드리지 않는다. */
  private paintedThrough = 0;
  private phaseChipKey = "";
  private phaseChipContentKey = "";
  private phaseChipPositionFrame = 0;
  private pendingPhaseChipPreviews: readonly AgentGhostPreview[] = [];
  private cachedCanvasGeom: {
    readonly canvas: HTMLCanvasElement;
    readonly host: HTMLElement | null;
    readonly canvasWidth: number;
    readonly canvasHeight: number;
    readonly hostOffsetX: number;
    readonly hostOffsetY: number;
  } | null = null;
  private cachedChipSize: { readonly width: number; readonly height: number } | null = null;
  private chipObserver: ResizeObserver | null = null;
  private observedChip: HTMLElement | null = null;
  private geomObserver: ResizeObserver | null = null;
  private geomObservedCanvas: HTMLCanvasElement | null = null;
  private geomObservedHost: HTMLElement | null = null;
  private geomTeardownBound = false;
  private readonly onWindowResize = (): void => { this.cachedCanvasGeom = null; };
  private readonly disposeGeomObserver = (): void => {
    this.geomObserver?.disconnect();
    this.geomObserver = null;
    this.geomObservedCanvas = null;
    this.geomObservedHost = null;
    this.chipObserver?.disconnect();
    this.chipObserver = null;
    this.observedChip = null;
    if (typeof window !== "undefined") window.removeEventListener("resize", this.onWindowResize);
    this.cachedCanvasGeom = null;
    this.cachedChipSize = null;
    this.geomTeardownBound = false;
  };
  private tileLayerKey = "";
  private currentToolName: string = "";
  private tileLayerParent: Phaser.GameObjects.Container | null = null;
  /** 스케줄 순서의 타일 오브젝트 — 프레임마다 와이프 선단으로 visible 게이팅된다. */
  private tileObjects: Array<{ obj: Phaser.GameObjects.Container | Phaser.GameObjects.Image | Phaser.GameObjects.Rectangle; baseX: number; baseY: number } | undefined> = [];

  private sweep: Phaser.GameObjects.Graphics | null = null;
  private viewportKey = "";
  private animGroup: Phaser.GameObjects.Container | null = null;
  private scheduleKey: string = "";
  private tickerBound: (() => void) | null = null;
  /** 셀별 공개 시각(turn 시작 기준 ms) — 이미 드러난 셀이 다시 처음부터 나오지 않게 한다. */
  private readonly cellStartMs = new Map<string, number>();

  constructor(
    private readonly scene: SceneWithPhaserObjects,
    private readonly layer: Phaser.GameObjects.Container,
    private readonly mapId: () => MapId | null,
    options: AgentGhostPreviewRendererOptions = {}
  ) {
    this.clock = options.clock ?? (() => (typeof performance !== "undefined" ? performance.now() : Date.now()));
  }

  setClock(clock: () => number): void {
    this.clock = clock;
  }

  getCurrentSchedule(): readonly GhostRevealStep[] {
    return this.schedule;
  }

  /**
   * 누적 스케줄 — 이미 드러난 셀은 공개 시각을 그대로 유지하고, 이번에 새로 들어온 셀만
   * 지금 시점을 기준으로 좌→우 와이프를 새로 받는다.
   *
   * 각 셀의 `startMs` 는 턴 시작(`startTime`) 기준 경과 시간이라 `computeGhostAnimationState`
   * 의 계약(상대 경과 시간)이 그대로 유지된다. 오름차순 정렬은 bbox 경로의 이분 탐색 전제다.
   */
  private accumulateSchedule(previews: readonly AgentGhostPreview[]): readonly GhostRevealStep[] {
    const keyed = previews.flatMap((preview) =>
      preview.cells.map((cell) => ({ cell, key: `${preview.mapId}:${cell.layer}:${cell.x},${cell.y}` }))
    );
    if (this.startTime === null) this.startTime = this.clock();
    const elapsedNow = Math.max(0, this.clock() - this.startTime);

    const fresh = keyed.filter((item) => !this.cellStartMs.has(item.key));
    if (fresh.length > 0) {
      const offsets = new Map<AgentGhostCell, number>();
      for (const step of buildGhostRevealSchedule(fresh.map((item) => item.cell))) {
        offsets.set(step.cell, step.startMs);
      }
      for (const item of fresh) {
        this.cellStartMs.set(item.key, elapsedNow + (offsets.get(item.cell) ?? 0));
      }
    }

    // 사라진 셀의 공개 시각은 버린다 — 프리뷰가 줄어든 뒤 같은 좌표가 다시 들어오면
    // 새 와이프를 받아야 한다. 비교 대상은 keyed.length 가 아니라 **서로 다른 키의 수**다:
    // 같은 맵에 프리뷰가 두 장 들어오면(appendAgentGhostPreviewForToolCall 경로) 같은 키가
    // 중복 계수돼 청소가 건너뛰어지고, 다시 추가된 셀이 와이프 없이 나타난다.
    const present = new Set(keyed.map((item) => item.key));
    if (this.cellStartMs.size > present.size) {
      for (const key of [...this.cellStartMs.keys()]) {
        if (!present.has(key)) this.cellStartMs.delete(key);
      }
    }

    return keyed
      .map((item) => ({
        cell: item.cell,
        startMs: this.cellStartMs.get(item.key) ?? elapsedNow,
        kind: item.cell.layer === "event" ? ("event" as const) : ("tile" as const),
      }))
      .sort((left, right) => left.startMs - right.startMs);
  }

  render(): void {
    if (!isAiLiveCanvasEnabled()) {
      this.clearDomMarkers();
      this.discardOverlay();
      this.stopTicker();
      this.clearPhaseChip();
      return;
    }
    this.clearDomMarkers();
    const state = this.currentState();
    const previews = agentGhostPreviewsForMap(state, this.mapId());
    if (previews.length === 0) {
      this.discardOverlay();
      this.schedule = [];
      this.scheduleKey = "";
      this.startTime = null;
      this.cellStartMs.clear();
      this.stopTicker();
      if (!state.runningToolName) {
        this.currentToolName = "";
        this.clearPhaseChip();
        return;
      }
      this.currentToolName = state.runningToolName;
      this.update();
      return;
    }

    this.schedule = this.accumulateSchedule(previews);
    // 셀 집합 지문은 타일 레이어를 다시 빌드할지 판단하는 데만 쓴다. 예전에는 이 지문이
    // 바뀔 때 startTime 까지 되감았는데, 라이브 프리뷰는 150ms 스로틀로 셀이 계속 늘어나므로
    // 툴 12개짜리 턴이 "왼쪽부터 쏵"을 12번 반복했다 — 쌓여가는 게 아니라 깜빡임으로 읽혔다.
    this.scheduleKey = this.schedule.length > AGENT_GHOST_MAX_CELL_RECTS
      ? `bbox:${this.schedule.length}:${this.scheduleFingerprint()}`
      : ghostScheduleKey(this.schedule);
    this.currentToolName = preferredGhostToolName(previews[0]?.toolName ?? "", state.runningToolName ?? "");

    if (!isAgentGhostPreviewHidden()) {
      if (!this.overlayAlive()) {
        this.discardOverlay();
        const group = this.scene.add.container(0, 0);
        group.setName("agent-ghost-preview");
        this.layer.add(group);
        this.animGroup = group;
        this.boundsLayer = this.scene.add.container(0, 0);
        group.add(this.boundsLayer);
      }
      this.redrawBounds(previews);
    } else if (this.overlayAlive()) {
      this.discardOverlay();
    }

    this.renderDomMarkers(previews);
    this.update();
    this.startTicker();
  }

  /**
   * 씬 update 이벤트에 붙어 공개 스케줄을 프레임마다 진행시킨다.
   * 스케줄 + 마무리 샤인이 끝나면 스스로 떨어진다(유휴 시 프레임 작업 0).
   */
  private startTicker(): void {
    if (this.tickerBound || this.schedule.length === 0) return;
    const tick = (): void => {
      if (!isAiLiveCanvasEnabled()) {
        this.discardOverlay();
        this.clearPhaseChip();
        this.stopTicker();
        return;
      }
      if (this.startTime === null || this.schedule.length === 0) {
        this.stopTicker();
        return;
      }
      // 한 프레임의 렌더 오류(예: 컴포지터 경로의 예외)가 리빌 전체를 얼리는 것을 막는다 —
      // 칩 텍스트 갱신은 drawAnimationLayers 보다 앞서므로, 예외가 나도 진행 상태는 살아 있다.
      try {
        this.update();
      } catch (error) {
        console.warn("[agent-ghost] reveal frame error", error);
      }
      const elapsed = this.clock() - this.startTime;
      const last = this.schedule[this.schedule.length - 1].startMs;
      if (elapsed >= last + GHOST_WIPE_HOLD_MS) this.stopTicker();
    };
    this.tickerBound = tick;
    this.scene.events.on("update", tick);
    this.scene.events.once("shutdown", this.stopTicker, this);
    this.scene.events.once("destroy", this.stopTicker, this);
  }

  private stopTicker(): void {
    if (!this.tickerBound) return;
    this.scene.events.off("update", this.tickerBound);
    this.tickerBound = null;
  }

  update(): void {
    const state = this.currentState();
    const previews = agentGhostPreviewsForMap(state, this.mapId());
    if (previews.length === 0) {
      if (!state.runningToolName) {
        this.clearPhaseChip();
        return;
      }
      this.currentToolName = state.runningToolName;
      this.renderOrUpdatePhaseChip(0, {
        isScheduleComplete: false,
        revealedCount: 0,
      }, previews);
      return;
    }

    this.currentToolName = preferredGhostToolName(previews[0]?.toolName ?? "", state.runningToolName);
    const cellCount = previews.reduce((total, preview) => total + preview.cells.length, 0);
    const now = this.clock();
    const elapsed = this.startTime !== null ? now - this.startTime : 0;
    const animState = this.ghostProgress(prefersReducedMotion() ? Number.POSITIVE_INFINITY : elapsed);

    this.renderOrUpdatePhaseChip(cellCount, animState, previews);

    if (isAgentGhostPreviewHidden() || !this.animGroup) return;

    if (cellCount > 0) this.drawAnimationLayers();
  }

  private scheduleFingerprint(): string {
    let hash = 2166136261;
    for (const step of this.schedule) {
      hash = Math.imul(hash ^ step.cell.x, 16777619);
      hash = Math.imul(hash ^ step.cell.y, 16777619);
      hash = Math.imul(hash ^ (step.cell.tileId ?? 0), 16777619);
      hash = Math.imul(hash ^ (step.cell.layer === "upper" ? 2 : step.cell.layer === "event" ? 3 : 1), 16777619);
    }
    return (hash >>> 0).toString(36);
  }

  /** 공개 시각이 오름차순인 스케줄에서, 셀 배열을 만들지 않고 드러난 개수만 센다. */
  private ghostProgress(elapsedMs: number): { readonly revealedCount: number; readonly isScheduleComplete: boolean } {
    const schedule = this.schedule;
    if (schedule.length === 0) return { revealedCount: 0, isScheduleComplete: true };
    let lo = 0;
    let hi = schedule.length;
    while (lo < hi) {
      const mid = (lo + hi) >> 1;
      const step = schedule[mid];
      if (step && step.startMs <= elapsedMs) lo = mid + 1;
      else hi = mid;
    }
    const last = schedule[schedule.length - 1];
    return {
      revealedCount: lo,
      isScheduleComplete: last !== undefined && elapsedMs >= last.startMs + GHOST_WIPE_HOLD_MS,
    };
  }

  /** Ground, upper decoration, then events; the sweep only accents the leading edge. */
  private drawAnimationLayers(): void {
    if (!this.animGroup) return;
    const view = this.scene.cameras.main.worldView;
    const viewportKey = [view.x, view.y, view.width, view.height].map(n => Math.floor(n / editorMapTileSize(this.mapId()))).join(":");
    const scheduleChanged = !this.tileLayer || this.tileLayerKey !== this.scheduleKey || this.tileLayerParent !== this.animGroup;
    const viewChanged = this.viewportKey !== viewportKey;
    if (scheduleChanged || viewChanged) {
      const buildStarted = this.clock();
      this.buildTileLayer();
      // 새 타일을 준비하는 시간만 공개 시계에서 뺀다. 카메라가 타일을 넘을 때마다
      // 같은 보정을 하면 따라가는 동안 와이프가 멈춘다.
      if (scheduleChanged && this.startTime !== null) this.startTime += Math.max(0, this.clock() - buildStarted);
      this.tileLayerKey = this.scheduleKey;
      this.tileLayerParent = this.animGroup;
      this.viewportKey = viewportKey;
    }
    const reduced = prefersReducedMotion();
    const elapsed = this.startTime === null ? 0 : this.clock() - this.startTime;
    const settleMs = reduced ? 0 : 220;
    if (this.paintedThrough > this.schedule.length) this.paintedThrough = 0;
    while (this.paintedThrough < this.schedule.length) {
      const step = this.schedule[this.paintedThrough];
      if (!step || elapsed - step.startMs < settleMs) break;
      const parked = this.tileObjects[this.paintedThrough];
      if (parked) {
        parked.obj.setVisible(true);
        parked.obj.y = parked.baseY;
      }
      this.paintedThrough += 1;
    }
    for (let i = this.paintedThrough; i < this.schedule.length; i += 1) {
      const step = this.schedule[i];
      if (!step || elapsed < step.startMs) break;
      const item = this.tileObjects[i];
      if (!item) continue;
      item.obj.setVisible(true);
      const age = elapsed - step.startMs;
      const t = Math.min(1, Math.max(0, age / 220));
      const lift = step.cell.layer === "upper" ? 10 : 4;
      item.obj.y = item.baseY - lift * (1 - t) * (1 - t);
    }
    if (!this.sweep) {
      this.sweep = this.scene.add.graphics();
      this.animGroup.add(this.sweep);
    }
    this.sweep.clear();
    const progress = this.ghostProgress(elapsed);
    if (reduced || progress.isScheduleComplete) return;
    // Opaque drafting cursor and a few neutral dust flecks at the actual frontier.
    let recent = 0, edgeX = -Infinity, sumY = 0;
    const revealed = progress.revealedCount;
    for (let i = revealed - 1; i >= 0 && recent < 80; i -= 1) {
      const step = this.schedule[i];
      if (!step) continue;
      const age = elapsed - step.startMs;
      if (age > 220) break;
      if (!this.tileObjects[i]) continue;
      const x = step.cell.x * editorMapTileSize(this.mapId()), y = step.cell.y * editorMapTileSize(this.mapId());
      edgeX = Math.max(edgeX, x + editorMapTileSize(this.mapId()));
      sumY += y + editorMapTileSize(this.mapId()) / 2;
      if (recent % 4 === 0) {
        this.sweep.fillStyle(0xa18d70, (1 - age / 220) * 0.55);
        this.sweep.fillRect(x + 3 + Math.sin(i) * 4, y + editorMapTileSize(this.mapId()) - age / 35, 2, 2);
      }
      recent++;
    }
    if (!recent) return;
    const x = edgeX, y = sumY / recent;
    const g = this.sweep;
    // Fine construction brackets, then the ochre pencil and its dark nib.
    g.lineStyle(1, 0x493e30, 0.65);
    g.strokeRect(x - 10, y - 10, 20, 20);
    g.fillStyle(0x493e30, 0.25);
    for (let i = 1; i <= 4; i++) g.fillRect(x - 12 - i * 6, y + 8, 3, 1);
    g.fillStyle(0x2e302c, 0.95);
    g.fillRect(x + 1, y - 20, 9, 19);
    g.fillRect(x - 1, y - 5, 5, 7);
    g.fillStyle(0xd6a254, 1);
    g.fillRect(x + 3, y - 18, 5, 14);
    g.fillStyle(0xf4e6ce, 1);
    g.fillRect(x + 1, y - 4, 4, 3);
  }

  /** 카메라에 없는 칸은 객체를 만들지 않는다. 팬하면 들어온 칸만 추가한다. */
  private buildTileLayer(): void {
    this.ensureTileLayer();
    if (!this.tileLayer) return;
    const desired = this.schedule.map((step) => this.cellObjectKey(step.cell));
    const prefix = this.tileObjectKeys.length <= desired.length
      && this.tileObjectKeys.every((key, index) => key === desired[index]);
    if (!prefix) this.dropTileObjects();
    this.ensureTileLayer();
    if (!this.tileLayer) return;
    const view = this.visibleTileRange();
    const tile = editorMapTileSize(this.mapId());
    for (let index = 0; index < this.schedule.length; index += 1) {
      const step = this.schedule[index];
      if (!step) continue;
      this.tileObjectKeys[index] = desired[index] ?? "";
      const existing = this.tileObjects[index];
      if (!this.tileInView(step.cell, view)) {
        if (existing) this.releaseTile(index);
        continue;
      }
      if (existing) continue;
      const obj = this.createCellObject(step.cell);
      this.tileLayer.add(obj);
      const baseY = step.cell.y * tile;
      if (index < this.paintedThrough) {
        obj.setVisible(true);
        obj.y = baseY;
      }
      this.tileObjects[index] = { obj, baseX: step.cell.x * tile, baseY };
    }
    if (this.tileObjectKeys.length > this.schedule.length) this.tileObjectKeys.length = this.schedule.length;
    if (this.tileObjects.length > this.schedule.length) {
      for (let index = this.schedule.length; index < this.tileObjects.length; index += 1) this.releaseTile(index);
      this.tileObjects.length = this.schedule.length;
    }
  }

  private visibleTileRange(): { readonly x0: number; readonly y0: number; readonly x1: number; readonly y1: number } | null {
    const view = this.scene.cameras.main.worldView;
    const width = view.width;
    const height = view.height;
    if (typeof width !== "number" || typeof height !== "number" || width <= 0 || height <= 0) return null;
    const tile = editorMapTileSize(this.mapId());
    if (tile <= 0) return null;
    const margin = 2;
    return {
      x0: Math.floor(view.x / tile) - margin,
      y0: Math.floor(view.y / tile) - margin,
      x1: Math.ceil((view.x + width) / tile) + margin,
      y1: Math.ceil((view.y + height) / tile) + margin,
    };
  }

  private tileInView(cell: AgentGhostCell, view: { readonly x0: number; readonly y0: number; readonly x1: number; readonly y1: number } | null): boolean {
    if (!view) return true;
    return cell.x >= view.x0 && cell.x < view.x1 && cell.y >= view.y0 && cell.y < view.y1;
  }

  private releaseTile(index: number): void {
    const existing = this.tileObjects[index];
    if (!existing) return;
    existing.obj.destroy();
    this.tileObjects[index] = undefined;
  }

  private createCellObject(cell: AgentGhostCell): Phaser.GameObjects.Container | Phaser.GameObjects.Image | Phaser.GameObjects.Rectangle {
    const project = store.getCurrent();
    const mapId = this.mapId();
    const currentMap = mapId ? project.maps[mapId] : undefined;
    const tilesetId = cell.tilesetId ?? currentMap?.tilesetId;
    const tileset = tilesetId ? project.tilesets[tilesetId] : undefined;
    const px = cell.x * editorMapTileSize(this.mapId());
    const py = cell.y * editorMapTileSize(this.mapId());
    if (tileset && typeof cell.tileId === "number" && cell.tileId > TILE.EMPTY) {
      const draftMap = mapId ? getAgentGhostDraftMap(mapId) ?? null : null;
      const composed = draftMap
        ? createChipsetTileObject(this.scene, draftMap, tileset, cell.x, cell.y, cell.tileId)
        : null;
      if (composed) {
        composed.setAlpha(GHOST_SPRITE_ALPHA);
        composed.setVisible(false);
        return composed;
      }
      const textureKey = ensureTilesetTexture(this.scene, tileset);
      const tileSprite = this.scene.add.image(px, py, textureKey, `tile_${cell.tileId}`);
      tileSprite.setOrigin(0, 0);
      tileSprite.setAlpha(GHOST_SPRITE_ALPHA);
      tileSprite.setVisible(false);
      return tileSprite;
    }
    const rect = this.cellRect(cell);
    rect.setVisible(false);
    return rect;
  }

  private cellObjectKey(cell: AgentGhostCell): string {
    return `${cell.layer}:${cell.x},${cell.y}:${cell.tileId ?? ""}:${cell.tilesetId ?? ""}`;
  }

  private overlayAlive(): boolean {
    return this.animGroup !== null && this.animGroup.parentContainer === this.layer;
  }

  private discardOverlay(): void {
    this.layer.removeAll(true);
    this.animGroup = null;
    this.boundsLayer = null;
    this.sweep = null;
    this.tileLayer = null;
    this.tileLayerParent = null;
    this.tileLayerKey = "";
    this.tileObjects = [];
    this.tileObjectKeys = [];
    this.paintedThrough = 0;
  }

  private redrawBounds(previews: readonly AgentGhostPreview[]): void {
    if (!this.boundsLayer) return;
    this.boundsLayer.removeAll(true);
    for (const preview of previews) this.boundsLayer.add(this.boundsGraphic(preview.bounds));
  }

  private dropTileObjects(): void {
    this.tileLayer?.removeAll(true);
    this.tileObjects = [];
    this.tileObjectKeys = [];
    this.paintedThrough = 0;
  }

  private ensureTileLayer(): void {
    if (this.tileLayer && this.tileLayer.parentContainer !== this.animGroup) {
      this.tileLayer = null;
      this.tileLayerKey = "";
      this.tileObjects = [];
      this.tileObjectKeys = [];
      this.paintedThrough = 0;
    }
    if (!this.tileLayer && this.animGroup) {
      this.tileLayer = this.scene.add.container(0, 0);
      this.animGroup.add(this.tileLayer);
    }
  }

  private renderOrUpdatePhaseChip(
    totalCount: number,
    animState: { readonly isScheduleComplete: boolean; readonly revealedCount: number },
    previews: readonly AgentGhostPreview[],
  ): void {
    if (typeof document === "undefined") return;
    const host = this.scene.game?.canvas?.parentElement;
    if (!host) return;

    const info = ghostPhaseChipInfo({
      toolName: this.currentToolName,
      revealedCount: animState.revealedCount,
      totalCount,
      isScheduleComplete: animState.isScheduleComplete,
      runningToolName: this.currentState().runningToolName,
    });

    if (!this.phaseChip) {
      const chip = document.createElement("div");
      chip.className = "ai-ghost-phase-chip";
      chip.dataset.testid = "ai-ghost-phase-chip";
      const label = document.createElement("span");
      label.className = "ai-ghost-phase-text";
      chip.append(label);
      host.append(chip);
      this.phaseChip = chip;
    }

    this.phaseChip.classList.toggle("is-ghost-hidden", isAgentGhostPreviewHidden());
    let spinner = this.phaseChip.querySelector(".ai-ghost-phase-spinner");
    if (info.spinner && !spinner) {
      spinner = document.createElement("span");
      spinner.className = "ai-ghost-phase-spinner";
      this.phaseChip.prepend(spinner);
    } else if (!info.spinner && spinner) {
      spinner.remove();
    }
    const label = this.phaseChip.querySelector(".ai-ghost-phase-text");
    if (label && label.textContent !== info.text) {
      const only = label.firstChild;
      if (only && only.nodeType === 3 && only === label.lastChild) (only as Text).data = info.text;
      else label.textContent = info.text;
    }
    const contentKey = `${info.text}|${info.spinner}`;
    if (contentKey !== this.phaseChipContentKey) {
      this.phaseChipContentKey = contentKey;
      if (typeof ResizeObserver !== "function") this.cachedChipSize = null;
    }
    const view = this.scene.cameras.main.worldView;
    const region = this.previewBoundingRegion(previews);
    const key = `${contentKey}|${isAgentGhostPreviewHidden()}|${view.x}|${view.y}|${view.width}|${view.height}|${this.scene.cameras.main.zoom}|${region ? `${region.x},${region.y},${region.width},${region.height}` : ""}`;
    if (key === this.phaseChipKey) return;
    this.phaseChipKey = key;
    this.schedulePositionPhaseChip(previews);
  }

  private schedulePositionPhaseChip(previews: readonly AgentGhostPreview[]): void {
    this.pendingPhaseChipPreviews = previews;
    if (typeof requestAnimationFrame !== "function") {
      this.positionPhaseChip(previews);
      return;
    }
    if (this.phaseChipPositionFrame) return;
    this.phaseChipPositionFrame = requestAnimationFrame(() => {
      this.phaseChipPositionFrame = 0;
      this.positionPhaseChip(this.pendingPhaseChipPreviews);
    });
  }

  private measureCanvasGeom(canvas: HTMLCanvasElement, host: HTMLElement | null): {
    readonly canvasWidth: number;
    readonly canvasHeight: number;
    readonly hostOffsetX: number;
    readonly hostOffsetY: number;
  } {
    const cached = this.cachedCanvasGeom;
    if (cached && cached.canvas === canvas && cached.host === host) return cached;
    const canvasRect = canvas.getBoundingClientRect();
    const hostRect = host?.getBoundingClientRect();
    const next = {
      canvas,
      host,
      canvasWidth: Math.max(1, canvasRect.width || canvas.width),
      canvasHeight: Math.max(1, canvasRect.height || canvas.height),
      hostOffsetX: hostRect ? canvasRect.left - hostRect.left : 0,
      hostOffsetY: hostRect ? canvasRect.top - hostRect.top : 0,
    };
    if (canvasRect.width > 0 && canvasRect.height > 0 && typeof ResizeObserver === "function") {
      this.cachedCanvasGeom = next;
      if (!this.geomObserver || this.geomObservedCanvas !== canvas || this.geomObservedHost !== host) {
        this.geomObserver?.disconnect();
        this.geomObservedCanvas = canvas;
        this.geomObservedHost = host;
        this.geomObserver = new ResizeObserver(() => { this.cachedCanvasGeom = null; });
        this.geomObserver.observe(canvas);
        if (host) this.geomObserver.observe(host);
      }
      if (typeof window !== "undefined") window.addEventListener("resize", this.onWindowResize);
      if (!this.geomTeardownBound) {
        this.geomTeardownBound = true;
        this.scene.events.once("shutdown", this.disposeGeomObserver, this);
        this.scene.events.once("destroy", this.disposeGeomObserver, this);
      }
    }
    return next;
  }

  private positionPhaseChip(previews: readonly AgentGhostPreview[]): void {
    const chip = this.phaseChip;
    const canvas = this.scene.game?.canvas;
    if (!chip || !canvas) return;
    const host = canvas.parentElement;
    const geom = this.measureCanvasGeom(canvas, host);
    if (typeof ResizeObserver === "function" && (!this.chipObserver || this.observedChip !== chip)) {
      this.chipObserver?.disconnect();
      this.observedChip = chip;
      this.chipObserver = new ResizeObserver((entries) => {
        const entry = entries[entries.length - 1];
        if (!entry) return;
        const box = entry.borderBoxSize?.[0];
        const width = Math.max(1, box ? box.inlineSize : entry.contentRect.width);
        const height = Math.max(1, box ? box.blockSize : entry.contentRect.height);
        const prev = this.cachedChipSize;
        this.cachedChipSize = { width, height };
        const sizeChanged = !prev || Math.abs(prev.width - width) >= 2 || Math.abs(prev.height - height) >= 2;
        if (sizeChanged && this.phaseChip) {
          this.phaseChipKey = "";
          this.schedulePositionPhaseChip(this.pendingPhaseChipPreviews);
        }
      });
      this.chipObserver.observe(chip);
    }
    let chipWidth: number;
    let chipHeight: number;
    if (this.cachedChipSize) {
      chipWidth = this.cachedChipSize.width;
      chipHeight = this.cachedChipSize.height;
    } else if (typeof ResizeObserver === "function") {
      // Avoid a synchronous forced layout right after updating chip text; ResizeObserver
      // delivers exact dimensions on the very next browser layout pass.
      chipWidth = 180;
      chipHeight = 32;
    } else {
      const chipRect = chip.getBoundingClientRect();
      chipWidth = Math.max(1, chipRect.width || chip.offsetWidth);
      chipHeight = Math.max(1, chipRect.height || chip.offsetHeight);
      if (chipRect.width > 0 && chipRect.height > 0) {
        this.cachedChipSize = { width: chipWidth, height: chipHeight };
      }
    }
    const placement = placeAiActivityChip({
      region: this.previewBoundingRegion(previews),
      camera: {
        worldView: {
          x: this.scene.cameras.main.worldView.x,
          y: this.scene.cameras.main.worldView.y,
        },
        zoom: this.scene.cameras.main.zoom,
      },
      viewport: {
        width: geom.canvasWidth,
        height: geom.canvasHeight,
      },
      chip: {
        width: chipWidth,
        height: chipHeight,
      },
    });
    const nextLeft = `${Math.round(geom.hostOffsetX + placement.left)}px`;
    const nextTop = `${Math.round(geom.hostOffsetY + placement.top)}px`;
    if (chip.style.left !== nextLeft) chip.style.left = nextLeft;
    if (chip.style.top !== nextTop) chip.style.top = nextTop;
    if (chip.dataset.chipMode !== placement.mode) chip.dataset.chipMode = placement.mode;
  }

  private previewBoundingRegion(previews: readonly AgentGhostPreview[]): AgentGhostBounds | null {
    if (previews.length === 0) return null;
    const left = Math.min(...previews.map((preview) => preview.bounds.x));
    const top = Math.min(...previews.map((preview) => preview.bounds.y));
    const right = Math.max(...previews.map((preview) => preview.bounds.x + preview.bounds.width));
    const bottom = Math.max(...previews.map((preview) => preview.bounds.y + preview.bounds.height));
    return { x: left, y: top, width: right - left, height: bottom - top };
  }

  private clearPhaseChip(): void {
    if (this.phaseChipPositionFrame && typeof cancelAnimationFrame === "function") {
      cancelAnimationFrame(this.phaseChipPositionFrame);
    }
    this.phaseChipPositionFrame = 0;
    this.pendingPhaseChipPreviews = [];
    // Keep `cachedCanvasGeom` + `geomObserver` alive across ghost clear/recreate cycles on the
    // same canvas/host so consecutive AI tool calls do not force a `getBoundingClientRect` layout.
    this.chipObserver?.disconnect();
    this.chipObserver = null;
    this.observedChip = null;
    this.cachedChipSize = null;
    this.phaseChipContentKey = "";
    this.phaseChip?.remove();
    this.phaseChip = null;
    this.phaseChipKey = "";
  }

  refreshDomMarkers(previews: readonly AgentGhostPreview[] = this.currentPreviews()): void {
    // Panning after the reveal must materialize the newly visible tiles too.
    if (this.animGroup && this.schedule.length) this.update();
    if (typeof document === "undefined") return;
    this.schedulePositionPhaseChip(previews);
    if (previews.length === 0) {
      if (this.domMarkers.length > 0) this.clearDomMarkers();
      return;
    }
    const host = this.scene.game.canvas.parentElement;
    if (!host) {
      if (this.domMarkers.length > 0) this.clearDomMarkers();
      return;
    }
    const actions = getInlineProposalActions();
    const hidden = isAgentGhostPreviewHidden();
    const sig = `${previews.map((p) => p.label || "").join("\u0000")}|${actions ? 1 : 0}|${hidden ? 1 : 0}`;
    if (
      this.domMarkers.length === previews.length
      && this.domMarkerHost === host
      && this.domMarkerSig === sig
      && this.domMarkers.every((m) => m.parentElement === host)
    ) {
      // Reposition existing markers in place during pan/zoom instead of removing and recreating DOM nodes.
      for (let i = 0; i < previews.length; i += 1) {
        const rect = this.screenRect(previews[i]!.bounds);
        const marker = this.domMarkers[i]!;
        const left = `${rect.x}px`;
        const top = `${rect.y}px`;
        const width = `${rect.width}px`;
        const height = `${rect.height}px`;
        if (marker.style.left !== left) marker.style.left = left;
        if (marker.style.top !== top) marker.style.top = top;
        if (marker.style.width !== width) marker.style.width = width;
        if (marker.style.height !== height) marker.style.height = height;
      }
      return;
    }
    this.clearDomMarkers();
    this.domMarkerHost = host;
    this.domMarkerSig = sig;
    for (const preview of previews) {
      const rect = this.screenRect(preview.bounds);
      const marker = document.createElement("div");
      marker.className = "agent-ghost-preview";
      marker.dataset.testid = "agent-ghost-preview";
      marker.setAttribute("aria-hidden", "true");
      marker.setAttribute("title", preview.label || "AI 작업 중");
      marker.style.left = `${rect.x}px`;
      marker.style.top = `${rect.y}px`;
      marker.style.width = `${rect.width}px`;
      marker.style.height = `${rect.height}px`;
      if (hidden) marker.classList.add("is-ghost-hidden");
      host.append(marker);
      this.domMarkers.push(marker);
    }
    if (actions && previews.length > 0) {
      const firstMarker = this.domMarkers[0];
      if (firstMarker) {
        const toolbar = buildInlineApprovalToolbar(actions);
        if (previews.length > 1) {
          toolbar.prepend(
            Object.assign(document.createElement("span"), {
              className: "ghost-inline-count",
              textContent: `제안 ${previews.length}곳`,
            }),
          );
        }
        firstMarker.append(toolbar);
      }
    }
  }

  clear(): void {
    this.stopTicker();
    this.layer.removeAll(true);
    this.clearDomMarkers();
    this.clearPhaseChip();
    this.schedule = [];
    this.scheduleKey = "";
    this.startTime = null;
    this.cellStartMs.clear();
    this.animGroup = null;
    this.boundsLayer = null;
    this.sweep = null;
    this.tileLayer = null;
    this.tileLayerParent = null;
    this.tileLayerKey = "";
    this.tileObjects = [];
    this.tileObjectKeys = [];
    this.paintedThrough = 0;
    this.currentToolName = "";
  }

  private currentState(): AgentGhostPreviewState {
    const state = getAgentGhostPreviewState();
    const mapId = this.mapId();
    return {
      ...state,
      runningToolName: mapId && state.runningToolMapId === mapId ? state.runningToolName : "",
    };
  }

  private currentPreviews(): readonly AgentGhostPreview[] {
    return agentGhostPreviewsForMap(getAgentGhostPreviewState(), this.mapId());
  }

  private cellRect(cell: AgentGhostCell): Phaser.GameObjects.Rectangle {
    const color = cell.layer === "event" ? 0x15aabf : cell.layer === "upper" ? 0x38d9a9 : AGENT_GHOST_FILL_COLOR;
    const rect = this.scene.add.rectangle(cell.x * editorMapTileSize(this.mapId()), cell.y * editorMapTileSize(this.mapId()), editorMapTileSize(this.mapId()), editorMapTileSize(this.mapId()), color, 0.12);
    rect.setOrigin(0, 0);
    rect.setStrokeStyle(1, color, 0.52);
    return rect;
  }

  private boundsGraphic(bounds: AgentGhostBounds): Phaser.GameObjects.Graphics {
    const graphics = this.scene.add.graphics();
    const x = bounds.x * editorMapTileSize(this.mapId());
    const y = bounds.y * editorMapTileSize(this.mapId());
    const width = bounds.width * editorMapTileSize(this.mapId());
    const height = bounds.height * editorMapTileSize(this.mapId());
    graphics.fillStyle(AGENT_GHOST_FILL_COLOR, 0.025);
    graphics.fillRect(x, y, width, height);
    graphics.lineStyle(1, AGENT_GHOST_STROKE_COLOR, 0.65);
    drawDashedRect(graphics, x, y, width, height, 10, 6);
    return graphics;
  }

  private renderDomMarkers(previews: readonly AgentGhostPreview[]): void {
    this.refreshDomMarkers(previews);
  }

  private screenRect(bounds: AgentGhostBounds): AgentGhostBounds {
    const camera = this.scene.cameras.main;
    const x = Math.round((bounds.x * editorMapTileSize(this.mapId()) - camera.worldView.x) * camera.zoom);
    const y = Math.round((bounds.y * editorMapTileSize(this.mapId()) - camera.worldView.y) * camera.zoom);
    const width = Math.max(1, Math.round(bounds.width * editorMapTileSize(this.mapId()) * camera.zoom));
    const height = Math.max(1, Math.round(bounds.height * editorMapTileSize(this.mapId()) * camera.zoom));
    return { x, y, width, height };
  }

  private clearDomMarkers(): void {
    for (const marker of this.domMarkers) marker.remove();
    this.domMarkers.length = 0;
    this.domMarkerHost = null;
    this.domMarkerSig = "";
  }
}

export class AgentFocusRenderer {
  private domMarker: HTMLElement | null = null;
  private domTimer: ReturnType<typeof setTimeout> | null = null;

  constructor(
    private readonly scene: SceneWithPhaserObjects,
    private readonly layer: Phaser.GameObjects.Container,
    private readonly mapId: () => MapId | null
  ) {}

  show(target: AgentFocusTarget): void {
    if (!target.bounds || target.mapId !== this.mapId()) return;
    this.clear();

    const group = this.scene.add.container(0, 0);
    group.setName("agent-focus-highlight");
    this.layer.add(group);

    // 한 Graphics 에 모아 그린다 — 칸마다 Rectangle 객체를 만들면 칸 256개에서 한 번 그리기가 수 ms 를 넘는다.
    const tile = editorMapTileSize(this.mapId());
    const zoom = Math.max(0.05, this.scene.cameras.main.zoom || 1);
    const hair = 1 / zoom;
    const cells = target.cells.filter((cell) => cell.x >= 0 && cell.y >= 0);
    const drawCells = cells.length > 0 && cells.length <= AGENT_FOCUS_MAX_CELL_RECTS;
    const allCleared = drawCells && cells.every((cell) => cell.cleared);
    const g = this.scene.add.graphics();
    if (drawCells) {
      for (const cell of cells) {
        const color = cell.cleared ? AGENT_FOCUS_CLEAR_COLOR : AGENT_FOCUS_STAMP_COLOR;
        g.fillStyle(color, 0.18);
        g.fillRect(cell.x * tile, cell.y * tile, tile, tile);
        g.lineStyle(hair, color, 0.75);
        g.strokeRect(cell.x * tile + hair / 2, cell.y * tile + hair / 2, tile - hair, tile - hair);
      }
    }
    // 바뀐 칸 전체의 상자. 칸을 못 그리는 통째 쓰기(새 맵·다시 짓기)는 상자에 옅은 채움을 더한다.
    const { x, y, width, height } = target.bounds;
    const edge = 2 / zoom;
    const boxColor = allCleared ? AGENT_FOCUS_CLEAR_COLOR : AGENT_FOCUS_STAMP_COLOR;
    if (!drawCells) {
      g.fillStyle(boxColor, 0.1);
      g.fillRect(x * tile, y * tile, width * tile, height * tile);
    }
    g.lineStyle(edge, boxColor, 0.95);
    g.strokeRect(x * tile + edge / 2, y * tile + edge / 2, width * tile - edge, height * tile - edge);
    group.add(g);
    group.setAlpha(1);
    // 바뀐 칸을 0.6초 동안 또렷하게 보인 뒤 짧게 걷는다(목업 v4 장면 B·C).
    this.scene.tweens.add({
      targets: group,
      alpha: 0,
      delay: AGENT_FOCUS_HOLD_MS,
      duration: prefersReducedMotion() ? 1 : AGENT_FOCUS_FADE_MS,
      ease: "Cubic.easeOut",
      onComplete: () => group.destroy(true),
    });
    this.renderDomMarker(target.bounds, allCleared);
  }

  clear(): void {
    this.layer.removeAll(true);
    this.clearDomMarker();
  }

  private renderDomMarker(bounds: AgentFocusBounds, cleared: boolean): void {
    if (typeof document === "undefined") return;
    const host = this.scene.game.canvas.parentElement;
    if (!host) return;
    const rect = this.screenRect(bounds);
    const marker = document.createElement("div");
    marker.className = "agent-focus-highlight";
    marker.dataset.testid = "agent-focus-highlight";
    marker.dataset.tone = cleared ? "clear" : "stamp";
    marker.setAttribute("aria-hidden", "true");
    marker.style.left = `${rect.x}px`;
    marker.style.top = `${rect.y}px`;
    marker.style.width = `${rect.width}px`;
    marker.style.height = `${rect.height}px`;
    // 「✓ 반영됨」은 DOM 글자로 — Phaser 글자는 만들 때마다 캔버스에 글꼴을 래스터해 강조 한 번이 수 ms 늘었다.
    marker.append(Object.assign(document.createElement("span"), { className: "agent-focus-highlight-badge", textContent: "✓ 반영됨" }));
    host.append(marker);
    this.domMarker = marker;
    this.domTimer = setTimeout(() => this.clearDomMarker(), AGENT_FOCUS_HOLD_MS + AGENT_FOCUS_FADE_MS + 100);
  }

  private screenRect(bounds: AgentFocusBounds): AgentFocusBounds {
    const camera = this.scene.cameras.main;
    // Phaser 3.60+ 에서 scrollX 는 zoom!==1 일 때 뷰포트 좌상단이 아니다. worldView 를 써야 한다.
    const x = Math.round((bounds.x * editorMapTileSize(this.mapId()) - camera.worldView.x) * camera.zoom);
    const y = Math.round((bounds.y * editorMapTileSize(this.mapId()) - camera.worldView.y) * camera.zoom);
    const width = Math.max(1, Math.round(bounds.width * editorMapTileSize(this.mapId()) * camera.zoom));
    const height = Math.max(1, Math.round(bounds.height * editorMapTileSize(this.mapId()) * camera.zoom));
    return { x, y, width, height };
  }

  private clearDomMarker(): void {
    if (this.domTimer) {
      clearTimeout(this.domTimer);
      this.domTimer = null;
    }
    this.domMarker?.remove();
    this.domMarker = null;
  }
}

function drawDashedRect(
  graphics: Phaser.GameObjects.Graphics,
  x: number,
  y: number,
  width: number,
  height: number,
  dash: number,
  gap: number
): void {
  drawDashedLine(graphics, x, y, x + width, y, dash, gap);
  drawDashedLine(graphics, x + width, y, x + width, y + height, dash, gap);
  drawDashedLine(graphics, x + width, y + height, x, y + height, dash, gap);
  drawDashedLine(graphics, x, y + height, x, y, dash, gap);
}

function drawDashedLine(
  graphics: Phaser.GameObjects.Graphics,
  x0: number,
  y0: number,
  x1: number,
  y1: number,
  dash: number,
  gap: number
): void {
  const dx = x1 - x0;
  const dy = y1 - y0;
  const distance = Math.hypot(dx, dy);
  if (distance === 0) return;
  const unitX = dx / distance;
  const unitY = dy / distance;
  let cursor = 0;
  graphics.beginPath();
  while (cursor < distance) {
    const startX = x0 + unitX * cursor;
    const startY = y0 + unitY * cursor;
    const endDist = Math.min(cursor + dash, distance);
    const endX = x0 + unitX * endDist;
    const endY = y0 + unitY * endDist;
    graphics.moveTo(startX, startY);
    graphics.lineTo(endX, endY);
    cursor += dash + gap;
  }
  graphics.strokePath();
}
