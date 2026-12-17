import { adoptLatestLoadRepairReport, openedLoadRepairReport, type LoadRepairReport } from "@/project/loadRepairReport";
import { bootMark } from "@/util/bootMarks";
import { isContainerInsideCommand, moveCommandBetweenLists, resolveCommandListAtPath } from "@/editor/eventCommandPaths";
import { jsonEqual } from "@/util/structuralJson";
import { applySharedTileReferenceEntries, ensureSharedTileReferences, sharedTileReferencesTouch } from "./sharedTileReferences";
import { bootNormalizationMatches, currentBootNormalizationMarker, stampBootNormalization } from "./bootNormalization";
import { externalizeBundledReferenceImages } from "./bundledReferenceImages";
import { canWriteTeamProject } from './teamAccess';
import { mergeTeamProject, mergeTeamProjectPreferringLocal } from "./persistence/core/teamMerge";
import { diffProjectDocumentsSliced, type ProjectDocumentPatch } from "./persistence/core/projectPatch";
import { clearCopiedEventPage } from "@/editor/eventPageClipboard";
import { diagnosticObserved, diagnosticToken, publishDiagnostic } from "@/util/diagnosticObserver";
import { rewriteLegacyAdvancedDialogueInProject } from "@/project/io/rewriteLegacyDialogue";
import { createBlankProject } from "./defaults";
import { createFreshStarterBlankProject } from "./defaults/freshStarter";
// defaultProject 가 아니라 blankProject 에서 가져온다 — defaultProject 는 데모·쇼케이스 빌더 때문에
// 에디터 인테리어 파이프라인을 끌고, store 를 import 하는 테스트 669개가 그 비용을 물게 된다.
import { ensureSwitchVariableSlots } from "./defaults/blankProject";
import { ensureBundledResourceProfiles, ensureBundledTilesets, preloadAllBundledTilesetDefinitions, preloadBundledTilesetDefinitionsForNormalization, removeLegacyRmTileset, removeLegacySpriteReferences } from "./defaults/defaultAssets";
import { ensureCurrentMonsterArt, preloadCurrentMonsterArt } from "@/assets/currentMonsterArt";
import { reshapeJpCityMapBorders } from "./defaults/jpCityEdgeMigration";
import { hasPendingFacesetSheetRepair, repairUploadedFacesetSheets } from "@/assets/facesetSheetRepair";
import { separateInlineUploadedMedia } from "./persistence/inlineMediaRefs";
import { repairInteriorTransparentPropLayers } from "./defaults/interiorTransparentPropLayerRepair";
import { ensureDefaultDatabaseIconResources } from "./defaults/defaultDatabaseIconResources";
import { seedStarterStatesIfEmpty } from "./defaults/starterStates";
import { ensureBundledBattleAnimations, ensureRetroRosterRecords } from "./defaults/defaultDatabase";
import { repairFaceMatches } from "./faceMatchRepair";
import { canSaveDevProjectOverride, loadDevProjectOverride, saveDevProjectOverride } from "./devProjectPersistence";
import type { ProjectWriteAuthority } from "./spatial/saveRouting";
import type { SaveResult } from "./persistence/types";
import type { RemoteProjectTarget } from "./persistence/target";
import { isSharedDemoProjectId, SHARED_DEMO_PROJECT_ID } from "./sharedDemoProject";
import { committedEventView, eventWithoutDraft, projectViewWithoutEventDrafts, projectWithoutEventDrafts, projectWithoutEventDraftsSharingSharedDictionaries } from "./eventDrafts";
import { forgetTrustedSharedEntries, jsonContentDigest, primeSharedEntryDigests, shareContentDigests, sharedEntryDigest, trustSharedProjectEntries, withContentDigestEpoch, withTrustedSharedEntries, type ContentDigestEpoch } from "./persistence/core/contentDigest";
import { hasPendingDefaultTilesets, pendingDefaultTilesetBuilder } from "./defaults/lazyDefaultTilesets";
import { isPendingLazyTileset } from "./bundledTilesetLazy";
import { afterEditCanvasFirstPaint } from "@/util/bootSettled";
import { yieldToIdleSlice, yieldToTask } from "@/util/yieldToTask";
import { applyCleanedProjection, cloneCommandContainersForMove, projectWithEventRevision, cloneProjectForUpdate, cloneProjectSharingReferenceDocuments, finishProjectUpdate, trustStoreOwnedEntries } from "./projectClone";
import { assertCanonicalReplacement, ProjectRoutingError } from "./spatial/saveRouting";
import { SpatialPersistenceError, type MirrorStatus } from "./spatial/persistenceTypes";
import { applyAudioDescriptionDelta } from "./audioDescriptions";
import { applyMonsterMetadataDelta } from "./monsterMetadata";
import { serialize, serializeForComparison } from "./io";
import { projectWireView } from "./io/serialize";
import { forgetBundledTilesetDiffViews, primeBundledTilesetDiffViews } from "./bundledTilesetDiff";
import { seedBundledTilesetDigestsSliced } from "./bundledTilesetDigests";
import {
  applyEventDraftVault,
  applySessionEvents,
  clearEventDraftVault,
  loadEventDraftVaultFromLocalStorage,
  persistEventDraftVaultNow,
  preserveEventDraftsOnProject,
  syncEventDraftVaultFromProject,
} from "./eventDraftVault";
import { syncProjectToUrl } from "./projectUrl";
import type { DbPersistenceDisabledReason, PersistenceStatus as DbPersistenceStatus } from "./persistence/types";
import { projectRepository } from "./persistence/repository";
import { isLocalTarget, isRemoteTarget, sameProjectTarget, type ProjectTarget } from "./persistence/target";
import type { ProjectRepository } from "./persistence/types";
import { isAiBackgroundActivityActive, onAiBackgroundActivityIdle, recordManualProjectCommitAfterSave, resetManualProjectCommitBaseline } from "./projectCommitLog";
import { isMapGestureActive, subscribeMapGesture } from "@/editor/mapGestureState";
import { repairMapTreeOrphans } from "@/project/mapTree";
import { cloneExtraLayers } from "@/project/mapLayers";
import type { ReliefCellChange } from "./relief/changes";
import { restoreLockedTerrainCells } from "./terrainLocks";
import { isMediaSeparationOnly } from "@/project/mediaSeparationEquality";
import { randomUuid } from "@/util/id";
import { createLogger } from "@/util/logger";
import { setPixelEnemySheetProjectSource } from "@/assets/pixelEnemySheets";
import {
  recordEditActivity,
  type EditActivityField,
  type EditActivityOrigin,
} from "@/editor/editActivityLog";
import type { Command, GameEvent, GameMap, MapId, PersistedGameEvent, Project } from "./types";

const log = createLogger("store");

export type WorkingEventAdoption = {
  readonly mapId: MapId;
  readonly eventId: string;
  readonly expectedBody?: PersistedGameEvent | null;
};

export function hasChangedWorkingEventDraft(project: Project, adoptions: readonly WorkingEventAdoption[]): boolean {
  return adoptions.some(({ mapId, eventId, expectedBody }) => {
    if (expectedBody === undefined) return false;
    const event = project.maps[mapId]?.events.find(e => e.id === eventId);
    return !!event?.draft && !jsonEqual(eventWithoutDraft(event), expectedBody);
  });
}

export type ProjectChangeCell = {
  readonly x: number;
  readonly y: number;
  readonly layer: "lower" | "upper" | "event";
};

/**
 * 편집 행위의 의미 정보 — 관측용 부가 필드. 전부 optional 이라 기존 호출부 244곳은
 * 그대로 컴파일된다. 리스너는 이 필드를 보지 않는다(관측 초크포인트만 읽는다).
 *
 * 왜 descriptor 에 얹는가: mutation 초크포인트(`markLocalMutation`)는 "무엇이 바뀌었나" 는
 * 알 수 있지만 "왜 바뀌었나" 는 모른다. 인텐트는 호출자만 안다. 이미 91곳이 descriptor 를
 * 넘기고 있으므로 여기가 인텐트를 실어 보낼 가장 짧은 통로다.
 */
export type ProjectChangeAnnotation = {
  /** 사람이 읽는 행위 이름. 예: "커맨드 추가", "진영 ID 변경". */
  readonly label?: string;
  /** 누가 한 편집인가. 생략하면 "human". AI 경로가 사람으로 오귀속되는 걸 막는 축. */
  readonly origin?: EditActivityOrigin;
  /** 호출자가 **이미 계산해 둔** 필드 단위 변경만 넘긴다. 여기서 diff 를 계산하지 않는다. */
  readonly fields?: readonly EditActivityField[];
  readonly eventId?: string;
  /** 이 편집을 한 한 줄 이유. AI 툴 reason 또는 사람 편집 라벨에서 온다. */
  readonly reason?: string;
  /** 프로젝트 전체 교체 표시 — true면 프로젝트 단위 에디터 캐시가 무효화되고, false면 명시적으로 제외된다. */
  readonly projectSwitch?: boolean;
  /**
   * 이 편집기 밖(코딩 에이전트·다른 탭)의 저장을 받아 얹은 변경. `patch` 는 받기 전 기준본 → 받은 저장본의 차이이고,
   * 값은 지금 문서의 객체다. 실행 취소 기록이 이 차이를 자기 스냅숏에 얹어, Ctrl+Z 가 바깥 작업을 되돌리지 않게 한다.
   */
  readonly external?: { readonly patch: ProjectDocumentPatch };
};

export type ProjectChangeDescriptor =
  | ({
      readonly scope: "map";
      readonly mapId: MapId;
      readonly cells?: readonly ProjectChangeCell[];
      /** An existing event acquired draft metadata without changing its working body. */
      readonly eventDraftStarted?: true;
      readonly eventDraftDiscarded?: true;
      /** Array-only move; lets the event workbench refresh its List in place. */
      readonly eventCommandMove?: { readonly pageId: string };
      /** 높이(map.relief)만 바뀐 편집 — 높이 붓이 포인터 표본마다 낸다. 타일·이벤트·속성은 안 바뀐다. */
      readonly relief?: true;
    } & ProjectChangeAnnotation & ReliefCellChange)
  | ({ readonly scope: "database"; readonly collection?: string } & ProjectChangeAnnotation)
  | ({ readonly scope: "system" | "assets" | "project" } & ProjectChangeAnnotation);

/** Tile-grid-only edit (paint, fill, erase) or relief-brush edit: emitted per pointer sample, never touches events or metadata. */
export function isTileCellChange(change: ProjectChangeDescriptor | undefined): boolean {
  if (change?.scope !== "map") return false;
  if (change.eventId) return false;
  if (change.relief === true) return true;
  if (!change.cells?.length) return false;
  return change.cells.every((cell) => cell.layer !== "event");
}

/** 맵 안의 이벤트만 추가·수정·삭제된 통지인가(타일셋·기물 카탈로그·맵 구조는 그대로). */
export function isEventOnlyMapChange(change: ProjectChangeDescriptor | undefined): boolean {
  if (change?.scope !== "map") return false;
  if (change.eventId) return true;
  return Boolean(change.cells?.length) && change.cells!.every((cell) => cell.layer === "event");
}

/** Identity of the project that is actually loaded in this editor session. */
export type ProjectIdentity =
  | { readonly kind: "remote"; readonly id: string }
  | { readonly kind: "local-session"; readonly id: string };

type Listener = (project: Project, change: ProjectChangeDescriptor) => void;
type AutoSaveListener = (state: AutoSaveState) => void;

export type AutoSaveState =
  | { readonly kind: "idle" }
  | { readonly kind: "pending" }
  | { readonly kind: "saving" }
  | { readonly kind: "saved"; readonly at: number }
  | {
      readonly kind: "error";
      readonly message: string;
      readonly retryCount?: number;
      readonly code?: "session-not-persisted";
    };

/** contentIdentity prefix for an accepted save whose content could not be normalized; never equals a real SHA-256. */
const UNAVAILABLE_CONTENT_IDENTITY = "unavailable:";

/** In-memory accepted-save token; contains no credentials or mutable project data. */
export type ProjectPersistenceReceipt = {
  readonly revisionId: string;
  readonly projectId: string;
  readonly mutationGeneration: number;
  /**
   * Content digest of the saved form (drafts dropped, wire view). Same value ⇔ same saved JSON (key order ignored).
   * Computed on first read from the accepted (never-mutated) baseline — see persistCurrent.
   */
  readonly contentIdentity: string;
  readonly sha256?: string;
  readonly serverRevision?: number;
};

export type ProjectPersistenceRecovery =
  | { readonly kind: "ready"; readonly mirror?: MirrorStatus }
  | { readonly kind: "blocked"; readonly error: SpatialPersistenceError | ProjectRoutingError; readonly actions: readonly ["reload", "export-copy"] };

export type ProjectPersistenceProof =
  | { readonly kind: "verified"; readonly receipt: ProjectPersistenceReceipt; readonly isCurrent: boolean }
  | { readonly kind: "mismatch"; readonly receipt: ProjectPersistenceReceipt; readonly reason: "target" | "content" }
  | { readonly kind: "disabled" | "cancelled"; readonly receipt: ProjectPersistenceReceipt }
  | { readonly kind: "failed"; readonly receipt: ProjectPersistenceReceipt; readonly message: string };

export type ProjectFlushResult =
  | { readonly kind: "disabled" }
  | { readonly kind: "not-loaded" }
  | { readonly kind: "not-configured" }
  | { readonly kind: "conflict"; readonly conflicts: readonly { readonly mapId: string; readonly name: string }[] }
  // A clean flush after load may have no accepted-save receipt. Never invent proof from it.
  // written:false identifies a dirty flush whose document patch ended up empty.
  | { readonly kind: "saved"; readonly written?: false; readonly sha256?: string; readonly receipt?: ProjectPersistenceReceipt }
  /** written:false = 이 세션(fresh/blank 등)은 기록을 건너뛰었다. 성공 토스트를 띄우면 안 된다. */
  | { readonly kind: "saved-local"; readonly written?: boolean };

export type ProjectDbReconnectResult =
  | { readonly kind: "connected"; readonly source: "remote" }
  | { readonly kind: "failed"; readonly message: string }
  | { readonly kind: "not-configured" };

/** Stable result for switching the singleton to a new remote project. */
export type LoadNewRemoteProjectResult = {
  readonly projectId: string | null;
};

export type TransactionalNewRemoteProjectDependencies = {
  readonly createProjectId: () => string;
  readonly reloadTarget: (config: RemoteProjectTarget) => Promise<Project | null>;
  readonly saveTarget: (project: Project, config: RemoteProjectTarget) => Promise<SaveResult>;
};

export class NewRemoteProjectTransactionError extends Error {
  constructor(
    readonly stage: "flush" | "configuration" | "save" | "reload" | "verify" | "concurrent-edit" | "commit" | "cancelled",
    message: string,
    cause?: unknown,
  ) {
    super(message, { cause });
    this.name = "NewRemoteProjectTransactionError";
  }
}

/** Stable result for an explicit remote reload, including observed target ID only. */
export type ReloadFromRemoteResult =
  | { readonly kind: "reloaded"; readonly title: string; readonly projectId: string }
  | { readonly kind: "not-configured"; readonly projectId: string | null }
  | { readonly kind: "disabled"; readonly projectId: string | null; readonly reason: string }
  | { readonly kind: "cancelled"; readonly projectId: string | null }
  | { readonly kind: "failed"; readonly message: string; readonly projectId: string | null };

export type DeepReadonly<T> =
  T extends (...args: any[]) => unknown
    ? T
    : T extends ReadonlyMap<infer Key, infer Value>
      ? ReadonlyMap<DeepReadonly<Key>, DeepReadonly<Value>>
      : T extends ReadonlySet<infer Item>
        ? ReadonlySet<DeepReadonly<Item>>
        : T extends readonly (infer Item)[]
          ? readonly DeepReadonly<Item>[]
          : T extends object
            ? { readonly [Key in keyof T]: DeepReadonly<T[Key]> }
            : T;

export type ProjectE2EEffectiveTarget = {
  readonly projectId: string;
  readonly url: string;
};

/** Detached, runtime-immutable evidence only; none of these fields are persisted in Project. */
export type ProjectE2ESnapshot = {
  readonly canonicalPayload: string;
  readonly effectiveTarget: ProjectE2EEffectiveTarget;
  readonly project: DeepReadonly<Project>;
};

export class DbConnectionRequiredError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "DbConnectionRequiredError";
  }
}

/** 부트가 dev showcase 팩토리를 주입한다. 미설정이면 showcase 경로가 없다. */
export type DevProjectFactory = () => Project | null;
let devProjectFactory: DevProjectFactory | null = null;
export function setDevProjectFactory(factory: DevProjectFactory | null): void {
  devProjectFactory = factory;
}
class ProjectStore {
  private currentValue: Project | null = null;
  /**
   * 로드 전 자리표시 프로젝트는 처음 읽을 때 만든다. 생성자에서 만들면 부팅마다 load() 가
   * 곧바로 버리는 빈 프로젝트를 한 벌 더 지었다(2026-09-26 실측 약 0.4~1s, 타일셋 30여 벌).
   */
  private get current(): Project {
    return this.currentValue ??= createBlankProject();
  }
  private set current(project: Project) {
    this.currentValue = project;
  }
  private listeners = new Set<Listener>();
  private autoSaveListeners = new Set<AutoSaveListener>();
  private autoSaveTimer: ReturnType<typeof setTimeout> | null = null;
  private autoSaveRetryTimer: ReturnType<typeof setTimeout> | null = null;
  private autoSaveState: AutoSaveState = { kind: "idle" };
  private lastSavedAt: number | null = null;
  // 마지막 편집 뒤 이만큼 조용하면 저장한다. 편집마다 타이머를 다시 걸어 연속 획은 한 저장으로 묶인다.
  // 4s 는 첫 칠하기가 「저장됨」까지 걸리는 시간의 절반이었다(2026-09-26 실측, 획을 뗄 뒤 6.9s 에 저장 시작).
  private readonly autoSaveDelayMs = 1500;
  private readonly autoSaveRetryBaseDelayMs = 10_000;
  private readonly autoSaveRetryMaxDelayMs = 120_000;
  private autoSaveRetryCount = 0;
  private healthCheckTimer: ReturnType<typeof setInterval> | null = null;
  private healthCheckLineage = 0;
  private readonly healthCheckIntervalMs = 30_000;
  private boundOnlineHandler: (() => void) | null = null;
  private loaded = false;
  private remotePersistenceEnabled = true;
  private remotePersistenceDisabledReason: DbPersistenceDisabledReason | null = null;
  private persistedBaseline: Project | null = null;
  private writeAuthority: ProjectWriteAuthority | null = null;
  private persistenceRecovery: ProjectPersistenceRecovery = { kind: "ready" };
  private lastPersistenceReceipt: ProjectPersistenceReceipt | null = null;
  /** Host revision written by this editor's last accepted save; its content is already in memory. */
  private lastSavedHostRevision: number | null = null;
  /** Load/adoption lineage is separate from the local-edit counter used by catch-up saves. */
  private contentLineage = 0;
  private readonly persistenceTargets = new WeakMap<ProjectPersistenceReceipt, {
    readonly target: ProjectTarget;
    readonly contentLineage: number;
    readonly projectAtSubmit: Project;
  }>();
  private persistInFlight: Promise<ProjectFlushResult> | null = null;
  private persistInFlightLineage = 0;
  // 마지막 "실제 저장"(원격 업서트 또는 dev override 기록) 이후 변경이 있는가 —
  // beforeunload 미저장 경고(도그푸딩 결함 ⑧)의 근거. 저장이 스킵되는 모드(fresh/blank)
  // 에서는 flush가 saved-local을 돌려줘도 실제 기록이 없으므로 true로 남는다.
  private dirtySinceLastPersist = false;
  private projectEditHolds = 0;
  private externalConflict: readonly string[] | null = null;
  /** Bumps on every local edit. Used so in-flight remote saves cannot rewind paint. */
  private mutationGeneration = 0;
  /**
   * Read-only player snapshot used by editor sandbox tests. Mutations and every
   * persistence path continue to operate on `current`, so a test run cannot
   * commit or remotely flush the snapshot.
   */
  private readOnlyProjectSnapshot: Project | null = null;
  private loadedRemoteProjectId: string | null = null;
  private localProjectSessionId = randomUuid();
  /**
   * 첫 화면 뒤로 미룬 부팅 정규화(load({ deferBootNormalization: true }) — 표식이 지금 빌드와 안 맞는 문서).
   * 끝날 때까지 모든 저장(persistCurrent)과 조수 기준 캡처(whenBootNormalized)는 기다린다 — 정규화 안 된 문서는 저장되지 않는다.
   * 실패하면 `failed` 가 남아 저장이 계속 거절된다(정규화 안 된 문서를 덮어쓰지 않는다).
   */
  private deferredBootNormalization: { readonly lineage: number; promise: Promise<void> | null; failed: unknown } | null = null;
  /** load() 가 빈 로컬 폴더에 새로 지은 시작 프로젝트(아직 저장 전). 그 뒤 문서가 바뀌면 같은 객체가 아니므로 저절로 틀린다. */
  private freshSeededProject: Project | null = null;

  /** 부를 때마다 고른다 — 테스트가 import 뒤 setProjectRepositoryForTest 로 바꿔 끼우기 때문이다. */
  private get repository(): ProjectRepository {
    return projectRepository();
  }

  constructor() {
    this.boundOnlineHandler = () => this.onNetworkRestored();
    // 존재만 보지 않고 **능력**을 본다. 테스트가 심는 부분 스텁 window 에는 addEventListener 가
    // 없어서 `typeof window !== "undefined"` 만으로는 생성자가 던졌고, 그 결과 저장/로드
    // 테스트 10여 건이 아예 실행되지 않았다(안전망이 조용히 사라진 상태였다).
    // regionTaskStatus.ts 가 이미 쓰는 관례와 맞춘다.
    if (typeof window !== "undefined" && typeof window.addEventListener === "function") {
      window.addEventListener("online", this.boundOnlineHandler);
    }
  }

  /**
   * `deferBootNormalization`: 편집기 부팅(src/app/mode.ts)만 켠다. 표식이 안 맞는 문서(새 빌드 첫 실행)의 정규화를 첫 화면 뒤로 미룬다 —
   * 새 빌드 첫 실행마다 정규화기·내용 요약이 편집 화면 앞에서 7~10s 를 막았다(2026-10-25 실측, ~/claude-viz/app-startup-audit.html).
   * 저장·조수 기준 캡처는 정규화가 끝날 때까지 기다린다(whenBootNormalized). 끄면(기본, 테스트·헤드리스) 예전처럼 load 가 정규화까지 마친다.
   */
  async load(options: { readonly deferBootNormalization?: boolean } = {}): Promise<Project> {
    let seededNewLocalProject = false;
    let mayDeferNormalization = false;
    try {
      const devShowcaseProject = devProjectFactory?.() ?? null;
      if (devShowcaseProject) {
        this.adoptProject(loadDevProjectOverride() ?? devShowcaseProject, { restoreVault: true });
        this.beginLocalProjectSession();
        this.remotePersistenceEnabled = false;
        this.remotePersistenceDisabledReason = "dev-showcase";
      } else {
        const status = this.repository.status(null);
        if (status.kind === "not-configured") {
          this.remotePersistenceEnabled = false;
          this.remotePersistenceDisabledReason = null;
          this.persistedBaseline = null;
          throw new DbConnectionRequiredError("온라인 저장 설정이 필요합니다.");
        } else {
          if (options.deferBootNormalization === true) this.repository.preferDeferredDigests?.();
          const { project, authority, target } = await this.readRemoteProject();
          adoptLatestLoadRepairReport();
          bootMark("project-read");
          if (!project && target !== null && isLocalTarget(target)) {
            // 비어 있는 로컬 폴더는 "새 프로젝트"다 — 호스트(앱·로컬 서버)가 폴더를
            // 열어줬는데 "작업을 찾지 못함" 오류로 떨어지면 온라인 선택지가 없는 패키징
            // 앱이 DB 연결 화면에 갇힌다(2026-09-17 패키징 실측: db-required-panel).
            // 빈 문서를 채택하고 dirty 로 둬 첫 flush 가 폴더에 심는다.
            // 번들 타일셋은 구운 «정규화한 새 타일셋»에서 지연으로 만든다 — 정의 약 47MB 를 읽고 74MiB 를 짓지 않는다(freshStarter.ts).
            this.adoptProject(await createFreshStarterBlankProject(), { restoreVault: false });
            this.loadedRemoteProjectId = target.projectId;
            this.writeAuthority = { mode: "legacy", target };
            this.remotePersistenceEnabled = true;
            this.remotePersistenceDisabledReason = null;
            this.persistedBaseline = null;
            seededNewLocalProject = true;
            resetManualProjectCommitBaseline(this.current);
            this.syncProjectUrlBar();
          } else if (!project) {
            this.remotePersistenceEnabled = true;
            this.remotePersistenceDisabledReason = null;
            this.persistedBaseline = null;
            throw new DbConnectionRequiredError("선택한 작업을 찾지 못했습니다.");
          } else {
            this.adoptProject(project, { restoreVault: true });
            mayDeferNormalization = options.deferBootNormalization === true;
            const loadedProjectId = target?.projectId;
            const sharedDemo = isSharedDemoProjectId(loadedProjectId);
            // 공용 데모 행은 어떤 경로로 열리든 읽기 전용이다 — ?project= 딥링크나
            // 작업 선택 목록에서 골라도 쓰기 권한·자동저장을 쥐지 않는다.
            this.writeAuthority = sharedDemo ? null : authority;
            if (loadedProjectId) this.loadedRemoteProjectId = loadedProjectId;
            else this.beginLocalProjectSession();
            this.remotePersistenceEnabled = !sharedDemo;
            this.remotePersistenceDisabledReason = sharedDemo ? "shared-demo" : null;
            // 정규화를 건너뛰는 문서(표식이 맞는 문서)는 타일셋·업로드 자산 항목이 제자리에서 바뀌지 않는다 — 기준본이 항목을
            // 공유해도 된다(복제 1.5s 절약, projectWithoutEventDraftsSharingSharedDictionaries). 정규화가 돌 문서는 예전처럼 통째로 복제한다.
            const sharesDictionaries = bootNormalizationMatches(this.current, currentBootNormalizationMarker()) && !hasPendingFacesetSheetRepair(this.current);
            this.persistedBaseline = sharedDemo ? null : this.baselineFrom(this.current, { shareDictionaries: sharesDictionaries });
            resetManualProjectCommitBaseline(this.current);
            this.syncProjectUrlBar();
          }
        }
      }
      this.loaded = true;
      this.dirtySinceLastPersist = false;
      // Defer remote rewrite of normalize fixes so boot is not blocked on Tailscale/dbserver RTT.
      this.dirtySinceLastPersist = false;
      // 방금 채택한 새 로컬 프로젝트는 폴더에 문서가 없다 — 첫 flush 대상으로 dirty 를 되돌린다.
      if (seededNewLocalProject && canWriteTeamProject()) this.dirtySinceLastPersist = true;
      if (mayDeferNormalization && canWriteTeamProject() && !bootNormalizationMatches(this.current, currentBootNormalizationMarker())) {
        // 첫 화면 뒤에 돈다. 그 전에 저장·조수 실행이 오면 그쪽이 먼저 시작시키고 기다린다.
        const pending = { lineage: this.contentLineage, promise: null, failed: undefined };
        this.deferredBootNormalization = pending;
        bootMark("project-normalization-deferred");
        afterEditCanvasFirstPaint(() => { void this.whenBootNormalized().catch(() => undefined); });
      } else {
        await this.normalizeCurrentProject({ persistIfChanged: false });
      }
      bootMark("project-normalized");
      this.freshSeededProject = seededNewLocalProject ? this.current : null;
    } catch (error) {
      if (error instanceof DbConnectionRequiredError) {
        this.loaded = false;
        throw error;
      }
      this.remotePersistenceEnabled = false;
      this.remotePersistenceDisabledReason = "load-failed";
      log.error("Canonical project load failed", error);
      throw error;
    }
    this.loaded = true;
    // A pending local edit still owns its autosave; only then may the flag clear.
    // Canonical targets keep it for the authority-owned flush path.
    if (this.dirtySinceLastPersist) this.scheduleAutoSave();
    else if (this.writeAuthority?.mode !== "canonical") this.dirtySinceLastPersist = false;
    // blank/fresh 는 아직 한 글자도 안 고쳤어도 저장된 적이 없다. idle 을 「저장됨」으로 그리지 않는다.
    if (!this.dirtySinceLastPersist && this.tabOnlySession()) this.setAutoSaveState(nonPersistentSessionAutoSaveState());
    this.emit({ scope: "project" });
    return this.current;
  }

  isLoaded(): boolean {
    return this.loaded;
  }

  /** 지금 문서가 load() 가 빈 로컬 폴더에 지은 그대로의 시작 프로젝트인가(편집·교체·저장 전후 구분 없이 객체가 같을 때만). */
  isFreshSeededProject(): boolean {
    return this.freshSeededProject !== null && this.freshSeededProject === this.current;
  }

  /** 미룬 부팅 정규화가 없거나 끝났으면 바로 풀린다. 아직이면 시작시키고 끝날 때까지 기다린다. 실패했으면 그 오류로 거절한다. */
  whenBootNormalized(): Promise<void> {
    const pending = this.deferredBootNormalization;
    if (!pending) return Promise.resolve();
    if (pending.lineage !== this.contentLineage) {
      // 문서가 통째로 바뀌었다(재연결·전체 교체) — 그 경로가 자기 정규화를 맡는다.
      this.deferredBootNormalization = null;
      return Promise.resolve();
    }
    if (pending.failed !== undefined) return Promise.reject(pending.failed);
    pending.promise ??= this.runDeferredBootNormalization(pending);
    return pending.promise;
  }

  private async runDeferredBootNormalization(pending: { readonly lineage: number; promise: Promise<void> | null; failed: unknown }): Promise<void> {
    // 같은 틱에 끝내지 않는다 — 부르는 쪽(첫 화면 콜백·저장)이 먼저 자기 일을 마치게.
    await Promise.resolve();
    if (pending.lineage !== this.contentLineage) {
      if (this.deferredBootNormalization === pending) this.deferredBootNormalization = null;
      return;
    }
    bootMark("deferred-normalization-start");
    try {
      const generation = this.mutationGeneration;
      await this.normalizeCurrentProject({ persistIfChanged: false });
      bootMark("deferred-normalization-done");
      if (this.deferredBootNormalization === pending) this.deferredBootNormalization = null;
      // 편집 화면은 정규화 전 문서로 그려졌다 — 바뀐 것이 있으면 다시 그리게 알린다.
      if (this.mutationGeneration !== generation) this.emit({ scope: "project" });
    } catch (error) {
      pending.failed = error;
      log.error("Deferred boot normalization failed — saves stay blocked", error);
      throw error;
    } finally {
      if (this.deferredBootNormalization === pending && pending.failed === undefined && pending.lineage !== this.contentLineage) this.deferredBootNormalization = null;
    }
  }

  /**
   * 호스트(앱·로컬 서버)가 폴더를 열어둔 채 이 렌더러를 띄웠는가.
   *
   * 첫 방문 게이트가 이걸 봐야 한다 — 호스트가 폴더를 열어줬는데도 "이 기기에 저장된 선택이
   * 없다"는 이유로 원격 공용 데모를 부르면, 원격 설정이 없는 패키징 앱에서는 CSP 가 그 fetch 를
   * 막아 **로드 실패 화면**으로 떨어진다(2026-09-16 패키징 실측). 채택된 로컬 정본이 있으면
   * 그게 곷 사용자의 작업이다.
   */
  hasAdoptedLocalProject(): boolean {
    return this.repository.currentTarget() !== null;
  }

  /**
   * 현재 저장 대상이 로컬 폴더 정본인가(원격 project storage 행이 아님).
   *
   * 협업 락·원격 전용 표면이 판별에 쓴다 — `isRemotePersistenceEnabled()` 는 로컬 폴더에서도
   * true(폴더가 곧 저장소)라 "원격에 쓰는가"의 답이 아니다. 로컬 정본은 단일 작성자라
   * 다중 세션 락이 의미 없고, 원격 자격이 빌드에 박혀 있으면 CSP 에 막히는 REST 호출만
   * 나간다(2026-09-17 패키징 실측).
   */
  usesLocalProjectFolder(): boolean {
    const target = this.repository.currentTarget();
    return target !== null && isLocalTarget(target);
  }

  // 부팅 실패 복구(도그푸딩 결함 ②): 로드 실패 상태에서 대체 프로젝트(예제/빈)를 메모리로 연다.
  // 깨진 원격/로컬 프로젝트를 덮어쓰지 않도록 원격 저장은 끈 채 시작한다 —
  // 사용자는 이후 DB 연결 설정에서 명시적으로 다시 연결/저장할 수 있다.
  async loadFallbackProject(project: Project): Promise<void> {
    this.adoptProject(project, { restoreVault: true });
    this.beginLocalProjectSession();
    this.remotePersistenceEnabled = false;
    this.remotePersistenceDisabledReason = "load-failed";
    this.persistedBaseline = null;
    this.loaded = true;
    this.dirtySinceLastPersist = false;
    await this.normalizeCurrentProject();
    this.emit({ scope: "project" });
  }

  /**
   * 첫 방문 공용 데모를 읽기 전용으로 연다.
   *
   * 일반 load() 와 다른 점: ?project=/선택 저장을 쓰지 않고, 쓰기 권한을
   * 아예 쥐지 않는다(writeAuthority=null + remotePersistenceEnabled=false).
   * 방문자의 편집은 메모리에만 머물고 자동저장·flush·락 경로는 전부 비활성이라
   * 공용 행을 덮어쓸 수 없다. 편집은 "편집용 사본"(loadNewRemoteProjectTransactionally)에서만.
   *
   * 행이 없거나 읽기가 실패하면 null — 호출자(mode.ts)가 기존 첫 방문 경로로 폴백한다.
   * 데모 부재가 부팅을 벨리면 안 되므로 여기서 throw 하지 않는다.
   */
  async loadSharedDemo(): Promise<Project | null> {
    const base = this.repository.currentTarget();
    if (!base || !isRemoteTarget(base)) return null;
    const target: RemoteProjectTarget = { ...base, projectId: SHARED_DEMO_PROJECT_ID };
    let snapshot;
    try {
      snapshot = await this.repository.loadSnapshot(target);
    } catch (error) {
      log.warn("공용 데모 읽기 실패 — 첫 방문 폴백 경로로 진행", error);
      return null;
    }
    if (!snapshot) return null;
    this.adoptProject(snapshot.project, { restoreVault: false });
    this.writeAuthority = null;
    // Identity stays "remote/demo" so a fork's concurrent-edit guard anchors to
    // the demo; the row is unreachable for writes either way.
    this.loadedRemoteProjectId = SHARED_DEMO_PROJECT_ID;
    this.remotePersistenceEnabled = false;
    this.remotePersistenceDisabledReason = "shared-demo";
    this.persistedBaseline = null;
    this.loaded = true;
    this.dirtySinceLastPersist = false;
    await this.normalizeCurrentProject({ persistIfChanged: false });
    this.emit({ scope: "project", projectSwitch: true });
    return this.current;
  }

  /** 현재 세션이 공용 데모(읽기 전용)인가 — 토스트/배너/포크 표면의 판정 근거. */
  isSharedDemoSession(): boolean {
    return this.remotePersistenceDisabledReason === "shared-demo";
  }

  // 테스트 전용: loaded 플래그와 원격 저장 활성화 상태를 직접 제어.
  // store.load()가 project storage 네트워크/인증에 결합되어 있어 단위 테스트에서
  // flush()/persistCurrent() 경로만 격리하려 검증할 때 사용한다.
  /** @internal */
  isRemotePersistenceEnabled(): boolean {
    return this.remotePersistenceEnabled;
  }

  /**
 * 이 세션이 원격 행을 향하는가 — 원격 전용 표면(원격 어댑터 이관 도구 등)의 게이트다.
 * 로컬 폴더 정본에는 원격 자격증명이 없다. `isRemotePersistenceEnabled` 로 대신 걸면
 * 로컬 세션에서도 참이 되어 원격 전용 코드가 자격증명을 찾게 된다.
 */
  isRemoteProjectSession(): boolean {
    const target = this.repository.currentTarget();
    return target !== null && isRemoteTarget(target);
  }

  _setPersistenceStateForTest(state: { loaded: boolean; remotePersistenceEnabled?: boolean; disabledReason?: DbPersistenceDisabledReason | null }): void {
    this.loaded = state.loaded;
    if (state.remotePersistenceEnabled !== undefined) this.remotePersistenceEnabled = state.remotePersistenceEnabled;
    if (state.disabledReason !== undefined) this.remotePersistenceDisabledReason = state.disabledReason;
  }

  /** 마지막 로드가 조용히 고친 것. 고친 것이 없으면 total 0. 아직 로드 전이면 null. */
  getLoadRepairReport(): LoadRepairReport | null {
    return openedLoadRepairReport();
  }

  getCurrent(): Project {
    return this.readOnlyProjectSnapshot ?? this.current;
  }

  /**
   * 이 프로젝트가 지금 스토어의 프로젝트이고, 그 타일셋·업로드 자산 항목이 더는 제자리에서 바뀌지 않는가(projectClone 계약).
   * 미룬 부팅 정규화가 남아 있으면 아니다 — 정규화기(ensure*)는 타일셋 항목을 제자리에서 고친다(normalizeCurrentProject).
   * 참일 때만 그 항목을 객체째 공유하는 사본을 만들 수 있다(projectClone.trustStoreOwnedEntries).
   */
  ownsSettledEntriesOf(project: Project): boolean {
    return project === this.getCurrent() && this.deferredBootNormalization === null;
  }

  /** Client-local authored revision, not a save receipt or a remote writer lease. */
  getVersionToken(): Readonly<{ lineage: number; generation: number }> {
    return Object.freeze({ lineage: this.contentLineage, generation: this.mutationGeneration });
  }

  getProjectIdentity(): ProjectIdentity {
    return this.loadedRemoteProjectId
      ? { kind: "remote", id: this.loadedRemoteProjectId }
      : { kind: "local-session", id: this.localProjectSessionId };
  }

  /**
   * Temporarily exposes an in-memory project to read-only runtime consumers.
   * Store updates, autosave, export projections, and project storage persistence keep
   * using the canonical `current` project. The returned release is idempotent.
   */
  beginReadOnlyProjectSnapshot(project: Project, options: { readonly owned?: boolean } = {}): () => void {
    const previous = this.readOnlyProjectSnapshot;
    // owned: 호출자가 방금 만든 사본이라 아무도 고치지 않는다(플레이 예비검사의 draft) — 큰 프로젝트에서 두 번째 복사가 0.5초 걸렸다.
    const snapshot = options.owned ? project : structuredClone(project);
    this.readOnlyProjectSnapshot = snapshot;
    let released = false;
    return () => {
      if (released) return;
      released = true;
      if (this.readOnlyProjectSnapshot === snapshot) this.readOnlyProjectSnapshot = previous;
    };
  }

  /** Narrow E2E observation seam. It never exposes credentials or a live Project reference. */
  getE2ESnapshot(): ProjectE2ESnapshot {
    const project = structuredClone(projectWithoutEventDrafts(this.current));
    // 대상은 세션의 저장소가 정본이다. 설정을 읽지 않으므로 로컬 세션에서도 사실대로 나온다.
    const target = this.repository.currentTarget();
    const remote = target !== null && isRemoteTarget(target) ? target : null;
    return deepFreeze({
      canonicalPayload: serialize(project),
      effectiveTarget: {
        projectId: remote?.projectId ?? "",
        url: (remote?.url ?? "").replace(/\/$/, ""),
      },
      project,
    });
  }

  getDbPersistenceStatus(): DbPersistenceStatus {
    return this.repository.status(this.remotePersistenceDisabledReason);
  }

  /** Explicit raw activation. Ambiguous local edits require recovery, never marker-only token adoption. */
  async activateSpatialAuthoring(): Promise<ProjectFlushResult> {
    if (!canWriteTeamProject()) return { kind: "disabled" };
    const repository = this.repository;
    const target = repository.currentTarget();
    if (!this.loaded || !this.remotePersistenceEnabled || !target || !this.writeAuthority
      || !sameProjectTarget(this.writeAuthority.target, target)) {
      throw new ProjectRoutingError("authority-required", "Load the legacy target before explicit activation.");
    }
    const activateLegacy = repository.activateLegacy;
    if (!activateLegacy) throw new ProjectRoutingError("authority-required", "This storage cannot activate a legacy target.");
    if (this.persistInFlight) throw new ProjectRoutingError("activation-stale", "A save is in progress; activation must start from an independent raw capture.");
    if (this.persistenceRecovery.kind === "blocked" && this.persistenceRecovery.error.code === "activation-stale") {
      throw this.persistenceRecovery.error;
    }
    const lineage = this.contentLineage;
    const generation = this.mutationGeneration;
    if (this.autoSaveTimer) { clearTimeout(this.autoSaveTimer); this.autoSaveTimer = null; }
    this.clearAutoSaveRetry();
    if (this.dirtySinceLastPersist) {
      const error = new ProjectRoutingError("activation-stale", "Local edits must be saved or copied before activation. Reload explicitly before trying again.");
      this.persistenceRecovery = { kind: "blocked", error, actions: ["reload", "export-copy"] };
      this.setAutoSaveState({ kind: "error", message: autoSaveErrorMessage(error) });
      throw error;
    }
    const run = (async (): Promise<ProjectFlushResult> => {
      try {
        const saved = await activateLegacy.call(repository, target);
        if (this.contentLineage !== lineage || !sameProjectTarget(target, this.repository.currentTarget())) return saved;
        if (this.mutationGeneration !== generation) {
          throw new ProjectRoutingError("activation-stale", "The remote activation was accepted, but newer local edits were not adopted or published. Reload or export a copy before saving.", {
            projectId: target.projectId, sha256: saved.sha256, mirror: saved.mirror,
            ...(saved.authority.mode === "canonical" && saved.authority.revision !== undefined ? { serverRevision: saved.authority.revision } : {}),
          });
        }
        this.writeAuthority = saved.authority;
        this.persistedBaseline = this.baselineFrom(saved.project);
        this.lastPersistenceReceipt = null;
        this.lastSavedHostRevision = null;
        this.persistenceRecovery = { kind: "ready", mirror: saved.mirror };
        this.current = preserveEventDraftsOnProject(saved.project, this.current);
        syncEventDraftVaultFromProject(this.current);
        persistEventDraftVaultNow();
        this.dirtySinceLastPersist = false;
        this.setAutoSaveState({ kind: "saved", at: Date.now() });
        this.emit({ scope: "project", origin: "system", projectSwitch: false });
        return saved;
      } catch (error) {
        if (this.contentLineage === lineage && sameProjectTarget(target, this.repository.currentTarget())) {
          if (error instanceof SpatialPersistenceError || error instanceof ProjectRoutingError) {
            this.persistenceRecovery = { kind: "blocked", error, actions: ["reload", "export-copy"] };
          }
          this.setAutoSaveState({ kind: "error", message: autoSaveErrorMessage(error) });
        }
        throw error;
      } finally { this.persistInFlight = null; }
    })();
    this.persistInFlight = run;
    return run;
  }

  getPersistenceRecovery(): ProjectPersistenceRecovery {
    return this.persistenceRecovery;
  }

  getAutoSaveState(): AutoSaveState {
    return this.autoSaveState;
  }

  // 마지막 실제 저장 이후 미저장 변경이 있는가(결함 ⑧ — 창 닫기 경고 근거).
  hasUnsavedChanges(): boolean {
    return this.dirtySinceLastPersist;
  }

  /** Hold authored edits while the current document is being saved or replaced. */
  holdProjectEdits(): () => void {
    this.projectEditHolds += 1;
    let released = false;
    return () => {
      if (released) return;
      released = true;
      this.projectEditHolds -= 1;
    };
  }

  private canEditProject(): boolean {
    return this.projectEditHolds === 0 && canWriteTeamProject();
  }

  public isProjectEditable(): boolean {
    return this.canEditProject();
  }

  /** 새 폴더가 열렸거나 확인한 예제로 이동하는 순간, 이전 문서의 저장·재시도 권한을 끝낸다. */
  leaveProjectSession(): void {
    this.contentLineage += 1;
    this.loaded = false;
    this.remotePersistenceEnabled = false;
    this.remotePersistenceDisabledReason = null;
    this.writeAuthority = null;
    this.deferredBootNormalization = null;
    this.persistedBaseline = null;
    this.dirtySinceLastPersist = false;
    if (this.autoSaveTimer) clearTimeout(this.autoSaveTimer);
    this.autoSaveTimer = null;
    this.clearAutoSaveRetry();
    this.stopHealthCheck();
  }

  subscribeAutoSave(listener: AutoSaveListener): () => void {
    this.autoSaveListeners.add(listener);
    return () => this.autoSaveListeners.delete(listener);
  }

  async reconnectRemotePersistence(): Promise<ProjectDbReconnectResult> {
    const status = this.repository.status(null);
    if (status.kind !== "ready") return { kind: "not-configured" };
    try {
      const { project, authority } = await this.readRemoteProject();
      if (project) {
        const sharedDemo = isSharedDemoProjectId(status.projectId);
        this.contentLineage += 1;
        this.lastPersistenceReceipt = null;
        this.lastSavedHostRevision = null;
        this.current = preserveEventDraftsOnProject(project, this.current);
        clearCopiedEventPage();
        syncEventDraftVaultFromProject(this.current);
        // 재연결도 공용 데모 행을 쓰기 가능하게 만들지 않는다 — 대상이 데모면 읽기 전용 유지.
        this.remotePersistenceEnabled = !sharedDemo;
        this.remotePersistenceDisabledReason = sharedDemo ? "shared-demo" : null;
        this.loadedRemoteProjectId = status.projectId;
        this.writeAuthority = sharedDemo ? null : authority;
        this.persistenceRecovery = { kind: "ready" };
        this.loaded = true;
        if (this.writeAuthority?.mode === "canonical") {
          this.persistedBaseline = this.baselineFrom(this.current);
          this.dirtySinceLastPersist = false;
        }
        await this.normalizeCurrentProject();
        if (this.writeAuthority?.mode !== "canonical") {
          this.persistedBaseline = this.baselineFrom(this.current);
          this.dirtySinceLastPersist = false;
        }
        resetManualProjectCommitBaseline(this.current);
        this.dirtySinceLastPersist = false;
        await this.normalizeCurrentProject();
        this.syncProjectUrlBar();
        this.emit({ scope: "project", projectSwitch: true });
        return { kind: "connected", source: "remote" };
      }
      if (!isSharedDemoProjectId(status.projectId)) {
        this.remotePersistenceEnabled = true;
        this.remotePersistenceDisabledReason = null;
      }
      this.persistedBaseline = null;
      return { kind: "failed", message: "선택한 작업을 찾지 못했습니다. 목록에서 다시 선택하세요." };
    } catch (error) {
      if (!(error instanceof SpatialPersistenceError) && !(error instanceof ProjectRoutingError)) {
        this.remotePersistenceEnabled = false;
        this.remotePersistenceDisabledReason = "load-failed";
      }
      this.emit();
      return { kind: "failed", message: error instanceof Error ? error.message : "온라인 저장 연결 실패" };
    }
  }
  /** True when `revision` is the host row this editor just wrote, so re-downloading it is pointless. */
  isOwnSavedHostRevision(revision: number): boolean {
    return this.lastSavedHostRevision !== null && this.lastSavedHostRevision === revision;
  }

  /** 마지막 바깥 변경 반영에서 사람의 저장 안 된 편집이 이긴(바깥 판을 덮은) 항목 이름. 없으면 null. */
  externalChangeConflict(): readonly string[] | null {
    return this.externalConflict;
  }

  /**
   * 바깥 저장(코딩 에이전트·다른 탭)을 이 편집기에 얹는다. 충돌 규칙(openwiki/agent-direct-edit.md):
   * - 저장 안 된 사람 편집이 없으면 받은 저장본을 그대로 쓴다.
   * - 있으면 맵 하나·DB 레코드 하나 단위 3자 병합(기준본 · 지금 문서 · 받은 저장본)으로 둘 다 살린다. 사람 편집은 dirty 로
   *   남아 다음 자동저장이 새 기준 위에 보낸다.
   * - 같은 항목을 둘 다 고쳤으면 그 항목만 사람 편집이 이긴다(다음 자동저장이 호스트의 바깥 판을 덮는다). 나머지
   *   바깥 변경은 들어오고, 덮인 항목 이름은 `externalChangeConflict()` 로 알린다 — 아무 쪽 작업도 조용히 사라지지 않는다.
   * 실행 취소 기록은 버리지 않는다(`change.external` 로 기록이 바깥 차이를 자기 스냅숏에 얹는다).
   * 저장이 날아가는 중이면 그 저장이 끝난 뒤 다시 부른다(false).
   */
  async refreshFromHost(): Promise<boolean> {
    if (!this.loaded || !this.remotePersistenceEnabled || this.persistInFlight) return false;
    const generation = this.mutationGeneration, lineage = this.contentLineage;
    const target = this.repository.currentTarget();
    if (!target) return false;
    const snapshot = await this.repository.loadSnapshot(target);
    if (!snapshot || lineage !== this.contentLineage
      || this.persistInFlight || !sameProjectTarget(target, this.repository.currentTarget())) return false;
    if (this.dirtySinceLastPersist || generation !== this.mutationGeneration) return await this.mergeExternalSnapshot(snapshot, lineage, target);
    // 호스트가 들고 있는 문서가 지금 기준본과 같은가. 전역 직렬화 대신 값 바교를 한다 —
    // 3초 팀 폴링(editor/teamSession.ts)이 이 경로를 통과하고, `serializeForComparison` 는 한 번에
    // 프로젝트 전체를 stringify→parse→검사→정렬 재-stringify 한다(2026-09-25 실측 2,486ms × 2).
    // `jsonEqual` 은 같은 객제를 만나면 지나가고 첫 차이에서 멈춘다. 문서 로드 정규화가 기본값을
    // 메우는 만큼 «다르다» 로 달 수 있지만, 그 방향은 논리적으로 같은 스냅샷을 한 번 다시 얹는 것뿐이다.
    if (this.persistedBaseline && jsonEqual(snapshot.project, this.persistedBaseline)) return true;
    const storageOnly = this.persistedBaseline ? await isMediaSeparationOnly(this.persistedBaseline, snapshot.project) : false;
    const externalPatch = storageOnly ? null
      : await externalChangePatch(this.persistedBaseline ?? projectWithoutEventDrafts(this.current), snapshot.project);
    // Hashing may yield. A new edit/save/project switch must win over this earlier snapshot.
    if (generation !== this.mutationGeneration || lineage !== this.contentLineage
      || this.dirtySinceLastPersist || this.persistInFlight || !sameProjectTarget(target, this.repository.currentTarget())) return false;
    this.current = preserveEventDraftsOnProject(snapshot.project, this.current);
    // 방금 받은 스냅숏은 이 스토어만 가진 사본이고 초안이 없다(호스트 행은 초안을 싣지 않는다). current 는 위에서
    // 따로 복제했으므로 스냅숏을 그대로 기준본으로 둔다. 실측(2026-09-28, 팀 참여 창): 동료 저장 반영마다 기준본
    // 복제(cloneProjectSharingReferenceDocuments) 1.5s 와 그 쓰레기의 GC 가 메인 스레드를 막았다.
    this.persistedBaseline = this.baselineFrom(snapshot.project, { owned: true });
    this.writeAuthority = snapshot.authority;
    this.lastPersistenceReceipt = null;
    this.lastSavedHostRevision = null;
    if (!storageOnly) resetManualProjectCommitBaseline(this.current);
    this.externalConflict = null;
    // 바깥 작업은 실행 취소 기록을 지우지 않는다. 기록이 바깥 차이를 자기 스냅숏에 얹어 Ctrl+Z 가 그 작업을 되돌리지 않게 한다.
    this.emit({ scope: 'project', origin: 'system', projectSwitch: false, label: '바깥 변경 반영', ...(externalPatch ? { external: { patch: externalPatch } } : {}) });
    return true;
  }

  private async mergeExternalSnapshot(
    snapshot: { readonly project: Project; readonly authority: ProjectWriteAuthority },
    lineage: number,
    target: ProjectTarget,
  ): Promise<boolean> {
    const base = this.persistedBaseline;
    if (!base) return false;
    if (jsonEqual(snapshot.project, base)) return true;
    let externalPatch = await externalChangePatch(base, snapshot.project);
    // 차이를 세는 동안 양보했다. 그 사이 저장·전환이 끼었으면 이 스냅숏은 낡았다.
    if (lineage !== this.contentLineage || this.persistInFlight || this.persistedBaseline !== base
      || !sameProjectTarget(target, this.repository.currentTarget())) return false;
    const merged = mergeTeamProjectPreferringLocal(base, projectWithoutEventDrafts(this.current), snapshot.project);
    // 사람 편집이 이긴 맵은 실행 취소 기록에도 바깥 판을 얹지 않는다.
    const lostMapIds = new Set(merged.conflicts.map((conflict) => conflict.mapId));
    if (lostMapIds.size && externalPatch.maps?.set) {
      const set = Object.fromEntries(Object.entries(externalPatch.maps.set).filter(([mapId]) => !lostMapIds.has(mapId)));
      externalPatch = { ...externalPatch, maps: { ...externalPatch.maps, set } };
    }
    this.current = preserveEventDraftsOnProject(merged.project, this.current);
    this.persistedBaseline = this.baselineFrom(snapshot.project, { owned: true });
    this.writeAuthority = snapshot.authority;
    this.lastPersistenceReceipt = null;
    this.lastSavedHostRevision = null;
    this.externalConflict = merged.conflicts.length ? merged.conflicts.map((conflict) => conflict.name) : null;
    // 사람 편집은 아직 저장되지 않았다 — 새 기준 위의 변경분으로 다음 자동저장이 보낸다.
    this.dirtySinceLastPersist = true;
    this.emit({ scope: 'project', origin: 'system', projectSwitch: false, label: '바깥 변경 반영', external: { patch: externalPatch } });
    this.scheduleAutoSave();
    return true;
  }

  /**
   * DB에서 현재 projectId 프로젝트를 다시 읽어 에디터 메모리를 교체한다.
   * 외부 스크립트/다른 세션 저장분을 즉시 반영할 때 사용.
   */
  async reloadFromRemote(options: { readonly force?: boolean } = {}): Promise<ReloadFromRemoteResult> {
    const projectId = this.repository.currentTarget()?.projectId ?? null;
    if (!this.remotePersistenceEnabled) {
      return {
        kind: "disabled",
        projectId,
        reason: this.remotePersistenceDisabledReason ?? "remote-disabled",
      };
    }
    if (!options.force && this.dirtySinceLastPersist) {
      return { kind: "cancelled", projectId };
    }
    try {
      const { project, authority } = await this.readRemoteProject();
      if (!project) {
        return { kind: "failed", message: "DB에서 프로젝트를 찾을 수 없습니다.", projectId };
      }
      this.contentLineage += 1;
      this.lastPersistenceReceipt = null;
      this.lastSavedHostRevision = null;
      this.current = preserveEventDraftsOnProject(project, this.current);
      syncEventDraftVaultFromProject(this.current);
      this.remotePersistenceEnabled = true;
      this.remotePersistenceDisabledReason = null;
      if (projectId) this.loadedRemoteProjectId = projectId;
      this.writeAuthority = authority;
      this.persistenceRecovery = { kind: "ready" };
      if (this.writeAuthority?.mode === "canonical") {
        this.persistedBaseline = this.baselineFrom(this.current);
        this.dirtySinceLastPersist = false;
      }
      await this.normalizeCurrentProject();
      if (this.writeAuthority?.mode !== "canonical") {
        this.persistedBaseline = this.baselineFrom(this.current);
        this.dirtySinceLastPersist = false;
      }
      resetManualProjectCommitBaseline(this.current);
      this.dirtySinceLastPersist = false;
      await this.normalizeCurrentProject();
      this.syncProjectUrlBar();
      // 문서를 저장본으로 통째로 갈았다 — 외부 변경 수용(위 adopt 경로)과 같이 전환 표시를 단다. 표시가 없으면
      // 실행 취소 스택이 살아 있어 Ctrl+Z 가 재로드 전 문서를 되살리고 자동 저장이 그것을 저장본 위에 다시 쓴다.
      this.emit({ scope: "project", origin: "system", projectSwitch: true });
      // 대상은 세션의 저장소가 정본이다 — 설정을 직접 읽으면 로컬 세션에서도 환경의 id 를 돌려준다.
      return { kind: "reloaded", projectId: this.repository.currentTarget()?.projectId ?? "", title: this.current.meta?.title ?? "" };
    } catch (error) {
      return {
        kind: "failed",
        message: error instanceof Error ? error.message : "온라인 저장본을 불러오지 못했습니다",
        projectId,
      };
    }
  }

  /** Atomic target proof plus forced reload for the private E2E bridge. */
  /**
   * `change` 는 관측용 주석이다 — undo/AI 적용/원격 병합이 서로 구분되게 라벨을 실어 보낸다.
   * 생략하면 라벨 없는 project 스코프 변경으로 기록된다(`__oprnUnlabeledEditCount()` 에 집계).
   * Returns the applied project captured before synchronous mutation subscribers run.
   */
  replace(
    project: Project,
    options: {
      /** A local history entry may explicitly own the working body of an open event. */
      readonly adoptWorkingEvents?: readonly WorkingEventAdoption[];
      /** These local edits may also refresh untouched drafts that were opened separately. */
      readonly refreshCleanEventDrafts?: readonly Pick<WorkingEventAdoption, "mapId" | "eventId">[];
      readonly preserveEventDrafts?: boolean;
      readonly change?: ProjectChangeAnnotation;
      /** 맵 칸만 바뀌었을 때 전체 재렌더 대신 그 칸만 그리게 한다. */
      readonly renderCells?: { readonly mapId: MapId; readonly cells: readonly ProjectChangeCell[] };
      /** Account the actual mutation before any synchronous observers can retire its owner. */
      readonly onApplied?: (project: Project) => void;
      /** Trusted synchronous history commit, after adoption and before mutation observers. */
      readonly commitHistory?: () => void;
      /** Caller hands ownership of `project` to the store; skip deep-cloning when no live event drafts exist. */
      readonly ownedIncoming?: boolean;
      /**
       * Verified content-digest epoch from the caller's synchronous pre-apply scope.
       * Reused ONLY inside `markLocalMutation`/`onApplied` (before any external observer runs in `emit`)
       * and ONLY when `removeLegacySpriteReferences` did not mutate `project` in place.
       */
      readonly digestEpoch?: ContentDigestEpoch;
    } = {},
  ): Project {
    if (!this.canEditProject()) return this.current;
    if (options.adoptWorkingEvents?.length && hasChangedWorkingEventDraft(this.current, options.adoptWorkingEvents)) return this.current;
    assertCanonicalReplacement(project, this.writeAuthority);
    ensureSwitchVariableSlots(project);
    const legacyMutated = removeLegacySpriteReferences(project, this.currentValue ?? undefined);
    if (options.preserveEventDrafts === false || options.change?.projectSwitch === true) {
      this.contentLineage += 1;
      this.lastPersistenceReceipt = null;
      this.lastSavedHostRevision = null;
      this.persistedBaseline = null;
    }
    if (options.change?.projectSwitch === true) clearCopiedEventPage();
    // Default: keep open event editor drafts across undo/AI/accept/remote merges.
    // Pass preserveEventDrafts:false only for intentional full project switches
    // (new project / import / sample load) via replaceProject().
    if (options.preserveEventDrafts === false) {
      this.current = project;
      syncEventDraftVaultFromProject(this.current);
    } else {
      // 아직 아무 프로젝트도 쥐지 않았으면 맞출 편집 초안이 없다 — 자리표시 빈 프로젝트를 지어서(번들 타일셋 49개, 약 1.2s) 바로 버리지 않는다.
      const live = this.currentValue ?? emptyLiveProject;
      // A history snapshot can outlive its event window. Its canonical view keeps
      // undo from reopening a closed draft or restoring a discarded new event.
      const incoming = options.adoptWorkingEvents?.length ? projectViewWithoutEventDrafts(project) : project;
      const merged = preserveEventDraftsOnProject(incoming, live, options.refreshCleanEventDrafts, {
        reuseIncomingIfNoDrafts: options.ownedIncoming === true && !options.adoptWorkingEvents?.length,
      });
      for (const { mapId, eventId } of options.adoptWorkingEvents ?? []) {
        if (!live.maps[mapId]?.events.some(e => e.id === eventId && e.draft)) continue;
        const event = project.maps[mapId]?.events.find(e => e.id === eventId);
        const events = merged.maps[mapId]?.events;
        const index = events?.findIndex(e => e.id === eventId) ?? -1;
        if (index >= 0) events.splice(index, 1, ...(event ? [structuredClone(event)] : []));
      }
      this.current = merged;
      syncEventDraftVaultFromProject(this.current);
    }
    trustStoreOwnedEntries(this.current);
    const applied = this.current;
    options.commitHistory?.();
    const annotation = options.change ?? {};
    const descriptor: ProjectChangeDescriptor = options.renderCells
      ? { scope: "map", mapId: options.renderCells.mapId, cells: options.renderCells.cells, ...annotation }
      : { scope: "project", ...annotation };
    try {
      const epoch = options.digestEpoch && !legacyMutated ? options.digestEpoch : undefined;
      if (epoch) {
        // ensureSwitchVariableSlots may mutate switches/variables; always re-verify root and those branches.
        epoch.delete(applied);
        if (applied.switches) epoch.delete(applied.switches);
        if (applied.variables) epoch.delete(applied.variables);
        if (applied.maps) epoch.delete(applied.maps);
        withContentDigestEpoch(() => { this.markLocalMutation(descriptor, options.onApplied); }, epoch);
      } else {
        this.markLocalMutation(descriptor, options.onApplied);
      }
    } finally {
      // The project is already live even if application accounting's observer throws.
      this.emit(descriptor);
      this.scheduleAutoSave();
    }
    return applied;
  }

  /** Full project switch (new/import/sample). Drops event-draft vault for the previous project. */
  replaceProject(project: Project, change?: ProjectChangeAnnotation, onApplied?: (project: Project) => void): Project {
    if (!this.canEditProject()) return this.current;
    assertCanonicalReplacement(project, this.writeAuthority);
    clearEventDraftVault();
    clearCopiedEventPage();
    persistEventDraftVaultNow();
    if (this.loadedRemoteProjectId === null) this.beginLocalProjectSession();
    return this.replace(project, {
      preserveEventDrafts: false,
      change: { label: "프로젝트 교체", projectSwitch: true, ...(change ?? {}) },
      onApplied,
    });
  }

  update(mutator: (draft: Project) => void, change: ProjectChangeDescriptor = { scope: "project" }): void {
    if (!this.canEditProject()) return;
    // 타일셋·맵·DB·spatialAuthoring 은 변경기가 읽는 것만 복제하고, 안 바뀐 것은 이전 객체를 그대로 둔다(projectClone 머리말).
    // 실측(2026-09-30, 큰 프로젝트): 전체 복제 약 55ms + 전체 순회 정리 25~41ms 가 update 1회 121ms 의 대부분이었다.
    const draft: Project = cloneProjectForUpdate(this.current);
    let summary: ReturnType<typeof finishProjectUpdate>;
    try {
      mutator(draft);
    } finally {
      summary = finishProjectUpdate(draft);
    }
    assertCanonicalReplacement(draft, this.writeAuthority);
    // 아래 정규화는 확정(finish) 뒤에 돌린다: 늦은 접근자를 건드리지 않아야 안 읽은 맵을 복제하지 않는다.
    // 정규화는 mapConnections·mapTree·switches·session 만 고친다(맵·DB 는 읽기만 한다).
    ensureProjectMapConnections(draft);
    ensureMapTreeCoversAllMaps(draft);
    ensureSwitchVariableSlots(draft);
    // 정리(removeLegacySpriteReferences)는 바뀐 부분에만 돌린다. 안 바뀐 부분은 이전 리비전에서 이미 지났다.
    removeLegacySpriteReferences(summary.cleanupTarget);
    applyCleanedProjection(draft, summary.cleanupTarget);
    this.current = draft;
    trustStoreOwnedEntries(this.current);
    syncEventDraftVaultFromProject(this.current);
    this.markLocalMutation(change);
    this.emit(change);
    this.scheduleAutoSave();
  }

  /** Deep isolate the selected event, including draft.original and every page.
   * The callback cannot reach shared grids, other events, or project roots. */
  updateEvent(mapId: MapId, eventId: string, mutator: (event: GameEvent) => void,
    change: ProjectChangeDescriptor = { scope: "map", mapId, eventId }): void {
    if (!this.canEditProject()) return;
    const original = this.current.maps[mapId]?.events.find(event => event.id === eventId);
    if (!original) return;
    const event = structuredClone(original);
    mutator(event);
    removeLegacySpriteReferences(event);
    if (jsonEqual(original, event)) return;
    this.publishEventRevision(mapId, eventId, event, change);
  }

  /** Add/delete one event without exposing shared map branches to mutation. */
  replaceEvent(mapId: MapId, eventId: string, event: GameEvent | null,
    change: ProjectChangeDescriptor = { scope: "map", mapId, eventId }): void {
    if (!this.canEditProject()) return;
    const copy = event === null ? null : structuredClone(event);
    if (copy && copy.id !== eventId) throw new Error("Event revision ID mismatch");
    if (copy) removeLegacySpriteReferences(copy);
    this.publishEventRevision(mapId, eventId, copy, change);
  }

  /** Replace a page tree with caller-isolated commands; do not clone the tree
   * being replaced. Undo/redo and batch insertion retain immutable old revisions. */
  replaceEventCommands(mapId: MapId, eventId: string, pageId: string, commands: readonly Command[],
    change: ProjectChangeDescriptor = { scope: "map", mapId, eventId }): void {
    if (!this.canEditProject()) return;
    const event = this.current.maps[mapId]?.events.find(candidate => candidate.id === eventId);
    const page = event?.pages?.find(candidate => candidate.id === pageId);
    if (!event || !page || jsonEqual(page.commands, commands)) return;
    const nextCommands = structuredClone([...commands]);
    removeLegacySpriteReferences(nextCommands);
    const nextEvent = { ...event, pages: event.pages!.map(candidate => candidate === page ? { ...page, commands: nextCommands } : candidate) };
    this.publishEventRevision(mapId, eventId, nextEvent, change);
  }

  /** Existing-container moves only: immutable commands/snapshots remain shared.
   * Resolve both containers before splicing so ancestor/sibling index changes
   * cannot redirect a cross-container destination. Invalid/no-op moves emit nothing. */
  reorderEventCommands(mapId: MapId, eventId: string, pageId: string,
    sourcePath: readonly number[], targetPath: readonly number[], toIndex: number,
    change: ProjectChangeDescriptor = { scope: "map", mapId, eventId }): void {
    if (!this.canEditProject() || !Number.isInteger(toIndex) || sourcePath.length % 2 !== 1
      || targetPath.length % 2 !== 0 || !sourcePath.every(Number.isInteger) || !targetPath.every(Number.isInteger)
      || isContainerInsideCommand(sourcePath, targetPath)) return;
    const event = this.current.maps[mapId]?.events.find(candidate => candidate.id === eventId);
    const page = event?.pages?.find(candidate => candidate.id === pageId);
    if (!event || !page) return;
    const from = sourcePath.at(-1)!;
    const sourceContainer = sourcePath.slice(0, -1);
    const source = resolveCommandListAtPath(page.commands, sourceContainer);
    const target = resolveCommandListAtPath(page.commands, targetPath);
    if (!source || !target || from < 0 || from >= source.length) return;
    if (source === target && Math.max(0, Math.min(source.length - 1, toIndex)) === from) return;
    const commands = cloneCommandContainersForMove(page.commands, [sourceContainer, targetPath]);
    const draftSource = resolveCommandListAtPath(commands, sourceContainer)!;
    const draftTarget = resolveCommandListAtPath(commands, targetPath)!;
    if (!moveCommandBetweenLists(draftSource, from, draftTarget, toIndex)) return;
    const nextEvent = { ...event, pages: event.pages!.map(candidate => candidate === page ? { ...page, commands } : candidate) };
    this.publishEventRevision(mapId, eventId, nextEvent, { ...change, scope: "map", mapId, eventId, eventCommandMove: { pageId } });
  }

  private publishEventRevision(mapId: MapId, eventId: string, event: GameEvent | null, change: ProjectChangeDescriptor): void {
    if (event && event.id !== eventId) throw new Error("Event revision ID mismatch");
    const draft = projectWithEventRevision(this.current, mapId, eventId, event);
    if (draft === this.current) return;
    assertCanonicalReplacement(draft, this.writeAuthority);
    let draftOnly = false;
    if (change.scope === "map" && (change.eventDraftStarted || change.eventDraftDiscarded)) {
      const original = this.current.maps[mapId]?.events.find(candidate => candidate.id === eventId) ?? null;
      draftOnly = jsonEqual(committedEventView(original), committedEventView(event));
    }
    // Event edits cannot create map-tree/connections or database slot shapes.
    this.current = draft;
    syncEventDraftVaultFromProject(this.current);
    // Draft transitions still notify the editor and remain in the edit activity log.
    if (draftOnly) this.recordChangeActivity(change);
    else this.markLocalMutation(change);
    this.emit(change);
    if (!draftOnly) this.scheduleAutoSave();
  }

  /**
   * Fast path for database record edits. DB 레코드 편집은 `database[collection]` 하나만 건드리므로,
   * 키스트로크마다 프로젝트 전체를 복제할 이유가 없다.
   *
   * 왜 (2026-09-25 실측): `updateDatabaseRecord` 는 텍스트/숫자 필드에서 **키스트로크마다** 불리며
   * `update()` 를 타서 프로젝트 전체를 복제했다 — 이름 한 글자당 778ms(최대 1,392ms).
   * 레코드 객체까지 복제하는 이유: 호짜부가 레코드에 필드를 직접 대입하므로(databaseActions.ts),
   * 배열만 슬라이스하면 이전 리비전과 지속화 기준본이 들고 있는 객체를 같이 바꿋다.
   *
   * 정규화는 이 편집이 실제로 무네새롬 수 있는 것만 돌린다:
   * - `ensureSwitchVariableSlots`: 돌린다. 아이템 스위지 바인드(`items[].switchId`)가 이 경로로 쓰이고,
   *   `ensureItemSwitchDefs` 가 그 값을 읽는다(itemSwitchDefs.ts).
   * - `removeLegacySpriteReferences`: 돌리지만 **`draft.database` 로 스코프**한다. DB 레코드 편집은
   *   database 속에만 참조를 만들 수 있고(배우 characterResourceId · 적 monsterResourceId 등),
   *   프로젝트 전역 재가 시키면 42MB 참고문서 문자열까지 훑는다(실측 99ms).
   * - `ensureProjectMapConnections` / `ensureMapTreeCoversAllMaps`: DB 레코드 편집은 맵을 바꿀 수 없지만
   *   O(맵) 이서 사실상 공짜다 — 안 재본 skip 을 늘리지 않고 그대로 둔다.
   *
   * 변경 기씩자는 `update()` 와 동일하게 `{scope:"project"}` 를 낸다. 스코프를 즐이는 것은
   * 구독자 8곳의 동작을 동시에 바꿔 별도 변경으로 다룬다.
   */
  updateDatabase(
    collection: keyof Project["database"],
    databaseMutator: (draft: Project["database"]) => void,
    change: ProjectChangeDescriptor = { scope: "project" },
  ): void {
    if (!this.canEditProject()) return;
    const database: Project["database"] = {
      ...this.current.database,
      [collection]: structuredClone(this.current.database[collection]),
    };
    const draft: Project = { ...this.current, database };
    databaseMutator(draft.database);
    assertCanonicalReplacement(draft, this.writeAuthority);
    ensureSwitchVariableSlots(draft);
    removeLegacySpriteReferences(draft.database);
    this.current = draft;
    syncEventDraftVaultFromProject(this.current);
    this.markLocalMutation(change);
    this.emit(change);
    this.scheduleAutoSave();
  }

  updateMap(
    mapId: MapId,
    mapMutator: (draft: GameMap) => void,
    change: { readonly cells?: readonly ProjectChangeCell[] } & ProjectChangeAnnotation = {}
  ): void {
    if (!this.canEditProject()) return;
    const currentMap = this.current.maps[mapId];
    if (!currentMap) return;
    const draftMap: GameMap = structuredClone(currentMap);
    mapMutator(draftMap);
    // Map-only edits only replace one GameMap. The skipped normalizers read
    // project root/mapConnections, switch+variable database/session slots, or
    // the entire project for legacy sprite IDs; paint/erase/fill/event moves do
    // not create those legacy/global shapes, so full-project normalize is left
    // on update(), replace(), load(), and save paths.
    this.current = {
      ...this.current,
      maps: {
        ...this.current.maps,
        [mapId]: draftMap,
      },
    };
    syncEventDraftVaultFromProject(this.current);
    const descriptor: ProjectChangeDescriptor = { scope: "map", mapId, ...change };
    this.markLocalMutation(descriptor);
    this.emit(descriptor);
    this.scheduleAutoSave();
  }

  /**
   * Fast path for tile painting. Tile edits only mutate the tile layers — the
   * dense 1층/3층 arrays, the optional 2층/4층/shadow arrays (copied with
   * cloneExtraLayers) and the legacy stack maps — so cloning the whole GameMap on every
   * pointer sample needlessly copies events and every optional map setting.
   * Keep the general updateMap contract for arbitrary map edits and use this
   * path for the hot paint/erase/fill loop.
   */
  updateMapTiles(
    mapId: MapId,
    mapMutator: (draft: GameMap) => void,
    change: { readonly cells?: readonly ProjectChangeCell[]; readonly relief?: true } & ProjectChangeAnnotation & ReliefCellChange = {},
  ): void {
    if (!this.canEditProject()) return;
    const currentMap = this.current.maps[mapId];
    if (!currentMap) return;
    const draftMap: GameMap = {
      ...currentMap,
      lowerTiles: currentMap.lowerTiles.slice(),
      upperTiles: currentMap.upperTiles.slice(),
      ...cloneExtraLayers(currentMap),
      ...(currentMap.lowerTileStacks ? { lowerTileStacks: cloneTileStacks(currentMap.lowerTileStacks) } : {}),
      ...(currentMap.upperTileStacks ? { upperTileStacks: cloneTileStacks(currentMap.upperTileStacks) } : {}),
    };
    mapMutator(draftMap);
    restoreLockedTerrainCells(currentMap, draftMap);
    this.current = {
      ...this.current,
      maps: {
        ...this.current.maps,
        [mapId]: draftMap,
      },
    };
    syncEventDraftVaultFromProject(this.current);
    const descriptor: ProjectChangeDescriptor = { scope: "map", mapId, ...change };
    this.markLocalMutation(descriptor);
    this.emit(descriptor);
    this.scheduleAutoSave(false);
  }

  /**
   * 저장 기준본을 만든다(초안 제외 사적 사본). 첫 저장의 비교는 기준본의 요약 기억이 비어 있어 문서 전체를
   * 요약했다(2026-09-26 실측, 81MB 새 프로젝트 첫 칠하기 diff 1.8s 동안 메인 스레드 정지). 한가할 때 원본의
   * 요약을 미리 만들어 기준본에 넘긴다 — 기억은 값 대조로만 쓰이므로 그 사이 무엇이 바뀌어도 결과는 같다.
   */
  private baselineFrom(source: Project, options: { readonly owned?: boolean; readonly shareDictionaries?: boolean } = {}): Project {
    // owned: 호출자가 source 를 다른 곳에 넘기지 않는 사적 사본이라고 보증한다. 초안이 없으면 복제하지 않는다.
    // shareDictionaries: 타일셋·업로드 자산 항목이 이후 제자리에서 바뀌지 않는다고 보증한다(부팅 정규화를 건너뛰는 문서).
    const baseline = options.owned && projectViewWithoutEventDrafts(source) === source
      ? source
      : options.shareDictionaries ? projectWithoutEventDraftsSharingSharedDictionaries(source) : projectWithoutEventDrafts(source);
    const lineage = this.contentLineage;
    const stale = (): boolean => this.contentLineage !== lineage || this.persistedBaseline !== baseline;
    const yieldForBaselineWarm = (): Promise<void> => yieldToIdleSlice();
    const staleOrAiBusy = (): boolean => stale() || isAiBackgroundActivityActive() || isMapGestureActive();
    let gestureRetryOff: (() => void) | null = null;
    const deferIfBusy = (): boolean => {
      if (isAiBackgroundActivityActive()) {
        onAiBackgroundActivityIdle(() => {
          if (!stale()) scheduleIdleWork(() => { void warm(); });
        });
        return true;
      }
      if (isMapGestureActive()) {
        if (!gestureRetryOff) {
          gestureRetryOff = subscribeMapGesture((on) => {
            if (on) return;
            gestureRetryOff?.();
            gestureRetryOff = null;
            if (!stale()) scheduleIdleWork(() => { void warm(); });
          });
        }
        return true;
      }
      return false;
    };
    const warm = async (): Promise<void> => {
      if (this.deferredBootNormalization) {
        await this.whenBootNormalized().catch(() => undefined);
      }
      await yieldForBaselineWarm();
      if (stale() || deferIfBusy()) return;
      // 요약 기억이 아직 없는 타일셋(부팅 정규화를 건너뛴 문서는 로드가 요약을 미룬다 — electronRepository)은 여기서 하나씩 양보하며 먼저 만든다.
      // 한 번에 문서 전체를 요약하면 첫 화면 뒤에 메인 스레드가 7.8s 멈췄다(2026-10-14 실측, 타일셋 379칸 98MB).
      // 번들 타일셋 차이(bundledTilesetDiff.ts)도 하나씩 양보하며 먼저 만든다 — 아래 동기 저장 보기가 한 번에 만들면 약 1s 멈춘다.
      await primeBundledTilesetDiffViews(this.current, yieldForBaselineWarm, staleOrAiBusy);
      if (stale() || deferIfBusy()) return;
      if (baseline !== this.current) await primeBundledTilesetDiffViews(baseline, yieldForBaselineWarm, staleOrAiBusy);
      if (stale() || deferIfBusy()) return;
      await seedBundledTilesetDigestsSliced(this.current.tilesets as unknown as Readonly<Record<string, unknown>>, yieldForBaselineWarm, staleOrAiBusy);
      if (stale() || deferIfBusy()) return;
      const wireCurrent = projectWireView(this.current);
      await primeSharedEntryDigests(wireCurrent, yieldForBaselineWarm, staleOrAiBusy);
      if (stale() || deferIfBusy()) return;
      const wireBaseline = baseline === this.current ? wireCurrent : projectWireView(baseline);
      // 로드 직후 정규화가 current 의 요약을 이미 만들었다. 복제본인 기준본은 기억이 비어 있어 같은 문서를 처음부터
      // 다시 해시했다(2026-09-28 실측, 팀 참여 창 부팅 4.4s). 기억을 먼저 넘기면 바뀐 가지만 다시 센다 — 기억은 값
      // 대조로만 채택되므로 정규화가 current 를 고친 가지는 그대로 다시 계산된다.
      if (wireBaseline !== wireCurrent) {
        shareContentDigests(wireCurrent, wireBaseline);
        await primeSharedEntryDigests(wireBaseline, yieldForBaselineWarm, staleOrAiBusy);
        if (stale() || deferIfBusy()) return;
      }
      if (baseline !== this.current) shareContentDigests(this.current, baseline);
      // primeSharedEntryDigests 가 모든 공유 항목(타일셋·업로드 자산)을 양보하며 요약·신뢰한 직후이므로
      // withTrustedSharedEntries 안에서 최상위 요약만 마무리한다 — 밖에서 부르면 62만 노드를 동기 isFresh 로 다시 훑어 260~580ms 멈춘다(2026-11-30 실측).
      withTrustedSharedEntries(() => {
        jsonContentDigest(wireBaseline);
      });
      if (wireBaseline !== wireCurrent) shareContentDigests(wireBaseline, wireCurrent);
      if (baseline !== this.current) shareContentDigests(baseline, this.current);
      // 양쪽 타일셋 항목을 미리 대조해 믿어 둔다 — 저장 diff(projectPatch.sameTilesetValue)가 첫 저장부터 O(1) 로 지나가게.
      // (2026-09-30 실측, 타일셋 385칸: 첫 1셀 칠하기 자동저장 diff 1.6s → 이 대조를 한가할 때로 옮김)
      for (const wire of wireBaseline === wireCurrent ? [wireBaseline] : [wireBaseline, wireCurrent]) {
        const tilesets = wire.tilesets as Record<string, unknown> | undefined;
        if (!tilesets) continue;
        const hasPending = hasPendingDefaultTilesets(tilesets);
        for (const id of Object.keys(tilesets)) {
          if (hasPending && pendingDefaultTilesetBuilder(tilesets, id)) continue;
          const entry = tilesets[id];
          if (entry && typeof entry === "object" && isPendingLazyTileset(entry)) continue;
          sharedEntryDigest(entry, id);
        }
      }
    };
    // 첫 화면 뒤에 시작한다 — requestIdleCallback 의 3초 상한이 부팅 중에도 이 일을 끼워 넣어 첫 화면을 3~5초 늦췄다(src/util/bootSettled.ts).
    afterEditCanvasFirstPaint(() => scheduleIdleWork(() => { void warm(); }));
    return baseline;
  }

  /** @internal */
  _getPersistedBaselineForTest(): Project | null {
    return this.persistedBaseline;
  }

  /** @internal */
  _setPersistedBaselineForTest(project: Project | null): void {
    this.persistedBaseline = project;
  }

  /**
   * @internal "저장 직후, 바뀐 것 없음" 상태를 강제한다.
   * store 는 모듈 싱글턴이라 같은 워커에서 앞선 파일이 더티 플래그를 남길 수 있다 —
   * clean flush 경로를 검증하는 테스트는 그 잔여 상태에 기대면 순서에 따라 깨진다.
   */
  _setCleanPersistStateForTest(): void {
    this.dirtySinceLastPersist = false;
    this.lastPersistenceReceipt = null;
    this.lastSavedHostRevision = null;
  }

  /** Historical acceptance belongs to its actual submitted owner, not the latest live revision. */
  isPersistenceReceiptForProject(receipt: ProjectPersistenceReceipt, project: Project): boolean {
    return this.persistenceTargets.get(receipt)?.projectAtSubmit === project;
  }

  /** Recheck at consumption time: proof can outlive the editor revision it describes. */
  isPersistenceReceiptCurrent(receipt: ProjectPersistenceReceipt): boolean {
    const authority = this.persistenceTargets.get(receipt);
    const target = authority?.target;
    const config = this.repository.currentTarget();
    return this.loaded && this.remotePersistenceEnabled
      && this.lastPersistenceReceipt === receipt
      && this.mutationGeneration === receipt.mutationGeneration
      && authority?.contentLineage === this.contentLineage
      && !!target && !!config
      && sameProjectTarget(target, config);
  }

  /** Read-only verification of a store-issued save receipt. Failed attempts are always retryable. */
  async verifyPersistedRevision(
    receipt: ProjectPersistenceReceipt,
    options: { readonly signal?: AbortSignal; readonly validate?: (project: Project) => string | undefined } = {},
  ): Promise<ProjectPersistenceProof> {
    const target = this.persistenceTargets.get(receipt)?.target;
    if (!target) return { kind: "failed", receipt, message: "Unknown accepted revision" };
    if (options.signal?.aborted) return { kind: "cancelled", receipt };
    if (!this.remotePersistenceEnabled) return { kind: "disabled", receipt };
    try {
      const read = await this.repository.loadForProof(target, options.signal);
      if (options.signal?.aborted) return { kind: "cancelled", receipt };
      if (!this.remotePersistenceEnabled) return { kind: "disabled", receipt };
      if (!read) return { kind: "failed", receipt, message: "Saved project not found" };
      if (read.projectId !== receipt.projectId) return { kind: "mismatch", receipt, reason: "target" };
      if (receipt.contentIdentity.startsWith(UNAVAILABLE_CONTENT_IDENTITY)) {
        return { kind: "failed", receipt, message: "Accepted project could not produce a content identity" };
      }
      const observedIdentity = persistedContentIdentity(read.project);
      if (options.signal?.aborted) return { kind: "cancelled", receipt };
      if (!this.remotePersistenceEnabled) return { kind: "disabled", receipt };
      if (observedIdentity !== receipt.contentIdentity) return { kind: "mismatch", receipt, reason: "content" };
      // Trusted run-end validators see only the canonical read that matched this receipt.
      const validationProblem = options.validate?.(read.project);
      if (options.signal?.aborted) return { kind: "cancelled", receipt };
      if (validationProblem) return { kind: "failed", receipt, message: validationProblem };
      return { kind: "verified", receipt, isCurrent: this.isPersistenceReceiptCurrent(receipt) };
    } catch (error) {
      if (options.signal?.aborted || (error instanceof Error && error.name === "AbortError")) {
        return { kind: "cancelled", receipt };
      }
      return { kind: "failed", receipt, message: error instanceof Error ? error.message : String(error) };
    }
  }

  async flush(): Promise<ProjectFlushResult> {
    if (!canWriteTeamProject()) return { kind: "disabled" };
    // 미룬 부팅 정규화가 아직이면 지금 끝낸다(표식·고친 내용이 dirty 가 된다) — 창을 일찍 닫아도 다음 실행이 또 «새 빌드 첫 부팅»이 되지 않게.
    // 실패하면 그 오류로 던진다(저장 관문 — 정규화 안 된 문서는 쓰지 않는다).
    if (this.deferredBootNormalization) await this.whenBootNormalized();
    if (this.autoSaveTimer) {
      clearTimeout(this.autoSaveTimer);
      this.autoSaveTimer = null;
    }
    this.clearAutoSaveRetry();
    if (!this.loaded) return { kind: "not-loaded" };
    if (!this.remotePersistenceEnabled && this.remotePersistenceDisabledReason === null) {
      return { kind: "not-configured" };
    }
    // Clean flush: skip network/serialize when nothing changed since last successful persist.
    // 이 탭만의 세션은 깨끗해도 저장본이 없다. 「저장됨」으로 바꾸거나 written 을 생략하지 않는다.
    if (!this.dirtySinceLastPersist && this.tabOnlySession()) {
      const state = this.autoSaveState;
      if (state.kind !== "error" || state.code !== "session-not-persisted") this.setAutoSaveState(nonPersistentSessionAutoSaveState());
      return { kind: "saved-local", written: false };
    }
    if (!this.dirtySinceLastPersist && this.autoSaveState.kind !== "error") {
      if (this.remotePersistenceEnabled) {
        const receipt = this.lastPersistenceReceipt;
        return receipt && this.isPersistenceReceiptCurrent(receipt)
          ? { kind: "saved", receipt, ...(receipt.sha256 ? { sha256: receipt.sha256 } : {}) }
          : { kind: "saved" };
      }
      if (this.remotePersistenceDisabledReason === "dev-showcase") return { kind: "saved-local" };
      return this.remotePersistenceDisabledReason === null ? { kind: "not-configured" } : { kind: "disabled" };
    }
    return await this.saveCurrentWithAutoSaveState();
  }

  async clearAll(): Promise<void> {
    if (!this.canEditProject()) return;
    const definitions = preloadAllBundledTilesetDefinitions();
    if (definitions) await definitions;
    if (!this.canEditProject()) return;
    assertCanonicalReplacement(createBlankProject(), this.writeAuthority);
    clearEventDraftVault();
    clearCopiedEventPage();
    persistEventDraftVaultNow();
    this.contentLineage += 1;
    this.lastPersistenceReceipt = null;
    this.lastSavedHostRevision = null;
    this.persistedBaseline = null;
    this.current = createBlankProject();
    if (this.loadedRemoteProjectId === null) this.beginLocalProjectSession();
    this.markLocalMutation({ scope: "project", label: "전체 초기화" });
    this.emit({ scope: "project" });
    this.scheduleAutoSave();
  }

  /**
   * Force-restore a single open draft from the vault into the live project.
   * Used by the event editor when a store race briefly drops the event mid-edit.
   */
  restoreEventDraftFromVault(mapId: MapId, eventId: string): boolean {
    if (!this.canEditProject()) return false;
    if (this.current.maps[mapId]?.events.some((entry) => entry.id === eventId)) return true;
    const withVault = applyEventDraftVault(structuredClone(this.current));
    if (!withVault.maps[mapId]?.events.some((entry) => entry.id === eventId)) return false;
    this.current = withVault;
    syncEventDraftVaultFromProject(this.current);
    this.markLocalMutation({ scope: "map", mapId, label: "드래프트 금고 복원", origin: "system", eventId });
    this.emit({ scope: "map", mapId });
    this.scheduleAutoSave();
    return true;
  }

  /**
   * Local edit counter — remote save responses must not clobber a newer generation.
   *
   * **관측 초크포인트.** 상태를 바꾸는 6개 메서드(`update`/`updateMap`/`updateMapTiles`/
   * `replace`/`clearAll`/`restoreEventDraftFromVault`)가 전부 여기를 지나므로, mutation 호출부 전량이
   * 외부 파일 수정 없이 계측된다. 호출자는 전부 이 클래스 안에 있다 — 이 성질을
   * test/storeMutationInstrumentation.quarantine.test.ts 가 고정한다.
   */
  private markLocalMutation(change: ProjectChangeDescriptor, onApplied?: (project: Project) => void, markDirty = true): void {
    this.mutationGeneration += 1;
    if (markDirty) this.dirtySinceLastPersist = true;
    try {
      onApplied?.(this.current);
    } finally {
      this.recordChangeActivity(change);
    }
  }

  /**
   * 편집 행위 1건을 감사 로그에 남긴다.
   *
   * 성능: descriptor 에 이미 담긴 값만 읽는다. **여기서 diff 를 계산하지 않는다** —
   * 페인트 스트로크마다 전 맵 비교를 돌리는 셈이 되고, 그게 새 병목이 된다.
   * 필드 단위 상세는 호출자가 이미 계산해 둔 것(이벤트 편집기의 EventDiff 등)만 실어 보낸다.
   */
  private recordChangeActivity(change: ProjectChangeDescriptor): void {
    try {
      recordEditActivity({
        scope: change.scope,
        label: change.label ?? null,
        generation: this.mutationGeneration,
        ...(change.origin === undefined ? {} : { origin: change.origin }),
        ...(change.scope === "map"
          ? { mapId: change.mapId, ...(change.cells === undefined ? {} : { cellCount: change.cells.length }) }
          : {}),
        ...(change.scope === "database" && change.collection !== undefined
          ? { collection: change.collection }
          : {}),
        ...(change.fields === undefined ? {} : { fields: change.fields }),
        ...(change.eventId === undefined ? {} : { eventId: change.eventId }),
        ...(change.reason === undefined ? {} : { reason: change.reason }),
      });
    } catch (error) {
      // 관측이 편집을 막으면 안 된다 — 기록 실패는 경고로 남기고 편집은 그대로 진행한다.
      log.warn("편집 행위 기록 실패", error);
    }
  }

  private beginLocalProjectSession(): void {
    this.loadedRemoteProjectId = null;
    this.writeAuthority = null;
    this.localProjectSessionId = randomUuid();
  }

  subscribe(listener: Listener): () => void {
    this.listeners.add(listener);
    return () => this.listeners.delete(listener);
  }

  /**
   * 리스너 1개의 예외가 나머지를 죽이지 않게 격리한다.
   *
   * 실측(2026-08-29): try/catch 가 없어서 구독자 하나가 던지면 뒤에 등록된 구독자 전부가
   * 그 프레임에서 건너뛰어졌다 — 캔버스 재렌더·자동저장 예약·패널 갱신이 한꺼번에 멈추는데
   * 원인 로그는 어디에도 남지 않았다. 격리하고 어느 리스너가 던졌는지 기록한다.
   */
  private emit(change: ProjectChangeDescriptor = { scope: "project" }): void {
    for (const listener of this.listeners) {
      try {
        listener(this.current, change);
      } catch (error) {
        log.error("프로젝트 변경 리스너가 예외를 던졌다 — 나머지 리스너는 계속 실행한다", {
          scope: change.scope,
          label: change.label ?? null,
          error: error instanceof Error ? `${error.name}: ${error.message}` : String(error),
          stack: error instanceof Error ? error.stack : undefined,
        });
      }
    }
  }

  private emitAutoSave(): void {
    for (const listener of this.autoSaveListeners) listener(this.autoSaveState);
  }

  private setAutoSaveState(state: AutoSaveState): void {
    if (state.kind === "saved") this.lastSavedAt = state.at;
    this.autoSaveState = state;
    this.emitAutoSave();
  }

  /** `?blankProject=1` / `?freshProject=1` — 이 탭을 닫으면 사라지는 세션. `?devProject=1` 은 브라우저에 남는다. */
  private tabOnlySession(): boolean {
    return this.remotePersistenceDisabledReason === "dev-showcase" && !canSaveDevProjectOverride();
  }

  private scheduleAutoSave(republishPending = true): void {
    if (!this.loaded) return;
    if (!this.remotePersistenceEnabled) {
      if (this.remotePersistenceDisabledReason === "dev-showcase" && !canSaveDevProjectOverride()) {
        this.setAutoSaveState(nonPersistentSessionAutoSaveState());
      }
      return;
    }
    if (this.autoSaveTimer) clearTimeout(this.autoSaveTimer);
    this.clearAutoSaveRetry();
    const lineage = this.contentLineage;
    const timer = setTimeout(() => {
      // A queued callback cannot consume a replacement's timer or save its content.
      if (this.contentLineage !== lineage || this.autoSaveTimer !== timer) return;
      this.autoSaveTimer = null;
      void this.saveCurrentWithAutoSaveState().catch((error) => {
        log.error("Project auto-save failed", error);
      });
    }, this.autoSaveDelayMs);
    this.autoSaveTimer = timer;
    // Publish after registration: a synchronous subscriber may schedule its own save.
    // 이미 pending 이면 같은 상태를 다시 알려도 구독자가 볼 새 정보가 없다. 붓 드래그는 표본마다 여기로 오고,
    // 구독자(상단바 저장 표시·자료집 발밑 상태)가 매번 글자를 다시 써 문서 전체 스타일 재계산을 일으킨다.
    if (republishPending || this.autoSaveState.kind !== "pending") this.setAutoSaveState({ kind: "pending" });
  }

  private clearAutoSaveRetry(): void {
    if (!this.autoSaveRetryTimer) return;
    clearTimeout(this.autoSaveRetryTimer);
    this.autoSaveRetryTimer = null;
  }

  private scheduleAutoSaveRetry(lineage: number): void {
    // The error-state subscriber may have replaced the failed save's project.
    if (this.contentLineage !== lineage || this.autoSaveRetryTimer) return;
    const delay = Math.min(
      this.autoSaveRetryBaseDelayMs * 2 ** this.autoSaveRetryCount,
      this.autoSaveRetryMaxDelayMs,
    );
    const timer = setTimeout(() => {
      if (this.contentLineage !== lineage || this.autoSaveRetryTimer !== timer) return;
      this.autoSaveRetryTimer = null;
      void this.saveCurrentWithAutoSaveState().catch((error) => {
        log.error("Project auto-save retry failed", error);
      });
    }, delay);
    this.autoSaveRetryTimer = timer;
    this.startHealthCheck(lineage);
  }

  /**
   * Periodic lightweight probe while in error state. If the DB responds we
   * immediately attempt a flush instead of waiting for the next backoff tick.
   */
  private startHealthCheck(lineage: number): void {
    if (this.healthCheckTimer && this.healthCheckLineage === lineage) return;
    this.stopHealthCheck();
    const timer = setInterval(() => this.runHealthCheck(lineage, timer), this.healthCheckIntervalMs);
    this.healthCheckTimer = timer;
    this.healthCheckLineage = lineage;
  }

  private stopHealthCheck(): void {
    if (!this.healthCheckTimer) return;
    clearInterval(this.healthCheckTimer);
    this.healthCheckTimer = null;
  }

  private async runHealthCheck(lineage: number, timer: ReturnType<typeof setInterval>): Promise<void> {
    if (this.contentLineage !== lineage || this.healthCheckTimer !== timer) return;
    if (!this.loaded || !this.remotePersistenceEnabled) {
      this.stopHealthCheck();
      return;
    }
    if (!this.repository.currentTarget()) {
      this.stopHealthCheck();
      return;
    }
    const reachable = await this.repository.probe();
    if (this.contentLineage !== lineage || this.healthCheckTimer !== timer) return;
    if (reachable) {
      log.info("Health check: DB reachable, attempting flush");
      this.stopHealthCheck();
      this.clearAutoSaveRetry();
      this.autoSaveRetryCount = 0;
      void this.saveCurrentWithAutoSaveState().catch((error) => {
        log.error("Health-check-triggered flush failed", error);
      });
    } else {
      log.warn("Health check: DB not reachable — not triggering flush");
    }
  }

  /** Browser "online" event: network interface came back. */
  private onNetworkRestored(): void {
    if (!this.loaded || !this.remotePersistenceEnabled) return;
    if (this.autoSaveState.kind !== "error") return;
    log.info("Network restored, attempting immediate flush");
    this.stopHealthCheck();
    this.clearAutoSaveRetry();
    void this.saveCurrentWithAutoSaveState().catch((error) => {
      log.error("Online-event flush failed", error);
    });
  }

  private async saveCurrentWithAutoSaveState(): Promise<ProjectFlushResult> {
    // Coalesce concurrent flush calls onto one network round-trip, then re-run
    // if the user painted more tiles while that round-trip was in flight.
    const lineage = this.contentLineage;
    if (this.persistInFlight && this.persistInFlightLineage !== lineage) {
      // A replacement's explicit request waits for the older transport, but
      // neither inherits its result nor gives that old save catch-up authority.
      try {
        await this.persistInFlight;
      } catch (error) {
        // The original promise still rejects to its callers. Only this separate
        // owner's request may proceed after the failed transport has settled.
        log.warn("Earlier project save failed before queued replacement flush", error);
      }
      if (this.contentLineage !== lineage) return { kind: "disabled" };
      return await this.saveCurrentWithAutoSaveState();
    }
    if (this.persistInFlight && this.persistInFlightLineage === lineage) {
      const inFlightResult = await this.persistInFlight;
      if (this.contentLineage === lineage && this.dirtySinceLastPersist && this.loaded && this.remotePersistenceEnabled) {
        return await this.saveCurrentWithAutoSaveState();
      }
      return inFlightResult;
    }
    this.setAutoSaveState({ kind: "saving" });
    // Status subscribers run synchronously and may replace the project (and even
    // start its own flush). This request no longer authorizes a write after that.
    if (this.contentLineage !== lineage) return { kind: "disabled" };
    const target = this.repository.currentTarget();
    const canonical = Object.hasOwn(this.current, "spatialAuthoring") || this.writeAuthority?.mode === "canonical";
    const run = (async (): Promise<ProjectFlushResult> => {
      try {
        // Local-first catch-up: if paint lands during a save RTT, persist again
        // immediately instead of reporting "saved" while still dirty and waiting
        // the full autosave debounce (tiles stay local; DB just lags one hop).
        let result = await this.persistCurrent();
        let lastSavedAt = this.lastSavedAt;
        while (
          this.dirtySinceLastPersist
          && this.contentLineage === lineage
          && this.loaded
          && this.remotePersistenceEnabled
          && result.kind === "saved"
          && (!canonical || this.contentLineage === lineage)
          && target !== null && sameProjectTarget(target, this.repository.currentTarget())
        ) {
          if (result.written !== false) lastSavedAt = Date.now();
          result = await this.persistCurrent();
        }
        if (target && !sameProjectTarget(target, this.repository.currentTarget())) return result;
        if (this.contentLineage === lineage) {
          this.setAutoSaveState(autoSaveStateForFlushResult(result, this.tabOnlySession(), lastSavedAt));
          this.autoSaveRetryCount = 0;
          this.stopHealthCheck();
        }
        return result;
      } catch (error) {
        if (target && !sameProjectTarget(target, this.repository.currentTarget())) throw error;
        if (error instanceof SpatialPersistenceError || error instanceof ProjectRoutingError) {
          this.persistenceRecovery = { kind: "blocked", error, actions: ["reload", "export-copy"] };
          this.clearAutoSaveRetry();
          this.stopHealthCheck();
        }
        if (this.contentLineage === lineage) {
          this.autoSaveRetryCount += 1;
          this.setAutoSaveState({ kind: "error", message: autoSaveErrorMessage(error), retryCount: this.autoSaveRetryCount });
          if (this.remotePersistenceEnabled) this.scheduleAutoSaveRetry(lineage);
        }
        throw error;
      } finally {
        if (this.persistInFlightLineage === lineage) this.persistInFlight = null;
      }
    })();
    this.persistInFlight = run;
    this.persistInFlightLineage = lineage;
    return await run;
  }

  private async persistCurrent(): Promise<ProjectFlushResult> {
    if (!canWriteTeamProject()) return { kind: "disabled" };
    // 미룬 부팅 정규화가 끝나기 전에는 쓰지 않는다 — 정규화 안 된 문서가 정본이 되면 안 된다(실패면 여기서 던진다).
    if (this.deferredBootNormalization) await this.whenBootNormalized();
    // Always checkpoint open drafts to localStorage before remote I/O so a
    // tab crash mid-save can still recover the event editor session.
    syncEventDraftVaultFromProject(this.current);
    persistEventDraftVaultNow();
    if (!this.remotePersistenceEnabled) {
      if (this.remotePersistenceDisabledReason === "dev-showcase") {
        // fresh/blank 위치에서는 기록이 스킵되므로(false 반환) dirty를 유지한다(결함 ⑧·⑩).
        // 쓰지 않을 위치면 사본을 만들지 않는다 — 예전에는 인자를 먼저 만들어 매 저장마다 전체 복제(새 프로젝트 기본 자료 약 1.2s)를 하고 버렸다.
        // 쓸 때도 곧바로 직렬화만 하므로 복제 없는 보기로 충분하다.
        if (canSaveDevProjectOverride() && saveDevProjectOverride(projectViewWithoutEventDrafts(this.current))) {
          this.dirtySinceLastPersist = false;
          if (diagnosticObserved("authoring")) publishDiagnostic({ category: "authoring", phase: "saved", generation: this.mutationGeneration, storage: "local" });
          return { kind: "saved-local", written: true };
        }
        return { kind: "saved-local", written: false };
      }
      return this.remotePersistenceDisabledReason === null ? { kind: "not-configured" } : { kind: "disabled" };
    }
    // Snapshot local state at submit time. Paint during await must win over the response.
    const config = this.repository.currentTarget();
    if (!config) return { kind: "not-configured" };
    if (this.persistenceRecovery.kind === "blocked" && this.persistenceRecovery.error.code === "activation-stale") {
      throw this.persistenceRecovery.error;
    }
    const target = Object.freeze({ ...config });
    const generationAtSubmit = this.mutationGeneration;
    const diagnosticOwner = diagnosticToken();
    const lineageAtSubmit = this.contentLineage;
    const projectAtSubmit = this.current;
    // 어댑터가 제출 내용의 사적 사본(`submitted`)을 돌려주면(returnsSubmittedCopy) 복제 없는 보기를 넘긴다. 이 보기는
    // 어댑터가 await 전에 동기로 패치·직렬화로 다 읽는다(electronRepository). 실측(2026-09-26, 81MB 새
    // 프로젝트): 저장마다 전체 복제 1.2s + 기준본 요약 기억 넘기기 1.9s 가 메인 스레드를 막았다.
    // 사적 사본이 필요한 드문 경로(팀 병합·충돌 기준)는 아래에서 제출 시점 복제본을 따로 만든다.
    const viewSubmit = this.repository.returnsSubmittedCopy === true;
    const submittedProject = viewSubmit ? projectViewWithoutEventDrafts(projectAtSubmit) : projectWithoutEventDrafts(projectAtSubmit);
    // 커밋 로그가 쓸 diff baseline — **이 저장 직전에 서버가 갖고 있던 내용**이다.
    // 아래에서 `this.persistedBaseline` 을 저장 결과로 갈아치우므로 여기서 잡아두지 않으면
    // 커밋 diff 가 "자기 자신과의 비교"(=빈 diff)로 무너진다. await 앞에서 읽는 이유는
    // normalizeCurrentProject 가 persistInFlight 코얼레싱 밖에서 persistCurrent 를 직접
    // 부르는 경로가 있어서다 — RTT 중에 이 필드가 다른 저장에 의해 바뀔 수 있다.
    const commitBaseline = this.persistedBaseline;
    // 복제 제출본은 매번 새 객체라 맵 패치 비교(`sameTilesetValue` 의 요약)가 타일셋 수백 칸을 처음부터 다시
    // 요약했다. 기준본의 요약 기억을 넘겨 바뀜 가지만 다시 계산하게 한다(기억은 값 대조로만 채택된다).
    // 보기 제출본은 current 의 객체를 공유해 기억이 이미 붙어 있으므로 넘길 것이 없다.
    if (commitBaseline && !viewSubmit) shareContentDigests(commitBaseline, submittedProject);
    const authority = this.writeAuthority ?? undefined;
    const result = commitBaseline
      ? await this.repository.saveMapPatch({ project: submittedProject, baseProject: commitBaseline, authority }, target)
      : await this.repository.save(submittedProject, target, authority);
    if (result.kind === "not-configured") return result;
    if (result.kind === "conflict") return result;
    if (result.written === false) {
      if (this.contentLineage === lineageAtSubmit && sameProjectTarget(target, this.repository.currentTarget())
        && this.mutationGeneration === generationAtSubmit) {
        this.dirtySinceLastPersist = false;
      }
      return result;
    }
    // 보기 제출본은 current 와 객체를 공유하므로 여기서부터는 붙잡지 않는다. 어댑터가 await 전에 만든 사적 사본을 쓴다.
    const submittedPrivate = result.submitted ?? (viewSubmit ? projectWithoutEventDrafts(submittedProject) : submittedProject);
    const savedProject = result.project ?? submittedPrivate;
    // Keep accepted content detached even if a replacement arrives during receipt hashing.
    // 복제는 `projectWithoutEventDrafts` → `cloneProjectSharingReferenceDocuments` 가 한다:
    // 맵·DB·타일셋 레코드는 새 객체지만 타일셋 참고문서 배열은 **일부러 공유**한다.
    // 문서는 통째로 교체만 하고 원소를 고치지 않는 계약이고(projectClone.ts 머리말), 공유해야
    // 다음 저장의 문서 비교가 배열 실체 하나로 끝난다(projectPatch.sameTilesetValue).
    // 예전의 바깥 structuredClone 은 그 배열까지 떼어 내 저장마다 42MB 를 복사하고, 비교를
    // 언제나 «다른 배열»로 만들어 전체 문서를 다시 직렬화하게 했다(2026-09-25 실측 약 0.6s + 1.5s).
    // 호스트가 아무것도 돌려보내지 않았으면(제출한 것을 그대로 썼다는 뜻) 제출본이 이미 사적이고
    // draft 가 없으므로 다시 복제하지 않는다 — 같은 내용을 두 번 복제하는 유일한 이유가 없었다.
    // 아래 mergeTeamProject · 기준본 교체는 savedProject !== submittedProject 인 경우에만 돌고,
    // delta 결과는 대입 전에 structuredClone 된다. 에쿠가 오면(팀 및합) 그때만 복제한다.
    const acceptedBaseline = savedProject === submittedPrivate ? submittedPrivate : projectWithoutEventDrafts(savedProject);
    // 영수증의 contentIdentity 는 처음 읽힐 때 계산한다. 읽는 곳은 조수 실행의 저장 증명·체크포인트뿐이고,
    // 사람의 자동저장은 한 번도 읽지 않는다. 대상 acceptedBaseline 은 persistedBaseline 으로 교체만 될 뿐
    // 제자리 수정되지 않으므로 늦게 계산해도 같은 값이다. 요약 캐시(jsonContentDigest)라 바뀐 가지만 다시 계산한다.
    // 계산이 실패하면(정규화할 수 없는 중간 문서) 어느 읽기와도 맞지 않는 표식을 돌려 증명을 실패시킨다.
    const revisionId = randomUuid();
    let contentIdentity: string | undefined;
    const receipt: ProjectPersistenceReceipt = Object.freeze({
      revisionId,
      projectId: target.projectId,
      mutationGeneration: generationAtSubmit,
      get contentIdentity(): string {
        if (contentIdentity === undefined) {
          try {
            contentIdentity = persistedContentIdentity(acceptedBaseline);
          } catch (error) {
            log.warn("Accepted project could not produce a content identity", error);
            contentIdentity = `${UNAVAILABLE_CONTENT_IDENTITY}${revisionId}`;
          }
        }
        return contentIdentity;
      },
      ...(result.sha256 ? { sha256: result.sha256 } : {}),
      ...(result.authority?.mode === "canonical" && result.authority.revision !== undefined ? { serverRevision: result.authority.revision } : {}),
    });
    this.persistenceTargets.set(receipt, { target, contentLineage: lineageAtSubmit, projectAtSubmit });
    recordManualProjectCommitAfterSave(savedProject, commitBaseline);
    // Historical saves retain proof, but cannot adopt a baseline, metadata or dirty state
    // into a replacement project (including a replacement during the hash await).
    if (this.contentLineage !== lineageAtSubmit || !sameProjectTarget(target, this.repository.currentTarget())) return receipt ? { ...result, receipt } : result;
    if (result.authority) this.writeAuthority = result.authority;
    this.persistenceRecovery = { kind: "ready", ...(result.mirror ? { mirror: result.mirror } : {}) };
    let receivedTeamChanges = false;
    let reconciledTeamProject = false;
    this.persistedBaseline = acceptedBaseline;
    if (this.repository.kind === 'local') {
      // No returned document means the host wrote exactly what was submitted; skip two
      // whole-project canonical stringifies on every save.
      receivedTeamChanges = savedProject !== submittedPrivate
        && serializeForComparison(savedProject) !== serializeForComparison(submittedPrivate);
      if (receivedTeamChanges) {
        const merged = mergeTeamProject(submittedPrivate, projectWithoutEventDrafts(this.current), savedProject);
        if (merged.kind === 'merged') {
          this.current = preserveEventDraftsOnProject(merged.project, this.current);
          reconciledTeamProject = true;
        } else {
          // An edit made during I/O conflicts with an accepted team change. Keep its old
          // base so the next save reports a conflict rather than silently rebasing it away.
          this.persistedBaseline = submittedPrivate;
        }
      }
    }
    this.lastPersistenceReceipt = receipt ?? null;
    this.lastSavedHostRevision = result.revision ?? null;
    if (receipt && diagnosticOwner && diagnosticOwner === diagnosticToken() && diagnosticObserved("authoring")) {
      publishDiagnostic({ category: "authoring", phase: "saved", generation: generationAtSubmit, storage: "remote" });
    }
    const audioDescriptions = applyAudioDescriptionDelta(
      submittedPrivate.audioDescriptions,
      this.current.audioDescriptions,
      savedProject.audioDescriptions,
    );
    const monsterMetadata = applyMonsterMetadataDelta(
      submittedPrivate.monsterMetadata,
      this.current.monsterMetadata,
      savedProject.monsterMetadata,
    );
    // 참조가 같으면 글로 만들어 대조할 필요가 없다(값이 크면 저장마다 두 번 직렬화했다).
    const sameJson = (a: unknown, b: unknown): boolean => a === b || JSON.stringify(a) === JSON.stringify(b);
    if (reconciledTeamProject || !sameJson(audioDescriptions, this.current.audioDescriptions)
      || !sameJson(monsterMetadata, this.current.monsterMetadata)) {
      const reconciledProject = { ...this.current };
      if (audioDescriptions === undefined) delete reconciledProject.audioDescriptions;
      else reconciledProject.audioDescriptions = structuredClone(audioDescriptions);
      if (monsterMetadata === undefined) delete reconciledProject.monsterMetadata;
      else reconciledProject.monsterMetadata = structuredClone(monsterMetadata);
      this.current = reconciledProject;
      // Synchronization is observable, but is not a new authored mutation.
      this.emit({ scope: "project", origin: "system", projectSwitch: reconciledTeamProject && receivedTeamChanges });
    }
    // A synchronization subscriber may itself replace the project.
    if (this.contentLineage !== lineageAtSubmit) return receipt ? { ...result, receipt } : result;
    // Local-first: never replace live maps with the save response.
    // Doing so rewound brush strokes that landed during the network RTT
    // (user symptom: painted tiles pop back / cancel after a moment).
    if (this.mutationGeneration === generationAtSubmit) {
      this.dirtySinceLastPersist = false;
    } else {
      // Newer local edits exist. Keep dirty; saveCurrentWithAutoSaveState's
      // immediate catch-up loop (or a concurrent flush waiter) persists them.
      // Do not arm the 4s autosave debounce here — that left a "saved" gap.
      this.dirtySinceLastPersist = true;
    }
    return receipt ? { ...result, receipt } : result;
  }

  /**
   * Load/switch to a project while restoring any crash-recovered event drafts
   * for the current DB project id.
   */
  private adoptProject(project: Project, options: { readonly restoreVault: boolean }): void {
    this.contentLineage += 1;
    this.lastPersistenceReceipt = null;
    this.lastSavedHostRevision = null;
    this.writeAuthority = null;
    this.persistenceRecovery = { kind: "ready" };
    clearEventDraftVault();
    clearCopiedEventPage();
    if (options.restoreVault && canWriteTeamProject()) {
      loadEventDraftVaultFromLocalStorage();
      // 세션 스냅샷이 초안 금고보다 뒤다. 붙여넣기는 초안이 아니라서, 옛 초안이 목록을 이기면 안 된다.
      this.current = applySessionEvents(applyEventDraftVault(project));
    } else {
      this.current = project;
    }
    syncEventDraftVaultFromProject(this.current);
  }

  private async readRemoteProject(): Promise<{
    readonly project: Project | null;
    readonly authority: ProjectWriteAuthority | null;
    readonly target: ProjectTarget | null;
  }> {
    const target = this.repository.currentTarget();
    const lineage = this.contentLineage;
    const generation = this.mutationGeneration;
    let authority: ProjectWriteAuthority | null = null;
    try {
      const project = await this.repository.loadProject(target, value => { authority = value; });
      if (this.contentLineage !== lineage || this.mutationGeneration !== generation || (target && !sameProjectTarget(target, this.repository.currentTarget()))) {
        throw new ProjectRoutingError("target-changed", "Local content or target changed while loading; the late response was not adopted.");
      }
      return { project, authority, target };
    } catch (error) {
      if (this.contentLineage === lineage && target && sameProjectTarget(target, this.repository.currentTarget())
        && (error instanceof SpatialPersistenceError || error instanceof ProjectRoutingError)) {
        this.persistenceRecovery = { kind: "blocked", error, actions: ["reload", "export-copy"] };
      }
      throw error;
    }
  }

  private recordBootRepair(change: ProjectChangeDescriptor): void {
    // 번들 예제·개발 샘플은 정규화한 문서를 편집의 시작점으로 삼는다.
    this.markLocalMutation(change, undefined, this.remotePersistenceDisabledReason !== "dev-showcase");
  }

  private async normalizeCurrentProject(options: { readonly persistIfChanged?: boolean } = {}): Promise<void> {
    if (!canWriteTeamProject()) return;
    const persistIfChanged = options.persistIfChanged !== false;
    // Helpers can report transient changes while reaching the same final structure.
    // 변경 판정은 내용 요약(`jsonContentDigest`)으로 한다 — 키 순서를 무시하고 모든 필드·배열 자리·값을 본다
    // (예전 `normalizationFingerprint` 와 같은 판정, 타일 격자는 손실 없는 SHA 로). 요약은 노드마다 기억되고
    // 로드는 이 직전에 커밋 기준본 요약을 이미 만든다. 실측(2026-09-27, 82MB): 지문 두 번 3.4s → 기억 대조 약 0.6s.
    // 정규화기는 타일셋 항목을 제자리에서 고칠 수 있다 — 믿은 공유 항목 기록을 버려 앞뒤 요약이 끝까지 대조하게 한다.
    // 같은 빌드·같은 공용 판본이 이미 정규화한 문서면 정규화기도, 전후 요약도 건너뛴다(bootNormalization.ts 머리말).
    // 표식이 없거나 짝이 다르면(옛 파일·미마이그 사본·새 빌드) 예전처럼 전부 돌리고, 끝난 뒤 표식을 새긴다.
    const bootMarker = currentBootNormalizationMarker();
    const skipNormalizers = bootNormalizationMatches(this.current, bootMarker);
    // 정규화기(ensureBundledTilesets)는 번들 타일셋 정의를 동기로 읽는다. 편집기는 정의를 지연으로 싣으므로(bundledJson.ts)
    // 돌리기 전에 한꺼번에 읽어 둔다 — 건너뛰는 웜 부팅은 읽지 않는다. 기다리는 동안 문서가 바뀌면 아래는 새 문서를 정규화한다.
    const definitions = skipNormalizers ? null : preloadBundledTilesetDefinitionsForNormalization(this.current);
    if (definitions) await definitions;
    // 현행 몬스터 그림(5×4 20칸 시트) 데이터도 늦게 읽는다 — 아래 정규화기 currentMonsterArt 가 동기로 설치한다.
    if (!skipNormalizers) await preloadCurrentMonsterArt();
    // 로드가 미룬 타일셋 요약은 정규화기가 고치기 전에 끝나 있어야 한다(electronRepository).
    if (!skipNormalizers) await this.repository.settleDeferredDigests?.();
    if (!skipNormalizers) forgetTrustedSharedEntries();
    // 표식을 새길 수 있는 빌드(bootMarker 있음)는 정규화 뒤 어차피 «바뀜»으로 저장한다 — 전후 문서 요약은 이름표(어느 정규화기가
    // 손댔나)에만 쓰였다. 문서 전체 요약 두 번이 새 빌드 첫 부팅의 정규화 단계 CPU 의 약 60%(3.9s / 6.3s)였다(2026-10-25 프로필).
    // 그 경우 정규화기 자신의 보고(applied)로 이름표를 단다. 표식이 없는 빌드(수정된 트리·개발)만 예전처럼 요약으로 판정한다.
    const digestChanges = !skipNormalizers && bootMarker === null;
    const before = digestChanges ? jsonContentDigest(this.current) : null;
    // 어느 정규화기가 실제로 손을 댔는지 이름으로 남긴다.
    // 실측(2026-08-29): 이 13개는 `this.current` 를 in-place 로 고치면서 markLocalMutation 을
    // 부르지 않는다 — 프로젝트가 로드 중에 조용히 바뀌는데 그 사실이 어디에도 안 남아서
    // "내가 안 건드렸는데 값이 달라졌다" 를 추적할 수 없었다.
    const normalizers: readonly (readonly [string, boolean])[] = skipNormalizers ? [] : [
      ["legacyDialogue", rewriteLegacyAdvancedDialogueInProject(this.current)],
      ["mapConnections", ensureProjectMapConnections(this.current)],
      ["mapTreeCoverage", ensureMapTreeCoversAllMaps(this.current)],
      ["switchVariableSlots", ensureSwitchVariableSlots(this.current)],
      ["bundledTilesets", ensureBundledTilesets(this.current)],
      // jp_city 지면 오토타일이 맵 밖과 이어지게 바뀐 뒤(2026-10-20), 구워 저장된 맵의 둘레 한 겹을 다시 맞춘다(jpCityEdgeMigration.ts).
      ["jpCityEdgeConnect", reshapeJpCityMapBorders(this.current)],
      ["sharedTileReferences", ensureSharedTileReferences(this.current)],
      ["bundledReferenceImages", externalizeBundledReferenceImages(this.current)],
      ["interiorPropLayers", repairInteriorTransparentPropLayers(this.current)],
      ["legacyRmTileset", removeLegacyRmTileset(this.current)],
      ["legacySpriteRefs", removeLegacySpriteReferences(this.current)],
      ["bundledResourceProfiles", ensureBundledResourceProfiles(this.current)],
      ["databaseIconResources", ensureDefaultDatabaseIconResources(this.current)],
      // 팩 이전 스냅샷은 anim_gen_* 이 없어 스타터 아이템·스킬 참조가 끊긴다 —
      // 그대로 두면 fail-closed 재생 게이트가 ▶테스트를 조용히 막는다.
      ["bundledBattleAnimations", ensureBundledBattleAnimations(this.current)],
      // 상태 목록이 비어 있을 때만 기본 상태(독·암흑·침묵·혼란·수면·마비·기절·강화)를 넣는다.
      ["starterStates", seedStarterStatesIfEmpty(this.current)],
      // 로스터 직업·예비 배우·스킬·기믹 상태 8종 중 빠진 것만 심는다(저자 레코드·시작 파티는 그대로).
      ["retroRoster", ensureRetroRosterRecords(this.current)],
      // 기본 적이 쓰는 현행 몬스터 id 에 그 그림(초상 + 20칸 시트)을 넣는다 — 같은 id 업로드는 그대로(currentMonsterArt.ts).
      ["currentMonsterArt", ensureCurrentMonsterArt(this.current)],
      // 걷기 그림과 다른 인물의 얼굴을 짝으로 맞춘다(2026-09-28 전수 조사, faceMatchRepair.ts).
      ["faceMatches", faceMatchesRepaired(repairFaceMatches(this.current))],
    ];
    const appliedNormalizers = normalizers.filter(([, applied]) => applied).map(([name]) => name);
    const changed = digestChanges ? before !== jsonContentDigest(this.current) : !skipNormalizers && appliedNormalizers.length > 0;
    if (!skipNormalizers) {
      forgetTrustedSharedEntries();
      // digestChanges 가 방금 신뢰 없이 this.current 전체를 끝까지 대조해 요약을 마쳤으므로 타일셋은 신뢰로 승격한다
      // (업로드 자산은 아래 repairUploadedFacesetSheets 가 고칠 수 있으므로 타일셋만 신뢰한다).
      if (digestChanges) trustSharedProjectEntries({ tilesets: this.current.tilesets });
    }
    // 정규화기가 타일셋 원소를 제자리에서 고쳤을 수 있다 — 그 전에 만든 번들 차이 보기는 버리고 다음 저장 보기에서 다시 만든다.
    if (!skipNormalizers) forgetBundledTilesetDiffViews(this.current);
    // 표식은 변경 판정(요약 대조) 뒤에 새긴다 — 표식 때문에 «정규화기가 손댔다»고 오판하지 않는다.
    const stamped = !skipNormalizers && bootMarker !== null;
    if (stamped) stampBootNormalization(this.current, bootMarker);
    if (changed || stamped) {
      this.recordBootRepair({
        scope: "system",
        label: changed ? `프로젝트 정규화 (${appliedNormalizers.length}종)` : "프로젝트 정규화 표식",
        origin: "system",
        fields: changed ? appliedNormalizers.map((name) => ({ path: name, after: true })) : [{ path: "meta.bootNormalization", after: true }],
      });
    }
    // 업로드 시트의 진짜 절단은 canvas 가 필수라 동기 보정 배열 밖에서 돌린다.
    // 쪼갤 것이 없으면 await 조차 하지 않는다 — 로드 경로에 자시합을 더하면 지속화 순서가 바뀐다.
    const repairTarget = this.current;
    const repairLineage = this.contentLineage;
    const facesRepaired = hasPendingFacesetSheetRepair(repairTarget)
      ? await repairUploadedFacesetSheets(repairTarget)
      : false;
    // The repair mutates its captured object, not necessarily the current project.
    // A normal edit can also replace that object without advancing load lineage.
    if (this.current !== repairTarget || this.contentLineage !== repairLineage) return;
    if (facesRepaired) {
      this.recordBootRepair({ scope: "system", origin: "system", label: "Faceset sheet migration" });
      this.emit();
    }
    // 파일 저장이 있는 호스트면 인라인 업로드 자산을 지금 파일 참조로 바꾼다(inlineMediaRefs.ts 머리말).
    // 로드가 끝나기 전이라 조수 실행 기준이 잡히기 전이다 — 나중에 호스트가 문서를 다시 쓰면 실행 기준이 무너진다.
    const mediaTarget = this.current;
    const media = this.repository.supportsAssetRefs && this.remotePersistenceEnabled
      ? await separateInlineUploadedMedia(mediaTarget, this.repository.assets)
      : null;
    if (this.current !== mediaTarget || this.contentLineage !== repairLineage) return;
    if (media) {
      this.current = media.project;
      this.markLocalMutation({ scope: "system", origin: "system", label: `업로드 자산 파일 분리 (${media.assetIds.length}건)` });
      this.emit();
    }
    // 정규화가 끝난 스토어의 타일셋·업로드 자산은 이후 제자리 수정되지 않는다(cloneProjectForUpdate 계약).
    // load() 경로에서도 소유 표지를 붙여 카탈로그 토큰·플레이 문자열·복제 캐시가 매 편집마다 무효화되지 않게 한다.
    trustStoreOwnedEntries(this.current);
    // Boot load must not block the editor on a full remote rewrite (~2MB+).
    // Schedule deferred auto-save so the shell can paint first.
    if ((changed || stamped || facesRepaired || media) && this.remotePersistenceEnabled) {
      this.dirtySinceLastPersist = true;
      if (persistIfChanged && this.writeAuthority?.mode !== "canonical") await this.persistCurrent();
      else if (persistIfChanged && !this.persistInFlight) await this.saveCurrentWithAutoSaveState();
      else {
        this.dirtySinceLastPersist = true;
        this.scheduleAutoSave();
      }
    }
  }

  /**
   * 부팅 뒤 도착한 공용 타일 참고문서를 현재 프로젝트에 보강한다. 부팅 정규화와 같은 함수를 쓰고, 바뀐 것이
   * 있을 때만 시스템 변경으로 남기고 자동저장한다. 로드 전이거나 읽기 전용이면 손대지 않는다 — 다음 로드의 정규화가 한다.
   */
  applySharedReferenceRefresh(): boolean {
    if (!this.loaded || this.currentValue === null || !canWriteTeamProject() || this.readOnlyProjectSnapshot) return false;
    // 보강할 타일셋이 없으면 프로젝트를 복제하지 않는다(대부분의 프로젝트가 이 경우다).
    if (!sharedTileReferencesTouch(this.current)) return false;
    // 부팅 정규화가 같은 판본을 이미 넣었으면 바뀔 것이 없다 — 복제 전에 본다. 실측(2026-09-28, 팀 참여 창 부팅):
    // 바뀔 것 없는 갱신이 문서 복제 1.5s 를 먼저 치렀다.
    if (!applySharedTileReferenceEntries(this.current, undefined, { dryRun: true })) return false;
    const draft = cloneProjectSharingReferenceDocuments(this.current);
    if (!applySharedTileReferenceEntries(draft)) return false;
    this.current = draft;
    trustStoreOwnedEntries(this.current);
    this.recordBootRepair({ scope: "system", origin: "system", label: "공용 타일 참고문서 갱신", fields: [{ path: "sharedTileReferences", after: true }] });
    this.emit({ scope: "project", origin: "system" });
    if (this.remotePersistenceEnabled) this.scheduleAutoSave();
    return true;
  }

  /** 주소창에 ?project=&name= 반영 (공유/북마크). 로컬 폴더 대상에서는 주소가 아니라 폴더가 정본이다. */
  private syncProjectUrlBar(): void {
    if (!this.remotePersistenceEnabled) return;
    const target = this.repository.currentTarget();
    if (target === null || !isRemoteTarget(target)) return;
    const projectId = target.projectId;
    if (!projectId) return;
    syncProjectToUrl({
      projectId,
      projectName: this.current.meta?.title ?? null,
    });
  }
}

/** `preserveEventDraftsOnProject` 의 «지금 프로젝트» 자리 — 맵이 없어 살아 있는 편집 초안도 없다(그 함수는 live.maps 만 읽는다). */
const emptyLiveProject = { maps: {} } as unknown as Project;

export const store = new ProjectStore();
// 프로젝트 저작 적 도트 시트(도트 몬스터 공방)를 미리보기·전투가 번들 시트처럼 찾게 한다.
setPixelEnemySheetProjectSource(() => store.getCurrent());

function cloneTileStacks(stacks: Record<number, number[]>): Record<number, number[]> {
  const copy: Record<number, number[]> = {};
  for (const [index, tiles] of Object.entries(stacks)) copy[Number(index)] = tiles.slice();
  return copy;
}

function deepFreeze<T>(value: T): DeepReadonly<T> {
  if (value && typeof value === "object" && !Object.isFrozen(value)) {
    if (value instanceof Map || value instanceof Set) {
      throw new TypeError("E2E snapshots cannot contain mutable collections");
    }
    for (const child of Object.values(value)) deepFreeze(child);
    Object.freeze(value);
  }
  return value as DeepReadonly<T>;
}

function ensureProjectMapConnections(project: Project): boolean {
  if (Array.isArray(project.mapConnections)) return false;
  project.mapConnections = [];
  return true;
}

function faceMatchesRepaired(result: { readonly actors: number; readonly eventFaces: number }): boolean {
  return result.actors + result.eventFaces > 0;
}

/**
 * 바깥 저장을 얹을 때 실행 취소 기록에 줄 차이(기준본 → 받은 저장본). 타일셋은 객체 동일성으로만 가른다 —
 * 내용 요약으로 대조하면 받은 저장본의 새 타일셋 객체를 전부 해시해 반영이 수 초 늦는다(2026-11-06 실측 2.4s).
 * 내용이 같은 타일셋이 차이에 들어가도 기록은 같은 내용을 얹을 뿐이다.
 */
async function externalChangePatch(base: Project, next: Project): Promise<ProjectDocumentPatch> {
  const { tilesets: baseTilesets, ...baseRest } = base;
  const { tilesets: nextTilesets, ...nextRest } = next;
  const patch = await diffProjectDocumentsSliced(baseRest, nextRest, yieldToTask);
  const set = Object.fromEntries(Object.entries(nextTilesets).filter(([id, tileset]) => baseTilesets[id] !== tileset));
  const del = Object.keys(baseTilesets).filter((id) => !Object.hasOwn(nextTilesets, id));
  if (Object.keys(set).length === 0 && del.length === 0) return patch;
  return { ...patch, tilesets: { ...(Object.keys(set).length > 0 ? { set } : {}), ...(del.length > 0 ? { del } : {}) } };
}

function ensureMapTreeCoversAllMaps(project: Project): boolean {
  return repairMapTreeOrphans(project);
}

function autoSaveStateForFlushResult(result: ProjectFlushResult, sessionNotPersisted: boolean, lastSavedAt: number | null): AutoSaveState {
  switch (result.kind) {
    case "saved":
      if (result.written === false) return lastSavedAt === null ? { kind: "idle" } : { kind: "saved", at: lastSavedAt };
      return { kind: "saved", at: Date.now() };
    case "saved-local":
      return sessionNotPersisted ? nonPersistentSessionAutoSaveState() : { kind: "saved", at: Date.now() };
    case "conflict":
      return { kind: "error", message: "온라인 저장이 충돌했습니다. 저장본을 다시 불러온 뒤 저장하세요." };
    case "disabled":
      return { kind: "error", message: "온라인 저장을 사용할 수 없습니다." };
    case "not-configured":
      return { kind: "error", message: "온라인 저장 연결이 필요합니다." };
    case "not-loaded":
      return { kind: "idle" };
  }
}

function nonPersistentSessionAutoSaveState(): AutoSaveState {
  return {
    kind: "error",
    code: "session-not-persisted",
    message: "이 탭에만 있어요. 저장되지 않습니다.",
  };
}

function scheduleIdleWork(run: () => void): void {
  const idle = (globalThis as { requestIdleCallback?: (cb: () => void, options?: { timeout: number }) => number }).requestIdleCallback;
  if (typeof idle === "function") idle(run, { timeout: 3_000 });
  else setTimeout(run, 500);
}

/** 저장 형태(초안 제외·와이어 보기)의 내용 요약. 영수증과 재로드 검증이 같은 함수를 써야 비교가 성립한다. */
function persistedContentIdentity(project: Project): string {
  return jsonContentDigest(projectWireView(projectViewWithoutEventDrafts(project)))!;
}

function autoSaveErrorMessage(error: unknown): string {
  return error instanceof Error ? error.message : "알 수 없는 저장 오류";
}
