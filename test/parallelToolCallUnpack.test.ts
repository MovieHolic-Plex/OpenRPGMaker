// test/parallelToolCallUnpack.test.ts
// OpenAI / Codex 계열의 내부 병렬 래퍼(`multi_tool_use.parallel` / `parallel`) 언팩,
// 잘못된 `parallel` 호출의 명확한 거절 안내, 그리고 workPlan 없는 턴의 unknown-tool 반복 차단 계약.
import { afterEach, describe, expect, it, vi } from "vitest";
import { fixedDeclarer } from "./intentFixture";
import {
  expandOpenAiToolCalls,
  expandPiContentParallelToolCalls,
  isParallelWrapperToolName,
  makeUnpackedCallId,
  stripToolRecipientPrefix,
  unpackParallelToolUses,
} from "@/ai/parallelToolCallUnpack";
import { AssistantSession } from "@/ai/assistantSession";
import type { ChatFn, ChatMessage } from "@/ai/llmClient";
import { unknownToolText } from "@/ai/v2/tools/toolExposure";
import { runTool } from "@/editor/tools";
import { createBlankProject } from "@/project/defaults";

const CONFIG = {
  authMode: "apiKey" as const,
  baseUrl: "https://example.invalid/v1",
  model: "gpt-6.2-sol",
  liteModel: "gpt-6.2-sol",
  apiKey: "sk-test",
  maxToolCalls: 12,
  maxTokens: 4096,
  agentMode: "chat" as const,
};

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("parallelToolCallUnpack 순수 헬퍼", () => {
  it("multi_tool_use.parallel 및 namespace 없는 parallel 래퍼 이름을 식별한다", () => {
    expect(isParallelWrapperToolName("multi_tool_use.parallel")).toBe(true);
    expect(isParallelWrapperToolName("multi_tool_use:parallel")).toBe(true);
    expect(isParallelWrapperToolName("parallel")).toBe(true);
    expect(isParallelWrapperToolName("parallel", "multi_tool_use")).toBe(true);
    expect(isParallelWrapperToolName("parallel", "other_ns")).toBe(false);
    expect(isParallelWrapperToolName("get_opening")).toBe(false);
  });

  it("recipient_name 의 네임스페이스 접두를 제거한다", () => {
    expect(stripToolRecipientPrefix("functions.get_opening")).toBe("get_opening");
    expect(stripToolRecipientPrefix("functions:edit_opening")).toBe("edit_opening");
    expect(stripToolRecipientPrefix("default_api.list_opening_media")).toBe("list_opening_media");
    expect(stripToolRecipientPrefix("tools/get_project_summary")).toBe("get_project_summary");
    expect(stripToolRecipientPrefix("get_opening")).toBe("get_opening");
  });

  it("유효한 tool_uses 배열을 개별 툴 호출로 언팩한다", () => {
    const uses = unpackParallelToolUses({
      tool_uses: [
        { recipient_name: "functions.get_opening", parameters: {} },
        { recipient_name: "functions.list_opening_media", parameters: '{"kind":"image"}' },
        { name: "get_project_summary" },
      ],
    });
    expect(uses).toEqual([
      { name: "get_opening", arguments: {} },
      { name: "list_opening_media", arguments: { kind: "image" } },
      { name: "get_project_summary", arguments: {} },
    ]);
  });

  it("컷신 parallel 비트({beats:[...]})나 빈 객체, 중첩 parallel 은 언팩하지 않고 null 을 반환한다", () => {
    expect(unpackParallelToolUses({ beats: [{ kind: "flash" }] })).toBeNull();
    expect(unpackParallelToolUses({})).toBeNull();
    expect(unpackParallelToolUses({ tool_uses: [] })).toBeNull();
    expect(unpackParallelToolUses({ tool_uses: [{ recipient_name: "multi_tool_use.parallel", parameters: {} }] })).toBeNull();
    expect(unpackParallelToolUses({ tool_uses: [{ recipient_name: "functions.get_opening", parameters: "{broken" }] })).toBeNull();
  });

  it("makeUnpackedCallId 는 |fc_* 접미를 떼고 64자 이하 유일 id 를 만든다", () => {
    const used = new Set<string>();
    const longParent = `call_${"a".repeat(70)}|fc_12345`;
    const id0 = makeUnpackedCallId(longParent, 0, used);
    const id1 = makeUnpackedCallId(longParent, 1, used);
    expect(id0).not.toContain("|");
    expect(id1).not.toContain("|");
    expect(id0.length).toBeLessThanOrEqual(64);
    expect(id1.length).toBeLessThanOrEqual(64);
    expect(id0).not.toBe(id1);
  });

  it("expandOpenAiToolCalls 는 parallel 래퍼를 제자리에서 펼치고 형제 호출 id 도 보존한다", () => {
    const expanded = expandOpenAiToolCalls([
      {
        id: "call_p|fc_1",
        type: "function",
        function: {
          name: "parallel",
          arguments: JSON.stringify({
            tool_uses: [
              { recipient_name: "functions.get_opening", parameters: {} },
              { recipient_name: "functions.list_opening_media", parameters: { kind: "music" } },
            ],
          }),
        },
      },
      {
        id: "call_direct",
        type: "function",
        function: { name: "get_project_summary", arguments: "{}" },
      },
    ]);
    expect(expanded.map((c) => c.function.name)).toEqual(["get_opening", "list_opening_media", "get_project_summary"]);
    expect(expanded.map((c) => c.id)).toEqual(["call_p_0", "call_p_1", "call_direct"]);
    expect(JSON.parse(expanded[1]!.function.arguments)).toEqual({ kind: "music" });
  });

  it("expandPiContentParallelToolCalls 는 pi-agent-core content 블록을 제자리에서 언팩한다", () => {
    const content: unknown[] = [
      { type: "text", text: "확인합니다." },
      {
        type: "toolCall",
        id: "call_x|fc_9",
        name: "parallel",
        namespace: "multi_tool_use",
        arguments: {
          tool_uses: [
            { recipient_name: "functions.get_opening", parameters: {} },
            { recipient_name: "functions.recommend_bgm", parameters: { scene: "title" } },
          ],
        },
      },
    ];
    expect(expandPiContentParallelToolCalls(content)).toBe(true);
    expect(content).toEqual([
      { type: "text", text: "확인합니다." },
      { type: "toolCall", id: "call_x_0", name: "get_opening", arguments: {} },
      { type: "toolCall", id: "call_x_1", name: "recommend_bgm", arguments: { scene: "title" } },
    ]);
  });
});

describe("llmClient 스트리밍·비스트리밍 parallel 언팩", () => {
  it("비스트리밍 응답의 multi_tool_use.parallel 을 개별 툴 호출로 펼친다", async () => {
    const { chatCompletion } = await import("@/ai/llmClient");
    const body = {
      choices: [
        {
          message: {
            role: "assistant",
            content: null,
            tool_calls: [
              {
                id: "call_batch|fc_2",
                type: "function",
                function: {
                  name: "multi_tool_use.parallel",
                  arguments: JSON.stringify({
                    tool_uses: [
                      { recipient_name: "functions.get_opening", parameters: {} },
                      { recipient_name: "functions.list_opening_media", parameters: { kind: "image" } },
                    ],
                  }),
                },
              },
            ],
          },
          finish_reason: "tool_calls",
        },
      ],
    };
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify(body), { status: 200, headers: { "content-type": "application/json" } })));

    const result = await chatCompletion(CONFIG, { messages: [{ role: "user", content: "오프닝 확인" }], stream: false });

    expect((result.message.tool_calls ?? []).map((c) => c.function.name)).toEqual(["get_opening", "list_opening_media"]);
    expect((result.message.tool_calls ?? []).map((c) => c.id)).toEqual(["call_batch_0", "call_batch_1"]);
  });

  it("스트리밍 SSE 응답의 parallel 래퍼도 개별 툴 호출로 펼친다", async () => {
    const { chatCompletion } = await import("@/ai/llmClient");
    const argsJson = JSON.stringify({
      tool_uses: [
        { recipient_name: "functions.get_opening", parameters: {} },
        { recipient_name: "functions.get_project_summary", parameters: {} },
      ],
    });
    const encoder = new TextEncoder();
    const chunks = [
      `data: ${JSON.stringify({ choices: [{ delta: { tool_calls: [{ index: 0, id: "call_sse", function: { name: "parallel", arguments: argsJson.slice(0, 25) } }] } }] })}\n\n`,
      `data: ${JSON.stringify({ choices: [{ delta: { tool_calls: [{ index: 0, function: { arguments: argsJson.slice(25) } }] } }] })}\n\n`,
      `data: ${JSON.stringify({ choices: [{ finish_reason: "tool_calls", delta: {} }] })}\n\n`,
      "data: [DONE]\n\n",
    ];
    let i = 0;
    const stream = new ReadableStream<Uint8Array>({
      pull(controller) {
        if (i < chunks.length) controller.enqueue(encoder.encode(chunks[i++]!));
        else controller.close();
      },
    });
    vi.stubGlobal("fetch", vi.fn(async () => new Response(stream, { status: 200, headers: { "content-type": "text/event-stream" } })));

    const result = await chatCompletion(CONFIG, { messages: [{ role: "user", content: "오프닝 확인" }], stream: true });

    expect((result.message.tool_calls ?? []).map((c) => c.function.name)).toEqual(["get_opening", "get_project_summary"]);
  });
});

describe("toolRunner / v2 unknownToolText 의 parallel 거절 안내", () => {
  it("언팩 불가한 parallel 호출은 알 수 없는 툴 요약 + 직접 호출 안내를 돌려준다", () => {
    const project = createBlankProject();
    const res = runTool({ project }, "parallel", { beats: [] });
    expect(res.ok).toBe(false);
    expect(res.summary).toBe("알 수 없는 툴: parallel");
    expect(res.issues?.[0]?.code).toBe("unknown-tool");
    expect(res.issues?.[0]?.message).toContain("개별 tool_call");
  });

  it("v2 unknownToolText 도 parallel 호출에 래퍼 금지 안내를 돌려준다", () => {
    const text = unknownToolText("parallel", new Map());
    expect(text).toContain("Do not call a \"parallel\"");
  });
});

describe("AssistantSession: parallel 언팩 및 알 수 없는 툴 반복 차단", () => {
  it("모델이 parallel({tool_uses}) 를 보내면 개별 툴로 풀어 실행하고 알 수 없는 툴 에러를 내지 않는다", async () => {
    const project = createBlankProject();
    const seenToolMessages: ChatMessage[] = [];
    let round = 0;
    const chat: ChatFn = async (_cfg, req) => {
      round += 1;
      if (round === 1) {
        return {
          message: {
            role: "assistant",
            content: null,
            tool_calls: [
              {
                id: "call_wrap|fc_10",
                type: "function",
                function: {
                  name: "parallel",
                  arguments: JSON.stringify({
                    tool_uses: [
                      { recipient_name: "functions.get_opening", parameters: { reason: "오프닝 확인" } },
                      { recipient_name: "functions.get_project_summary", parameters: { reason: "프로젝트 요약" } },
                    ],
                  }),
                },
              },
            ],
          },
          finishReason: "tool_calls",
        };
      }
      seenToolMessages.push(...req.messages.filter((m) => m.role === "tool"));
      return {
        message: { role: "assistant", content: "오프닝 상태를 확인했습니다." },
        finishReason: "stop",
      };
    };

    const session = new AssistantSession(project, {
      config: { ...CONFIG, maxToolCalls: 6 },
      chat,
      declareIntent: fixedDeclarer({ mode: "question", needsPlan: false }),
    });

    const result = await session.sendUserMessage("오프닝 개선좀\n\n[컨텍스트] 에디터 전체 요청 · 현재 화면: 데이터베이스 DB 탭 오프닝", () => {}, undefined, {
      instruction: "오프닝 개선좀",
    });

    expect(result.stoppedReason).toBe("final");
    expect(seenToolMessages.map((m) => m.name)).toEqual(["get_opening", "get_project_summary"]);
    expect(seenToolMessages.map((m) => m.tool_call_id)).toEqual(["call_wrap_0", "call_wrap_1"]);
    const toolAudits = session.getAuditEntries().filter((entry) => entry.kind === "tool");
    expect(toolAudits.map((entry) => entry.name)).toEqual(["get_opening", "get_project_summary"]);
    expect(toolAudits.every((entry) => entry.ok)).toBe(true);
  }, 30_000);

  it("workPlan 없는 턴에서 언팩 불가한 parallel 호출이 반복되면 3회 후 즉시 중단한다", async () => {
    const project = createBlankProject();
    let rounds = 0;
    const chat: ChatFn = async () => {
      rounds += 1;
      return {
        message: {
          role: "assistant",
          content: null,
          tool_calls: [
            {
              id: `call_bad_${rounds}`,
              type: "function",
              function: { name: "parallel", arguments: JSON.stringify({ beats: [{ kind: "flash" }] }) },
            },
          ],
        },
        finishReason: "tool_calls",
      };
    };

    const session = new AssistantSession(project, {
      config: { ...CONFIG, maxToolCalls: 12 },
      chat,
      declareIntent: fixedDeclarer({ mode: "question", needsPlan: false }),
    });

    const result = await session.sendUserMessage("오프닝 개선좀", () => {}, undefined, {
      instruction: "오프닝 개선좀",
    });

    expect(rounds).toBe(3);
    expect(result.stoppedReason).toBe("final");
    expect(result.assistantText).toContain("parallel");
    expect(session.getRunOutcome().execution).toBe("blocked");
    const stalledAudit = session.getAuditEntries().find((e) => e.kind === "status" && e.text.includes("unknown-tool-stalled"));
    expect(stalledAudit).toBeDefined();
  }, 30_000);
});
