import type { CloseSaveMode } from "../../../electron/shared/closeFlow";
import { collectLoadRepairs } from "@/project/loadRepairReport";
import { deserialize, serialize } from "../io";
import { yieldToTask } from "@/util/yieldToTask";
import { afterBootSettled } from "@/util/bootSettled";
import { deserializeParsed, projectWireView } from "../io/serialize";
import { preloadAllBundledTilesetDefinitions, preloadBundledTilesetDefinitions } from "../defaults/defaultAssets";
import { isPendingLazyTileset } from "../bundledTilesetLazy";
import { bundledTilesetDiffIds, withLazyBundledTilesets } from "../bundledTilesetDiff";

/** 문서 트리(검사 전)의 맵이 쓰는 타일셋 id. */
function mapTilesetIds(document: Record<string, unknown>): Set<string> {
  const ids = new Set<string>();
  const maps = document.maps;
  if (maps && typeof maps === "object") {
    for (const map of Object.values(maps as Record<string, unknown>)) {
      const id = map && typeof map === "object" ? (map as { tilesetId?: unknown }).tilesetId : undefined;
      if (typeof id === "string") ids.add(id);
    }
  }
  return ids;
}
import { assetBlobOwners, parseFoldedDocument, restoreAssetBlobs, unfoldedDocumentTree } from "./core/foldedProject";
import { jsonContentDigest } from "./core/contentDigest";
import { bootNormalizationMatches, currentBootNormalizationMarker } from "../bootNormalization";
import { sharedDefaultAssetDataUrl } from "../sharedContent";
import { readTilesetBlobs, writeTilesetBlobs } from "./tilesetBlobCache";
import { applyProjectDocumentPatch, diffProjectDocumentsSliced, withWirePatchValuesSliced, type ProjectDocumentPatch } from "./core/projectPatch";
import { cloneTilesetSharingReferenceDocuments } from "../projectClone";
import { projectWithoutEventDrafts } from "../eventDrafts";
import { setUploadedAssetResolver } from "./assetAccessors";
import type { ProjectWriteAuthority } from "../spatial/saveRouting";
import type { DbPersistenceDisabledReason } from "./types";
import type { Project, UploadedAssetRef } from "../types";
import type { ProjectBackupEntry, RestoredProject } from "./backupTypes";
import type { LocalProjectTarget, ProjectTarget } from "./target";
import type {
  AiActivityInput, AiAnalysisRunInput, CommitInput, CommitListItem, ConversationInput, ConversationListOptions,
  LoadSnapshotOptions, MapPatchInput, PersistenceStatus, ProjectRepository, ProjectSnapshot, SaveResult,
} from "./types";

export type OprnBridgeProject = {
  status(): Promise<{ readonly kind: string; readonly projectId?: string; readonly projectDir?: string; readonly url?: string }>;
  probe(): Promise<boolean>;
  open(payload: { readonly projectDir: string }): Promise<{ readonly projectId: string; readonly projectDir: string }>;
  load(payload: { readonly projectDir: string }): Promise<{ readonly serialized: string; readonly sha256: string; readonly revision: number } | null>;
  /**
   * 접힌 행(타일셋은 표식) 또는 옛 행의 펼친 글. 없는 호스트(이전 빌드)는 `load` 로 돌아간다.
   * `assetBlobs: true` 를 주면 HTTP 호스트가 업로드 자산 dataUrl 도 전송에서 떼고 `assetBlobShas` 로 알린다.
   */
  loadFolded?(payload: { readonly projectDir: string; readonly assetBlobs?: boolean }): Promise<
    | {
      readonly folded: string; readonly sha256: string; readonly revision: number;
      readonly assetBlobShas?: readonly string[];
      readonly assetBlobHints?: Readonly<Record<string, { readonly bytesSha256: string; readonly head: string }>>;
    }
    | { readonly serialized: string; readonly sha256: string; readonly revision: number }
    | null
  >;
  tilesetBlobs?(payload: { readonly projectDir: string; readonly sha256s: readonly string[] }): Promise<Readonly<Record<string, string>>>;
  /** HTTP 팀 호스트만 있다. `loadFolded({ assetBlobs: true })` 가 알린 자산 본문(dataUrl)을 준다. */
  assetBlobs?(payload: { readonly projectDir: string; readonly sha256s: readonly string[] }): Promise<Readonly<Record<string, string>>>;
  save(payload: { readonly projectDir: string; readonly serialized: string; readonly expectedSha: string | null }): Promise<SaveResult & { readonly serialized?: string }>;
  saveMapPatch(payload: {
    readonly projectDir: string;
    readonly baseSerialized?: string;
    readonly serialized?: string;
    readonly baseSha?: string | null;
    readonly patch?: ProjectDocumentPatch;
    readonly changedMapIds?: readonly string[];
  }): Promise<(SaveResult & { readonly serialized?: string }) | { readonly kind: "stale-base" }>;
  dataVersion(payload: { readonly projectDir: string }): Promise<number>;
  separateMedia(payload: { readonly projectDir: string }): Promise<{ readonly changed: boolean; readonly migratedAssetIds: readonly string[]; readonly revision: number }>;
  backup(payload: { readonly projectDir: string }): Promise<string>;
  /** 시작 화면 카드 그림(cover.jpg). 데스크톱 앱만 있다 — 팀 호스트 브라우저 브리지에는 없다. */
  saveCover?(payload: { readonly projectDir: string; readonly dataUrl: string }): Promise<boolean>;
  listBackups(payload: { readonly projectDir: string }): Promise<readonly ProjectBackupEntry[]>;
  restoreBackup(payload: { readonly projectDir: string; readonly backupId: string }): Promise<RestoredProject>;
  /** HTTP 호스트 브리지만 있다. 저장 리비전이 바뀔 때마다 부른다(코딩 에이전트·다른 탭의 저장). 해제 함수를 돌려준다. */
  onChanged?(listener: (revision: number) => void): () => void;
};
export type OprnBridgeCommits = {
  record(payload: unknown): Promise<SaveResult>;
  list(payload: { readonly projectDir: string; readonly limit: number }): Promise<readonly CommitListItem[]>;
};
export type OprnBridgeAi = {
  recordActivity(payload: unknown): Promise<SaveResult>;
  listActivity(payload: unknown): Promise<readonly Record<string, unknown>[]>;
  recordConversation(payload: unknown): Promise<SaveResult>;
  listConversations(payload: unknown): Promise<readonly Record<string, unknown>[]>;
  loadConversation(payload: unknown): Promise<Record<string, unknown> | null>;
  recordAnalysisRun(payload: unknown): Promise<SaveResult>;
};
export type OprnBridgeAssets = {
  put(payload: { readonly projectDir: string; readonly mime: string; readonly extension: string; readonly originalName?: string; readonly kind?: string; readonly bytes: Uint8Array }): Promise<{ readonly ref: UploadedAssetRef; readonly dataUrl: null }>;
  list(payload: { readonly projectDir: string }): Promise<readonly UploadedAssetRef[]>;
  read(payload: { readonly projectDir: string; readonly sha256: string }): Promise<Uint8Array>;
  pruneUnused(payload: { readonly projectDir: string; readonly referenced: readonly string[] }): Promise<readonly string[]>;
};
export type OprnBridgeLifecycle = {
  readonly onFlushBeforeClose: (callback: (requestId: number, mode: CloseSaveMode) => void) => void;
  /** 요청 번호로 늦게 도착한 저장 결과를 구분한다. */
  readonly flushDone: (requestId: number, ok: boolean) => Promise<unknown>;
  /** 파일 → 저장(CmdOrCtrl+S). 메뉴가 보내는 flush 요청. */
  readonly onSaveRequest: (callback: () => void) => void;
  /** 보기 → 새로고침. 데스크톱만. 저장이 안전할 때만 flushReloadDone(true). */
  readonly onFlushBeforeReload?: (callback: () => void) => void;
  readonly flushReloadDone?: (ok: boolean) => Promise<unknown>;
  /** 닫기·새로고침 리스너를 붙인 뒤 한 번. 그 전에는 메인이 바로 새로고침한다. */
  readonly markFlushReady?: () => void;
  /** beforeunload 가 미저장 때문에 새로고침을 막았음(동기). 메인이 저장 후 다시 연다. */
  readonly noteUnsavedReloadBlock?: () => void;
  /** 파일 → 새 프로젝트·폴더 열기. 폴더를 바꾸기 전에 flush 하고 결과를 보고한다. */
  readonly onFlushBeforeReplace?: (callback: (requestId: number) => void) => void;
  readonly flushReplaceDone?: (requestId: number, report: { readonly kind: string; readonly dirty: boolean }) => void;
  readonly onReleaseReplace?: (callback: (requestId: number) => void) => void;
  readonly flushReplaceReady?: () => void;};
export type OprnBridgeStart = {
  readonly recentProjects: () => Promise<readonly import("../../../electron/shared/start").RecentProjectEntry[]>;
  readonly openFolder: (payload?: { readonly projectDir?: string }) => Promise<{ readonly projectDir: string; readonly isNew: boolean; readonly projectId: string | null } | null>;
  readonly openRecent?: (payload: { readonly projectDir: string }) => Promise<{ readonly projectDir: string; readonly projectId: string | null; readonly focusedExisting?: boolean } | null>;
  readonly manageRecent?: (payload: { readonly projectDir: string; readonly action: import("../../../electron/shared/start").RecentFolderAction }) => Promise<boolean>;
  /** 데스크톱 전용 — 최근 목록 프로젝트의 제목(문서 meta.title)을 바꾼다. 목록에 없는 경로·빈 제목이면 null. */
  readonly renameProject?: (payload: { readonly projectDir: string; readonly title: string }) => Promise<{ readonly projectDir: string; readonly title: string } | null>;
  /** 데스크톱 전용 — 최근 목록에서만 뺀다(폴더·파일은 그대로). 목록에 없던 경로면 false. */
  readonly forgetRecent?: (payload: { readonly projectDir: string }) => Promise<boolean>;
  /**
   * 새 폴더 프로젝트를 만든다. `seed` 를 주면 그 직렬화 문서를 새 폴더에 심는다(장르 프리셋 등).
   * `projectDir` 를 주면(데스크톱 시작 화면) 대화상자 없이 그 새 폴더에 만든다.
   */
  readonly createProject: (input: { readonly title?: string; readonly seed?: string; readonly projectDir?: string }) => Promise<{ readonly projectDir: string; readonly projectId: string } | null>;
  /** 데스크톱 전용 — 새 게임 폴더 추천 경로. */
  readonly suggestProjectDir?: (input: { readonly title?: string; readonly root?: string }) => Promise<import("../../../electron/shared/start").SuggestedProjectDir>;
  /** 데스크톱 전용 — 새 게임을 만들 상위 위치 대화상자. 취소하면 null. */
  readonly chooseProjectRoot?: () => Promise<string | null>;
  /** 데스크톱 전용 — 최근 목록 프로젝트의 카드 그림 재료. 목록에 없는 경로·빈 폴더는 null. */
  readonly coverSource?: (input: { readonly projectDir: string }) => Promise<import("../../../electron/shared/start").ProjectCoverSource | null>;
  /** 데스크톱 전용 — 시작 화면이 구운 카드 그림 저장. 목록에 없는 경로면 false. */
  readonly saveCover?: (input: { readonly projectDir: string; readonly dataUrl: string }) => Promise<boolean>;
  /** 데스크톱 전용 — 다른 컴퓨터의 팀 호스트를 앱 창으로 연다. @deprecated multi-user team collaboration is not supported yet (2026-10-21). */
  readonly joinTeam?: (input: { readonly url: string }) => Promise<import("../../../electron/shared/start").JoinTeamResult>;
  /** 데스크톱 전용 — 전에 참여한 팀 호스트 주소. @deprecated multi-user team collaboration is not supported yet (2026-10-21). */
  readonly recentTeams?: () => Promise<readonly import("../../../electron/shared/start").RecentTeamEntry[]>;
};

export type OprnAssetBrowser = {
  open(payload: { readonly url: string; readonly x: number; readonly y: number; readonly width: number; readonly height: number }): Promise<{ readonly title: string; readonly url: string }>;
  setBounds(payload: { readonly x: number; readonly y: number; readonly width: number; readonly height: number }): Promise<boolean>;
  close(): Promise<boolean>;
  onDownload(callback: (payload: unknown) => void): () => void;
};

export type OprnAgentBridge = {
  detect(): Promise<unknown>;
  start(payload: { readonly agent: string }): Promise<unknown>;
  prompt(payload: { readonly text: string }): Promise<unknown>;
  cancel(): Promise<unknown>;
  permission(payload: { readonly requestId: string; readonly optionId: string | null }): Promise<unknown>;
  toolResult(payload: { readonly requestId: string; readonly result: unknown }): Promise<unknown>;
  poll(payload: { readonly after: number; readonly waitMs?: number }): Promise<unknown>;
  stop(): Promise<unknown>;
  /** 앱 안 설치(데스크톱만). 진행은 poll 의 setup 이벤트로 온다. */
  install?(payload: { readonly agent: string }): Promise<unknown>;
  uninstall?(payload: { readonly agent: string }): Promise<unknown>;
  login?(payload: { readonly agent: string }): Promise<unknown>;
  loginCode?(payload: { readonly agent: string; readonly code: string }): Promise<unknown>;
  cancelLogin?(payload: { readonly agent: string }): Promise<unknown>;
};

export type OprnUpdateBridge = {
  status(): Promise<import("../../../electron/shared/appUpdate").AppUpdateStatus>;
  check(): Promise<import("../../../electron/shared/appUpdate").AppUpdateStatus>;
  download?(): Promise<import("../../../electron/shared/appUpdate").AppUpdateStatus>;
  cancel?(): Promise<import("../../../electron/shared/appUpdate").AppUpdateStatus>;
  install(): Promise<boolean>;
  openDownload(): Promise<void>;
  setEnabled(enabled: boolean): Promise<import("../../../electron/shared/appUpdate").AppUpdateStatus>;
  setPrefs?(patch: import("../../../electron/shared/appUpdate").AppUpdatePrefsPatch): Promise<import("../../../electron/shared/appUpdate").AppUpdateStatus>;
  clearCache?(): Promise<import("../../../electron/shared/appUpdate").AppUpdateStatus>;
  takeWhatsNew(): Promise<import("../../../electron/shared/appUpdate").AppUpdateWhatsNew | null>;
  onState(callback: (payload: unknown) => void): () => void;
};

export type OprnBridge = {
  readonly windowControl?: (action: import("../../../electron/shared/windowControl").WindowControlAction) => Promise<boolean>;
  /** 데스크톱 전용 — 창 단추 방식. darwin 은 OS 신호등, 그 밖은 렌더러가 직접 그린다. */
  readonly platform?: import("../../../electron/shared/windowControl").WindowPlatform;
  /** 데스크톱 전용 — 최대화·전체화면 상태 조회. */
  readonly windowState?: () => Promise<import("../../../electron/shared/windowControl").WindowState>;
  /** 데스크톱 전용 — 최대화·전체화면 변화 구독. 해지 함수를 돌려준다. */
  readonly onWindowState?: (callback: (state: import("../../../electron/shared/windowControl").WindowState) => void) => () => void;
  /** 데스크톱 앱 창의 네이티브 전체화면 여부. 브라우저 Fullscreen API 와는 별개다. */
  readonly windowFullscreen?: () => Promise<boolean>;
  /** 네이티브 전체화면 변화(F11·메뉴 포함) 구독. 해지 함수를 돌려준다. */
  readonly onWindowFullscreen?: (callback: (fullscreen: boolean) => void) => () => void;
  /** 데스크톱 전용 — 시작 화면이 첫 카드를 그렸다. 메인이 숨겨 둔 창을 보이고 스플래시를 닫는다(electron/main/splash.ts). */
  readonly startScreenReady?: () => void;
  readonly team?: import("../../../electron/shared/team").TeamBridge;
  /** 데스크톱(app://)에서만 true — 카탈로그 BGM 이 앱에 없어도 처음 재생할 때 CDN 에서 받아 온다. 브라우저 호스트에는 없다. */
  readonly bgmOnDemand?: boolean;
  /** true 면 닫기 절차를 호스트(일렉트론 메인)가 연다. 브라우저 로컬 서버는 false 라서 페이지가 직접 막는다. */
  readonly closeIsHostDriven: boolean;
  /** AI 동반 서비스 출처. 일렉트론은 루프백 주소, 브라우저는 페이지와 같은 출처라 null 이다. */
  readonly companionOrigin: string | null;
  /** 동반 서비스 실행별 토큰(설계 7.4). 루프백은 같은 머신의 다른 프로세스에 열려 있다. */
  readonly companionToken: string | null;
  /**
   * 브라우저 로컬 서버 전용 — 서버가 다시 시작돼 토큰이 바뀌었을 때 새로고침 없이 지금 토큰을 다시 받는다
   * (`src/ai/companionConnection.ts` 가 401/403 에 한 번 부른다). 일렉트론은 동반 서비스가 앱과 수명을 같이 해서 없다.
   */
  readonly refreshConnection?: () => Promise<{ readonly bridgeTokenChanged: boolean; readonly companionTokenChanged: boolean }>;
  /** 내용 주소 자산을 열 수 있는 접두사. 일렉트론은 oprn-asset 스킴, 브라우저 로컬 서버는 HTTP 경로다. */
  readonly assetBaseUrl: (projectId: string) => string;
  readonly lifecycle: OprnBridgeLifecycle;
  readonly project: OprnBridgeProject;
  readonly commits: OprnBridgeCommits;
  readonly ai: OprnBridgeAi;
  readonly assets: OprnBridgeAssets;
  /** 시작 화면이 쓰는 새 프로젝트/폴더 열기. 편집기도 같은 경로로 폴더를 만든다. */
  readonly start: OprnBridgeStart;
  /** 데스크톱 앱에서만 있다. 제작자 페이지를 창 안에 열고, 받은 파일은 이 프로젝트로만 넘긴다. */
  readonly assetBrowser?: OprnAssetBrowser;
  /** 에이전트 모드(실험) — 데스크톱과 루프백 브라우저 호스트에만 있다(electron/main/agentHost.ts). */
  readonly agent?: OprnAgentBridge;
  /** 데스크톱 앱에서만 있다. 에셋 스토어 중계(openwiki/asset-store.md). */
  readonly store?: import("../../assetStore/bridgeTypes").OprnStoreBridge;
  /** 데스크톱 앱에서만 있다. 앱 자동 업데이트(electron/main/appUpdate.ts). */
  readonly update?: OprnUpdateBridge;
};

declare global {
  interface Window { oprn?: OprnBridge; }
}

export function hasElectronBridge(): boolean {
  return typeof window !== "undefined" && window.oprn !== undefined;
}

/**
 * 주 프로세스가 이미 열어 둔 폴더를 읽는다. 없으면 null.
 *
 * 시작 화면(`app://oprn/start-screen.html`)은 **별도 문서**라서, 사용자가 고른 폴더는
 * 렌더러 모듈 상태로 넘어오지 않고 주 프로세스의 세션에만 남는다. 편집기 문서가 부팅할 때
 * 이 값으로 세션에 다시 붙는다 — 안 붙으면 store.load() 가 대상을 못 찾아 DB 연결 설정
 * 화면으로 떨어진다.
 */
export async function openFolderHeldByMainProcess(): Promise<string | null> {
  if (!hasElectronBridge()) return null;
  const status = await electronBridge().project.status();
  return status.kind === "ready" && status.projectDir ? status.projectDir : null;
}

function electronBridge(): OprnBridge {
  if (typeof window === "undefined" || window.oprn === undefined) {
    throw new Error("Electron 브리지가 없습니다");
  }
  return window.oprn;
}

/** preload 브리지를 포트 뒤에 감싼 렌더러 어댑터. 파일 시스템은 메인 프로세스만 만진다. */
export type ElectronRepository = ProjectRepository & {
  readonly open: (projectDir: string) => Promise<LocalProjectTarget>;
  /**
   * 메인이 이미 열어둔 폴더를 브리지 조회로 채택한다. 시작 화면이 폴더를 연 뒤 편집기 창으로
   * 넘어가면 렌더러 모듈 상태는 비어 있으므로, 부팅 때 한 번 불러 세션을 이어받는다(설계 7.3).
   * 채택할 세션이 없으면 false.
   */
  readonly adoptOpenProject: () => Promise<boolean>;
};

export function createElectronRepository(): ElectronRepository {
  let opened: LocalProjectTarget | null = null;
  let loadedSha: string | null = null;
  /**
   * 지난 로드가 푼 타일셋 객체(칸 id → 본문 sha·객체·푼 직후의 내용 요약). 팀 변경 반영(3초 폴링 → refreshFromHost)이
   * 바뀌지 않은 타일셋을 다시 읽고 파싱하지 않게 한다. 객체는 스토어가 들고 있으므로 요약이 그대로일 때만 쓴다 —
   * 부팅 정규화처럼 제자리에서 고친 객체는 요약이 달라져 버린다. 실측(2026-09-28, 팀 참여 창): 동료 저장 반영 한 번에
   * 타일셋 본문 8MB 를 IndexedDB 에서 읽고 파싱했다(0.7s + 그 쓰레기의 GC).
   */
  type ParsedTileset = { readonly sha: string; readonly tileset: unknown; digest: string | undefined };
  let parsedTilesets = new Map<string, ParsedTileset>();
  let parsedTilesetsDir: string | null = null;

  const openedRef = (target: ProjectTarget | null | undefined): LocalProjectTarget | null => {
    if (target !== undefined && target !== null) {
      return "kind" in target && target.kind === "local" ? target : null;
    }
    return opened;
  };
  const requireOpened = (target: ProjectTarget | null | undefined): LocalProjectTarget => {
    const resolved = openedRef(target);
    if (!resolved) throw new Error("열린 프로젝트 폴더가 없습니다");
    return resolved;
  };
  const baselineBelongsTo = (target: LocalProjectTarget): (() => boolean) => {
    // open/adopt replace this object, even when reopening the same folder.
    const session = opened;
    return () => session !== null && opened === session
      && session.projectDir === target.projectDir && session.projectId === target.projectId;
  };
  const savePreparedProject = async (persisted: Project, target: ProjectTarget): Promise<SaveResult> => {
    const resolved = requireOpened(target);
    const ownsBaseline = baselineBelongsTo(resolved);
    if (!ownsBaseline()) return { kind: "not-configured" };
    const serialized = serialize(persisted);
    const result = await electronBridge().project.save({ projectDir: resolved.projectDir, serialized, expectedSha: loadedSha });
    if (result.kind === "saved" && ownsBaseline()) loadedSha = result.sha256 ?? null;
    if (result.kind !== "saved") return result;
    const revision = result.revision === undefined ? {} : { revision: result.revision };
    return result.serialized
      ? { kind: "saved", project: deserialize(result.serialized), sha256: result.sha256, ...revision }
      : { kind: "saved", project: persisted, submitted: persisted, sha256: result.sha256, ...revision };
  };

  const snapshotOf = (serialized: string | null | undefined, sha256: string | null | undefined, target: LocalProjectTarget, ownsBaseline: () => boolean): ProjectSnapshot | null => {
    if (!serialized) return null;
    if (ownsBaseline()) loadedSha = sha256 ?? null;
    return {
      authority: { mode: "legacy", target },
      project: collectLoadRepairs(() => deserialize(serialized)),
      sha256: sha256 ?? null,
      projectId: target.projectId,
    };
  };

  /** 다음 한 번의 로드는 정규화기가 돌 문서여도 요약을 미룬다(preferDeferredDigests). */
  let deferNextLoadDigests = false;
  /** 아직 요약이 없는 타일셋(로드가 미뤘다). 정규화 전에 settleDeferredDigests 가 비운다. */
  let unsettledDigests: ParsedTileset[] = [];
  /** 재사용 판정용 요약을 한가할 때 타일셋 하나씩 센다. 새 로드가 지도를 바꿨으면 멈춘다. */
  const digestParsedTilesetsWhenIdle = (owner: Map<string, ParsedTileset>, entries: readonly ParsedTileset[]): void => {
    const schedule = (run: () => void): void => {
      const idle = (globalThis as { requestIdleCallback?: (callback: () => void, options?: { timeout: number }) => number }).requestIdleCallback;
      afterBootSettled(() => { if (typeof idle === "function") idle(run, { timeout: 10_000 }); else setTimeout(run, 50); });
    };
    let index = 0;
    const step = (): void => {
      if (parsedTilesets !== owner) return;
      const entry = entries[index];
      index += 1;
      if (entry && entry.digest === undefined) entry.digest = jsonContentDigest(entry.tileset);
      if (index < entries.length) schedule(step);
    };
    schedule(step);
  };

  /**
   * 프로젝트를 연다. 호스트가 접힌 행을 주면 타일셋 본문은 기기 캐시에서 채우고 없는 것만 받는다.
   * 만든 트리는 펼친 글을 `JSON.parse` 한 것과 같다(core/foldedProject.ts). 본문을 못 채우면 다시 받는다.
   * 실측(2026-09-27, 82MB): 받는 글 81.6MB → 1.0MB(두 번째 열기부터).
   *
   * 팀 호스트(HTTP, `assetBlobs` 가 있다)는 업로드 자산 dataUrl 도 같은 방식으로 뗀다. 실측(2026-09-28, Tailscale):
   * 접힌 행 64MB 중 63MB 가 공용 자산 dataUrl 393개였고, 부팅·팀 변경 반영마다 gzip 45MB(약 4.5s)를 다시 받았다.
   *
   * 본문이 사이에 지워졌으면(다른 저장이 끼었다) 펼친 전체 글(`load`)로 돌아가지 않고 접힌 행을 한 번 더 받는다.
   * 전체 글은 이 규모에서 호스트 메인 프로세스를 V8 OOM 으로 죽였다(2026-09-28 실측).
   */
  const loadSnapshotFromHost = async (target: LocalProjectTarget): Promise<ProjectSnapshot | null> => {
    const bridge = electronBridge().project;
    const ownsBaseline = baselineBelongsTo(target);
    if (!bridge.loadFolded || !bridge.tilesetBlobs) {
      // 옛 브리지(접힌 행 없음): 문서 전체를 한 번에 되돌린다 — 번들 정의를 모두 먼저 읽어 동기 XHR 을 타지 않게 한다.
      await preloadAllBundledTilesetDefinitions();
      const loaded = await bridge.load({ projectDir: target.projectDir });
      return snapshotOf(loaded?.serialized, loaded?.sha256, target, ownsBaseline);
    }
    const assetTransport = typeof bridge.assetBlobs === "function";
    if (parsedTilesetsDir !== target.projectDir) {
      parsedTilesets = new Map();
      parsedTilesetsDir = target.projectDir;
    }
    for (let attempt = 0; attempt < 3; attempt += 1) {
      const loaded = await bridge.loadFolded({ projectDir: target.projectDir, ...(assetTransport ? { assetBlobs: true } : {}) });
      if (!loaded) return null;
      if ("serialized" in loaded) {
        await preloadAllBundledTilesetDefinitions();
        return snapshotOf(loaded.serialized, loaded.sha256, target, ownsBaseline);
      }
      const folded = parseFoldedDocument(loaded.folded);
      // 저장본은 번들 타일셋을 번들 정의와의 차이로 싣는다(bundledTilesetDiff.ts). 맵이 쓰는 타일셋만 정의를 읽어 곧바로 되돌리고,
      // 나머지는 지연 객체로 두었다가 처음 열거나 고를 때 되돌린다 — 로드마다 정의 약 47MB 를 모두 읽지 않는다.
      const eagerTilesets = mapTilesetIds(folded.document);
      await preloadBundledTilesetDefinitions(eagerTilesets);
      const reusable = new Map<string, unknown>();
      for (const [id, sha] of folded.tilesetShas) {
        const previous = parsedTilesets.get(id);
        if (previous?.sha === sha && previous.digest !== undefined && jsonContentDigest(previous.tileset) === previous.digest) reusable.set(id, previous.tileset);
      }
      const tilesetShas = [...new Set([...folded.tilesetShas].filter(([id]) => !reusable.has(id)).map(([, sha]) => sha))];
      const assetShas = assetTransport ? [...new Set(loaded.assetBlobShas ?? [])] : [];
      // 두 본문 모두 내용 주소 글이라 같은 기기 캐시를 쓴다(키 = 글의 SHA-256).
      const blobs = await readTilesetBlobs([...tilesetShas, ...assetShas]);
      // 공용 기본 자산은 부팅이 이미 받은 카탈로그에 같은 그림이 있다 — 첫 참여에 다시 받지 않는다.
      const owners = assetShas.length > 0 ? assetBlobOwners(folded.document) : new Map<string, string[]>();
      for (const sha of assetShas) {
        const hint = loaded.assetBlobHints?.[sha];
        if (blobs.has(sha) || !hint) continue;
        for (const id of owners.get(sha) ?? []) {
          const dataUrl = sharedDefaultAssetDataUrl(id, hint.bytesSha256, hint.head);
          if (dataUrl) { blobs.set(sha, dataUrl); break; }
        }
      }
      const fetchMissing = async (shas: readonly string[], fetch: ((payload: { readonly projectDir: string; readonly sha256s: readonly string[] }) => Promise<Readonly<Record<string, string>>>) | undefined): Promise<void> => {
        const missing = shas.filter((sha) => !blobs.has(sha));
        if (missing.length === 0 || !fetch) return;
        const fetched = new Map(Object.entries(await fetch({ projectDir: target.projectDir, sha256s: missing })));
        for (const [sha, body] of fetched) blobs.set(sha, body);
        void writeTilesetBlobs(fetched);
      };
      await Promise.all([fetchMissing(tilesetShas, bridge.tilesetBlobs), fetchMissing(assetShas, bridge.assetBlobs)]);
      if ([...tilesetShas, ...assetShas].some((sha) => !blobs.has(sha))) continue;
      restoreAssetBlobs(folded.document, blobs);
      const tree = unfoldedDocumentTree(folded, blobs, (id) => reusable.get(id));
      // 번들 차이 보기로 실린 타일셋(되돌리기가 싸다)은 다음 재로드 재사용 요약을 만들지 않는다 — 버들항 하나의 요약이 첫 화면 뒤 약 1.2s 멈춤이었다(2026-11-27).
      const diffTilesets = new Set(bundledTilesetDiffIds(tree));
      const project = collectLoadRepairs(() => withLazyBundledTilesets(eagerTilesets, () => deserializeParsed(tree)));
      // 검증·정규화를 지난 뒤의 객체와 **그 순간의** 요약을 기억한다(deserializeParsed 는 파싱한 트리를 그대로 채택한다).
      // 요약은 여기서 세야 한다 — 늦게 세면 그사이 제자리에서 고친 내용을 호스트 본문으로 착각한다. 비용이 더해지지는 않는다:
      // 스토어의 정규화 전 요약(normalizeCurrentProject)이 같은 객체의 노드 기억을 그대로 쓴다
      // (2026-09-28 실측, 팀 참여 창 부팅의 요약 합계 10.0s → 5.7s).
      // 부팅 정규화가 건너뛰어지는 문서(표식이 지금 빌드·공용 판본과 짝)는 정규화기가 타일셋을 제자리에서 고치지 않는다 —
      // 요약을 «그 순간» 세지 않아도 나중에 센 값이 같다. 그 요약은 다음 재로드의 재사용 판정에만 쓰이므로(첫 로드는 재사용할 것이 없다)
      // 편집 화면이 뜬 뒤 한가할 때 타일셋 하나씩 센다. 실측(2026-10-14, 타일셋 379칸 98MB): 이 요약이 첫 화면 전 critical path 4.9s 였다.
      // (예전에는 정규화기가 돌 문서만 여기서 바로 셌다 — 정규화가 같은 객체를 고치기 전의 값이어야 해서.)
      // 2026-10-25: 편집기 부팅이 정규화를 첫 화면 뒤로 미루면(store.load({ deferBootNormalization }) → preferDeferredDigests)
      // 정규화기가 돌 문서도 미룬다 — 스토어가 정규화 직전에 `settleDeferredDigests` 로 남은 요약을 (양보하며) 끝낸다.
      // 그래서 요약은 여전히 «정규화가 고치기 전» 값이고, 새 빌드 첫 부팅의 편집 화면 앞 critical path 에서 약 5s 가 빠진다.
      const deferDigests = deferNextLoadDigests || bootNormalizationMatches(project, currentBootNormalizationMarker());
      deferNextLoadDigests = false;
      const next = new Map<string, ParsedTileset>();
      const lazyDigests: ParsedTileset[] = [];
      for (const [id, sha] of folded.tilesetShas) {
        const tileset = project.tilesets[id];
        if (tileset === undefined) continue;
        // 지연 번들 타일셋은 요약하지 않는다(요약이 정의를 읽어 되돌린다). 다음 재로드에서 재사용하지 않을 뿐이다.
        if (isPendingLazyTileset(tileset)) continue;
        if (diffTilesets.has(id)) continue;
        const previous = parsedTilesets.get(id);
        if (previous && previous.tileset === tileset) { next.set(id, previous); continue; }
        const entry: ParsedTileset = { sha, tileset, digest: deferDigests ? undefined : jsonContentDigest(tileset) };
        if (deferDigests) lazyDigests.push(entry);
        next.set(id, entry);
      }
      parsedTilesets = next;
      unsettledDigests = lazyDigests;
      if (lazyDigests.length > 0) digestParsedTilesetsWhenIdle(next, lazyDigests);
      if (ownsBaseline()) loadedSha = loaded.sha256;
      return {
        authority: { mode: "legacy", target },
        project,
        sha256: loaded.sha256,
        projectId: target.projectId,
      };
    }
    throw new Error("호스트 문서가 읽는 동안 계속 바뀌어 프로젝트를 불러오지 못했습니다. 잠시 뒤 다시 시도해 주세요.");
  };

  setUploadedAssetResolver({
    url: (ref) => (opened ? `${electronBridge().assetBaseUrl(opened.projectId)}${ref.sha256}` : ""),
    bytes: async (ref) => electronBridge().assets.read({ projectDir: requireOpened(undefined).projectDir, sha256: ref.sha256 }),
  });

  return {
    kind: "local",
    returnsSubmittedCopy: true,
    supportsAssetRefs: true,
    preferDeferredDigests(): void {
      deferNextLoadDigests = true;
    },
    /** 로드가 미룬 타일셋 요약을 지금 끝낸다(하나마다 양보). 정규화기가 타일셋을 제자리에서 고치기 전에 스토어가 부른다. */
    async settleDeferredDigests(): Promise<void> {
      const entries = unsettledDigests;
      for (const entry of entries) {
        if (entry.digest !== undefined) continue;
        entry.digest = jsonContentDigest(entry.tileset);
        await yieldToTask();
      }
      if (unsettledDigests === entries) unsettledDigests = [];
    },
    async open(projectDir: string): Promise<LocalProjectTarget> {
      const result = await electronBridge().project.open({ projectDir });
      loadedSha = null;
      opened = { kind: "local", projectDir: result.projectDir, projectId: result.projectId };
      return opened;
    },
    async adoptOpenProject(): Promise<boolean> {
      const status = await electronBridge().project.status();
      if (status.kind !== "ready" || !status.projectDir || !status.projectId) return false;
      loadedSha = null;
      opened = { kind: "local", projectDir: status.projectDir, projectId: status.projectId };
      return true;
    },
    currentTarget: (): ProjectTarget | null => opened,
    async backup(target?: ProjectTarget | null): Promise<string> {
      return await electronBridge().project.backup({ projectDir: requireOpened(target).projectDir });
    },
    async listBackups(target?: ProjectTarget | null): Promise<readonly ProjectBackupEntry[]> {
      return await electronBridge().project.listBackups({ projectDir: requireOpened(target).projectDir });
    },
    async restoreBackup(backupId: string, target?: ProjectTarget | null): Promise<RestoredProject> {
      return await electronBridge().project.restoreBackup({ projectDir: requireOpened(target).projectDir, backupId });
    },
    status(disabledReason: DbPersistenceDisabledReason | null): PersistenceStatus {
      if (disabledReason) return { kind: "disabled", reason: disabledReason };
      return opened ? { kind: "ready", projectId: opened.projectId, source: "custom", url: opened.projectDir } : { kind: "not-configured", missing: ["url", "anonKey"], projectId: "", source: "legacy" };
    },
    probe: () => electronBridge().project.probe(),
    async loadProject(target, onAuthority) {
      const resolved = requireOpened(target);
      const snapshot = await loadSnapshotFromHost(resolved);
      if (snapshot) onAuthority?.(snapshot.authority);
      return snapshot?.project ?? null;
    },
    async loadSnapshot(target, _options?: LoadSnapshotOptions) {
      return await loadSnapshotFromHost(requireOpened(target));
    },
    async loadForProof(target, _signal) {
      return await loadSnapshotFromHost(requireOpened(target));
    },
    async save(project, target, _authority?: ProjectWriteAuthority) {
      return savePreparedProject(projectWithoutEventDrafts(project), target);
    },
    async saveMapPatch(input: MapPatchInput, target) {
      const resolved = requireOpened(target);
      const ownsBaseline = baselineBelongsTo(resolved);
      // `MapPatchInput` 은 이밌트 초안을 이미 떼낸 문서를 들고 온다(types.ts `MapPatchInput` 머리말).
      // 여기서 다시 `projectWithoutEventDrafts` 를 부르면 생산 프로젝트 한 번에 전역 딥클로이 두 번 더 도는다
      // (2026-09-25 실측: 42MB 문서 토한 프로젝트에서 한 번에 563ms).
      const baseProject = input.baseProject;
      const persisted = input.project;
      // 버려진 `terrainTemplates` 만 떼는 얕은 보기로 비교한다 — 이것이 예전의
      // `JSON.parse(serialize(x))` 왕부가 «보기» 로 샀던 유일한 것이다. 복사 없이 같은 판정을 늨는다.
      // 비교는 잘게 나눠 돈다(수십 칸 타일셋 대조가 한 번에 약 1s). 쉬는 동안 스토어는 가지를 교체만 하므로
      // 입력 보기가 가리키는 내용은 제출 때 그대로다.
      const patch = await withWirePatchValuesSliced(await diffProjectDocumentsSliced(projectWireView(baseProject), projectWireView(persisted), yieldToTask), yieldToTask);
      if (Object.keys(patch).length === 0) return { kind: "saved", written: false };
      // 호스트가 이 패치를 기준본 위에 얹어 저장하므로, 같은 연산이 곧 저장될 내용의 사적 사본이다.
      // 패치 값은 이미 JSON 왕복 사본이고, 나머지 가지는 기준본(사적·불변)을 공유한다 — 복제가 변경량에 비례한다.
      // 실측(2026-09-26, 81MB 새 프로젝트): 저장마다 전체 복제 1.2s 를 없앤다. serialize(submitted) 는 호스트 행과 같다.
      const submitted = applyProjectDocumentPatch(baseProject, patch) as Project;
      // 다음 편집의 기준본에는 IPC용 번들 차이·참고문서 소유 표지 대신 실제 타일셋을 보관한다.
      for (const id of Object.keys(patch.tilesets?.set ?? {})) {
        submitted.tilesets[id] = cloneTilesetSharingReferenceDocuments(persisted.tilesets[id]!);
      }
      const send = (includeBase: boolean) => electronBridge().project.saveMapPatch({
        projectDir: resolved.projectDir,
        baseSha: loadedSha,
        patch,
        ...(includeBase ? { baseSerialized: serialize(baseProject) } : {}),
        ...(input.changedMapIds ? { changedMapIds: input.changedMapIds } : {}),
      });
      // 해시가 맞으면 변경분만 보낸다. 다른 저장이 끼면 기준 문서를 한 번 더 보낸다.
      if (!ownsBaseline()) return { kind: "not-configured" };
      let result = await send(false);
      if (result.kind === "stale-base") {
        if (!ownsBaseline()) return { kind: "not-configured" };
        result = await send(true);
      }
      if (result.kind === "stale-base") throw new Error("저장 기준 문서가 서버와 달라 맵 패치를 적용하지 못했습니다");
      if (result.kind === "saved" && ownsBaseline()) loadedSha = result.sha256 ?? null;
      if (result.kind !== "saved") return result;
      const revision = result.revision === undefined ? {} : { revision: result.revision };
      return result.serialized
        ? { kind: "saved", project: deserialize(result.serialized), submitted, sha256: result.sha256, ...revision }
        : { kind: "saved", project: submitted, submitted, sha256: result.sha256, ...revision };
    },
    commits: {
      record(input: CommitInput, target?) {
        const resolved = requireOpened(target);
        return electronBridge().commits.record({
          projectDir: resolved.projectDir,
          identity: input.identity,
          reviewStatus: input.reviewStatus,
          summary: input.summary,
          ...(input.parentCommitId === undefined ? {} : { parentCommitId: input.parentCommitId }),
          toolNames: input.toolNames,
          ...(input.diff === undefined ? {} : { diff: input.diff }),
          ...(input.editActivity === undefined ? {} : { editActivity: input.editActivity }),
        });
      },
      list(limit, target?) {
        const resolved = requireOpened(target);
        return electronBridge().commits.list({ projectDir: resolved.projectDir, limit });
      },
      async hydrateTip(target?) {
        const resolved = requireOpened(target);
        return (await electronBridge().commits.list({ projectDir: resolved.projectDir, limit: 1 }))[0]?.commitId ?? null;
      },
      seedTip: () => {},
    },
    ai: {
      recordActivity(input: AiActivityInput, target?) {
        const resolved = requireOpened(target);
        return electronBridge().ai.recordActivity({
          projectDir: resolved.projectDir,
          logId: input.logId,
          ...(input.runId ? { runId: input.runId } : {}),
          channel: input.channel,
          instruction: input.instruction,
          ...(input.mapId ? { mapId: input.mapId } : {}),
          payload: input.payload,
        });
      },
      listActivity(limit, target?, options?) {
        const resolved = requireOpened(target);
        return electronBridge().ai.listActivity({ projectDir: resolved.projectDir, limit, ...(options?.runId ? { runId: options.runId } : {}) });
      },
      recordConversation(input: ConversationInput, target?) {
        const resolved = requireOpened(target);
        if (input.destinationProjectId === null) return Promise.resolve({ kind: "not-configured" });
        return electronBridge().ai.recordConversation({
          projectDir: resolved.projectDir,
          conversationId: input.conversationId,
          ...(input.destinationProjectId === undefined ? {} : { destinationProjectId: input.destinationProjectId }),
          title: input.title,
          model: input.model,
          ...(input.projectContextKey ? { projectContextKey: input.projectContextKey } : {}),
          entries: input.entries,
          savedAt: input.savedAt,
        });
      },
      listConversations(options: ConversationListOptions, target?) {
        const resolved = requireOpened(target);
        options.signal?.throwIfAborted();
        return electronBridge().ai.listConversations({ projectDir: resolved.projectDir, ...options });
      },
      loadConversation(conversationId, target?, signal?) {
        const resolved = requireOpened(target);
        signal?.throwIfAborted();
        return electronBridge().ai.loadConversation({ projectDir: resolved.projectDir, conversationId });
      },
      recordAnalysisRun(input: AiAnalysisRunInput, target?) {
        const resolved = requireOpened(target);
        return electronBridge().ai.recordAnalysisRun({
          projectDir: resolved.projectDir,
          tilesetId: input.tilesetId,
          selectedTiles: input.selectedTiles,
          promptContext: input.promptContext,
          result: input.result,
        });
      },
    },
    assets: {
      async put(bytes, meta) {
        const resolved = requireOpened(undefined);
        return await electronBridge().assets.put({ projectDir: resolved.projectDir, mime: meta.mime, extension: meta.extension, ...(meta.originalName ? { originalName: meta.originalName } : {}), ...(meta.kind ? { kind: meta.kind } : {}), bytes });
      },
      url(sha256) {
        return opened ? `${electronBridge().assetBaseUrl(opened.projectId)}${sha256}` : "";
      },
      list() {
        const resolved = requireOpened(undefined);
        return electronBridge().assets.list({ projectDir: resolved.projectDir });
      },
      pruneUnused(referenced) {
        const resolved = requireOpened(undefined);
        return electronBridge().assets.pruneUnused({ projectDir: resolved.projectDir, referenced });
      },
    },
  };
}
