import { cssMixBlendMode, type BlendModeName } from "@/project/blendMode";
import type { EasingName } from "@/project/easing";
import { TILE_SIZE } from "@/assets/bundled";
import { diagnosticObserved, publishDiagnostic } from "@/util/diagnosticObserver";
import type { BattleResult } from "@/battle/runtime";
import { takePendingPictureTransition, type AudioCommandState, type PictureState, type PlaySession } from "@/project/session";
import type { ActorVitals } from "@/project/sessionVitals";
import type { M2RuntimeState } from "@/project/sessionRuntimeTypes"
import type { RuntimeEventView } from "@/project/runtimeEventState"
import type { RuntimeMoverSnapshot } from "@/player/runtimeMoverSnapshots";
import { resourceDisplayName } from "@/player/resourceDisplay";
import { actorPictureActorId, resolvePictureSource } from "@/player/pictures/pictureResources";
import { applyCharsetFrameCrop } from "@/assets/charsetFrameCrop";
import {
  easedTweenProgress,
  interpolatePictureTransform,
  pictureCssOpacity,
  pictureCssTransform,
  pictureTransformFromState,
  pictureTransformsEqual,
  pictureZIndex,
  tweenProgress,
  type PictureTransform,
} from "@/player/pictures/pictureTween";
import { store } from "@/project/store";
import type { CharacterFootprint, FootprintRect, Project } from "@/project/types";
import { formatGameTime, type GameTime, type TimePhase } from "@/project/gameTime";
import type { PlayResolution } from "@/project/types";

type RuntimeAssetProject = Pick<Project, "assets">;

// 픽처 슬롯(픽처 번호별). 이미지/텍스트 라벨 중 하나를 담고, Move Picture 트윈 상태를 보관한다.
type PictureSlot = {
  readonly container: HTMLElement;
  img: HTMLImageElement | null;
  label: HTMLElement | null;
  /** 배우 걷기 그림 픽처(resourceId "actor:<배우 ID>") — 시트 한 칸을 CSS 로 잘라 보인다. */
  sprite: HTMLElement | null;
  /** 그린 배우 그림 열쇠(시트 URL|칸) — 같으면 다시 칠하지 않는다(매 프레임 불리는 경로). */
  spriteKey?: string;
  resourceId: string;
  displayed: PictureTransform;
  from: PictureTransform;
  to: PictureTransform;
  startedAt: number;
  durationMs: number;
  easing?: EasingName;
};

/** 배우 걷기 그림 픽처의 시트 URL·인물 칸. 못 풀면 null(텍스트 라벨로 떨어진다). */
export type ActorPictureGraphic = (actorId: string) => { readonly spriteUrl: string; readonly characterIndex: number } | null;

function nowMs(): number {
  return typeof performance !== "undefined" && typeof performance.now === "function"
    ? performance.now()
    : 0;
}

/**
 * 마커를 이벤트의 몸 사각 크기·위치로 맞춘다. 좌표는 dataset 에 맵 픽셀로 남기고
 * `placeMarker` 가 카메라 기준으로 환산한다 — 카메라가 움직여도 크기는 다시 안 잰다.
 */
function applyMarkerBodyRect(marker: HTMLElement, view: RuntimeEventView, tileSize: number): void {
  const width = (view.bodyRect.right - view.bodyRect.left + 1) * tileSize;
  const height = (view.bodyRect.bottom - view.bodyRect.top + 1) * tileSize;
  setData(marker, "mapX", `${view.bodyRect.left * tileSize}`);
  setData(marker, "mapY", `${view.bodyRect.top * tileSize}`);
  setData(marker, "mapW", `${width}`);
  setData(marker, "mapH", `${height}`);
  setStyle(marker, "width", `${width}px`);
  setStyle(marker, "height", `${height}px`);
}

/**
 * 값이 다를 때만 쓴다. QA 마커는 표면 갱신마다 이벤트 수만큼 다시 쓰여, 생활 NPC 500명 맵에서 같은 값의
 * textContent·style 재대입만으로 스타일 재계산이 프레임당 최대 131ms 였다(브라우저 실측, 보행 중앙값
 * 100ms → 쓰기를 멈추면 16.7ms). 같은 값 대입도 브라우저는 무효화로 친다.
 */
function setData(marker: HTMLElement, key: string, value: string): void {
  if (marker.dataset[key] !== value) marker.dataset[key] = value;
}
function setStyle(marker: HTMLElement, key: "left" | "top" | "width" | "height" | "visibility" | "pointerEvents", value: string): void {
  if (marker.style[key] !== value) marker.style[key] = value;
}
function setText(marker: HTMLElement, value: string): void {
  if (marker.textContent !== value) marker.textContent = value;
}

/**
 * `__oprnDebug` 가 노출하는 이벤트 상태. QA 시나리오가 단정할 수 있는 것은 여기 있는 것뿐이다.
 *
 * 사각을 **파생값까지 실어 보내는** 이유: 크기(footprint/passRows)만 주면 소비자가 발밑 앵커
 * 규약(top = y - (height-1), 짝수 폭은 앵커가 중앙 왼쪽)을 손으로 다시 구현해야 하고, 그 계산이
 * 어긋나면 시나리오가 조용히 엉뚱한 칸을 단정한다. 실제로 1차 QA 는 발자국 좌표를 시나리오
 * 주석에 손으로 적어 두는 것이 전부였다.
 */
export interface RuntimeEventSnapshot {
  readonly x: number;
  readonly y: number;
  readonly pageId?: string;
  readonly priority: string;
  readonly trigger: string;
  readonly direction?: string;
  /** 활성 페이지의 몸 크기(타일). 저작이 없으면 1x1. */
  readonly footprint: CharacterFootprint;
  /** 몸 사각 하단 몇 행이 통행을 막는가. 생략 저작이면 몸 높이와 같다. */
  readonly passRows: number;
  /** 조사·전투·클릭이 쓰는 사각. */
  readonly bodyRect: FootprintRect;
  /** 통행 차단이 쓰는 사각. passRows 가 몸 높이면 bodyRect 와 같다. */
  readonly passRect: FootprintRect;
}

export type LifeRuntimeSnapshot = Readonly<Pick<PlaySession,
  "farmPlots" | "energy" | "makerInstances" | "farmAnimals" | "farmBuildingPlacements" | "lifeRecovery"
>>;

/** Observation only: retain optional absence and copy owners, never reconcile or advance them.
 * Future plot remaining / linked housing fields travel with their owners when implemented. */
export function buildLifeRuntimeSnapshot(session: LifeRuntimeSnapshot): LifeRuntimeSnapshot {
  return structuredClone({
    ...(session.farmPlots !== undefined ? { farmPlots: session.farmPlots } : {}),
    ...(session.energy !== undefined ? { energy: session.energy } : {}),
    ...(session.makerInstances !== undefined ? { makerInstances: session.makerInstances } : {}),
    ...(session.farmAnimals !== undefined ? { farmAnimals: session.farmAnimals } : {}),
    ...(session.farmBuildingPlacements !== undefined ? { farmBuildingPlacements: session.farmBuildingPlacements } : {}),
    ...(session.lifeRecovery !== undefined ? { lifeRecovery: session.lifeRecovery } : {}),
  });
}

export type RuntimeActionReceipt = {
  readonly sequence: number;
  readonly kind: "action";
  readonly mapId: string;
  /** Input was consumed, not a claim that an asynchronous event has finished. */
  readonly handled: boolean;
  readonly farmAttempts: readonly import("@/player/farming").FarmInteractionResult[];
};

export interface RuntimeStateSnapshot extends LifeRuntimeSnapshot {
  readonly actionReceipt?: RuntimeActionReceipt;
  readonly mapId: string;
  readonly inputEnabled: boolean;
  readonly running: boolean;
  readonly safetyStops?: readonly import("@/player/runtimeSafetyStop").RuntimeSafetyStop[];
  readonly player: { readonly x: number; readonly y: number };
  readonly switches: Record<string, boolean>;
  readonly variables: Record<string, number>;
  readonly stringVariables?: Record<string, string>;
  readonly timers: Record<string, number>;
  readonly timerActive: Record<string, boolean>;
  readonly flags: Record<string, boolean>;
  readonly mapOverrides: PlaySession["mapOverrides"];
  readonly gold: number;
  readonly inventory: Record<string, number>;
  readonly partyActorIds: readonly string[];
  readonly actorSkillIds: PlaySession["actorSkillIds"];
  readonly actorExperience: Record<string, number>;
  readonly actorLevels: Record<string, number>;
  readonly actorVitals: Record<string, ActorVitals>;
  readonly eventLocations: PlaySession["eventLocations"];
  readonly followers?: PlaySession["followers"];
  readonly followerTrail?: PlaySession["followerTrail"];
  readonly removedEventIds?: PlaySession["removedEventIds"];
  readonly spawnedEvents?: PlaySession["spawnedEvents"];
  readonly camera?: PlaySession["camera"];
  readonly lighting?: PlaySession["lighting"];
  readonly actorEquipment: PlaySession["actorEquipment"];
  readonly shopLoyaltySpend?: PlaySession["shopLoyaltySpend"];
  readonly shopTradeCounts?: PlaySession["shopTradeCounts"];
  readonly shopMileagePoints?: PlaySession["shopMileagePoints"];
  readonly actorRows: PlaySession["actorRows"];
  readonly classOverrides: PlaySession["classOverrides"];
  readonly audio: AudioCommandState;
  readonly pictures: Record<string, PictureState>;
  readonly m2Runtime?: M2RuntimeState;
  readonly events: Record<string, RuntimeEventSnapshot>;
  readonly movers: Record<string, RuntimeMoverSnapshot>;
  readonly battleResult?: BattleResult;
  readonly gameTime?: GameTime;
  readonly timePhase?: TimePhase;
  readonly lifeCalendarHudLines?: readonly string[];
}

export type RuntimeDomOverlayOptions = {
  readonly qaInstrumentation?: boolean;
  readonly playResolution?: PlayResolution;
  /** Test seam for deterministic picture tween timing. */
  readonly pictureNow?: () => number;
  /** Test seam for proving resize reads are cached outside marker write batches. */
  readonly stageSizeProvider?: (resolution: PlayResolution) => PlayResolution;
  /** Test seam for counting marker write operations without depending on DOM internals. */
  readonly onMarkerWrite?: (marker: HTMLElement) => void;
};

export class RuntimeDomOverlay {
  private readonly eventMarkers: Map<string, HTMLElement> = new Map();
  private readonly spriteMarkers: Map<string, HTMLElement> = new Map();
  private readonly pictureSlots: Map<string, PictureSlot> = new Map();
  private readonly qaInstrumentation: boolean;
  private readonly playResolution: PlayResolution;
  private readonly stageSizeProvider: (resolution: PlayResolution) => PlayResolution;
  private readonly onMarkerWrite: ((marker: HTMLElement) => void) | undefined;
  private readonly pictureNow: () => number;
  private stageBounds: PlayResolution;
  private pictureRafId = 0;
  // QA 거울 노드와 직전에 쓴 문자열. 매 프레임 querySelector + textContent 쓰기를 하면
  // 세션 JSON 이 그대로 바뀌지 않았어도 노드가 무효화된다(실측 고정세 5.4ms).
  private stateJsonNode: HTMLElement | undefined;
  private stateJsonText: string | undefined;
  /**
   * 지연 스냅샷의 출처. 설치되면 `runtime-state-json` 노드의 textContent 는 **읽는 순간에만**
   * 스냅샷을 만들고 직렬화한다. 매 프레임 이벤트 뷰 전체·생활 상태 복제·세션 JSON.stringify 를
   * 하던 것이 편집기 테스트 플레이(항상 계측 부팅)의 주된 프레임 비용이었다.
   */
  private stateSnapshotSource: (() => RuntimeStateSnapshot) | undefined;
  private lazyStateNodes = new WeakSet<HTMLElement>();
  private timerHudNode: HTMLElement | undefined;
  private timerHudText: string | undefined;
  private timeHudNode: HTMLElement | undefined;
  private timeHudText: string | undefined;
  private timeHudPhase: string | undefined;
  private audioJsonNode: HTMLElement | undefined;
  private audioJsonText: string | undefined;
  private lastActionReceipt?: RuntimeActionReceipt;

  constructor(
    private readonly host: () => HTMLElement | undefined,
    options: RuntimeDomOverlayOptions = {},
  ) {
    this.qaInstrumentation = options.qaInstrumentation === true;
    this.playResolution = options.playResolution ?? { width: 320, height: 240 };
    this.stageSizeProvider = options.stageSizeProvider ?? ((resolution) => resolution);
    this.onMarkerWrite = options.onMarkerWrite;
    this.pictureNow = options.pictureNow ?? nowMs;
    this.stageBounds = this.qaInstrumentation
      ? this.stageSizeProvider(this.playResolution)
      : this.playResolution;
  }

  /** True only under an explicit export-QA boot capability. Never true for a shipped player. */
  get instrumented(): boolean {
    return this.qaInstrumentation;
  }

  get actionReceipt(): RuntimeActionReceipt | undefined {
    return this.lastActionReceipt ? structuredClone(this.lastActionReceipt) : undefined;
  }

  /** Scene-local QA evidence, emitted only after the actual action and mirror sync. */
  recordAction(action: Omit<RuntimeActionReceipt, "sequence">, sync: () => void): void {
    if (!this.qaInstrumentation) return;
    this.lastActionReceipt = structuredClone({ ...action, sequence: (this.lastActionReceipt?.sequence ?? 0) + 1 });
    sync();
    this.host()?.dispatchEvent(new CustomEvent("oprn:action", { detail: this.actionReceipt }));
  }

  /**
   * Visible runtime HUD only (timer + calendar). This is the production path: it must not
   * depend on the debug snapshot, which exists solely for QA instrumentation.
   */
  syncVisibleHud(state: {
    readonly timers: Record<string, number>;
    readonly timerActive: Record<string, boolean>;
    readonly gameTime?: GameTime;
    readonly timePhase?: TimePhase;
    readonly lifeCalendarHudLines?: readonly string[];
  }): void {
    this.syncTimerHud(state.timers, state.timerActive);
    this.syncTimeHud(state.gameTime, state.timePhase, state.lifeCalendarHudLines);
  }

  /** Refresh cached logical bounds after an explicit play-surface resize signal. */
  signalResize(): void {
    if (!this.qaInstrumentation) return;
    this.stageBounds = this.stageSizeProvider(this.playResolution);
    this.placeAllMarkers();
  }

  /**
   * 카메라 스크롤(px). 마커를 **화면 좌표**로 놓기 위해 필요하다.
   *
   * 왜(2026-07-26 실측): 마커를 맵 타일 좌표에 그대로 놓으면 100×100 맵에서 무대의 스크롤
   * 콘텐츠가 1552×1552 로 부푼다(무대 client 는 320×240). `.play-stage` 는 `overflow: hidden`
   * 이라 잘라내지만 **여전히 스크롤 컨테이너**이므로, 화면 밖 마커를 클릭하면 브라우저가 그것을
   * 보이게 하려고 무대를 스크롤한다(scroll = 728,768). 그러면 무대 rect 는 그대로인데 캔버스만
   * 화면 밖으로 나가 **재생 화면이 완전히 검게 된다**(canvas rect 320,225 → -1136,-1311).
   * 마커를 화면 좌표에 두고 화면 밖을 비활성화하면 스크롤 오버플로 자체가 사라진다.
   *
   * 덤: 지금까지 히트박스가 실제 NPC 스프라이트 위치와 어긋나 있었다(카메라 보정이 없었으므로).
   */
  private cameraX = 0;
  private cameraY = 0;

  /** 매 프레임 카메라 스크롤을 반영해 마커를 화면 좌표로 재배치한다. */
  syncCameraOffset(cameraX: number, cameraY: number): void {
    if (!this.qaInstrumentation || (cameraX === this.cameraX && cameraY === this.cameraY)) return;
    this.cameraX = cameraX;
    this.cameraY = cameraY;
    this.placeAllMarkers();
  }

  private placeAllMarkers(): void {
    for (const marker of this.eventMarkers.values()) this.placeMarker(marker);
    for (const marker of this.spriteMarkers.values()) this.placeMarker(marker);
  }

  /**
   * dataset 에 기록된 맵 좌표를 카메라 기준 화면 좌표로 환산해 놓는다.
   * 무대(320×240) 밖이면 좌상단으로 접고 비활성화한다 — 스크롤 영역을 넓히지 않고,
   * 보이지 않는 NPC 를 클릭하는 일도 막는다(마커는 opacity 0.01 의 히트박스다).
   */
  private placeMarker(marker: HTMLElement): void {
    const mapX = Number(marker.dataset.mapX ?? "0");
    const mapY = Number(marker.dataset.mapY ?? "0");
    const screenX = mapX - this.cameraX;
    const screenY = mapY - this.cameraY;
    // 마커 자기 크기로 가시성을 본다. 한 칸으로 고정하면 3x3 이벤트가 왼쪽·위로 두 칸
    // 걸쳐 있을 때 아직 화면에 보이는데도 접혀 클릭이 죽는다.
    const markerW = Number(marker.dataset.mapW ?? TILE_SIZE) || TILE_SIZE;
    const markerH = Number(marker.dataset.mapH ?? TILE_SIZE) || TILE_SIZE;
    const visible =
      screenX > -markerW
      && screenY > -markerH
      && screenX < this.stageBounds.width
      && screenY < this.stageBounds.height;
    setData(marker, "offscreen", visible ? "" : "1");
    setStyle(marker, "left", `${visible ? screenX : 0}px`);
    setStyle(marker, "top", `${visible ? screenY : 0}px`);
    setStyle(marker, "visibility", visible ? "" : "hidden");
    setStyle(marker, "pointerEvents", visible ? "" : "none");
    this.onMarkerWrite?.(marker);
  }

  upsertEventMarker(view: RuntimeEventView, onActivate?: (eventId: string) => void, tileSize: number = TILE_SIZE): void {
    if (!this.qaInstrumentation) return;
    const host = this.host();
    if (!host) return;
    let marker = this.eventMarkers.get(view.event.id);
    if (!marker) {
      marker = document.createElement("div");
      marker.className = "runtime-debug-marker";
      marker.dataset.testid = `event-${view.event.id}`;
      marker.addEventListener("click", () => onActivate?.(view.event.id));
      host.append(marker);
      this.eventMarkers.set(view.event.id, marker);
    }
    setText(marker, view.pageId ?? view.event.id);
    // 히트박스는 **몸 사각**이다. 앵커 한 칸으로 두면 3x3 골렘의 머리를 클릭해도 아무 일이
    // 없다 — 이 마커가 `pointer-events: auto` 실행 히트박스이기 때문이다.
    applyMarkerBodyRect(marker, view, tileSize);
    setData(marker, "pageId", view.pageId ?? "");
    setData(marker, "priority", view.priority);
    setData(marker, "trigger", view.trigger.kind);
    this.placeMarker(marker);
    this.syncSpriteMarker(host, view, tileSize);
  }

  clearEventMarkers(): void {
    for (const marker of this.eventMarkers.values()) {
      marker.remove();
    }
    this.eventMarkers.clear();
    for (const marker of this.spriteMarkers.values()) {
      marker.remove();
    }
    this.spriteMarkers.clear();
  }

  private syncSpriteMarker(host: HTMLElement, view: RuntimeEventView, tileSize: number): void {
    const existing = this.spriteMarkers.get(view.event.id);
    if (!view.sprite) {
      existing?.remove();
      this.spriteMarkers.delete(view.event.id);
      return;
    }
    const marker = existing ?? document.createElement("div");
    if (!existing) {
      marker.className = "runtime-debug-marker runtime-sprite-marker";
      marker.dataset.testid = `event-sprite-${view.event.id}`;
      host.append(marker);
      this.spriteMarkers.set(view.event.id, marker);
    }
    setText(marker, view.pageId ?? view.event.id);
    applyMarkerBodyRect(marker, view, tileSize);
    setData(marker, "pageId", view.pageId ?? "");
    setData(marker, "priority", view.priority);
    this.placeMarker(marker);
  }

  syncMissingResourceError(missingResources: ReadonlySet<string>): void {
    if (missingResources.size && diagnosticObserved("asset")) publishDiagnostic({ category: "asset", phase: "missing", count: missingResources.size });
    const host = this.host();
    if (!host) return;
    host.querySelector("[data-testid='missing-resource-error']")?.remove();
    if (missingResources.size === 0) return;
    const error = document.createElement("div");
    error.className = "runtime-missing-resource";
    error.dataset.testid = "missing-resource-error";
    // 자원 이름이 있으면 그것을 보여준다. 폴백이 원본 id 이므로 QA/e2e 가 단정하는 값은 남는다.
    const names = Array.from(missingResources, (id) => resourceDisplayName(id, id));
    error.textContent = `누락된 리소스: ${names.join(", ")}`;
    host.append(error);
  }

  syncRuntimeState(snapshot: RuntimeStateSnapshot): void {
    const host = this.host();
    if (!host) return;
    // The hidden JSON mirror is QA instrumentation, not player-visible UI. A shipped player
    // must not create the node or serialize session state; visible HUD sync still runs.
    if (!this.qaInstrumentation) {
      this.syncTimerHud(snapshot.timers, snapshot.timerActive);
      this.syncTimeHud(snapshot.gameTime, snapshot.timePhase, snapshot.lifeCalendarHudLines);
      return;
    }
    this.stateSnapshotSource = undefined;
    const node = this.mirrorNode(host, this.stateJsonNode, "runtime-state-json", "runtime-state-json");
    // 노드가 새로 잡혔으면 직전 문자열 기억은 버린다 — 안 그러면 새 노드가 빈 채로 남는다.
    if (node !== this.stateJsonNode) {
      this.stateJsonNode = node;
      this.stateJsonText = undefined;
    }
    const serialized = JSON.stringify(snapshot);
    if (serialized !== this.stateJsonText) {
      node.textContent = serialized;
      this.stateJsonText = serialized;
    }
    this.syncTimerHud(snapshot.timers, snapshot.timerActive);
    this.syncTimeHud(snapshot.gameTime, snapshot.timePhase, snapshot.lifeCalendarHudLines);
  }

  /**
   * QA 상태 미러를 지연 출처로 건다. 스냅샷은 자동화가 textContent 를 읽을 때만 만들어진다 —
   * 값은 읽는 시점의 씬 상태라 매 프레임 미리 채우던 것보다 늦지 않다. 보이는 HUD 는 호출자가
   * syncVisibleHud 로 따로 맞춘다. 계측 부팅이 아니면 아무것도 하지 않는다.
   */
  syncRuntimeStateSource(
    source: () => RuntimeStateSnapshot,
    live?: { readonly inputEnabled: boolean; readonly running: boolean; readonly x: number; readonly y: number; readonly mapId: string },
  ): void {
    if (!this.qaInstrumentation) return;
    const host = this.host();
    if (!host) return;
    this.stateSnapshotSource = source;
    const node = this.mirrorNode(host, this.stateJsonNode, "runtime-state-json", "runtime-state-json");
    this.stateJsonNode = node;
    this.stateJsonText = undefined;
    // 디버그 패널처럼 매 프레임 몇 개 값만 보는 소비자가 덤프 전체를 만들지 않도록 싼 값만 속성에 둔다.
    if (live) {
      const flags = `${live.mapId}|${live.x}|${live.y}|${live.inputEnabled}|${live.running}`;
      if (node.dataset.liveFlags !== flags) node.dataset.liveFlags = flags;
    }
    if (this.lazyStateNodes.has(node)) return;
    this.lazyStateNodes.add(node);
    const overlay = this;
    const fallback = inheritedDescriptor(node, "textContent");
    // 상자 크기를 가진 채로 둔다 — 빈 <pre> 는 CSS 가 없는 표면에서 높이 0 이 되어 가시성 대기가 멈춘다.
    fallback?.set?.call(node, "{}");
    Object.defineProperty(node, "textContent", {
      configurable: true,
      get(this: HTMLElement): string {
        const read = overlay.stateJsonNode === node ? overlay.stateSnapshotSource : undefined;
        if (read) {
          try {
            return JSON.stringify(read());
          } catch (error) {
            console.warn("[runtime-dom] state mirror snapshot failed:", error);
          }
        }
        return (fallback?.get?.call(this) as string | undefined) ?? "";
      },
      set(this: HTMLElement, value: string) {
        fallback?.set?.call(this, value);
      },
    });
  }

  syncAudioState(audio: AudioCommandState): void {
    const host = this.host();
    if (!host) return;
    // QA-only mirror; audio playback itself is owned by the audio engine.
    if (!this.qaInstrumentation) return;
    const node = this.mirrorNode(
      host,
      this.audioJsonNode,
      "audio-state-json",
      "runtime-state-json runtime-audio-state-json"
    );
    if (node !== this.audioJsonNode) {
      this.audioJsonNode = node;
      this.audioJsonText = undefined;
    }
    const serialized = JSON.stringify(audio);
    if (serialized !== this.audioJsonText) {
      node.textContent = serialized;
      this.audioJsonText = serialized;
    }
  }

  /**
   * QA 거울 노드를 찾거나 만든다. 캐시한 노드가 여전히 이 host 의 자식이면 그대로 쓴다 —
   * host 가 바뀌거나(새 재생 세션) 노드가 떨어져 나가면 다시 질의한다.
   */
  private mirrorNode(
    host: HTMLElement,
    cached: HTMLElement | undefined,
    testId: string,
    className: string
  ): HTMLElement {
    if (cached && cached.parentElement === host) return cached;
    const existing = host.querySelector(`[data-testid='${testId}']`);
    if (existing instanceof HTMLElement) return existing;
    const node = document.createElement("pre");
    node.className = className;
    node.dataset.testid = testId;
    host.append(node);
    return node;
  }

  // 픽처 레이어를 실제 이미지로 렌더한다. 리소스가 이미지로 해석되면 <img> 슬롯을,
  // 아니면 기존 텍스트 라벨을 배치한다(폴백/테스트 호환). z-order 는 픽처 번호로 유도하고,
  // durationMs 와 실행 중인 Show/Move Picture 의 일회성 의도가 함께 있을 때만 트윈한다.
  syncPictureLayer(pictures: Record<string, PictureState>, actorGraphic?: ActorPictureGraphic): void {
    const host = this.host();
    if (!host) return;
    const layer = pictureLayerFor(host, undefined);
    const project = safeProject();
    const present = new Set<string>();
    for (const picture of Object.values(pictures)) {
      present.add(picture.pictureId);
      // 섞기 방식이 있는 그림은 방식별 형제 층에 둔다 — 아래 pictureLayerFor 주석.
      this.syncPictureSlot(picture.blendMode ? pictureLayerFor(host, picture.blendMode) : layer, picture, project, actorGraphic);
    }
    for (const [id, slot] of this.pictureSlots) {
      if (present.has(id)) continue;
      slot.container.remove();
      this.pictureSlots.delete(id);
    }
    // 진행 중인 트윈이 있을 때만 rAF 를 건다. 예전에는 픽처가 없어도 매 프레임 rAF 를 예약했다.
    if (this.hasActivePictureTween()) this.ensurePictureTicker();
  }

  private hasActivePictureTween(): boolean {
    for (const slot of this.pictureSlots.values()) if (slot.durationMs > 0) return true;
    return false;
  }

  private syncPictureSlot(
    layer: HTMLElement,
    picture: PictureState,
    project: RuntimeAssetProject | undefined,
    actorGraphic?: ActorPictureGraphic
  ): void {
    const target = pictureTransformFromState(picture);
    let slot = this.pictureSlots.get(picture.pictureId);
    // 슬롯이 이 호출에서 처음 만들어졌는지. 첫 표시는 트윈 분기 조건이 다르다(아래 주석).
    const created = !slot;
    if (!slot) {
      const container = document.createElement("div");
      container.className = "picture-layer-item";
      container.dataset.pictureId = picture.pictureId;
      container.dataset.testid = `picture-${picture.pictureId}`;
      layer.append(container);
      slot = {
        container,
        img: null,
        label: null,
        sprite: null,
        resourceId: "",
        displayed: target,
        from: target,
        to: target,
        startedAt: this.pictureNow(),
        durationMs: 0,
      };
      this.pictureSlots.set(picture.pictureId, slot);
    }
    // 섞기 방식이 바뀌면 그 방식의 층으로 옮긴다(슬롯·트윈 상태는 그대로).
    if (slot.container.parentElement !== layer) layer.append(slot.container);
    const prevMedia = slot.img ?? slot.sprite;
    this.syncPictureMedia(slot, picture, project, actorGraphic);
    const currentMedia = slot.img ?? slot.sprite;
    const mediaReplaced = !created && prevMedia !== currentMedia;
    slot.container.style.zIndex = String(20 + pictureZIndex(picture.pictureId));
    const duration = picture.durationMs ?? 0;
    const transitionRequested = takePendingPictureTransition(picture);
    if (created && duration > 0 && transitionRequested) {
      const from: PictureTransform = { ...target, opacity: 0 };
      slot.from = from;
      slot.to = target;
      slot.startedAt = this.pictureNow();
      slot.durationMs = duration;
      slot.easing = picture.easing;
      slot.displayed = from;
      applyPictureTransform(slot.container, from, currentMedia);
    } else if (duration > 0 && transitionRequested && !pictureTransformsEqual(slot.to, target)) {
      slot.from = slot.displayed;
      slot.to = target;
      slot.startedAt = this.pictureNow();
      slot.durationMs = duration;
      slot.easing = picture.easing;
      if (mediaReplaced) applyPictureTransform(slot.container, slot.displayed, currentMedia);
    } else if (created || !pictureTransformsEqual(slot.to, target) || (duration <= 0 && slot.durationMs > 0)) {
      // 정지한 픽처는 목표가 같으면 스타일을 다시 쓰지 않는다(매 프레임 불리는 경로다).
      slot.from = target;
      slot.to = target;
      slot.durationMs = 0;
      slot.displayed = target;
      applyPictureTransform(slot.container, target, currentMedia);
    } else if (mediaReplaced) {
      // 이미지↔actor 스프라이트 교체로 미디어 노드가 바뀌면 현재 회전·변환을 새 노드에 다시 입힌다(진행 중 트윈은 유지).
      applyPictureTransform(slot.container, slot.displayed, currentMedia);
    }
  }

  private syncPictureMedia(
    slot: PictureSlot,
    picture: PictureState,
    project: RuntimeAssetProject | undefined,
    actorGraphic?: ActorPictureGraphic
  ): void {
    // "actor:<배우 ID>" — 그 배우가 지금 입은 걷기 그림(아래 보기·서 있는 칸). 성별 선택·옷 갈아입기를 따른다.
    const actorId = actorPictureActorId(picture.resourceId);
    const actorSprite = actorId ? actorGraphic?.(actorId) ?? null : null;
    if (actorSprite) {
      slot.img?.remove();
      slot.img = null;
      slot.label?.remove();
      slot.label = null;
      if (!slot.sprite) {
        const sprite = document.createElement("span");
        sprite.className = "picture-layer-image picture-layer-actor";
        sprite.setAttribute("role", "img");
        sprite.setAttribute("aria-label", picture.pictureId);
        slot.container.append(sprite);
        slot.sprite = sprite;
      }
      const key = `${actorSprite.spriteUrl}|${actorSprite.characterIndex}`;
      if (slot.spriteKey !== key) {
        applyCharsetFrameCrop(slot.sprite, actorSprite.spriteUrl, { characterIndex: actorSprite.characterIndex, direction: "down", pattern: 1 });
        slot.spriteKey = key;
      }
      slot.container.dataset.render = "actor";
      slot.resourceId = picture.resourceId;
      return;
    }
    slot.sprite?.remove();
    slot.sprite = null;
    slot.spriteKey = undefined;
    const url = resolvePictureSource(picture.resourceId, project);
    if (url) {
      slot.label?.remove();
      slot.label = null;
      if (!slot.img) {
        const img = document.createElement("img");
        img.className = "picture-layer-image";
        img.alt = picture.pictureId;
        slot.container.append(img);
        slot.img = img;
      }
      const fitOversizedPicture = (): void => {
        const img = slot.img;
        const host = this.host();
        if (!img || !host) return;
        const hostW = host.clientWidth || 0;
        const hostH = host.clientHeight || 0;
        const natW = img.naturalWidth || 0;
        const natH = img.naturalHeight || 0;
        if (hostW <= 0 || hostH <= 0 || natW <= 0 || natH <= 0) return;
        const currentSys = store.getCurrent()?.system;
        const smoothArt = currentSys?.portraitStyle === "smooth" || currentSys?.dialogueStyle === "cinematic-bust-veil";
        img.style.imageRendering = smoothArt ? "auto" : "";
        const isFullscreenCg =
          (picture.x ?? 0) === 0 &&
          (picture.y ?? 0) === 0 &&
          (picture.scale ?? 100) === 100 &&
          natW >= 480 &&
          Math.abs(natW / natH - hostW / hostH) < 0.12;
        if (isFullscreenCg) {
          img.style.width = `${hostW}px`;
          img.style.height = `${hostH}px`;
          img.style.objectFit = "cover";
        } else if (natW > hostW * 1.15 || natH > hostH * 1.15) {
          // 고해상도 생성 CG(예: 1672×941)가 480×270 무대에 3.5배 확대되어 잘리는 현상을 막는다.
          const ratio = Math.min(hostW / natW, hostH / natH);
          img.style.width = `${Math.max(1, Math.round(natW * ratio))}px`;
          img.style.height = `${Math.max(1, Math.round(natH * ratio))}px`;
          img.style.objectFit = "";
        } else {
          img.style.width = "";
          img.style.height = "";
          img.style.objectFit = "";
        }
      };
      slot.img.onload = fitOversizedPicture;
      if (slot.resourceId !== picture.resourceId) {
        slot.img.src = url;
      }
      if (slot.img.complete && slot.img.naturalWidth > 0) fitOversizedPicture();
      slot.container.dataset.render = "image";
    } else {
      slot.img?.remove();
      slot.img = null;
      if (!slot.label) {
        const label = document.createElement("span");
        label.className = "picture-layer-label";
        slot.container.append(label);
        slot.label = label;
      }
      slot.label.textContent = resourceDisplayName(picture.resourceId, picture.pictureId);
      slot.container.dataset.render = "label";
    }
    slot.resourceId = picture.resourceId;
  }

  // 진행 중인 픽처 트윈이 있으면 requestAnimationFrame 으로 프레임마다 보간을 적용한다.
  private ensurePictureTicker(): void {
    if (this.pictureRafId !== 0) return;
    if (typeof requestAnimationFrame !== "function") {
      // rAF 미지원 환경(테스트 등)에서는 트윈 없이 최종 상태로 즉시 확정한다.
      this.finishPictureTweens();
      return;
    }
    const tick = (): void => {
      const stillAnimating = this.stepPictureTweens();
      this.pictureRafId = stillAnimating ? requestAnimationFrame(tick) : 0;
    };
    this.pictureRafId = requestAnimationFrame(tick);
  }

  private stepPictureTweens(): boolean {
    let animating = false;
    const now = this.pictureNow();
    for (const slot of this.pictureSlots.values()) {
      if (slot.durationMs <= 0) continue;
      const progress = tweenProgress(now - slot.startedAt, slot.durationMs);
      slot.displayed = interpolatePictureTransform(slot.from, slot.to, easedTweenProgress(progress, slot.easing));
      applyPictureTransform(slot.container, slot.displayed, slot.img ?? slot.sprite);
      if (progress >= 1) {
        slot.durationMs = 0;
        slot.from = slot.to;
        slot.displayed = slot.to;
      } else {
        animating = true;
      }
    }
    return animating;
  }

  private finishPictureTweens(): void {
    for (const slot of this.pictureSlots.values()) {
      if (slot.durationMs <= 0) continue;
      slot.displayed = slot.to;
      slot.durationMs = 0;
      slot.from = slot.to;
      applyPictureTransform(slot.container, slot.to, slot.img ?? slot.sprite);
    }
  }

  private syncTimerHud(timers: Record<string, number>, active: Record<string, boolean>): void {
    const host = this.host();
    if (!host) return;
    const entries = Object.entries(timers).filter(([id, seconds]) => seconds > 0 || active[id] === true);
    // 매 프레임 불린다 — 노드를 기억해 두고 글자가 바뀔 때만 쓴다.
    const existing = this.timerHudNode?.parentElement === host
      ? this.timerHudNode
      : host.querySelector("[data-testid='runtime-timer-hud']");
    if (entries.length === 0) {
      existing?.remove();
      this.timerHudNode = undefined;
      return;
    }
    const node = existing instanceof HTMLElement ? existing : document.createElement("div");
    if (!existing) {
      node.className = "runtime-timer-hud";
      node.dataset.testid = "runtime-timer-hud";
      host.append(node);
    }
    // 엔진 기본 타이머(timer1·timer2) 이름은 플레이어에게 뜻이 없다 — 시간만 보인다. 저작자가 이름 붙인 타이머는 이름을 단다.
    const text = entries.map(([id, seconds]) => `${/^timer[12]$/.test(id) ? "" : `${id}: `}${formatTimer(seconds)}${active[id] ? "" : " paused"}`).join("  ");
    if (node !== this.timerHudNode || text !== this.timerHudText) {
      node.textContent = text;
      this.timerHudNode = node;
      this.timerHudText = text;
    }
  }

  private syncTimeHud(gameTime: GameTime | undefined, phase: TimePhase | undefined, lines?: readonly string[]): void {
    const host = this.host();
    if (!host) return;
    const existing = this.timeHudNode?.parentElement === host
      ? this.timeHudNode
      : host.querySelector("[data-testid='runtime-time-hud']");
    if (!gameTime) {
      existing?.remove();
      this.timeHudNode = undefined;
      return;
    }
    const node = existing instanceof HTMLElement ? existing : document.createElement("div");
    if (!existing) {
      node.className = "runtime-time-hud";
      node.dataset.testid = "runtime-time-hud";
      host.append(node);
    }
    const nextPhase = phase ?? "";
    const text = lines?.length ? lines.join("\n") : formatGameTime(gameTime);
    if (node !== this.timeHudNode || nextPhase !== this.timeHudPhase) node.dataset.phase = nextPhase;
    if (node !== this.timeHudNode || text !== this.timeHudText) node.textContent = text;
    this.timeHudNode = node;
    this.timeHudText = text;
    this.timeHudPhase = nextPhase;
  }
}

// 현재 프로젝트(에셋 해석용). store 가 아직 준비되지 않았어도 안전하게 undefined 반환.
function inheritedDescriptor(target: object, key: string): PropertyDescriptor | undefined {
  for (let proto = Object.getPrototypeOf(target); proto; proto = Object.getPrototypeOf(proto)) {
    const descriptor = Object.getOwnPropertyDescriptor(proto, key);
    if (descriptor) return descriptor;
  }
  return undefined;
}

function safeProject(): RuntimeAssetProject | undefined {
  try {
    return store.getCurrent();
  } catch {
    return undefined;
  }
}

// 픽처 변환값을 컨테이너 DOM 스타일에 적용한다. 위치는 left/top, 크기/회전은 transform, 투명도는 opacity.
/**
 * 그림 층. 보통 그림은 `picture-layer` 하나, 섞기 방식이 있는 그림은 방식마다 형제 층
 * (`picture-layer-add` 등)이며 **층 자체**에 `mix-blend-mode` 를 건다.
 *
 * 왜 층 단위인가: `.picture-layer` 는 z-index 로 자기 스태킹 컨텍스트를 만든다(대화창 위로 새지
 * 않게 가두는 장치 — tabs-b-status-menu-main.css). 그 안의 그림에 섞기를 걸면 같은 층 안의
 * 투명한 배경과만 섞여 게임 화면에는 아무 일도 없다. 층을 형제로 빼면 층 전체가 아래 게임 화면과 섞인다.
 * 대가: 섞기 층은 보통 층 위에 그려진다(그림 번호 순서는 같은 층 안에서만 지켜진다).
 */
function pictureLayerFor(host: HTMLElement, blendMode: BlendModeName | undefined): HTMLElement {
  const testid = blendMode && blendMode !== "normal" ? `picture-layer-${blendMode}` : "picture-layer";
  const existing = host.querySelector(`[data-testid='${testid}']`);
  if (existing instanceof HTMLElement) return existing;
  const layer = document.createElement("div");
  layer.className = "picture-layer";
  layer.dataset.testid = testid;
  if (testid !== "picture-layer") {
    layer.dataset.blend = blendMode;
    layer.style.mixBlendMode = cssMixBlendMode(blendMode);
  }
  host.append(layer);
  return layer;
}

function applyPictureTransform(container: HTMLElement, transform: PictureTransform, media?: HTMLElement | null): void {
  container.style.left = `${transform.x}px`;
  container.style.top = `${transform.y}px`;
  // scale 은 왼쪽 위 기준(배경·좌표 규약 유지), 회전은 그림 자체 중심(transform-origin: center)으로 돌려
  // 날아가며 구를 때 왼쪽 위 꼭짓점을 축으로 크게 빙글빙글 흔들리지 않게 한다.
  if (media && Math.abs(transform.rotation) > 0.001) {
    container.style.transform = pictureCssTransform({ ...transform, rotation: 0 });
    media.style.transform = `rotate(${Math.round(transform.rotation * 1000) / 1000}deg)`;
  } else {
    container.style.transform = pictureCssTransform(transform);
    if (media && media.style.transform) media.style.transform = "";
  }
  container.style.opacity = String(pictureCssOpacity(transform));
}

function formatTimer(seconds: number): string {
  const safeSeconds = Math.max(0, Math.floor(seconds));
  const mins = Math.floor(safeSeconds / 60);
  const secs = safeSeconds % 60;
  return `${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}`;
}
