import type { ActivityVisual } from "../activityVisual";
import type { PiApplyMode } from "./applyMode";
import type { RoleModel, SpecialistModels } from "../modelRoles";
import type { PlanCode } from "../planGrid";
import type { SpatialToolProof } from "@/editor/tools/spatialToolState";
import type { ConstructionLog } from "@/editor/tools/constructionLog";
// Pi 에이전트 경로의 공용 규약. 브라우저(클라이언트)·동반 서비스(Node)·Bun 워커(런타임)가 같은
// 요청/이벤트 모양을 쓴다. 전송은 NDJSON 한 줄 = 이벤트 하나.
//
// 왜 별도 규약인가: 기존 세션은 OpenAI chat.completions 모양을 브라우저 루프가 소비했다.
// Pi 경로는 루프가 Bun 쪽에 있어 브라우저는 진행 이벤트만 받고, 마지막 `done` 에 결과
// 프로젝트가 실린다. 적용은 브라우저의 커밋 게이트가 그대로 맡는다.

import type { GameMap, Project, Rect } from "@/project/types";
import type { PiMapDelta } from "./mapDelta";
import type { PiTeamSpec } from "./teamSpec";
import type { LeadActionEvent, LeadWorkerRegion, LeadWorkerSummary } from "./leadOrchestrator";
import { jsonEqual } from "../../util/structuralJson";

// "minimal" 은 antigravity 가 "off" 를 거부할 때 낮추는 자리다(`normalizePiThinkingLevel`). 실측(2026-09-26):
// off 로 보내면 스트림 error 이벤트 `Supported efforts: minimal, low, medium, high` 로 실행이 시작부터 죽는다.
export type PiAgentThinkingLevel = "off" | "minimal" | "low" | "medium" | "high" | "xhigh" | "max";

export type PiAgentMode = "single" | "team";

export interface PiAgentRequest {
  /**
   * 이 실행이 오프닝 제작 책임자인가. 비우면 task 낱말로 판정한다(requestsOpeningProduction).
   * 팀의 단계 실행은 task 끝에 사용자 원문 전체를 붙이므로 낱말 판정이 모든 단계를 오프닝 담당으로 만든다 — 팀이 명시한다.
   */
  readonly openingProduction?: boolean;
  readonly applyMode?: PiApplyMode;
  /** 기본 single. team 이면 팀장 에이전트가 맵별 시공·검수 에이전트를 띄운다. */
  readonly mode?: PiAgentMode;
  readonly roleModels?: SpecialistModels;
  /** The user's image slot, inherited by every specialist; credentials stay on the companion. */
  readonly imageProvider?: string;
  readonly imageModel?: string;
  /**
   * 도트를 찍는 텍스트 모델(설정의 «도트 저작 모델»). 클라이언트가 **해석한 값**을 싣는다 — 저장값이 없는 옛 설정은 계획·최종 판단 모델이다
   * (설정을 새로 만들지 않는다). 워커의 낱장 도트 찍기(src/ai/dotTextArt.ts)가 쓴다. 비면 roleModels.deep → 실행 모델.
   */
  readonly pixelModel?: RoleModel;
  /**
   * 잔일·검토자 모델(src/ai/assistantRoles.ts). 클라이언트가 해석한 값을 싣는다. 검토자 "off" = v2 검토자를 끈다.
   * 비면 옛 동작: 검토자는 주 모델로(다른 문맥) 돈다.
   */
  readonly assistantRoles?: { readonly smol?: RoleModel | "off"; readonly advisor?: RoleModel | "off" };
  /**
   * 한 사용자 요청의 워커 실행들을 같은 CLI 대화로 이을 열쇠(요청마다 새 값). 있으면 워커가 실행 끝에
   * 자기 대화를 기억해 두고, 다음 실행이 지시문·도구·모델이 같으면 `--resume` 으로 있다(piEngineSessions.ts).
   * 없으면 예전처럼 실행마다 새 대화다. 대화를 잇지 않는 편이 나은 호출자(병렬 레인)는 비운다.
   */
  readonly sessionKey?: string;
  /** 앱 재시작 뒤 이어 하기 열쇠(runResume.ts). v2 가 적용 호출 키를 프로젝트에 싣고, from 이 있으면 그 실행의 적용 호출을 건너뛴다. */
  readonly resume?: import("./runResume").PiRunResumeRequest;
  /**
   * 조수 v2 팀장(src/ai/v2/turn/split.ts). 편집기 엔진 선택의 팀장(localCliEngine.assistantEngineLead) 또는 요청이 직접 실어 온 팀장.
   * 워커는 OPRN_V2_SPLIT 이 없을 때만 이 값을 쓴다. 로컬 CLI·사용자 지정 엔드포인트·레지스트리 계정 팀장을 받고, 워커와 다른 계정이어도 된다
   * (계정 키는 동반 서비스 runAgent 가 푼다. 키가 없으면 워커 혼자 한다).
   */
  readonly lead?: RoleModel;
  readonly provider: string;
  /** Stable persistence identity for companion-wide map ownership. Omission is conservative. */
  readonly projectKey?: string;
  /**
   * 이 기기의 다른 게임들이 이미 쓴 타일셋 겉모습(gameLooks.ts) — 새 게임의 겉모습을 고를 때 덜 쓴 선택지를 먼저 고른다(project/tilesetLook.ts).
   * 없으면 게임 열쇠 해시만으로 고른다. 모델은 이 값을 보지 않는다.
   */
  readonly lookTaken?: readonly import("@/project/types").TilesetLook[];
  /** 비우면 제공자 기본 모델. */
  readonly model?: string;
  readonly task: string;
  /** 사용자가 첫 화면에서 붙인 참고 그림(data URL, 최대 2장). 워커가 첫 사용자 차례에만 싣는다(userImages.ts). */
  readonly userImages?: readonly string[];
  /** 에이전트가 소유하는 맵. 비우면 프로젝트 전체가 작업 범위다. */
  readonly mapIds: readonly string[];
  /**
   * 사용자가 드래그해 지정한 단일 맵 영역. 겹치지 않는 드래그 영역끼리는 같은 맵에서도 동시에 실행할 수 있다(mapRunLocks).
   */
  readonly region?: { readonly mapId: string; readonly x: number; readonly y: number; readonly width: number; readonly height: number };
  /**
   * `mapIds` 가 **계약**인가(사용자가 `/pi 맵id …` 로 직접 적었다), 아니면 단순 기본 대상인가.
   * 기본 true — 옛 호출자(CLI·테스트)의 뜻은 「이 맵들만」이었다. 평문 채팅 턴만 false 로 보낸다.
   * 계약일 때만 시스템 프롬프트가 「범위 밖은 건드리지 마라」를 말하고 병합이 실제로 버린다.
   */
  readonly scopeStrict?: boolean;
  /**
   * 이 실행의 결과가 호출자 쪽 맵 묶음 병합(`mergeMapBundles`)을 거치는가 — 호출 시점 범위 가드 전용 신호.
   * `scopeStrict` 는 프롬프트(DB·시스템 편집 허용)에도 쓰여 바꾸지 않는다. 평문 턴이라도 에이전트가 둘 이상이면
   * 브라우저가 병합하므로, 가드 없이 두면 범위 밖 맵 변경이 도구에선 성공하고 병합에서 버려진다.
   */
  readonly mapBundleMerge?: boolean;
  /**
   * `mapIds` 묶음에서 빼는 맵 — 팀 실행에서 다른 팀원이 따로 맡는 세계 노드(mapBundle.ts `worldNodeMapIds`).
   * 자물쇠·호출 시점 범위 가드·병합이 같은 목록을 쓴다. 비우면 부분 트리 전부(예전 그대로).
   */
  readonly independentMapIds?: readonly string[];
  /**
   * 사용자가 지금 보고 있는 맵. 팀장이 「여기」「이 맵」을 해석하는 기준이자, 다른 맵을 지목하지 않은 지시의 기본 대상이다.
   * 후보(mapIds)를 제한하지 않는다 — 실측(2026-09-15) 팀 모드가 이걸 버려 팀장이 43맵 중 엉뚱한 마을에 배정했다.
   */
  readonly currentMapId?: string;
  /**
   * 사용자가 이 대화에서 승인한 칩셋 계열(`src/project/tilesetFamily.ts`). 도구 ctx 에 그대로 실려
   * 실행기 계열 검사(`tileset-family-change`)가 이 계열로의 변경을 통과시킨다. 비우면 승인 없음.
   */
  readonly approvedTilesetFamilies?: readonly string[];
  /** 이번 턴 그림 도안을 읽은 칸 도면(ai/planGrid.ts). 워커의 build_from_plan 이 읽는다 — 도구는 워커 프로세스에서 돌아 편집기 쪽 기억을 못 본다. */
  readonly planGrid?: PlanCode;
  /**
   * 편집기가 가진 되돌리기 기록(가까운 것이 먼저). 워커는 별도 프로세스라 편집기의 히스토리 스택을 못 본다 —
   * `list_edit_history` 가 이 목록을 답하고, `revert_last_edit` 는 초안을 건드리지 않고 되돌림을 요청만 한다(편집기가 끝에 실행).
   */
  readonly editHistory?: readonly {
    readonly label: string;
    readonly mapId: string | null;
    readonly steps: number;
    /** 이 편집이 바꾼 것(맵별 타일 칸 좌표·이벤트 id). 가까운 몇 건만 채운다. */
    readonly changes?: readonly {
      readonly mapId: string;
      readonly tileCells: readonly { readonly x: number; readonly y: number; readonly layer: "lower" | "upper" }[];
      readonly tileCellCount: number;
      readonly eventsAdded: readonly string[];
      readonly eventsRemoved: readonly string[];
      readonly eventsChanged: readonly string[];
    }[];
  }[];
  /**
   * 이 요청이 몬스터 수집(포켓몬식) 요청인가 — 몬스터 자산 역방향 잠금(genreLockMonsterAssets.ts)이 이 턴만 푼다. 비우면 워커가 task(사용자 글)로 판정한다(isMonsterRequestTurn).
   * 팀 하위 실행은 요청을 펼쳐 받으므로 워커가 입구에서 한 번 채운다 — 팀원 task 에 몬스터 낱말이 없어도 같은 턴 판정을 따른다.
   */
  readonly monsterTurn?: boolean;
  readonly project: Project;
  /**
   * 조수 v2(src/ai/v2) — 판단은 모델, 짓기는 결정론 빌더, 검수는 독립 비평가. 설정 스위치(기본 꺼짐)가 켰을 때만 실린다.
   * 워커는 이 값이 "v2" 이면 runAssistantV2 로 보낸다. 비우면 v1 그대로.
   */
  readonly assistantVersion?: "v2";
  /**
   * 편집기가 쓰는 스토어 주소와 「먼저 묻기」 설정(autoInstall 기본 true)(src/assetStore/storeAccess.ts). 워커는 이 주소로 읽기 전용 스토어 클라이언트를 만들어
   * store_find_music·store_install 이 워커 안에서도 상품을 찾고 받게 한다. 데스크톱 다리가 없는 편집기(브라우저)는 싣지 않는다.
   */
  readonly store?: { readonly url: string; readonly autoInstall: boolean };
  /** 기본 시스템 프롬프트를 대체한다(테스트·CLI 용). */
  readonly systemPrompt?: readonly string[];
  readonly maxTurns?: number;
  /**
   * 완성 뒤 대사 윤문 고리(src/ai/piAgent/dialoguePolishHook.ts). false 면 끈다(AI 설정 「고급…」 → 「자주 바꾸는 것」 → 「완성 뒤 대사 윤문」). 비우면 켬.
   */
  readonly dialoguePolish?: boolean;
  /** 다듬기 모드(src/ai/piAgent/featureReview.ts) — 이미 지은 맵을 1배 검토→고치기로 N바퀴·M분까지 다듬는다. */
  readonly polish?: { readonly maxRounds: number; readonly budgetMs: number; readonly request: string; readonly mapIds?: readonly string[];
    readonly lastBuilds?: Readonly<Record<string, { readonly tool: string; readonly args: unknown }>> };
  readonly thinkingLevel?: PiAgentThinkingLevel;
  /** 노출할 툴 도메인. 비우면 살아 있는 레지스트리 전부. */
  readonly toolDomains?: readonly string[];
  /** Initial schema candidates only; discovery may expand them. Not a permission boundary. */
  readonly initialToolNames?: readonly string[];
  /** Host-selected narrow edit. The worker derives its tool allowlist and argument guard from this scope. */
  readonly smallTask?: {
    readonly target: import("@/editor/smallTask/target").SmallTaskTarget;
    readonly maxToolCalls: number;
    readonly selection?: { readonly rect: Readonly<Rect> };
    readonly draftSource?: import("@/ai/smallTaskReferences").SmallTaskDraftSource;
  };
  /** 팀 모드의 팀원 명세. 비우면 기본 팀. */
  readonly team?: PiTeamSpec;
  /** 읽기 전용 실행: 쓰기 툴을 주지 않고 조회·보고만 한다(자율성 「읽기 전용」·계획 턴). */
  readonly readOnly?: boolean;
  /** 세션 비종속 리드 오케스트레이터 실행 여부. true 면 읽기·위임 툴만 제공하고 맵 잠금을 잡지 않는다. */
  readonly leadOrchestrator?: boolean;
  /** 리드 오케스트레이터 턴 시작 시점의 활성·최근 워커 목록 스냅샷. */
  readonly leadWorkers?: readonly LeadWorkerSummary[];
  /** 리드 오케스트레이터가 참조할 현재 편집기 선택 영역(맵 ID + 사각형). */
  readonly leadSelection?: LeadWorkerRegion & { readonly mapId: string };
  /** 한 실행의 시간 상한(ms). 비우면 런타임 기본 PI_AGENT_DEFAULT_TIMEOUT_MS(3000초). 팀에서는 팀 전체 벽시계 상한이다 — 하위 에이전트는 팀 시작 뒤 남은 시간만 받는다(장기 목표 제외). */
  readonly timeoutMs?: number;
}
export interface PiAgentStats {
  readonly ms: number;
  readonly turns: number;
  readonly toolCalls: number;
  readonly toolErrors: number;
  readonly usage?: PiAgentUsage;
  /** 어느 엔진이 돌았나 — 로컬 CLI 엔진이면 `local-cli:claude` 등. 없으면 Pi(oh-my-pi) 엔진. */
  readonly engine?: string;
  /** 로컬 CLI 의 청구 방식. subscription 이면 비용은 청구가 아니라 구독 한도 사용이다(D8). */
  readonly billing?: "subscription" | "api" | "unknown";
  /** CLI 가 스스로 보고한 비용(claude 만). 구독이면 한도 사용을 달러로 환산한 값이다. */
  readonly costUsd?: number;
  /** 로컬 CLI 엔진: 지시문 글자 수·마지막 도구 목록(개수·스키마 글자 수)·목록 바뀜 알림 횟수 — 토큰 절감 측정용. */
  readonly exposure?: { readonly systemChars: number; readonly toolsListed: number; readonly listChars: number; readonly listChanged: number;
    readonly systemSections?: readonly { readonly head: string; readonly chars: number }[];
    readonly listTop?: readonly { readonly name: string; readonly chars: number }[];
    readonly requests?: readonly { readonly startMs: number; readonly waitMs: number; readonly out: number; readonly cacheRead: number; readonly cacheWrite: number; readonly input: number; readonly tools: readonly string[] }[];
    readonly results?: Readonly<Record<string, { readonly calls: number; readonly textChars: number; readonly images: number; readonly imageBytes: number }>> };
  /** 조수 루프 밖 보조 호출(1배 판정자·독립 비평가·컷신 판정) 사용량. 실행 합계 = usage + review. */
  readonly review?: { readonly calls: number; readonly ms: number; readonly input: number; readonly output: number; readonly cacheRead: number; readonly cacheWrite: number; readonly costUsd: number; readonly totalTokens: number };
  /**
   * 엔진 대화 재사용 결과(sessionResume.ts). measured 는 이 실행이 앞 실행의 대화를 실제로 이었는지,
   * skippedReason 은 못 이은 이유다 — 선택이 아니라 사실을 보고해 조용한 폐기가 없게 한다.
   */
  readonly session?: { readonly reused: boolean; readonly conversationId?: string; readonly skippedReason?: string };
}

/**
 * 실행 하나의 토큰 합계(모든 모델 호출). 예전엔 마지막 호출의 값으로 덮어써서 원장이 사실상 비었다 —
 * 캐시 적중·도구 스키마 비용을 아무도 볼 수 없었다.
 */
export interface PiAgentUsage {
  readonly input: number;
  readonly output: number;
  readonly cacheRead: number;
  readonly cacheWrite: number;
  readonly totalTokens: number;
  /** 합친 모델 호출 수. */
  readonly calls: number;
}

/** 두 합계를 더한다. 제공자가 준 한 호출분(`{input, output, …}`)도 받는다 — 모르는 모양은 0으로 센다. */
export function addPiAgentUsage(total: PiAgentUsage | undefined, next: unknown): PiAgentUsage | undefined {
  if (!next || typeof next !== "object") return total;
  const raw = next as Record<string, unknown>;
  const n = (key: string) => (typeof raw[key] === "number" && Number.isFinite(raw[key]) ? raw[key] as number : 0);
  const calls = typeof raw.calls === "number" ? raw.calls : 1;
  const base = total ?? { input: 0, output: 0, cacheRead: 0, cacheWrite: 0, totalTokens: 0, calls: 0 };
  return {
    input: base.input + n("input"),
    output: base.output + n("output"),
    cacheRead: base.cacheRead + n("cacheRead"),
    cacheWrite: base.cacheWrite + n("cacheWrite"),
    totalTokens: base.totalTokens + (n("totalTokens") || n("input") + n("output") + n("cacheRead") + n("cacheWrite")),
    calls: base.calls + calls,
  };
}

export type PiTeamRoleId = "orchestrator" | "builder" | "reviewer";

/**
 * 한 에이전트 실행의 기본 시간 상한. 팀장·시공·검수가 각자 이 상한을 따로 가진다(요청의 timeoutMs 가 있으면 그 값).
 * 처음 10분이었다 — 실측이 19~213초일 때 잡은 값이다. 기존 마을 맵을 손보는 팀 실행은 시공 팀원이 도구 거부를
 * 우회하느라 한 맵에 100초 넘게 쓰고, 검수 → 수정 → 재검수까지 가면 10분이 팀장을 먼저 끊었다(2026-09-15).
 * 유휴 끊김은 heartbeat 가 따로 막으므로 이 값은 «정말 끝나지 않는 실행» 만 잡으면 된다.
 */
export const PI_AGENT_DEFAULT_TIMEOUT_MS = 3_000 * 1_000;

/**
 * 워커가 heartbeat 줄을 쓰는 간격. 진행 이벤트는 턴·툴 경계에만 나오므로 모델이 생각하는 동안 와이어가
 * 비는데, 그 침묵을 유휴 타임아웃 층(Bun.serve idleTimeout 10초 — 지금은 꺼 둠, undici bodyTimeout 300초,
 * 앞으로 끼어들 프록시)이 끊었다(실측 2026-09-14: 팀 모드 「마을 만들어줘」 가 매번 `terminated`).
 */
export const PI_AGENT_HEARTBEAT_MS = 5_000;
/** 브라우저 워치독: 이 시간 동안 줄이 하나도 안 오면 워커가 죽은 것으로 보고 끊는다. heartbeat 의 6배. */
export const PI_AGENT_STALE_MS = 30_000;
/**
 * 델타 중계 간격. 토큰마다 줄을 쓰면 NDJSON 이 수천 줄이 된다. 보드가 이미 1초마다 행을 통째 다시 그리므로
 * (`aiTeamBoard` 티커) 그보다 잔 간격은 보이지 않는 렌더만 늘린다. 와이어가 살아 있는 것은 heartbeat 가 맡는다.
 */
export const PI_AGENT_DELTA_FLUSH_MS = 1_000;

/**
 * 체크포인트 거절 사유 머리 — 맵 소실 확인에서 사용자가 그 변경을 거절했다. 워커는 이 머리를 보면 실행을 멈추지 않고
 * 그 변경만 되돌린 뒤 모델에게 알린다. 다른 거절(권위·기준선·단계 중단)은 그대로 실행을 멈춘다.
 */
export const PI_MAP_LOSS_DECLINED_PREFIX = "[맵 소실 거절]";

export interface PiTeamAgentStats extends PiAgentStats {}

/**
 * 줄에서 빼고 받는 쪽이 자기 사본을 다시 붙이는 무거운 키. `assets` 는 2026-09-27 에 더했다 — 업로드 그림 dataURL 이
 * 새 프로젝트 기본 자료에서 66MB 까지 커졌고, 작업 중에는 거의 바뀌지 않는다.
 */
export type PiCheckpointHeavyKey = "tilesets" | "database" | "assets";

export interface PiProjectCheckpoint {
  readonly project: Project;
  readonly label: string;
  readonly toolName: string;
  readonly spatialProof?: SpatialToolProof | null;
  /** 이 키는 project 에서 뺐다. 받는 쪽이 직전 프로젝트의 같은 객체를 다시 붙인다. */
  readonly unchangedKeys?: readonly PiCheckpointHeavyKey[];
  /**
   * tilesets 가 바뀐 줄에서, 그중 내용이 그대로인 타일셋 id. project.tilesets 에서 뺐고 받는 쪽이 자기 사본에서 다시 붙인다.
   * 마을 한 번 짓기가 forest_harmony 하나만 고쳐도 39개 타일셋(25MB)이 통째로 실렸다(2026-09-28 실측) — 그 줄이 팀 중계를
   * 지나며 101MB 체크포인트가 되어 브라우저 워치독(30초)이 연결을 끊었다.
   */
  readonly unchangedTilesetIds?: readonly string[];
  /**
   * 이 체크포인트를 낳은 도구가 실제로 밟은 시공 단계(constructionLog). 저장하지 않는다 — 편집기가 맵 위에서
   * 그 순서대로 다시 틀 때만 쓴다(마을 짓기처럼 도구 한 번이 맵 전체를 짓는 경우).
   */
  readonly constructionLogs?: readonly ConstructionLog[];
}
export type PiAgentEvent = PiAgentEventPayload & { readonly at?: number };
type PiAgentEventPayload =
  | { readonly type: "prompt_inspection"; readonly snapshot: import("../authoring/promptInspection").PromptInspection }
  | { readonly type: "execution_status"; readonly name: string; readonly summary: string; readonly ok?: boolean; readonly data?: unknown }
  | ({ readonly type: "checkpoint"; readonly checkpointId: string } & PiProjectCheckpoint)
  // baseIsLatest: 빠진 키·타일셋을 요청 처음 프로젝트가 아니라 «마지막으로 적용한 체크포인트» 와 비교해 분다 — 받는 쪽은 그 적용본에서 되붙인다.
  | { readonly type: "render_request"; readonly renderId: string; readonly project: Project; readonly unchangedKeys?: readonly PiCheckpointHeavyKey[]; readonly unchangedTilesetIds?: readonly string[]; readonly baseIsLatest?: boolean; readonly toolName: string; readonly data: unknown }
  | { readonly type: "start"; readonly provider: string; readonly model: string; readonly toolCount: number }
  // ── 팀 이벤트. 하위 에이전트의 진행은 agent_event 로 감싸서 흘린다(보드가 행 단위로 그린다). ──
  | { readonly type: "team_start"; readonly task: string; readonly roles: readonly { id: PiTeamRoleId; label: string }[] }
  | { readonly type: "agent_spawn"; readonly agentId: string; readonly role: PiTeamRoleId; readonly mapId: string | null; readonly mapName: string | null; readonly task: string; readonly memberId?: string; readonly label?: string; /** 검수 지적을 고치러 간 배정이면 그 검수 에이전트 id. 보드가 두 행을 잇는다. */ readonly fixOf?: string }
  | { readonly type: "agent_event"; readonly agentId: string; readonly event: PiAgentEvent }
  | { readonly type: "agent_done"; readonly agentId: string; readonly ok: boolean; readonly summary: string; readonly stats: PiAgentStats; readonly changedKeys: readonly string[]; readonly spills: readonly string[]; readonly conflicts: readonly string[] }
  | { readonly type: "review"; readonly agentId: string; readonly mapId: string | null; readonly ok: boolean; readonly findings: readonly string[]; readonly artChecks?: unknown }
  | { readonly type: "team_report"; readonly text: string }
  | { readonly type: "turn"; readonly index: number }
  /** 연결이 살아 있음. 내용은 없다 — 유휴 타임아웃을 지나가게 하고 브라우저 워치독의 시계가 된다. 보드는 무시한다. */
  | { readonly type: "heartbeat"; readonly at: number }
  /** 모델 스트림 조각. 생각(thinking)·본문(text)을 PI_AGENT_DELTA_FLUSH_MS 간격으로 합친 것 — 보드의 「생각 중」 재료. */
  | { readonly type: "delta"; readonly kind: "thinking" | "text"; readonly text: string }
  | { readonly type: "assistant"; readonly text: string }
  | { readonly type: "tool_start"; readonly id: string; readonly name: string; readonly args: unknown }
  | { readonly type: "tool_end"; readonly id: string; readonly name: string; readonly ok: boolean; readonly summary: string; readonly result?: unknown; readonly durationMs?: number; readonly visuals?: readonly ActivityVisual[]
    /** 모델이 받은 도구 결과 글 그대로(최대 4000자) — 기록·측정용. summary 는 화면용 요약. */
    readonly modelText?: string }
  /**
   * 툴이 맵에 한 일. 바뀐 칸만 싣는다 — 캔버스 시공 표시(고스트)가 턴 내내 먹는 재료다.
   * 결과 프로젝트는 맨 끝 `done` 에만 실리므로, 이게 없으면 턴이 끝날 때까지 캔버스가 조용하다.
   * 맵 밖 변경(데이터베이스·퀘스트·스위치)은 그릴 자리가 없어 담지 않는다.
   */
  | { readonly type: "map_delta"; readonly maps: readonly PiMapDelta[] }
  | { readonly type: "lead_action"; readonly action: LeadActionEvent }
  | { readonly type: "error"; readonly message: string }
  /**
   * 쓰기 실행의 정본 증거. 프루프가 객체 정체성에 살아 이 경계를 넘지 못하므로 다이제스트로
   * 실어 보낸다 — 브라우저의 수용 게이트가 이걸로 «도구가 만든 제안»임을 확인한다.
   */
  | { readonly type: "done"; readonly monsterGameProduction?: { readonly issues: readonly string[]; readonly playbackVerified: false }; readonly gameSystemProduction?: { readonly issues: readonly string[]; readonly playbackVerified: false }; readonly openingProduction?: { readonly issues: readonly string[]; readonly playbackVerified: false }; readonly interiorCompletion?: readonly { mapId: string; issues: readonly unknown[] }[]; readonly project: Project; readonly stats: PiAgentStats; readonly changedKeys: readonly string[]; readonly spatialProof?: SpatialToolProof | null;
      /** 요청 프로젝트와 내용이 같아 project 에서 뺀 무거운 키. 클라이언트가 요청 프로젝트의 것을 다시 붙인다. */
      readonly unchangedKeys?: readonly PiCheckpointHeavyKey[];
      /** tilesets 가 바뀐 done 에서 그대로인 타일셋 id(PiProjectCheckpoint.unchangedTilesetIds 와 같은 뜻). */
      readonly unchangedTilesetIds?: readonly string[];
      /**
       * 모델·제공자 오류나 상한으로 **도중에 멈춘** 실행의 사유. 반영된 작업은 남지만 요청을 끝까지 하지 않았다 —
       * 패널이 「만들었어요 · 플레이해 보세요」 대신 멈췄다고 말하게 한다(2026-09-24 연애 도그푸딩: 공략 인물 하나 없이 완료 표시).
       */
      readonly stoppedEarly?: string;
      readonly smallTask?: true;
      /** The worker caught a PrimitiveError whose explanation can be shown in the capsule. */
      readonly smallTaskPrimitiveRefused?: true;
      /** 완성 뒤 대사 윤문 고리의 결과(src/ai/piAgent/dialoguePolishHook.ts) — 실행기가 센 전/후 적중 수와 고친 줄. */
      readonly dialoguePolish?: import("./dialoguePolishHook").DialoguePolishReport };

export type PiAgentDoneEvent = Extract<PiAgentEvent, { type: "done" }>;

export function encodePiAgentEvent(event: PiAgentEvent): string {
  return `${JSON.stringify(event)}\n`;
}

/** 빈 줄·깨진 줄은 null. 워커가 죽으며 반 토막 난 마지막 줄을 조용히 버리기 위함. */
export function parsePiAgentEventLine(line: string): PiAgentEvent | null {
  const trimmed = line.trim();
  if (!trimmed) return null;
  try {
    const parsed = JSON.parse(trimmed) as { type?: unknown };
    return parsed && typeof parsed === "object" && typeof parsed.type === "string" ? (parsed as PiAgentEvent) : null;
  } catch {
    return null;
  }
}

/**
 * 스트림 조각을 줄 단위 이벤트로 바꾼다. 조각 경계가 줄 중간에 걸려도 된다.
 * 새 조각만 훑고 미완 줄은 조각 배열로 모은다 — 버퍼를 처음부터 다시 훑으면 수십 MB 짜리
 * done·체크포인트 한 줄이 조각 수의 제곱으로 느려진다(33.5 MB 에 3~51 s).
 */
export function createPiAgentLineDecoder(onEvent: (event: PiAgentEvent) => void): {
  push(chunk: string): void;
  flush(): void;
} {
  let pending: string[] = [];
  const emit = (line: string) => {
    const event = parsePiAgentEventLine(line);
    if (event) onEvent(event);
  };
  return {
    push(chunk) {
      let start = 0;
      let index = chunk.indexOf("\n");
      while (index >= 0) {
        const head = chunk.slice(start, index);
        if (pending.length) {
          pending.push(head);
          const line = pending.join("");
          pending = [];
          emit(line);
        } else {
          emit(head);
        }
        start = index + 1;
        index = chunk.indexOf("\n", start);
      }
      if (start < chunk.length) pending.push(start === 0 ? chunk : chunk.slice(start));
    },
    flush() {
      const line = pending.join("");
      pending = [];
      emit(line);
    },
  };
}

/** 최상위 키 기준 변경 목록. maps 는 맵 id 단위로 쪼갠다(어느 맵이 바뀌었는지가 곧 범위 감사다). */
export function changedProjectKeys(before: Project, after: Project): string[] {
  const out: string[] = [];
  const keys = new Set([...Object.keys(before), ...Object.keys(after)]);
  for (const key of keys) {
    if (key === "maps") {
      const ids = new Set([...Object.keys(before.maps ?? {}), ...Object.keys(after.maps ?? {})]);
      for (const id of ids) {
        const left = before.maps?.[id];
        const right = after.maps?.[id];
        if (left === right) continue;
        if (mapContentChanged(left, right)) out.push(`maps.${id}`);
      }
      continue;
    }
    const a = (before as unknown as Record<string, unknown>)[key];
    const b = (after as unknown as Record<string, unknown>)[key];
    if (a === b) continue;
    if (!jsonEqual(a, b)) out.push(key);
  }
  return out.sort();
}

function mapContentChanged(left: GameMap | undefined, right: GameMap | undefined): boolean {
  if (left === right) return false;
  if (!left || !right) return true;
  const count = Math.max(left.lowerTiles.length, right.lowerTiles.length);
  for (let index = 0; index < count; index += 1) {
    if (left.lowerTiles[index] !== right.lowerTiles[index] || left.upperTiles?.[index] !== right.upperTiles?.[index]) return true;
  }
  return !jsonEqual(mapWithoutTileArrays(left), mapWithoutTileArrays(right));
}

function mapWithoutTileArrays(map: GameMap): Record<string, unknown> {
  const copy = { ...map } as Record<string, unknown>;
  delete copy.lowerTiles;
  delete copy.upperTiles;
  return copy;
}

/** 기준과 내용이 같은 무거운 키. 이 키들은 줄에서 빼고 받는 쪽이 자기 사본을 다시 붙인다. */
export function unchangedHeavyKeys(base: Project, project: Project): PiCheckpointHeavyKey[] {
  const keys: PiCheckpointHeavyKey[] = [];
  if (jsonEqual(project.tilesets, base.tilesets)) keys.push("tilesets");
  if (jsonEqual(project.database, base.database)) keys.push("database");
  if (jsonEqual(project.assets, base.assets)) keys.push("assets");
  return keys;
}

/** 줄로 내보낼 done. 무거운 키가 요청 그대로면 빼서 보낸다 — 타일셋 이미지만 수십 MB 다. */
export function slimDoneEvent(done: PiAgentDoneEvent, base: Project): PiAgentDoneEvent {
  const slim = slimProjectForWire(base, done.project);
  if (!slim.unchangedKeys.length && !slim.unchangedTilesetIds.length) return done;
  return { ...done, project: slim.project, unchangedKeys: slim.unchangedKeys, ...(slim.unchangedTilesetIds.length ? { unchangedTilesetIds: slim.unchangedTilesetIds } : {}) };
}

/** tilesets 가 바뀌었을 때 그중 그대로인 타일셋 id. 새 타일셋은 싣는다. */
export function unchangedTilesetIds(base: Project, project: Project): string[] {
  const ids: string[] = [];
  for (const [id, tileset] of Object.entries(project.tilesets ?? {})) {
    const before = base.tilesets?.[id];
    if (before !== undefined && (before === tileset || jsonEqual(before, tileset))) ids.push(id);
  }
  return ids;
}

/**
 * 줄로 보낼 프로젝트. 무거운 키가 통째로 그대로면 빼고(unchangedKeys), tilesets 가 바뀌었으면 그대로인 타일셋만 뺀다
 * (unchangedTilesetIds). 받는 쪽은 restoreCheckpointProject 에 두 목록을 같이 넘겨 자기 사본을 다시 붙인다.
 */
export function slimProjectForWire(base: Project, project: Project): { project: Project; unchangedKeys: PiCheckpointHeavyKey[]; unchangedTilesetIds: string[] } {
  const unchangedKeys = unchangedHeavyKeys(base, project);
  let slim = slimCheckpointProject(project, unchangedKeys);
  const tilesetIds = unchangedKeys.includes("tilesets") ? [] : unchangedTilesetIds(base, project);
  if (tilesetIds.length) {
    const skip = new Set(tilesetIds);
    slim = { ...slim, tilesets: Object.fromEntries(Object.entries(project.tilesets).filter(([id]) => !skip.has(id))) as Project["tilesets"] };
  }
  return { project: slim, unchangedKeys, unchangedTilesetIds: tilesetIds };
}

/** 체크포인트 줄에서 빼도 되는 무거운 키. 받는 쪽이 unchangedKeys 로 다시 붙인다. */
export function slimCheckpointProject(project: Project, unchangedKeys: readonly PiCheckpointHeavyKey[]): Project {
  if (unchangedKeys.length === 0) return project;
  const next = { ...project };
  for (const key of unchangedKeys) {
    if (key === "tilesets") next.tilesets = {} as Project["tilesets"];
    if (key === "database") next.database = {} as Project["database"];
    if (key === "assets") next.assets = { sprites: {}, uploaded: {} } as Project["assets"];
  }
  return next;
}

export function restoreCheckpointProject(current: Project, incoming: Project, unchangedKeys: readonly PiCheckpointHeavyKey[] | undefined, tilesetIds?: readonly string[]): Project {
  if (!unchangedKeys?.length && !tilesetIds?.length) return incoming;
  const next = { ...incoming };
  if (unchangedKeys?.includes("tilesets")) next.tilesets = current.tilesets;
  else if (tilesetIds?.length) {
    const tilesets = { ...incoming.tilesets } as Record<string, unknown>;
    for (const id of tilesetIds) {
      const own = (current.tilesets as Record<string, unknown>)[id];
      if (own === undefined) throw new Error(`체크포인트가 뺀 타일셋 '${id}' 이 받는 쪽 사본에 없습니다.`);
      tilesets[id] = own;
    }
    next.tilesets = tilesets as Project["tilesets"];
  }
  if (unchangedKeys?.includes("database")) next.database = current.database;
  if (unchangedKeys?.includes("assets")) next.assets = current.assets;
  return next;
}

/** 비교용 스냅샷. 타일셋·데이터베이스·에셋은 같은 객체를 공유해 매 도구 JSON 비교를 피한다. */
export function snapshotProjectKeepingHeavy(project: Project): Project {
  const { tilesets, database, assets, ...light } = project;
  return { ...structuredClone(light), tilesets, database, assets };
}

/**
 * 호출 시점 맵 범위 가드 옵션(`createPiToolset`·`resolvePiToolShape` 에 그대로 펼친다).
 * 계약 범위(`scopeStrict` 기본 true)거나 병합 실행(`mapBundleMerge`)이면 켠다 — 병합이 버릴 변경만 막는다.
 * `scopeAllowsSystem` 은 평문 병합 실행 표시: DB·시스템 편집은 허용이고 다른 맵만 안 된다고 말하게 한다.
 */
export function piMapScopeGuard(
  request: Pick<PiAgentRequest, "mapIds" | "scopeStrict" | "mapBundleMerge" | "independentMapIds">,
): { scopeMapIds?: readonly string[]; scopeAllowsSystem?: boolean; scopeIndependentMapIds?: readonly string[] } {
  if (request.mapIds.length === 0) return {};
  const strict = request.scopeStrict !== false;
  if (!strict && request.mapBundleMerge !== true) return {};
  return { scopeMapIds: request.mapIds, scopeAllowsSystem: !strict, ...(request.independentMapIds?.length ? { scopeIndependentMapIds: request.independentMapIds } : {}) };
}
