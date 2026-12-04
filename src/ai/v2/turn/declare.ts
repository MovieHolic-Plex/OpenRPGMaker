// declare_turn — 이 턴의 선언을 받는 도구(첫 호출). 요청 낱말로 범위를 가르던 분류기를 지운 자리(하네스 걷기 §10 1번, openwiki/assistant-v2.md 「요청 의도」).
// 지시문과 도구 목록은 턴 시작(선언 전)에 고정 기본(scope edit 또는 빈 프로젝트의 첫 장소)으로 지어진다. 선언이 오면 여기서:
//   1) 선언을 적는다(request/declaration.ts) — 의도(intent.ts)·카드·검사가 이 선언을 읽는다.
//   2) 선언한 요청의 처음 목록을 다시 재(exposeV2Tools) 빠진 도구를 싣는다(load_tools 와 같은 길).
//   3) 선언으로 새로 든 지식 카드를 결과로 돌려준다(하네스 걷기 3.5 — 카드는 선언을 따라 움직인다).
//   4) scope continue 면 앞 실행의 열린 할 일을 되살린다. 게임 하나면 할 일 고리로 넘어가라고 이른다.
import type { PiToolShape } from "@/ai/piAgent/toolAdapter";
import type { PiAssistantV2Env } from "../shared/env";
import { TURN_DECLARATION_SCHEMA, declareTurn, parseTurnDeclaration } from "../request/declaration";
import { classifyRequest, describeIntent } from "../request/intent";
import { exposeV2Tools } from "../tools/toolExposure";
import { knowledgeCards } from "../prompt/systemPrompt";
import { directV2Turn } from "./fastApply";
import { text } from "../tools/support";
import type { TurnContext } from "./context";
import { cardHeadings, emitV2Flow } from "./flowLog";

const resultText = (r: Awaited<ReturnType<PiToolShape["execute"]>>): string => {
  const raw = (r.content.find((c) => c.type === "text") as { text?: string } | undefined)?.text ?? "";
  try { const o = JSON.parse(raw) as { summary?: string }; return typeof o.summary === "string" ? o.summary : raw; } catch { return raw; }
};

export function turnDeclareTool(turn: Pick<TurnContext, "store" | "state" | "restorePrior">, env: PiAssistantV2Env, lateTool: (name: string) => PiToolShape | undefined): PiToolShape {
  const { store, state } = turn;
  return {
    name: "declare_turn", label: "이번 요청 선언", concurrency: "exclusive",
    description: "Declare what this request is — call this first, once. The tools, knowledge cards and finish checks for this turn follow the declaration; nothing is guessed from the request words. Undeclared means scope edit with a small tool set.",
    parameters: TURN_DECLARATION_SCHEMA as unknown as PiToolShape["parameters"],
    async execute(id, params) {
      const parsed = parseTurnDeclaration(params);
      if (!parsed.turn) {
        emitV2Flow(env.emit, {
          stage: "declare_turn",
          where: "src/ai/v2/turn/declare.ts#execute",
          decision: "rejected_invalid_params",
          summary: `declare_turn 파싱 실패 — ${parsed.warning ?? "scope 누락"}`,
          why: parsed.warning ?? "scope 누락",
          prompt: env.request.task,
          inputs: { rawParams: params },
          ok: false,
        });
        return text({ ok: false, summary: parsed.warning ?? "Pass scope." });
      }
      const task = String(env.request.task ?? "");
      const projectKey = env.request.projectKey ? String(env.request.projectKey) : undefined;
      const options = { model: env.request.model, canGenerateImages: env.canGenerateImages ?? Boolean(env.generateImage) };
      const cards = (): string[] => { try { return knowledgeCards(env.ctx.project, env.ctx.currentMapId, task, projectKey, options); } catch { return []; } };
      const before = new Set(cards());
      declareTurn(task, parsed.turn);
      if (parsed.turn.genre === "monster" || parsed.turn.topics?.some((t) => t === "monsters" || t === "trainer")) {
        (env.ctx as { monsterTurn?: boolean }).monsterTurn = true;
      }
      state.declared = true;
      const intent = classifyRequest(task, env.ctx.project);
      const restored = intent.continuation && turn.restorePrior();
      const added = cards().filter((card) => !before.has(card));
      const whole = !directV2Turn(env.ctx.project, task) && !store.initialized;
      // 선언한 요청의 처음 목록 — 노출 단계를 그 선언으로 다시 잰다. 지금 목록에 없는 것만 싣는다.
      let loaded = "";
      let newlyLoadedTools: string[] = [];
      let plannedTools: string[] = [];
      const all = state.allTools, exposure = state.exposure;
      if (all && exposure) {
        const planned = exposeV2Tools(env, all, { quiet: true });
        plannedTools = planned.tools.map((t) => t.name);
        const have = new Set(exposure.tools.map((t) => t.name));
        const want = [...new Set([...plannedTools, ...(whole || restored ? ["todo"] : [])])].filter((name) => name !== "load_tools" && !have.has(name));
        newlyLoadedTools = want;
        for (const name of want) if (!exposure.lazy.has(name)) lateTool(name);
        const load = exposure.tools.find((t) => t.name === "load_tools");
        if (load && want.length) loaded = resultText(await load.execute(id, { names: want } as never));
      }
      env.emit({ type: "execution_status", name: "v2.request.declared", ok: true, summary: `선언: ${describeIntent(intent)}${added.length ? ` · 카드 ${added.length}장` : ""}`, data: { turn: parsed.turn, wholeGame: intent.wholeGame, editOnly: intent.editOnly, cards: added.length, restored } });
      emitV2Flow(env.emit, {
        stage: "declare_turn",
        where: "src/ai/v2/turn/declare.ts#execute",
        decision: `declared:${intent.scope}`,
        summary: `요청 선언 → ${describeIntent(intent)} · 추가 도구 ${newlyLoadedTools.length}개 · 추가 카드 ${added.length}장`,
        why: parsed.warning ? `선언 수락(경고: ${parsed.warning})` : "모델 첫 호출 declare_turn 파싱·적용 완료",
        prompt: task,
        inputs: { rawParams: params, parsed: parsed.turn, warning: parsed.warning ?? null },
        effect: {
          intent: {
            scope: intent.scope,
            wholeGame: intent.wholeGame,
            editOnly: intent.editOnly,
            continuation: intent.continuation,
            makeGame: intent.makeGame,
            audio: intent.audio,
            topics: intent.topics,
            job: intent.job,
          },
          wholeTodoMode: whole,
          restoredPriorTodo: restored,
          plannedUpFrontTools: plannedTools,
          newlyLoadedTools,
          addedCardHeadings: cardHeadings(added),
          loadSummary: loaded || null,
        },
      });
      const lines = [
        `[Turn declared] ${describeIntent(intent)}.`,
        ...(parsed.warning ? [parsed.warning] : []),
        ...(restored ? [`[Todo carried over from the previous run — do not todo init; continue from the open items]\n${store.view(40, true)}`] : []),
        ...(whole ? ["This is a whole-game turn: work through the todo loop — todo init (the whole request as phased items, a check on each) before any write, then build item by item."] : []),
        ...(loaded ? [loaded] : []),
        ...(added.length ? ["[Knowledge cards for this declaration]", ...added] : []),
      ];
      return { content: [{ type: "text", text: lines.join("\n") }], details: { ok: true, summary: lines[0] } } as Awaited<ReturnType<PiToolShape["execute"]>>;
    },
  } as PiToolShape;
}
