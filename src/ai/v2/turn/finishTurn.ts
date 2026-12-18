// 턴의 끝 — 기계 표로 만든 최종 보고와 실행 요약. 2026-11-11 리팩토링 R3: runAssistantV2 의 꼬리에서 옮겼다.
import type { PiAgentDoneEvent } from "../../piAgent/protocol";
import { buildsWholeGame } from "../request/readers";
import { todoReport } from "../judge/finalReport";
import { databaseChangeReport } from "../judge/sideEffectChecks";
import { vqaSummary } from "../judge/vqa";
import { vqaLedgerLines, vqaUnofferedBlockers } from "./vqaItems";
import { countMaps, RECOMMENDED_MAPS } from "../judge/mapCount";
import { endsAtMvp, smallGame } from "../judge/blueprintScale";
import { MVP_DONE_LINE, mvpNextSteps, nextStepsBlock } from "../../nextSteps";
import { countQuests, RECOMMENDED_QUESTS } from "../judge/questCount";
import type { TurnContext } from "./context";
import { directV2Turn, fastApplyTurn } from "./fastApply";
import type { turnRecheck } from "./recheck";
import { artGapsIn } from "@/project/artGap";
import { emitV2Flow } from "./flowLog";
import { fillDialogueContainer } from "../story/shipLookDefaults";

/** finishTurn = 실행기가 끝난 뒤 한 번 — 기계 확인을 마지막으로 재고 최종 보고(v2.todo.final)와 요약(v2.summary)을 낸다. */
export function turnFinish(turn: TurnContext & Pick<ReturnType<typeof turnRecheck>, "refreshChecks" | "stamp">) {
  const { options, session, store, started, state, preexisting, vqaRounds, vqaBook, autoNotes, leadItems, writeRequest, refreshChecks, stamp } = turn;
  const finishTurn = (done: PiAgentDoneEvent): void => {
    // 최종 보고 — 할 일이 있으면 기계 표로(완료는 열림 0·막힘 0·확인 전부 ✓ 일 때만). 모델 글이 «했다»고 쓴 ✗ 항목은 기계 결과로 고친다.
    let reportBranch = "draft_as_is";
    try {
      const env = state.liveEnv;
      if (env) fillDialogueContainer(env.ctx.project, String(turn.request.task ?? ""));
      const fastRegionNoTodo = fastApplyTurn(turn.request.task, turn.request.project) && !store.items.length;
      const directNoTodo = directV2Turn(turn.request.project, turn.request.task) && !store.items.length;
      if (env && store.items.length) refreshChecks(env, true);
      if (env) stamp(env);
      const left = fastRegionNoTodo ? [] : session.unresolved().filter((o) => o.rounds >= o.cap || !store.items.length);
      const trimHintTail = (p: string): string => {
        for (const marker of [" — dress_room", " — 네가 설계한 방이다"]) {
          const idx = p.indexOf(marker);
          if (idx >= 0) return p.slice(0, idx);
        }
        return p;
      };
      const leftovers = left.flatMap((o) => o.problems.slice(0, 3).map((p) => `${o.name}(${o.mapId}): ${trimHintTail(p).slice(0, 200)}`));
      // 작은 게임(청사진 scale)에는 권장 수 줄을 적지 않는다 — 요청이 청한 크기다(judge/blueprintScale.ts).
      try { if (env && buildsWholeGame(env.ctx.project, env.request.task) && !smallGame(env.ctx.project)) { const { counted } = countMaps(env.ctx.project); if (counted.length < RECOMMENDED_MAPS) autoNotes.push(`세는 맵 ${counted.length}/${RECOMMENDED_MAPS}장(권장) — ${RECOMMENDED_MAPS - counted.length}장 부족(차단 아님)`); } } catch { /* 이 줄이 없어도 최종 보고는 나간다 */ }
      try { if (env && buildsWholeGame(env.ctx.project, env.request.task) && !smallGame(env.ctx.project)) { const n = countQuests(env.ctx.project).counted.length; autoNotes.push(`세는 퀘스트 ${n}/${RECOMMENDED_QUESTS}개${n < RECOMMENDED_QUESTS ? ` — ${RECOMMENDED_QUESTS - n}개 부족` : ""}`); } } catch { /* 이 줄이 없어도 최종 보고는 나간다 */ }
      if (session.fitIncomplete) autoNotes.push(`${session.fitIncomplete} — 게임은 열리지만 첫 관문 승률은 이 요청에서 보정되지 않았다`);
      const vqaLeft = vqaRounds.length ? vqaSummary(vqaRounds) : undefined;
      let dataChanges: string[] = [];
      try { if (env) dataChanges = databaseChangeReport(env.request.project, env.ctx.project, session.stageWrites); } catch { dataChanges = []; }
      if (dataChanges.length) options.onEvent?.({ type: "execution_status", name: "v2.data.changes", ok: true, at: Date.now(), summary: `자료집에서 바뀐 것 ${dataChanges.length}줄`, data: { lines: dataChanges } });
      if (!(options.signal?.aborted) && !session.questions.length && !directNoTodo && (store.items.length || leftovers.length || session.fitIncomplete)) {
        reportBranch = "todo_report";
        const report = todoReport({ store, draft: state.draft, leftovers, missing: [...session.missingArt], autoNotes, preexisting: [...preexisting.values()], dataChanges, ...(state.loopStop ? { loopStop: state.loopStop } : {}), ...(vqaLeft && !vqaLeft.clean ? { vqa: vqaLeft.text } : {}), vqaLedger: vqaLedgerLines(vqaBook, store), vqaUnoffered: vqaUnofferedBlockers(vqaBook, store) });
        options.onEvent?.({ type: "execution_status", name: "v2.todo.final", ok: report.complete, at: Date.now(), summary: `할 일 최종 — ${report.complete ? "완료" : "아직 완료 아님"} · ${store.view(0).split("\n")[0]}${report.receipts.length ? ` · 보고와 다른 것 ${report.receipts.length}` : ""}`, data: { complete: report.complete, receipts: report.receipts, list: store.view(), items: store.items, reinjections: state.reinjections, loopStop: state.loopStop } });
        // 첫 판 MVP 를 지은 턴은 끝에 «다음에 해 볼 것» 2~3개를 붙인다 — 화면이 칩으로 그린다(src/ai/nextSteps.ts).
        const firstVersion = !!env && buildsWholeGame(env.ctx.project, env.request.task) && endsAtMvp(env.ctx.project);
        const shown = firstVersion && env ? `${report.text}\n\n${MVP_DONE_LINE}\n\n${nextStepsBlock(mvpNextSteps(env.ctx.project))}` : report.text;
        if (store.items.length || leftovers.length || !state.draft.trim()) options.onEvent?.({ type: "assistant", text: shown });
      } else if (!(options.signal?.aborted) && !session.questions.length && directNoTodo) {
        reportBranch = "direct_no_todo";
        const complete = state.directClean === true && leftovers.length === 0 && !state.loopStop && !done.stoppedEarly && (done as { ok?: boolean }).ok !== false;
        if (writeRequest()) {
          options.onEvent?.({
            type: "execution_status",
            name: "v2.todo.final",
            ok: complete,
            at: Date.now(),
            summary: complete
              ? (vqaLeft?.clean ? "직접 실행 완료 — 기계 관문 · 화면 VQA 통과" : "직접 실행 완료 — 기계 관문 통과")
              : state.directNoAction
                ? "직접 실행 — 실행된 도구·변경 없음"
                : leftovers.length
                  ? `직접 실행 — 남은 장소 문제 ${leftovers.length}건`
                  : vqaLeft && !vqaLeft.clean
                    ? `직접 실행 — ${vqaLeft.text}`
                    : "직접 실행 — 확인할 것 남음",
            data: { complete, directNoAction: state.directNoAction, receipts: [], list: "", items: [], leftovers, reinjections: state.reinjections, loopStop: state.loopStop, ...(vqaLeft ? { vqa: vqaLeft } : {}) },
          });
        }
        const extraBlocks: string[] = [];
        if (leftovers.length) {
          extraBlocks.push("남은 장소 문제(고치기 상한 도달 — 기계 확인):", ...leftovers.map((l) => `- ${l.slice(0, 400)}`));
        }
        if (vqaLeft && !vqaLeft.clean) {
          if (extraBlocks.length) extraBlocks.push("");
          extraBlocks.push(`화면 VQA 확인(${vqaLeft.text}):`, ...vqaLeft.leftover.slice(0, 6).map((d) => `- [${d.severity === "blocker" ? "막음" : "다듬기"}] ${d.where} — ${d.what}`.slice(0, 400)));
        }
        if (dataChanges.length) {
          if (extraBlocks.length) extraBlocks.push("");
          extraBlocks.push("자료집에서 바뀐 것(요청 시작과 비교 — 기계 확인):", ...dataChanges.map((l) => `- ${l.slice(0, 400)}`));
        }
        if (extraBlocks.length && (state.draft.trim() || leftovers.length || (vqaLeft && !vqaLeft.clean))) {
          options.onEvent?.({
            type: "assistant",
            text: [...(state.draft.trim() ? [state.draft.trim(), ""] : []), ...extraBlocks].join("\n"),
          });
        }
      } else if (!(options.signal?.aborted) && !session.questions.length && dataChanges.length && state.draft.trim()) {
        reportBranch = "data_changes_append";
        // 할 일 없이 자료집만 고친 턴(「적 HP 전부 1.5배」「자료집을 사이버펑크로」)도 기계가 센 변경을 답 끝에 붙인다 — 모델 글만으로는 몇 개를 고치고
        // 몇 묶음을 안 건드렸는지 보이지 않았다(2026-11-16 리뷰 D). 사용자에게만 가는 글이다(모델에게 돌려주지 않는다).
        options.onEvent?.({ type: "assistant", text: [state.draft.trim(), "", "자료집에서 바뀐 것(요청 시작과 비교 — 기계 확인):", ...dataChanges.map((l) => `- ${l.slice(0, 400)}`)].join("\n") });
      }
      emitV2Flow(options.onEvent, {
        stage: "finish",
        where: "src/ai/v2/turn/finishTurn.ts#finishTurn",
        decision: reportBranch,
        summary: `턴 최종 보고(${reportBranch}) · ok=${(done as { ok?: boolean }).ok !== false} · elapsed=${Math.round((Date.now() - started) / 1000)}s`,
        prompt: turn.request.task,
        inputs: {
          aborted: Boolean(options.signal?.aborted),
          stoppedEarly: Boolean(done.stoppedEarly),
          questions: session.questions.length,
          fastRegionNoTodo,
          directNoTodo,
          directClean: state.directClean ?? null,
          declared: state.declared,
          reinjections: state.reinjections,
          loopStop: state.loopStop ?? null,
        },
        effect: {
          elapsedMs: Date.now() - started,
          leftoversCount: leftovers.length,
          dataChangesCount: dataChanges.length,
          autoNotesCount: autoNotes.length,
          autoNotes: autoNotes.slice(0, 8),
          todoCounts: store.counts(),
          draftChars: state.draft.length,
        },
        ok: (done as { ok?: boolean }).ok !== false && !state.loopStop && !state.directNoAction,
      });
    } catch { /* 보고 조립 실패는 실행을 막지 않는다 */ }
    options.onEvent?.({ type: "execution_status", name: "v2.summary", ok: (done as { ok?: boolean }).ok, at: Date.now(), summary: `v2 요약: 할 일 ${store.view(0).split("\n")[0]}·재주입 ${state.reinjections}·갈고리 ${[...session.hooks.counts].map(([k, v]) => `${k}${v}`).join(" ") || "0"}${state.loopStop ? `(멈춤: ${state.loopStop})` : ""}·장소 ${new Set([...session.places.values()]).size}·사람/사건 ${session.content.length}·비평 ${session.criticCalls}회(${Math.round(session.criticMs / 1000)}초)·남은 문제 ${session.unresolved().length}·그림 없음 ${session.missingArt.size}${state.advice ? `·검토 ${state.advice.notes.filter((n) => n.level === "blocker").length}막음(${(state.advice.ms / 1000).toFixed(1)}초)` : ""}${vqaRounds.length ? `·${vqaSummary(vqaRounds).text}(${Math.round(state.vqaMs / 1000)}초)` : ""} · 전체 ${Math.round((Date.now() - started) / 1000)}초`,
      data: { ...(state.leadPlan ? { split: { lead: state.liveEnv?.leadModel, planChars: state.leadPlan.length, reviews: state.leadReviews, leadItems: leadItems.size } } : {}), todo: store.items, reinjections: state.reinjections, loopStop: state.loopStop, hooks: session.hooks.toJSON(), places: [...session.places.keys()], unresolved: session.unresolved(), missingArt: [...session.missingArt], artGaps: artGapsIn(session.missingArt), criticCalls: session.criticCalls, criticMs: session.criticMs, ...(vqaRounds.length ? { vqa: { rounds: vqaRounds.map(({ round, defects, problem, reviewer, ms }) => ({ round, defects, problem, reviewer, ms })), ...vqaSummary(vqaRounds), ms: state.vqaMs, ledger: vqaBook.map(({ key, work, lastRound, lastWhat, itemId, gone }) => ({ key, work, lastRound, what: lastWhat, ...(itemId ? { item: itemId } : {}), ...(gone ? { gone } : {}) })) } } : {}), ...(state.advice ? { advisor: { blockers: state.advice.notes.filter((n) => n.level === "blocker").length, notes: state.advice.notes.length, ms: state.advice.ms, inputChars: state.advice.inputChars } } : {}) } });
  };
  return { finishTurn };
}
