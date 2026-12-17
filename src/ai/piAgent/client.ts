import { DEFAULT_IMAGE_MODEL, DEFAULT_IMAGE_PROVIDER_ID } from "@/ai/imageModelCatalog";
import { inspectionEpoch, publishPromptInspection } from "../authoring/promptInspection";
import type { Project } from "@/project/types";
// 브라우저 → 동반 서비스 `/v1/agent/run` 클라이언트. 요청 하나에 프로젝트 사본을 실어 보내고,
// NDJSON 진행 이벤트를 받는다. checkpoint는 실제 적용/승인 뒤 ACK하며 done을 최종 결과로 돌려준다.

import { companionAuthUrl } from "@/ai/chatgptOAuthClient";
import { describeCompanionFailure, fetchCompanion } from "@/ai/companionConnection";
import { createPiAgentLineDecoder, PI_AGENT_HEARTBEAT_MS, PI_AGENT_STALE_MS, restoreCheckpointProject, slimCheckpointProject, type PiAgentDoneEvent, type PiAgentEvent, type PiAgentRequest, type PiCheckpointHeavyKey } from "./protocol";
import { piRequestBody } from "./requestBody";
import { forgetHeavySent, isTilesetDiffsUnsupported, markHeavySent, markTilesetDiffsUnsupported, planHeavyWire, tilesetsHeavyWireView, withHeavyBlobs } from "./heavyWire";
import { BUNDLED_TILESET_DIFF, restoreBundledTilesetDiffs } from "@/project/bundledTilesetDiff";
import { preloadBundledTilesetDefinitions } from "@/project/defaults/defaultAssets";
import { defaultYieldToUi } from "../yieldToUi";
import { loadAiConfig } from '../llmClient';
import { resolvePixelModel } from '../pixelModel';
import { assistantEngineLead, loadAssistantEngine } from '../localCliEngine';
import { leadForRequest } from '../v2/turn/split';
import { loadTeamLead } from '../teamLeadStore';
import { otherGameLooks, rememberGameLooks } from './gameLooks';
import { jsonEqual } from "../../util/structuralJson";

export interface RunPiAgentClientOptions {
  /** Campaign supervisor retains the partial result to repair it; it must inspect production issues before completion. */
  readonly returnIncompleteResult?: boolean;
  readonly onCheckpoint?: (event: Extract<PiAgentEvent, { type: "checkpoint" }>) => Promise<Project | void>;
  readonly onEvent?: (event: PiAgentEvent) => void;
  readonly signal?: AbortSignal;
  readonly fetchImpl?: typeof fetch;
  /** 이 시간 동안 줄이 하나도 안 오면 워커가 죽은 것으로 보고 끊는다. 워커는 5초마다 heartbeat 를 쓴다. */
  readonly staleMs?: number;
  /** 끊긴 스트림을 이어 받을 때 시도 사이 대기(ms). 기본 2초에서 두 배씩, 최대 15초. */
  readonly resumeDelayMs?: number;
  /** 이어 받기 시도 상한(연속). 한 번이라도 줄을 받으면 다시 센다. */
  readonly resumeAttempts?: number;
}

export class PiAgentClientError extends Error {
  constructor(message: string, readonly status?: number) {
    super(message);
    this.name = "PiAgentClientError";
  }
}

async function readError(response: Response): Promise<{ error?: string; missing?: string[] }> {
  try { return (await response.json()) as { error?: string; missing?: string[] }; } catch { return {}; }
}

/** base64 PNG 의 IHDR 폭·높이가 한 변 상한을 넘으면 "폭×높이", 아니면 undefined (읽을 수 없는 그림은 워커가 판정한다). */
export function pngLargerThan(base64: string, max: number): string | undefined {
  try {
    const head = atob(base64.slice(0, 32));
    if (head.length < 24 || head.slice(12, 16) !== "IHDR") return undefined;
    const u32 = (at: number) => ((head.charCodeAt(at) << 24) | (head.charCodeAt(at + 1) << 16) | (head.charCodeAt(at + 2) << 8) | head.charCodeAt(at + 3)) >>> 0;
    const width = u32(16), height = u32(20);
    return width > max || height > max ? `${width}×${height}` : undefined;
  } catch { return undefined; }
}

function newRunId(): string {
  return typeof crypto !== "undefined" && typeof crypto.randomUUID === "function"
    ? crypto.randomUUID()
    : `${Date.now().toString(16)}-${Math.random().toString(16).slice(2, 10)}`;
}

/**
 * 실행을 연다. 무거운 키(타일셋·DB·에셋)는 해시로 보내고, 호스트가 모르는 해시만 내용을 싣는다(heavyWire).
 * 호스트가 409 heavy-missing 이면 그 해시만 실어 한 번 더 보낸다. 옛 호스트(해시를 모르는)는 heavy 필드를 무시하고
 * 빈 키를 받게 되므로, 해시 전송은 실행 기록 헤더(X-Oprn-Run-Id)를 돌려주는 호스트에서만 기억한다.
 *
 * 첫 시도는 내용 없이 해시만 보낸다 — 이 탭이 아직 안 보낸 해시라도. 호스트 캐시는 탭·새로고침보다 오래 살아서
 * (2026-10-04 실측) 새로고침 뒤 첫 턴마다 이미 가진 150MB 를 다시 gzip·업로드·해제·파싱했다: 보내기 쪽 약 5s,
 * 호스트 쪽 약 6s. 호스트가 정말 모르면 409 한 번(작은 몸통 왕복)으로 그 해시만 받는다.
 */
async function inflateBundledTilesets(project: Project): Promise<Project> {
  const tilesets = project?.tilesets as Record<string, unknown> | undefined;
  if (!tilesets || typeof tilesets !== "object" || Array.isArray(tilesets)) return project;
  const diffIds: string[] = [];
  for (const [id, entry] of Object.entries(tilesets)) {
    if (entry && typeof entry === "object" && !Array.isArray(entry) && Object.prototype.hasOwnProperty.call(entry, BUNDLED_TILESET_DIFF)) {
      diffIds.push(id);
    }
  }
  if (!diffIds.length) return project;
  await preloadBundledTilesetDefinitions(diffIds);
  const copy: Project = { ...project, tilesets: { ...project.tilesets } };
  restoreBundledTilesetDiffs(copy);
  return copy;
}

async function openRun(request: PiAgentRequest, runId: string, readerId: string, doFetch: typeof fetch, signal: AbortSignal | undefined): Promise<Response> {
  const url = companionAuthUrl("/v1/agent/run", request.provider) + "&reader=" + encodeURIComponent(readerId);
  const origin = new URL(url, typeof location !== "undefined" ? location.href : "http://local").origin;
  const post = async (body: unknown) => {
    const wire = await piRequestBody(body, signal);
    return fetchCompanion(url, { method: "POST", ...wire, headers: wire.headers, ...(signal ? { signal } : {}) }, { fetchImpl: doFetch, notifyProblems: !request.smallTask });
  };
  const sendWithMode = async (inlineBundledTilesets: boolean): Promise<Response> => {
    const plan = await planHeavyWire(request, { inlineBundledTilesets });
    if (!plan) {
      const tilesets = request.project?.tilesets;
      const slimProject = !inlineBundledTilesets && tilesets && typeof tilesets === "object"
        ? { ...request.project, tilesets: tilesetsHeavyWireView(tilesets as Record<string, unknown>) as Project["tilesets"] }
        : request.project;
      return post({ ...request, project: slimProject, runId, clientTilesetDiffs: true });
    }
    let response = await post({ ...(await withHeavyBlobs(plan, origin, [])), runId, clientTilesetDiffs: true });
    if (response.status === 409) {
      const payload = await readError(response.clone());
      if (payload.error === "heavy-missing" && Array.isArray(payload.missing)) {
        forgetHeavySent(origin, payload.missing);
        response = await post({ ...(await withHeavyBlobs(plan, origin, payload.missing)), runId, clientTilesetDiffs: true });
      }
    }
    if (response.ok && response.headers.get("X-Oprn-Run-Id")) markHeavySent(origin, plan);
    else if (response.ok) {
      // 실행 기록을 모르는 옛 호스트 — heavy 를 무시했으므로 빈 키로 돌고 있다. 끊고 예전 방식으로 다시 보낸다.
      void response.body?.cancel().catch(() => undefined);
      response = await post({ ...request, runId, clientTilesetDiffs: true });
    }
    return response;
  };
  const inlineInitial = isTilesetDiffsUnsupported(origin);
  let response = await sendWithMode(inlineInitial);
  if (!inlineInitial && response.status === 409) {
    const payload = await readError(response.clone());
    if (payload.error === "tileset-diffs-unsupported") {
      markTilesetDiffsUnsupported(origin);
      response = await sendWithMode(true);
    }
  }
  return response;
}

export async function runPiAgentViaCompanion(request: PiAgentRequest, options: RunPiAgentClientOptions = {}): Promise<PiAgentDoneEvent> {
  if (!request.smallTask) {
    const imageConfig = loadAiConfig();
    request = { ...request, imageProvider: DEFAULT_IMAGE_PROVIDER_ID,
      imageModel: DEFAULT_IMAGE_MODEL,
      pixelModel: request.pixelModel ?? resolvePixelModel(imageConfig).model,
      ...(request.assistantRoles ?? imageConfig.assistantRoles ? { assistantRoles: request.assistantRoles ?? imageConfig.assistantRoles } : {}) };
    // 조수 v2 팀장: 엔진 선택의 팀장은 그 엔진으로 도는 v2 실행에만, 요청이 실어 온 팀장은 다른 계정이어도 싣는다(src/ai/v2/turn/split.ts leadForRequest).
    const lead = leadForRequest(request.lead || request.assistantVersion !== "v2" ? request : { ...request, lead: loadTeamLead() }, () => assistantEngineLead(loadAssistantEngine()));
    if (lead) request = { ...request, lead };
    if (!request.store) {
      const store = await import("@/editor/assetStore/storeHint").then((m) => m.storeRunHint()).catch(() => undefined);
      if (store) request = { ...request, store };
    }
    // 겉모습 퍼뜨리기: 이 기기의 다른 게임들이 이미 쓴 겉모습을 실어 보낸다 — 새 게임이 덜 쓴 숲·바닥을 먼저 고른다(gameLooks.ts). 보내기 전에 이 게임 것도 적어 둔다.
    rememberGameLooks(request.projectKey, request.project);
    if (!request.lookTaken) {
      const lookTaken = otherGameLooks(request.projectKey);
      if (lookTaken.length) request = { ...request, lookTaken };
    }
  }
  const captureEpoch = inspectionEpoch();
  const doFetch = options.fetchImpl ?? fetch;
  const runId = newRunId();
  // 읽는 이 번호: 이 호출이 여는 스트림(POST 와 그 뒤 이어 받기)에 같은 값을 싣는다 — 호스트가 이어 받기를 받으면 같은 번호의 앞 스트림을 끝낸다
  // (scripts/lib/piRunRelay.mjs tail). 우리는 앞 리더를 끊고 이어 받지만, 본문을 같이 읽는 쪽이 있으면 연결이 남는다.
  const readerId = newRunId();
  let response = await openRun(request, runId, readerId, doFetch, options.signal);
  if (!response.ok) {
    const payload = await readError(response);
    const connection = request.smallTask ? null : describeCompanionFailure(response, "/v1/agent/run", typeof payload.error === "string" ? payload.error : "");
    throw new PiAgentClientError(connection ?? `Pi 에이전트 실행 실패: ${payload.error ?? response.status}`, response.status);
  }
  if (!response.body) throw new PiAgentClientError("Pi 에이전트 응답에 본문이 없습니다");
  // 호스트가 실행 기록을 들고 있으면(헤더) 끊겨도 이어 받는다. 없으면 예전처럼 한 연결이 전부다.
  const resumable = response.headers.get("X-Oprn-Run-Id") === runId;
  const workerSupportsTilesetDiffs = response.headers.get("X-Oprn-Tileset-Diffs") === "1";
  // 사용자 중단은 연결을 끊는 것만으로는 실행이 멈추지 않는다(호스트가 이어 받기를 기다린다) — 명시적으로 알린다.
  const onUserAbort = () => {
    if (!resumable) return;
    void fetchCompanion(companionAuthUrl("/v1/agent/cancel", request.provider), {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ runId }),
    }, { fetchImpl: doFetch }).catch(() => undefined);
  };
  options.signal?.addEventListener("abort", onUserAbort, { once: true });
  // 적용·그림 응답을 못 보내 스트림을 끊을 때는 워커도 멈추게 한다 — 안 그러면 워커가 응답을 기다린 채 맵 예약을 쥐고 있어
  // 같은 맵의 다음 요청이 「이미 실행 중」으로 막혔다(2026-10-25 G45).
  const cancelAfterAckFailure = () => {
    if (!resumable) return;
    void fetchCompanion(companionAuthUrl("/v1/agent/cancel", request.provider), {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ runId }),
    }, { fetchImpl: doFetch }).catch(() => undefined);
  };
  // 대입이 스트림 콜백 안에서만 일어나 제어흐름 분석이 초기값 null 로 좁힌다(그러면 truthy 분기가 never 가 된다).
  let done: PiAgentDoneEvent | null = null as PiAgentDoneEvent | null;
  let lastError: string | null = null;
  let checkpoints = Promise.resolve();
  let checkpointError: unknown;
  // 워커가 «우리» 적용·그림 응답을 기다리는 동안의 침묵은 워커 사망이 아니다. 25MB 체크포인트 적용이
  // 페이지 주 스레드를 30초 넘게 잡으면(부하 걸린 머신) 이미 도착한 heartbeat 를 읽지 못한 채 워치독이 먼저
  // 울려 실행 전체를 끊었고, 뒤따른 ACK 가 409 로 돌아와 「적용 응답을 전달하지 못했습니다」만 남았다
  // (2026-09-24 몬스터 수집 도그푸딩, 22턴/89툴콜에서 사망). 응답 중에는 워치독을 다시 건다.
  let acksInFlight = 0;
  let stale = false;
  let lastLineAt = Date.now();
  /** 호스트 실행 기록에서 마지막으로 받은 줄 번호. 이어 받을 때 after 로 보낸다. 같은 번호 이하는 두 번 처리하지 않는다. */
  let lastSeq = -1;
  // 적용·그림 응답 한 번이 일시 오류(부하 걸린 머신의 502/503·소켓 끊김)로 실패하면 실행 전체가 죽고 사용자는 보고를 못 받았다
  // (2026-10-25 장난감 가게 G43: 8레인·OOM 압박 중 10턴/42툴콜에서 「적용 응답을 전달하지 못했습니다」). 워커 브로커는 같은 id 의
  // 재전달을 받아 주므로 일시 오류는 두 번 더 보낸다. 409(워커가 그 대기를 이미 버렸다)는 다시 보내도 소용없다.
  const postAck = async (send: () => Promise<Response>): Promise<Response> => {
    for (let attempt = 0; ; attempt += 1) {
      let response: Response | undefined;
      try { response = await send(); }
      catch (error) { if (attempt >= 2 || options.signal?.aborted) throw error; }
      if (response && (response.ok || response.status < 500 || attempt >= 2)) return response;
      await new Promise((resume) => setTimeout(resume, attempt === 0 ? 800 : 2_500));
      options.signal?.throwIfAborted();
    }
  };
  /** 응답 POST 한 번의 시한. 연결이 끊긴 채 매달린 POST 는 줄 전체(뒤의 적용·그림 응답)를 막고, 응답 중이라 워치독도 울리지 않는다 — 시한이 지나면 postAck 가 다시 보낸다. */
  const ackSignal = (ms: number): AbortSignal => {
    const limit = AbortSignal.timeout(ms);
    return options.signal ? AbortSignal.any([options.signal, limit]) : limit;
  };
  const trackAck = (work: () => Promise<void>) => async () => {
    acksInFlight += 1;
    try { await work(); } finally { acksInFlight -= 1; lastLineAt = Date.now(); }
  };
  const receiveInspection = (event: PiAgentEvent): boolean => {
    if (event.type === "prompt_inspection") {
      if (!options.signal?.aborted) publishPromptInspection(event.snapshot, captureEpoch);
      return true;
    }
    return event.type === "agent_event" && receiveInspection(event.event);
  };
  // 마지막으로 적용한 체크포인트(워커의 accepted 와 같은 내용). 그림 요청이 baseIsLatest 면 빠진 타일셋·키를 여기서 되붙인다 —
  // 그림과 적용은 같은 줄(checkpoints)로 차례를 서므로 그림을 그릴 때는 앞 적용이 다 끝나 있다(2026-11-25 draft-10min, piRenderBroker.ts).
  let latestBase: Project = request.project;
  const receiveRender = (event: PiAgentEvent): boolean => {
    if (event.type === "agent_event") return receiveRender(event.event);
    if (event.type !== "render_request") return false;
    checkpoints = checkpoints.then(trackAck(async () => {
      let png: string | undefined, issue: string | undefined, still: import("../../editor/openingImageGeneration").CinematicStillResult | undefined;
      // 그림 한 장은 턴을 붙잡지 못한다. 그림 응답과 단계 적용은 한 줄(checkpoints)로 차례를 서므로, 끝나지 않는 그리기 하나가
      // 뒤의 적용 응답을 전부 막았다 — 워커는 45초 뒤 그 그림을 포기하고 다음 체크포인트를 보냈지만 답이 오지 않아
      // 30분 시한까지 멈췄다(2026-11-11 측정 r1: 조립 뒤 24분 무사건, 워커·편집기 둘 다 한가). 워커 시한보다 먼저 손을 뗀다.
      const renderLimitMs = event.toolName === 'generate_opening_image' ? 290_000 : 40_000;
      const drawing = (async () => {
      try {
        options.signal?.throwIfAborted();
        const inflatedRenderProject = await inflateBundledTilesets(event.project);
        const draft = restoreCheckpointProject(event.baseIsLatest ? latestBase : request.project, inflatedRenderProject, event.unchangedKeys, event.unchangedTilesetIds);
        const itemIcon = event.toolName === 'generate_opening_image' ? (event.data as { itemIcon?: import('../../editor/tools/itemIconTools').ItemIconTarget } | undefined)?.itemIcon : undefined;
        const appearancePortrait = event.toolName === 'generate_opening_image' ? (event.data as { appearancePortrait?: import('../../editor/characterAppearanceGeneration').AppearancePortraitTarget } | undefined)?.appearancePortrait : undefined;
        if (appearancePortrait) {
          // 인물 얼굴(실행 끝 캐릭터 만들기·generate_character_appearance) — 같은 생성 브로커(300초 시한), 등록·연결은 실행기가 한다.
          const { generateAppearancePortraitStill } = await import('../../editor/characterAppearanceGeneration');
          still = await generateAppearancePortraitStill(appearancePortrait, { project: draft, signal: options.signal });
          if (!still.ok) { issue = still.summary; still = undefined; }
        } else if (itemIcon) {
          // generate_item_icon — 같은 생성 브로커(300초 시한)로 한 장 그려 32×32 아이콘으로 내린다(src/editor/itemIconGeneration.ts).
          const { generateItemIcon } = await import('../../editor/itemIconGeneration');
          still = await generateItemIcon(itemIcon, { signal: options.signal });
          if (!still.ok) { issue = still.summary; still = undefined; }
        } else if (event.toolName === 'generate_opening_image' && typeof (event.data as { panoramaLayer?: unknown } | undefined)?.panoramaLayer === 'string') {
          // generate_map_background 이 같은 생성 브로커를 쓴다 — 맵 배경 전용 지시·도트화·이음매(src/editor/mapPanoramaGeneration.ts).
          const { generateMapPanoramaLayer } = await import('../../editor/mapPanoramaGeneration');
          still = await generateMapPanoramaLayer(event.data as Record<string, unknown>, { signal: options.signal });
          if (!still.ok) { issue = still.summary; still = undefined; }
        } else if (event.toolName === 'generate_walk_chip') {
          issue = '에디터 공방이 종료되어 원격 걷기 칩 생성을 지원하지 않습니다. 번들 캐릭터칩이나 에셋 스토어 팩을 사용해 주세요.';
        } else if (event.toolName === 'generate_opening_image') {
          const { generateOpeningStill } = await import('../../editor/openingImageGeneration');
          still = await generateOpeningStill(event.data as Record<string, unknown>, { project: draft, signal: options.signal });
          if (!still.ok) { issue = still.summary; still = undefined; }
        } else {
          const url = event.toolName === 'preview_opening_reference'
            ? await (await import('../../editor/openingAnimaticPreview')).renderOpeningReferencePreview(event.data, options.signal)
            : event.toolName === 'preview_opening_animatic'
            ? await (await import('../../editor/openingAnimaticPreview')).renderOpeningAnimaticPreview(draft, event.data, options.signal)
            : event.toolName === 'show_opening_image'
            ? await (await import('../../editor/openingImageGeneration')).renderOpeningImage(draft, event.data, options.signal)
            : await (await import('../toolImageRenderer')).renderPiToolImage(draft, event.toolName, event.data);
          const pngPrefix = 'data:image/png;base64,';
          png = url.startsWith(pngPrefix) ? url.slice(pngPrefix.length) : url;
          // 워커는 512×512 를 넘는 PNG 를 거절하고(409) 그 거절은 턴 전체를 끊는다 — 큰 그림은 보내지 않고 그 도구만 실패로 알린다.
          const tooBig = pngLargerThan(png, 512);
          if (tooBig) { issue = `render is ${tooBig} — larger than 512×512, not sent`; png = undefined; }
        }
      } catch (error) { issue = error instanceof Error ? error.message : String(error); }
      })();
      let limit: ReturnType<typeof setTimeout> | undefined;
      const gaveUp = await Promise.race([drawing.then(() => false), new Promise<boolean>((resolve) => { limit = setTimeout(() => resolve(true), renderLimitMs); })]);
      clearTimeout(limit);
      const renderBody = JSON.stringify(gaveUp
        ? { renderId: event.renderId, issue: `render did not finish in the editor within ${Math.round(renderLimitMs / 1000)}s` }
        : { renderId: event.renderId, png, still, issue });
      const ack = await postAck(() => fetchCompanion(companionAuthUrl("/v1/agent/render", request.provider), {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: renderBody,
        signal: ackSignal(30_000),
      }, { fetchImpl: doFetch }));
      // 409 = 워커가 그 그림을 이미 버렸다(45초 시한이 먼저 지났거나 그림을 받아들이지 않았다). 그 도구는 워커 쪽에서 실패로 끝났고
      // 턴은 계속 간다 — 늦은 그림 한 장이 턴 전체를 끊지 않는다(부하 걸린 머신에서 그리기가 45초를 넘으면 턴이 죽었다).
      if (ack.status === 409) { options.onEvent?.({ type: "execution_status", name: "render.dropped", ok: false, summary: "그림 응답을 워커가 받지 않았다(시한 지남)", data: { renderId: event.renderId, toolName: event.toolName } }); return; }
      if (!ack.ok) throw new PiAgentClientError(`맵 이미지 응답을 전달하지 못했습니다(${ack.status}).`, ack.status);
    })).catch(error => { checkpointError = error; cancelAfterAckFailure(); abortStream(); });
    return true;
  };
  const decoder = createPiAgentLineDecoder((line) => {
    const seq = (line as { seq?: unknown }).seq;
    if (typeof seq === "number") {
      if (seq <= lastSeq) return;
      lastSeq = seq;
    }
    const raw = line;
    // 워커는 요청 그대로인 무거운 키(타일셋 이미지·DB)를 빼고 done 을 보낸다 — 요청 프로젝트의 것을 다시 붙인다.
    const event = raw.type === "done" && (raw.unchangedKeys?.length || raw.unchangedTilesetIds?.length) ? restoreDone(raw, request.project) : raw;
    // Never persist request contents into conversation/audit event logs.
    if (receiveInspection(event) || receiveRender(event)) return;
    if (event.type === "checkpoint") {
      options.onEvent?.(event);
      checkpoints = checkpoints.then(trackAck(async () => {
        let issue: string | undefined;
        let project: Project | void = undefined;
        try {
          options.signal?.throwIfAborted();
          if (!options.onCheckpoint) throw new Error("이 호출자는 실시간 적용을 지원하지 않습니다.");
          // 적용은 메인 스레드를 수 초 잡는다. 그 전에 한 번 그리게 해서 방금 받은 줄(「맵에 반영 중」)이 먼저 보이게 한다.
          await defaultYieldToUi();
          options.signal?.throwIfAborted();
          const inflatedIncoming = await inflateBundledTilesets(event.project);
          const inflatedEvent = inflatedIncoming === event.project ? event : { ...event, project: inflatedIncoming };
          project = await options.onCheckpoint(inflatedEvent);
          const sent = restoreCheckpointProject(latestBase, inflatedIncoming, event.unchangedKeys, event.unchangedTilesetIds);
          // 워커는 이 적용본(돌려준 프로젝트, 없으면 받은 체크포인트)을 accepted 로 삼는다 — 같은 것을 그림 되붙이기 기준으로 둔다.
          latestBase = project ?? sent;
          // 슬림 체크포인트는 무거운 키를 걷어낸 델타만 비교해 워커 사본과 같으면 생략하고, 비슬림 체크포인트는 accepted 사본을 그대로 돌려보낸다.
          const hasSlimUnchanged = Boolean(event.unchangedKeys?.length || event.unchangedTilesetIds?.length);
          const slimmedAck = project && hasSlimUnchanged
            ? slimForAck(project, event.unchangedKeys ?? [], event.unchangedTilesetIds ?? [])
            : undefined;
          const shrinkForCompare = (p: Project): Project => (
            workerSupportsTilesetDiffs && p.tilesets
              ? { ...p, tilesets: tilesetsHeavyWireView(p.tilesets as Record<string, unknown>) as Project["tilesets"] }
              : p
          );
          const ackProject = project
            ? (hasSlimUnchanged ? (jsonEqual(shrinkForCompare(slimmedAck!), shrinkForCompare(event.project)) ? undefined : slimmedAck) : project)
            : undefined;
          const wireAckProject = ackProject && workerSupportsTilesetDiffs && ackProject.tilesets
            ? { ...ackProject, tilesets: tilesetsHeavyWireView(ackProject.tilesets as Record<string, unknown>) as Project["tilesets"] }
            : ackProject;
          options.onEvent?.({ type: "execution_status", name: "checkpoint.apply", summary: "단계 적용 완료", ok: true, data: { checkpointId: event.checkpointId } });
          const ackWire = await piRequestBody({ checkpointId: event.checkpointId, ok: true, ...(wireAckProject ? { project: wireAckProject } : {}) }, options.signal);
          const ack = await postAck(() => fetchCompanion(companionAuthUrl("/v1/agent/checkpoint", request.provider), {
            method: "POST",
            ...ackWire,
            headers: ackWire.headers,
            signal: ackSignal(120_000),
          }, { fetchImpl: doFetch }));
          if (!ack.ok) throw new PiAgentClientError(stale ? `적용 응답을 전달하지 못했습니다(${ack.status}) — 워커 연결이 먼저 끊겼습니다.` : `적용 응답을 전달하지 못했습니다(${ack.status}).`, ack.status);
          return;
        } catch (error) {
          checkpointError = error;
          issue = error instanceof Error ? error.message : String(error);
        }
        options.onEvent?.({ type: "execution_status", name: "checkpoint.apply", summary: "단계 적용 실패", ok: false, data: { checkpointId: event.checkpointId, issue } });
        const ackWire = await piRequestBody({ checkpointId: event.checkpointId, ok: false, issue }, options.signal);
        const ack = await postAck(() => fetchCompanion(companionAuthUrl("/v1/agent/checkpoint", request.provider), {
          method: "POST",
          ...ackWire,
          headers: ackWire.headers,
          signal: ackSignal(120_000),
        }, { fetchImpl: doFetch }));
        if (!ack.ok) throw new PiAgentClientError(stale ? `적용 응답을 전달하지 못했습니다(${ack.status}) — 워커 연결이 먼저 끊겼습니다.` : `적용 응답을 전달하지 못했습니다(${ack.status}).`, ack.status);
      })).catch(error => { checkpointError = error; cancelAfterAckFailure(); abortStream(); });
      return;
    }
    if (event.type === "done") done = event;
    if (event.type === "error") lastError = event.message;
    options.onEvent?.(event);
  });
  // 지금 읽는 연결. 이어 받으면 새 연결로 바뀐다 — 체크포인트 실패·워치독이 끊는 대상은 언제나 지금 것이다.
  let reader = response.body.getReader();
  /** 우리가 일부러 끊었다(체크포인트 실패·워치독·사용자 중단). 이어 받지 않는다. */
  let stopped = false;
  const abortStream = () => { stopped = true; void reader.cancel().catch(() => undefined); };
  const text = new TextDecoder();
  // The host journal can already contain done while a live reader has stalled.
  // Resume that same run before declaring it dead; never launch another authoring worker.
  const staleMs = options.staleMs ?? PI_AGENT_STALE_MS;
  let idleResumeRequested = false;
  /** 워치독을 건 시각. 타이머가 이보다 한참 늦게 울렸으면 페이지 주 스레드가 멈춰 있었던 것이다. */
  let armedAt = Date.now();
  const arm = (ms: number) => { armedAt = Date.now(); watchdog = setTimeout(onStale, ms); };
  const onStale = () => {
    // 우리가 응답 중이거나, 타이머가 늦게 울렸을 뿐 마지막 줄 이후 staleMs 가 안 지났으면 다시 건다.
    if (acksInFlight > 0 || Date.now() - lastLineAt < staleMs) { arm(staleMs); return; }
    // 타이머가 제때보다 heartbeat 한 번 넘게 늦었다 = 페이지가 멈춰 있었다. 그동안 도착한 줄은 아직 읽기 대기열에 있고
    // 브라우저는 밀린 타이머를 그보다 먼저 돌릴 수 있다. 침묵은 워커가 아니라 우리 쪽이므로 heartbeat 두 번만큼 더 듣는다.
    // 실측(2026-10-05 연애 팀 첫 생성): 편집기가 86초 멈췄다 풀린 순간 워치독이 먼저 울려 「워커에서 80초 동안 신호가
    // 없어」로 실행을 끊었다 — 워커는 그 사이에도 줄을 쓰고 있었고(빌더 완료·run_lint) 결과는 이미 저장돼 있었다.
    if (Date.now() - armedAt > staleMs + Math.min(PI_AGENT_HEARTBEAT_MS, staleMs / 2)) { arm(Math.min(PI_AGENT_HEARTBEAT_MS * 2, staleMs)); return; }
    if (done) { abortStream(); return; }
    if (resumable && !stopped && !options.signal?.aborted && failures < resumeAttempts) {
      idleResumeRequested = true;
      dropError = new Error('실시간 연결에서 신호를 받지 못해 실행 기록을 이어 받습니다.');
      void reader.cancel().catch(() => undefined);
      return;
    }
    stale = true;
    abortStream();
  };
  let watchdog = setTimeout(onStale, staleMs);
  armedAt = Date.now();
  const resumeAttempts = options.resumeAttempts ?? 6;
  const resumeBase = options.resumeDelayMs ?? 2_000;
  let failures = 0;
  let dropError: unknown = null;
  try {
    for (;;) {
      try {
        for (;;) {
          const { value, done: finished } = await reader.read();
          if (finished) break;
          if (value) {
            failures = 0;
            decoder.push(text.decode(value, { stream: true }));
            // 줄 처리(적용 대기열·화면 갱신)에 쓴 시간은 워커의 침묵이 아니다 — 처리 뒤에 잰다.
            clearTimeout(watchdog);
            arm(staleMs);
            lastLineAt = Date.now();
          }
        }
        if (!idleResumeRequested) dropError = null;
      } catch (error) {
        // 연결이 도중에 끊겼다(와이파이·절전·네트워크 변경, Firefox 「Error in input stream」). 호스트는 실행을 계속 들고 있다.
        dropError = error;
      }
      idleResumeRequested = false;
      decoder.push(text.decode());
      decoder.flush();
      // 끝까지 받았거나, 우리가 끊었거나, 이어 받을 수 없는 호스트면 멈춘다.
      if (done || stopped || !resumable || options.signal?.aborted) break;
      // 오류 없이 닫혔으면 호스트가 실행을 끝낸 것이다(done 없이 error 줄로 끝난 실행 포함) — 이어 받을 것이 없다.
      // 실측(2026-09-27): 팀 실행이 OAuth 만료 error 로 끝났는데 끊김으로 보고 이어 받기를 네 번 돌았다.
      if (!dropError) break;
      if (++failures > resumeAttempts) break;
      await new Promise((resolve) => setTimeout(resolve, Math.min(15_000, resumeBase * 2 ** (failures - 1))));
      if (options.signal?.aborted || stopped) break;
      options.onEvent?.({ type: "execution_status", name: "stream.resume", summary: "연결이 끊겨 이어 받는 중", ok: true, data: { after: lastSeq + 1, attempt: failures } });
      let resumed: Response;
      try {
        // 404 는 「호스트가 실행을 잃었다」는 정상 결과다 — 아래에서 따로 처리하므로 연결 알림을 띄우지 않는다.
        resumed = await fetchCompanion(companionAuthUrl("/v1/agent/run", request.provider) + "&runId=" + encodeURIComponent(runId) + "&after=" + (lastSeq + 1) + "&reader=" + encodeURIComponent(readerId), {
          method: "GET", ...(options.signal ? { signal: options.signal } : {}),
        }, { fetchImpl: doFetch, expect404: true, notifyProblems: !request.smallTask });
      } catch (error) { dropError = error; continue; }
      // 404: 호스트가 실행을 잃었다(재시작·기록 만료) — 더 기다려도 오지 않는다.
      if (resumed.status === 404) { lastError = (await readError(resumed)).error ?? lastError; break; }
      if (!resumed.ok || !resumed.body) { dropError = new Error("이어 받기 " + resumed.status); continue; }
      reader = resumed.body.getReader();
      lastLineAt = Date.now();
      clearTimeout(watchdog);
      arm(staleMs);
    }
  } finally {
    clearTimeout(watchdog);
    options.signal?.removeEventListener("abort", onUserAbort);
  }
  // 사용자 중단: 예전과 같이 AbortError 로 끝낸다(호출자가 「중단」 경로로 보낸다). 호스트에는 onUserAbort 가 이미 알렸다.
  if (options.signal?.aborted && !done) throw Object.assign(new Error("Request was aborted"), { name: "AbortError" });
  await checkpoints;
  if (done?.project) {
    const inflatedDoneProject = await inflateBundledTilesets(done.project);
    if (inflatedDoneProject !== done.project) done = { ...done, project: inflatedDoneProject };
  }
  if (!done && dropError && !stale && !checkpointError) {
    throw new PiAgentClientError("AI 작업 연결이 끊겼고 다시 이어 받지 못했습니다: " + (dropError instanceof Error ? dropError.message : String(dropError)));
  }
  // 워치독이 먼저 끊었으면 그 뒤 ACK 실패(워커가 이미 대기를 거둔 409)는 결과일 뿐 — 원인을 보고한다.
  // done 이 왔으면 워커가 거절을 받아 넘긴 것이다(적용 검증 거부·맵 소실 거절은 그 변경만 되돌리고 계속한다) —
  // 그 뒤 끝난 실행을 첫 거절로 실패 처리하면 다 한 작업이 「실패」로 보인다. 멈춰야 할 거절이면 워커가 done 없이 끝난다.
  if (checkpointError && !stale && !done) throw checkpointError;
  if (done) rememberGameLooks(request.projectKey, done.project);
  if (done && options.returnIncompleteResult) return done;
  if (done?.interiorCompletion?.length) throw new PiAgentClientError(`실내 미완료: ${done.interiorCompletion.length}개 맵에 검사 문제가 남아 완료 처리하지 않았습니다. 실행 기록의 실내 검사 결과를 확인하세요.`);
  if (done?.monsterGameProduction?.issues.length) throw new PiAgentClientError('전체 몬스터 게임 제작 미완료: ' + done.monsterGameProduction.issues.join(' '));
  if (done?.gameSystemProduction?.issues.length) throw new PiAgentClientError('게임 시스템 제작 미완료: ' + done.gameSystemProduction.issues.join(' '));
  if (done?.openingProduction?.issues.length) throw new PiAgentClientError('오프닝 제작 미완료: ' + done.openingProduction.issues.join(' '));
  if (done) return done;
  if (stale) {
    throw new PiAgentClientError(`워커에서 ${Math.round((Date.now() - lastLineAt) / 1000)}초 동안 신호가 없어 연결을 끊었습니다. 워커가 응답하지 않습니다 — 다시 시도하고, 반복되면 개발 서버 콘솔의 [oh-my-pi-worker] 줄을 봐 주세요.`);
  }
  throw new PiAgentClientError(lastError ?? "Pi 에이전트가 결과를 돌려주지 않았습니다");
}

function slimForAck(project: Project, keys: readonly PiCheckpointHeavyKey[], tilesetIds: readonly string[]): Project {
  const slim = slimCheckpointProject(project, keys);
  if (!tilesetIds.length || keys.includes("tilesets")) return slim;
  const skip = new Set(tilesetIds);
  return { ...slim, tilesets: Object.fromEntries(Object.entries(project.tilesets).filter(([id]) => !skip.has(id))) as Project["tilesets"] };
}

function restoreDone(done: PiAgentDoneEvent, requestProject: PiAgentRequest["project"]): PiAgentDoneEvent {
  const { unchangedKeys, ...rest } = done;
  const { unchangedTilesetIds, ...body } = rest;
  return { ...body, project: restoreCheckpointProject(requestProject, done.project, unchangedKeys, unchangedTilesetIds) };
}


