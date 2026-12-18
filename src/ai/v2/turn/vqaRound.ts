// 화면 검수 한 판 — 검수자 후보를 차례로 부르고(runVqaRound), 결함을 장부와 할 일에 맞춘다(vqaStep · mapVqaStep). 2026-11-11 리팩토링 R3: runAssistantV2 에서 옮겼다.
import {
  changedVisualMapIds,
  reviewVqaRound,
  vqaReviewerCandidates,
  vqaClean,
  vqaClassify,
  vqaDefectLine,
  vqaFixBrief,
  vqaReviewerLabel,
  VQA_MAX_ROUNDS,
  VQA_ROUND_CAP,
  vqaBlockers,
  vqaLedgerLine,
  type VqaDefect,
  type VqaFocusRegion,
  type VqaRound,
  type VqaScope,
  type VqaShotPlanOptions,
} from "../judge/vqa";
import { clearMapVqaLedger, closeVqaUnchanged, handCarriedBlockers, noteVqaRound, recordMapVqaLedger } from "./vqaItems";
import { familyOfProviderId, isArgonVisionModel } from "../../assistantRoles";
import { runBaseOf, type PiAssistantV2Env } from "../shared/env";
import { projectFingerprint } from "../loop/continuation";
import type { TodoItem } from "../todo/types";
import type { TurnContext } from "./context";

export interface MapVqaOutcome {
  readonly ran: boolean;
  readonly repairPrompt?: string;
  readonly blockers: readonly VqaDefect[];
  readonly polish: readonly VqaDefect[];
  readonly outside: readonly VqaDefect[];
  readonly problem?: string;
  readonly round?: VqaRound;
  readonly skipped?: boolean;
}

/** vqaStep = ⑥ 전체 게임 화면 검수 · mapVqaStep = 단일/영역 맵 변경 뒤 사진 촬영 적대적 VQA. */
export function turnVqa(turn: TurnContext) {
  const { io, store, state, vqaRounds, vqaBook } = turn;
  let lastMapVqaFingerprint: string | undefined;
  const runVqaRound = async (
    env: PiAssistantV2Env,
    options?: { readonly scope?: VqaScope; readonly shotOptions?: VqaShotPlanOptions; readonly maxRounds?: number },
  ): Promise<VqaRound> => {
    const scope = options?.scope ?? "wholeGame";
    const missingRenderer = scope === "mapsOnly" ? !env.render : (!env.render && !env.renderArt);
    if (missingRenderer) {
      // 그림 경로가 없는 실행(편집기 렌더 브로커 없음): 검수자를 부르지 않고 «검수 못 함» 판 하나를 남긴다.
      const round: VqaRound = { round: vqaRounds.length + 1, shots: [], defects: [], ms: 0, reviewer: "-", problem: "그림 경로 없음(편집기 렌더 연결 없음) — 화면 검수를 하지 못함" };
      vqaRounds.push(round);
      env.emit({ type: "execution_status", name: "v2.vqa", ok: false, summary: `화면 검수 못 함 — ${round.problem}`, data: round });
      return round;
    }
    // 검수자 후보(다른 계열 먼저, 같은 계열은 맨 뒤 — «같은 계열 검수»). 한 후보가 답하지 못하면(호출 실패·빈 답·JSON 없음) 같은 그림을 다음 후보에게.
    state.vqaCandidates ??= vqaReviewerCandidates({
      main: { provider: env.request.provider, model: env.request.model ?? "" },
      ...(env.request.roleModels?.vision ? { vision: env.request.roleModels.vision } : {}),
      ...(env.request.assistantRoles?.advisor && env.request.assistantRoles.advisor !== "off" ? { advisor: env.request.assistantRoles.advisor } : {}),
      keyed: env.keyedProviders ?? new Set([env.request.provider]),
      // 사용자 지정 엔드포인트(openai-compat:*)는 계정 이름으로 계열을 모른다 — 그 계정에 실린 모델 이름으로 가린다(8318 Argon → gemini).
      familyOf: (id) => familyOfProviderId(id, [env.request.roleModels?.vision, env.request.assistantRoles?.advisor === "off" ? undefined : env.request.assistantRoles?.advisor, { provider: env.request.provider, model: env.request.model ?? "" }]
        .filter((slot): slot is { provider: string; model: string } => Boolean(slot && slot.provider === id)).map((slot) => slot.model)),
    });
    const t0 = Date.now();
    const { shots, failed } = await io.captureVqaShots(env, options?.shotOptions);
    const tried: string[] = [];
    let round: VqaRound | undefined;
    let reviewer = "-";
    const maxRounds = options?.maxRounds ?? VQA_MAX_ROUNDS;
    for (const [index, pick] of state.vqaCandidates.entries()) {
      if (index < state.vqaCandidateIndex) continue;
      // 단일/영역 맵 VQA(mapsOnly)는 20판 실측상 medium 이 high 와 정확도 동점·속도 ~40% 단축(단 Argon 은 high 만 그림을 본다).
      const effectivePick = scope === "mapsOnly" && pick.effort === "high" && !isArgonVisionModel(pick.model)
        ? { ...pick, effort: "medium" as const }
        : pick;
      reviewer = vqaReviewerLabel(effectivePick);
      // 주 모델이 검수자일 때도 roleChat 으로 부른다 — Argon 이면 그림을 보는 high 별칭으로 가야 한다(sideChat 은 주 모델 강도 그대로).
      const chat = env.roleChat ? (messages: readonly unknown[], signal?: AbortSignal) => env.roleChat!(effectivePick, messages, signal) : env.sideChat;
      round = await reviewVqaRound({
        task: env.request.task,
        shots,
        round: vqaRounds.length + 1,
        previous: vqaRounds.at(-1)?.defects ?? vqaBook.filter((f) => !f.gone).slice(-12).map((f) => ({ ...f.defect, what: f.lastWhat })),
        chat,
        reviewer,
        scope,
        maxRounds,
        ...(env.signal ? { signal: env.signal } : {}),
      });
      if (!round.problem || !shots.length) { state.vqaCandidateIndex = index; break; }
      tried.push(`${reviewer}: ${round.problem}`);
      env.emit({ type: "execution_status", name: "v2.vqa.reviewer_fallback", ok: false, summary: `화면 검수자 ${reviewer} 가 답하지 못함(${round.problem}) — 다음 검수자로`, data: { reviewer, problem: round.problem } });
      state.vqaCandidateIndex = index + 1;
    }
    if (state.vqaCandidateIndex >= state.vqaCandidates.length) state.vqaCandidateIndex = 0;
    if (!round) round = { round: vqaRounds.length + 1, shots: [], defects: [], ms: 0, reviewer: "-", problem: "검수자 후보가 없음" };
    else if (round.problem && tried.length > 1) round = { ...round, problem: `검수자 ${tried.length}명 모두 답하지 못함 — ${tried.join(" / ").slice(0, 400)}` };
    const withFailed: VqaRound = failed.length && !round.problem && !shots.length ? { ...round, problem: `그림을 찍지 못함: ${failed.join(", ").slice(0, 400)}` } : round;
    vqaRounds.push(withFailed);
    state.vqaMs += Date.now() - t0;
    const capLabel = options?.maxRounds ?? (withFailed.round > VQA_MAX_ROUNDS ? VQA_ROUND_CAP : VQA_MAX_ROUNDS);
    env.emit({ type: "execution_status", name: "v2.vqa", ok: vqaClean(withFailed), summary: `화면 검수 ${withFailed.round}/${capLabel} · ${withFailed.problem ?? `결함 ${withFailed.defects.length}건${vqaBlockers(withFailed).length ? `(막음 ${vqaBlockers(withFailed).length})` : ""}`} · 그림 ${shots.length}장${failed.length ? ` (못 찍음 ${failed.length}: ${failed.join(" / ").slice(0, 300)})` : ""} · ${reviewer} · ${Math.round((Date.now() - t0) / 1000)}초`,
      data: { ...withFailed, scope, failed } });
    return withFailed;
  };
  /** ⑥ 화면 검수 한 판 — 결함을 장부와 vqa 항목에 맞추고(noteVqaRound), 새로 건넬 항목을 돌려준다. 건넬 것이 없으면 화면 검수는 끝이다. */
  const vqaStep = async (env: PiAssistantV2Env): Promise<TodoItem[]> => {
    const fingerprint = projectFingerprint(env.ctx.project);
    // 앞 판(이 턴) 또는 앞 턴의 마지막 검수 뒤로 프로젝트가 그대로면 같은 그림이다 — 다시 찍지 않는다.
    if (!vqaRounds.at(-1)?.problem && fingerprint && fingerprint === state.vqaReviewedFingerprint) {
      // 앞 턴이 판이 남지 않아 건네지 못한 막음은 같은 그림이니 다시 찍지 않고 지금 건넨다.
      const carried = vqaRounds.length ? { opened: [], offered: [] } : handCarriedBlockers(vqaBook, store, env.ctx.project);
      if (carried.opened.length) {
        env.emit({ type: "execution_status", name: "v2.vqa.carried", ok: false, summary: `앞 턴이 건네지 못한 화면 검수 막음 ${carried.opened.length}건을 할 일로 건넴(다시 찍지 않음 — 앞 턴 검수 뒤로 바뀐 것이 없음)`, data: { items: carried.opened.map((i) => i.id) } });
        state.pendingBrief = vqaFixBrief(env.request.task, env.ctx.project, carried.offered, state.draft);
        state.freshNext = true;
        return carried.opened;
      }
      const left = closeVqaUnchanged(vqaBook, store);
      env.emit({ type: "execution_status", name: "v2.vqa", ok: false, summary: `화면 검수 ${vqaRounds.length + 1}판 건너뜀 — ${vqaRounds.length ? "앞 판" : "앞 턴의 검수"} 뒤로 바뀐 것이 없음(건넨 결함 ${left.length}건 그대로)`, data: { skipped: true, left: left.map((f) => f.key) } });
      state.vqaDone = true; return [];
    }
    state.vqaReviewedFingerprint = fingerprint;
    const round = await runVqaRound(env);
    const out = noteVqaRound(vqaBook, store, round, env.ctx.project);
    for (const f of out.outside) env.emit({ type: "execution_status", name: "v2.vqa.outside", ok: false, summary: vqaLedgerLine(f.defect).slice(0, 600), data: { round: round.round, defect: f.defect } });
    if (out.left.length) env.emit({ type: "execution_status", name: "v2.vqa.stuck", ok: false, summary: `건넨 뒤에도 그대로인 결함 ${out.left.length}건 — 그 항목을 닫는다: ${out.left.map((f) => f.lastWhat).join(" / ").slice(0, 400)}`, data: { round: round.round, stuck: out.left.map((f) => ({ key: f.key, item: f.itemId, what: f.lastWhat })) } });
    if (!out.opened.length) {
      // 검수 못 함·깨끗함·건넬 것 없음·판 상한 — 남은 것은 보고(할 일 표와 장부)로.
      if (!vqaClean(round)) env.emit({ type: "execution_status", name: "v2.vqa", ok: false, summary: `화면 검수 ${round.round}판 뒤 끝 — ${round.problem ?? `남은 결함 ${round.defects.length}건(모델 밖 ${out.outside.length} · 그대로 ${out.left.length})`}` });
      state.vqaDone = true; return [];
    }
    state.pendingBrief = vqaFixBrief(env.request.task, env.ctx.project, out.offered, state.draft);
    state.freshNext = true;
    return out.opened;
  };
  /**
   * 단일 장소·맵 편집·영역 지시 뒤 사진 촬영 적대적 VQA.
   * 실제로 맵 화면이 새로 생기거나 바뀐 턴에만 바뀐 맵(+선택 영역 확대)을 찍어 검수한다.
   * 고칠 수 있는 막음 결함이 있으면 repairCap(기본 1회)까지 직행 보정을 요청한 뒤 다시 찍어 재확인한다.
   */
  const mapVqaStep = async (
    env: PiAssistantV2Env,
    options?: { readonly focusRegion?: VqaFocusRegion; readonly repairCap?: number },
  ): Promise<MapVqaOutcome> => {
    const empty: MapVqaOutcome = { ran: false, blockers: [], polish: [], outside: [] };
    if (state.vqaDone) return empty;
    const changed = changedVisualMapIds(runBaseOf(env), env.ctx.project);
    if (!changed.size) {
      // 보정으로 유일하게 바뀐 맵이 기준선 상태로 복원된 경우: 앞 판의 막음 결함이 최종 보고에 유령처럼 남지 않도록 깨끗한 판으로 대체한다.
      if (vqaRounds.length > 0 && !vqaClean(vqaRounds.at(-1)!)) {
        vqaRounds.push({ round: vqaRounds.length + 1, shots: [], defects: [], ms: 0, reviewer: "reverted-to-baseline" });
        clearMapVqaLedger(vqaBook);
      }
      state.vqaDone = true;
      return empty;
    }
    // 일부 맵(A)이 기준선으로 복원되고 다른 맵(B)만 바뀐 채 남은 경우, A 의 앞 판 결함만 장부에서 정리하고 B 는 유지한다.
    if (vqaRounds.length > 0) {
      clearMapVqaLedger(vqaBook, changed);
    }
    const fingerprint = projectFingerprint(env.ctx.project);
    const prevRound = vqaRounds.at(-1);
    if (prevRound && !prevRound.problem && fingerprint && (fingerprint === lastMapVqaFingerprint || fingerprint === state.vqaReviewedFingerprint)) {
      const outside = prevRound.defects.filter((d) => !vqaClassify(d).fixable);
      const fixable = prevRound.defects.filter((d) => vqaClassify(d).fixable);
      const blockers = fixable.filter((d) => d.severity === "blocker");
      const polish = fixable.filter((d) => d.severity === "polish");
      env.emit({
        type: "execution_status",
        name: "v2.vqa",
        ok: blockers.length === 0,
        summary: `화면 검수 ${vqaRounds.length + 1}판 건너뜀 — 보정 뒤 바뀐 것이 없음(남은 막음 ${blockers.length}건)`,
        data: { skipped: true, scope: "mapsOnly", blockers: blockers.length },
      });
      state.vqaDone = true;
      return { ran: true, skipped: true, blockers, polish, outside, round: prevRound };
    }
    lastMapVqaFingerprint = fingerprint;
    const repairCap = options?.repairCap ?? 2;
    const maxRounds = repairCap + 1;
    const round = await runVqaRound(env, {
      scope: "mapsOnly",
      maxRounds,
      shotOptions: {
        scope: "mapsOnly",
        changedMapIds: changed,
        ...(options?.focusRegion ? { focusRegion: options.focusRegion } : {}),
      },
    });
    if (round.problem) {
      state.vqaDone = true;
      return { ran: true, blockers: [], polish: [], outside: [], problem: round.problem, round };
    }
    recordMapVqaLedger(vqaBook, store, round);
    const outside = round.defects.filter((d) => !vqaClassify(d).fixable);
    const fixable = round.defects.filter((d) => vqaClassify(d).fixable);
    const blockers = fixable.filter((d) => d.severity === "blocker");
    const polish = fixable.filter((d) => d.severity === "polish");
    // 고칠 수 있는 막음 결함이 남아 있으면 reviewedFingerprint 를 저장하지 않는다 — 다음 전체 검수 턴이 이 지문으로 촬영을 건너뛰며 막음을 숨기지 않게 한다.
    if (blockers.length === 0) {
      state.vqaReviewedFingerprint = fingerprint;
    } else {
      state.vqaReviewedFingerprint = undefined;
    }
    for (const d of outside) {
      env.emit({ type: "execution_status", name: "v2.vqa.outside", ok: false, summary: vqaLedgerLine(d).slice(0, 600), data: { round: round.round, defect: d } });
    }
    if (blockers.length > 0 && state.directVqaRepairs < repairCap) {
      state.directVqaRepairs += 1;
      state.reinjections += 1;
      const repairPrompt = [
        `[Map visual QA round ${round.round}/${maxRounds} — reviewer (${round.reviewer}) inspected the actual rendered map screenshot(s) and found ${blockers.length} blocking visual defect(s) (do NOT call todo)] Look at the map with show_map_region/inspect if needed and fix these visual defect(s) directly in one batch (for outdoor maps needing paths, fences, tree borders, or grouped props, prefer read_village_canvas_catalog + lay_village_canvas with mode:"patch" over stamping one prop at a time), then summarize briefly:`,
        ...blockers.slice(0, 6).map((d, i) => vqaDefectLine(d, i, env.ctx.project)),
      ].join("\n");
      return { ran: true, repairPrompt, blockers, polish, outside, round };
    }
    state.vqaDone = true;
    return { ran: true, blockers, polish, outside, round };
  };
  return { vqaStep, mapVqaStep };
}
