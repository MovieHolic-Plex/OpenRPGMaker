// 모델이 멈출 때마다 도는 판정자 차례 — ① 기계 확인 다시 ② 재주입 ③ 끝맺음 자동 짓기 ④ 끝맺음 관문 ⑤ 리드·독립 검토자 ⑥ 화면 검수. 2026-11-11 리팩토링 R3: runAssistantV2 의 afterMain 에서 옮겼다.
import { relookChangedPlaces } from "./relook";
import { loadedSchema } from "../tools/toolExposure";
import { v2BaselineGameKeys, v2GateProblems, type V2GateProblem } from "../judge/finishGate";
import { vqaLedgerLine } from "../judge/vqa";
import { alignCodeClues } from "../story/codeClues";
import { realignEvidencePlaces } from "../story/mysteryEvidencePlaces";
import { reviewKey } from "./carryOver";
import { runBaseOf, type PiAssistantV2Env } from "../shared/env";
import { adviseTurn, scopeAdviceToRequest, advisorSummary, compactToolLog } from "../judge/advisor";
import { prepareDirectGateRepair, splitPreexisting, syncGateItems } from "../judge/gates";
import { syncRoomZoneItems } from "../loop/roomZones";
import { isOpen } from "../loop/todoStore";
import { changedSince, indexProject } from "../loop/refs";
import type { TodoItem } from "../todo/types";
import { leadFixNote, leadReviewMessages, parseLeadReview, SPLIT_LIMITS } from "./split";
import { advisorEnabled, advisorChatOf, timed, timedAsync, safeDiff } from "./support";
import type { TurnContext } from "./context";
import type { turnRecheck } from "./recheck";
import type { turnReinject } from "./reinject";
import type { turnAutoBuild } from "./autoBuild";
import type { turnVqa } from "./vqaRound";
import type { turnLateTools } from "./lateTools";
import { mvpGame } from "../judge/blueprintScale";
import { buildsWholeGame } from "../request/readers";
import { classifyRequest } from "../request/intent";
import { directV2Turn, fastApplyTurn, isFatalFastRegionProblem, noteFastWarnings } from "./fastApply";
import { emitV2Flow } from "./flowLog";
import { fillDialogueContainer } from "../story/shipLookDefaults";
import { changedProjectKeys } from "../../piAgent/protocol";

/** 턴 준비용 메타 도구 — 이것만 호출하고 끝낸 직행 쓰기 턴은 실질 작업(조회·편집)이 0건이다. */
const TURN_SETUP_META_TOOLS: ReadonlySet<string> = new Set(["declare_turn", "load_tools"]);

/** `call_tool{name:"declare_turn"}` 래핑 호출도 실제 내부 도구 이름으로 풀어 본다. */
function effectiveCallName(call: { readonly name: string; readonly args?: unknown }): string {
  if (call.name === "call_tool" && call.args && typeof call.args === "object" && !Array.isArray(call.args)) {
    const inner = (call.args as { name?: unknown }).name;
    if (typeof inner === "string" && inner.trim()) return inner.trim();
  }
  return call.name;
}


/**
 * 새 게임의 첫 초안(MVP) 턴인가 — 시작 저장본에 청사진이 없었고, 이번에 mvp 청사진으로 게임 하나를 짓는다.
 * 초안은 10분 안에 나와야 한다(오너 2026-11-24 «초안이 10분안에는 나왔으면 좋겠군») — 첫 짓기 뒤 다듬기 고리(장면 글 손질·검토자 재검토·화면 재검수)가
 * 첫 MVP 한 판의 절반 넘게 썼다(draft-10min 시간 분해: 몬스터 관문 고리 9바퀴·25분, JRPG 검토·검수 뒤 고치기 차례). 다듬기는 보고에 남기고 다음 요청으로 넘긴다.
 */
function firstDraftTurn(env: PiAssistantV2Env): boolean {
  const start = env.request.project as { gameBlueprint?: unknown } | undefined;
  return !start?.gameBlueprint && mvpGame(env.ctx.project) && buildsWholeGame(env.ctx.project, env.request.task);
}

/** afterMain = 모델이 멈출 때마다 한 번. 돌려주는 글이 있으면 그 글로 같은 대화를 한 차례 더 돌고, 없으면 턴이 끝난다. */
/**
 * 이미 있던 문제의 열쇠는 «이번 실행이 바꾼 것» 의 기준선에서 잰다. 기준선은 체크포인트 ACK 로 남의 맵 변경이 들어오면 굴러가므로
 * (runLedger.ts) 바뀌었을 때만 다시 잰다 — 남이 그 사이 들인 문제를 이 실행의 결함으로 고치게 하지 않는다(2026-11-30 t87u).
 */
function refreshBaselineKeys(env: PiAssistantV2Env, state: { baselineKeys?: Set<string> | undefined; baselineKeysFor?: object | undefined }): void {
  const base = runBaseOf(env);
  if (state.baselineKeys && state.baselineKeysFor === base) return;
  state.baselineKeysFor = base;
  try { state.baselineKeys = v2BaselineGameKeys(base, env.request.task); } catch { state.baselineKeys = new Set(); }
}

export function turnAfterMain(turn: TurnContext & Pick<ReturnType<typeof turnRecheck>, "refreshChecks" | "stamp"> & Pick<ReturnType<typeof turnReinject>, "reinject" | "newBatch"> & Pick<ReturnType<typeof turnAutoBuild>, "autoBuild" | "lateBuildPending"> & Pick<ReturnType<typeof turnVqa>, "vqaStep" | "mapVqaStep"> & Pick<ReturnType<typeof turnLateTools>, "lateTool">) {
  const { session, store, state, started, preexisting, calls, vqaRounds, autoNotes, advisorItems, writeRequest, toolNames, autoTouched, leadItems, vqaStep, mapVqaStep, refreshChecks, stamp, reinject, newBatch, autoBuild, lateBuildPending, lateTool } = turn;
  // 턴 시간 예산(기본 10.5분 = 630s, OPRN_V2_TURN_BUDGET_MS 로 조절 가능): 자동 짓기(③ autoBuild) 완료 뒤
  // 남은 시간이 부족하면 추가 재주입·검토자·VQA 고리를 건너뛰고 정상 마감한다(15분 타임아웃 방지).
  const turnSoftBudgetMs = (() => {
    const raw = typeof process !== "undefined" ? Number(process.env?.OPRN_V2_TURN_BUDGET_MS ?? 630_000) : 630_000;
    return Number.isFinite(raw) && raw > 0 ? raw : 630_000;
  })();
  const elapsedMs = () => Date.now() - started;
  const overSoftBudget = () => elapsedMs() >= turnSoftBudgetMs;
  const nearSoftBudget = () => elapsedMs() >= Math.max(120_000, turnSoftBudgetMs - 120_000);
  // 끝맺음 관문이 고치는 법으로 이른 도구를 모델의 도구 목록에 올린다 — 묶음 밖 도구는 만들어 넣고(lateTools.ts), 묶음에 있지만 아직 안 실은 도구는 선언한다(모델은 목록에 없는 도구를 «없다» 고 읽었다).
  const shown = new Set<string>();
  const addRepairTool = (env: PiAssistantV2Env, name: string): "loaded" | "ready" | undefined => {
    const exposure = state.exposure;
    if (!exposure) return toolNames.has(name) ? "ready" : undefined;
    if (shown.has(name) || exposure.tools.some((t) => t.name === name)) return "ready";
    const tool = lateTool(name);
    if (!tool) return undefined;
    shown.add(name);
    env.declareTool?.(tool);
    return "loaded";
  };
  // 목록 고정(call_tool) 고리에는 load_tools 가 없는 요청도 있다(장소만 까는 요청) — 실은 도구의 매개변수를 재주입 글에 바로 싣는다.
  const repairToolNote = (env: PiAssistantV2Env, names: readonly string[]): string => {
    if (!names.length) return "";
    const head = ` The tool(s) these fixes need were added for you: ${names.join(", ")}`;
    if (env.declareTool && env.lazyToolsVia !== "call_tool") return `${head} — they are in your tool list from your next call.`;
    const shapes = names.map((n) => state.exposure?.lazy.get(n)).filter((t): t is NonNullable<typeof t> => !!t);
    return `${head} — your tool list does not change; run them with call_tool{name:"<tool>", args:{…}} using these parameters:\n${shapes.map(loadedSchema).join("\n")}`;
  };
  let afterMainRound = 0;
  const afterMain = async (env: PiAssistantV2Env) => {
    state.liveEnv = env;
    fillDialogueContainer(env.ctx.project, String(env.request.task ?? ""));
    afterMainRound += 1;
    if (store.initialized && store.openCount() > 0) state.textStops += 1;
    const flowBranch = (decision: string, summary: string, extra: { why?: string; inputs?: unknown; effect?: unknown; ok?: boolean } = {}) => {
      emitV2Flow(env.emit, {
        stage: "after_main.branch",
        where: "src/ai/v2/turn/afterMain.ts#afterMain",
        decision,
        summary: `round ${afterMainRound} · ${summary}`,
        prompt: env.request.task,
        ...extra,
      });
    };
    try {
      const fastRegion = fastApplyTurn(env.request.task, env.request.project);
      const direct = directV2Turn(env.request.project, env.request.task);
      emitV2Flow(env.emit, {
        stage: "after_main.enter",
        where: "src/ai/v2/turn/afterMain.ts#afterMain",
        decision: `round_${afterMainRound}`,
        summary: `afterMain 진입(${afterMainRound}회차) · fastRegion=${fastRegion} direct=${direct} declared=${state.declared} calls=${calls.length} openTodo=${store.openCount()}`,
        prompt: env.request.task,
        inputs: {
          round: afterMainRound,
          fastRegion,
          direct,
          writeRequest: writeRequest(),
          declared: state.declared,
          callsCount: calls.length,
          writeCalls: session.loop.writeCalls,
          todoInitialized: store.initialized,
          todoCounts: store.counts(),
          autoBuilt: state.autoBuilt,
          directRepairs: state.directRepairs,
          noTodoKicks: state.noTodoKicks,
          reinjections: state.reinjections,
          loopStop: state.loopStop ?? null,
          questions: session.questions.length,
          vqaDone: state.vqaDone,
          advisorRuns: state.advisorRuns,
        },
      });
      // 무-Todo 직행 턴은 todo 없이 바로 도구를 부른다 — 턴 준비 메타 도구(declare_turn·load_tools)만 호출하거나
      // 조회만 하고 쓰기·변경 없이 멈췄을 때 1회 재촉한다(실패한 호출·call_tool 메타 래핑은 실질 실행으로 치지 않는다).
      const hasProjectDataChange = (): boolean => {
        try { return changedProjectKeys(runBaseOf(env), env.ctx.project).some((k) => k !== "assistantTodo"); }
        catch { return false; }
      };
      const okSubstantiveCallCount = calls.filter((c) => c.ok && !TURN_SETUP_META_TOOLS.has(effectiveCallName(c))).length;
      const hasWriteAction = session.loop.writeCalls > 0 || hasProjectDataChange();
      const hasSubstantiveAction = okSubstantiveCallCount > 0 || hasWriteAction;
      if (direct && !store.initialized) {
        if (writeRequest() && !hasWriteAction && !session.questions.length && state.noTodoKicks < 1) {
          state.noTodoKicks += 1;
          if (okSubstantiveCallCount === 0) env.requireToolNextTurn?.();
          env.emit({
            type: "execution_status",
            name: "v2.no_tool",
            ok: false,
            summary: okSubstantiveCallCount === 0
              ? "직행 턴에 실질 도구 호출 없이 멈춤 — 직접 실행 재요청(1/1)"
              : "직행 턴에 조회만 하고 변경 없이 멈춤 — 직접 편집 확인 재요청(1/1)",
          });
          flowBranch("reinject_no_tool", okSubstantiveCallCount === 0 ? "직행 턴 무실행 멈춤 → 1회 재요청" : "직행 턴 조회만 수행·무변경 멈춤 → 1회 재요청", {
            why: `writeRequest=true, okSubstantiveCalls=${okSubstantiveCallCount}, writeCalls=${session.loop.writeCalls}, totalCalls=${calls.length}, direct=true`,
            ok: false,
          });
          return okSubstantiveCallCount === 0
            ? "[No project tool ran] Only turn setup ran — nothing was inspected or changed yet. The editor already serialized any conflicting map runs and gave you exclusive access to the latest project snapshot, so do not wait for other workers. Inspect the target map if needed and call the needed editing or building tool directly now (do not write tool calls as plain text; call ask_user only if a genuine user decision is required)."
            : "[No edit applied yet] You inspected the project but made no changes yet. The editor already serialized any conflicting map runs and gave you exclusive access to the latest project snapshot — do not wait for another worker. Apply the requested edit directly now, or if the project already satisfies the request or cannot be edited, reply concisely explaining why.";
        }
      } else if (writeRequest() && !store.initialized && state.noTodoKicks < 2) {
        // 쓰기 요청인데 할 일 목록이 끝내 안 생겼다 — 도구를 하나도 안 부르고 글로 끝낸 것이다. 2026-11-01 cheap r5 flash:
        // 첫 답에 todo 호출을 ```tool_call``` 글 묶음으로 «써» 놓고 멈춰 아무것도 안 지은 채 끝났다(목록이 없으니 재주입도 없었다).
        state.noTodoKicks += 1;
        env.requireToolNextTurn?.("todo");
        env.emit({ type: "execution_status", name: "v2.no_todo", ok: false, summary: `할 일 목록 없이 멈춤 — 실제 todo 호출을 다시 요청(${state.noTodoKicks}/2)` });
        flowBranch("reinject_no_todo", `전체 턴 todo 미초기화 멈춤 → 재요청(${state.noTodoKicks}/2)`, { why: "writeRequest=true, store.initialized=false", ok: false });
        return "[No tool ran] Nothing was built: your todo list does not exist yet. A tool call written as text (for example a ```tool_call``` block or a JSON object in your reply) is NOT executed. Make the real `todo` tool call now (op \"init\" with the items), then build with the tools.";
      }
      // 번호 자물쇠 ↔ 단서 대사는 모델이 멈출 때마다 다시 맞춘다 — 끝맺음(code-clues 단계)은 한 번만 돌아, 그 뒤 모델이 대사·자물쇠를 고치면
      // 어긋난 채 출하됐다(2026-10-31 meb1 terra 방탈출: 서랍 «4816» · 탈출문 정답 5937 → 엔딩 불가).
      const codes = timed("alignCodeClues", () => alignCodeClues(env.ctx.project));
      if (codes.notes.length) {
        env.ctx.project = codes.project;
        await env.checkpoint("align_code_clues");
        env.emit({ type: "execution_status", name: "v2.code_clues", ok: true, summary: `번호·단서 대사 다시 맞춤: ${codes.notes.join(" / ").slice(0, 300)}` });
        autoNotes.push(`번호 자물쇠를 단서 대사에 다시 맞춤: ${codes.notes.join(" / ").slice(0, 300)}`);
      }
      // 증거 물건 칸의 자리 말도 같다 — 모델이 칸을 옮기면 귀띔·진술·지목 대사가 옛 자리를 가리켰다(2026-10-31 mef3 terra 추리).
      const places = timed("realignEvidencePlaces", () => realignEvidencePlaces(env.ctx.project));
      if (places.notes.length) {
        env.ctx.project = places.project;
        await env.checkpoint("align_evidence_places");
        env.emit({ type: "execution_status", name: "v2.evidence_places", ok: true, summary: places.notes.join(" / ").slice(0, 300) });
        autoNotes.push(`증거 자리 대사를 지금 칸에 다시 맞춤: ${places.notes.join(" / ").slice(0, 300)}`);
      }
      refreshChecks(env);
      // 끝맺음 뒤에 청사진이 처음 생겼거나 다시 끊겼으면 지금 짓는다.
      if (state.autoBuilt && lateBuildPending(env)) {
        const late = await autoBuild(env);
        if (late) { autoNotes.push(late); env.emit({ type: "execution_status", name: "v2.blueprint.late", ok: true, summary: "끝맺음 뒤에 생긴 청사진을 함수가 지었다" }); refreshChecks(env); }
      }
      // ② 열린 항목 — 재주입. 단, 이미 턴 시간 예산(overSoftBudget)에 닿았으면 재주입 대신 곧장 ③ 자동 짓기(applyShipDefaults/uiLook)로 내려가 결정적 마감을 보장한다(JRPG R5 menuUiStyle:null 회귀 방지).
      if (!state.loopStop && !overSoftBudget() && store.openCount()) {
        const prompt = reinject(env);
        if (prompt) {
          flowBranch("reinject_open_todos", `열린 할 일 ${store.openCount()}건 재주입`);
          return prompt;
        }
      }
      if (session.questions.length) {
        flowBranch("exit_for_user_questions", `사용자 질문 ${session.questions.length}건 대기로 턴 종료`, { inputs: { questions: session.questions.length } });
        return undefined;
      }
      // ③ 끝맺음 자동 짓기(결정적 — 고리가 멈췄어도 돈다). 청사진이 없는 영역 직행 턴은 건너뛴다.
      if (!state.autoBuilt && !(fastRegion && !env.ctx.project.gameBlueprint)) {
        state.autoBuilt = true;
        const note = await timedAsync("autoBuild", () => autoBuild(env));
        if (note) autoNotes.push(note);
        flowBranch("auto_build_ran", note ? `자동 짓기 실행 · ${note.slice(0, 140)}` : "자동 짓기 실행(추가 변경 없음)", { effect: { note: note ?? null } });
        refreshChecks(env);
        if (!state.loopStop && !overSoftBudget() && store.openCount()) {
          const prompt = reinject(env, "[Items reopened by the machine check after the function finish]");
          if (prompt) {
            flowBranch("reinject_after_autobuild", `자동 짓기 후 재검사로 열린 할 일 ${store.openCount()}건 재주입`);
            return prompt;
          }
        }
      }
      if (state.autoBuilt && overSoftBudget()) {
        const sec = Math.round(elapsedMs() / 1000);
        let unseenCount = 0;
        try {
          const unseen = v2GateProblems(session, env).problems.filter((p) => !store.items.some((i) => i.content.includes(p.text.slice(0, 60))));
          unseenCount = unseen.length;
          if (unseen.length) {
            autoNotes.push(`끝맺음 관문이 본 미해결 문제 ${unseen.length}건(시간 예산 도달로 추가 모델 라운드 생략): ${unseen.slice(0, 5).map((p) => p.text.slice(0, 140)).join(" / ")}`);
          }
        } catch { /* 관문 계산 실패는 보고를 막지 않는다 */ }
        env.emit({ type: "execution_status", name: "v2.budget.finish", ok: unseenCount === 0, summary: `턴 시간 예산 도달(${sec}초) — 자동 마감 완료${unseenCount ? ` · 미해결 관문 ${unseenCount}건` : ""}` });
        autoNotes.push(`턴 시간 예산(${sec}초) 도달로 추가 재주입·후속 검수를 생략하고 현재 완성본으로 마감함`);
        flowBranch("budget_clean_exit", `시간 예산(${sec}초) 도달 → 자동 마감 후 종료${unseenCount ? ` (미해결 관문 ${unseenCount}건)` : ""}`, { inputs: { elapsedSec: sec, budgetSec: Math.round(turnSoftBudgetMs / 1000), todoCounts: store.counts() }, effect: { unseenGateProblems: unseenCount }, ok: unseenCount === 0 });
        return undefined;
      }
      if (state.loopStop) {
        // 고리가 멈추면 관문·검토자·화면 검수를 돌리지 않는다(모델을 더 부르지 않는다). 그래도 관문이 본 문제는 최종 보고에 싣는다 —
        // 싣지 않으면 «엔딩을 부르는 이벤트가 없다» 같은 출하 차단이 조용히 빠진 채 «막힘 N» 만 남는다.
        let unseenCount = 0;
        try {
          const unseen = v2GateProblems(session, env).problems.filter((p) => !store.items.some((i) => i.content.includes(p.text.slice(0, 60))));
          unseenCount = unseen.length;
          if (unseen.length) autoNotes.push(`끝맺음 관문이 본 문제 ${unseen.length}건(고리가 멈춰 고치지 못함): ${unseen.slice(0, 5).map((p) => p.text.slice(0, 140)).join(" / ")}`);
        } catch { /* 관문 계산 실패는 보고를 막지 않는다 */ }
        flowBranch("exit_loop_stop", `고리 멈춤으로 종료 — ${state.loopStop}`, { why: state.loopStop, effect: { unseenGateProblems: unseenCount }, ok: false });
        return undefined;
      }
      // 영역 지시(편집 중 지시): 치명적 플레이 불가 결함은 최대 1회 보정하고, 맵 화면이 바뀌었으면 실제 1배 사진(영역 확대 + 바뀐/새 맵)을 찍어 적대적 VQA 를 돈다.
      if (fastRegion) {
        refreshBaselineKeys(env, state);
        let fastIndex; try { fastIndex = indexProject(env.ctx.project); } catch { fastIndex = undefined; }
        const problems = timed("v2GateProblems", () => v2GateProblems(session, env)).problems;
        const current = splitPreexisting(problems, state.baselineKeys, store.baseline, fastIndex, autoTouched).current;
        const fatal = current.filter(isFatalFastRegionProblem);
        if (fatal.length > 0 && state.directRepairs < 1) {
          const prepared = prepareDirectGateRepair(fatal, toolNames, (name) => addRepairTool(env, name));
          if (prepared.fixable.length > 0) {
            state.directRepairs += 1;
            state.reinjections += 1;
            const toolNote = repairToolNote(env, prepared.loaded);
            env.emit({ type: "execution_status", name: "v2.fast.repair", ok: false, summary: `영역 직행 치명적 플레이 결함 ${prepared.fixable.length}건 — 1회 보정 요청`, data: { count: prepared.fixable.length, loaded: prepared.loaded } });
            flowBranch("fast_region_repair", `영역 직행 치명 결함 ${prepared.fixable.length}건 → 1회 보정 재주입`, {
              inputs: { totalProblems: problems.length, current: current.length, fatal: fatal.map((p) => p.key) },
              effect: { fixable: prepared.fixable.map((p) => p.key), loadedTools: prepared.loaded },
              ok: false,
            });
            env.requireToolNextTurn?.();
            return [
              `[Region playability check — 1 repair pass (do NOT call todo)] Fix these ${prepared.fixable.length} play-blocking issue(s) directly in one batch, then summarize briefly:${toolNote}`,
              ...prepared.fixable.slice(0, 6).map((p, i) => `${i + 1}. ${(p.en ?? p.text).slice(0, 360)}`),
            ].join("\n");
          }
        }
        const vqa = await timedAsync("mapVqa", () => mapVqaStep(env, { ...(env.request.region ? { focusRegion: env.request.region } : {}) }));
        if (vqa.repairPrompt) {
          env.emit({ type: "execution_status", name: "v2.fast.vqa_repair", ok: false, summary: `영역 화면 VQA 막음 ${vqa.blockers.length}건 — 1회 시각 보정 요청`, data: { count: vqa.blockers.length, round: vqa.round?.round, reviewer: vqa.round?.reviewer } });
          flowBranch("fast_region_vqa_repair", `영역 화면 VQA 막음 ${vqa.blockers.length}건 → 1회 시각 보정 재주입`, {
            inputs: { round: vqa.round?.round ?? null, reviewer: vqa.round?.reviewer ?? null },
            effect: { blockers: vqa.blockers.map((d) => ({ where: d.where, what: d.what.slice(0, 140) })) },
            ok: false,
          });
          env.requireToolNextTurn?.();
          return vqa.repairPrompt;
        }
        const vqaWarnings: V2GateProblem[] = [...vqa.blockers, ...vqa.polish].map((d, idx) => ({
          key: `vqa:${d.target?.kind ?? "map"}:${d.target?.ref ?? "-"}:${idx}`,
          source: "critic",
          text: `[화면 VQA ${d.severity === "blocker" ? "막음" : "다듬기"}] ${d.where} — ${d.what}`,
        }));
        for (const d of vqa.outside) autoNotes.push(vqaLedgerLine(d));
        if (vqa.problem) autoNotes.push(`화면 VQA 미완료: ${vqa.problem}`);
        const noAction = writeRequest() && !hasSubstantiveAction;
        if (noAction) {
          state.directNoAction = true;
          state.directClean = false;
          flowBranch("fast_region_no_action_exit", "영역 직행 쓰기 요청이 실질 도구 호출·변경 없이 종료", {
            why: `writeRequest=true, okSubstantiveCalls=0, totalCalls=${calls.length}, noTodoKicks=${state.noTodoKicks}`,
            inputs: { totalProblems: problems.length, okSubstantiveCalls: okSubstantiveCallCount },
            effect: { directClean: false, directNoAction: true },
            ok: false,
          });
          return undefined;
        }
        state.directNoAction = false;
        state.directClean = fatal.length === 0 && vqa.blockers.length === 0;
        noteFastWarnings(env, [...current, ...vqaWarnings], autoNotes);
        flowBranch("fast_region_exit", `영역 직행 종료 · clean=${state.directClean} · warnings=${current.length + vqaWarnings.length} · vqaRan=${vqa.ran}`, {
          inputs: { totalProblems: problems.length, current: current.map((p) => p.key), fatal: fatal.map((p) => p.key), directRepairs: state.directRepairs, directVqaRepairs: state.directVqaRepairs, vqaRounds: vqaRounds.length, okSubstantiveCalls: okSubstantiveCallCount },
          effect: { directClean: state.directClean, directNoAction: false, vqaBlockers: vqa.blockers.length, vqaPolish: vqa.polish.length, vqaProblem: vqa.problem ?? null },
          ok: state.directClean,
        });
        return undefined;
      }
      // 비-게임전체 일반 요청(edit·audio·place·question)의 무-Todo 직행 경로:
      // 결정론적 관문(v2GateProblems) 검사·보정 뒤, 맵 화면이 실제로 바뀌었으면 1배 사진을 찍어 적대적 VQA 를 돈다.
      if (direct && !store.initialized) {
        if (!writeRequest() && session.loop.writeCalls === 0) {
          state.directClean = true;
          flowBranch("direct_readonly_exit", "읽기 전용 직행 턴(쓰기 0건) → 관문 없이 즉시 종료", { why: "writeRequest=false && writeCalls=0" });
          return undefined;
        }
        if (session.places.size > 0) {
          for (const note of await timedAsync("relook", () => relookChangedPlaces(env, session))) env.emit({ type: "execution_status", name: "v2.relook", ok: true, summary: note });
        }
        refreshBaselineKeys(env, state);
        let directIndex; try { directIndex = indexProject(env.ctx.project); } catch { directIndex = undefined; }
        const gate = timed("v2GateProblems", () => v2GateProblems(session, env));
        const split = splitPreexisting(gate.problems, state.baselineKeys, store.baseline, directIndex, autoTouched);
        for (const p of split.preexisting) if (!preexisting.has(p.key)) {
          preexisting.set(p.key, p.text);
          env.emit({ type: "execution_status", name: "v2.gate.preexisting", ok: true, summary: `기존 결함(시작 저장본에 있었음 — 완료를 막지 않음): ${p.text.slice(0, 160)}` });
        }
        const intent = classifyRequest(env.request.task, env.ctx.project);
        const asksScene = intent.topics.includes("scene") || intent.topics.includes("opening") || intent.topics.includes("flashback");
        const relevant = intent.editOnly && !asksScene ? split.current.filter((p) => !p.key.startsWith("scene:")) : split.current;
        const prepared = prepareDirectGateRepair(relevant, toolNames, (name) => addRepairTool(env, name));
        const leftoverProblems = gate.leftovers.map((text, idx) => ({ key: `leftover:${idx}`, source: "gate" as const, text }));
        if (prepared.unfixable.length) {
          autoNotes.push(`이 요청에서 고칠 수 없는 지적 ${prepared.unfixable.length}건(완료를 막지 않음): ${prepared.unfixable.map((p) => p.text.slice(0, 120)).join(" / ")}`);
        }
        if (prepared.fixable.length && state.directRepairs < 1) {
          state.directRepairs += 1;
          state.reinjections += 1;
          const toolNote = repairToolNote(env, prepared.loaded);
          env.emit({ type: "execution_status", name: "v2.direct.repair", ok: false, summary: `직행 끝맺음 관문 ${prepared.fixable.length}건 — 1회 보정 요청`, data: { count: prepared.fixable.length, loaded: prepared.loaded } });
          flowBranch("direct_gate_repair", `직행 관문 ${prepared.fixable.length}건 → 1회 보정 재주입`, {
            inputs: { totalGate: gate.problems.length, preexisting: split.preexisting.length, relevant: relevant.map((p) => p.key) },
            effect: { fixable: prepared.fixable.map((p) => ({ key: p.key, text: p.text.slice(0, 160) })), loadedTools: prepared.loaded },
            ok: false,
          });
          env.requireToolNextTurn?.();
          return [
            `[Finish check — 1 repair pass (do NOT call todo)] Fix these ${prepared.fixable.length} issue(s) directly in one batch, then summarize briefly:${toolNote}`,
            ...prepared.fixable.slice(0, 8).map((p, i) => `${i + 1}. ${(p.en ?? p.text).slice(0, 360)}`),
          ].join("\n");
        }
        const vqa = await timedAsync("mapVqa", () => mapVqaStep(env, { ...(env.request.region ? { focusRegion: env.request.region } : {}) }));
        if (vqa.repairPrompt) {
          env.emit({ type: "execution_status", name: "v2.direct.vqa_repair", ok: false, summary: `직행 화면 VQA 막음 ${vqa.blockers.length}건 — 1회 시각 보정 요청`, data: { count: vqa.blockers.length, round: vqa.round?.round, reviewer: vqa.round?.reviewer } });
          flowBranch("direct_vqa_repair", `직행 화면 VQA 막음 ${vqa.blockers.length}건 → 1회 시각 보정 재주입`, {
            inputs: { round: vqa.round?.round ?? null, reviewer: vqa.round?.reviewer ?? null },
            effect: { blockers: vqa.blockers.map((d) => ({ where: d.where, what: d.what.slice(0, 140) })) },
            ok: false,
          });
          env.requireToolNextTurn?.();
          return vqa.repairPrompt;
        }
        const vqaWarnings: V2GateProblem[] = [...vqa.blockers, ...vqa.polish].map((d, idx) => ({
          key: `vqa:${d.target?.kind ?? "map"}:${d.target?.ref ?? "-"}:${idx}`,
          source: "critic",
          text: `[화면 VQA ${d.severity === "blocker" ? "막음" : "다듬기"}] ${d.where} — ${d.what}`,
        }));
        for (const d of vqa.outside) autoNotes.push(vqaLedgerLine(d));
        if (vqa.problem) autoNotes.push(`화면 VQA 미완료: ${vqa.problem}`);
        if (!prepared.fixable.length && !vqa.blockers.length) {
          const noAction = writeRequest() && !hasSubstantiveAction;
          if (noAction) {
            state.directNoAction = true;
            state.directClean = false;
            flowBranch("direct_no_action_exit", "직행 쓰기 요청이 실질 도구 호출·변경 없이 종료", {
              why: `writeRequest=true, okSubstantiveCalls=0, totalCalls=${calls.length}, noTodoKicks=${state.noTodoKicks}`,
              inputs: { totalGate: gate.problems.length, editOnly: intent.editOnly, asksScene, okSubstantiveCalls: okSubstantiveCallCount },
              effect: { directClean: false, directNoAction: true, leftovers: leftoverProblems.length },
              ok: false,
            });
            return undefined;
          }
          state.directNoAction = false;
          state.directClean = leftoverProblems.length === 0;
          if (leftoverProblems.length || vqaWarnings.length) noteFastWarnings(env, [...leftoverProblems, ...vqaWarnings], autoNotes);
          flowBranch("direct_gate_clean_exit", `직행 관문${vqa.ran ? "·화면 VQA" : ""} 통과 종료 · clean=${state.directClean} · leftover=${leftoverProblems.length}`, {
            inputs: { totalGate: gate.problems.length, preexisting: split.preexisting.length, current: split.current.map((p) => p.key), relevant: relevant.map((p) => p.key), unfixable: prepared.unfixable.map((p) => p.key), editOnly: intent.editOnly, asksScene, vqaRounds: vqaRounds.length },
            effect: { directClean: state.directClean, leftovers: leftoverProblems.length, vqaRan: vqa.ran, vqaPolish: vqa.polish.length, vqaProblem: vqa.problem ?? null },
          });
          return undefined;
        }
        state.directClean = false;
        noteFastWarnings(env, [...prepared.fixable, ...leftoverProblems, ...vqaWarnings], autoNotes);
        flowBranch("direct_gate_warn_exit", `직행 보정 상한 도달 → 경고 ${prepared.fixable.length + leftoverProblems.length + vqaWarnings.length}건 남기고 종료`, {
          inputs: { directRepairs: state.directRepairs, directVqaRepairs: state.directVqaRepairs, remainingFixable: prepared.fixable.map((p) => p.key), leftovers: leftoverProblems.length, vqaBlockers: vqa.blockers.length },
          ok: false,
        });
        return undefined;
      }
      // ③b 이번 턴에 지은 설계 실내 맵마다 room_zones 항목(구역·초점·갈 이유·반복) — 조수가 안 달았으면 함수가 덧붙인다(roomZones.ts).
      {
        let opened: TodoItem[] = [];
        try { opened = syncRoomZoneItems(store, env.ctx.project, store.baseline ? changedSince(store.baseline, indexProject(env.ctx.project)) : undefined, env.request.task); }
        catch (error) { env.emit({ type: "execution_status", name: "v2.zones.error", ok: false, summary: `실내 구역 항목 맞추기 실패: ${error instanceof Error ? error.message : String(error)}` }); }
        if (opened.length) {
          env.emit({ type: "execution_status", name: "v2.zones.items", ok: false, summary: `실내 구역 확인 ✗ ${opened.length}건을 할 일에 덧붙임`, data: { items: opened.map((i) => ({ id: i.id, content: i.content, check: i.check, refs: i.refs })) } });
          // 칸 배치 자기 검토(layout_review)만 열렸으면 검토 글, 아니면 구조 고치기 글(2026-10-31 bbox-better 자기 검토 단계).
          const reviewOnly = opened.every((i) => i.check?.kind === "layout_review");
          const prompt = newBatch(env, opened, reviewOnly
            ? `[Interior self-review — ${opened.length} interior map(s) laid from your layout. Look at each picture (inspect mapId for the current one) as a player walking in: bare floor areas, zones that do not read as what they are for, odd or illogical placements, blocked or cramped paths, pieces that look wrong in the art, a weak landmark, a boring rectangle. Send review_layout({mapId, problems:["short description with cells"], patch:{remove_objects, add_objects, remove_wall_items, add_wall_items, replace}}) — the patch is applied to your layout exactly and validated (Rejected / Fixed call). Send an empty patch when nothing is wrong. Then done]`
            : `[Interior rooms — ${opened.length} interior map(s) you built do not yet match the structure: laid as your layout (layout_built), self-reviewed (layout_review: review_layout), declared rooms reachable, connections open, stairs and landmarks placed (room_graph), or distinct zones each with a focal part and a reason to go there (room_zones). Fix a laid layout with review_layout or edit_place({patch:{mapId, layoutPatch}}); other rooms with edit_place (zones with x, y, design, landmark; connections), add_event (inspect points) and add_people inside those rooms. Then done; if you cannot, block(reason)]`);
          if (prompt) return prompt;
        }
      }
      // ④-0 비평가가 본 그림이 낡았으면 다시 본다 — 다시 짓지 않는 도구로 고친 것을 못 본 지적이 항목으로 되풀이되지 않게(relook.ts).
      for (const note of await timedAsync("relook", () => relookChangedPlaces(env, session))) env.emit({ type: "execution_status", name: "v2.relook", ok: true, summary: note });
      // ④ 끝맺음 관문 — 남은 문제는 «한 바퀴 더» 글이 아니라 할 일 항목이다.
      const gate = timed("v2GateProblems", () => v2GateProblems(session, env));
      refreshBaselineKeys(env, state);
      let nowIndex; try { nowIndex = indexProject(env.ctx.project); } catch { nowIndex = undefined; }
      const draft = firstDraftTurn(env);
      const split = splitPreexisting(gate.problems, state.baselineKeys, store.baseline, nowIndex, autoTouched);
      // 초안: 장면 글 손질(반복 대사·대사 속 이름·얇은 장면)은 할 일이 아니라 보고로 — 끝맺음의 대사 윤문 단계는 그대로 돈다.
      if (draft) {
        const polish = split.current.filter((p) => p.key.startsWith("scene:"));
        if (polish.length && !state.draftPolishNoted) {
          state.draftPolishNoted = true;
          autoNotes.push(`초안이라 다음에 다듬을 장면 글 ${polish.length}건: ${polish.slice(0, 5).map((p) => p.text.slice(0, 120)).join(" / ")}`);
          env.emit({ type: "execution_status", name: "v2.draft.polish_later", ok: true, summary: `첫 초안 — 장면 글 손질 ${polish.length}건은 할 일 대신 보고로 넘김`, data: { keys: polish.map((p) => p.key) } });
        }
      }
      const current = draft ? split.current.filter((p) => !p.key.startsWith("scene:")) : split.current;
      for (const p of split.preexisting) if (!preexisting.has(p.key)) {
        preexisting.set(p.key, p.text);
        env.emit({ type: "execution_status", name: "v2.gate.preexisting", ok: true, summary: `기존 결함(시작 저장본에 있었음 — 완료를 막지 않음): ${p.text.slice(0, 160)}` });
      }
      const capMapIds = new Set(session.unresolved().filter((o) => o.rounds >= o.cap).map((o) => o.mapId));
      const synced = syncGateItems(store, current, capMapIds, toolNames, (name) => addRepairTool(env, name));
      if (synced.closed.length || synced.capped.length) env.emit({ type: "execution_status", name: "v2.gate.sync", ok: true, summary: `관문 항목 — 사라져 닫음 ${synced.closed.length} · 상한 막힘 ${synced.capped.length}` });
      if (synced.loaded.length) env.emit({ type: "execution_status", name: "v2.gate.tools", ok: true, summary: `관문이 고치는 법으로 이른 도구를 실음: ${synced.loaded.join(", ")}` });
      if (synced.unfixable.length) {
        env.emit({ type: "execution_status", name: "v2.gate.unfixable", ok: false, summary: `고치는 도구가 조수 v2 에 없는 지적 ${synced.unfixable.length}건 — 완료를 막지 않고 보고에 남김` });
        autoNotes.push(`이 요청에서 고칠 수 없는 지적 ${synced.unfixable.length}건(고치는 도구가 조수 v2 에 없다 — 완료를 막지 않음): ${synced.unfixable.map((i) => i.content.slice(0, 120)).join(" / ")}`);
      }
      if (synced.opened.length) {
        env.emit({ type: "execution_status", name: "v2.gate.items", ok: false, summary: `끝맺음 관문이 짚은 것 ${synced.opened.length}건을 할 일에 덧붙임`, data: { items: synced.opened.map((i) => ({ id: i.id, source: i.source, content: i.content })) } });
        flowBranch("finish_gate_reinject", `끝맺음 관문 ${synced.opened.length}건 → 할 일 추가 후 재주입`, {
          inputs: { draft, totalGate: gate.problems.length, preexisting: split.preexisting.length, current: current.length },
          effect: { opened: synced.opened.map((i) => ({ id: i.id, source: i.source })), loadedTools: synced.loaded, unfixable: synced.unfixable.length },
          ok: false,
        });
        const toolNote = repairToolNote(env, synced.loaded);
        const prompt = newBatch(env, synced.opened, `[Finish gate — added ${synced.opened.length} problem(s) found by function checks and critics to the todo list. Fix each and call done, or block(reason) if you cannot.]${toolNote}`);
        if (prompt) return prompt;
        return undefined;
      }
      // ⑤a 리드 검토(나누기 켜짐) — 열린 항목이 없을 때 리드가 계획·할 일 표·변경 요약·보고를 보고 승인하거나 영어 고칠 것을 준다.
      // 고칠 것은 critic 항목(기계 확인·완료 관문 그대로). 처음 한 번 + 그 항목을 닫은 뒤 한 번. 나누기에서는 독립 검토자 대신이다.
      if (env.leadChat && state.leadPlan) {
        const leadOpen = [...leadItems].some((id) => { const i = store.get(id); return i && isOpen(i.status); });
        if (state.leadReviews < SPLIT_LIMITS.reviews && !leadOpen && (state.leadReviews === 0 || leadItems.size > 0)) {
          state.leadReviews += 1;
          const t0 = Date.now();
          let review;
          try {
            review = parseLeadReview(await env.leadChat(leadReviewMessages({ task: env.request.task, plan: state.leadPlan, todo: store.view(40, true), diff: safeDiff(env), toolLog: compactToolLog(calls, SPLIT_LIMITS.toolLog), report: state.draft, round: state.leadReviews }), env.signal));
          } catch (error) {
            if (env.signal?.aborted) throw error;
            review = { approve: true, fixes: [], problem: error instanceof Error ? error.message : String(error) };
          }
          env.emit({ type: "execution_status", name: "v2.split.review", ok: review.approve, summary: `리드 검토 ${state.leadReviews} — ${review.problem ? `답 못 읽음(${review.problem.slice(0, 120)})` : review.approve ? "승인" : `고칠 것 ${review.fixes.length}`} · ${Math.round((Date.now() - t0) / 1000)}초`, data: { ...review, round: state.leadReviews, model: env.leadModel } });
          const opened = store.append(state.leadReviews === 1 ? "리드 검토" : "리드 검토 다시", review.fixes.map((f) => ({ content: f.slice(0, 220), key: reviewKey("lead", f) })), "critic");
          for (const item of opened) leadItems.add(item.id);
          if (opened.length) {
            const prompt = newBatch(env, opened, leadFixNote(opened.length, state.leadReviews));
            if (prompt) return prompt;
            return undefined;
          }
        }
      }
      // ⑤ 독립 검토자 — 보고 초안을 «실제로 바뀐 것»에 대어 본다. 막음만 항목으로(우려·참고는 기록만). 처음 한 번 + 그 항목을 닫은 뒤 한 번.
      // 출하 차단은 ④ 관문만 본다(기존 결함 면제도 거기 하나) — 검토자가 같은 차단을 다시 항목으로 만들지 않는다.
      const advisorOpen = [...advisorItems].some((id) => { const i = store.get(id); return i && isOpen(i.status); });
      if (!nearSoftBudget() && advisorEnabled(env.request) && !(env.leadChat && state.leadPlan) && state.advisorRuns < (draft ? 1 : 2) && !advisorOpen && (state.advisorRuns === 0 || advisorItems.size > 0)) {
        state.advisorRuns += 1;
        const verdict = scopeAdviceToRequest(await adviseTurn({ task: env.request.task, toolLog: compactToolLog(calls), diff: safeDiff(env), report: state.draft }, advisorChatOf(env), env.signal), env.request.task);
        state.advice = state.advice ? { ...verdict, ms: state.advice.ms + verdict.ms, inputChars: state.advice.inputChars + verdict.inputChars } : verdict;
        env.emit({ type: "execution_status", name: state.advisorRuns === 1 ? "v2.advisor" : "v2.advisor.recheck", ok: !verdict.notes.some((n) => n.level === "blocker"), summary: `${state.advisorRuns === 1 ? "" : "다시 검토 — "}${advisorSummary(verdict)} · ${env.advisorModel ?? "주 모델"}`, data: { ...verdict, model: env.advisorModel ?? "main" } });
        const blockers = verdict.notes.filter((n) => n.level === "blocker");
        const opened = store.append(state.advisorRuns === 1 ? "검토자" : "검토자 다시", blockers.map((n) => ({ content: `${n.what}${n.claim ? ` (보고: «${n.claim.slice(0, 60)}»)` : ""}`.slice(0, 220), key: reviewKey("adv", `${n.what}|${n.claim ?? ""}`) })), "critic");
        for (const item of opened) advisorItems.add(item.id);
        if (opened.length) {
          const prompt = newBatch(env, opened, `[Independent reviewer blocked ${opened.length} item(s) — the draft report does not match the actual changes or misses part of the request. Fix them, or block(reason) if you cannot]`);
          if (prompt) return prompt;
          return undefined;
        }
      }
      // ⑥ 화면 검수 — 게임 전체 요청은 전체 화면 검수(vqaStep), 그 밖의 할 일 턴도 맵 화면이 바뀌었으면 사진 촬영 맵 VQA(mapVqaStep).
      // 초안: 화면 검수는 한 판 — 그 판이 건넨 결함을 한 차례 고친 뒤 다시 찍어 검수하지 않는다(남은 것은 보고의 장부로).
      if (draft && vqaRounds.length >= 1) state.vqaDone = true;
      if (!state.vqaDone && nearSoftBudget()) {
        state.vqaDone = true;
        autoNotes.push(`턴 시간 절약(${Math.round(elapsedMs() / 1000)}초 경과)으로 추가 화면 검수 라운드를 생략하고 마감함`);
      }
      if (!state.vqaDone) {
        if (buildsWholeGame(env.ctx.project, env.request.task)) {
          const opened = await vqaStep(env);
          if (opened.length) {
            const r = vqaRounds.at(-1);
            flowBranch("vqa_reinject", `화면 검수 ${opened.length}건 → 할 일 추가 후 재주입`, {
              inputs: { round: r?.round ?? null, reviewer: r?.reviewer ?? null },
              effect: { opened: opened.map((i) => ({ id: i.id, content: i.content.slice(0, 120) })) },
              ok: false,
            });
            const prompt = newBatch(env, opened, `[Screen review ${r ? `round ${r.round} — a reviewer on another model (${r.reviewer})` : "(carried from the previous turn) — a reviewer on another model"} found ${opened.length} defect(s) in the actual rendered images; they were added to the todo list. Look again with inspect, fix each and call done. If the reviewer is wrong about one, drop it with the reason; if you cannot fix one, block it with the reason. Items marked [다듬기] are polish: try once, they do not hold completion]`);
            if (prompt) return prompt;
          }
        } else {
          const vqa = await timedAsync("mapVqa", () => mapVqaStep(env, { ...(env.request.region ? { focusRegion: env.request.region } : {}) }));
          if (vqa.repairPrompt) {
            flowBranch("todo_map_vqa_repair", `할 일 턴 맵 화면 VQA 막음 ${vqa.blockers.length}건 → 시각 보정 재주입`, {
              inputs: { round: vqa.round?.round ?? null, reviewer: vqa.round?.reviewer ?? null },
              effect: { blockers: vqa.blockers.map((d) => ({ where: d.where, what: d.what.slice(0, 140) })) },
              ok: false,
            });
            env.requireToolNextTurn?.();
            return vqa.repairPrompt;
          }
          for (const d of vqa.outside) autoNotes.push(vqaLedgerLine(d));
          if (vqa.problem) autoNotes.push(`화면 VQA 미완료: ${vqa.problem}`);
        }
      }
      flowBranch("clean_exit", "모든 후처리·관문·검토·화면 검수 통과 → 턴 종료", {
        inputs: { draft, todoCounts: store.counts(), advisorRuns: state.advisorRuns, vqaRounds: vqaRounds.length, vqaDone: state.vqaDone },
      });
      return undefined;
    } finally {
      stamp(env);
    }
  };
  return { afterMain };
}
