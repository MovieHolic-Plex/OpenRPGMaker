import { playCinematicSequence } from "@/player/cinematicSequence";
import { LifeReconciliationError } from "@/project/lifeRecovery";
import { openEventMenu } from "@/player/playerEventMenus";
import type Phaser from "phaser";
import { startPlayGame, destroyGame } from "@/app/mode";
import { store } from "@/project/store";
import { warnIfPlayBootIssues } from "@/project/playBootValidation";
import { preflightProjectForPlay } from "@/project/playPreflight";
import {
  clearStaleModuleReloadMark,
  consumeStaleModuleReload,
  markStaleModuleReloaded,
} from "@/app/moduleLoadRecovery";
import {
  describeBootFailure,
  installBootProject,
  repairSummaries,
  safeModeProject,
  type PlayBootFailureContext,
} from "@/player/playBootRecovery";
import { isEngineModuleLoadFailure } from "@/util/dynamicImport";
import { startSession, type PlaySession } from "@/project/session";
import { applyClearCarry, newGamePlusMenuLabel } from "@/project/newGamePlus";
import { difficultiesOf, initialDifficultyId, setSessionDifficulty } from "@/project/difficulty";
import { applyTitleVariant } from "@/project/titleVariants";
import { renderDifficultyPanel } from "@/player/playerDifficultyPanel";
import { readClearRecord, recordEndingClear } from "@/player/clearRecord";
import { syncSessionWithDeviceRecords } from "@/player/deviceRecords";
import { applyStatePreset, testHerePreset } from "@/testing/debugSession";
import { el, clearChildren } from "@/util/dom";
import { clearRememberedChipsetImages } from "@/assets/chipsetTextureBands";
import {
  applySaveSnapshot,
  readAutosave,
  latestResumableSave,
  readLatestSave,
  readSaveSlot,
  safeLocalStorage,
  snapshotLoadBlocker,
  setSavePublication,
  type LatestSave,
  type SaveSlotIndex,
} from "@/player/saveSlots";
import { resetAutosaveDebounce } from "@/player/autosave";
import { createDialogueUI } from "@/player/dialogue";
import { installConfirmPressTracker } from "@/player/confirmMashGuard";
import { destroyBattleSceneOnHost } from "@/player/battleDom";
import { markPlayRender } from "@/app/perfMetrics";
import { recordQaBootMetric, registerQaHotResetHandler } from "@/player/qaRuntimeControls";
import type { PlayScene } from "@/player/PlayScene";
import { isPlayScene } from "@/player/playerGuards";
import { createPlaySurface, type PlaySurface } from "@/player/playSurface";
import type { PlaySurfaceScaleMode } from "@/player/playSurfaceScale";
import { resolvePlaySurfaceScaleMode, resolvePortraitLayout } from "@/project/playSurfaceScaleMode";
import type { Project } from "@/project/types";
import { createTouchPad, isTouchDevice, type TouchPadHandle } from "@/player/touchPad";
import { installTapConfirm } from "@/player/touchTap";
import { installTouchListTap } from "@/player/touchListTap";
import { currentTouchControls } from "@/player/touchControlSettings";
import { renderPlayerLoadPanel, loadPanelControlsHint } from "@/player/playerLoadPanel";
import { createPlayerStatusMenuController } from "@/player/playerStatusMenuController";
import { currentStatusMenu } from "@/player/playerStatusMenuControllerDom";
import { closeStatusMenu } from "@/player/playerStatusMenuMotion";
import { statusMenuAdjustControls, statusMenuControls } from "@/player/playerStatusMenu";
import { getPlayerPreferences } from "@/player/playerPreferences";
import { installInputDeviceTracker, subscribeInputDevice } from "@/player/inputGlyphs";
import { menuSkinFor } from "@/player/menuSkins/registry";
import { defaultDialogueSystem, resolveDialogueSystem } from "@/project/dialogueSystem";
import { runtimeUiLocale } from "@/player/runtimeUiStrings";
import { applyProjectCustomCss, getProjectCustomThemeCss, removeProjectCustomCss } from "@/project/customCss";
import { focusPlayCanvas } from "@/player/focusGuard";
import {
  moveTitleSelection,
  type RuntimeMenuKey,
} from "@/player/runtimeKeyboardMenu";
import {
  directionForKey,
  handSlotCycleDelta,
  handSlotDigit,
  isCancelKey,
  isConfirmKey,
  isInputCapturingSurfaceActive,
  isMenuKey,
  isRuntimeMenuKey as isRuntimeMenuKeyBinding,
  runtimeKeyFromEvent,
} from "@/player/keyBindings";
import { cycleHandSlot, selectHandSlot } from "@/player/handSlot";
import { attachCursorMenu } from "@/player/runtimeCursorMenu";
import { emitRuntimeJuice, type RuntimeJuiceEvent } from "@/player/runtimeJuice";
import {
  clampTitleMenuIndex,
  focusSelectedTitleOption,
  listTitleMenuOptions,
  playTitleTransition,
  renderTitleScreen,
  updateTitleSelection,
  type TitleMenuOptionId,
} from "@/player/titleScreen";
import { openLicenseDialog } from "@/player/titleLicenseNotice";
import { defaultTitleScreenSettings } from "@/project/defaults/defaultDatabase";
import { AUDIO_HANDOFF_REGISTRY_KEY, getAudioEngine, playAudioCommand, stopAudioCommand, stopAllAudio } from "@/player/audio";
import { installPlayPointerBlocker, installRightClickCancel } from "@/player/playInputBlocker";
import { isCutsceneInputLocked } from "@/player/cutsceneControl";
import {
  mountPlayLoadingOverlay,
  type PlayLoadingOverlay,
} from "@/player/playLoadingOverlay";
import { warmBundledPlayAssets } from "@/assets/bundledAssetWarmup";
import { holdBackgroundPreload, scenePreloadEnabled } from "@/player/scenePreload";
import { openingStageFlag } from "@/project/openingStage";
import { createCinematicAssets } from './cinematicAssets';
import { warmPlayGameRuntime } from './createPlayGame';
import { createRuntimeAudioWarmup } from './runtimeAudioWarmup';
import { resolveMapBgm } from './mapBgm';
import { resolveAssetResourceUrl } from '@/assets/generatedAssetResourceResolver';
import {
  recordPlayBootDiagnostic,
  type PlayBootDiagnosticSink,
} from "@/player/playBootDiagnostics";
import { hostExitReturnUrl, mountHostFullscreenToggle, type HostBridge } from "@/player/hostBridge";
import { resolvePlayResolution } from "@/project/playResolution";
import { diagnosticToken } from "@/util/diagnosticObserver";
import { eventMenuLocked } from "@/player/eventMenuLock";

let teardownShell: (() => void) | null = null;

/**
 * 호스트(에디터 테스트 플레이 창)가 현재 런을 조작하는 손잡이.
 * 모듈 전역 상태를 늘리지 않기 위해 renderPlayer 옵션 콜백으로만 넘긴다.
 */
export type PlayerRunControls = {
  /** 진행 상태 없는 새 런을 즉시 시작한다(타이틀을 거치지 않는다). */
  readonly restartRun: () => void;
  /** 현재 런을 정리하고 타이틀 화면으로 돌아간다. */
  readonly returnToTitle: () => void;
};

export type RenderPlayerOptions = {
  /** Community listing scope derived by the exported boot entry, not project metadata. */
  readonly saveIsolationScope?: string;
  /** Explicit export-QA capability. Normal exported players must leave this false. */
  readonly qaInstrumentation?: boolean;
  readonly onExit?: () => void;
  /** Fires only after the current run has reached a ready PlayScene. */
  readonly onPlayBootSuccess?: () => void;
  /**
   * 한 번만: 플레이어가 첫 화면(타이틀·오프닝 첫 장·준비된 맵·복구 패널)을 실제로 그렸다.
   * 웹 부팅(exportEntry)은 이때까지 «불러오는 중» 화면을 덮어 둔다 — 그 사이 검은 «• • •»·두 번째 로딩 카드가 비치지 않게.
   */
  readonly onFirstScreen?: () => void;
  readonly trackGlobalGame?: boolean;
  readonly initialSession?: PlaySession;
  readonly initialEventTestId?: string;
  readonly diagnosticSink?: PlayBootDiagnosticSink;
  // "여기서 테스트": 지정 맵/좌표에서 바로 플레이 시작(타이틀 건너뜀).
  readonly startOverride?: { readonly mapId: string; readonly x: number; readonly y: number };
  // 커뮤니티 호스팅 셸이 주입한 기능(전체화면 토글 등). 에디터 테스트플레이에서는 없다 → 아무것도 렌더되지 않음.
  readonly hostBridge?: HostBridge;
  // 플레이 서피스 배율 정책 덮어쓰기. 생략하면 프로젝트가 정한다(resolvePlaySurfaceScaleMode —
  // 해상도를 저장한 프로젝트는 정수 배율+여백, 옛 320×240 은 창에 맞춤, 몬스터 수집은 정수 고정).
  readonly surfaceScaleMode?: PlaySurfaceScaleMode;
  // 마우스·터치 입력을 연다(D15). 기본은 키보드 전용이다 — RM2003 계열 게임은 호버·클릭을 일부러 막는다.
  // 켜면 메뉴·전투 명령·대사 상자의 클릭이 키보드와 같은 핸들러를 타고, 오른쪽 클릭은 취소(Esc)가 되며,
  // 터치 기기(coarse 포인터)에서는 가상 패드가 붙는다. 몬스터 수집 게임(에메랄드 프로필)이 쓴다.
  readonly pointerInput?: boolean;
  /** 터치 기기에서 가상 패드·탭 UI 를 연다(모든 게임 공통). 에메랄드 스킨(monsterStyle)은 pointerInput 만 켠다. */
  readonly touchInput?: boolean;
  // 타이틀을 건너뛰고 새 런을 바로 시작한다. 편집 → 테스트 왕복마다 Enter 를 눌러
  // 타이틀을 통과하던 비용을 없앤다(startOverride / initialSession 가 있으면 이미 그 경로다).
  readonly autoStartRun?: boolean;
  // 오프닝 시네마틱을 재생할지. 런이 시작될 때마다 다시 묻기 때문에 호스트(테스트 플레이 창)가
  // 창을 다시 열지 않고도 체크박스를 반영할 수 있다. 없으면 기존대로 항상 재생한다.
  readonly shouldPlayOpening?: () => boolean;
  // 호스트가 다시 시작 / 타이틀부터를 구동할 수 있도록 런 조작 손잡이를 넘긴다.
  readonly onRunControlsReady?: (controls: PlayerRunControls) => void;
  // 안전 모드로 부팅한다(자율 이동·자동/병렬 이벤트 억제). 복구 패널의 «안전 모드로 시작» 과
  // 같은 경로이며, 호스트가 처음부터 안전 모드로 열 때 쓴다.
  readonly safeMode?: boolean;
  // 예비검사가 자동으로 고친 항목. 호스트(편집기 창)가 토스트로 드러낸다 — 부팅은 막지 않는다.
  readonly onBootRepairs?: (repairs: readonly string[]) => void;
};

/** 한 번의 부팅 요청. 복구 «다시 시도» 는 이 요청을 새 세대로 그대로 다시 돌린다. */
type PlayBootRequest = {
  // 이미 만들어진 세션(저장 불러오기 / 선택-이벤트 테스트). 없으면 예비검사 뒤에 새로 만든다.
  readonly session?: PlaySession;
  readonly spawn?: { readonly mapId: string; readonly x: number; readonly y: number };
  readonly eventTestId?: string;
  readonly safeMode?: boolean;
  /** 클리어 기록의 이월 필드를 입힌 새 세션(강하게 다시 하기). */
  readonly newGamePlus?: boolean;
  /** 새 게임 난이도 선택 창에서 고른 난이도. 생략 = system.defaultDifficultyId(또는 첫 줄). */
  readonly difficultyId?: string;
};

/** 브라우저가 화면을 n 번 새로 그릴 때까지 기다린다(덮개 뒤에서 건 첫 연출이 캔버스에 실린 뒤 걷는다). */
const nextPaints = (n: number): Promise<void> => new Promise((resolve) => {
  const step = (left: number): void => { if (left <= 0) resolve(); else requestAnimationFrame(() => step(left - 1)); };
  step(n);
});

const MENU_CLOSE_JUICE_MS = 250;
const TITLE_CONFIRM_JUICE_MS = 180;

export function renderPlayer(main: HTMLElement, options: RenderPlayerOptions = {}): void {
  installConfirmPressTracker();
  // 저장된 사용자 키 바인딩·환경설정을 부팅 즉시 keyBindings 정본에 동기화한다.
  getPlayerPreferences();
  teardownShell?.();
  setSavePublication(store.getCurrent().meta.publication, options.saveIsolationScope);
  clearChildren(main);
  const audioEngine = getAudioEngine({ qaInstrumentation: options.qaInstrumentation === true });

  let attractTimer: ReturnType<typeof setTimeout> | undefined;
  let detachAttractInput: (() => void) | undefined;
  let openingController: AbortController | null = null;
  let openingMusicPlayback: ReturnType<typeof playCinematicSequence> | undefined;
  let openingRun = 0;
  let releaseOpeningPreload: (() => void) | null = null;
  let playSceneBooted = false;
  let bootedWithOpeningStage = false;
  const cinematicAssets = createCinematicAssets();
  const audioWarmup = createRuntimeAudioWarmup();
  let titleConfirmTimer: ReturnType<typeof setTimeout> | undefined;
  let game: Phaser.Game | null = null;
  let startRun = 0;
  let titleMenuIndex = 0;
  let titleConfirming = false;
  let loadDetach: (() => void) | null = null;
  let cleanupPlaySurface: (() => void) | null = null;
  let touchPad: TouchPadHandle | null = null;
  let playStage: HTMLElement | null = null;
  let activeSurface: PlaySurface | null = null;
  let firstScreenShown = false;
  const firstScreen = (): void => {
    if (firstScreenShown) return;
    firstScreenShown = true;
    try { options.onFirstScreen?.(); } catch (error) { console.error("[player] onFirstScreen callback failed:", error); }
  };
  let hostFullscreenCleanup: (() => void) | null = null;
  // 예비검사로 고친(또는 안전 모드로 깎은) 프로젝트를 런타임에 올려 둔 동안의 해제 손잡이.
  let releaseBootProject: (() => void) | null = null;
  // 마지막 부팅 요청 — 복구 패널의 다시 시도 / 안전 모드가 같은 런을 재현하는 근거.
  let lastBootRequest: PlayBootRequest = { safeMode: options.safeMode === true };
  // teardownPlayer 이후에 호스트 버튼/F5 가 들어와도 새 런(타이머·리스너)을 만들지 않는다.
  let shellActive = true;
  // 터치 기기도 프로젝트 배율 방식을 따른다(2026-10-24) — 기본 정수 배율: 1배 이상이면 정수, 화면이 1배보다 작을 때만 줄인다.
  // 기기마다 다른 소수 배율은 도트를 흐리고 「폰마다 다르게 보인다」를 만들었다. 남는 자리는 레터박스다.
  const surfaceScaleFor = (project: Project): PlaySurfaceScaleMode => options.surfaceScaleMode ?? resolvePlaySurfaceScaleMode(project);
  const emeraldStyle = options.pointerInput === true;
  // 터치 기기에서는 모든 게임이 탭으로 메뉴·대사·전투를 연다. 그 밖에 기본 런타임은 마우스를 쓰지 않는다
  // (2026-08-03 감독 결정) — 단, 전투 커맨드·대상처럼 누를 수 있게 열어 둔 곳은 playInputBlocker 의
  // POINTER_MENU_ITEM_SELECTOR 를 거쳐 마우스 click 도 받는다(사장 1.37 VQA D1, 2026-11-05).
  const pointerInput = emeraldStyle || options.touchInput === true;
  // 터치 UI: 조작이 게임을 가리지 않게 자리를 떼는 배치 + 모든 화면(타이틀·메뉴·상점·전투)에 조작 패드(2026-10-24).
  const touchUi = pointerInput && isTouchDevice();
  const surfaceOptionsFor = (
    project: Project,
    onLogicalResize?: (size: Readonly<{ width: number; height: number }>) => void,
  ) => ({
    topAlignPortrait: pointerInput,
    touchUi,
    portraitLayout: resolvePortraitLayout(project),
    ...(onLogicalResize ? { onLogicalResize } : {}),
  });
  // 터치 화면의 패드는 무대 밖 뷰포트에 붙는다. 데스크톱은 기존처럼 무대 안 env 오버라이드만.
  const mountTouchPad = (surface: { readonly viewport: HTMLElement; readonly stage: HTMLElement }): void => {
    touchPad?.cleanup();
    touchPad = createTouchPad(pointerInput ? surface.viewport : surface.stage, pointerInput ? { enabled: touchUi, skin: emeraldStyle ? "gba" : "touch", settings: currentTouchControls } : undefined);
  };
  // 재시작용 시작 지점. 선택-이벤트 테스트는 호출자가 세션을 주므로 그 세션이 플레이 중
  // 이동하기 전인 마운트 시점의 스폰만 붙잡아 둔다.
  const restartSpawn: { readonly mapId: string; readonly x: number; readonly y: number } | undefined =
    options.startOverride ??
    (options.initialSession
      ? {
          mapId: options.initialSession.currentMapId,
          x: options.initialSession.x,
          y: options.initialSession.y,
        }
      : undefined);
  const layout = el("div", {
    class: "player-layout system-shell",
    dataset: { playInputOwner: pointerInput ? "play-ui" : "keyboard-only" },
  });
  if (pointerInput) { layout.dataset.pointerInput = "true"; if (emeraldStyle) layout.dataset.monsterStyle = "emerald"; }
  const cleanupPointerBlocker = installPlayPointerBlocker(layout);
  const cleanupRightClickCancel = pointerInput ? installRightClickCancel(layout) : () => {};
  // 목록 창: 첫 탭은 커서 이동, 커서가 있는 줄을 탭하면 결정.
  const cleanupListTap = touchUi ? installTouchListTap(layout) : () => {};
  const cleanupTapConfirm = touchUi ? installTapConfirm(layout, { pointerMovement: () => store.getCurrent().system.pointerMovement === true || currentTouchControls().tapToMove, haptics: () => currentTouchControls().haptics }) : () => {};
  main.append(layout);
  applyProjectCustomCss(layout, getProjectCustomThemeCss(store.getCurrent()));

  // 활성 오프닝 시네마틱·인계 덮개(opening-map-handoff)·타이틀 유지 덮개·오프닝 음악·
  // 프리로드 보류를 한 번에 취소·제거한다. stopGame()·presentRecovery()·restartRun() 모두 이 경로를 쓴다.
  const disposeActiveOpeningOverlay = (): void => {
    openingRun += 1;
    openingMusicPlayback?.teardown();
    openingMusicPlayback = undefined;
    openingController?.abort();
    openingController = null;
    releaseOpeningPreload?.();
    releaseOpeningPreload = null;
    for (const selector of [
      "[data-testid='cinematic-sequence']",
      "[data-testid='opening-map-handoff']",
      "[data-testid='title-hold-cover']",
    ]) {
      for (const node of layout.querySelectorAll(selector)) node.remove();
    }
  };

  const stopGame = (): void => {
    clearTimeout(attractTimer); attractTimer = undefined; detachAttractInput?.(); detachAttractInput = undefined;
    disposeActiveOpeningOverlay();
    playSceneBooted = false;
    bootedWithOpeningStage = false;
    clearTimeout(titleConfirmTimer);
    titleConfirmTimer = undefined;
    startRun += 1;
    loadDetach?.();
    loadDetach = null;
    touchPad?.cleanup();
    touchPad = null;
    // 전투가 끝나기 전에 플레이를 닫으면(편집으로/x) battleScene 지역변수가 도달 불가가 되어
    // 틱·keydown·ResizeObserver 가 새어나간다. host 기준으로 컨트롤러를 정리한다(결함 1c).
    if (playStage) destroyBattleSceneOnHost(playStage);
    hostFullscreenCleanup?.();
    hostFullscreenCleanup = null;
    cleanupPlaySurface?.();
    cleanupPlaySurface = null;
    playStage = null;
    activeSurface = null;
    // 고친 프로젝트 스냅숏은 런과 수명이 같다. LIFO 로 풀어야 호스트(테스트 플레이 창)가
    // 올려 둔 샌드박스 스냅숏이 되돌아온다.
    releaseBootProject?.();
    releaseBootProject = null;
    statusMenu.reset();
    if (game) {
      if (options.trackGlobalGame === false) {
        game.destroy(true);
      } else {
        destroyGame();
      }
      game = null;
    }
  };

  // 호스트 셸 컨트롤(전체화면 ⛶)을 새 플레이 서피스에 마운트. hostBridge 가 없거나
  // Fullscreen API 부재면 no-op(null) — 에디터 테스트플레이에는 아무것도 렌더되지 않는다.
  const mountHostControls = (viewport: HTMLElement): void => {
    hostFullscreenCleanup?.();
    hostFullscreenCleanup = mountHostFullscreenToggle({
      bridge: options.hostBridge,
      viewport,
      fullscreenRoot: main,
      autoOnTouch: options.touchInput === true,
    });
  };

  const activeScene = (): PlayScene | undefined => {
    if (!game) return undefined;
    const scene = game.scene.getScene("PlayScene");
    return isPlayScene(scene) ? scene : undefined;
  };

  // 새 세션 생성. 예비검사가 고친 프로젝트를 명시적으로 받고, spawn 이 있으면 시작 맵/좌표를
  // 오버라이드한다("여기서 테스트"). store 스냅숏 지원 여부와 무관하게 이 프로젝트만 쓴다.
  const newSession = (
    spawn: { readonly mapId: string; readonly x: number; readonly y: number } | undefined,
    bootProject: ReturnType<typeof store.getCurrent>,
  ): PlaySession => {
    const session = startSession(bootProject);
    if (spawn) {
      applyStatePreset(session, testHerePreset(spawn.mapId, spawn.x, spawn.y));
    }
    return session;
  };

  const startGame = (request: PlayBootRequest = {}): void => {
    if (!shellActive) return;
    stopGame();
    const opening = store.getCurrent().system.opening;
    const bypass = request.session || options.startOverride || options.initialEventTestId || request.eventTestId
      || options.shouldPlayOpening?.() === false;
    bootRun(request, !bypass && opening?.enabled && (!opening.entry || opening.entry.mode === "new-game") && (opening.scenes.length || opening.stage) ? opening : undefined);
  };

  const bootRun = (request: PlayBootRequest, opening?: NonNullable<ReturnType<typeof store.getCurrent>['system']['opening']>): void => {
    stopGame();
    // 새 플레이 런은 이전 런의 오토세이브 디바운스 기준 시각을 물려받지 않는다.
    resetAutosaveDebounce();
    lastBootRequest = request;
    const eventTestId = request.eventTestId ?? "";
    // 예비검사: 없는 시작 맵/타일셋, 빈 파티, 통행 불가 시작 좌표를 Phaser 앞에서 고친다.
    const preflight = preflightProjectForPlay(store.getCurrent(), request.spawn ?? options.startOverride);
    const bootProject = request.safeMode === true ? safeModeProject(preflight.project) : preflight.project;
    releaseBootProject = installBootProject(bootProject);
    const repairs = repairSummaries(preflight.repairs);
    if (repairs.length > 0) {
      try {
        options.onBootRepairs?.(repairs);
      } catch (repairReportError) {
        console.error("[player] onBootRepairs callback failed:", repairReportError);
      }
    }
    warnIfPlayBootIssues(store.getCurrent());
    const run = ++startRun;
    const startedAt = performance.now();
    // 타이틀 전환이 그림으로 돌아와 머문 상태(rm-title-transition-hold)면 그 타이틀을 떼어 오프닝 첫 컷이 보일 때까지 덮개로 쓴다.
    const heldTitle = opening ? layout.querySelector<HTMLElement>("[data-testid='title-screen'].rm-title-transition-hold") : null;
    heldTitle?.remove();
    clearChildren(layout);
    const currentProject = store.getCurrent();
    const surface = createPlaySurface(
      resolvePlayResolution(currentProject.system),
      surfaceScaleFor(currentProject),
      currentProject.system.displayFilter,
      surfaceOptionsFor(currentProject, (next) => {
        activeScene()?.resizeViewport(next.width, next.height);
        statusMenu.relayout();
      }),
    );
    playStage = surface.stage;
    activeSurface = surface;
    layout.append(surface.viewport);
    mountHostControls(surface.viewport);
    // 엔진/에셋 기동 동안 검은 화면만 보이지 않도록 단계 표시.
    const loading = mountPlayLoadingOverlay(layout, "engine");
    // Normal opening boots have no visible loading card. Recovery can reveal this same overlay.
    if (opening) { loading.root.hidden = true; loading.root.style.display = 'none'; }
    surface.sync();
    cleanupPlaySurface = surface.cleanup;
    // 터치 기기에서만 가상 패드를 부착(데스크톱은 no-op). 방향키/Enter/Escape
    // 합성 이벤트로 기존 키보드 입력 경로(이동/대사/메뉴)를 그대로 구동한다.
    mountTouchPad(surface);
    if (preflight.blockers.length > 0) {
      // 고칠 수 없는 상태(맵 0개 등)는 Phaser 를 띄우지 않는다 — 왜 못 노는지를 그대로 말한다.
      presentRecovery(loading, run, {
        kind: "preflight-blocked",
        blockers: preflight.blockers,
        detail: "preflightProjectForPlay",
      }, repairs);
      return;
    }
    // 세션은 고친 프로젝트에서 만든다(요청이 세션을 들고 왔으면 그것을 그대로 쓴다).
    const session = request.session ?? newSession(effectiveSpawn(request, bootProject), bootProject);
    // 엔진 무대 오프닝: 새 게임을 무대 맵의 그 칸에서 연다. 무대 컷신(자동 실행)이 끝에서 프로젝트 시작 위치로 옮긴다.
    const stage = opening?.stage;
    if (stage && !request.session && bootProject.maps[stage.mapId]) {
      bootedWithOpeningStage = true;
      session.currentMapId = stage.mapId; session.x = stage.x; session.y = stage.y;
      session.flags[openingStageFlag(stage.mapId, stage.eventId)] = true;
    }
    const storage = safeLocalStorage();
    const clear = storage ? readClearRecord(storage) : undefined;
    if (!request.session && request.newGamePlus && clear) applyClearCarry(bootProject, session, clear.carry);
    // 회차·본 엔딩·연 CG 는 기기 기록이다 — 새 게임이든 불러오기든 부팅마다 최신 기록을 세션에 비춘다(ESC 불러오기는 PlayScene.applySession 이 같은 함수로).
    if (storage) syncSessionWithDeviceRecords(storage, bootProject, session);
    if (!request.session && request.difficultyId) setSessionDifficulty(bootProject.system, session, request.difficultyId);
    if (!opening) {
      void bootPlayGame(surface.phaserContainer, session, eventTestId, loading, run, startedAt, repairs);
      return;
    }
    stopTitleBgm();
    const currentOpeningRun = ++openingRun;
    const isOpeningCurrent = (): boolean => run === startRun && currentOpeningRun === openingRun && shellActive;
    const controller = new AbortController();
    openingController = controller;
    // 오프닝이 도는 동안 뒤 받기(수천 개)는 쉬게 한다 — 맵으로 넘기거나 런이 끝나면 푼다.
    const releasePreload = holdBackgroundPreload();
    releaseOpeningPreload = releasePreload;
    controller.signal.addEventListener('abort', releasePreload, { once: true });
    let lastFrame = '#000', handoffFadeMs = 500;
    const playback = playCinematicSequence({ host: surface.stage, project: bootProject, sequence: opening,
      signal: controller.signal, assets: cinematicAssets, holdMusicOnComplete: true, musicHost: main, holdClockThroughStalls: true, softCutTails: true,
      musicVolume: () => audioEngine.audioStateSnapshot().volume.bgm,
      onFrame: (url, fadeMs) => { lastFrame = url; if (fadeMs !== undefined) handoffFadeMs = fadeMs; } });
    openingMusicPlayback = playback;
    firstScreen();
    if (heldTitle) {
      heldTitle.dataset.testid = 'title-hold-cover';
      heldTitle.setAttribute('aria-hidden', 'true');
      // 전환 막은 이미 끝났다. 노드를 옮기면 CSS 애니메이션이 처음부터 다시 돌아 섬광이 한 번 더 터지므로 뗀다.
      heldTitle.querySelector('.rm-title-transition')?.remove();
      heldTitle.classList.add('rm-title-hold-cover');
      heldTitle.style.cssText += ';position:absolute;inset:0;z-index:60;pointer-events:none';
      surface.stage.append(heldTitle);
      const release = (): void => {
        if (!heldTitle.isConnected) return;
        void heldTitle.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 450, fill: 'forwards' }).finished
          .catch(() => undefined).then(() => heldTitle.remove());
      };
      void playback.firstFrame.then(release);
      controller.signal.addEventListener('abort', () => heldTitle.remove(), { once: true });
    }
    // Start the real engine, decode textures and assemble the map during the cinematic.
    // PlayScene gates time, events, input and map audio until the presentation handoff.
    // 엔진 기동은 첫 컷이 보인 뒤에 건다. 같이 시작하면 엔진의 긴 작업(초 단위)이 첫 컷 준비를 막아
    // 새 게임 직후 「미디어 불러오는 중」 검은 화면이 2초 넘게 떴다(2026-10-29 maou-konbini 녹화). 첫 컷이 늦어도 4초 뒤엔 건다(오프닝은 그보다 길고, 짧으면 끝난 뒤 덮개가 기동을 기다린다).
    let firstFrameFallbackTimer: number | undefined;
    const clearFirstFrameFallback = (): void => {
      if (firstFrameFallbackTimer === undefined) return;
      window.clearTimeout(firstFrameFallbackTimer);
      firstFrameFallbackTimer = undefined;
    };
    controller.signal.addEventListener('abort', clearFirstFrameFallback, { once: true });
    const prepared = Promise.race([
      playback.firstFrame,
      new Promise<void>((resolve) => { firstFrameFallbackTimer = window.setTimeout(resolve, 4000); }),
    ]).then(() => {
      clearFirstFrameFallback();
      return isOpeningCurrent() ? bootPlayGame(surface.phaserContainer, session, eventTestId, loading, run, startedAt, repairs, true) : undefined;
    });
    void playback.done.then(async result => {
      if (result === 'aborted' || !isOpeningCurrent()) { releasePreload(); return; }
      openingController = null;
      // Retain the last composition if a short opening/early skip beats map readiness.
      const cover = el('div', { class: 'cinematic-sequence', dataset: { testid: 'opening-map-handoff' } });
      if (lastFrame.startsWith('#')) cover.style.background = lastFrame;
      else cover.append(el('img', { class: 'cinematic-image', attrs: { src: lastFrame, alt: '' } }));
      surface.stage.append(cover);
      await prepared;
      if (!isOpeningCurrent()) { cover.remove(); return; }
      const scene = activeScene();
      if (!scene || loading.root.dataset.stage === 'error') { cover.remove(); return; }
      playback.releaseMusic(result === 'skipped' ? 0 : 600);
      // 시작 맵의 첫 연출(자동 실행의 첫 화면 효과 — 암전·레터박스)을 아직 불투명한 덮개 뒤에서 먼저 건다.
      // 덮개가 걷힌 뒤에 켜면 덮개가 흐려지는 동안 맨 맵이 비치고, 그다음 자동 실행의 암전이 다시 덮어
      // «오프닝 → 맵 반 초 → 검은 화면» 이 끼었다(2026-10-26 첫사랑 op5). 덮개가 다 덮고 있는 동안만 진행된다.
      if (!isOpeningCurrent()) { cover.remove(); return; }
      scene.activateInitialPresentation();
      await nextPaints(6);
      if (!isOpeningCurrent()) { cover.remove(); return; }
      const fadeMs = result === 'skipped' || window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : handoffFadeMs;
      if (fadeMs > 0) await cover.animate([{ opacity: 1 }, { opacity: 0 }], { duration: fadeMs, fill: 'forwards' }).finished.catch(() => undefined);
      cover.remove();
      releasePreload();
      if (openingMusicPlayback === playback) openingMusicPlayback = undefined;
      if (releaseOpeningPreload === releasePreload) releaseOpeningPreload = null;
      if (!isOpeningCurrent()) return;
      surface.stage.focus({ preventScroll: true });
    }).finally(() => {
      releasePreload();
      if (releaseOpeningPreload === releasePreload) releaseOpeningPreload = null;
    });
  };

  // 예비검사가 시작 맵/좌표를 재배선했으면 그 결과가 곧 이번 런의 스폰이다.
  const effectiveSpawn = (
    request: PlayBootRequest,
    bootProject: ReturnType<typeof store.getCurrent>,
  ): { readonly mapId: string; readonly x: number; readonly y: number } | undefined => {
    const requested = request.spawn ?? options.startOverride;
    if (!requested) return undefined;
    return { mapId: bootProject.startMapId, x: bootProject.startPos.x, y: bootProject.startPos.y };
  };

  // 세 갈래 막다른 문구를 대신하는 단 하나의 출구. 낡은 런은 조용히 접는다(새 런을 덮지 않는다).
  const presentRecovery = (
    loading: PlayLoadingOverlay,
    run: number,
    context: PlayBootFailureContext,
    repairs: readonly string[],
  ): void => {
    if (run !== startRun) return;
    disposeActiveOpeningOverlay();
    const described = describeBootFailure(context);
    firstScreen();
    // 부팅이 ready 를 지나 오버레이를 이미 걷어낸 뒤 터졌을 수도 있다 → 그때는 새로 올린다.
    const overlay = loading.root.isConnected ? loading : mountPlayLoadingOverlay(layout, "error");
    overlay.root.hidden = false;
    overlay.root.style.removeProperty('display');
    overlay.showRecovery({
      title: described.title,
      reason: described.reason,
      diagnostics: described.diagnostics,
      ...(repairs.length > 0 ? { repairs } : {}),
      onRetry: () => retryBoot(),
      // 안전 모드는 저작 내용 문제를 우회하는 수단이다 — 맵이 아예 없는 상태는 우회할 수 없다.
      ...(context.kind === "preflight-blocked" ? {} : { onSafeMode: () => retryBoot(true) }),
      // 해시 청크 404 는 in-page retry 가 같은 옛 URL 을 다시 부른다 — 새로고침이 탈출구다.
      ...(isEngineModuleLoadFailure(context.error) ? { onReload: () => window.location.reload() } : {}),
    });
  };

  // 다시 시도 / 안전 모드: 마지막 요청을 **새 세대로** 처음부터 다시 돌린다.
  const retryBoot = (safeMode?: boolean): void => {
    if (!shellActive) return;
    startGame({ ...lastBootRequest, safeMode: safeMode ?? lastBootRequest.safeMode === true });
  };

  const bootPlayGame = async (
    phaserContainer: HTMLElement,
    session: PlaySession | undefined,
    eventTestId: string,
    loading: PlayLoadingOverlay,
    run: number,
    startedAt: number,
    repairs: readonly string[],
    presentationPending = false
  ): Promise<void> => {
    let resolveReady: (() => void) | null = null;
    const diagnosticOwner = diagnosticToken();
    const readyPromise = new Promise<void>((resolve) => {
      resolveReady = resolve;
    });
    const signalReady = (): void => {
      if (resolveReady && !presentationPending) openingMusicPlayback?.releaseMusic(600);
      resolveReady?.();
      resolveReady = null;
    };
    const mapId = session?.currentMapId ?? options.startOverride?.mapId ?? store.getCurrent().startMapId;
    const bootDiag = (
      stage: "engine" | "assets" | "map" | "ready" | "refresh" | "error" | "timeout",
      ok: boolean,
      extra?: { error?: unknown; detail?: string },
    ): void => {
      if (run !== startRun) return;
      recordPlayBootDiagnostic(
        {
          stage,
          ok,
          mapId,
          eventTestId: eventTestId || undefined,
          elapsedMs: performance.now() - startedAt,
          ...extra,
        },
        options.diagnosticSink,
        diagnosticOwner,
      );
    };
    try {
      loading.setStage("engine");
      loading.setProgress(0.08);
      bootDiag("engine", true, { detail: "startPlayGame" });
      const nextGame = await startPlayGame(phaserContainer, session, {
        initialPresentationPending: presentationPending,
        qaInstrumentation: options.qaInstrumentation,
        keyboardOnly: true,
        initialEventTestId: eventTestId,
        trackGlobalGame: options.trackGlobalGame,
        initialLogicalResolution: activeSurface?.logicalResolution(),
        onPlayLoadProgress: (ratio: number) => {
          if (run !== startRun) return;
          loading.setStage("assets");
          // engine ~ assets 구간: 0.15..0.85
          loading.setProgress(0.15 + Math.max(0, Math.min(1, ratio)) * 0.7);
        },
        onPlayLoadStage: (stage: "map" | "ready") => {
          if (run !== startRun) return;
          if (stage === "map") {
            loading.setStage("map");
            loading.setProgress(0.9);
            bootDiag("map", true);
            return;
          }
          loading.setStage("ready");
          loading.setProgress(1);
          bootDiag("ready", true, { detail: "PlayScene.create finished" });
          // 오버레이를 즉시 내려 맵이 보이게 한다. 이후 refresh 는 best-effort.
          loading.remove();
          signalReady();
        },
        onPlaySceneReady: () => {
          if (run !== startRun) return;
          loading.remove();
          signalReady();
        },
      });
      if (run !== startRun) {
        nextGame.destroy(true);
        loading.remove();
        return;
      }
      game = nextGame;
      const dialogue = createDialogueUI(playStage!);
      game.registry.set("dialogue", dialogue);
      game.registry.set("dialogueHost", playStage);
      game.registry.set("returnToTitle", () => renderTitle());
      game.registry.set("recordEndingClear", (endingId: string, endedSession: PlaySession) => {
        try {
          const storage = safeLocalStorage();
          if (storage) recordEndingClear(storage, store.getCurrent(), endedSession, endingId);
        } catch (error) {
          console.error("[player] 클리어 기록을 저장하지 못했습니다:", error);
        }
      });
      game.registry.set("openSaveMenu", () => openEventMenu(layout, statusMenu.openSaveMenu));
      game.registry.set("openMenuScreen", (screen?: string, actorId?: string) => openEventMenu(layout, () => {
        if (screen === "monster-box") { statusMenu.openMonsterBox(); return; }
        if (screen === "skills") { statusMenu.openSkillScreen(actorId); return; }
        statusMenu.reset();
        statusMenu.renderMenu();
      }));
      game.registry.set("openLoadMenu", () => openEventMenu(layout, () => {
        statusMenu.reset();
        renderLoad(false);
      }));
      game.registry.set("openLifeRecoveryLedger", () => openEventMenu(layout, statusMenu.openLifeRecoveryLedger));

      // create() 가 이미 끝났을 수도 있으므로 ready 콜백 + 폴링으로 모두 커버.
      const ready = await waitForPlaySceneReady(nextGame, () => startRun === run, readyPromise);
      if (run !== startRun) {
        nextGame.destroy(true);
        loading.remove();
        return;
      }
      if (!ready.ok) {
        bootDiag("timeout", false, { detail: ready.reason });
        presentRecovery(loading, run, {
          kind: "ready-timeout",
          readyReason: ready.reason,
          mapId,
          elapsedMs: performance.now() - startedAt,
          detail: "waitForPlaySceneReady",
        }, repairs);
        return;
      }
      // ready 이후 무거운 refresh 가 오버레이를 가두지 않도록 이미 remove 한 뒤 실행.
      try {
        const scene = nextGame.scene.getScene("PlayScene");
        if (isPlayScene(scene)) {
          const liveRes = activeSurface?.logicalResolution();
          if (liveRes) scene.resizeViewport(liveRes.width, liveRes.height);
          bootDiag("refresh", true, { detail: "refreshRuntimeSurfaces" });
          scene.refreshRuntimeSurfaces();
        }
      } catch (refreshError) {
        bootDiag("refresh", false, { error: refreshError, detail: "refreshRuntimeSurfaces threw" });
        console.error("[player] refreshRuntimeSurfaces failed:", refreshError);
      }
      markPlayRender(startedAt);
      playSceneBooted = true;
      if (options.qaInstrumentation === true) recordQaBootMetric(performance.now() - startedAt, "cold");
      loading.remove();
      firstScreen();
      bootDiag("ready", true, { detail: "boot complete" });
      signalReady();
      try {
        clearStaleModuleReloadMark();
      } catch (markError) {
        console.error("[player] 모듈 재로드 표식 정리에 실패했습니다:", markError);
      }
      try {
        options.onPlayBootSuccess?.();
      } catch (callbackError) {
        console.error("[player] onPlayBootSuccess callback failed:", callbackError);
      }
    } catch (error) {
      console.error("[player] failed to start play game:", error);
      if (isEngineModuleLoadFailure(error) && consumeStaleModuleReload()) {
        markStaleModuleReloaded();
        bootDiag("error", false, { error, detail: "stale-module-reload" });
        try {
          if (store.hasUnsavedChanges()) await store.flush();
        } catch {
          // 새로고침은 저장 실패와 무관하게 진행한다 — 옛 해시로는 플레이가 안 된다.
        }
        window.location.reload();
        return;
      }
      bootDiag("error", false, { error, detail: "bootPlayGame catch" });
      presentRecovery(loading, run, {
        kind: "boot-threw",
        error,
        mapId,
        elapsedMs: performance.now() - startedAt,
        detail: "bootPlayGame catch",
      }, repairs);
    }
  };

  const loadSlot = (slot: SaveSlotIndex, fromTitle: boolean): void => {
    const storage = safeLocalStorage();
    const result = storage ? readSaveSlot(storage, slot) : { kind: "empty" as const, slot };
    if (result.kind !== "present") {
      renderLoad(fromTitle, `${slot}번 저장 칸을 불러올 수 없습니다`);
      return;
    }
    const blocker = snapshotLoadBlocker(store.getCurrent(), result.snapshot);
    if (blocker) {
      renderLoad(fromTitle, `${slot}번 저장 칸을 불러올 수 없습니다 — ${blocker}`);
      return;
    }
    let restored: PlaySession;
    try {
      restored = applySaveSnapshot(store.getCurrent(), result.snapshot);
    } catch (error) {
      if (!(error instanceof LifeReconciliationError)) throw error;
      renderLoad(fromTitle, `${slot}번 저장 칸을 불러올 수 없습니다`);
      return;
    }
    if (fromTitle || !game) {
      startGame({ session: restored });
      return;
    }
    activeScene()?.applySession(restored);
    closeMenu();
  };

  // 타이틀 "이어하기" / 로드 패널 오토세이브 카드 — loadSlot 과 동형: 파싱 성공 시
  // applySaveSnapshot → startGame(restored), 실패 시 로드 패널로 안내한다.
  const loadAutosave = (fromTitle: boolean): void => {
    const storage = safeLocalStorage();
    const result = storage ? readAutosave(storage) : { kind: "empty" as const };
    if (result.kind !== "present") {
      renderLoad(fromTitle, "자동 저장을 불러올 수 없습니다");
      return;
    }
    const blocker = snapshotLoadBlocker(store.getCurrent(), result.snapshot);
    if (blocker) {
      renderLoad(fromTitle, `자동 저장을 불러올 수 없습니다 — ${blocker}`);
      return;
    }
    let restored: PlaySession;
    try {
      restored = applySaveSnapshot(store.getCurrent(), result.snapshot);
    } catch (error) {
      if (!(error instanceof LifeReconciliationError)) throw error;
      renderLoad(fromTitle, "자동 저장을 불러올 수 없습니다");
      return;
    }
    if (fromTitle || !game) {
      startGame({ session: restored });
      return;
    }
    activeScene()?.applySession(restored);
    closeMenu();
  };

  // 타이틀 「이어하기」가 부를 저장 — 수동 칸과 자동 저장 중 savedAt 이 가장 새 것(D29).
  // 자동 저장만 읽으면 스타터를 받은 뒤 한 수동 저장을 못 불러 스타터 이전 판으로 돌아갔다.
  // 가장 새 저장이 불러올 수 없으면(맵 없음 등) 불러올 수 있는 자동 저장으로 물러난다.
  const resumableSave = (): LatestSave | undefined => {
    try {
      const storage = safeLocalStorage();
      if (!storage) return undefined;
      const latest = readLatestSave(storage);
      if (latest && snapshotLoadBlocker(store.getCurrent(), latest.snapshot) === null) return latest;
      const auto = readAutosave(storage);
      if (auto.kind === "present" && snapshotLoadBlocker(store.getCurrent(), auto.snapshot) === null) {
        return { source: "autosave", snapshot: auto.snapshot };
      }
    } catch {
      // 저장소 접근 실패는 «이어할 저장 없음».
    }
    return undefined;
  };

  const loadLatest = (fromTitle: boolean): void => {
    const storage = safeLocalStorage();
    const latest = resumableSave() ?? (storage ? readLatestSave(storage) : undefined);
    if (!latest) {
      renderLoad(fromTitle, "불러올 저장이 없습니다");
      return;
    }
    if (latest.source === "autosave") loadAutosave(fromTitle);
    else loadSlot(latest.slot, fromTitle);
  };

  // 타이틀 메뉴에 "이어하기"를 노출할지 — 불러올 수 있는 저장이 하나라도 있을 때만.
  // 가장 새 저장이 마지막 엔딩보다 옛것이면 그 판은 이미 끝났다 — 「이어하기」를 새 게임 바로 밑에 두면
  // 방향키 한 번에 엔딩 직전(열린 금고·열쇠)으로 돌아가 「새 게임이 초기화되지 않는다」로 읽혔다
  // (2026-10-29 vm4 flash 방탈출 판정; 새 게임 자체는 비워진다 — QA ending-newgame). 옛 저장은 「불러오기」에 그대로 있다.
  const isAutosaveAvailable = (): boolean => {
    const latest = resumableSave();
    if (!latest) return false;
    const storage = safeLocalStorage();
    const cleared = Date.parse((storage ? readClearRecord(storage)?.clearedAt : undefined) ?? "");
    const saved = Date.parse(latest.snapshot.savedAt ?? "");
    return !(Number.isFinite(cleared) && Number.isFinite(saved) && saved < cleared);
  };

  // 켜 두었고 클리어 기록이 있을 때만 타이틀 항목 이름을 돌려준다(없으면 항목이 숨는다).
  const newGamePlusTitleLabel = (): string | undefined => {
    const project = store.getCurrent();
    if (project.system.newGamePlus?.enabled !== true) return undefined;
    try {
      const storage = safeLocalStorage();
      return storage && readClearRecord(storage) ? newGamePlusMenuLabel(project) : undefined;
    } catch {
      return undefined;
    }
  };

  const renderLoad = (fromTitle: boolean, message?: string): void => {
    if (fromTitle) {
      stopGame();
      clearChildren(layout);
    }
    const panel = renderPlayerLoadPanel({
      fromTitle,
      message,
      onBack: () => (fromTitle ? renderTitle() : closeMenu()),
      onLoadSlot: (slot) => loadSlot(slot, fromTitle),
      onLoadAutosave: () => loadAutosave(fromTitle),
    });
    if (fromTitle) {
      const currentProject = store.getCurrent();
      const surface = createPlaySurface(resolvePlayResolution(currentProject.system), surfaceScaleFor(currentProject), currentProject.system.displayFilter, surfaceOptionsFor(currentProject));
      clearChildren(surface.stage);
      playStage = surface.stage;
      cleanupPlaySurface = surface.cleanup;
      layout.append(surface.viewport);
      mountHostControls(surface.viewport);
      mountTouchPad(surface);
      surface.stage.append(panel);
      surface.sync();
    } else {
      replaceMenu(panel);
    }
    // 세이브 슬롯 + 뒤로 를 방향키로 선택, Z/Enter 불러오기, X/Esc(=뒤로) 취소.
    const slots = Array.from(panel.querySelectorAll<HTMLElement>("[data-testid^='save-slot-']"))
      .filter((el) => el.tagName === "BUTTON");
    const back = panel.querySelector<HTMLElement>("[data-testid='player-load-back']");
    // 첫 포커스는 savedAt 이 가장 새 칸 — 방금 한 저장이 맨 위 자동 저장보다 새것이면 그 칸이다(D29).
    const latest = resumableSave();
    const latestTestId = latest ? (latest.source === "autosave" ? "save-slot-auto" : `save-slot-${latest.slot}`) : undefined;
    const latestIndex = latestTestId ? slots.findIndex((el) => el.dataset.testid === latestTestId) : -1;
    loadDetach?.();
    loadDetach = attachCursorMenu(panel, {
      items: back ? [...slots, back] : slots,
      cancelEl: back,
      ...(latestIndex > 0 ? { initialIndex: latestIndex } : {}),
    });
  };

  const replaceMenu = (panel: HTMLElement): void => {
    layout.querySelector("[data-testid='main-menu']")?.remove();
    panel.dataset.testid = "main-menu";
    (playStage ?? layout).append(panel);
  };

  const closeMenu = (): void => {
    loadDetach?.();
    loadDetach = null;
    const menu = layout.querySelector("[data-testid='main-menu']");
    if (playStage && menu?.contains(document.activeElement)) focusPlayCanvas(playStage);
    menu?.remove();
  };

  const closeMenuWithJuice = (): void => {
    const menu = currentStatusMenu(layout);
    if (!menu) return;
    emitMenuJuice("menu-close");
    if (playStage && menu.contains(document.activeElement)) focusPlayCanvas(playStage);
    closeStatusMenu(menu);
  };

  const emitMenuJuice = (event: RuntimeJuiceEvent, target?: HTMLElement | null, cue?: string): void => {
    emitRuntimeJuice({ event, target: target ?? layout.querySelector<HTMLElement>("[data-testid='main-menu']"),
      project: store.getCurrent(), session: activeScene()?.session, ...(cue ? { cue } : {}) });
  };

  const canQuitToDesktop = (): boolean => {
    if (typeof window !== "undefined") {
      const desktopApi = (window as Window & { __oprnDesktopPlayer?: { quit?: unknown }; __oprnDesktopShellState?: { active?: boolean } });
      if (typeof desktopApi.__oprnDesktopPlayer?.quit === "function") return true;
      if (desktopApi.__oprnDesktopShellState?.active && options.onExit) return true;
    }
    return Boolean(options.onExit && hostExitReturnUrl(options.hostBridge));
  };

  const statusMenu = createPlayerStatusMenuController({
    layout,
    getActiveScene: activeScene,
    getPlayStage: () => playStage,
    closeMenu,
    closeMenuWithJuice,
    renderTitle: () => renderTitle(),
    emitMenuJuice,
    menuCloseJuiceMs: MENU_CLOSE_JUICE_MS,
    loadSlot,
    loadAutosave,
    ...(canQuitToDesktop() ? { onQuitGame: () => exitPlayer() } : {}),
  });

  const handleTitleKey = (key: RuntimeMenuKey): boolean => {
    // 불러오기 패널도 testid=title-screen 이지만 data-screen 을 달고 있다(자체 커서 메뉴가
    // 키를 처리). 이걸 진짜 타이틀로 오인하면 방향키가 renderTitle 로 패널을 덮어쓴다(B1).
    const titleEl = layout.querySelector<HTMLElement>("[data-testid='title-screen']");
    if (game || !titleEl || titleEl.hasAttribute("data-screen")) return false;
    if (titleConfirming) return true;
    const project = store.getCurrent();
    const settings = currentTitleSettings(project);
    const options = listTitleMenuOptions(settings, { autosaveAvailable: isAutosaveAvailable(), newGamePlusLabel: newGamePlusTitleLabel(), project });
    const visibleCount = options.length;
    titleMenuIndex = clampTitleMenuIndex(titleMenuIndex, visibleCount);
    const titleDir = directionForKey(key);
    if (titleDir === "down" || titleDir === "up") {
      titleMenuIndex = moveTitleSelection(titleMenuIndex, titleDir === "down" ? "ArrowDown" : "ArrowUp", visibleCount);
      updateTitleSelection(titleEl, titleMenuIndex);
      emitTitleJuice("title-select");
      return true;
    }
    // Horizontal arrows are also title input, never browser scrolling.
    if (titleDir) return true;
    if (!isConfirmKey(key)) return false;
    const selected = options[titleMenuIndex];
    // 크레딧은 타이틀을 떠나지 않는다 — 확정 연출·BGM 정지 없이 창만 띄운다.
    if (selected?.id === "credits") {
      openTitleCredits();
      return true;
    }
    confirmTitleThen(() => activateTitleOption(selected?.id), selected?.id === "newGame");
    return true;
  };

  // 서피스 목록은 keyBindings 가 정본이다(서피스 로컬 재구현 금지).
  const isDialogueSurfaceActive = (): boolean => isInputCapturingSurfaceActive(playStage);

  // 상점/여관/불러오기 같은 런타임 모달이 떠 있으면 전역 타이틀/메뉴 입력을 양보한다(B2).
  // 각 모달은 자체 커서 메뉴가 키를 처리하므로, 여기서 조기 return 해 이중 처리를 막는다.
  const isModalOverlayActive = (): boolean => {
    const viewport = playStage?.closest(".play-viewport") ?? playStage ?? layout;
    if (
      viewport?.querySelector(
        "[data-testid='shop-scene'], [data-testid='inn-scene'], [data-testid='chest-scene'], [data-testid='game-over-screen'], [data-testid='ending-screen'], [data-testid='battle-scene']"
      )
    ) {
      return true;
    }
    return Boolean(layout.querySelector("[data-testid='title-screen'][data-screen]"));
  };

  const onKeyDown = (event: KeyboardEvent): void => {
    // 텍스트 입력 컨트롤(런타임 디버그 패널의 숫자 입력 등)에 치는 글자는 게임 키가 아니다. 여기서
    // 걸러야 손 슬롯 숫자키가 preventDefault 로 글자를 삼키지 않고, Escape 가 메뉴를 열지 않는다.
    // 한글 IME 는 칸 밖에서도 key 를 Process 로 바꾸므로, 메뉴·손 슬롯은 물리 키를 읽는다.
    if (openingController || game?.registry.get('initialPresentationPending') === true || layout.querySelector('[data-testid="opening-map-handoff"]')) return;
    const rawKey = runtimeKeyFromEvent(event);
    if (!rawKey) return;
    const key = rawKey.length === 1 ? rawKey.toLowerCase() : rawKey;
    const menu = currentStatusMenu(layout);
    if (menu && statusMenu.isCapturingKey()) {
      event.preventDefault();
      event.stopPropagation();
      if (event.repeat) return;
      statusMenu.handleKey(key as RuntimeMenuKey);
      return;
    }
    if (menu && key === "Tab") {
      event.preventDefault();
      event.stopPropagation();
      emitMenuJuice("menu-invalid", menu);
      return;
    }
    const overlayActive = isDialogueSurfaceActive() || isModalOverlayActive();
    if (menu && !overlayActive && (key === "PageUp" || key === "PageDown" || key === "Home" || key === "End")) {
      event.preventDefault();
      event.stopPropagation();
      if (!event.repeat && statusMenu.handleExtraKey(key)) return;
      statusMenu.handleKey(key as RuntimeMenuKey);
      return;
    }
    const scene = activeScene();
    // `PlayScene.session` is a `declare` field: type-only, with no runtime initialization, and
    // it is first assigned partway through create(). This DOM keydown handler is bound to the
    // document, so it fires independently of Phaser's scene lifecycle and can observe a
    // constructed scene whose session does not exist yet — reading `.flags` off it threw
    // "Cannot read properties of undefined (reading 'flags')". The type says `PlaySession`,
    // never `PlaySession | undefined`, so neither tsc nor a reader can see the gap: do not
    // "simplify" this guard away as redundant. A scene without a session is not input-ready.
    const sceneSession = scene?.session as PlaySession | undefined;
    const cutsceneLocked = Boolean(sceneSession && isCutsceneInputLocked(sceneSession));
    // 손 슬롯 전환은 필드 전용이다. isRuntimeMenuKey 가드보다 앞에 둬야 숫자키가 여기까지
    // 도달하지만(숫자키는 런타임 메뉴 키가 아니다), 대사·모달·상태메뉴·컷신 잠금 중엔 아무 일도 없어야 한다.
    if (sceneSession && !menu && !overlayActive && !cutsceneLocked) {
      const cycle = handSlotCycleDelta(key);
      const digit = handSlotDigit(key);
      if (cycle !== undefined) {
        event.preventDefault();
        cycleHandSlot(store.getCurrent(), sceneSession, cycle);
        return;
      }
      if (digit !== undefined) {
        event.preventDefault();
        selectHandSlot(store.getCurrent(), sceneSession, digit);
        return;
      }
    }
    if (menu && !overlayActive && !event.repeat && statusMenu.handleExtraKey(key)) {
      event.preventDefault();
      return;
    }
    if (!isRuntimeMenuKey(key)) return;
    if (overlayActive) return;
    // Holding a key may navigate a list, but must not confirm another screen,
    // spend another item, or reopen the menu that the first cancel just closed.
    if (event.repeat && (isConfirmKey(key) || isCancelKey(key))) {
      event.preventDefault();
      return;
    }
    if (cutsceneLocked && !layout.querySelector("[data-testid='main-menu']")) {
      if (isCancelKey(key)) event.preventDefault();
      return;
    }
    if (handleTitleKey(key) || statusMenu.handleKey(key)) {
      event.preventDefault();
      return;
    }
    if (isMenuKey(key)) {
      event.preventDefault();
      // 이벤트가 도는 동안에는 메뉴를 열지 않는다(RM 관례). 적의 느낌표·대기 사이에 열린 메뉴 아래에서 전투가
      // 시작돼, 메뉴는 닫히지 않고 메뉴의 Enter 가 전투 명령(도주)으로 갔다(2026-10-29 vm5 argon jrpg).
      // 대기 중 걷기를 허락한 이벤트(allowEventMovementDuringWait)는 필드 조작이 열려 있으므로 막지 않는다.
      // 이어지는 이벤트 사이 한두 프레임 틈도 잠근다(@/player/eventMenuLock).
      if (!menu && eventMenuLocked(scene?.running, sceneSession ?? undefined, performance.now())) return;
      statusMenu.toggleMenu();
    }
  };

  const renderTitle = (titleOptions: { readonly emitEnterJuice?: boolean } = {}): void => {
    titleConfirming = false;
    const firstEnter = titleOptions.emitEnterJuice ?? true;
    // 타이틀에 **새로 들어올 때** 커서는 언제나 첫 항목(새 게임)에서 시작한다. 이전 판에서 「이어하기」로
    // 내려 두었던 커서가 남아 있으면, 게임 오버 뒤 타이틀에서 Enter 가 새 게임이 아니라 이어하기를 눌러
    // 죽은 판의 오토세이브로 되돌아갔다(2026-10-23 실측: 세션 359-364 재현 — 이어하기로 내려간 커서가
    // 두 번째 게임 오버 뒤에도 남아 있었다). 방향키 이동은 updateTitleSelection 만 쓰고 이 함수를
    // 다시 부르지 않으므로, 여기서 0 으로 되돌려도 커서 이동 중의 선택은 깨지지 않는다.
    if (firstEnter) titleMenuIndex = 0;
    const redrawOfTitle = !firstEnter && !!layout.querySelector("[data-testid='title-screen']");
    // 방향키 재렌더가 파티클 canvas/레이어 스택을 파괴하지 않도록, 지우기 전에 기존 fx 노드를
    // 붙잡아 renderTitleScreen 에 넘긴다(설정 서명이 같으면 같은 노드가 새 루트로 move 된다).
    const previousFx = layout.querySelector<HTMLElement>("[data-testid='title-fx']");
    const previousEffects = layout.querySelector<HTMLElement>("[data-testid='title-effects']");
    // 모드 전환이 오디오 소유권을 가져간다. stopGame 의 게임 파괴는 Phaser 다음 프레임에
    // 실제로 일어나고 그 씬의 destroy 이 공유 엔진을 통째로 멈춘다 — 아래에서 켜는
    // 타이틀 BGM 이 그 정리에 쓸려 사라졌다(실측: 패배 후 타이틀 화면이 무음이 됐다).
    // 이전 런의 BGM/BGS 는 여기서 직접 멈춰 무음으로 남지 않게 한다.
    game?.registry.set(AUDIO_HANDOFF_REGISTRY_KEY, true);
    stopGame();
    if (!redrawOfTitle) stopAllAudio();
    clearChildren(layout);
    const project = store.getCurrent();
    const settings = currentTitleSettings(project);
    const titleContext = {
      autosaveAvailable: isAutosaveAvailable(),
      newGamePlusLabel: newGamePlusTitleLabel(),
      project,
      // intro 등장 연출은 최초 진입에만 — 방향키 이동(emitEnterJuice:false)에는 재생하지 않는다.
      playIntro: firstEnter,
      reuseFx: previousFx,
      reuseEffects: previousEffects,
    };
    const options = listTitleMenuOptions(settings, titleContext);
    titleMenuIndex = clampTitleMenuIndex(titleMenuIndex, options.length);
    // 타이틀을 보는 동안 맵/캐릭셋 이미지를 HTTP 캐시에 미리 올려
    // "새 게임" 직후 로딩 체감을 줄인다(Phaser 텍스처 등록은 여전히 씬 preload).
    const surface = createPlaySurface(resolvePlayResolution(project.system), surfaceScaleFor(project), project.system.displayFilter, surfaceOptionsFor(project));
    clearChildren(surface.stage);
    playStage = surface.stage;
    cleanupPlaySurface = surface.cleanup;
    // 타이틀 확정은 키보드와 메뉴 클릭이 같은 activateTitleOption 으로 모인다.
    // 변형(엔딩·마지막 저장)을 입힌 설정으로 그린다 — 배경·음악만 바뀌고 나머지는 저작 그대로다.
    const titleProject = settings === project.system.titleScreen ? project : { ...project, system: { ...project.system, titleScreen: settings } };
    const title = renderTitleScreen(titleProject, {
      onNewGame: () => confirmTitleThen(() => activateTitleOption("newGame"), true),
      onNewGamePlus: () => confirmTitleThen(() => activateTitleOption("newGamePlus"), true),
      onResume: () => confirmTitleThen(() => activateTitleOption("resume")),
      onContinue: () => confirmTitleThen(() => activateTitleOption("continueGame")),
      onCredits: () => openTitleCredits(),
      onQuit: () => confirmTitleThen(() => activateTitleOption("quit")),
    }, titleMenuIndex, titleContext);
    layout.append(surface.viewport);
    mountHostControls(surface.viewport);
    mountTouchPad(surface);
    surface.stage.append(title);
    firstScreen();
    title.addEventListener("oprn:title-press-start", () => emitTitleJuice("title-confirm"));
    focusSelectedTitleOption(title);
    surface.sync();
    if (!redrawOfTitle) startTitleBgm(titleProject);
    // Let the title paint before scans/engine imports. No game/session starts in the background.
    requestAnimationFrame(() => requestAnimationFrame(() => {
      if (!shellActive || !firstEnter) return;
      cinematicAssets.warm(project, project.system.opening);
      if (project.system.titleIntro?.entry?.mode === "attract") cinematicAssets.warm(project, project.system.titleIntro);
      const field = resolveMapBgm(project, project.startMapId);
      audioWarmup.warm(project, [titleProject.system.titleScreen?.musicResourceId,
        ...Object.values(titleProject.system.titleScreen?.sounds ?? {}),
        field.kind === 'play' ? field.resourceId : undefined]);
      // 웹 판본은 scenePreload 가 같은 그림을 시작 뒤 뒤에서 받는다 — 두 번 부르지 않는다.
      if (!scenePreloadEnabled()) void warmBundledPlayAssets(project);
      void warmPlayGameRuntime().catch(() => undefined); // Actual boot retains normal recovery/retry.
    }));
    if (firstEnter) emitTitleJuice("title-enter");
    armTitleAttract(title, surface.stage, titleProject);
  };

  const armTitleAttract = (title: HTMLElement, stage: HTMLElement, project: ReturnType<typeof store.getCurrent>, repeated = false): void => {
    // 타이틀 인트로(system.titleIntro)가 attract 면 그것을, 아니면 옛 opening(entry attract)을 유휴 데모로 쓴다.
    const intro = project.system.titleIntro;
    const opening = intro?.enabled && intro.entry?.mode === "attract" && intro.scenes.length ? intro : project.system.opening;
    if (!opening?.enabled || opening.entry?.mode !== "attract" || !opening.scenes.length) return;
    clearTimeout(attractTimer); detachAttractInput?.();
    const reset = (): void => { clearTimeout(attractTimer); attractTimer = setTimeout(begin, repeated ? opening.entry?.repeatDelayMs ?? 15000 : opening.entry?.idleMs ?? 15000); };
    const input = (): void => { if (!openingController && title.isConnected && !layout.querySelector('[data-testid="main-menu"]') && !titleConfirming) reset(); };
    document.addEventListener('keydown', input, true);
    document.addEventListener('pointerdown', input, true);
    detachAttractInput = () => { document.removeEventListener('keydown', input, true); document.removeEventListener('pointerdown', input, true); };
    const begin = (): void => {
      if (!shellActive || !title.isConnected || titleConfirming || document.hidden || title.ownerDocument.querySelector('dialog[open]') || layout.querySelector('[data-testid="main-menu"]')) { reset(); return; }
      detachAttractInput?.(); detachAttractInput = undefined;
      const controller = new AbortController(); openingController = controller;
      // Retain the existing title track when the authored sequence requests that same track.
      const sharedMusic = !opening.musicResourceId || opening.musicResourceId === project.system.titleScreen?.musicResourceId;
      if (!sharedMusic) stopTitleBgm();
      const playback = playCinematicSequence({ host: stage, project, sequence: sharedMusic ? { ...opening, musicResourceId: undefined } : opening, signal: controller.signal, dismissOnAnyInput: true });
      void playback.done.then(result => {
        if (result === 'aborted' || !shellActive || openingController !== controller || !title.isConnected) return;
        openingController = null;
        if (!sharedMusic) startTitleBgm(project);
        focusSelectedTitleOption(title);
        armTitleAttract(title, stage, project, true);
      });
    };
    reset();
  };

  const playBeforeTitle = (): void => {
    const project = store.getCurrent(), intro = project.system.titleIntro;
    // 타이틀 인트로가 먼저다(attract 여도 처음 켤 때는 한 번 튼다). 없으면 옛 opening.entry before-title.
    const sequence = intro?.enabled && intro.scenes.length ? intro : project.system.opening;
    if (!sequence?.enabled || (sequence !== intro && sequence.entry?.mode !== 'before-title') || !sequence.scenes.length) { renderTitle(); return; }
    stopGame(); stopAllAudio();
    const surface = createPlaySurface(resolvePlayResolution(project.system), surfaceScaleFor(project), undefined, surfaceOptionsFor(project));
    playStage = surface.stage; cleanupPlaySurface = surface.cleanup; layout.append(surface.viewport); mountTouchPad(surface); surface.sync();
    const controller = new AbortController(); openingController = controller;
    const playback = playCinematicSequence({ host: surface.stage, project, sequence, signal: controller.signal, dismissOnAnyInput: true });
    firstScreen();
    void playback.done.then(result => { if (result !== 'aborted' && shellActive && openingController === controller) { openingController = null; renderTitle(); } });
  };

  const openTitleCredits = (): void => {
    emitTitleJuice("title-confirm");
    openLicenseDialog(() => {
      emitTitleJuice('menu-back');
      const titleEl = layout.querySelector<HTMLElement>("[data-testid='title-screen']");
      if (titleEl) focusSelectedTitleOption(titleEl);
    });
  };

  // 타이틀 변형 판정 입력 — 클리어 기록의 엔딩과 가장 최근 저장의 맵. 저장소 오류는 «변형 없음»으로 본다.
  const currentTitleSettings = (project: ReturnType<typeof store.getCurrent>) => {
    const settings = project.system.titleScreen ?? defaultTitleScreenSettings();
    if (!settings.variants?.length) return settings;
    try {
      const storage = safeLocalStorage();
      if (!storage) return settings;
      const latest = readLatestSave(storage);
      return applyTitleVariant(settings, {
        endingIds: readClearRecord(storage)?.endingIds ?? [],
        lastSaveMapId: latest?.snapshot.session.currentMapId,
      });
    } catch {
      return settings;
    }
  };

  // 난이도가 둘 이상이면 새 게임 전에 묻는다. 「뒤로」는 타이틀로 돌아간다.
  const renderDifficultyPicker = (): void => {
    stopGame();
    clearChildren(layout);
    const project = store.getCurrent();
    const surface = createPlaySurface(resolvePlayResolution(project.system), surfaceScaleFor(project), project.system.displayFilter, surfaceOptionsFor(project));
    clearChildren(surface.stage);
    playStage = surface.stage;
    cleanupPlaySurface = surface.cleanup;
    const panel = renderDifficultyPanel({
      project,
      difficulties: difficultiesOf(project.system),
      selectedId: initialDifficultyId(project.system),
      onPick: (difficultyId) => {
        loadDetach?.();
        loadDetach = null;
        startGame({ safeMode: options.safeMode === true, difficultyId });
      },
      onBack: () => {
        loadDetach?.();
        loadDetach = null;
        renderTitle();
      },
    });
    layout.append(surface.viewport);
    mountHostControls(surface.viewport);
    mountTouchPad(surface);
    surface.stage.append(panel);
    surface.sync();
    const buttons = Array.from(panel.querySelectorAll<HTMLElement>("[data-testid^='difficulty-option-']"));
    const back = panel.querySelector<HTMLElement>("[data-testid='player-difficulty-back']");
    const selected = Math.max(0, buttons.findIndex((button) => button.getAttribute("aria-current") === "true"));
    loadDetach?.();
    loadDetach = attachCursorMenu(panel, { items: back ? [...buttons, back] : buttons, cancelEl: back, initialIndex: selected });
  };

  // 「시작하면 바로 이어하기」: 가장 최근 저장이 있으면 타이틀을 건너뛴다. 불러오지 못하면 타이틀로 떨어진다.
  const tryResumeOnLaunch = (): boolean => {
    let latest: ReturnType<typeof latestResumableSave>;
    try {
      const storage = safeLocalStorage();
      if (!storage) return false;
      latest = latestResumableSave(store.getCurrent(), storage);
    } catch {
      return false;
    }
    if (!latest) return false;
    if (latest.source === "autosave") loadAutosave(true);
    else loadSlot(latest.slot, true);
    return true;
  };

  const activateTitleOption = (id: TitleMenuOptionId | undefined): void => {
    switch (id) {
      case "newGame": {
        const difficulties = difficultiesOf(store.getCurrent().system);
        if (difficulties.length > 1) {
          renderDifficultyPicker();
          return;
        }
        startGame({ safeMode: options.safeMode === true });
        return;
      }
      case "newGamePlus":
        startGame({ safeMode: options.safeMode === true, newGamePlus: true });
        return;
      case "resume":
        loadLatest(true);
        return;
      case "continueGame":
        renderLoad(true);
        return;
      case "credits":
        openTitleCredits();
        return;
      case "quit":
        exitPlayer();
        return;
      default:
        return;
    }
  };

  const emitTitleJuice = (event: RuntimeJuiceEvent): void => {
    const sounds = store.getCurrent().system.titleScreen?.sounds;
    // Credits returning to the title uses the authored cancel cue.
    const soundResourceId =
      event === "title-select"
        ? sounds?.cursorSeResourceId
        : event === "title-confirm"
          ? sounds?.confirmSeResourceId
          : event === 'menu-back'
            ? sounds?.cancelSeResourceId
          : undefined;
    emitRuntimeJuice({
      event,
      target: layout.querySelector<HTMLElement>("[data-testid='title-screen']"),
      ...(soundResourceId ? { soundResourceId } : {}),
    });
  };

  // withTransition: 「새 게임」은 설정된 전환 연출(섬광·암전·확대·안개)이 끝난 뒤 게임으로 넘어간다.
  const confirmTitleThen = (callback: () => void, withTransition = false): void => {
    if (titleConfirming) return;
    titleConfirming = true;
    emitTitleJuice("title-confirm");
    const title = layout.querySelector<HTMLElement>("[data-testid='title-screen']");
    const generation = startRun;
    const beginTransition = (): void => {
      if (!shellActive || startRun !== generation) return;
      clearTimeout(titleConfirmTimer);
      title?.removeAttribute('aria-busy');
      title?.querySelector('.title-preparing')?.remove();
      stopTitleBgm();
      // 새 게임 뒤 오프닝이 이어지면 밝은 전환(섬광·안개)은 검게 끝나지 않고 타이틀 그림으로 돌아와 머문다.
      // 그 그림이 오프닝 첫 컷이 보일 때까지 덮개로 남는다(bootRun) — 예전에는 전환 끝의 검은 화면이 첫 컷까지 1.5~2초 이어졌다.
      const transitionSettings = store.getCurrent().system.titleScreen ?? defaultTitleScreenSettings();
      const nextOpening = store.getCurrent().system.opening;
      const holdForOpening = withTransition && !!nextOpening?.enabled && (!nextOpening.entry || nextOpening.entry.mode === 'new-game')
        && nextOpening.scenes.length > 0 && (transitionSettings.transition?.kind === 'flash' || transitionSettings.transition?.kind === 'mist');
      const titleNode = layout.querySelector<HTMLElement>("[data-testid='title-screen']");
      if (holdForOpening) titleNode?.classList.add('rm-title-transition-hold');
      const transitionMs = withTransition ? playTitleTransition(titleNode, transitionSettings) : null;
      titleConfirmTimer = setTimeout(() => {
        titleConfirmTimer = undefined;
        if (!shellActive) return;
        titleConfirming = false;
        callback();
      }, transitionMs ?? TITLE_CONFIRM_JUICE_MS);
    };
    const project = store.getCurrent();
    const first = withTransition && project.system.opening?.enabled ? project.system.opening.scenes[0] : undefined;
    const url = first?.kind === 'image' ? resolveAssetResourceUrl(first.resourceId, { project }) : null;
    if (url) {
      // A fast confirmation or slow network keeps the animated title visible until the first shot is decoded.
      title?.setAttribute('aria-busy', 'true');
      titleConfirmTimer = setTimeout(() => {
        if (shellActive && startRun === generation && title?.isConnected) {
          title.append(el('div', { class: 'title-preparing', text: '이야기를 준비하고 있습니다…', attrs: { role: 'status' } }));
        }
      }, 800);
      void cinematicAssets.prepare(url).catch(() => undefined).then(beginTransition);
    } else beginTransition();
  };

  const exitPlayer = (): void => {
    if (options.onExit) {
      options.onExit();
      return;
    }
    renderTitle({ emitEnterJuice: true });
  };

  // 호스트 "다시 시작": 타이틀을 거치지 않고 진행 상태 없는 런을 다시 띄운다.
  // 이미 활성 PlayScene 이 있고 오프닝을 건너뛰는 일반 재시작이면 WebGL·텍스처를 파괴하지 않고
  // 세션만 갈아 끼우는 Hot Reset 으로 < 50ms 만에 재시작한다.
  const restartRun = (): void => {
    if (!shellActive) return;
    // 활성 오프닝 시네마틱·인계 덮개(opening-map-handoff)·입력/음악 잠금을
    // hot-reset 여부와 무관하게 가장 먼저 해제한다.
    const hadActiveOpening =
      openingController !== null ||
      openingMusicPlayback !== undefined ||
      game?.registry?.get?.("initialPresentationPending") === true ||
      Boolean(layout.querySelector("[data-testid='cinematic-sequence'], [data-testid='opening-map-handoff'], [data-testid='title-hold-cover']"));
    disposeActiveOpeningOverlay();
    const opening = store.getCurrent().system.opening;
    const willPlayOpening =
      !options.startOverride &&
      !options.initialEventTestId &&
      options.shouldPlayOpening?.() !== false &&
      Boolean(opening?.enabled && (!opening.entry || opening.entry.mode === "new-game") && (opening.scenes.length || opening.stage));
    const liveScene = activeScene();
    const hotRestartFn = liveScene && typeof (liveScene as unknown as { hotRestart?: (s: PlaySession) => void }).hotRestart === "function"
      ? (liveScene as unknown as { hotRestart: (s: PlaySession) => void }).hotRestart.bind(liveScene)
      : undefined;
    if (
      options.qaInstrumentation === true &&
      !willPlayOpening &&
      !options.initialEventTestId &&
      game &&
      playSceneBooted &&
      !bootedWithOpeningStage &&
      hotRestartFn &&
      lastBootRequest.safeMode === (options.safeMode === true)
    ) {
      const hotStart = performance.now();
      closeMenu();
      // 오프닝이 도는 동안 뒤에서 부팅된 PlayScene 은 initialPresentationPending=true 로
      // 렌더·업데이트·Esc 메뉴가 잠겨 있다. 오프닝을 건너뛰며 hot-reset 할 때 잠금을 해제한다.
      if (hadActiveOpening || game.registry?.get?.("initialPresentationPending") === true) {
        game.registry.set("initialPresentationPending", false);
      }
      const bootProject = store.getCurrent();
      const freshSession = newSession(effectiveSpawn({ ...(restartSpawn ? { spawn: restartSpawn } : {}) }, bootProject), bootProject);
      const storage = safeLocalStorage();
      if (storage) syncSessionWithDeviceRecords(storage, bootProject, freshSession);
      hotRestartFn(freshSession);
      recordQaBootMetric(performance.now() - hotStart, "hot-reset");
      if (playStage) focusPlayCanvas(playStage);
      return;
    }
    startGame({
      ...(restartSpawn ? { spawn: restartSpawn } : {}),
      eventTestId: options.initialEventTestId ?? "",
      safeMode: options.safeMode === true,
    });
  };

  const returnToTitle = (): void => {
    if (!shellActive) return;
    renderTitle({ emitEnterJuice: true });
  };

  const cleanupInputDeviceTracker = installInputDeviceTracker();
  const unsubscribeInputDevice = subscribeInputDevice((device) => {
    const menu = currentStatusMenu(layout);
    const controls = menu?.querySelector<HTMLElement>(".status-menu-controls");
    if (menu && controls) {
      const mode = menu.dataset.statusMenuScreen === "function" ? "function" : "main";
      const currentProject = store.getCurrent();
      const skin = menuSkinFor(currentProject);
      const dialogueSystem = { ...(resolveDialogueSystem(currentProject) ?? defaultDialogueSystem()), language: runtimeUiLocale(currentProject) };
      const defaultText = statusMenuControls(mode, skin.railColumns, skin.id === "field-list", dialogueSystem, device);
      const adjustText = statusMenuAdjustControls(dialogueSystem, device);
      const wasAdjust = Boolean(controls.dataset.controlsAdjust && controls.textContent === controls.dataset.controlsAdjust);
      controls.textContent = mode === "function" && wasAdjust ? adjustText : defaultText;
      if (mode === "function") {
        controls.dataset.controlsDefault = defaultText;
        controls.dataset.controlsAdjust = adjustText;
      }
    }
    const loadControls = layout.querySelector<HTMLElement>("[data-testid='player-load-controls']");
    if (loadControls) {
      loadControls.textContent = loadPanelControlsHint(loadControls.dataset.fromTitle === "true", device);
    }
  });

  const releaseQaHotReset = options.qaInstrumentation === true ? registerQaHotResetHandler(restartRun) : () => undefined;

  document.addEventListener("keydown", onKeyDown);
  teardownShell = () => {
    shellActive = false;
    releaseQaHotReset();
    cinematicAssets.dispose();
    audioWarmup.dispose();
    document.removeEventListener("keydown", onKeyDown);
    unsubscribeInputDevice();
    cleanupInputDeviceTracker();
    cleanupPointerBlocker();
    cleanupRightClickCancel();
    cleanupTapConfirm();
    cleanupListTap();
    stopGame();
    if (options.trackGlobalGame !== false) clearRememberedChipsetImages();
    audioEngine.setQaInstrumentation(false);
    removeProjectCustomCss(layout);
    clearChildren(layout);
  };
  // 우선순위: 선택-이벤트 테스트(initialSession) → "여기서 테스트"(startOverride)
  //          → 자동 시작(에디터 테스트 플레이 창) → 타이틀.
  if (options.initialSession) {
    startGame({
      session: options.initialSession,
      eventTestId: options.initialEventTestId ?? "",
      safeMode: options.safeMode === true,
    });
  } else if (options.startOverride || options.autoStartRun) {
    startGame({ safeMode: options.safeMode === true });
  } else if (!tryResumeOnLaunch()) {
    playBeforeTitle();
  }
  options.onRunControlsReady?.({ restartRun, returnToTitle });
}

export function teardownPlayer(): void {
  teardownShell?.();
  teardownShell = null;
  delete window.__oprnInput;
  delete (window as Window & { __oprnQa?: unknown }).__oprnQa;
}

function isRuntimeMenuKey(key: string): key is RuntimeMenuKey {
  return isRuntimeMenuKeyBinding(key);
}

async function waitForPlaySceneReady(
  game: Phaser.Game,
  isCurrentRun: () => boolean,
  readyPromise: Promise<void>
): Promise<{ ok: boolean; reason: string }> {
  if (!isCurrentRun()) return { ok: false, reason: "stale-run" };
  const scene = game.scene.getScene("PlayScene");
  // create() 가 끝났으면 scene.sys.settings.status 가 RUNNING 이상.
  if (isPlayScene(scene) && scene.sys?.settings?.status >= 5 /* RUNNING */) {
    return { ok: true, reason: "already-running" };
  }
  return await new Promise((resolve) => {
    let settled = false;
    const finish = (nextReason: string): void => {
      if (settled) return;
      settled = true;
      window.clearInterval(pollTimer);
      window.clearTimeout(timeout);
      game.events.off("playscene-ready", onReady);
      resolve({ ok: nextReason !== "timeout" && nextReason !== "stale-run", reason: nextReason });
    };
    const onReady = (): void => finish("event");
    void readyPromise.then(() => finish("callback"));
    game.events.once("playscene-ready", onReady);
    const pollTimer = window.setInterval(() => {
      if (!isCurrentRun()) {
        finish("stale-run");
        return;
      }
      const current = game.scene.getScene("PlayScene");
      if (isPlayScene(current) && current.sys?.settings?.status >= 5) {
        finish("poll-running");
      }
    }, 50);
    // 대용량 맵 create 가 길어도 오버레이가 영원히 남지 않게 상한.
    const timeout = window.setTimeout(() => finish("timeout"), 30_000);
  });
}

function startTitleBgm(project: ReturnType<typeof store.getCurrent>): void {
  const musicId = project.system.titleScreen?.musicResourceId?.trim();
  if (!musicId) {
    stopTitleBgm();
    return;
  }
  playAudioCommand({ resourceId: musicId, loop: true }, project);
}

/** Stop title BGM (fade). Empty musicResourceId is already silent. */
function stopTitleBgm(): void {
  stopAudioCommand();
}
