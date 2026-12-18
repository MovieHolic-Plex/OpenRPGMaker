import "@/player/player.css";
// Standalone legacy migration only; community boot never scans global save storage.
import "@/player/exportStorageBoot";
import { installVitePreloadRecovery } from "@/app/moduleLoadRecovery";
import { syncProjectFontTheme } from "@/app/fontTheme";

installVitePreloadRecovery();
// 번들 타일셋 정의 JSON(칩셋 하나에 최대 12MB)도 첫 화면 파일처럼 멈춤 감시로 받는다 — 한 연결이 20~60초 서는 엣지에서
// 불러오기 화면이 그대로 멈추지 않게(scenePreload.ts readWithStallGuard: 12초 무바이트면 다시 받기).
setBundledJsonReader(async (url, onBytes) => {
  const blob = await fetchBlobWithRetry(url, "high", onBytes);
  if (!blob) throw new Error(`번들 자료를 받지 못했습니다: ${url}`);
  return blob.text();
});
import { PRODUCT_BRAND } from "@/brand";
import { deserialize, deserializeParsed } from "@/project/io";
import { withLazyBundledTilesets } from "@/project/bundledTilesetDiff";
import { preloadBundledTilesetDefinitions } from "@/project/defaults/defaultAssets";
import {
  bundledJsonKeysForProject,
  preloadBundledJson,
  preloadBundledJsonForProject,
  preloadBundledLookJson,
  setBundledJsonReader,
  type BundledJsonProgress,
} from "@/project/defaults/bundledJson";
import { OPRN_EXTENSION } from "@/project/package";
import { isFlagshipDemoId, type FlagshipDemoId } from "@/project/flagship/types";
import { translateProjectContent } from "@/project/localization";
import type { Project } from "@/project/types";
import { renderPlayer } from "@/player/player";
import { runtimeUiLocale } from "@/player/runtimeUiStrings";
import { renderOprnGameFilePicker } from "@/player/oprnGameFilePicker";
import { readStandalonePayload } from "@/player/standalonePayload";
import { adoptLegacyExportSaves, setSaveSlotStorageNamespace } from "@/player/saveSlots";
import { setExportedProject } from "@/player/exportProjectStoreShim";
import {
  resolveExportSaveNamespace,
  resolveCommunitySaveScope,
  type ExportProjectSource,
} from "@/player/exportSaveNamespace";
import { hostExitReturnUrl, parseHostBridge, type HostBridge } from "@/player/hostBridge";
import {
  hydrateSavesFromDesktopHost,
  installDesktopShellBridge,
  quitDesktopPlayer,
  type DesktopShellBootConfig,
} from "@/player/desktopShellBridge";
import { getAudioEngine, stopAllAudio } from "@/player/audio";
import { fetchTextWithProgress, mountBootLoader, readLoadingInfo, type BootLoader } from "@/player/bootLoader";
import { backgroundUrls, enableScenePreload, fetchBlobWithRetry, firstPlayableUrls, preloadUrls } from "@/player/scenePreload";
import { registerAssetAliases, registerExportAssetBase } from "@/assets/inlineAssetStore";
import { exportAssetBaseFor } from "@/player/exportAssetBase";
import { dropOtherVersionPackCaches, loadPacks, startPackServiceWorker, type PreloadPack } from "@/player/preloadPacks";
import { rebaseRuntimeCssAssetUrls } from "@/player/rebaseCssAssetUrls";
import { installExportUploadedAssets } from './exportUploadedAssets';
import { warmPlayGameRuntime } from "@/player/createPlayGame";
import { preloadScriptEngine, projectUsesScripts } from "@/player/script/engine";
import { repairFaceMatches } from "@/project/faceMatchRepair";
import { installFocusGuard } from "@/player/focusGuard";
import { isEmeraldMonsterStyle } from "@/project/emeraldMonsterStyle";
import { isTouchDevice, rememberTouchInput, rememberedTouchInput } from "@/player/touchPad";
import type { ActionCombatRuntimeResult } from "@/testing/actionCombatProof";
import {
  askContinueFromOlderVersion,
  continueFromOlderVersion,
  declineOlderVersion,
  parseStoreGameBoot,
  renderStoreEmbedBlocked,
  shouldOfferContinue,
  storeGameEmbedderAllowed,
  storeGameSaveNamespace,
  type StoreGameBoot,
} from "@/player/storeGameHost";
import { prepareStoreCloud, startStoreCloudSync } from "@/player/storeCloudSync";
import { setSavePublication } from "@/player/savePublication";

const app = document.getElementById("app");
if (!app) {
  throw new Error("#app 요소를 찾을 수 없습니다.");
}

interface OpenRpgBootConfig {
  readonly projectUrl?: string;
  readonly saveNamespace?: string;
  /** Private export-QA capability; omitted by all production host shells. */
  readonly qaInstrumentation?: boolean;
  readonly actionCombatProbe?: { readonly runId: string; readonly mapId: string };
  /** Private runtime-QA checkpoint (scripts/qa/runtime/checkpoints). Ignored unless qaInstrumentation is true. */
  readonly qaCheckpoint?: unknown;
  /**
   * Private runtime-QA: on the dev server, read `?demo=` from this baked play.json instead of building the demo in the page.
   * Ignored unless qaInstrumentation is true, and only read in dev (production always reads demos/<id>.play.json).
   */
  readonly qaDemoUrl?: string;
  // 호스트 주입값은 신뢰하지 않는다 — hostBridge.parseHostBridge 가 방어적으로 파싱한다.
  readonly returnUrl?: unknown;
  readonly hostFeatures?: unknown;
  readonly desktopShell?: DesktopShellBootConfig;
  /** 스토어에서 바로 플레이하는 판본(storeGameHost.ts). 판본별 세이브·품는 곳 확인·이어서 하기. */
  readonly storeGame?: unknown;
  /** "auto": 터치 기기에서 가상 패드를 붙인다(스토어 웹 게임). */
  readonly touchControls?: unknown;
}

function readBootConfig(): OpenRpgBootConfig {
  const config = (window as unknown as { __OPENRPG_BOOT__?: OpenRpgBootConfig }).__OPENRPG_BOOT__;
  return config ?? {};
}

installFocusGuard(app);
installTouchUpgrade();
void bootExportedPlayer(app);

/**
 * 키보드 전용으로 열렸는데 손가락 터치가 들어오면(펜 디지타이저 때문에 정밀 포인터로 보고한 폴드 등),
 * 「이 기기는 터치」라고 기억하고 한 번 다시 연다. 키보드 전용 화면은 모든 누름을 막아 폰에서 아무것도 못 한다.
 */
function installTouchUpgrade(): void {
  // 이미 승격을 기억했으면(=isTouchDevice 가 참) 다시 읽지 않는다 — 한 번만 다시 연다.
  if (isTouchDevice() || rememberedTouchInput()) return;
  const onTouch = (event: TouchEvent | PointerEvent): void => {
    if ("pointerType" in event && event.pointerType !== "touch") return;
    window.removeEventListener("touchstart", onTouch, true);
    window.removeEventListener("pointerdown", onTouch, true);
    rememberTouchInput();
    window.location.reload();
  };
  window.addEventListener("touchstart", onTouch, { capture: true, passive: true });
  window.addEventListener("pointerdown", onTouch, { capture: true, passive: true });
}

async function bootExportedPlayer(root: HTMLElement): Promise<void> {
  // Phaser·PlayScene 청크는 project.json 에 의존하지 않으므로 부팅 첫 시점에 병렬로 미리 받는다.
  void warmPlayGameRuntime().catch(() => undefined);
  const boot = await withDevCheckpointParam(readBootConfig());
  const storeGame = parseStoreGameBoot(boot.storeGame);
  if (storeGame && !storeGameEmbedderAllowed(storeGame)) {
    renderStoreEmbedBlocked(root, storeGame);
    return;
  }
  // 스토어 play 화면이 품었으면 클라우드 세이브 다리에 인사하고(로그인했으면 목록도) 프로젝트를 받는 동안 미리 받아 둔다.
  if (storeGame) prepareStoreCloud(storeGame);
  // The private editor probe and any hosted build (player under /export-player/) read public game
  // resources from the editor host, one directory above that bundle — see exportAssetBase.ts.
  const probeAssets = boot.qaInstrumentation === true && boot.actionCombatProbe !== undefined;
  const assetBase = exportAssetBaseFor(document.baseURI, { editorProbe: probeAssets });
  registerExportAssetBase(assetBase);
  rebaseRuntimeCssAssetUrls(assetBase);
  const rawDemoParam = new URLSearchParams(window.location.search).get("demo");
  const demoParam = rawDemoParam === "fallen-star" ? "chrono-bell" : rawDemoParam === "astra-horizon" ? "emerald-crown" : rawDemoParam;
  if (isFlagshipDemoId(demoParam)) {
    const loader = mountBootLoader(root, { title: document.title });
    const demo = await loadFlagshipDemo(demoParam, assetBase, (bytes) => loader.projectProgress(bytes), devQaDemoUrl(boot), (done, total, bytes) => loader.definitionsProgress(done, total, bytes));
    if (!demo.ok) { loader.remove(); renderBootError(root, demo.message); return; }
    loader.setInfo({ title: demo.project.meta.title });
    await prepareFirstScreen(loader, demo.project, autoStartFor(boot));
    void startPlayer(root, boot, demo.project, "bundled", loader);
    return;
  }
  // 단일 HTML 로 내보낸 게임: 프로젝트도 에셋도 이 문서 안에 있다. fetch 가 막히는 file:// 에서
  // 돌아야 하므로 네트워크를 타는 아래 경로보다 **먼저** 본다.
  const standalone = readStandalonePayload();
  if (standalone) {
    void startPlayer(root, boot, deserialize(standalone.projectJson), "opened-file");
    return;
  }
  if (new URLSearchParams(window.location.search).has("open")) {
    openGameFilePicker(root, boot, "");
    return;
  }
  // 웹 판본: 그림·소리보다 화면이 먼저 뜨지 않게, 타이틀과 첫 맵이 쓰는 파일을 다 받은 뒤 「시작하기」로 연다(bootLoader.ts).
  const loader = mountBootLoader(root, { title: storeGame?.title ?? "" });
  const projectUrl = new URL(boot.projectUrl ?? "project.json", window.location.href);
  const loadingInfo = readLoadingInfo(projectUrl).then((info) => { loader.setInfo(storeGame ? { ...info, title: storeGame.title } : info); return info; });
  const bundled = await loadBundledProject(projectUrl, (bytes) => loader.projectProgress(bytes), (done, total, bytes) => loader.definitionsProgress(done, total, bytes));
  if (!bundled.ok) {
    loader.remove();
    openGameFilePicker(root, boot, bundled.message);
    return;
  }
  if (storeGame) {
    loader.root.style.visibility = "hidden";
    await offerOlderVersionSave(root, storeGame);
    loader.root.style.visibility = "";
  }
  // 판본이 원본 대신 실은 파일(큰 WAV → MP3 등). 주소를 하나라도 만들기 전에 건다.
  registerAssetAliases((await loadingInfo).aliases);
  await prepareFirstScreen(loader, bundled.project, autoStartFor(boot));
  void startPlayer(root, boot, bundled.project, "bundled", loader);
}

function autoStartFor(boot: OpenRpgBootConfig): boolean {
  return boot.qaInstrumentation === true || boot.desktopShell !== undefined;
}

/**
 * 타이틀·오프닝·첫 맵이 쓰는 파일(scenePreload.firstPlayableUrls)과 글꼴을 다 받고 「시작하기」를 기다린다.
 * 누르는 순간 소리 잠금을 푼다(그 입력이 사용자 제스처다). 나머지 파일은 시작한 뒤 뒤에서 받는다.
 */
async function prepareFirstScreen(loader: BootLoader, project: Project, autoStart: boolean): Promise<void> {
  enableScenePreload();
  // 올린 그림(ref)의 주소는 해석기가 있어야 나온다 — 목록을 만들기 전에 붙인다(startPlayer 도 다시 부른다).
  installExportUploadedAssets(project);
  const urls = firstPlayableUrls(project);
  // 판본의 파일 목록과 그림 묶음. 묶음이 있으면 서비스 워커를 지금 켜 둔다(시작할 때쯤 이 문서를 맡는다).
  const versionBase = new URL("./", window.location.href);
  const plan = readPreloadPlan(versionBase);
  const packsReady = plan.then((p) => (p.packs.length > 0 ? startPackServiceWorker(versionBase) : false));
  const fonts = typeof document.fonts?.forEach === "function" ? [...document.fonts] : [];
  let fontsDone = 0;
  let last = { doneFiles: 0, totalFiles: urls.length, bytes: 0 };
  const report = (): void => loader.filesProgress(last.doneFiles + fontsDone, last.totalFiles + fonts.length, last.bytes);
  await Promise.all([
    preloadUrls(urls, { concurrency: 12, priority: "high", retainAudio: true, onProgress: (progress) => { last = progress; report(); } }),
    ...fonts.map((face) => face.load().catch(() => undefined).finally(() => { fontsDone += 1; report(); })),
    // 엔진 코드(Phaser·PlayScene 조각)도 시작 전에 받아 둔다 — 「새 게임」 뒤 기다림을 없앤다.
    warmPlayGameRuntime().catch(() => undefined),
    // Script sandbox (QuickJS wasm) — only for games that use `script` commands.
    projectUsesScripts(project) ? preloadScriptEngine().catch(() => undefined) : undefined,
  ]);
  // QA 계측 부팅·데스크톱 셸(자동 재생 제한 없음)은 누르기를 기다리지 않는다.
  if (!autoStart) await loader.waitForStart();
  document.documentElement.dataset.preloadStartedAt = String(Math.round(performance.now()));
  // 사용자 입력 안에서 소리 잠금을 푼다 — 타이틀 BGM 이 기다림 없이 처음부터 나온다.
  getAudioEngine().unlock();
  // 불러오는 화면은 여기서 걷지 않는다 — 플레이어가 첫 화면을 그리면(onFirstScreen) 걷는다. 그 사이 엔진 기동의
  // 검은 «• • •»·두 번째 로딩 카드가 비쳤다(2026-10-26 첫사랑 op5: 시작 전 4초 검은 화면).
  // 시작한 뒤: 가까운 맵부터 나머지를 낮은 우선순위로 받는다(맵 이동 때 기다림을 줄인다).
  // backgroundUrls 계산도 클릭 직후 메인 스레드를 막지 않도록 지연 타이머 안에서 수행한다.
  setTimeout(() => {
    // QA 가 «뒤에서 받은 것» 과 «화면이 늦게 부른 것» 을 가르는 기준 시각(측정용, 비밀 아님).
    document.documentElement.dataset.preloadBackgroundAt = String(Math.round(performance.now()));
    void (async () => {
      const background = backgroundUrls(project, project.startMapId);
      // 판본의 파일 목록(preload-files.json)이 있으면 프로젝트 글자로 안 보이는 것(코드 조각·스킬 효과 시트·코드가 고르는
      // 전투 그림)까지 전부 받는다. 순서: 가까운 맵 → 코드 조각·효과 시트(assets/ 바로 아래) → 나머지.
      // 작은 그림은 묶음으로(요청 수천 → 수십, preloadPacks.ts) — 서비스 워커가 이 문서를 맡았을 때만.
      const { files: listed, packs } = await plan;
      const usePacks = packs.length > 0 && (await packsReady);
      const packed = new Set(usePacks ? packs.flatMap((pack) => pack.files.map((path) => new URL(path, versionBase).href)) : []);
      if (usePacks) void dropOtherVersionPackCaches(versionBase);
      const buildOutput = listed.filter((url) => /\/assets\/[^/]+$/u.test(url));
      const rest = listed.filter((url) => !/\/assets\/[^/]+$/u.test(url));
      const single = [...background, ...buildOutput, ...rest].filter((url) => !packed.has(url));
      // 나머지 전부를 낮은 우선순위로. 화면이 부르는 파일은 high 라 이 줄에 밀리지 않는다.
      const [done, failed] = await Promise.all([
        preloadUrls(single, { concurrency: usePacks ? 4 : 6, priority: "low" }),
        usePacks ? loadPacks(versionBase, packs, { concurrency: 3 }) : Promise.resolve([] as string[]),
      ]);
      if (failed.length > 0) await preloadUrls(failed, { concurrency: 6, priority: "low" });
      document.documentElement.dataset.preloadBackgroundDoneAt = String(Math.round(performance.now()));
      document.documentElement.dataset.preloadBackgroundFiles = `${done.doneFiles + packed.size}/${done.totalFiles + packed.size}`;
      document.documentElement.dataset.preloadPacks = usePacks ? `${packs.length}` : "0";
    })();
  }, 1500);
}

/**
 * 판본 폴더의 preload-files.json(스토어 판본만 있다) → 절대 주소 목록과 그림 묶음. 없거나 이상하면 빈 값.
 * 옛 판본(1.7 이전)은 배열 하나, 새 판본은 { v: 2, files, packs }.
 */
async function readPreloadPlan(base: URL): Promise<{ readonly files: string[]; readonly packs: PreloadPack[] }> {
  const safe = (path: unknown): path is string => typeof path === "string" && /^[\w./-]+$/u.test(path) && !path.includes("..");
  try {
    const response = await fetch(new URL("preload-files.json", base));
    if (!response.ok) return { files: [], packs: [] };
    const raw = (await response.json()) as unknown;
    const record = raw && typeof raw === "object" && !Array.isArray(raw) ? (raw as { files?: unknown; packs?: unknown }) : null;
    const list = Array.isArray(raw) ? raw : Array.isArray(record?.files) ? record.files : [];
    const files = list.filter(safe).slice(0, 20000).map((path) => new URL(path, base).href);
    const packs = (Array.isArray(record?.packs) ? record.packs : [])
      .filter((pack): pack is { path: string; files: unknown[] } => !!pack && typeof pack === "object" && safe((pack as { path?: unknown }).path) && /^packs\/p\d{3,4}\.json$/u.test((pack as { path: string }).path) && Array.isArray((pack as { files?: unknown }).files))
      .slice(0, 500)
      .map((pack) => ({ path: pack.path, files: pack.files.filter(safe) }));
    return { files, packs };
  } catch {
    return { files: [], packs: [] };
  }
}

/**
 * 받은 project.json 을 읽어 Project 로 만든다. 번들 타일셋 정의(칩셋 하나에 수 MB)는 플레이어에서도 지연 JSON 이다
 * (scripts/lib/bundledJsonLazy.mjs) — 첫 화면 청크에 모든 칩셋 정의를 싣던 때는 dist 진입 청크가 약 52MB 였다.
 * 이 게임이 쓰는 타일셋 정의만 비동기로 받아 둔 뒤 되돌린다. 받지 않으면 되돌리기가 동기 요청 대비책으로 메인 스레드를 막는다.
 */
async function deserializeWithBundledTilesets(text: string, onDefinitions?: BundledJsonProgress): Promise<Project> {
  let parsed: unknown;
  try {
    parsed = JSON.parse(text) as unknown;
  } catch {
    return deserialize(text); // 같은 형식 오류 문구를 낸다.
  }
  const tilesets = parsed && typeof parsed === "object" ? (parsed as { tilesets?: unknown }).tilesets : undefined;
  const maps = parsed && typeof parsed === "object" ? (parsed as { maps?: unknown }).maps : undefined;
  const mapRecord = maps && typeof maps === "object" ? (maps as Record<string, { tilesetId?: string; relief?: unknown }>) : undefined;
  const tilesetRecord = tilesets && typeof tilesets === "object"
    ? (tilesets as Record<string, { image?: { type?: unknown; id?: unknown }; look?: unknown; tileGrafts?: readonly { sourceChipset?: unknown }[] }>)
    : undefined;
  const usedTilesetIds = new Set<string>();
  if (mapRecord) {
    for (const map of Object.values(mapRecord)) {
      if (typeof map?.tilesetId === "string" && map.tilesetId) usedTilesetIds.add(map.tilesetId);
    }
  }
  const eagerIds = usedTilesetIds.size > 0
    ? usedTilesetIds
    : new Set(tilesetRecord ? Object.keys(tilesetRecord) : []);
  const { keys: extraKeys, lookKeys } = bundledJsonKeysForProject(
    { maps: mapRecord, tilesets: tilesetRecord },
    { mapsOnly: usedTilesetIds.size > 0 },
  );
  await Promise.all([
    eagerIds.size > 0 ? preloadBundledTilesetDefinitions(eagerIds, onDefinitions) : null,
    extraKeys.length > 0 ? preloadBundledJson(extraKeys) : null,
    lookKeys.length > 0 ? preloadBundledLookJson(lookKeys) : null,
  ]);
  return withLazyBundledTilesets(eagerIds, () => deserializeParsed(parsed));
}

type BundledProjectLoad =
  | { readonly ok: true; readonly project: Project }
  | { readonly ok: false; readonly message: string };

async function loadBundledProject(projectUrl: URL, onBytes: (bytes: number) => void, onDefinitions?: BundledJsonProgress): Promise<BundledProjectLoad> {
  try {
    const response = await fetchTextWithProgress(projectUrl, onBytes);
    if (response.status === 404) {
      return { ok: false, message: `이 주소에는 번들된 게임이 없습니다. ${OPRN_EXTENSION} 게임 파일을 열어 주세요.` };
    }
    if (!response.ok) return { ok: false, message: `project.json 로드 실패 (${response.status})` };
    return { ok: true, project: await deserializeWithBundledTilesets(response.text, onDefinitions) };
  } catch (error) {
    return { ok: false, message: error instanceof Error ? error.message : String(error) };
  }
}

/**
 * 대표 데모(?demo=)는 빌드가 구워 둔 프로젝트를 읽는다(scripts/content/bake-flagship-demos.mts → dist/demos/<id>.play.json,
 * 공용 에셋 assets/ 옆이라 에셋 기준 주소로 찾는다).
 * 예전에는 여기서 에디터 데모 빌더(약 15MB JS + 도구 레지스트리)를 받아 모든 맵을 브라우저에서 지었다 —
 * 2026-10-23 실측: 타이틀까지 first-love 23초, shitamachi 33초, chrono-bell 134초(메인 스레드 131초).
 * dev 서버(QA 하네스)에는 구운 파일이 없으므로 그때만 예전처럼 짓는다. 출하 빌드에서는 import.meta.env.DEV 가
 * 거짓이라 빌더 import 가 통째로 빠지고, 내보낸 게임 zip 에도 데모 빌더 청크가 실리지 않는다.
 */
async function loadFlagshipDemo(id: FlagshipDemoId, assetBase: URL, onBytes: (bytes: number) => void, devBakedUrl?: URL, onDefinitions?: BundledJsonProgress): Promise<BundledProjectLoad> {
  if (import.meta.env.DEV && !devBakedUrl) {
    const { createFlagshipDemoProject } = await import("@/project/flagship");
    return { ok: true, project: createFlagshipDemoProject(id).project };
  }
  try {
    const response = await fetchTextWithProgress(devBakedUrl ?? new URL(`demos/${encodeURIComponent(id)}.play.json`, assetBase), onBytes);
    if (!response.ok) return { ok: false, message: `데모 ${id} 를 읽지 못했습니다 (${response.status})` };
    return { ok: true, project: await deserializeWithBundledTilesets(response.text, onDefinitions) };
  } catch (error) {
    return { ok: false, message: error instanceof Error ? error.message : String(error) };
  }
}

/**
 * 런타임 QA 하네스가 구운 데모(dist/demos/<id>.play.json)를 넘겼으면 그 주소. dev 서버에서만 본다 —
 * 페이지 안에서 데모를 짓는 데 chrono-bell 이 수 분 걸려(체크포인트 하나 12~20분) 하네스가 미리 구운 파일을 준다.
 * 하네스가 주지 않으면(구운 파일이 없거나 소스보다 낡았으면) 예전처럼 페이지에서 짓는다(scripts/lib/runtimeQaDemo.mjs).
 */
function devQaDemoUrl(boot: OpenRpgBootConfig): URL | undefined {
  if (!import.meta.env.DEV || boot.qaInstrumentation !== true || typeof boot.qaDemoUrl !== "string") return undefined;
  return new URL(boot.qaDemoUrl, window.location.href);
}

/**
 * 수동 QA 용: vite dev 서버에서만 `player.html?demo=…&qaCheckpoint=<세트>:<id>` 를 받는다.
 * 출하 빌드에서는 import.meta.env.DEV 가 거짓이라 이 분기가 통째로 빠진다.
 */
async function withDevCheckpointParam(boot: OpenRpgBootConfig): Promise<OpenRpgBootConfig> {
  if (!import.meta.env.DEV) return boot;
  const param = new URLSearchParams(window.location.search).get("qaCheckpoint");
  if (!param) return boot;
  const [setName, id] = param.split(":");
  const response = await fetch(`/scripts/qa/runtime/checkpoints/${encodeURIComponent(setName ?? "")}.json`);
  if (!response.ok) throw new Error(`QA 체크포인트 세트 ${setName} 를 읽지 못했다 (${response.status})`);
  const set = (await response.json()) as { checkpoints?: { id: string }[] };
  const checkpoint = set.checkpoints?.find((entry) => entry.id === id);
  if (!checkpoint) throw new Error(`QA 체크포인트 ${setName}:${id} 가 없다`);
  return { ...boot, qaInstrumentation: true, qaCheckpoint: checkpoint };
}

/** QA 체크포인트 세션. 계측이 켜진 부팅에서만 만든다 — 아니면 일반 타이틀 부팅이다. */
async function qaCheckpointStart(boot: OpenRpgBootConfig, project: Project) {
  if (boot.qaInstrumentation !== true || boot.qaCheckpoint === undefined) return undefined;
  const { parseQaCheckpointBoot, qaCheckpointStartEventId, sessionFromQaCheckpoint } = await import("@/player/qaCheckpoint");
  const checkpoint = parseQaCheckpointBoot(boot.qaCheckpoint);
  if (!checkpoint) throw new Error("QA 체크포인트 모양이 틀렸다(id 필요)");
  const initialSession = sessionFromQaCheckpoint(project, checkpoint);
  const startEventId = qaCheckpointStartEventId(project, checkpoint, initialSession.currentMapId);
  return {
    initialSession,
    ...(startEventId ? { initialEventTestId: startEventId } : {}),
  };
}

/**
 * 스토어 웹 게임: 이 판본 세이브가 없고 옛 판본 세이브가 있으면 이어서 할지 묻는다(한 번만).
 * 저장소에 손댈 수 없는 환경(사파리 비공개 창 등)에서도 부팅은 막지 않는다.
 */
async function offerOlderVersionSave(root: HTMLElement, storeGame: StoreGameBoot): Promise<void> {
  let storage: Storage;
  try {
    storage = window.localStorage;
  } catch {
    return;
  }
  try {
    const older = shouldOfferContinue(storage, storeGame);
    if (!older) return;
    const choice = await askContinueFromOlderVersion(root, storeGame, older);
    if (choice === "continue") continueFromOlderVersion(storage, storeGame, older);
    else declineOlderVersion(storage, storeGame);
  } catch (error) {
    console.warn("[oprn] 옛 판본 세이브 확인을 건너뜁니다:", error);
  }
}

function openGameFilePicker(root: HTMLElement, boot: OpenRpgBootConfig, reason: string): void {
  renderOprnGameFilePicker(root, {
    reason,
    onOpen: (project) => void startPlayer(root, boot, project, "opened-file"),
  });
}

async function startPlayer(
  root: HTMLElement,
  boot: OpenRpgBootConfig,
  project: Project,
  source: ExportProjectSource,
  loader?: BootLoader,
): Promise<void> {
  // 첫 화면이 끝내 안 그려져도(예상 못 한 실패) 불러오는 화면이 영영 덮지 않게 한도를 둔다.
  const dropLoader = (): void => { clearTimeout(loaderLimit); loader?.remove(); };
  const loaderLimit = loader ? setTimeout(dropLoader, 30_000) : undefined;
  // renderPlayer 는 root 를 비운다 — 불러오는 화면은 문서 맨 위로 옮겨 그 위를 덮는다.
  if (loader) { document.body.append(loader.root); loader.root.style.zIndex = "2147483000"; }
  try {
    if (source === "opened-file") {
      await preloadBundledJsonForProject(project);
    }
    // Derive save namespace from the authored (pre-translation) project so switching locales keeps saves intact.
    const authoredProject = project;
    const activeLocale = runtimeUiLocale(project);
    const localizedProject = project.meta.localizations && Object.keys(project.meta.localizations).length > 0
      ? translateProjectContent(project, activeLocale)
      : project;
    installExportUploadedAssets(localizedProject);
    // 옛 저장본에서 내보낸 게임도 에디터와 같은 얼굴을 보여 준다(faceMatchRepair.ts — 걷기 그림의 짝으로 교정).
    repairFaceMatches(localizedProject);
    setExportedProject(localizedProject);
    project = localizedProject;
    // 에디터 boot 를 거치지 않는 웹·단일 HTML 플레이어도 저장된 공통 글꼴을 쓴다.
    syncProjectFontTheme(project);
    const storeGame = parseStoreGameBoot(boot.storeGame);
    const saveNamespace = storeGame && source === "bundled" ? storeGameSaveNamespace(storeGame) : resolveExportSaveNamespace(authoredProject, {
      source,
      hostSaveNamespace: boot.saveNamespace,
      pathname: window.location.pathname,
    });
    setSaveSlotStorageNamespace(saveNamespace);
    // 개명 전 접두사로 남은 이 게임의 세이브를 한 번 복사한다. 저장소 접근이 막힌 환경에서도 부팅은 막지 않는다.
    try {
      adoptLegacyExportSaves(window.localStorage, saveNamespace);
    } catch (error) {
      console.warn("[oprn] 옛 세이브 입양을 건너뜁니다:", error);
    }
    // 데스크톱 호스트(Electron / 로컬 런처)의 saves/*.oprn-save.json 을 localStorage 로 복원·동기화한다.
    try {
      await hydrateSavesFromDesktopHost(saveNamespace, window.localStorage);
    } catch (error) {
      console.warn("[oprn] 데스크톱 세이브 파일 동기화를 건너뜁니다:", error);
    }
    // 스토어 웹 게임: 계정 클라우드 세이브와 맞춘다(storeCloudSync.ts). 다리가 없으면(새 창·내보낸 게임) 아무것도 하지 않는다.
    if (storeGame && source === "bundled") {
      setSavePublication(project.meta.publication, resolveCommunitySaveScope(window.location.pathname));
      try {
        // 클라우드 묻기 창(askUploadLocalSaves)은 root 안에 뜬다 — 불러오는 화면이 그 위를 가리지 않게 잠깐 숨긴다.
        if (loader) loader.root.style.visibility = "hidden";
        await startStoreCloudSync(root, storeGame, window.localStorage);
      } catch (error) {
        console.warn("[oprn] 클라우드 세이브 맞추기를 건너뜁니다:", error);
      }
      if (loader) loader.root.style.visibility = "";
    }
    document.title = project.meta.title || `${PRODUCT_BRAND} Player`;
    // 호스트(커뮤니티 사이트)가 주입한 returnUrl/hostFeatures — 잘못된 값은 조용히 무시된다.
    const host = parseHostBridge(boot);
    installDesktopShellBridge(root, boot.desktopShell);
    const probe = boot.qaInstrumentation === true ? boot.actionCombatProbe : undefined;
    const qaStart = await qaCheckpointStart(boot, project);
    renderPlayer(root, {
      ...(qaStart ?? {}),
      // 배율은 프로젝트가 정한다(resolvePlaySurfaceScaleMode): 해상도를 저장한 프로젝트·몬스터 수집 게임은 정수 배율+여백,
      // 해상도를 안 정한 옛 320×240 프로젝트는 창에 맞춤. 저작자는 DB 시스템 「화면 맞춤」으로 바꾼다.
      // 마우스·터치로도 메뉴·전투를 연다(D15). 몬스터 수집 게임만 — 다른 게임은 기존 키보드 전용 계약을 지킨다.
      pointerInput: isEmeraldMonsterStyle(project),
      touchInput: isTouchDevice(),
      saveIsolationScope: resolveCommunitySaveScope(window.location.pathname),
      qaInstrumentation: boot.qaInstrumentation === true,
      hostBridge: host,
      onExit: () => exitToHost(root, host),
      onFirstScreen: dropLoader,
      ...(probe ? {
        startOverride: { mapId: probe.mapId, ...project.startPos },
        onPlayBootSuccess: () => {
          const qaWindow = window as Window & { __oprnRunActionCombatProof?: () => Promise<ActionCombatRuntimeResult> };
          const run = qaWindow.__oprnRunActionCombatProof;
          if (!run) return;
          void run().then((result) => {
            window.parent.postMessage({ type: "oprn:combat-proof", runId: probe.runId, mapId: probe.mapId, ...result }, new URL(document.baseURI).origin);
          });
        },
      } : {}),
    });
  } catch (error) {
    dropLoader();
    renderBootError(root, error instanceof Error ? error.message : String(error));
  }
}

function renderBootError(root: HTMLElement, message: string): void {
  root.textContent = "";
  const panel = document.createElement("section");
  panel.className = "player-export-error";
  panel.textContent = `게임을 시작할 수 없습니다: ${message}`;
  root.append(panel);
}

// 타이틀 "게임 종료": 데스크톱 네이티브 호스트면 앱 종료(실패 시 폴백), 웹 호스트 returnUrl 이면 복귀, 아니면 기존 안내 유지.
function exitToHost(root: HTMLElement, host: HostBridge): void {
  const runFallback = (): void => {
    const returnUrl = hostExitReturnUrl(host);
    if (returnUrl) {
      stopAllAudio();
      window.location.assign(returnUrl);
      return;
    }
    renderTitleExit(root);
  };
  if (typeof window.__oprnDesktopPlayer?.quit === "function") {
    stopAllAudio();
    void quitDesktopPlayer().then((closed) => {
      if (!closed) runFallback();
    });
    return;
  }
  runFallback();
}

function renderTitleExit(root: HTMLElement): void {
  root.textContent = "";
  const panel = document.createElement("section");
  panel.className = "player-export-error";
  panel.textContent = "게임을 종료했습니다. 페이지를 새로고침하면 다시 시작합니다.";
  root.append(panel);
}
