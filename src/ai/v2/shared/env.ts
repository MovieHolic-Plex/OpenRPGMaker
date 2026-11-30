// 조수 v2 가 runPiAgent(scripts/lib/piAgentRuntime.ts)에 끼우는 두 갈고리와 그 환경. 순수 타입.
import type { PiAgentEvent, PiAgentRequest } from "@/ai/piAgent/protocol";
import type { PiToolCallRecord, PiToolShape, ResolvePiToolOptions } from "@/ai/piAgent/toolAdapter";
import type { ImageReference } from "@/ai/imageReferences";
import type { ToolContext } from "@/editor/tools/types";
import type { Project } from "@/project/types";

/** 조수 v2 가 runPiAgent 에 끼우는 두 갈고리. 환경은 이 실행의 사본·기록·보조 호출·1배 렌더를 그대로 넘긴다. */
export interface PiAssistantV2Env {
  readonly ctx: ToolContext;
  readonly request: PiAgentRequest;
  /**
   * 실행별 변경 장부의 기준선(src/ai/piAgent/runLedger.ts) — 실행 시작 사본에 체크포인트 ACK 로 섞여 온 남의 맵 변경을 옮긴 것.
   * «이번 실행이 바꾼 것» 을 재는 판정은 request.project 대신 이것과 비교한다(runBaseOf). 없으면 request.project.
   */
  readonly runBase?: () => Project;
  readonly emit: (event: PiAgentEvent) => void;
  /** 쓰기 기록 — 시공 재생 단계(constructionLogs)를 다음 체크포인트에 싣고 tool_end 요약을 채운다. */
  readonly record: (record: PiToolCallRecord) => void;
  /** 조수와 같은 모델로 따로 부르는 한 번짜리 호출(비평가·해석) — 사용량은 stats.review 로 따로 모인다. */
  readonly sideChat: (messages: readonly unknown[], signal?: AbortSignal) => Promise<string>;
  /**
   * 독립 검토자용 대화(src/ai/assistantRoles.ts 의 advisor 칸). 칸이 없거나 그 계정 키가 없으면 비고, 검토자는 sideChat(주 모델·다른 문맥)으로 돈다.
   * advisorModel 은 실제로 부르는 모델 이름(실행 기록용).
   */
  readonly advisorChat?: (messages: readonly unknown[], signal?: AbortSignal) => Promise<string>;
  readonly advisorModel?: string;
  /**
   * 리드(OPRN_V2_SPLIT 의 lead — src/ai/v2/turn/split.ts). 있으면 계획·단계 검토를 이 모델이 하고 주 모델은 워커가 된다.
   * 사용량은 done 통계 lead 칸과 호출 기록(role:"lead")에 따로 모인다.
   */
  readonly leadChat?: (messages: readonly unknown[], signal?: AbortSignal) => Promise<string>;
  readonly leadModel?: string;
  /**
   * 타이틀·오프닝 그림을 1배로 찍는다(화면 검수 src/ai/v2/vqa.ts). resourceId 한 장, 또는 애니메틱 샷의 시간 표본(atMs 1~4개).
   * 편집기 렌더 브로커 경로라 브라우저가 붙은 실행에만 있다.
   */
  readonly renderArt?: (request: { readonly resourceId: string } | { readonly shotId: string; readonly atMs: readonly number[] }) => Promise<string>;
  /**
   * 그림 한 장을 이미지 모델로 만든다(워커의 createWorkerImageGenerator — 같은 키·제공자·모델 해석). generate_art 동사가 쓴다.
   * 이미지 제공자 키가 없거나 읽기 전용 실행이면 없다(그 경우 generate_art 는 «생성 불가» 를 기록으로 남기고 map-view 를 허용한다).
   */
  readonly generateImage?: (request: { readonly prompt: string; readonly referenceImages?: readonly ImageReference[]; readonly signal?: AbortSignal }) => Promise<{ readonly dataUrl: string; readonly mimeType: string; readonly model: string; readonly provider: string }>;
  /** 이 실행에서 생성형 이미지 제공자 인증이 준비되어 있는지(사전 판별). 없으면 오프닝은 0-생성 경로로 완결한다. */
  readonly canGenerateImages?: boolean;
  /** runPiAgent 가 해석한 실효 모델 ID (request.model 생략 시 provider 기본값·options.model 반영). */
  readonly modelId?: string;
  /** 역할 모델 하나로 따로 부르기(그림 포함 가능). 그 계정 키가 없으면 던진다. */
  readonly roleChat?: (role: { readonly provider: string; readonly model: string; readonly effort?: "low" | "medium" | "high" }, messages: readonly unknown[], signal?: AbortSignal) => Promise<string>;
  /** 이 실행에 키가 실린 계정 id(로컬 CLI 포함). 검수자 고르기에 쓴다. */
  readonly keyedProviders?: ReadonlySet<string>;
  /** 맵 한 구역을 약 1배 PNG(data URL)로. 렌더 경로가 없으면 undefined. */
  readonly render?: (mapId: string, x: number, y: number, w: number, h: number) => Promise<string>;
  /** public/ 아래 정적 그림 하나를 data URL 로(예: assets/room-ideas/rooms2-28.png). 못 읽으면 undefined. */
  readonly readPublicAsset?: (path: string) => Promise<string | undefined>;
  /** 그림 여러 장(data URL)을 1배 그대로 한 장에 차례로 모은다(줄바꿈 격자). 못 하면 undefined. */
  readonly combinePictures?: (urls: readonly string[]) => Promise<string | undefined>;
  /** room_parts 그림 싣기: one 한 장으로 합침(기본) · each 따로 · none 글만. 실행기가 OPRN_ROOM_PARTS_PICTURES 로 바꾼다(A/B 시험용). */
  readonly roomPartsPictures?: "one" | "each" | "none";
  /** room_parts 글: slim 기물 40줄·모양 예 하나(기본) · full 기물 90줄·모양 예 여섯. 실행기가 OPRN_ROOM_PARTS_TEXT 로 바꾼다(A/B 시험용). */
  readonly roomPartsText?: "slim" | "full";
  /** 동사 안에서 중간 결과를 편집기에 바로 싣는다(첫 짓기를 비평 전에 보이게). */
  readonly checkpoint: (label: string) => Promise<void>;
  readonly signal?: AbortSignal;
  /**
   * 다음 지시의 첫 모델 호출에 tool_choice 를 건다(한 번만) — 이름을 주면 그 도구 하나(첫 호출 todo init), 없으면 «required».
   * 재주입 차례가 글만 쓰고 끝나지 않게. 로컬 CLI 고리는 무시한다(그쪽은 todo 동사 감싸개가 첫 쓰기를 되돌린다).
   * Anthropic 확장 생각이 켜진 호출은 이름 지정 강제를 거절하므로 실행기가 그때는 걸지 않는다.
   */
  readonly requireToolNextTurn?: (toolName?: string) => void;
  /**
   * H3 다음 호출 우선(할 일 고리 갈고리): 다음 모델 호출부터 이 도구를 먼저 부르게 한다 — 코어의 SoftToolRequirement(알림 한 번 → 그래도 다른 도구면
   * 실행하지 않고 그 도구를 강제). todo 는 같이 불러도 된다. 강제는 최대 2번, 그 도구가 불리면(clearToolPreference) 또는 3차례 지나면 내린다.
   * 로컬 CLI 고리·Anthropic 확장 생각 호출은 무시한다(이름 강제를 못 건다).
   */
  readonly preferToolNextTurn?: (toolName: string, reminder: string) => void;
  readonly clearToolPreference?: () => void;
  /** 다음 지시 앞에서 대화 기록을 비운다(한 번). 화면 검수 고치기 차례가 긴 실행의 문맥을 다시 싣지 않게(J78). 시스템 지시는 그대로. */
  readonly freshContextNextTurn?: () => void;
  /**
   * 도구 하나를 이 실행의 도구 목록에 더한다 — 다음 모델 호출부터 선언된다(load_tools, src/ai/v2/tools/toolExposure.ts). 실행기가 감싸개(wrapTool)를 씌운다.
   * 없으면(시험·덤프) load_tools 는 도구 글만 돌려준다.
   */
  readonly declareTool?: (tool: PiToolShape) => void;
  /**
   * "call_tool" 이면 실은 도구가 모델의 도구 목록에 나타나지 않는다(로컬 CLI 도구 목록 고정 — src/ai/piAgent/cliToolFreeze.ts).
   * load_tools 는 매개변수 모양을 결과 글로 주고, 모델은 call_tool{name, args} 로 부른다.
   */
  readonly lazyToolsVia?: "call_tool";
  /** 모델 대화가 비워질 때마다(새 CLI 대화·기록 비우기) 하나씩 오르는 수. 기록으로 준 지식 카드(read_specs)를 다시 줘야 하는지 본다. 없으면 0. */
  readonly contextEpoch?: () => number;
  /** 빌려 쓰는 v1 도구가 이 실행의 관문(참고문서 읽기·캐릭터 칩 선택)·맵 범위·보조 호출을 같이 쓰게 하는 옵션. */
  readonly toolsetOptions?: Pick<ResolvePiToolOptions, "referenceGate" | "charsetGate" | "scopeMapIds" | "scopeAllowsSystem" | "findToolsCallable" | "eventAssistChat">;
}
export interface PiAssistantV2Hooks {
  readonly tools: (env: PiAssistantV2Env) => PiToolShape[];
  /** 첫 지시(사용자 요청)를 보내기 직전에 한 번 — 첫 호출 todo 강제 같은 준비. */
  readonly beforeFirstPrompt?: (env: PiAssistantV2Env) => void;
  /** 첫 지시 뒤에 붙일 글(리드 계획 등)을 만든다 — 대화 기록의 첫 사용자 글에 남는다. env.request.task 는 그대로다. */
  readonly firstPromptSuffix?: (env: PiAssistantV2Env) => Promise<string | undefined>;
  /**
   * 모델이 도구 없이 멈춘 뒤마다 — 글을 돌려주면 그 글(숨은 재주입)로 같은 대화를 한 차례 더 돈다. undefined 면 실행이 끝난다.
   * v2 는 여기서 할 일 고리를 돌린다(열린 항목·기계 확인 ✗·관문·비평·화면 검수 → 재주입, 상한·진척 규칙은 src/ai/v2/loop/continuation.ts).
   */
  readonly afterMain?: (env: PiAssistantV2Env, round: number) => Promise<string | undefined> | string | undefined;
  /**
   * H6 문맥 정리(할 일 고리 갈고리): 모델 호출마다 붙일 짧은 상태 카드(할 일 표·지금 맵·마지막 실패). 실행기가 매 호출 직전에 부른다.
   * 돌려준 글은 그 호출의 마지막 메시지에만 붙고 대화 기록에는 남지 않는다. 오래된 도구 결과 줄이기도 이 갈고리가 있을 때만 한다.
   */
  readonly stateCard?: (env: PiAssistantV2Env) => string | undefined;
  /**
   * 목록에 없는 이름을 모델이 불렀을 때 — 필요할 때 싣는 v2 사본(toolExposure.ts)을 돌려주면 실행기가 그 자리에서 선언하고 실행한다.
   * undefined 면 unknownToolText 로 영어 거절 글을 준다.
   */
  readonly lazyTool?: (name: string) => PiToolShape | undefined;
  /**
   * v2 묶음에 없고 옛(v1) 도구로만 풀린 이름 — 실행기가 그 도구를 할 일 감싸개로 한 번 싸서 싣는다.
   * 그래야 call_tool·이름 직접 호출로 부른 쓰기도 loop.writeTools 에 실제 이름으로 남아 «하나도 안 바뀜» 관문이 본다.
   */
  readonly wrapFallback?: (tool: PiToolShape) => PiToolShape;
  /** 없는 도구 이름을 부른 호출에 돌려줄 영어 글. */
  readonly unknownToolText?: (name: string) => string;
  /** 목록에 없는 도구(call_tool 로 부른다)의 매개변수 글 — 로컬 CLI 고리가 인자 모양 거절에 붙인다(toolExposure.ts callSchema). */
  readonly callSchema?: (name: string) => string | undefined;
  /**
   * 도구 호출을 계속 강제할지(tool_choice "required") — 실행기가 모델 호출마다 묻는다. v2 는 쓰기 요청에서 할 일 항목이 열려 있는 동안 true.
   * 왜(2026-11-01 cheap r7 flash): 재주입에 한 번 강제하면 한 번 부르고 바로 글로 멈춰, 재주입 한 번이 도구 하나에 그쳤고 «진척 없음» 으로 고리가 멈췄다.
   */
  readonly keepToolsOn?: (env: PiAssistantV2Env) => boolean;
  /**
   * 체크포인트를 편집기로 보내기 직전(프로젝트가 바뀐 때만) — 그 체크포인트를 낳은 호출(있으면)을 이어 하기 기록에 더하고
   * 할 일·기억을 env.ctx.project 에 싣는다. 같은 체크포인트에 실려 저장본과 원자적으로 맞는다(src/ai/piAgent/runResume.ts).
   */
  readonly beforeCheckpoint?: (env: PiAssistantV2Env, call: { readonly name: string; readonly args: unknown } | undefined) => void;
  /** 이어 하기 실행에서 앞 실행이 이미 적용한 호출이면 모델에 돌려줄 글(실행하지 않는다). 아니면 undefined. */
  readonly skipAppliedCall?: (env: PiAssistantV2Env, name: string, args: unknown) => string | undefined;
  /** afterMain 이 몇 차례까지 돌 수 있나(기본 2). v2 할 일 고리는 자체 상한(묶음당 8·진척 없음 2)으로 멈추므로 넉넉히 준다. */
  readonly maxRounds?: number;
}

interface BlueprintDesigner { readonly provider: string; readonly model: string; readonly effort?: "low" | "medium" | "high" }

/** OPRN_V2_BLUEPRINT_DESIGNER="provider|model|effort" — 시험 묶음에서만 켠다(제품 설정 칸이 아니다). */
export function blueprintDesignerFromEnv(): BlueprintDesigner | undefined {
  const raw = (globalThis as { process?: { env?: Record<string, string | undefined> } }).process?.env?.OPRN_V2_BLUEPRINT_DESIGNER;
  if (!raw) return undefined;
  const [provider, model, effort] = raw.split("|");
  if (!provider || !model) return undefined;
  return { provider, model, ...(effort === "low" || effort === "medium" || effort === "high" ? { effort } : {}) };
}

/** «이번 실행이 바꾼 것» 을 잴 기준선 — 장부가 있으면 그것, 없으면 실행 시작 사본. */
export function runBaseOf(env: Pick<PiAssistantV2Env, "request" | "runBase">): Project {
  return env.runBase?.() ?? env.request.project;
}
