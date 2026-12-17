import { resolveAssetResourceUrl } from "@/assets/generatedAssetResourceResolver";
import { warmTransparentColorKeyBackground } from "@/assets/transparentColorKeyBackground";

const PRELOADED_PARTY_FACE_IMAGES = new Map<string, HTMLImageElement>();

function preloadPartyFaceImage(faceUrl: string): void {
  if (typeof Image === "undefined" || PRELOADED_PARTY_FACE_IMAGES.has(faceUrl)) return;
  const img = new Image();
  img.decoding = "async";
  img.src = faceUrl;
  PRELOADED_PARTY_FACE_IMAGES.set(faceUrl, img);
  void img.decode?.().catch(() => undefined);
}
import { LOCALE_CHANGED_EVENT } from "@/i18n";
import { RUNTIME_LOCALE_CHANGED_EVENT } from "@/player/runtimeUiStrings";
import { syncSessionWithDeviceRecords } from "@/player/deviceRecords";
import { cancelSceneMovieOverlays } from "@/player/playSceneMovies";
import { safeLocalStorage } from "@/player/saveSlots";
import { updatePixelFx } from "@/player/playScenePixelFx";
import { syncPlayerOcclusionGhost } from "@/player/playerOcclusionGhost";
import { setCharacterBaseOrigin } from "./characterOrigin";
import { restoreRuntimeTimers } from "@/player/playSceneTimers";
import { syncTerrainVision } from "./terrainVision";
import { syncTerrainWater } from "./terrainWater";
import { prepareFieldAbility, prepareMonsterFieldAbility } from "@/player/fieldAbility";
import { installPointerMove } from "@/player/playScenePointerMove";
import { createDefeatRecovery } from "@/player/defeatRecovery";
import { mapTileSize } from "@/project/tileGeometry";
import { syncPlayerCharacterScale } from "@/player/playerCharacterScale";
import { syncVehicleSprites } from "@/player/playSceneVehicles";
import { ACTION_STAMINA_MAX } from "@/player/actionCombatTypes";
import { SunlightLayer } from "@/player/sunlightLayer";
import { reliefRowDepth } from "@/player/playSceneRelief";
import type Phaser from "phaser";
import { clearAllSceneEmotes, syncSceneEmotes } from "@/player/playSceneEmotes";
import { getLoadedPhaser } from "@/app/phaserRuntime";
import {
  loadBundledAssets,
  recoverFailedBundledChipsets,
  registerBundledFrames,
} from "@/assets/bundled";
import { isFieldCommandEnabled } from "@/project/fieldCommandCombat";
import type { BattleResult } from "@/battle/runtime";
import { store } from "@/project/store";
import { resolvePlayerBody } from "@/project/playerFootprint";
import { readLifePlacementLiveContext } from "@/player/lifePlacementScene";
import { resolvePlayResolution } from "@/project/playResolution";
import { startSession, type PlaySession } from "@/project/session";
import { Input } from "@/player/input";
import type { StepResult } from "@/player/interpreter";
import { RuntimeDomOverlay } from "@/player/runtimeDom";
import { AUDIO_HANDOFF_REGISTRY_KEY, resumeAudioState, stopAllAudio } from "@/player/audio";
import { startMapBgm, startMapBgs } from "@/player/mapBgm";
import { ensureTilesetTexture } from "@/editor/tilesetImage";
import type { GameMap, MapId, MoveCommand, Project, TilesetDef, Trigger } from "@/project/types";
import type { RuntimeEventPositions, RuntimeEventView } from "@/project/runtimeEventState"
import {
  type AutonomousMover,
  type ParallelProcess,
  type PlaySceneContext,
  type PlayerRouteState,
  type TransferRequest,
  type RuntimeTimer,
} from "@/player/playSceneTypes";
import {
  resolvePlayerSpriteResource,
  type PlayerSpriteResource,
} from "@/player/playerSpriteResources";
import {
  loadMap as loadSceneMap,
  renderTiles as renderSceneTiles,
  activeRuntimeEvents as activeSceneEvents,
  syncRuntimeState as syncSceneRuntimeState,
  refreshRuntimeSurfaces as refreshSceneRuntimeSurfaces,
  refreshRuntimeEntities as refreshSceneRuntimeEntities,
  fireAutoTriggers as fireSceneAutoTriggers,
  invalidateTileLayer,
  syncRuntimeTileWindow,
  releaseRuntimeTileWindow,
} from "@/player/playSceneMapRuntime";
import {
  applyChangeTileStep as applySceneChangeTileStep,
  flashCamera,
  invalidateSceneTransfers,
  shakeCamera,
  transferTo as transferSceneTo,
} from "@/player/playSceneMapCommands";
import { foregroundOwner } from "@/player/foregroundControl";
import { armDialogueConfirmRelease } from "@/player/confirmMashGuard";
import { findRuntimeEventInScene, resetEncounterCounter, updatePlayScene } from "@/player/playSceneMovement";
import { prefetchBattleAssetsForMap } from "@/player/battleAssetPrefetch";
import { recordDungeonEntrance } from "@/project/encounterGuard";
import { createWorldAtlasController } from './worldAtlasOverlay';
import { visitAtlasMap } from '@/project/worldAtlas';
import { characterSpriteY, footprintSpriteX, MAP_LOWER_LAYER_DEPTH, MAP_UPPER_LAYER_DEPTH, placeCharacterSprite } from "@/player/characterDepth";
import { runEvent as runSceneEvent } from "@/player/playSceneInterpreter";
import { installReliefSpriteLift, spriteReliefLiftPx } from "@/player/playSceneRelief";
import {
  registerAutonomousMover as registerSceneAutonomousMover,
  updateParallelEvents as updateSceneParallelEvents,
  updateTimers as updateSceneTimers,
} from "@/player/playSceneSchedulers";
import { registerPageMoveRoutes as registerScenePageMoveRoutes } from "@/player/playScenePageMoveRoutes";
import { updateAutonomousNPCs as updateSceneAutonomousNpcs } from "@/player/playSceneAutonomous";
import {
  showRuntimeOverlay as showSceneRuntimeOverlay,
  clearRuntimeOverlay as clearSceneRuntimeOverlay,
  clearRecoveredMonsterPartyError,
  showGameOverScreen as showSceneGameOverScreen,
  showEndingScreen as showSceneEndingScreen,
  returnToTitle as returnSceneToTitle,
} from "@/player/playSceneOverlays";
import type { RuntimeSafetyStop } from "@/player/runtimeSafetyStop";
import { installPlaySceneTestHooks } from "@/player/playSceneTestHooks";
import { applyStoredCameraState, centerRuntimeCamera, panRuntimeCamera } from "@/player/playSceneCamera";
import { runtimeMapViewZoom, runtimePixelDensity } from "@/player/runtimeViewScale";
import { syncMapSkirt } from "@/player/playSceneMapSkirt";
import { hasSessionCheckpoint, restoreSessionCheckpoint, setSessionCheckpoint, getSessionCheckpoint } from "@/player/checkpoints";
import { syncFollowerSceneVisibility, syncFollowerSprites } from "@/player/playSceneFollowers";
import { startChaseSpawnGrace, startEscapeGrace } from "@/player/chaseSpawnGrace";
import { syncPartyFollowers } from "@/project/followers";
import { seedLocationOccupancyForScene } from "@/player/playSceneLocationTransitions";
import { installLightingLayer, resetLightingTransition, syncLightingLayer, updateLighting } from "@/player/playSceneLighting";
import type { LightingAmbientTransition } from "@/project/lightingRules";
import { syncMapBackgroundLayers, updateMapBackground } from "@/player/playSceneMapBackground";
import { updateMode7 } from "@/player/playSceneMode7";
import { updateScreenDistortion } from "@/player/playSceneScreenDistortion";
import { updatePostFx } from "@/player/playScenePostFx";
import { updateForegroundAndRimLight } from "@/player/playSceneForeground";
import { updateWaterFx } from "@/player/playSceneWaterFx";
import { updateFieldStaging } from "@/player/playSceneFieldStaging";
import { installWeatherLayer, syncWeatherLayer, updateWeather } from "@/player/playSceneWeather";
import { installCloudShadowLayer, syncCloudShadowLayer, updateCloudShadows } from "@/player/playSceneCloudShadows";
import { syncTransitForMap, updateTransit } from "@/player/playSceneTransit";
import type { WeatherParams, WeatherTransition } from "@/player/weather/weatherModel";
import type { FieldSpawnRuntimeState } from "@/player/fieldSpawns";
import { updateFieldSpawnsForScene } from "@/player/playSceneFieldSpawns";
import { initializeActionCombatForScene, updateActionCombatForScene } from "@/player/playSceneActionCombat";
import { applyAdvanceTimeStep, applySetTimeStep, installTimeTintLayer, isGameTimePausedForRuntime, sleepUntilMorningScene, updateGameTime, updateTimeTint } from "@/player/playSceneTime";
import { tickNpcSchedules, updateNpcSchedules } from "@/player/npcSchedules";
import { syncTileCulling } from "@/player/playSceneTileCulling";
import { runtimeCameraTileView } from './runtimeTileWindow';
import {
  createPlaySceneZoneFeedback,
  destroyPlaySceneZoneFeedback,
  syncPlaySceneZoneFeedback,
  objectiveBoxRect,
  type PlaySceneZoneFeedback,
} from "@/player/playSceneZoneFeedback";
import { mountHandSlotChip, type HandSlotChip } from "@/player/handSlotChip";
import { dialogueHost, dialogueUi } from "@/player/playSceneDom";
import {
  createMinimap,
  destroyMinimap,
  minimapToggleKeyHandler,
  syncMinimapPosition,
  syncMinimapVisibility,
  type MinimapRuntimeState,
} from "@/player/minimap";
import { recordPlayBootDiagnostic } from "@/player/playBootDiagnostics";
import { diagnosticToken } from "@/util/diagnosticObserver";
import { createRuntimePerfCounters, type RuntimePerfCounters } from "@/player/runtimePerfCounters";
import { qaGodModeForScene, qaSpeedForScene } from "@/player/qaRuntimeControls";
import { syncPlaySceneQaOverlay } from "@/player/playSceneQaOverlay";
import { recoverAll } from "@/project/sessionActorCommands";
import { onRegistryValue } from "@/player/registryReady";
import { syncDialogueCameraLift } from "@/player/dialogueCameraLift";
import { initScenePlugins, rebindScenePlugins, updateScenePlugins } from "@/player/plugins/playScenePlugins";
import type { EventOpacityOverrides } from "@/player/eventOpacityOverrides";

const PhaserRuntime = getLoadedPhaser();
const MAX_FAILED_ASSETS = 20;

export type FailedPlayAsset = {
  readonly key: string;
  readonly url: string;
};

export class PlayScene extends PhaserRuntime.Scene implements PlaySceneContext {
  private sunlightLayer: SunlightLayer | null = null;
  declare tileLayer: Phaser.GameObjects.Container;
  declare upperTileLayer: Phaser.GameObjects.Container;
  declare player: Phaser.GameObjects.Sprite;
  declare playerSprite: PlayerSpriteResource;
  declare input_: Input;
  declare session: PlaySession;
  battleAbortController?: AbortController;
  declare map: GameMap;
  inputEnabled = true;
  running = false;
  eventPositions: RuntimeEventPositions = {};
  eventSprites: Map<string, Phaser.GameObjects.Sprite> = new Map();
  eventGraphicPatternOverrides: Map<string, number> = new Map();
  eventOpacityOverrides: EventOpacityOverrides = new Map();
  followerSprites: Map<string, Phaser.GameObjects.Sprite> = new Map();
  declare runtimeDom: RuntimeDomOverlay;
  parallelProcesses: Map<string, ParallelProcess> = new Map();
  autoStartedKeys: Set<string> = new Set();
  autorunRepeats: Map<string, { step: number; count: number }> = new Map();
  safetyStops: RuntimeSafetyStop[] = [];
  pageMoveRouteKeys: Set<string> = new Set();
  pageMoveRouteEventIds: Set<string> = new Set();
  commandMoveRouteEventIds: Set<string> = new Set();
  missingResources: Set<string> = new Set();
  tileX = 0;
  tileY = 0;
  movingFrom = { x: 0, y: 0 };
  movingTo = { x: 0, y: 0 };
  moving = false;
  moveProgress = 0;
  moveElapsedFrames = 0;
  moveDurationMs = 160;
  logicTickAccumulatorMs = 0;
  dashing = false;
  facing: "down" | "left" | "right" | "up" = "down";
  walkFrame = 0;
  walkTimer = 0;
  lastActionTargetKey = "";
  playerRoute: PlayerRouteState | null = null;
  playerHop: import("@/player/playSceneTypes").PlayerHopState | null = null;
  characterShadows: Map<string, import("@/player/characterShadow").ShadowImage> = new Map();
  autonomousNPCs: Map<string, AutonomousMover> = new Map();
  runtimeTimers: Map<string, RuntimeTimer> = new Map();
  fieldSpawnState: FieldSpawnRuntimeState | null = null;
  actionCombatState: import("@/player/actionCombatTypes").ActionCombatSceneState | null = null;
  private zoneFeedback: PlaySceneZoneFeedback | null = null;
  private minimap: MinimapRuntimeState | null = null;
  /** 미니맵 생성 세대. 앞선 비동기 생성이 늦게 끝나면 그 결과를 버린다(겹친 미니맵이 남지 않게). */
  private minimapGeneration = 0;
  private minimapRetryTimer: ReturnType<typeof setTimeout> | null = null;
  private handSlotChip: HandSlotChip | null = null;
  private handSlotHost: HTMLElement | null = null;
  private minimapUserHidden = false;
  /** 대화 중 인물 보이기(system.dialogueKeepActorsVisible) 가 카메라 추적 오프셋을 걸어 두었는가. */
  private dialogueCameraLifted = false;
  private worldAtlasController: ReturnType<typeof createWorldAtlasController> | null = null;
  lightingOverlayImage?: Phaser.GameObjects.Image;
  lightingMaskTexture?: Phaser.Textures.CanvasTexture;
  lightingMaskSignature = "";
  lightingOverlayBlend?: "NORMAL" | "MULTIPLY";
  lightingClockMs = 0;
  lightingFixedAccumulatorMs = 0;
  lightingTransition: LightingAmbientTransition | null = null;
  lightingTransitionWaiters: Array<() => void> = [];
  weatherClockMs = 0;
  weatherFixedAccumulatorMs = 0;
  cloudShadowSprites?: Phaser.GameObjects.TileSprite[];
  cloudShadowClockMs = 0;
  weatherDisplayed: WeatherParams = { kind: "none", intensity: 0 };
  weatherTargetSignature = "none:0";
  weatherTransition: WeatherTransition | null = null;
  timeFixedAccumulatorMs = 0;
  timeMinuteAccumulator = 0;
  timeSleepInProgress = false;
  timeTintGraphics?: Phaser.GameObjects.Graphics;
  timeTintPhase?: import("@/project/gameTime").TimePhase;
  timeTintDisplayed?: import("@/player/playSceneTypes").TimeTintVisual;
  timeTintTransition: import("@/player/playSceneTypes").TimeTintTransition | null = null;
  mapAnimationLayer?: Phaser.GameObjects.Container;
  activeMapAnimations: Set<Phaser.GameObjects.Container> = new Set();
  perfCounters: RuntimePerfCounters = createRuntimePerfCounters();
  private readonly failedAssetLoads: FailedPlayAsset[] = [];

  get failedAssets(): readonly FailedPlayAsset[] {
    return this.failedAssetLoads;
  }

  constructor() {
    super({ key: "PlayScene" });
  }

  preload(): void {
    const diagnosticOwner = diagnosticToken();
    const reportProgress = (ratio: number): void => {
      const handler: unknown = this.game.registry.get("onPlayLoadProgress");
      if (typeof handler === "function") {
        (handler as (ratio: number) => void)(ratio);
      }
    };
    this.load.on("progress", reportProgress);
    const onPreloadError = (file: Phaser.Loader.File): void => {
      const failure = { key: file.key, url: typeof file.url === "string" ? file.url : file.src };
      if (this.failedAssetLoads.length >= MAX_FAILED_ASSETS) this.failedAssetLoads.shift();
      this.failedAssetLoads.push(failure);
      this.installFailedAssetPlaceholder(failure.key);
      recordPlayBootDiagnostic({
        stage: "assets",
        ok: false,
        detail: `에셋 로드 실패: ${failure.key} (${failure.url})`,
      }, undefined, diagnosticOwner);
    };
    this.load.on("loaderror", onPreloadError);
    this.load.once("complete", () => {
      this.load.off("loaderror", onPreloadError);
    });
    reportProgress(0);
    loadBundledAssets(this, store.getCurrent());
  }

  private installFailedAssetPlaceholder(key: string): void {
    if (this.textures.exists(key)) return;
    const canvas = document.createElement("canvas");
    canvas.width = canvas.height = 16;
    const context = canvas.getContext("2d");
    if (!context) return;
    context.fillStyle = "#ff00ff";
    context.fillRect(0, 0, 16, 16);
    context.fillStyle = "#111111";
    context.fillRect(0, 0, 8, 8);
    context.fillRect(8, 8, 8, 8);
    this.textures.addCanvas(key, canvas);
  }

  private recoverFailedPreloadChipsets(project: Project): void {
    if (this.failedAssetLoads.length === 0) return;
    recoverFailedBundledChipsets(
      this,
      project,
      this.failedAssetLoads.map((entry) => entry.key),
      (recoveredKeys) => {
        if (!this.sys.isActive()) return;
        for (let i = this.failedAssetLoads.length - 1; i >= 0; i -= 1) {
          if (recoveredKeys.has(this.failedAssetLoads[i]!.key)) {
            this.failedAssetLoads.splice(i, 1);
          }
        }
        // 같은 맵·타일셋 서명이라도 교체된 텍스처로 타일 객체를 다시 짓도록 서명 캐시를 무효화한다.
        invalidateTileLayer(this);
        this.renderTiles();
      },
    );
  }

  create(): void {
    this.initialPresentationActivated = false;
    const reportStage = (stage: "map" | "ready"): void => {
      const handler: unknown = this.game.registry.get("onPlayLoadStage");
      if (typeof handler === "function") {
        (handler as (stage: "map" | "ready") => void)(stage);
      }
    };
    reportStage("map");
    const project = store.getCurrent();
    const qaInstrumentation = this.game.registry.get("qaInstrumentation") === true;
    const playResolution = resolvePlayResolution(project.system);
    for (const failure of this.failedAssetLoads) this.installFailedAssetPlaceholder(failure.key);
    registerBundledFrames(this, project);
    this.cameras.main.setBackgroundColor("#000");
    this.tileLayer = this.add.container(0, 0);
    this.tileLayer.setDepth(MAP_LOWER_LAYER_DEPTH);
    this.upperTileLayer = this.add.container(0, 0);
    this.upperTileLayer.setDepth(MAP_UPPER_LAYER_DEPTH);
    this.input_ = new Input(this);
    // 명작 공백 #32: system.pointerMovement 가 켜진 게임만 반응한다(핸들러 안에서 확인).
    installPointerMove(this as unknown as Parameters<typeof installPointerMove>[0]);
    this.runtimeDom = new RuntimeDomOverlay(() => {
      const host: unknown = this.game.registry.get("dialogueHost");
      return host instanceof HTMLElement ? host : undefined;
    }, { qaInstrumentation, playResolution });
    this.session = this.initialSession(project);
    // 타이틀 불러오기·이어하기는 새 장면을 연다. 인게임 applySession 과 같이
    // 저장 때 흐르던 카운트다운을 여기서 되살리지 않으면 남은 초만 남고 시계는 멈춘다.
    restoreRuntimeTimers(this);
    startChaseSpawnGrace(this);
    this.zoneFeedback = createPlaySceneZoneFeedback(this.session);
    // dialogueHost 는 player.ts 가 게임 생성 후 registry 에 넣으므로 여기선 아직 없을 수 있다.
    // zoneFeedback 과 동일하게 update 에서 host 를 다시 해석해 붙인다.
    this.syncHandSlotChip();
    this.playerSprite = resolvePlayerSpriteResource(project, this.session);
    // ESC 메뉴·상점을 처음 열 때도 워커 스프라이트와 얼굴 초상화가 0ms 즉시 표시되도록 파티 이미지를 미리 워밍한다.
    for (const actorId of this.session.partyActorIds) {
      const sp = resolvePlayerSpriteResource(project, { ...this.session, vehicle: undefined, partyActorIds: [actorId] });
      const spriteUrl = resolveAssetResourceUrl(sp.resourceId, { project });
      if (spriteUrl) warmTransparentColorKeyBackground(spriteUrl);
      const actor = project.database.actors.find((entry) => entry.id === actorId);
      const faceUrl = actor?.faceResourceId ? resolveAssetResourceUrl(actor.faceResourceId, { project }) : undefined;
      if (faceUrl) preloadPartyFaceImage(faceUrl);
    }
    this.loadMap(this.session.currentMapId, { preserveErasedEvents: true, applyDefaultLighting: false, applyMapBgm: false });
    this.recoverFailedPreloadChipsets(project);
    this.tileX = this.session.x;
    this.tileY = this.session.y;
    // 저장(또는 QA 체크포인트)에 남은 방향으로 선다. 없으면 기본 아래.
    if (this.session.playerFacing) this.facing = this.session.playerFacing;
    // 구역 드나듦의 기준선을 심는다. 시작 지점이 어떤 구역 안이라도 «새 게입에 들어왔다»
    // 로 치지 않는다 — 부톨 직후에 트리거가 튰지면 그것은 auto 트리거의 일이지 드나듦이 아니다.
    // 세이브가 이미 기록을 갖고 있으면 같은 값을 다시 쓰는 생개 동작이다.
    seedLocationOccupancyForScene(this);
    this.player = this.add.sprite(
      // 주인공도 **몸 중앙**에 놓는다 — 1x1 이면 타일 중앙과 같은 값이다(항등).
      footprintSpriteX(this.tileX, resolvePlayerBody(project, this.session).footprint, mapTileSize(this.map)),
      characterSpriteY(this.tileY, mapTileSize(this.map)),
      this.playerSprite.texture,
      this.playerSprite.idleFrameFor("down")
    );
    setCharacterBaseOrigin(this.player, this.playerSprite.origin);
    placeCharacterSprite(this.player, "same");
    syncPlayerCharacterScale(this);
    installReliefSpriteLift(this);
    installWeatherLayer(this);
    installCloudShadowLayer(this);
    installTimeTintLayer(this);
    installLightingLayer(this);
    this.cameras.main.startFollow(this.player, true, 0.2, 0.2);
    // 파티 동료(system.companions.fromParty) — 새 게임·불러오기 모두 세션 파티에서 다시 맞춘다.
    syncPartyFollowers(project, this.session);
    syncFollowerSprites(this);
    this.centerCamera();
    if (this.sys?.isActive()) void this.syncMinimap();
    else this.events.once("create", () => void this.syncMinimap());
    this.worldAtlasController = createWorldAtlasController(this);
    const destroyAtlas = (): void => { this.worldAtlasController?.destroy(); this.worldAtlasController = null; };
    this.events.once('shutdown', destroyAtlas);
    this.events.once('destroy', destroyAtlas);
    // M toggles the minimap. The document listener is outside Phaser's keyboard plugin.
    const toggleMinimap = (): void => {
      if (!this.minimap) return;
      this.minimapUserHidden = !this.minimapUserHidden;
      const host = this.game.registry.get("dialogueHost") as HTMLElement | undefined;
      syncMinimapVisibility(this.minimap, host ?? null, this.minimapUserHidden);
    };
    const onDocKey = minimapToggleKeyHandler({
      presentationPending: () => this.game.registry.get("initialPresentationPending") === true,
      host: () => this.game.registry.get("dialogueHost") as HTMLElement | undefined,
      toggle: toggleMinimap,
    });
    document.addEventListener("keydown", onDocKey);
    const detachMinimapKey = (): void => {
      document.removeEventListener("keydown", onDocKey);
    };
    this.events.once("shutdown", detachMinimapKey);
    this.events.once("destroy", detachMinimapKey);
    this.input_.setEnabled(this.game.registry.get('initialPresentationPending') !== true);
    if (this.game.registry.get('initialPresentationPending') !== true) this.activateInitialPresentation();
    // 자동화(E2E)용 입력 주입 훅. headless Chromium에서는 window keydown이
    // Phaser keyboard 매니저에 도달하지 않아 실제 키보드 입력이 잡히지 않는다.
    // 테스트는 이 훅으로 Input에 action 엣지/방향을 직접 주입한다.
    // 실제 브라우저에서는 keydown 리스너가 정상 동작하므로 쓰이지 않는다.
    // Debug/mutation globals are QA instrumentation. A normal export boot installs none of
    // them; the runtime QA harness opts in through the boot config capability.
    if (qaInstrumentation) {
      installPlaySceneTestHooks(this, this.input_, () => this.session, () => this.syncRuntimeState());
    }
    // 씬 종료(모드 전환/타이틀 복귀/게임 파괴) 시 모든 오디오 정지.
    this.events.once("shutdown", () => clearAllSceneEmotes(this));
    this.events.once("destroy", () => clearAllSceneEmotes(this));
    // 모드 전환이 이미 소유권을 가져갔으면(타이틀 복귀가 새 BGM 을 켠 뒤 이 씬의 실제
    // 파괴가 도착한 경우) 멈추지 않는다 — 공유 엔진이라 새 트랙까지 지운다.
    const stopAllAudioOnTeardown = (): void => {
      if (this.registry?.get(AUDIO_HANDOFF_REGISTRY_KEY) === true) return;
      stopAllAudio();
    };
    this.events.once("shutdown", stopAllAudioOnTeardown);
    this.events.once("destroy", stopAllAudioOnTeardown);
    const destroyZoneFeedback = (): void => {
      if (!this.zoneFeedback) return;
      destroyPlaySceneZoneFeedback(this.zoneFeedback);
      this.zoneFeedback = null;
    };
    const destroyHandSlotChip = (): void => {
      this.handSlotChip?.destroy();
      this.handSlotChip = null;
      this.handSlotHost = null;
    };
    this.events.once("shutdown", destroyHandSlotChip);
    this.events.once("destroy", destroyHandSlotChip);
    const destroyMinimapLocal = (): void => {
      this.minimapGeneration += 1;
      if (this.minimapRetryTimer !== null) {
        clearTimeout(this.minimapRetryTimer);
        this.minimapRetryTimer = null;
      }
      if (!this.minimap) return;
      destroyMinimap(this.minimap);
      this.minimap = null;
    };
    this.events.once("shutdown", destroyMinimapLocal);
    this.events.once("destroy", destroyMinimapLocal);
    this.events.once("shutdown", () => invalidateSceneTransfers(this));
    this.events.once("destroy", () => invalidateSceneTransfers(this));
    this.events.once("shutdown", destroyZoneFeedback);
    this.events.once("destroy", destroyZoneFeedback);
    // 컬링의 직전 짝 기억은 모듈 스코프의 **강한** 참조다(WeakMap 인 본체와 다르다).
    // 풀지 않으면 내려간 씬과 타일 GameObject 1만~2.1만개가 그대로 남는다.
    this.sunlightLayer = new SunlightLayer(this, { depthOf: (row, size) => reliefRowDepth(row, size, -.275) });
    const releaseCulling = (): void => releaseRuntimeTileWindow(this);
    this.events.once("shutdown", releaseCulling);
    this.events.once("destroy", releaseCulling);
    if (typeof window !== "undefined" && typeof window.addEventListener === "function") {
      const onLocaleChanged = (): void => {
        if (this.map) this.renderTiles();
      };
      window.addEventListener(LOCALE_CHANGED_EVENT, onLocaleChanged);
      window.addEventListener(RUNTIME_LOCALE_CHANGED_EVENT, onLocaleChanged);
      const detachLocale = (): void => {
        window.removeEventListener(LOCALE_CHANGED_EVENT, onLocaleChanged);
        window.removeEventListener(RUNTIME_LOCALE_CHANGED_EVENT, onLocaleChanged);
      };
      this.events.once("shutdown", detachLocale);
      this.events.once("destroy", detachLocale);
    }
    initScenePlugins(this, Boolean(this.game.registry.get("initialSession")));
    // player.ts 로딩 오버레이가 create 완료를 기다릴 수 있게 신호.
    reportStage("ready");
    const onReady: unknown = this.game.registry.get("onPlaySceneReady");
    if (typeof onReady === "function") {
      (onReady as () => void)();
    }
    this.game.events.emit("playscene-ready");
  }

  update(_time: number, deltaMs: number): void {
    if (this.game.registry.get('initialPresentationPending') === true) {
      // Behind the opening cover nothing advances, but the visible tile window must already be built:
      // otherwise the cover fades onto sprites over a black ground that fills in a few frames later (pop-in).
      const pendingView = runtimeCameraTileView(this.cameras.main);
      syncRuntimeTileWindow(this, pendingView);
      syncTileCulling(this, pendingView, mapTileSize(this.map));
      return;
    }
    this.worldAtlasController?.update();
    if (this.worldAtlasController?.isOpen) {
      this.input_.resetEdges();
      this.input_.clearDirectionTaps();
      return;
    }
    this.sunlightLayer?.sync(this.map, store.getCurrent().tilesets[this.map.tilesetId]);
    this.perfCounters.frames += 1;
    // 에디터 테스트 실행 QA 배속(1×/2×/4×). 일반 출하 빌드에서는 qaSpeedForScene 이 항상 1.
    const speed = qaSpeedForScene(this);
    const scaledDeltaMs = speed === 1 ? deltaMs : Math.min(deltaMs * speed, 160);
    if (qaGodModeForScene(this)) {
      const vitals = this.session.actorVitals;
      for (const actorId of this.session.partyActorIds) {
        const v = vitals[actorId];
        if (v && (v.hp < v.maxHp || v.mp < v.maxMp)) {
          recoverAll(this.session, undefined);
          break;
        }
      }
    }
    updatePlayScene(this, scaledDeltaMs);
    // FF6 식 동료 표시(companions.display "scenesOnly") — 이야기 장면이 열리고 닫힐 때 동료를 세우고 숨긴다.
    syncFollowerSceneVisibility(this);
    syncTerrainWater(this, this.map);
    syncTerrainVision(this, this.map, this.tileX, this.tileY, store.getCurrent().tilesets[this.map.tilesetId]);
    updateGameTime(this, scaledDeltaMs);
    tickNpcSchedules(this, isGameTimePausedForRuntime(this), scaledDeltaMs);
    updateWeather(this, scaledDeltaMs);
    updateCloudShadows(this, scaledDeltaMs);
    updateTransit(this, scaledDeltaMs);
    updateTimeTint(this, scaledDeltaMs);
    updateLighting(this, scaledDeltaMs);
    updateMapBackground(this, scaledDeltaMs);
    updateScreenDistortion(this);
    updateWaterFx(this);
    updatePostFx(this);
    updateMode7(this, scaledDeltaMs);
    updateFieldStaging(this);
    updateForegroundAndRimLight(this);
    updatePixelFx(this, scaledDeltaMs);
    updateScenePlugins(this, scaledDeltaMs);
    this.dialogueCameraLifted = syncDialogueCameraLift(
      this,
      this.game.registry.get("dialogueHost") as HTMLElement | undefined,
      store.getCurrent().system.dialogueKeepActorsVisible === true,
      this.dialogueCameraLifted,
    );
    const tileView = runtimeCameraTileView(this.cameras.main);
    syncRuntimeTileWindow(this, tileView);
    syncTileCulling(this, tileView, mapTileSize(this.map));
    syncPlaySceneQaOverlay(this, tileView);
    // 이벤트 마커는 화면 좌표로 놓여야 한다 — 카메라를 반영하지 않으면 무대의 스크롤 영역이
    // 맵 크기만큼 부풀고, 마커 클릭이 무대를 스크롤시켜 재생 화면이 검게 된다(runtimeDom 주석).
    this.runtimeDom.syncCameraOffset(this.cameras.main.scrollX, this.cameras.main.scrollY);
    syncSceneEmotes(this);
    // ★ 기물 뒤에 몸이 가려지면 반투명 실루엣(playerOcclusionGhost.ts) — 게임 정책 + 점진적 페이드.
    syncPlayerOcclusionGhost(this, scaledDeltaMs);
    if (this.zoneFeedback) syncPlaySceneZoneFeedback(this, this.zoneFeedback, scaledDeltaMs);
    this.syncHandSlotChip();
    if (this.minimap) {
      syncMinimapPosition(this.minimap, this.tileX, this.tileY, this.map);
      const host = this.game.registry.get("dialogueHost") as HTMLElement | undefined;
      syncMinimapVisibility(this.minimap, host ?? null, this.minimapUserHidden);
    }
  }

  private initialPresentationActivated = false;
  /** Exactly once: the player hands over the prepared map after the opening cover fades. */
  activateInitialPresentation(): void {
    if (this.initialPresentationActivated) return;
    this.initialPresentationActivated = true;
    this.game.registry.set('initialPresentationPending', false);
    this.input_.releaseAllKeys();
    this.input_.resetEdges();
    this.input_.setEnabled(true);
    updateNpcSchedules(this, false);
    const project = store.getCurrent();
    resumeAudioState(this.session.audio, project);
    if (!this.session.audio.bgm) startMapBgm(project, this.session, this.session.currentMapId);
    // 시작 맵의 환경음(BGS) — 첫 loadMap 은 applyMapBgm:false 라 startMapBgs 를 건너뛴다. 세이브에 환경음이 없을 때만(이어하기는 저장된 것을 유지).
    if (!this.session.audio.bgs) startMapBgs(project, this.session, this.session.currentMapId);
    const eventId = this.initialEventTestId();
    if (eventId) void this.runInitialEventTestWhenReady(eventId);
    else void this.fireAutoTriggersWhenReady();
  }

  private syncHandSlotChip(): void {
    const host = dialogueHost(this) ?? null;
    if (host !== this.handSlotHost) {
      this.handSlotChip?.destroy();
      this.handSlotHost = host;
      this.handSlotChip = mountHandSlotChip(host);
    }
    this.handSlotChip?.update(store.getCurrent(), this.session, {
      stamina: this.actionCombatState?.config.staminaEnabled ? this.actionCombatState.stamina : undefined,
      staminaMax: ACTION_STAMINA_MAX,
      // 칩은 DOM(논리 px)에 놓인다. Phaser 는 화면 중심 기준으로 확대하므로 scroll 이 아니라
      // worldView 원점에서 재고, 캔버스 px 를 픽셀 밀도로 나눠 논리 px 로 되돌린다.
      playerX: this.player ? (this.player.x - this.cameras.main.worldView.x) * this.cameras.main.zoom / runtimePixelDensity(this) : undefined,
      playerY: this.player ? (this.player.y - spriteReliefLiftPx(this.map, this.player) - this.cameras.main.worldView.y) * this.cameras.main.zoom / runtimePixelDensity(this) : undefined,
      fixed: this.objectiveFixedRects(),
    });
  }

  /** 목표 창 자리(있을 때만) — 같은 값이면 같은 배열을 돌려준다(프레임마다 배열을 새로 만들지 않는다). */
  private objectiveFixedCache: { key: string; rects: readonly { x: number; y: number; width: number; height: number }[] } = { key: "", rects: [] };
  private objectiveFixedRects(): readonly { x: number; y: number; width: number; height: number }[] {
    const rect = objectiveBoxRect(this.zoneFeedback);
    const key = rect ? `${rect.x},${rect.y},${rect.width},${rect.height}` : "";
    if (key !== this.objectiveFixedCache.key) this.objectiveFixedCache = { key, rects: rect ? [rect] : [] };
    return this.objectiveFixedCache.rects;
  }

  getMapId(): MapId {
    return this.session.currentMapId;
  }

  loadMap(mapId: MapId, options?: { readonly preserveErasedEvents?: boolean; readonly applyDefaultLighting?: boolean; readonly applyMapBgm?: boolean }): void {
    armDialogueConfirmRelease();
    clearAllSceneEmotes(this);
    // 던전에 들어가는 순간 바깥에서 서 있던 칸을 적는다(탈출 로프의 목적지). loadSceneMap 이 this.map 을 갈아치기 전에 읽는다.
    const departure = this.map ? { map: this.map, at: { x: this.tileX, y: this.tileY } } : undefined;
    loadSceneMap(this, mapId, options);
    // 세이브 복원·체크포인트 복귀(applyMapBgm:false)는 «들어온 것» 이 아니므로 저장된 입구를 그대로 둔다.
    if (options?.applyMapBgm !== false && departure) recordDungeonEntrance(this.session, departure.map, this.map, departure.at);
    visitAtlasMap(store.getCurrent(), this.session, mapId);
    syncVehicleSprites(this);
    syncMapBackgroundLayers(this);
    initializeActionCombatForScene(this);
    resetEncounterCounter();
    // 맵마다 설정이 다르다 — 새 맵의 구름을 즉시 다시 계산하지 않으면 이전 맵의 그림자가 남는다.
    syncCloudShadowLayer(this);
    syncTransitForMap(this);
    void this.syncMinimap();
    if (this.map) prefetchBattleAssetsForMap(store.getCurrent(), this.map);
  }

  renderTiles(): void {
    renderSceneTiles(this);
  }

  resolveTilesetTexture(tileset: TilesetDef): string {
    return ensureTilesetTexture(this, tileset);
  }

  activeRuntimeEvents(triggerKind: Trigger["kind"]): RuntimeEventView[] {
    return activeSceneEvents(this, triggerKind);
  }

  syncRuntimeState(): void {
    syncSceneRuntimeState(this);
  }

  refreshRuntimeSurfaces(): void {
    const project = store.getCurrent();
    clearRecoveredMonsterPartyError(this);
    const nextPlayerSprite = resolvePlayerSpriteResource(project, this.session);
    if (!this.playerSprite || this.playerSprite.resourceId !== nextPlayerSprite.resourceId || this.playerSprite.characterIndex !== nextPlayerSprite.characterIndex
      || this.playerSprite.origin?.x !== nextPlayerSprite.origin?.x || this.playerSprite.origin?.y !== nextPlayerSprite.origin?.y) {
      this.playerSprite = nextPlayerSprite;
      this.player.setTexture(this.playerSprite.texture);
      this.player.setFrame(this.playerSprite.idleFrameFor(this.facing));
      setCharacterBaseOrigin(this.player, this.playerSprite.origin);
      placeCharacterSprite(this.player, "same");
    }
    refreshSceneRuntimeSurfaces(this);
    syncPlayerCharacterScale(this);
    syncPartyFollowers(project, this.session);
    syncFollowerSprites(this);
    syncVehicleSprites(this);
    applyStoredCameraState(this);
    syncWeatherLayer(this);
    installTimeTintLayer(this);
    syncLightingLayer(this);
  }

  refreshRuntimeEntities(): void {
    // 이벤트 스프라이트를 다시 만드는 쪽(refreshSceneRuntimeEntities)이 카메라 재바인딩까지
    // 책임진다 — playSceneMapRuntime §rebindEventFollowCamera.
    refreshSceneRuntimeEntities(this);
    syncFollowerSprites(this);
  }

  centerCamera(): void {
    centerRuntimeCamera(this.cameras.main, this.map, this.player, runtimeMapViewZoom(this));
    applyStoredCameraState(this);
    syncMapSkirt(this);
    syncWeatherLayer(this);
    installTimeTintLayer(this);
    syncLightingLayer(this);
  }

  /** 반응형(adaptive) 뷰포트 크기가 바뀔 때 캔버스·카메라·경계·시야 컬링을 실시간 동기화한다. */
  resizeViewport(logicalWidth: number, logicalHeight: number): void {
    if (!Number.isFinite(logicalWidth) || !Number.isFinite(logicalHeight) || logicalWidth <= 0 || logicalHeight <= 0) return;
    const density = runtimePixelDensity(this);
    const canvasW = Math.max(1, Math.round(logicalWidth * density));
    const canvasH = Math.max(1, Math.round(logicalHeight * density));
    if (this.scale && (this.scale.width !== canvasW || this.scale.height !== canvasH)) {
      this.scale.resize(canvasW, canvasH);
    }
    const camera = this.cameras?.main;
    if (camera) {
      camera.setViewport(0, 0, canvasW, canvasH);
    }
    if (!this.map) return;
    applyStoredCameraState(this);
    if (camera && this.player && !this.session.camera) {
      camera.centerOn(this.player.x, this.player.y);
    }
    syncMapSkirt(this);
    syncMapBackgroundLayers(this);
    syncWeatherLayer(this);
    syncCloudShadowLayer(this);
    installTimeTintLayer(this);
    syncLightingLayer(this);
    if (camera) {
      const tileView = runtimeCameraTileView(camera);
      syncRuntimeTileWindow(this, tileView);
      syncTileCulling(this, tileView, mapTileSize(this.map));
    }
    this.runtimeDom?.signalResize();
  }

  setInputEnabled(enabled: boolean): void {
    this.inputEnabled = enabled;
    this.input_.setEnabled(enabled);
    this.syncRuntimeState();
  }

  runEvent(eventId: string): Promise<void> {
    return runSceneEvent(this, eventId);
  }

  applyChangeTileStep(step: Extract<StepResult, { kind: "changeTile" }>): void {
    applySceneChangeTileStep(this, step);
  }

  showBattleScene(troopId: string): void {
    this.showRuntimeOverlay("battle-scene", troopId || "battle");
  }

  playBattle(step: Extract<StepResult, { kind: "battleProcessing" }>, isCurrent?: () => boolean): Promise<BattleResult | null> {
    this.battleAbortController?.abort();
    const controller = new AbortController();
    this.battleAbortController = controller;
    const abort = (): void => controller.abort();
    this.events.once("shutdown", abort);
    this.events.once("destroy", abort);
    const session = this.session;
    const startedAt = performance.now();
    const currentProject = store.getCurrent();
    const useFieldCommand =
      isFieldCommandEnabled(currentProject, this.map)
      && currentProject.system.battleParty !== "monsters"
      && currentProject.system.monsterBattleParty !== true;
    const isBattleCurrent = (): boolean =>
      !controller.signal.aborted && this.session === session && isCurrent?.() !== false;
    const runner = useFieldCommand
      ? import("@/player/playSceneFieldCommand").then(({ playFieldCommandBattle }) => {
          if (!isBattleCurrent()) return null;
          return playFieldCommandBattle(this, step, isBattleCurrent);
        })
      : import("@/player/playSceneBattle").then(({ playBattle }) => {
          if (!isBattleCurrent()) return null;
          return playBattle(this, step, startedAt, isBattleCurrent);
        });
    return runner.then((result) => {
      // 도망쳤다 — 곁에 있던 다른 추격자가 곧바로 새 전투를 열지 못하게 도주 유예를 건다(@/player/chaseSpawnGrace).
      // 접촉 전투·풀숲 조우·필드 스폰 전투가 모두 이 길로 끝난다.
      if (result === "escape" && this.session === session) startEscapeGrace(session, { mapId: this.map.id, x: this.tileX, y: this.tileY });
      return result;
    }).finally(() => {
      this.events.off("shutdown", abort);
      this.events.off("destroy", abort);
      if (this.battleAbortController === controller) this.battleAbortController = undefined;
    });
  }

  async sleepUntilMorning(onFailurePresented?: () => void): Promise<boolean> {
    return sleepUntilMorningScene(this, async (commands) => {
      const { runCommands } = await import("@/player/playSceneInterpreter");
      await runCommands(this, commands, undefined, { allowNested: true });
    }, onFailurePresented);
  }

  applyAdvanceTimeStep(step: Extract<StepResult, { kind: "advanceTime" }>): Promise<void> {
    return applyAdvanceTimeStep(this, step);
  }

  applySetTimeStep(step: Extract<StepResult, { kind: "setTime" }>): void {
    applySetTimeStep(this, step);
  }

  showRuntimeOverlay(testId: string, text: string): void {
    showSceneRuntimeOverlay(this, testId, text);
  }

  clearRuntimeOverlay(testId: string): void {
    clearSceneRuntimeOverlay(this, testId);
  }

  registerAutonomousMover(eventId: string, moves: MoveCommand[], repeat: boolean): void {
    registerSceneAutonomousMover(this, eventId, moves, repeat);
  }

  registerPageMoveRoutes(): void {
    registerScenePageMoveRoutes(this);
  }

  updateParallelEvents(deltaMs: number): void {
    updateSceneParallelEvents(this, deltaMs);
  }

  updateAutonomousNPCs(deltaMs: number): void {
    updateSceneAutonomousNpcs(this, deltaMs);
  }

  updateTimers(deltaMs: number): void {
    updateSceneTimers(this, deltaMs);
  }

  updateFieldSpawns(deltaMs: number): void {
    updateFieldSpawnsForScene(this, deltaMs);
  }

  updateActionCombat(deltaMs: number): void {
    updateActionCombatForScene(this, deltaMs);
  }

  transferTo(request: TransferRequest): Promise<void> {
    return transferSceneTo(this, request);
  }

  flashScreen(step: Extract<StepResult, { kind: "flashScreen" }>): Promise<void> {
    return flashCamera(this, step);
  }

  shakeScreen(step: Extract<StepResult, { kind: "shakeScreen" }>): Promise<void> {
    return shakeCamera(this, step);
  }

  panScreen(step: Extract<StepResult, { kind: "scrollMap" }>): Promise<void> {
    return panRuntimeCamera(this, step);
  }

  getSession(): PlaySession {
    return this.session;
  }

  /** 명작 공백 #5 — 메뉴에서 필드 능력을 쓴다. 성공하면 메뉴를 닫은 뒤 공통 이벤트가 돈다. */
  useFieldAbility(actorId: string, skillId: string): { ok: boolean; message: string } {
    const project = store.getCurrent();
    const skill = project.database.skills.find((record) => record.id === skillId);
    if (!skill) return { ok: false, message: "스킬을 찾을 수 없습니다" };
    if (this.running) return { ok: false, message: "지금은 쓸 수 없습니다" };
    const delta = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] }[this.facing];
    const front = findRuntimeEventInScene(this as unknown as Parameters<typeof findRuntimeEventInScene>[0], this.tileX + delta[0]!, this.tileY + delta[1]!, "action");
    // 몬스터 파티원(인스턴스 id)이 쓰면 MP 없이 파티 해석기로 아는지만 본다 — 배우 id 와 겹치지 않는다.
    const frontCell = { facing: this.facing, eventId: front?.event.id };
    const result = this.session.monsterInstances?.[actorId]
      ? prepareMonsterFieldAbility(project, this.session, actorId, skill, frontCell)
      : prepareFieldAbility(project, this.session, actorId, skill, frontCell);
    if (result.kind === "unusable") return { ok: false, message: result.message };
    const commonEvent = (project.commonEvents ?? []).find((event) => event.id === result.commonEventId);
    void import("@/player/playSceneInterpreter").then(({ runCommands }) => runCommands(this, commonEvent?.commands ?? [], front?.event.id));
    return { ok: true, message: `${skill.name}!` };
  }

  readLivePlacementContext() {
    return readLifePlacementLiveContext(store.getCurrent(), this);
  }

  applySession(session: PlaySession): void {
    invalidateSceneTransfers(this);
    cancelSceneMovieOverlays(this);
    this.battleAbortController?.abort();
    foregroundOwner(this)?.release(false);
    dialogueUi(this)?.close();
    this.playerRoute = null;
    this.playerHop = null;
    resetLightingTransition(this);
    this.cameras?.main?.fadeEffect?.reset?.();
    this.cameras?.main?.flashEffect?.reset?.();
    this.cameras?.main?.shakeEffect?.reset?.();
    this.weatherTransition = null;
    this.weatherTargetSignature = "";
    this.timeTintTransition = null;
    this.timeSleepInProgress = false;
    this.session = structuredClone(session);
    // 불러오기·체크포인트·패배 복구는 주인공을 새로 세운다 — 추격자가 곧바로 잡지 않게 은총 시간을 다시 준다(J61).
    startChaseSpawnGrace(this);
    // 엔딩·CG 해금은 세이브가 아니라 이 기기 기록이다 — 불러오기·체크포인트·패배 복구로 세션을 갈아 끼워도 목록이 0 으로 돌아가지 않게 다시 비춘다.
    const storage = safeLocalStorage();
    if (storage) syncSessionWithDeviceRecords(storage, store.getCurrent(), this.session);
    this.clearRuntimeOverlay("runtime-error");
    // Loading replaces the old event run; its pending menu must not own the new session.
    this.running = false;
    this.setInputEnabled(true);
    // 불러오기를 확정한 키 입력이 필드 조사로 새지 않게(정면 이벤트 재조사) — 다음 프레임에 쌓인 엣지를 버린다.
    this.input_.dropPendingEdgesOnNextUpdate();
    const project = store.getCurrent();
    this.playerSprite = resolvePlayerSpriteResource(project, this.session);
    // ESC 메뉴·상점을 처음 열 때도 워커 스프라이트와 얼굴 초상화가 0ms 즉시 표시되도록 파티 이미지를 미리 워밍한다.
    for (const actorId of this.session.partyActorIds) {
      const sp = resolvePlayerSpriteResource(project, { ...this.session, vehicle: undefined, partyActorIds: [actorId] });
      const spriteUrl = resolveAssetResourceUrl(sp.resourceId, { project });
      if (spriteUrl) warmTransparentColorKeyBackground(spriteUrl);
      const actor = project.database.actors.find((entry) => entry.id === actorId);
      const faceUrl = actor?.faceResourceId ? resolveAssetResourceUrl(actor.faceResourceId, { project }) : undefined;
      if (faceUrl) preloadPartyFaceImage(faceUrl);
    }
    this.loadMap(this.session.currentMapId, { preserveErasedEvents: true, applyDefaultLighting: false, applyMapBgm: false });
    this.recoverFailedPreloadChipsets(project);
    void this.syncMinimap();
    this.tileX = this.session.x;
    this.tileY = this.session.y;
    if (this.session.playerFacing) this.facing = this.session.playerFacing;
    rebindScenePlugins(this);
    // 불러오기는 «그 자리에 서 있는 상태» 를 부활하는 것이다 — 안에서 잡았으면
    // 새로 들어온 것이 아니므로 기준선만 심고 트리거를 돌리지 않는다.
    seedLocationOccupancyForScene(this);
    this.player.setTexture(this.playerSprite.texture);
    this.player.setFrame(this.playerSprite.idleFrameFor(this.facing));
    this.player.setPosition(
      footprintSpriteX(this.tileX, resolvePlayerBody(project, this.session).footprint, mapTileSize(this.map)),
      characterSpriteY(this.tileY, mapTileSize(this.map))
    );
    setCharacterBaseOrigin(this.player, this.playerSprite.origin);
    placeCharacterSprite(this.player, "same");
    for (const animation of this.activeMapAnimations) animation.destroy(true);
    this.activeMapAnimations.clear();
    // 불러온 세션의 카운트다운을 되살린다 — 비우기만 하면 저장 때 흐르던 타이머가 멈춘 채 남았다.
    restoreRuntimeTimers(this);
    this.moving = false;
    this.centerCamera();
    // 인게임 로드: 이전 오디오 정지 후 저장된 BGM/BGS 재개.
    stopAllAudio();
    resumeAudioState(this.session.audio, project);
    if (!this.session.audio.bgm) startMapBgm(project, this.session, this.session.currentMapId);
    if (!this.session.audio.bgs) startMapBgs(project, this.session, this.session.currentMapId);
    this.refreshRuntimeSurfaces();
    syncFollowerSprites(this);
  }

  /**
   * F5 고속 재시작(Hot Reset): WebGL 컨텍스트·텍스처·프레임을 버리지 않고
   * 새 세션과 초기 맵·자동 실행 트리거만 즉시 재장전한다.
   */
  hotRestart(session: PlaySession): void {
    this.applySession(session);
    void this.fireAutoTriggersWhenReady();
  }

  hasCheckpoint(): boolean {
    return hasSessionCheckpoint(this.session);
  }

  restoreCheckpoint(): void {
    const snapshot = getSessionCheckpoint(this.session);
    const restored = restoreSessionCheckpoint(store.getCurrent(), this.session);
    if (!restored || !snapshot) return;
    this.applySession(restored);
    setSessionCheckpoint(this.session, snapshot);
  }

  recoverFromDefeat(settings?: import("@/project/cinematicSettings").GameOverSettings): boolean {
    const recovered = createDefeatRecovery(store.getCurrent(), this.session, settings);
    if (!recovered) return false;
    const checkpoint = getSessionCheckpoint(this.session);
    this.applySession(recovered);
    if (checkpoint) setSessionCheckpoint(this.session, checkpoint);
    return true;
  }

  showGameOverScreen(message?: string, gameOverId?: string): void {
    showSceneGameOverScreen(this, message, gameOverId);
  }

  showEndingScreen(title: string, message: string, presentation?: import("@/project/cinematicSettings").EndingPresentation, endingId?: string, continueTo?: import("@/project/types").EndingContinueTo, epiloguePlayed?: boolean): void {
    showSceneEndingScreen(this, title, message, presentation, endingId, continueTo, epiloguePlayed);
  }

  returnToTitle(): void {
    returnSceneToTitle(this);
  }

  private async fireAutoTriggers(): Promise<void> {
    await fireSceneAutoTriggers(this);
  }

  // dialogue UI가 registry에 설정될 때까지 기다린 뒤 auto 트리거를 발화.
  // player.ts가 게임 생성 후 비동기로 dialogue를 registry에 넣기 때문에,
  // create 시점에는 아직 없을 수 있다. 준비되면 fireAutoTriggers를 호출한다.
  private async fireAutoTriggersWhenReady(): Promise<void> {
    this.whenDialogueReady(() => {
      const fire = (): void => { void this.fireAutoTriggers(); };
      // During create(), sys.isActive() is still false. A synchronous battle
      // rejection would otherwise be mistaken for a cancelled scene.
      if (this.sys.isActive()) fire();
      else this.events.once("create", fire);
    });
  }

  /**
   * dialogue 는 게임 생성 뒤 처음 넣는 registry 키다 — DataManager 는 그때 `changedata` 가 아니라
   * `setdata` 를 낸다. changedata 하나만 기다리던 옛 코드는 create() 가 registry 쓰기보다 앞서면
   * 자동 실행 이벤트가 영원히 발화하지 않았다. 씬이 내려가면 대기도 푼다.
   */
  private whenDialogueReady(callback: () => void): void {
    const detach = onRegistryValue(this.game.registry, "dialogue", () => callback());
    this.events.once("shutdown", detach);
    this.events.once("destroy", detach);
  }

  private async syncMinimap(): Promise<void> {
    if (this.sys?.isActive() === false) return;
    const host = this.game.registry.get("dialogueHost") as HTMLElement | undefined;
    if (!host) {
      // dialogueHost may not exist yet at create() — retry once until shutdown/destroy clears the timer.
      if (this.minimapRetryTimer !== null) return;
      this.minimapRetryTimer = setTimeout(() => {
        this.minimapRetryTimer = null;
        void this.syncMinimap();
      }, 300);
      return;
    }
    if (this.minimapRetryTimer !== null) {
      clearTimeout(this.minimapRetryTimer);
      this.minimapRetryTimer = null;
    }
    if (this.minimap) {
      destroyMinimap(this.minimap);
      this.minimap = null;
    }
    const generation = ++this.minimapGeneration;
    const map = this.map;
    if (!map?.minimap?.enabled) return;
    try {
      const created = await createMinimap(host, map, this.session);
      // 기다리는 사이 다른 syncMinimap(맵 이동·시작 중복 호출)이나 씬 종료가 있었으면 이 결과는 낡았다.
      if (generation !== this.minimapGeneration) {
        destroyMinimap(created);
        return;
      }
      this.minimap = created;
      if (this.minimap) syncMinimapVisibility(this.minimap, host, this.minimapUserHidden);
    } catch {
      // minimap is best-effort — never break play scene
    }
  }

  private async runInitialEventTestWhenReady(eventId: string): Promise<void> {
    this.whenDialogueReady(() => void this.runEvent(eventId));
  }

  private initialSession(project: ReturnType<typeof store.getCurrent>): PlaySession {
    const value: unknown = this.game.registry.get("initialSession");
    return isPlaySession(value) ? structuredClone(value) : startSession(project);
  }

  private initialEventTestId(): string {
    const value: unknown = this.game.registry.get("initialEventTestId");
    return typeof value === "string" ? value : "";
  }
}

function isPlaySession(value: unknown): value is PlaySession {
  if (typeof value !== "object" || value === null) return false;
  return (
    "switches" in value &&
    "variables" in value &&
    "timers" in value &&
    "currentMapId" in value &&
    "x" in value &&
    "y" in value &&
    "mapOverrides" in value &&
    "flags" in value &&
    "audio" in value &&
    "pictures" in value
  );
}
