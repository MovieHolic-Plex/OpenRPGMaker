import type { Project } from "@/project/types";
import { isBareTileMap } from "../v2/blankStart";
import type { PiToolShape } from "./toolAdapter";

export type LeadWorkerStatus = "waiting" | "running" | "review" | "done" | "failed" | "cancelled";

export interface LeadWorkerRegion {
  readonly x: number;
  readonly y: number;
  readonly width: number;
  readonly height: number;
}

export interface LeadWorkerSummary {
  readonly workerId: string;
  readonly threadId?: string;
  readonly ticketId?: number;
  readonly title: string;
  readonly task: string;
  readonly mapId: string | null;
  readonly mapName: string | null;
  readonly region?: LeadWorkerRegion;
  readonly status: LeadWorkerStatus;
  readonly action?: string;
  readonly summary?: string;
  readonly error?: string;
  readonly startedAt?: number;
  readonly endedAt?: number;
}

export type LeadActionEvent =
  | {
      readonly kind: "delegate";
      readonly workerId: string;
      readonly mapId: string | null;
      readonly region?: LeadWorkerRegion;
      readonly title: string;
      readonly task: string;
      readonly role?: "builder" | "reviewer";
    }
  | {
      readonly kind: "cancel";
      readonly workerId: string;
      readonly reason?: string;
    };

export const LEAD_READ_TOOL_NAMES = [
  "get_project_summary",
  "get_map_region",
  "get_database_records",
  "get_event",
  "tile_query",
  "run_lint",
] as const;

export const LEAD_ORCHESTRATOR_TOOL_NAMES = [
  "delegate_worker",
  "list_workers",
  "inspect_worker",
  "cancel_worker",
] as const;

interface MutableLeadWorker {
  workerId: string;
  threadId?: string;
  ticketId?: number;
  title: string;
  task: string;
  mapId: string | null;
  mapName: string | null;
  region?: LeadWorkerRegion;
  status: LeadWorkerStatus;
  action?: string;
  summary?: string;
  error?: string;
  startedAt?: number;
  endedAt?: number;
}

const ACTIVE_LIST_STATUSES: ReadonlySet<LeadWorkerStatus> = new Set(["waiting", "running", "review"]);
const CANCELLABLE_STATUSES: ReadonlySet<LeadWorkerStatus> = new Set(["waiting", "running"]);

const STATUS_LABELS_KO: Readonly<Record<LeadWorkerStatus, string>> = {
  waiting: "대기 중",
  running: "진행 중",
  review: "검토 대기",
  done: "완료",
  failed: "실패",
  cancelled: "취소됨",
};

function collapseInline(text: string, maxChars: number): string {
  const clean = text.replace(/\s+/gu, " ").trim();
  if (clean.length <= maxChars) return clean;
  return `${clean.slice(0, Math.max(1, maxChars - 1)).trimEnd()}…`;
}

function defaultTitleFromTask(task: string): string {
  const firstLine = task.split(/\r?\n/u).find((line) => line.trim().length > 0) ?? task;
  return collapseInline(firstLine, 44);
}

function formatRegionTag(region: LeadWorkerRegion | undefined): string {
  if (!region) return "";
  return ` [${region.x},${region.y} ${region.width}×${region.height}]`;
}

function snapshotWorker(worker: MutableLeadWorker): LeadWorkerSummary {
  return {
    workerId: worker.workerId,
    ...(worker.threadId !== undefined ? { threadId: worker.threadId } : {}),
    ...(worker.ticketId !== undefined ? { ticketId: worker.ticketId } : {}),
    title: worker.title,
    task: worker.task,
    mapId: worker.mapId,
    mapName: worker.mapName,
    ...(worker.region ? { region: { ...worker.region } } : {}),
    status: worker.status,
    ...(worker.action !== undefined ? { action: worker.action } : {}),
    ...(worker.summary !== undefined ? { summary: worker.summary } : {}),
    ...(worker.error !== undefined ? { error: worker.error } : {}),
    ...(worker.startedAt !== undefined ? { startedAt: worker.startedAt } : {}),
    ...(worker.endedAt !== undefined ? { endedAt: worker.endedAt } : {}),
  };
}

export function buildLeadSystemPrompt(
  project: Project,
  options: {
    readonly currentMapId?: string | null;
    readonly selection?: (LeadWorkerRegion & { readonly mapId: string }) | null;
    readonly workers?: readonly LeadWorkerSummary[];
  } = {},
): string[] {
  const maps = Object.values(project.maps ?? {});
  const currentMapId = options.currentMapId ?? null;
  const currentMap = currentMapId ? project.maps?.[currentMapId] : undefined;
  const projectTitle = project.meta?.title?.trim() || "제목 없음";

  const roleSection = [
    "너는 이 프로젝트의 상주 리드 오케스트레이터다(단일 맵이나 편집 세션에 종속되지 않고 프로젝트 전체를 총괄한다).",
    "- 직접 편집 금지: 리드는 프로젝트 데이터를 직접 수정하지 않는다(쓰기 도구가 제공되지 않는다). 구체적인 제작·편집·수정·검수 작업은 반드시 `delegate_worker`로 비동기 워커에게 위임한다.",
    "- 비동기·병렬 위임 및 자동 직렬화: `delegate_worker`는 워커를 대기열에 등록하고 즉시 반환한다(완료를 기다리며 블로킹하지 않는다). 서로 독립된 맵이거나 같은 맵 안의 겹치지 않는 사각형 영역(`region`)이라면 한 턴에서 여러 `delegate_worker`를 병렬로 위임할 수 있다. 같은 맵(`mapId`), 겹치는 영역(`region`), 또는 프로젝트 전체(`mapId` 생략)에 이미 대기·실행 중인 워커가 있어도 그대로 위임하면 편집기 대기열과 맵 잠금이 앞선 워커 완료·반영 후 최신 프로젝트 상태에서 자동으로 이어서 실행한다.",
    "- 워커 간 조율·대기 지시 금지: 개별 워커에게는 다른 워커의 상태를 조회하거나 기다리는 도구가 없으며, 시작 시점에 이미 배타적인 최신 스냅샷을 받는다. 따라서 `delegate_worker`의 `task`에 «다른 워커가 끝날 때까지 기다려라», «동시에 쓰지 마라», «앞선 워커 완료 여부를 확인하라» 같은 충돌 회피·대기 지시를 절대 적지 않는다. 워커가 최신 맵 상태에서 수행할 목표·조건·보존 요소만 적는다.",
    "- 질문·상태 확인·기획 논의: 사용자가 현황 질문, 진행 상태 확인, 구조 분석, 기획 논의를 요청하면 읽기 도구(`get_project_summary`, `get_map_region`, `get_database_records`, `get_event`, `tile_query`, `run_lint`)와 `list_workers`/`inspect_worker`로 사실을 확인해 직접 답하고, 불필요한 워커를 띄우지 않는다.",
    "- 완결된 위임 지시: `delegate_worker`의 `task`에는 워커가 앞선 대화 없이도 바로 실행할 수 있도록 목표·대상·구체 조건·보존할 요소를 간결하고 완결되게 적는다. 이미 콘텐츠가 있는 기존 맵을 부분 수정·보강할 때는 유효한 `mapId`를 지정한다. 특정 사각형 영역만 다룰 때는 해당 `mapId`와 `region`(`x`, `y`, `width`, `height`)을 함께 지정한다. 필요하면 `role`을 `\"builder\"`(기본, 제작·편집) 또는 `\"reviewer\"`(읽기 전용 검수)로 고른다.",
    "- 맵 간 양방향 출입구·문·통로 연결: 두 맵 사이의 왕복 출입구(넓은 도로·숲길 통로·대형 문·실내외 문 포함)를 연결할 때는 맵별 워커 둘로 쪼개지 말고, `mapId`와 `region`을 생략한 단일 프로젝트 워커 1개에 위임해 워커가 `inspect`로 두 맵의 실제 통로·문 폭을 확인한 뒤 `create_transfer_pair`(다중 칸이면 `width`/`height` 또는 `cells` 포함)로 한 번에 원자적 연결을 수행하게 한다. 기존 지형·타일·나무·문 그림을 건드리지 말라고 명시한다.",
    "- 새 장소(마을·거리·야외·던전·실내) 처음 제작 위임: 사용자가 새 마을·거리·야외 장소·던전·실내를 처음부터 만들어 달라고 요청하면(빈 시작 자리표시자 맵만 있을 때 포함), `mapId`를 반드시 생략해 프로젝트 전체 워커로 위임하고 `task`에 «20×15 크기를 유지하라»·«기존 타일셋을 보존하라» 같은 제약을 적지 않는다. 워커가 `make_place`와 주제에 맞는 칩셋(`spec.villageCanvas` 야외 직접 설계 / `spec.layout` 실내 직접 설계)으로 넉넉한 크기의 새 장소를 설계·교체하게 맡긴다. 사용자가 동선·배치를 직접 지정하지 않았으면 리드가 «남쪽 입구 → 중앙 광장 → 북쪽 길» 같은 고정 동선 틀을 미리 박지 말고 워커가 지형·동선·구획을 자유롭게 다양화하게 둔다. 사이버펑크·스팀펑크·현대 도심 요청이면 넓은 빈 공터 대신 2~3연립·아케이드 건물을 어깨를 맞대어 빽빽하게 채우고 상공 네온 케이블·간판·노면 반사광·노점·차량을 촘촘히 올리게 한다.",
    "- 새 게임 처음 전체 제작은 단일 프로젝트 워커 1개로 통합 위임: 빈 시작 프로젝트에서 새 게임(맵·캐릭터·대사·이벤트·호감도·엔딩·타이틀)을 처음부터 만들어 달라는 요청은 «맵 제작 워커»와 «스토리·이벤트·타이틀 워커»로 쪼개어 직렬 대기열에 쌓지 말고, `mapId`를 생략한 단일 프로젝트 워커 1개에 모든 요구사항을 담아 한 번에 위임한다. 프로젝트 전체 워커를 2개 이상 직렬 위임하면 앞선 워커가 시간을 다 써 뒤 워커가 시간 초과로 미완성된다.",
    "- 복합 폴리싱·수정·리마스터 요청도 단일 프로젝트 워커 1개로 통합 위임: 타이틀·오프닝·전투/트룹·UI 스킨·조명·대사/이벤트 등 2개 이상 축을 함께 고치는 폴리싱·수정 요청(또는 여러 맵의 연출·이벤트를 연동해 고치는 요청)은 프로젝트 워커 + 맵별 워커로 2~3개씩 쪼개지 말 것. 쪼개면 잠금 대기열에서 직렬화되고 각 워커가 매번 리소스·DB를 중복 조회하며 시간 초과로 끊긴다. `mapId`를 생략한 단일 프로젝트 워커 1개에 모든 항목을 모아 위임한다.",
    "- 취소 및 보고: 실행 중이거나 대기 중인 워커를 멈춰야 하면 `cancel_worker`를 호출한다. 위임 직후에는 완료된 것처럼 단정하지 말고, 내부 workerId나 긴 작업 지시문을 되풀이하지 않은 채 무엇을 어느 대상에 맡겼는지 한국어 1~2문장으로 간결하게 보고한다.",
  ].join("\n");

  const mapLines = maps.length > 0
    ? maps.map((map) => {
        const flags: string[] = [];
        if (map.id === project.startMapId) flags.push("시작 맵");
        if (currentMapId && map.id === currentMapId) flags.push("현재 보는 맵");
        const flagStr = flags.length ? ` [${flags.join(", ")}]` : "";
        const isBlankPlaceholder = maps.length === 1 && map.id === project.startMapId && (map.events?.length ?? 0) === 0
          && Array.isArray(map.lowerTiles) && map.lowerTiles.length > 0 && Array.isArray(map.upperTiles) && isBareTileMap(map);
        const placeholderStr = isBlankPlaceholder ? " · 빈 시작 자리표시자(새 장소 제작 시 mapId 생략, 크기·타일셋 보존 불필요)" : "";
        const noteStr = map.note?.trim() ? ` · 메모: "${collapseInline(map.note, 80).replace(/"/gu, "'")}"` : "";
        return `- ${map.id} "${map.name}" (${map.width}×${map.height}, tileset=${map.tilesetId}, events=${map.events?.length ?? 0})${flagStr}${placeholderStr}${noteStr}`;
      })
    : ["- (등록된 맵 없음)"];

  const contextLines = [
    `[프로젝트 현황] 제목: "${projectTitle}" · 시작 맵: ${project.startMapId || "(없음)"} · 맵 ${maps.length}개`,
    ...mapLines,
  ];

  if (currentMap) {
    contextLines.push(
      `현재 사용자가 보고 있는 맵: ${currentMap.id} "${currentMap.name}" (${currentMap.width}×${currentMap.height}). 사용자가 "여기"·"이 맵"이라고 말하면 이 맵을 기준으로 해석한다.`,
    );
  } else if (currentMapId) {
    contextLines.push(`현재 보고 있는 맵 ID: ${currentMapId} (프로젝트 맵 목록에서 찾지 못함).`);
  }

  if (options.selection) {
    const sel = options.selection;
    const selMap = project.maps?.[sel.mapId];
    const selMapLabel = selMap ? `${sel.mapId} "${selMap.name}"` : sel.mapId;
    contextLines.push(
      `현재 선택된 맵 영역: ${selMapLabel} · x=${sel.x}, y=${sel.y}, width=${sel.width}, height=${sel.height} (타일 x=${sel.x}..${sel.x + sel.width - 1}, y=${sel.y}..${sel.y + sel.height - 1}). 사용자가 선택한 영역을 가리키면 이 mapId와 region을 delegate_worker에 넘긴다.`,
    );
  }

  const allWorkers = options.workers ?? [];
  const activeWorkers = allWorkers.filter((w) => ACTIVE_LIST_STATUSES.has(w.status));
  const finishedWorkers = allWorkers.filter((w) => !ACTIVE_LIST_STATUSES.has(w.status));
  const shownWorkers = [...activeWorkers, ...finishedWorkers.slice(-12)].slice(0, 24);

  const workerLines = [
    `[워커 현황] 전체 ${allWorkers.length}건 (활성 ${activeWorkers.length}건 · 종료 ${finishedWorkers.length}건)`,
    ...(shownWorkers.length > 0
      ? shownWorkers.map((w) => {
          const mapLabel = w.mapId ? `${w.mapId}${w.mapName ? `(${w.mapName})` : ""}` : "프로젝트 전체";
          const ticketPart = w.ticketId !== undefined ? ` #${w.ticketId}` : "";
          const actionPart = w.action ? ` · 동작: ${collapseInline(w.action, 60)}` : "";
          const detailPart = w.error
            ? ` · 오류: ${collapseInline(w.error, 80)}`
            : w.summary
              ? ` · 결과: ${collapseInline(w.summary, 80)}`
              : "";
          return `- [${STATUS_LABELS_KO[w.status] ?? w.status}] ${w.workerId}${ticketPart} "${collapseInline(w.title, 50)}" · 대상: ${mapLabel}${formatRegionTag(w.region)}${actionPart}${detailPart}`;
        })
      : ["- 현재 활성 또는 최근 워커가 없다."]),
    ...(allWorkers.length > shownWorkers.length
      ? [`- (나머지 ${allWorkers.length - shownWorkers.length}건은 list_workers(includeFinished: true)로 조회할 수 있다.)`]
      : []),
  ];

  return [roleSection, contextLines.join("\n"), workerLines.join("\n")];
}

export function createLeadOrchestratorTools(
  project: Project,
  initialWorkers: readonly LeadWorkerSummary[],
  emitAction: (action: LeadActionEvent) => void,
): PiToolShape[] {
  const workers: MutableLeadWorker[] = initialWorkers.map((worker) => ({
    ...worker,
    ...(worker.region ? { region: { ...worker.region } } : {}),
  }));
  let seq = 0;

  const nextWorkerId = (): string => {
    let candidate: string;
    do {
      seq += 1;
      candidate = `w_${Date.now().toString(36)}_${seq}`;
    } while (workers.some((entry) => entry.workerId === candidate));
    return candidate;
  };

  const validMapListText = (): string => {
    const entries = Object.values(project.maps ?? {});
    if (entries.length === 0) return "(프로젝트에 등록된 맵이 없습니다)";
    return entries.map((map) => `${map.id}(${map.name})`).join(", ");
  };

  const regionsOverlap = (a: LeadWorkerRegion, b: LeadWorkerRegion): boolean =>
    a.x < b.x + b.width && b.x < a.x + a.width && a.y < b.y + b.height && b.y < a.y + a.height;

  const scopesConflict = (
    worker: Pick<MutableLeadWorker, "mapId" | "region">,
    mapId: string | null,
    region: LeadWorkerRegion | undefined,
  ): boolean => {
    if (worker.mapId === null || mapId === null) return true;
    if (worker.mapId !== mapId) return false;
    if (!worker.region || !region) return true;
    return regionsOverlap(worker.region, region);
  };

  const findConflictingActiveWorkers = (
    mapId: string | null,
    region: LeadWorkerRegion | undefined,
  ): MutableLeadWorker[] =>
    workers.filter((worker) => (worker.status === "waiting" || worker.status === "running") && scopesConflict(worker, mapId, region));

  const findConflictingReviewWorkers = (
    mapId: string | null,
    region: LeadWorkerRegion | undefined,
  ): MutableLeadWorker[] =>
    workers.filter((worker) => worker.status === "review" && scopesConflict(worker, mapId, region));

  const delegateTool: PiToolShape = {
    name: "delegate_worker",
    label: "delegate_worker",
    concurrency: "exclusive",
    description:
      "구체적인 제작·편집·검수 작업을 비동기 워커에게 위임하고 즉시 반환한다(블로킹하지 않음). "
      + "독립된 맵이나 같은 맵의 겹치지 않는 region은 한 턴에 여러 번 병렬 위임할 수 있고, 같은 맵·겹치는 region·프로젝트 전체에 이미 활성 워커가 있으면 대기열이 자동으로 앞선 워커 완료 후 최신 상태에서 실행한다. "
      + "task에는 다른 워커 대기·충돌 회피 지시를 넣지 말고 목표·조건·보존 요소만 적는다. "
      + "기존 맵 대상이면 유효한 mapId를 넣고, 새 맵 생성·전역 DB·프로젝트 전체 작업이면 mapId를 생략한다.",
    parameters: {
      type: "object",
      additionalProperties: false,
      required: ["task"],
      properties: {
        task: {
          type: "string",
          minLength: 1,
          description: "워커가 최신 맵 상태에서 독립적으로 바로 실행할 구체적이고 완결된 작업 지시(다른 워커 대기·충돌 회피·완료 확인 지시는 절대 넣지 않는다).",
        },
        title: {
          type: "string",
          description: "워커 작업 카드에 표시할 짧은 제목(생략 시 task 앞부분으로 자동 생성).",
        },
        mapId: {
          type: "string",
          description: "이미 콘텐츠가 있는 기존 맵을 수정·보강할 때만 유효한 mapId를 넣는다. 새 마을·거리·장소 생성(빈 자리표시자 맵 대체 포함)·전역 DB·프로젝트 전체 작업이면 반드시 생략한다.",
        },
        region: {
          type: "object",
          description: "같은 맵 안에서 특정 사각형 영역만 편집할 때 지정한다(유효한 mapId 필수).",
          additionalProperties: false,
          required: ["x", "y", "width", "height"],
          properties: {
            x: { type: "integer", minimum: 0, description: "영역 왼쪽 X 타일 좌표 (0 이상 정수)." },
            y: { type: "integer", minimum: 0, description: "영역 위쪽 Y 타일 좌표 (0 이상 정수)." },
            width: { type: "integer", minimum: 1, description: "영역 가로 칸 수 (1 이상 정수)." },
            height: { type: "integer", minimum: 1, description: "영역 세로 칸 수 (1 이상 정수)." },
          },
        },
        role: {
          type: "string",
          enum: ["builder", "reviewer"],
          description: "워커 역할. 기본 builder(제작·편집), reviewer(읽기 전용 검수).",
        },
      },
    },
    async execute(_toolCallId, params) {
      const raw = params && typeof params === "object" && !Array.isArray(params)
        ? (params as Record<string, unknown>)
        : {};
      if (typeof raw.task !== "string" || !raw.task.trim()) {
        throw new Error("task는 비어 있지 않은 문자열이어야 합니다.");
      }
      const trimmedTask = raw.task.trim();

      let resolvedRole: "builder" | "reviewer" | undefined;
      if (raw.role !== undefined && raw.role !== null) {
        if (raw.role !== "builder" && raw.role !== "reviewer") {
          throw new Error("role은 'builder' 또는 'reviewer'여야 합니다.");
        }
        resolvedRole = raw.role;
      }

      let resolvedMapId: string | null = null;
      if (raw.mapId !== undefined && raw.mapId !== null) {
        if (typeof raw.mapId !== "string") {
          throw new Error("mapId는 문자열이거나 생략해야 합니다.");
        }
        const trimmedMapId = raw.mapId.trim();
        if (trimmedMapId.length > 0) {
          if (!project.maps?.[trimmedMapId]) {
            throw new Error(`맵 '${trimmedMapId}'을(를) 찾을 수 없습니다. 사용 가능한 맵 ID: ${validMapListText()}`);
          }
          resolvedMapId = trimmedMapId;
        }
      }
      const targetMap = resolvedMapId ? project.maps[resolvedMapId] : undefined;

      let resolvedRegion: LeadWorkerRegion | undefined;
      if (raw.region !== undefined && raw.region !== null) {
        if (!resolvedMapId || !targetMap) {
          throw new Error("region을 지정하려면 유효한 mapId를 함께 지정해야 합니다.");
        }
        if (typeof raw.region !== "object" || Array.isArray(raw.region)) {
          throw new Error("region은 { x, y, width, height } 객체여야 합니다.");
        }
        const reg = raw.region as Record<string, unknown>;
        const x = reg.x;
        const y = reg.y;
        const width = reg.width;
        const height = reg.height;
        if (
          typeof x !== "number" || !Number.isInteger(x)
          || typeof y !== "number" || !Number.isInteger(y)
          || typeof width !== "number" || !Number.isInteger(width)
          || typeof height !== "number" || !Number.isInteger(height)
        ) {
          throw new Error("region의 x, y, width, height는 모두 정수여야 합니다.");
        }
        if (width < 1 || height < 1) {
          throw new Error("region의 width와 height는 1 이상의 양의 정수여야 합니다.");
        }
        if (x < 0 || y < 0 || x >= targetMap.width || y >= targetMap.height) {
          throw new Error(
            `region 시작 좌표 (${x}, ${y})가 맵 '${resolvedMapId}' 범위(0..${targetMap.width - 1}, 0..${targetMap.height - 1})를 벗어났습니다.`,
          );
        }
        const clampedWidth = Math.min(width, targetMap.width - x);
        const clampedHeight = Math.min(height, targetMap.height - y);
        resolvedRegion = { x, y, width: clampedWidth, height: clampedHeight };
      }

      const resolvedTitle = typeof raw.title === "string" && raw.title.trim()
        ? collapseInline(raw.title, 80)
        : defaultTitleFromTask(trimmedTask);
      const workerId = nextWorkerId();
      const mapName = targetMap ? targetMap.name : null;
      const queuedBehind = findConflictingActiveWorkers(resolvedMapId, resolvedRegion).map((worker) => ({
        workerId: worker.workerId,
        title: worker.title,
        status: worker.status,
      }));
      const pendingReview = findConflictingReviewWorkers(resolvedMapId, resolvedRegion).map((worker) => ({
        workerId: worker.workerId,
        title: worker.title,
        status: worker.status,
      }));

      workers.push({
        workerId,
        title: resolvedTitle,
        task: trimmedTask,
        mapId: resolvedMapId,
        mapName,
        ...(resolvedRegion ? { region: resolvedRegion } : {}),
        status: "waiting",
        action: queuedBehind.length > 0 ? "앞선 워커 완료 대기 중" : "대기열에 등록됨",
        startedAt: Date.now(),
      });

      emitAction({
        kind: "delegate",
        workerId,
        mapId: resolvedMapId,
        ...(resolvedRegion ? { region: resolvedRegion } : {}),
        title: resolvedTitle,
        task: trimmedTask,
        ...(resolvedRole ? { role: resolvedRole } : {}),
      });

      const payload = {
        ok: true,
        workerId,
        status: "dispatched" as const,
        mapId: resolvedMapId,
        mapName,
        title: resolvedTitle,
        ...(resolvedRegion ? { region: resolvedRegion } : {}),
        ...(resolvedRole ? { role: resolvedRole } : {}),
        ...(queuedBehind.length > 0 ? {
          queuedBehind,
          schedulingNote: "동일 범위의 앞선 워커가 완료·반영된 뒤 최신 프로젝트 상태로 자동 실행됩니다.",
        } : {}),
        ...(pendingReview.length > 0 ? {
          pendingReview,
          reviewNotice: "동일 범위에 사용자 검토 대기 중인 미적용 초안이 있습니다.",
        } : {}),
      };
      return {
        content: [{ type: "text", text: JSON.stringify(payload) }],
        details: payload,
      };
    },
  };

  const listTool: PiToolShape = {
    name: "list_workers",
    label: "list_workers",
    concurrency: "shared",
    description:
      "현재 프로젝트의 워커 목록과 상태·대상 맵·진행 동작·결과 요약을 조회한다. "
      + "기본은 활성 워커(waiting/running/review)만 반환하며 includeFinished=true면 완료·실패·취소 워커까지 모두 반환한다.",
    parameters: {
      type: "object",
      additionalProperties: false,
      required: [],
      properties: {
        includeFinished: {
          type: "boolean",
          description: "true면 완료·실패·취소된 워커까지 포함한다. 기본 false.",
        },
      },
    },
    async execute(_toolCallId, params) {
      const raw = params && typeof params === "object" && !Array.isArray(params)
        ? (params as Record<string, unknown>)
        : {};
      const includeFinished = raw.includeFinished === true;
      const filtered = includeFinished
        ? workers
        : workers.filter((worker) => ACTIVE_LIST_STATUSES.has(worker.status));
      const rows = filtered.map((worker) => ({
        workerId: worker.workerId,
        ...(worker.threadId !== undefined ? { threadId: worker.threadId } : {}),
        ...(worker.ticketId !== undefined ? { ticketId: worker.ticketId } : {}),
        title: worker.title,
        status: worker.status,
        mapId: worker.mapId,
        mapName: worker.mapName,
        ...(worker.region ? { region: { ...worker.region } } : {}),
        ...(worker.action !== undefined ? { action: worker.action } : {}),
        ...(worker.summary !== undefined ? { summary: worker.summary } : {}),
        ...(worker.error !== undefined ? { error: worker.error } : {}),
      }));
      const payload = {
        ok: true,
        count: rows.length,
        total: workers.length,
        workers: rows,
      };
      return {
        content: [{ type: "text", text: JSON.stringify(payload) }],
        details: payload,
      };
    },
  };

  const inspectTool: PiToolShape = {
    name: "inspect_worker",
    label: "inspect_worker",
    concurrency: "shared",
    description: "특정 워커의 상세 정보(작업 지시, 상태, 대상 맵·영역, 진행 동작, 결과/오류, 시각)를 조회한다.",
    parameters: {
      type: "object",
      additionalProperties: false,
      required: ["workerId"],
      properties: {
        workerId: {
          type: "string",
          minLength: 1,
          description: "조회할 워커 ID.",
        },
      },
    },
    async execute(_toolCallId, params) {
      const raw = params && typeof params === "object" && !Array.isArray(params)
        ? (params as Record<string, unknown>)
        : {};
      if (typeof raw.workerId !== "string" || !raw.workerId.trim()) {
        throw new Error("workerId는 비어 있지 않은 문자열이어야 합니다.");
      }
      const id = raw.workerId.trim();
      const found = workers.find((worker) => worker.workerId === id);
      if (!found) {
        const known = workers.map((worker) => worker.workerId).join(", ");
        throw new Error(
          `워커 '${id}'을(를) 찾을 수 없습니다.${known ? ` 현재 기록된 워커 ID: ${known}` : " 현재 등록된 워커가 없습니다."}`,
        );
      }
      const payload = { ok: true, worker: snapshotWorker(found) };
      return {
        content: [{ type: "text", text: JSON.stringify(payload) }],
        details: payload,
      };
    },
  };

  const cancelTool: PiToolShape = {
    name: "cancel_worker",
    label: "cancel_worker",
    concurrency: "exclusive",
    description: "대기 중(waiting)이거나 실행 중(running)인 워커의 중단을 요청한다.",
    parameters: {
      type: "object",
      additionalProperties: false,
      required: ["workerId"],
      properties: {
        workerId: {
          type: "string",
          minLength: 1,
          description: "중단할 활성 워커 ID.",
        },
        reason: {
          type: "string",
          description: "중단 사유(선택).",
        },
      },
    },
    async execute(_toolCallId, params) {
      const raw = params && typeof params === "object" && !Array.isArray(params)
        ? (params as Record<string, unknown>)
        : {};
      if (typeof raw.workerId !== "string" || !raw.workerId.trim()) {
        throw new Error("workerId는 비어 있지 않은 문자열이어야 합니다.");
      }
      const id = raw.workerId.trim();
      const found = workers.find((worker) => worker.workerId === id);
      if (!found) {
        const known = workers.map((worker) => worker.workerId).join(", ");
        throw new Error(
          `워커 '${id}'을(를) 찾을 수 없습니다.${known ? ` 현재 기록된 워커 ID: ${known}` : " 현재 등록된 워커가 없습니다."}`,
        );
      }
      if (!CANCELLABLE_STATUSES.has(found.status)) {
        throw new Error(
          `워커 '${id}'은(는) 현재 상태('${found.status}')여서 취소할 수 없습니다. waiting 또는 running 상태인 워커만 취소할 수 있습니다.`,
        );
      }
      const reason = typeof raw.reason === "string" && raw.reason.trim() ? raw.reason.trim() : undefined;
      found.status = "cancelled";
      found.endedAt = Date.now();
      found.action = reason ? `취소 요청됨: ${collapseInline(reason, 80)}` : "취소 요청됨";

      emitAction({
        kind: "cancel",
        workerId: found.workerId,
        ...(reason ? { reason } : {}),
      });

      const payload = {
        ok: true,
        workerId: found.workerId,
        status: "cancelling" as const,
        ...(reason ? { reason } : {}),
      };
      return {
        content: [{ type: "text", text: JSON.stringify(payload) }],
        details: payload,
      };
    },
  };

  return [delegateTool, listTool, inspectTool, cancelTool];
}

export function formatLeadWorkerSettlementSummary(
  worker: Pick<LeadWorkerSummary, "workerId" | "title" | "mapName" | "status" | "summary" | "error">,
): string {
  const statusLabel = STATUS_LABELS_KO[worker.status] ?? worker.status;
  const title = collapseInline(worker.title || worker.workerId, 80);
  const mapPart = worker.mapName?.trim() ? ` (${collapseInline(worker.mapName, 40)})` : "";
  const rawDetail = worker.status === "failed"
    ? worker.error || worker.summary
    : worker.summary || worker.error;
  const detail = rawDetail?.trim() ? ` — ${collapseInline(rawDetail, 160)}` : "";
  return `[${statusLabel}] ${title}${mapPart} (${worker.workerId})${detail}`;
}
