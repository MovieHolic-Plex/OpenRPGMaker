// 한 턴의 정책을 조립한다 — 문맥(context.ts) 위에 이벤트 모으기·화면 검수·기계 확인·재주입·자동 짓기·모델 갈고리·판정자 차례·최종 보고를 얹는다.
// 실행기(scripts/lib/assistantV2Runtime.ts)는 이것을 runPiAgent 에 끼우기만 한다. 2026-11-11 리팩토링 R3.
import type { PiAgentRequest } from "../../piAgent/protocol";
import type { PiAssistantV2Hooks } from "../shared/env";
import { unknownToolText } from "../tools/toolExposure";
import { turnAfterMain } from "./afterMain";
import { turnAutoBuild } from "./autoBuild";
import { createTurnContext, type TurnIo, type TurnOptions } from "./context";
import { turnEvents } from "./events";
import { turnFinish } from "./finishTurn";
import { turnLateTools } from "./lateTools";
import { turnModelHooks } from "./modelHooks";
import { turnRecheck } from "./recheck";
import { turnReinject } from "./reinject";
import { turnVqa } from "./vqaRound";
import { appliedCallKey, withAppliedCall } from "../../piAgent/runResume";

/** store = 이 턴의 할 일 목록(시스템 지시가 읽는다) · onEvent = 실행기 이벤트 모으개 · hooks = runPiAgent 의 v2 갈고리 · finishTurn = 실행이 끝난 뒤 최종 보고. */
export function createV2Turn(request: PiAgentRequest, options: TurnOptions, io: TurnIo) {
  const turn = createTurnContext(request, options, io);
  const { store, state } = turn;
  const { onEvent } = turnEvents(turn);
  const { vqaStep, mapVqaStep } = turnVqa(turn);
  const { refreshChecks, stamp } = turnRecheck(turn);
  const { reinject, newBatch } = turnReinject(turn);
  const { autoBuild, lateBuildPending } = turnAutoBuild(turn);
  const { lateTool } = turnLateTools(turn);
  const { tools, stateCard, firstPromptSuffix, beforeFirstPrompt, keepToolsOn } = turnModelHooks(turn, lateTool);
  const { afterMain } = turnAfterMain({ ...turn, vqaStep, mapVqaStep, refreshChecks, stamp, reinject, newBatch, autoBuild, lateBuildPending, lateTool });
  const { finishTurn } = turnFinish({ ...turn, refreshChecks, stamp });
  const hooks: PiAssistantV2Hooks = {
    tools,
    // 이름으로 바로 부른 호출도 같은 길로 — 묶음 밖 v2 도구는 그 자리에서 지어 싣는다(lateTools.ts).
    lazyTool: lateTool,
    // load_tools 가 목록에 없는 요청(장소만 까는 요청)에는 그 도구를 권하지 않는다 — 관문이 도구를 실은 뒤 «load_tools 로 실어라» 가 나가 모델이 없는 도구를 불렀다(2026-11-12 Haiku prison·mine).
    // 옛 도구로만 풀린 이름도 할 일 감싸개로 — writeTools 에 실제 도구 이름이 남는다(finishGate «하나도 안 바뀜»).
    wrapFallback: (tool) => turn.session.loop.wrapLate?.(tool) ?? tool,
    unknownToolText: (name) => unknownToolText(name, state.exposure?.tools.some((t) => t.name === "load_tools") ? state.exposure.lazy : new Map()),
    callSchema: (name) => state.exposure?.callSchema(name),
    stateCard,
    firstPromptSuffix,
    beforeFirstPrompt,
    // 할 일 고리는 스스로 멈춘다(묶음당 8·진척 없음 2·서명 같음·ask_user). 이 수는 안전 상한일 뿐이다.
    maxRounds: 64,
    keepToolsOn,
    afterMain,
    // 앱 재시작 뒤 이어 하기(src/ai/piAgent/runResume.ts): 적용 호출 키를 그 체크포인트와 같은 프로젝트에 싣는다.
    beforeCheckpoint: (env, call) => {
      if (!state.resume) return;
      if (call && call.name !== "todo") {
        const before = state.resume.dropped ?? 0;
        const next = withAppliedCall(state.resume, { k: appliedCallKey(call.name, call.args), tool: call.name, at: Date.now() });
        if (next !== state.resume) state.resumeDirty = true;
        state.resume = next;
        if ((state.resume.dropped ?? 0) > before && before === 0) env.emit({ type: "execution_status", name: "v2.resume.trimmed", ok: false, summary: `이어 하기 기록이 상한을 넘어 오래된 호출부터 버림 — 앱이 꺼지면 그 호출들은 중복 검사 없이 다시 불릴 수 있다` });
      }
      stamp(env);
    },
    skipAppliedCall: (env, name, args) => {
      // 턴 시간 예산 가드: 모델이 9.5~11.5분 넘게 장식 도트·이미지 생성·반복 테스트를 계속 호출해 15분 타임아웃에 빠지는 사고 방지(rom5-03·rom5-23·rom5-26).
      const softBudgetMs = (() => {
        const raw = typeof process !== "undefined" ? Number(process.env?.OPRN_V2_TURN_BUDGET_MS ?? 630_000) : 630_000;
        return Number.isFinite(raw) && raw > 0 ? raw : 630_000;
      })();
      const elapsed = Date.now() - turn.started;
      const OPTIONAL_HEAVY_TOOLS = new Set([
        "author_pixel_art", "generate_art", "generate_character_appearance", "generate_battle_backdrop",
        "generate_game_over_image", "generate_walk_chip", "run_scene_test", "inspect",
      ]);
      if (elapsed >= Math.max(360_000, softBudgetMs + 30_000) && OPTIONAL_HEAVY_TOOLS.has(name)) {
        env.emit({ type: "execution_status", name: "v2.budget.skip_heavy", ok: true, summary: `턴 시간 예산(${Math.round(elapsed / 1000)}초) — 선택 장식/검사 도구(${name}) 생략하고 마감 유도` });
        return `[Turn time budget notice: ${Math.round(elapsed / 1000)}s elapsed] Skip optional decorative/heavy tool "${name}" now. Finish any essential story/ending wiring immediately and end your turn with a concise summary so autoBuild can finalize cleanly before the timeout.`;
      }
      if (elapsed >= softBudgetMs + 120_000 && !new Set(["todo", "define_ending", "declare_story_flag", "upsert_event", "patch_event_page"]).has(name)) {
        env.emit({ type: "execution_status", name: "v2.budget.wrap", ok: true, summary: `턴 마감 임박(${Math.round(elapsed / 1000)}초) — 추가 도구(${name}) 중단하고 즉시 마감` });
        return `[Turn time budget reached: ${Math.round(elapsed / 1000)}s elapsed] Stop calling tools now and reply with your concise completion summary immediately so deterministic finalization runs before the turn deadline.`;
      }
      if (!state.resumeSkip.size || !state.resumeSkip.delete(appliedCallKey(name, args))) return undefined;
      env.emit({ type: "execution_status", name: "v2.resume.skip", ok: true, summary: `이어 하기 — ${name} 는 앞 실행에서 이미 적용돼 다시 하지 않음` });
      return `Already applied: the run interrupted by the app restart made this exact ${name} call and its result is in the project now, so it was not run again. Check the project and move on to the next open item.`;
    },
  };
  return { store, onEvent, hooks, finishTurn };
}
