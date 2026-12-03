// app/mode.ts
// EDIT/PLAY 모드 상태 + Phaser 게임 인스턴스 + DOM 생명주기.
// 한 번에 하나의 모드만 활성. 전환 시 이전 Phaser 게임 파괴 + 새 씬 부팅.

import type Phaser from "phaser";
import type { Project } from "@/project/types";
import type { PlaySession } from "@/project/session";
import { DbConnectionRequiredError, setDevProjectFactory, store } from "@/project/store";
import { flagshipDemoIdForLocation, prepareDevShowcaseProjectFactory } from "@/editor/devShowcaseProjects";
import { FLAGSHIP_DEMO_LOAD_FAILURE } from "@/editor/flagshipDemoLoader";
import { setAiConfigProvider } from "@/project/editorIdentity";
import { setAiActivityRecorder } from "@/project/tileMetadataDb";
import { loadAiConfig } from "@/ai/llmClient";
import { recordAiActivity, recordAiUiActionBatch } from "@/ai/activityLog";
import { installAiUiEventCapture, setAiUiEventSink } from "@/ai/uiEventLog";
import { PRODUCT_BRAND } from "@/brand";
import { ensurePhaser } from "@/app/phaserRuntime";
import { editorPlayBootDiagnosticSink } from "@/app/editorPlayBootDiagnostics";
import { syncProjectFontTheme } from "@/app/fontTheme";
import { readCanvasSurroundColor } from "@/editor/canvasSurround";
import { preloadRuntimeStyles } from "@/app/runtimeStyles";
import { createPlayGame, type PlayGameBootOptions } from "@/player/createPlayGame";
import { configureEditorGameAccessor } from "@/editor/panels/editorGameSuspension";
import { installEditRenderGate, type EditRenderGateGame } from "@/editor/editRenderGate";
import { importWithRetry } from "@/util/dynamicImport";
import {
  markInitialEditRender,
  markModeSwitch,
  mountPerfMetrics,
} from "@/app/perfMetrics";
import { MAP_EDIT_HISTORY_EVENT } from "@/editor/mapEditHistory";
import { editorState, editorStateChangedOnlyCanvasOverlay, editorStateChangedOnlyPaintPick } from "@/editor/editorState";
import { hasDeepLinkedProject, setEditorWelcomeDismissed, shouldPresentEditorWelcome } from "@/editor/editorWelcome";
import { isForcedWelcomeRehearsal } from "@/editor/automationBootContext";
import { isBlankStartProject } from "@/project/projectBlankness";
import { hasElectronBridge, openFolderHeldByMainProcess, type ElectronRepository } from "@/project/persistence/electronRepository";
import { projectRepository } from "@/project/persistence/repository";
import { revealShellEarly, dismissBootLoader, reportBootStage } from "@/app/bootLoader";
import { bootMark } from "@/util/bootMarks";
import { rememberBootBrief } from "@/app/bootBrief";
import { getAiConnectionStatus } from "@/editor/panels/aiConnectionStatus";
import { START_SCREEN_INTENT_KEY, takeStartPlayRequest } from "@/start/startIntent";

export type Mode = "edit" | "play";

interface AppElements {
  root: HTMLElement;
  topbar: HTMLElement;
  main: HTMLElement;
}

let currentMode: Mode = "edit";
let game: Phaser.Game | null = null;
// startEditGame/startPlayGame 은 await 뒤에 game 을 쓴다. 그 구간에 destroyGame 이나
// 다음 스타터가 끼어들면(콜드 부트 중 모드 토글) 만들어진 게임을 그대로 adopt 해 추적을 잃는다 —
// 고아 EditScene 의 KeyboardManager 가 window keydown 을 계속 받아 Ctrl+Z 가 한 번에
// 두 단계를 되돌렸다. 세대 카운터로 마지막 시작만 살아남게 한다.
let gameGeneration = 0;
let elements: AppElements | null = null;
let modeMounted = false;
let modeRun = 0;
let topbarRefreshQueued = false;
// 2026-08-18 UX 리뷰 P0-1: store.load()가 주소창에 ?project=를 스스로 써 넣으므로
// "사용자가 정말 공유 링크로 들어왔는가"는 로드 전에 캡처해야 한다(환영 화면 억제 버그).
let deepLinkedProjectAtBoot = false;
// 첫 방문 게이트가 공용 데모를 열었는가 — false 면 빈 프로젝트 발급으로 폴백하는 근거.
// 웰컴 억제·안내 토스트는 세션 상태(store.isSharedDemoSession)가 판단하므로
// ?project= 데모 딥링크도 같은 경로를 탄다.

// 현재 모드 조회.
export function getMode(): Mode {
  return currentMode;
}

// 부트스트랩: 최초 한 번 DOM 골격 생성 + store 로드 + 에디터 렌더.
export async function bootApp(root: HTMLElement, demoId = flagshipDemoIdForLocation()): Promise<void> {
  const startedAt = performance.now();
  const topbar = document.createElement("div");
  topbar.className = "topbar";
  const main = document.createElement("div");
  main.className = "main";
  root.append(topbar, main);
  elements = { root, topbar, main };
  mountPerfMetrics(root);
  // Node 환경(테스트)에서는 window가 없으므로 가드 — 브라우저 전용 리스너.
  if (typeof window !== "undefined") {
    window.addEventListener(MAP_EDIT_HISTORY_EVENT, onMapEditHistoryChange);
  }
  // 탑바(레이어/도구 버튼 등)는 editorState를 표시하지만 명시적 핸들러에서만 다시 그려져
  // 팔레트발 자동 레이어 전환 시 상태바와 어긋났다(지우개 버그의 절반). 상태 변경마다
  // 마이크로태스크로 합쳐 갱신한다.
  // 테스트에서 editorState가 부분 목킹될 수 있으므로 함수 존재를 가드.
  if (typeof editorState.subscribe === "function") {
    let lastTopbarState = editorState.get?.();
    editorState.subscribe((state) => {
      const previous = lastTopbarState;
      lastTopbarState = state;
      // 레이어 단추는 menu.ts 가 제자리에서 바꾼다. 타일·붓만 고른 클릭마다 탑바를 통째로
      // 다시 지으면 대형 칩셋 팔레트 클릭이 그만큼 굼떠진다(2026-09-25 실측).
      if (previous && editorStateChangedOnlyPaintPick(previous, state)) return;
      // 선택 사각형·붙여넣기 고스트·클립보드는 탑바가 읽지 않는다. 우클릭 드래그가 pointermove 마다
      // 탑바를 통째로 다시 짓고 있었다(2026-09-28 트레이스: 드래그 10걸음에 스타일 무효화 7건).
      if (previous && editorStateChangedOnlyCanvasOverlay(previous, state)) return;
      // 탑바가 editorState 에서 읽는 것은 레이어 단추의 켜짐뿐이고, 그것은 menu.ts 의 구독이 제자리에서
      // 바꾼다. 맵 전환·레이어 전환마다 탑바 전체를 새로 지어 BODY 아래 스타일 무효화 ~100ms 를 내던 것을
      // 걷는다(2026-09-30 트레이스). 탑바를 다시 그릴 다른 이유(모드·신원·워크스페이스·저장 상태)는 각자의
      // 구독이 따로 맡는다. 편집 모드인데 레이어 단추가 아직 없을 때만 안전망으로 다시 짓는다.
      if (getMode() !== "edit" || document.querySelector('[data-testid="left-layer-switcher"]')) return;
      if (topbarRefreshQueued) return;
      topbarRefreshQueued = true;
      queueMicrotask(() => {
        topbarRefreshQueued = false;
        void renderTopbar();
      });
    });
  }

  try {
    setDevProjectFactory(await prepareDevShowcaseProjectFactory(demoId));
    setAiConfigProvider(loadAiConfig);
    setAiActivityRecorder(recordAiActivity as (input: unknown) => Promise<unknown>);
    // AI 표면의 프론트 액션 수집. 수집기는 순수하게 모으고, «어디로 보낼지» 는 여기서 정한다
    // (setAiActivityRecorder 와 같은 배선 규약). 위임 리스너 1개라 앞으로 추가되는 버튼도 들어온다.
    setAiUiEventSink((events) => {
      void recordAiUiActionBatch(events).catch(() => undefined);
    });
    installAiUiEventCapture();
    deepLinkedProjectAtBoot = hasDeepLinkedProject();
    reportBootStage("project");
    // Electron 에서는 시작 화면이 고른 폴더가 주 프로세스 세션에만 있다. 편집기 문서는 별개
    // 문서라 모듈 상태가 안 넘어오므로 여기서 다시 붙는다 — 안 붙으면 store.load() 가 대상을
    // 못 찾아 DB 연결 설정 화면으로 떨어진다(로컬 폴더 정본인데도).
    if (demoId === null) await attachElectronFolderAtBoot();
    // P6: 온라인 저장이 없다 — 첫 방문에 열 원격 데모 행도, 발급할 행도 없다. 항상 기존 로드 경로다.
    // 새 빌드 첫 실행의 부팅 정규화는 첫 화면 뒤로 미룬다 — 저장·조수 실행은 끝날 때까지 기다린다(store.whenBootNormalized).
    await store.load({ deferBootNormalization: true });
    bootMark("project-loaded");
    rememberBootBrief(store.getCurrent(), getAiConnectionStatus().kind === "ready");
  } catch (error) {
    // 오진 방지(도그푸딩 결함 ②): DB 연결이 정말 필요한 경우와, 연결은 되지만 저장된
    // 프로젝트 데이터가 무결성 검증에 실패한 경우(벽돌)를 구분해 다른 화면을 보여준다.
    if (error instanceof DbConnectionRequiredError) {
      renderDbRequiredScreen(error);
    } else {
      renderLoadFailureScreen(error, demoId !== null);
      console.error("[app] Project load failed before editor boot:", error);
    }
    return;
  }

  // 전투 모델(rm2k3/gen1)을 body[data-battle-model] 로 동기화 — CSS·UI 게이팅 진입점.
  // 로드 직후 1회 반영하고 이후 store 변경(전투 모델 전환 포함)마다 갱신한다.
  syncBattleModelAttribute(store.getCurrent());
  store.subscribe(syncBattleModelAttribute);

  // 자자가 골람 글꼴(system.fonts)을 리생 지점에서 단 한 번 물린다 — 에디터와 런타임이
  // 같은 document 를 공유하므로 루트 변수 하나로 둘 다 덮인다.
  syncProjectFontTheme(store.getCurrent());
  store.subscribe(syncProjectFontTheme);

  reportBootStage("editor");
  // 최초 편집 맵 = 시작 맵.
  await finishEditorBoot(startedAt);
  // 불러오면서 조용히 고친 것이 있으면 알린다(ED5 #4). 조수는 run_lint 의 data.loadRepair 로 같은 값을 읽는다.
  void import("@/editor/panels/loadRepairNotice").then(({ announceLoadRepairs }) => announceLoadRepairs(store.getLoadRepairReport()));
}

/**
 * 시작 화면이 열어 둔 폴더에 편집기 세션을 다시 붙인다. Electron 이 아니거나 열린 폴더가
 * 없으면 null — 그때는 기존 로드 경로(데모/원격)가 그대로 탄다.
 *
 * 왜 필요한가: 시작 화면은 별도 문서(app://oprn/start-screen.html)라 사용자가 고른 폴더가
 * 렌더러 모듈 상태로 넘어오지 않는다. 이 한 줄이 없으면 로컬 정본을 열어 뒀는데도 store.load()
 * 가 대상을 못 찾아 「온라인 저장 설정이 필요합니다」 화면을 띄운다(실측).
 */
async function attachElectronFolderAtBoot(): Promise<string | null> {
  if (!hasElectronBridge()) return null;
  const projectDir = await openFolderHeldByMainProcess();
  if (projectDir === null) return null;
  const repository = projectRepository();
  if (!("open" in repository)) return null;
  await (repository as ElectronRepository).open(projectDir);
  return projectDir;
}

async function finishEditorBoot(startedAt: number): Promise<void> {
  const {
    clearPendingAiBootIntent,
    clearWelcomeIntentBootFlags,
    applyPendingAiBootIntent,
    peekPendingAiBootIntent,
    markWelcomeIntentAppliedThisBoot,
    setPendingAiBootReferenceImages,
    setPendingWelcomePipeline,
    wasWelcomeIntentAppliedThisBoot,
  } = await import("@/editor/aiBootIntent");

  let showBriefing = false;
  // 시작 화면 「플레이」로 연 폴더는 편집 화면을 거치지 않고 바로 플레이한다. 브리핑·인계는 만들기 길이라 묻지 않는다.
  const demoPlayAtBoot = !modeMounted
    && typeof window !== "undefined"
    && new URLSearchParams(window.location.search).get("play") === "1"
    && new URLSearchParams(window.location.search).has("demo");
  // 바로 위 demoPlayAtBoot 처럼 window 가 없는 부팅(헤드리스·노드 테스트)을 견딘다 — 예전에는 여기서 ReferenceError 로 부팅이 멈췄다(ci-full 40165485978, modeTransitions).
  const playAtBoot = demoPlayAtBoot || (!modeMounted && typeof window !== "undefined" && takeStartPlayRequest(window.location, window.history));
  // 데스크톱 시작 화면의 「만들기」로 막 만든 폴더면, 거기서 고른 장르를 채택·저장하고 한 문장을 조수에게 넘긴다.
  // 시작 화면이 이미 「어떤 게임을 만들까요?」를 물었으므로 캔버스 브리핑은 다시 띄우지 않는다.
  const startHandoff = modeMounted ? null : await applyStartScreenHandoffAtBoot();
  // 공용 데모가 열려 있으면(첫 방문 게이트 또는 ?project= 데모 딥링크) 「어떤 게임을
  // 만들까요」 브리핑 대신 데모 안내 토스트가 첫 인상을 맡는다. ?forceWelcome=1 리허설만 예외.
  const sharedDemoOpen = store.isSharedDemoSession();
  const demoHoldsFirstScreen = sharedDemoOpen && !isForcedWelcomeRehearsal();
  // 「어떤 게임을 만들까요? / 빈 맵으로 시작」은 정말 빈 프로젝트에서만 묻는다. 닫음 표시(localStorage)는
  // 출처마다 따로라 새 포트·새 호스트 주소에서는 비어 있다 — 그것만 보면 다 만든 프로젝트 위에도 뜬다.
  // ?forceWelcome=1 리허설은 내용과 무관하게 띄운다(e2e 가 예제 프로젝트 위에서 브리핑을 검증한다).
  const projectIsBlank = isForcedWelcomeRehearsal() || isBlankStartProject(store.getCurrent());

  // Cold-boot briefing only. Re-entry while edit/play shell is live must not overlay.
  if (modeMounted) {
    clearPendingAiBootIntent();
  } else {
    clearWelcomeIntentBootFlags();
    showBriefing = !playAtBoot && !startHandoff && !store.getCurrent().gameDesignBrief && !demoHoldsFirstScreen && projectIsBlank && shouldPresentEditorWelcome({
      modeShellMounted: false,
      deepLinkedProject: deepLinkedProjectAtBoot,
    });
    // Suppress brush/standard coach while the briefing owns the first visit.
    if (showBriefing) markWelcomeIntentAppliedThisBoot();
    if (startHandoff) {
      // 시작 화면을 거친 사용자는 첫 방문 브리핑을 이미 본 셈이다 — 다음 부팅에도 띄우지 않는다.
      setEditorWelcomeDismissed(true);
      if (startHandoff.intent.referenceImages?.length) setPendingAiBootReferenceImages(startHandoff.intent.referenceImages);
      if (startHandoff.intent.heroPhoto) {
        const label = startHandoff.intent.heroPhotoName?.trim() || "주인공";
        if (!store.getCurrent().database.actors[0]?.appearanceId) {
          store.update((draft) => {
            const id = `appearance_${Date.now().toString(36)}`;
            (draft.database.characterAppearances ??= []).push({ id, name: label, description: `${label} (사진 기반 주인공)` });
            const hero = draft.database.actors[0];
            if (hero) hero.appearanceId = id;
          }, { scope: "project", label: "사진 기반 주인공 외형 등록", origin: "system" });
        }
      }
      if (startHandoff.intent.gameDesignBrief) {
        // 프리셋 장르는 셸이 뜬 뒤 인터뷰로 간다(아래). 코치마크가 인터뷰 위에 뜨지 않게 지금 표시한다.
        markWelcomeIntentAppliedThisBoot();
      } else if (startHandoff.prompt) {
        markWelcomeIntentAppliedThisBoot();
        await queueStartScreenSentence(startHandoff, setPendingWelcomePipeline);
      }
    }
  }

  // 브리핑 모듈은 셸 마운트와 **병렬로** 미리 받는다. 셸을 다 그린 뒤에 import 하면 그동안 편집기가
  // 먼저 보였다가 웰컴이 덮는다(2026-09-26 실측: 캔버스 20.3s → 웰컴 23.5s, 최대 7.4s 차이).
  // catch 는 미처리 거부 경고만 막는다 — 실패는 아래 await 에서 그대로 던진다.
  const welcomeModules = showBriefing ? import("@/editor/conceptFeedOverlay") : null;
  void welcomeModules?.catch(() => undefined);

  // 맵 URL 동기화: URL의 ?map= 파라미터로 맵 복원 + 뒤로가기/앞으로가기 설치
  const { restoreMapFromUrl, installMapUrlSync } = await import("@/editor/mapUrlSync");
  installMapUrlSync();
  const restoredFromUrl = restoreMapFromUrl();
  if (!restoredFromUrl) {
    const { focusProjectStartMap } = await import("@/editor/mapSelection");
    focusProjectStartMap();
  }
  // 맵 URL 을 먼저 적은 뒤에 바닥·센티넬을 얹는다. 옆 단추·Alt+←·스와이프가
  // 시작 화면으로 나가지 않게 하고, 옆 단추는 실행 취소/다시 실행으로 쓴다.
  const { installEditorNavigationGuard } = await import("@/editor/editorNavigationGuard");
  installEditorNavigationGuard();

  await renderTopbar();
  // 브리핑이 첫 화면을 맡을 때는 웰컴이 덮을 때까지 로더를 남긴다(아래) — 그 밖에는 셸 DOM 이 붙는 즉시 보인다.
  afterFirstShellDom = !playAtBoot && (!showBriefing || !elements) ? revealShellEarly : null;
  await enterMode(playAtBoot ? "play" : "edit");
  afterFirstShellDom = null;
  bootMark("shell-mounted");
  // 편집기 셸이 그려졌다 — index.html 의 첫 로드 로더를 걷는다. 브리핑이 뜰 때는 웰컴이 마운트된
  // 직후까지 로더를 남겨 편집기가 한순간도 맨몸으로 보이지 않게 한다(아래 openConceptFeedOverlay 직후).
  if (!showBriefing || !elements) dismissBootLoader();

  if (sharedDemoOpen && !showBriefing) {
    const { presentSharedDemoIntro } = await import("@/editor/sharedDemoIntro");
    presentSharedDemoIntro();
  }

  if (showBriefing && elements) {
    // 첫 부팅 환영 = 새 게임 컨셉 피드(덮는 창). 컨셉을 고르면 지금 열린 빈 프로젝트에 확정 기획이 심기고,
    // 바로 아래 prepareProjectInterviewStartup 이 저장·첫 구간 뼈대·팀 첫 생성을 넘긴다.
    // 모듈 로드가 실패하면 로더가 영영 덮지 않도록 걷고 나서 던진다.
    const { openConceptFeedOverlay } = await welcomeModules!.catch((error: unknown) => {
      dismissBootLoader();
      throw error;
    });
    const outcome = openConceptFeedOverlay("welcome");
    // 창은 동기로 붙는다 — 로더 페이드아웃이 창 위로 겹쳐 빠지므로 편집기가 맨몸으로 비치지 않는다.
    dismissBootLoader();
    const result = await outcome;
    if (result === "made") clearWelcomeIntentBootFlags();
    else {
      setEditorWelcomeDismissed(true);
      clearWelcomeIntentBootFlags();
    }
  }

  if (store.getCurrent().gameDesignBrief?.generationPending) {
    const { prepareProjectInterviewStartup } = await import("@/editor/projectInterviewStartup");
    await prepareProjectInterviewStartup();
  }
  const hadWelcomeIntent =
    wasWelcomeIntentAppliedThisBoot()
    || peekPendingAiBootIntent() !== null;
  if (hadWelcomeIntent) {
    const { ensureGuestIdentityForAiSurface } = await import("@/editor/teamWorkflowUi");
    ensureGuestIdentityForAiSurface(() => void renderTopbar());
    applyPendingAiBootIntent();
  } else {
    const { openLoginModalIfNeeded } = await import("@/editor/teamWorkflowUi");
    openLoginModalIfNeeded(() => void renderTopbar());
  }
  markInitialEditRender(startedAt);
  // 데스크톱 시작 화면의 최근 목록 카드 그림(cover.jpg). 브리지에 saveCover 가 있을 때만 모듈을 받는다.
  if (typeof window !== "undefined" && window.oprn?.project.saveCover) {
    void import("@/editor/projectCover").then(({ installProjectCoverCapture }) => installProjectCoverCapture()).catch(() => undefined);
  }
}

/** 시작 화면의 한 문장을 조수 파이프라인에 싣는다. AI 가 없으면 입력창에 담기만 하고 알린다. */
async function queueStartScreenSentence(
  handoff: import("@/editor/startScreenHandoff").StartScreenHandoff,
  setPendingWelcomePipeline: typeof import("@/editor/aiBootIntent").setPendingWelcomePipeline,
): Promise<void> {
  if (!handoff.prompt) return;
  setPendingWelcomePipeline({
    prompt: handoff.prompt,
    ...(handoff.displayText ? { displayText: handoff.displayText } : {}),
    autoSend: handoff.autoSend,
    source: "free-text",
  });
  if (!handoff.autoSend) {
    const { toast } = await import("@/util/toast");
    toast("적어 둔 한 문장을 조수 입력창에 담았습니다. AI 연결 후 보낼 수 있습니다.", "info");
  }
}

/** 시작 화면 인계가 남아 있을 때만 장르 씨앗 모듈을 받는다. 실패하면 알리고 빈 프로젝트로 계속한다. */
async function applyStartScreenHandoffAtBoot(): Promise<import("@/editor/startScreenHandoff").StartScreenHandoff | null> {
  let pending = false;
  try {
    pending = typeof window !== "undefined" && window.sessionStorage?.getItem(START_SCREEN_INTENT_KEY) != null;
  } catch {
    pending = false;
  }
  if (!pending) return null;
  try {
    const { applyStartScreenHandoff } = await import("@/editor/startScreenHandoff");
    return await applyStartScreenHandoff();
  } catch (error) {
    console.error("[start] 시작 화면 선택을 적용하지 못했습니다:", error);
    const { toast } = await import("@/util/toast");
    toast("고른 장르를 적용하지 못해 빈 프로젝트로 열었습니다. 프로젝트 메뉴에서 다시 고를 수 있습니다.", "error");
    return null;
  }
}

/** Shared edit/play shell mount flag — cold-boot welcome gate uses this (not edit-only). */
export function isModeShellMounted(): boolean {
  return modeMounted;
}

function renderDbRequiredScreen(_error: unknown): void {
  bootMark("failed-db-required");
  dismissBootLoader();
  if (!elements) return;
  elements.topbar.textContent = PRODUCT_BRAND;
  while (elements.main.firstChild) {
    elements.main.removeChild(elements.main.firstChild);
  }
  const panel = document.createElement("section");
  panel.className = "db-required-panel db-required-hero";
  panel.dataset.testid = "db-required-panel";

  const hero = document.createElement("div");
  hero.className = "db-required-hero-art";
  hero.dataset.testid = "db-required-hero";
  const heroImg = document.createElement("img");
  heroImg.className = "db-required-hero-image";
  heroImg.src = "/assets/generated/title/oprn-boot-hero.jpg";
  heroImg.alt = PRODUCT_BRAND;
  heroImg.decoding = "async";
  // 생성 히어로 로드 실패 시 기존 타이틀 아트로 폴백
  heroImg.addEventListener("error", () => {
    if (heroImg.dataset.fallback === "1") return;
    heroImg.dataset.fallback = "1";
    heroImg.src = "/assets/generated/title/oprn-title-bright-v2.png";
  });
  hero.append(heroImg);

  const copy = document.createElement("div");
  copy.className = "db-required-copy";
  const kicker = document.createElement("p");
  kicker.className = "db-required-kicker";
  kicker.textContent = PRODUCT_BRAND;
  const title = document.createElement("h1");
  title.textContent = "세계를 설계하고, 바로 플레이하세요";
  const body = document.createElement("p");
  body.textContent = "저장된 작업을 선택하면 편집기가 열립니다. 온라인 저장과 연결은 자동으로 처리됩니다.";
  const chips = document.createElement("ul");
  chips.className = "db-required-chips";
  for (const label of ["맵·이벤트 편집", "AI 어시스턴트", "자동 저장"]) {
    const li = document.createElement("li");
    li.textContent = label;
    chips.append(li);
  }
  const action = document.createElement("button");
  action.type = "button";
  action.className = "btn primary";
  action.dataset.testid = "db-required-open-settings";
  action.textContent = "작업 선택하기";
  action.addEventListener("click", () => openRequiredDbSettings());
  copy.append(kicker, title, body, chips, action);

  panel.append(hero, copy);
  elements.main.append(panel);
  openRequiredDbSettings();
}

function openRequiredDbSettings(): void {
  if (hasElectronBridge()) {
    void import("@/editor/projectFolderActions").then(async ({ openProjectFolder }) => {
      if (await openProjectFolder()) window.location.reload();
    });
    return;
  }
  // 웹 preview(mdc-server:9888)에는 폴더 브리지가 없다. 조용히 return 하면
  // 「작업 선택하기」가 죽은 버튼이 된다. 빈 로컬 세션으로 편집기를 연다.
  const url = new URL(window.location.href);
  if (!url.searchParams.has("blankProject")) url.searchParams.set("blankProject", "1");
  window.location.assign(url.toString());
}

// 프로젝트 로드 실패(데이터 무결성 오류) 화면 — 빈 패널 대신 db-required-hero 레이아웃을 쓴다.
// 사용자가 지적한 "허접한 첫 장면"(https://127.0.0.1:9888 의 텅 빈 패널)을 히어로로 승격.
function renderLoadFailureScreen(_error: unknown, demo = false): void {
  bootMark("failed-project");
  dismissBootLoader();
  if (!elements) return;
  elements.topbar.textContent = `${PRODUCT_BRAND} - 작업을 불러올 수 없음`;
  while (elements.main.firstChild) {
    elements.main.removeChild(elements.main.firstChild);
  }
  const panel = document.createElement("section");
  panel.className = "db-required-panel db-required-hero project-load-error-panel";
  panel.dataset.testid = "project-load-error-panel";

  const hero = document.createElement("div");
  hero.className = "db-required-hero-art";
  hero.dataset.testid = "db-required-hero";
  const heroImg = document.createElement("img");
  heroImg.className = "db-required-hero-image";
  heroImg.src = "/assets/generated/title/oprn-boot-hero.jpg";
  heroImg.alt = PRODUCT_BRAND;
  heroImg.decoding = "async";
  heroImg.addEventListener("error", () => {
    if (heroImg.dataset.fallback === "1") return;
    heroImg.dataset.fallback = "1";
    heroImg.src = "/assets/generated/title/oprn-title-bright-v2.png";
  });
  hero.append(heroImg);

  const copy = document.createElement("div");
  copy.className = "db-required-copy";
  const kicker = document.createElement("p");
  kicker.className = "db-required-kicker";
  kicker.textContent = PRODUCT_BRAND;
  const title = document.createElement("h1");
  if (demo) {
    title.textContent = FLAGSHIP_DEMO_LOAD_FAILURE;
    const back = document.createElement("a");
    back.className = "btn primary";
    back.href = "/start-screen.html#builtin";
    back.textContent = "예제 목록으로 돌아가기";
    copy.append(kicker, title, back);
    panel.append(hero, copy);
    elements.main.append(panel);
    return;
  }
  title.textContent = "저장된 작업을 바로 열 수 없습니다";
  const body = document.createElement("p");
  body.textContent = "기존 저장본은 그대로 두고 새 작업으로 임시 시작할 수 있습니다.";
  const detail = document.createElement("details");
  detail.className = "project-load-error-details";
  detail.dataset.testid = "project-load-error-details";
  const detailSummary = document.createElement("summary");
  detailSummary.textContent = "해결 방법";
  const detailMessage = document.createElement("p");
  detailMessage.className = "project-load-error-message";
  detailMessage.dataset.testid = "project-load-error-message";
  detailMessage.textContent = "저장본을 다시 불러오거나 임시 작업으로 시작하세요. 기존 온라인 저장본은 바뀌지 않습니다.";
  detail.append(detailSummary, detailMessage);

  const chips = document.createElement("ul");
  chips.className = "db-required-chips";
  for (const label of ["새 프로젝트", "온라인 저장"]) {
    const li = document.createElement("li");
    li.textContent = label;
    chips.append(li);
  }

  const actions = document.createElement("div");
  actions.className = "project-load-error-actions";

  const blank = document.createElement("button");
  blank.type = "button";
  blank.className = "btn primary";
  blank.dataset.testid = "load-error-start-blank";
  blank.textContent = "새 작업으로 시작";
  blank.title = "기존 저장본을 바꾸지 않고 빈 작업을 엽니다.";
  blank.addEventListener("click", () => {
    void import("@/project/defaults").then(async ({ createStarterBlankProject }) => {
      await store.loadFallbackProject(createStarterBlankProject());
      await finishEditorBoot(performance.now());
    });
  });
  actions.append(blank);

  const retry = document.createElement("button");
  retry.type = "button";
  retry.className = "btn";
  retry.dataset.testid = "load-error-retry";
  retry.textContent = "저장본 다시 불러오기";
  retry.addEventListener("click", () => {
    retry.disabled = true;
    void store.load()
      .then(() => finishEditorBoot(performance.now()))
      .catch((cause: unknown) => {
        retry.disabled = false;
        if (cause instanceof DbConnectionRequiredError) renderDbRequiredScreen(cause);
        else renderLoadFailureScreen(cause);
      });
  });
  actions.append(retry);

  void import("@/project/devProjectPersistence").then(({ hasDevProjectOverride, discardDevProjectOverride }) => {
    if (!hasDevProjectOverride()) return;
    const discard = document.createElement("button");
    discard.type = "button";
    discard.className = "btn";
    discard.dataset.testid = "load-error-discard-local";
    discard.textContent = "이 기기의 임시 사본을 지우고 새로 시작";
    discard.addEventListener("click", () => {
      discardDevProjectOverride();
      window.location.reload();
    });
    actions.append(discard);
  });

  const openDb = document.createElement("button");
  openDb.type = "button";
  openDb.className = "btn";
  openDb.dataset.testid = "load-error-open-db";
  openDb.textContent = "저장된 작업 선택";
  openDb.addEventListener("click", () => {
    void import("@/editor/projectFolderActions").then(async ({ openProjectFolder }) => {
      if (await openProjectFolder()) window.location.reload();
    });
  });
  actions.append(openDb);

  copy.append(kicker, title, body, chips, actions, detail);
  panel.append(hero, copy);
  elements.main.append(panel);
}

// 모드 진입. 이전 모드 정리 후 새 모드 부팅.
/** 첫 부팅에서 편집기 셸 DOM 이 붙은 직전에 한 번 부를 것(finishEditorBoot 가 건다). */
let afterFirstShellDom: (() => void) | null = null;

export async function enterMode(mode: Mode): Promise<void> {
  const run = ++modeRun;
  if (mode === currentMode && modeMounted && elements?.main.firstChild) return;

  const startedAt = performance.now();
  // 이전 모드 teardown(게임 destroy + 구독 해제).
  if (modeMounted && currentMode === "edit") {
    const { teardownEditor } = await import("@/editor/panels/editor");
    if (run !== modeRun) return;
    teardownEditor();
  } else if (modeMounted) {
    const { teardownPlayer } = await import("@/player/player");
    const { stopAllAudio } = await import("@/player/audio");
    if (run !== modeRun) return;
    teardownPlayer();
    // 에디터 복귀 시 재생 중인 BGM/SE 를 확실히 정지(씬 teardown 누락 대비).
    stopAllAudio();
  }
  modeMounted = false;

  currentMode = mode;
  if (!elements) return;

  // 메인 영역 초기화.
  while (elements.main.firstChild) {
    elements.main.removeChild(elements.main.firstChild);
  }

  if (mode === "edit") {
    const { renderEditor } = await import("@/editor/panels/editor");
    if (run !== modeRun) return;
    renderEditor(elements.main);
    // 첫 부팅: 셸 DOM 이 붙었다 — 맵 판(Phaser 기동·텍스처)을 기다리지 않고 셸을 먼저 보인다(finishEditorBoot 가 건다).
    const reveal = afterFirstShellDom;
    afterFirstShellDom = null;
    reveal?.();
  } else {
    const [{ renderPlayer }, { isTouchDevice }, { isEmeraldMonsterStyle }] = await Promise.all([
      import("@/player/player"),
      import("@/player/touchPad"),
      import("@/project/emeraldMonsterStyle"),
      preloadRuntimeStyles(),
    ]);
    if (run !== modeRun) return;
    // Editor play mode is an authoring surface, not the shipped export player: QA
    // instrumentation stays on so debug hooks/state mirrors remain available here.
    const activeProject = store.getCurrent();
    renderPlayer(elements.main, {
      qaInstrumentation: true,
      pointerInput: isEmeraldMonsterStyle(activeProject),
      touchInput: isTouchDevice(),
      diagnosticSink: editorPlayBootDiagnosticSink,
    });
  }
  modeMounted = true;

  // 탑바 갱신(모드 배지/버튼). 대기 중에 모드가 다시 바뀌었으면 이전 런이 덮지 않는다.
  await renderTopbar();
  if (run !== modeRun) return;
  markModeSwitch(startedAt);
}

// ── Phaser 게임 팩토리 (외부에서 모드별로 호출) ──
// roundPixels: 픽셀 아트 흐림 방지. pixelArt 모드로 부드러운 보간 끔.
export async function startEditGame(parent: HTMLElement): Promise<Phaser.Game> {
  const generation = ++gameGeneration;
  const PhaserRuntime = await ensurePhaser();
  const { EditScene } = await importWithRetry(() => import("@/editor/EditScene"));
  const next = new PhaserRuntime.Game({
    type: PhaserRuntime.AUTO,
    parent,
    backgroundColor: readCanvasSurroundColor(),
    roundPixels: true,
    antialias: false,
    pixelArt: true,
    scale: {
      // RESIZE: 부모(.phaser-container / scroll-shell) 크기에 맞춰 버퍼를 키운다.
      // NONE + 초기 800×600만 쓰면 레이아웃 전에 fit이 실패하면 작은 캔버스가 남는다.
      mode: PhaserRuntime.Scale.RESIZE,
      width: 800,
      height: 600,
      parent,
      autoCenter: PhaserRuntime.Scale.NO_CENTER,
    },
    scene: [EditScene],
  });
  if (generation !== gameGeneration) {
    // 생성 도중 destroyGame/새 시작이 스쳤다 — 입양하면 추적 밖 게임이 영구히 키를 먹는다.
    next.destroy(true);
    return next;
  }
  const CoreEvents = PhaserRuntime.Core.Events;
  installEditRenderGate(next as unknown as EditRenderGateGame, {
    PRE_STEP: CoreEvents.PRE_STEP,
    STEP: CoreEvents.STEP,
    POST_STEP: CoreEvents.POST_STEP,
    PRE_RENDER: CoreEvents.PRE_RENDER,
    POST_RENDER: CoreEvents.POST_RENDER,
    DESTROY: CoreEvents.DESTROY,
    VISIBLE: CoreEvents.VISIBLE,
    RESUME: CoreEvents.RESUME,
    // 시험용 가짜 Phaser 에는 Scale.Events 가 없을 수 있다 — 없으면 게이트가 크기 보정을 걸지 않는다.
    SCALE_RESIZE: PhaserRuntime.Scale.Events?.RESIZE,
  });
  game?.destroy(true);
  game = next;
  return next;
}

export type StartPlayGameOptions = PlayGameBootOptions & {
  readonly trackGlobalGame?: boolean;
};

export async function startPlayGame(
  parent: HTMLElement,
  initialSession?: PlaySession,
  options: StartPlayGameOptions = {}
): Promise<Phaser.Game> {
  const tracked = options.trackGlobalGame !== false;
  const generation = tracked ? ++gameGeneration : 0;
  const nextGame = await createPlayGame(parent, initialSession, options);
  if (!tracked) return nextGame;
  if (generation !== gameGeneration) {
    // startEditGame 과 같은 함정: 부트 도중 슬롯이 비었으면 이 게임은 고아가 된다.
    nextGame.destroy(true);
    return nextGame;
  }
  game?.destroy(true);
  game = nextGame;
  return nextGame;
}

export function getGame(): Phaser.Game | null {
  return game;
}

// 테스트 플레이 창이 뒤의 편집기 게임을 잠재울 수 있게 접근자를 준다(editorGameSuspension 주석).
configureEditorGameAccessor(() => game);

export function destroyGame(): void {
  ++gameGeneration;
  if (game) {
    game.destroy(true);
    game = null;
  }
}

// 현재 프로젝트(편의 접근).
export function currentProject(): Project {
  return store.getCurrent();
}

// 전투 모델(rm2k3/gen1)을 body 의 data-battle-model 속성으로 노출한다.
// CSS·UI 컴포넌트가 Gen1 전용 동작을 게이트할 때 이 속성을 읽는다.
// rm2k3(기본/생략) 또는 gen1. Node 테스트 환경(document 미존재)에서는 no-op.
export function syncBattleModelAttribute(project: Project): void {
  if (typeof document === "undefined") return;
  const value = project.system.battleModel ?? "rm2k3";
  // Skip redundant body attribute writes — setAttribute on <body> triggers a full-document style invalidation.
  if (document.body.getAttribute("data-battle-model") !== value) {
    document.body.setAttribute("data-battle-model", value);
  }
}

// 모드 전환 토글.
export function toggleMode(): void {
  void enterMode(currentMode === "edit" ? "play" : "edit");
}

async function renderTopbar(): Promise<void> {
  if (!elements) return;
  const { renderTopbar: render } = await import("@/editor/panels/menu");
  render(elements.topbar);
}

// 워크스페이스 구성 변화는 탑바를 다시 그린다 — 패널 메뉴의 체크 상태가 여기서 나온다.
void import("@/editor/workspace/workspaceStore").then(({ subscribeWorkspace }) => {
  subscribeWorkspace(() => {
    void renderTopbar();
  });
});

function onMapEditHistoryChange(): void {
  void renderTopbar();
}
