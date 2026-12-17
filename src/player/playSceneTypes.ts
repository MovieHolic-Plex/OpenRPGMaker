import type Phaser from "phaser";
import type { Interpreter } from "@/player/interpreter";
import type { Input, Dir } from "@/player/input";
import type { RuntimeEventPositions } from "@/project/runtimeEventState"
import type { RuntimeEventView } from "@/project/runtimeEventState"
import type { RuntimeDomOverlay } from "@/player/runtimeDom";
import type { PlayerSpriteResource } from "@/player/playerSpriteResources";
import type { GameMap, MapId, MoveCommand, TransferDirection, TransferFade, TransferTransition, Trigger } from "@/project/types";
import type { PlaySession } from "@/project/session";
import type { LightingAmbientTransition } from "@/project/lightingRules";
import type { WeatherParams, WeatherTransition } from "@/player/weather/weatherModel";
import type { FieldSpawnRuntimeState } from "@/player/fieldSpawns";
import type { TimePhase } from "@/project/gameTime";
import type { RuntimePerfCounters } from "@/player/runtimePerfCounters";

export const DIRECTION_ROW: Record<Dir, number> = {
  down: 0,
  left: 1,
  right: 2,
  up: 3,
};

export type ParallelProcess = {
  pageId: string;
  currentEventId?: string;
  interpreter: Interpreter;
  waitMs: number;
  started: boolean;
  pendingTimeTransition?: Promise<boolean>;
  pendingBattle?: import("./scheduledBattle").PendingScheduledBattle;
  stopped?: boolean;
  /**
   * 한 프레임의 단계 상한(16)에 걸려 **아직 처리하지 않은** 인터프리터 결과. 다음 프레임에 resume 보다 먼저
   * 이것부터 처리한다. 예전에는 버려져서 17번째 명령(타일 변경·대기 등)이 조용히 사라졌다(퍼징 반례).
   */
  pendingResult?: import("./interpreter").StepResult;
  /** 이 실행이 한 번이라도 대기·블로킹으로 양보했는가. 양보 없이 예산을 다 쓴 실행만 안전 정지로 세운다. */
  yielded?: boolean;
  safetyStop?: import("@/player/runtimeSafetyStop").RuntimeSafetyStop;
};

/** 걷는 NPC 가 떠난 칸을 보고 눌러도 말을 거는 여유(ms). */
export const VACATED_GRACE_MS = 300;

export type AutonomousMover = {
  stopOnBlocked?: boolean;
  moves: MoveCommand[];
  step: number;
  timer: number;
  repeat: boolean;
  strategy: "sequence" | "random" | "approach" | "chase";
  facing: Dir;
  directionFix: boolean;
  through: boolean;
  animationEnabled: boolean;
  opacity: number;
  speedRank: number;
  frequencyRank: number;
  moveIntervalMs: number;
  moveDurationMs: number;
  activeMove: AutonomousMoveTween | null;
  /** 방금 떠난 칸 — 걸음이 끝난 직후 잠깐, 그 칸을 보고 눌러도 말을 건다(playSceneMovement.findWalkerLeaving). */
  vacated?: { readonly x: number; readonly y: number; readonly until: number };
  /**
   * 걷기 패턴 위상(0~3). 한 칸에 두 장씩 넘어가고 다음 칸은 이어서 — 왼발·오른발이 칸마다 번갈아 나온다.
   * 예전에는 칸마다 같은 발로 다시 시작했다(2026-10-22 「NPC 걷는 게 이상함」).
   */
  walkPhase?: number;
  /**
   * 페이지 자율 이동(custom·random)의 산책 리듬(@/player/npcStroll): 같은 방향 걸음은 이어 걷고, 방향이 바뀔 때만
   * 흔들린 길이로 멈춘다. 명령 경로·시간표·생활 이동·추격에는 켜지 않는다.
   */
  naturalStroll?: boolean;
  /** 무작위 산책의 지금 걷기 묶음 — 이 방향으로 left 칸 더. */
  wanderRun?: { readonly dir: Dir; readonly left: number };
  /** 마지막으로 시작한 한 칸 걸음의 방향(막히면 지운다). */
  lastStepDir?: Dir;
  /** 이번 멈춤의 길이 배율(빈도 간격에 곱함). */
  pauseScale?: number;
  /** 명령 경로: 앞 걸음이 끝나며 남은 시간(ms). 다음 걸음이 이만큼 앞서 시작해 칸 경계에서 프레임을 잃지 않는다. */
  carryMs?: number;
  /** 명령 경로: 다음 명령 전에 쉴 시간(ms). 경로 안 `wait` 명령이 빈도 간격만큼 건다. 없으면 바로 다음 명령. */
  routeWaitMs?: number;
  sightRange?: number;
  giveUpRange?: number;
  pathfind?: boolean;
  /** 원거리 적의 거리 유지 밴드(액션 전투 상태기가 심는다). */
  kite?: import("@/battle/action/kiting").KiteBand;
  /**
   * 추겁 목표 좌표 오버라이드. 진영 전투에서 적이 플레이어 대심 NPC 를 노릴 때
   * 액션 전투 상태기가 매 프레임 심는다. 있으면 추겁 경로가 이 칸을 목표로 삼는다.
   */
  chaseTarget?: { readonly x: number; readonly y: number } | undefined;
  /** Cache identity only; persisted search targets live in session.horror. */
  pursuitTargetKey?: string;
  chasePathBlocked?: boolean;
  chaseRepathTimerMs?: number;
  chasePath?: { readonly x: number; readonly y: number }[];
  chaseActive?: boolean;
  /** movement.sightAlert: 직접 시야에 든 적이 있어 이미 놀람을 한 번 냈다(완전히 놓치면 다시 낸다). */
  alertSeen?: boolean;
  /** 놀람 뒤 남은 멈춤(ms) — 이 동안 추격 걸음을 떼지 않는다. */
  alertHoldMs?: number;
  /** movement.chaseLunge: 발견 뒤 남은 덮치기 칸 수. */
  lungeLeft?: number;
  /** movement.approachStyle: 추격 중 지금까지 뗀 칸 수(묶음 쉼 계산)와 이번 칸 뒤 쉴 시간. */
  approachStep?: number;
  approachPauseMs?: number;
  /** 추격 박자(@/project/chaseTempo): 주인공보다 빠른 추격자가 숨 고르기 없이 달린 칸 수. */
  chaseFastSteps?: number;
  /** 숨 고르기 남은 시간(ms) — 이 동안 서서 헐떡인다(빠른 추격자를 따돌릴 틈). */
  chaseBreathMs?: number;
  /** 추격 전술(@/player/chaseTactics)이 고른 지금 목표 칸 — 바뀌면 경로를 다시 찾는다. */
  chaseGoalKey?: string;
  /** 접촉 전투를 막 열었다 — 이벤트가 끝난 뒤 이만큼(ms) 다시 열지 않는다(도망친 뒤 같은 자리에서 곧바로 재전투 방지). */
  contactCooldownMs?: number;
  /** 벽·지형을 통과한다(chaseBrain ghost). 맵 밖·다른 캐릭터 몸은 그대로 막힌다. */
  phaseWalls?: boolean;
  /** 순찰+추격: 직전 프레임에 추격 상태였다. 추격이 끝나면 순찰을 처음 걸음부터 다시 시작한다. */
  patrolChasing?: boolean;
  chaseHome?: { readonly x: number; readonly y: number };
  /** 액션 전투 상태기계가 선딜/후딜/돌진 중 이동을 억제할 때 세운다. */
  actionFrozen?: boolean;
  /**
   * 같은 걸음이 연속으로 막힌 횟수. `retryBlockedSteps` 무버만 쓴다.
   * playSceneAutonomous §retryBlockedStep 참조.
   */
  blockedSteps?: number;
  /** 명령 경로의 다음 칸에 지나가는 차가 서 있어 기다린 시간(ms). 한계(3초)를 넘으면 걸음을 소비한다 — playSceneAutonomous §waitForPassingVehicle. */
  transitWaitMs?: number;
  /** 명령 경로가 막혀 주인공을 한 칸 비켜 세웠다(commandRouteDetour.sidestepForPlayer) — 한 번만. */
  playerSidestepped?: boolean;
  /** 페이지 생활 경로만 막힌 걸음을 보존하고 이벤트 점유를 피해 재탐색한다. */
  livingRoute?: boolean;
  /** 재탐색 사이의 시뮬레이션 시간. 표면 갱신/성공한 걸음에서 초기화하지 않는다. */
  livingRepathCooldownMs?: number;
  /** 마지막으로 재탐색 차례를 받은 순번. 작을수록 오래 기다렸다(프레임 예산 공정 배분). */
  livingRepathTurn?: number;
  /**
   * 막힌 걸음을 소비하지 않고 다시 시도할지. **계산된** 경로(시간표·생활 이동의 A* 결과)만
   * 세운다 — 절대 방향 배열이라 한 걸음을 잃으면 남은 계획 전부가 실제 위치와 어긋난다.
   *
   * 작가가 쓴 페이지 이동 경로는 세우지 않는다. 그쪽은 막히면 걸음을 소비하고 넘어가는 것이
   * 이 엔진의 기존 동작이고(test/runtimeMoveRouteCommands), 작가는 "이 칸이 막혀 있으면
   * 이번엔 건너뛴다" 를 전제로 경로를 짠다. 단 하나의 예외: 다음 칸을 지나가는 차·버스가 덮고 있으면
   * 최대 3초 기다린다(`transitWaitMs`, playSceneAutonomous §waitForPassingVehicle).
   */
  retryBlockedSteps?: boolean;
  /** Authored non-skippable patrols never consume a blocked absolute step. */
  preserveBlockedSteps?: boolean;
  /**
   * 다른 인물에게 막힌 반복 순찰(preserveBlockedSteps)이 한 번만 돌아가는 덧걸음. 경로 배열(moves)은 그대로 두고
   * 이 걸음들을 먼저 걷고 나면 step 을 resumeStep(막힌 직선 구간의 끝 다음)으로 옮긴다 — playSceneAutonomous §routeDetour.
   */
  routeDetour?: { moves: MoveCommand[]; resumeStep: number; end: { readonly x: number; readonly y: number }; blocked: number };
};

export type AutonomousMoveTween = {
  readonly fromX: number;
  readonly fromY: number;
  readonly toX: number;
  readonly toY: number;
  readonly dir: Dir;
  readonly baseFrame: number;
  elapsedMs: number;
  /** 체공 곡선. 있으면 스프라이트가 원점 리프트로 떠오른다(걸음 애니메이션 대신 정지 프레임). */
  readonly hop?: import("@/player/characterHop").CharacterHop;
  /** 이 한 수의 지속 시간. 없으면 mover.moveDurationMs(이동 속도) 를 쓴다. */
  readonly durationMs?: number;
  /** 다가오는 방식의 몸짓 — 진행 수직 흔들림(sway)·위아래(bob), 칸 비율. sign 은 흔들리는 쪽. */
  readonly approach?: { readonly sway: number; readonly bob: number; readonly sign: number };
};

export type RuntimeTimer = {
  remaining: number;
  active: boolean;
};

export type TimeTintVisual = {
  readonly color: number;
  readonly alpha: number;
};

export type TimeTintTransition = {
  readonly from: TimeTintVisual;
  readonly to: TimeTintVisual;
  readonly durationMs: number;
  elapsedMs: number;
};

/** Last tint submitted to the Graphics object. Matching values skip clear and fill. */
export type TimeTintPaint = {
  color: number;
  alpha: number;
  width: number;
  height: number;
};

export type TransferRequest = {
  readonly mapId: MapId;
  readonly x: number;
  readonly y: number;
  readonly direction?: TransferDirection;
  readonly fade?: TransferFade;
  readonly transition?: TransferTransition;
};

export interface PlayerRouteState {
  stopOnBlocked?: boolean;
  moveDurationMs?: number;
  /** Apply a retargeted route's speed only after the current step lands. */
  nextMoveDurationMs?: number;
  moves: MoveCommand[];
  index: number;
  repeat: boolean;
  /**
   * 통과 ON/OFF(`setThrough`)의 현재 값. NPC 의 `AutonomousMover.through` 와 짝이고,
   * **이 루트가 사는 동안만** 산다 — 수명 계약은 `clearPlayerRouteThrough`(playerRouteState) 주석.
   */
  through?: boolean;
  /** 맵 탭(클릭)으로 시작한 경로 — 패드·키 입력이 들어오면 그만두고, 걷는 중 새 탭이 갈아 끼운다. */
  pointer?: boolean;
  /**
   * 사람이 시킨 자유 걷기(맵 탭·QA 걷기 훅) — 이벤트가 돌기 시작하면 지금 걸음이 칸에 닿는 대로 그만둔다.
   * 이벤트(moveEvent·길찾기)가 시킨 강제 이동은 이 표시가 없어 해석기가 기다리는 동안에도 계속 걷는다.
   * 없으면 닿기(playerTouch) 놀래킴의 대사창이 떠 있는데 주인공이 목적지까지 계속 걸었다(2026-10-25 심판 J62, 공포 학교).
   */
  yieldsToEvents?: boolean;
  /**
   * moveEvent `route.skippable === false`. 막힌 걸음(move·stepForward)은 버리고
   * 다음 명령으로 가지 않고, 다음 프레임에 같은 걸음을 다시 시도한다.
   * 페이지 순찰의 `preserveBlockedSteps` 와 같은 계약이다.
   */
  preserveBlockedSteps?: boolean;
  /** 이 경로는 달린다(맵 탭으로 먼 곳에 갈 때 — playScenePointerMove TAP_RUN_MIN_STEPS). 생략 = 걷기(이벤트 강제 이동). */
  dash?: boolean;
}

/**
 * 주인공 체공 상태. 걸음 이동(`moving`/`moveProgress`) 과 **별도 채널**이다 —
 * 낙하는 타일 이동 없이 제자리에서 떨어지므로 이동 상태기에 얹을 수 없다.
 */
export interface PlayerHopState {
  readonly hop: import("@/player/characterHop").CharacterHop;
  /** 지나간 논리 프레임. 체공도 걸음과 같은 60Hz 틱으로 간다(hopFrames = round(durationMs / 틱). */
  elapsedFrames: number;
  /** 이 체공이 끝나면 걸음 이동 부수효과(발소리·인카운터·독)를 한 걸음으로 셀지. */
  readonly countsAsStep: boolean;
  /** 턱 넘기처럼 중간 칸을 건너뛴 체공이면 그 칸. 동료 궤적에 끼워 넣어 한 칸씩 따라오게 한다. */
  readonly via?: { readonly x: number; readonly y: number };
}

export interface PlaySceneContext extends Phaser.Scene {
  tileLayer: Phaser.GameObjects.Container;
  /** Track B 유기적 자유-픽셀 지면 길·패치 컨테이너 — 하층(0) 위 · 매크로 명암(25k) 아래. */
  groundPatchLayer?: Phaser.GameObjects.Container;
  /** Track A 매크로 지면 명암·색조 존 컨테이너 — 하층(0) 위 · 바닥 데칼(50k) 아래. */
  groundTintLayer?: Phaser.GameObjects.Container;
  /** 하이브리드(B안) 자유 픽셀 바닥 데칼 컨테이너 — 하층(0) 위 · 캐릭터(100k+) 아래. */
  groundDecalLayer?: Phaser.GameObjects.Container;
  /** ★ 상층 타일 전용 — depth 가 same 캐릭터보다 높아야 숲 수관이 캐릭터 위에 그린다. */
  upperTileLayer: Phaser.GameObjects.Container;
  player: Phaser.GameObjects.Sprite;
  playerSprite: PlayerSpriteResource;
  input_: Input;
  session: PlaySession;
  battleAbortController?: AbortController;
  map: GameMap;
  inputEnabled: boolean;
  running: boolean;
  eventPositions: RuntimeEventPositions;
  eventSprites: Map<string, Phaser.GameObjects.Sprite>;
  /** Runtime-only charset frame overrides from setEventGraphicPattern (cleared on map reset). */
  eventGraphicPatternOverrides: Map<string, number>;
  /**
   * 이동 경로 changeOpacity 가 남긴 이벤트 불투명도(0..255, cleared on map reset). 경로가 끝나도, 표면을 다시 그려도 그 페이지가 서 있는 동안 유지된다 —
   * 페이지가 바뀌면(다른 그림·상태로 다시 나타남) 잊는다.
   * 없으면 흐려져 떠난 인물이 다음 갱신에 255 로 되살아나 몸과 들고 있던 빛이 다시 보였다(폴른 스타 B4 숲지기, 2026-11-03).
   */
  eventOpacityOverrides?: import("@/player/eventOpacityOverrides").EventOpacityOverrides;
  followerSprites: Map<string, Phaser.GameObjects.Sprite>;
  runtimeDom: RuntimeDomOverlay;
  parallelProcesses: Map<string, ParallelProcess>;
  autoStartedKeys: Set<string>;
  /** 걸음 없이 같은 자동 실행이 다시 시작된 횟수. 맵을 다시 읽어도 지우지 않는다(playSceneSafetyStop.ts). */
  autorunRepeats?: Map<string, { step: number; count: number }>;
  /** 이번 플레이에서 테스트 안전 레일이 멈춘 기록. 상태 JSON·__oprnSafetyStops 로 도구가 읽는다. */
  safetyStops?: import("@/player/runtimeSafetyStop").RuntimeSafetyStop[];
  pageMoveRouteKeys: Set<string>;
  pageMoveRouteEventIds: Set<string>;
  commandMoveRouteEventIds: Set<string>;
  missingResources: Set<string>;
  tileX: number;
  tileY: number;
  movingFrom: { x: number; y: number };
  movingTo: { x: number; y: number };
  moving: boolean;
  moveProgress: number;
  /** 이번 걸음에서 지나간 논리 프레임. 걸음은 round(moveDurationMs / 틱) 프레임에 정확히 끝난다(RPG Maker 식). */
  moveElapsedFrames: number;
  moveDurationMs: number;
  /** deltaMs → 60Hz 논리 틱 변환의 잔여(ms). 주사율과 무관하게 1초 = 60틱이 되게 한다. */
  logicTickAccumulatorMs: number;
  dashing: boolean;
  facing: Dir;
  walkFrame: number;
  walkTimer: number;
  lastActionTargetKey: string;
  // 주인공 강제 이동 루트(이동 루트 설정 → 주인공). null 이면 일반 입력 이동.
  playerRoute: PlayerRouteState | null;
  autonomousNPCs: Map<string, AutonomousMover>;
  runtimeTimers: Map<string, RuntimeTimer>;
  fieldSpawnState: FieldSpawnRuntimeState | null;
  lightingOverlayImage?: Phaser.GameObjects.Image;
  lightingMaskTexture?: Phaser.Textures.CanvasTexture;
  lightingMaskSignature: string;
  /** 오버레이에 지금 걸린 섞기(곱하기 막). 바뀔 때만 setBlendMode. */
  lightingOverlayBlend?: "NORMAL" | "MULTIPLY";
  lightingClockMs: number;
  lightingFixedAccumulatorMs: number;
  lightingTransition: LightingAmbientTransition | null;
  lightingTransitionWaiters: Array<() => void>;
  weatherLayer?: Phaser.GameObjects.Container;
  weatherGraphics?: Phaser.GameObjects.Graphics;
  weatherMistLayers?: Phaser.GameObjects.TileSprite[];
  /** 마지막으로 입자를 그린 조건. 같으면 renderWeather 가 다시 그리지 않는다. */
  weatherDrawSignature?: string;
  weatherClockMs: number;
  weatherFixedAccumulatorMs: number;
  weatherDisplayed: WeatherParams;
  weatherTargetSignature: string;
  weatherTransition: WeatherTransition | null;
  /** 월드 좌표 구름 실루엣의 인접 위상을 보간하는 두 TileSprite. */
  cloudShadowSprites?: Phaser.GameObjects.TileSprite[];
  cloudShadowClockMs: number;
  /** 모양 텍스처 여덟 장이 다 구워진 구름 양(amount). 프레임마다 한 장씩 굽는다(playSceneCloudShadows). */
  cloudShadowTexturesReady?: Set<number>;
  timeFixedAccumulatorMs: number;
  timeMinuteAccumulator: number;
  timeSleepInProgress: boolean;
  timeTintGraphics?: Phaser.GameObjects.Graphics;
  timeTintPhase?: TimePhase;
  timeTintDisplayed?: TimeTintVisual;
  timeTintTransition: TimeTintTransition | null;
  /** 마지막으로 화면에 올린 틴트. 같으면 Graphics 를 다시 비우지 않는다. */
  timeTintPainted?: TimeTintPaint;
  mapAnimationLayer?: Phaser.GameObjects.Container;
  activeMapAnimations: Set<Phaser.GameObjects.Container>;
  /** 맵 배경 스프라이트 스택(아래→위) — 화면 고정, 하층 타일(depth 0) 아래. */
  mapBackgroundSprites?: Phaser.GameObjects.TileSprite[];
  /** 지금 붙어 있는 그림 id 들의 서명. 같은 서명이면 다시 붙이지 않는다. */
  mapBackgroundAppliedSignature?: string;
  /** 로드를 걸어 둔 서명 — 같은 요청을 두 번 큐에 넣지 않기 위한 표식. */
  mapBackgroundPendingSignature?: string;
  /** 로드 경쟁 무효화 토큰 — 맵이나 그림이 바뀌면 증가한다. */
  mapBackgroundToken?: number;
  /** 맵에 들어온 순간의 카메라 스크롤 — 배경 깊이(카메라 따라가기)의 기준점. `playSceneMapBackground`. */
  mapBackgroundCameraAnchor?: { x: number; y: number };
  /** 배경 흐름 배율 전환 상태(이벤트 명령 「먼 배경 변경」 의 흐름 %). `playSceneMapBackground`. */
  mapBackgroundFlow?: {
    key: string;
    from: number;
    target: number;
    current: number;
    elapsedMs: number;
    durationMs: number;
  };
  /** 체공 그림자 풀. 키는 `PLAYER_SHADOW_KEY` 또는 이벤트 id — 스프라이트 풀과 1:1. */
  characterShadows?: Map<string, import("@/player/characterShadow").ShadowImage>;
  /** 체공 스쿼시의 기준 배율 풀. 그림자 풀과 같은 키·같은 수명이다. */
  characterHopScales?: Map<string, import("@/player/characterHop").HopScale>;
  /** 주인공의 진행 중인 체공. null 이면 접지 상태다. */
  playerHop: PlayerHopState | null;
  /** 미끄러지는 바닥(tileset.slideTiles) 위에서 다음에 저절로 갈 방향. null·생략이면 미끄러지지 않는다. */
  playerSlide?: { readonly dx: number; readonly dy: number; readonly kind: "arrow" | "ice"; readonly mapId: string; readonly x: number; readonly y: number } | null;
  /** 직전 걸음이 미끄러짐이었는지(화살표 미끄러짐은 일반 바닥에서도 이어진다). */
  playerSlideKind?: "arrow" | "ice" | null;
  /** 재생성·카메라 스냅 계수기. QA 훅 `__oprnPerf` 가 읽는다. */
  perfCounters?: RuntimePerfCounters;
  getMapId(): MapId;
  loadMap(mapId: MapId, options?: { readonly preserveErasedEvents?: boolean; readonly applyDefaultLighting?: boolean; readonly applyMapBgm?: boolean }): void;
  renderTiles(): void;
  syncRuntimeState(): void;
  refreshRuntimeSurfaces(): void;
  /** 이벤트 계층만 갱신한다(타일 재생성 없음). NPC·시간표 변경에 쓴다. */
  refreshRuntimeEntities(): void;
  centerCamera(): void;
  setInputEnabled(enabled: boolean): void;
  activeRuntimeEvents(triggerKind: Trigger["kind"]): RuntimeEventView[];
  runEvent(eventId: string): Promise<void>;
  applyChangeTileStep(step: {
    kind: "changeTile";
    mapId: MapId;
    layer: import("@/project/types").ChangeTileLayer;
    x: number;
    y: number;
    tile: number;
  }): void;
  transferTo(request: TransferRequest): Promise<void>;
  flashScreen(step: { red: number; green: number; blue: number; durationMs: number; wait?: boolean }): Promise<void>;
  shakeScreen(step: { intensity: number; durationMs: number; direction?: import("@/project/eventCommands/cinematicStaging").ShakeDirection; wait?: boolean }): Promise<void>;
  panScreen(step: {
    direction: "down" | "left" | "right" | "up";
    distanceTiles: number;
    durationMs: number;
    wait: boolean;
    returnToPlayer: boolean;
    lock: boolean;
  }): Promise<void>;
  playBattle(step: {
    kind: "battleProcessing";
    troopId: string;
    canEscape: boolean;
    canLose: boolean;
    battleFlow?: "gauge" | "strict";
    // 전투를 기동한 맵 이벤트 id(트룹 배틀 이벤트 selfSwitch 소유 이벤트). 인카운터/스폰은 없음.
    ownerEventId?: string;
    // 조우표 levelMin/levelMax 로 굴린 야생 레벨(랜덤 인카운터만).
    enemyLevel?: number;
  }, isCurrent?: () => boolean): Promise<"victory" | "defeat" | "escape" | null>;
  showBattleScene(troopId: string): void;
  showRuntimeOverlay(testId: string, text: string): void;
  clearRuntimeOverlay(testId: string): void;
  registerAutonomousMover(eventId: string, moves: MoveCommand[], repeat: boolean): void;
  registerPageMoveRoutes(): void;
  updateParallelEvents(deltaMs: number): void;
  updateAutonomousNPCs(deltaMs: number): void;
  updateTimers(deltaMs: number): void;
  updateFieldSpawns(deltaMs: number): void;
  actionCombatState?: import("@/player/actionCombatTypes").ActionCombatSceneState | null;
  updateActionCombat?(deltaMs: number): void;
  sleepUntilMorning(onFailurePresented?: () => void): Promise<boolean>;
  hasCheckpoint(): boolean;
  restoreCheckpoint(): void;
  showGameOverScreen(message?: string, gameOverId?: string): void;
  showEndingScreen(title: string, message: string, presentation?: import("@/project/cinematicSettings").EndingPresentation, endingId?: string, continueTo?: import("@/project/types").EndingContinueTo, epiloguePlayed?: boolean): void;
  recoverFromDefeat(settings?: import("@/project/cinematicSettings").GameOverSettings): boolean;
  returnToTitle(): void;
}

export function assertNever(value: never): never {
  void value;
  throw new Error("Unhandled PlayScene variant");
}
