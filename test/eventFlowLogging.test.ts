import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createActivityTrace, recordActivityEvent } from "@/ai/activityTrace";
import { latestActivityTrace, retainActivityTrace } from "@/ai/activityTraceArchive";
import { formatActivityTraceText } from "@/ai/activityTraceExport";
import { buildFlowEvent, CLIENT_FLOW_EVENT_PREFIX, FLOW_EVENT_PREFIX, isFlowStatusName } from "@/ai/v2/turn/flowLog";
import { majorActivityKinds } from "@/editor/panels/aiActivityIndex";
import { createWorkspaceLogCopy } from "@/editor/panels/aiWorkspaceLogs";
import { renderAiChatPanel } from "@/editor/panels/aiChatPanel";
import { editorState } from "@/editor/editorState";
import { resetMapEditHistory } from "@/editor/mapEditHistory";
import { createBlankProject } from "@/project/defaults";
import { store } from "@/project/store";
import { findByTestId, installFakeDom, renderWithFakeDom } from "./fakeDom";

describe("event flow logging & one-click log copy", () => {
  it("classifies flow status events as kind='flow' and keeps them out of majorActivityKinds", () => {
    expect(isFlowStatusName("v2.flow.turn.init")).toBe(true);
    expect(isFlowStatusName("flow.client.entry")).toBe(true);
    expect(isFlowStatusName("v2.todo.init")).toBe(false);
    expect(majorActivityKinds.has("flow")).toBe(false);

    let trace = createActivityTrace("상점을 하나 만들어 줘", "proj-flow-1", 1_000);
    trace = recordActivityEvent(trace, buildFlowEvent({
      stage: "client.entry",
      where: "src/editor/panels/aiPiAgentCommand.ts#runPiAgentCommand",
      decision: "dispatch_single",
      summary: "클라이언트 지시 접수",
      why: "단일 실행 경로",
      prompt: "상점을 하나 만들어 줘",
      inputs: { mode: "single" },
    }, CLIENT_FLOW_EVENT_PREFIX), "system", 1_050);
    trace = recordActivityEvent(trace, buildFlowEvent({
      stage: "declare_turn",
      where: "src/ai/v2/turn/declare.ts#execute",
      decision: "declared:edit",
      summary: "요청 선언 완료",
      why: "모델 첫 호출 declare_turn 파싱·적용 완료",
      prompt: "상점을 하나 만들어 줘",
      inputs: { scope: "edit" },
      effect: { newlyLoadedTools: ["make_place"] },
    }, FLOW_EVENT_PREFIX), "agent", 1_500);

    expect(trace.entries).toHaveLength(2);
    expect(trace.entries[0]?.kind).toBe("flow");
    expect(trace.entries[1]?.kind).toBe("flow");

    const text = formatActivityTraceText(trace);
    expect(text).toContain("OPRN Studio · AI Event Flow Trace");
    expect(text).toContain("[1] Flow Decision Path");
    expect(text).toContain("[2] Full Event Timeline");
    expect(text).toContain("src/editor/panels/aiPiAgentCommand.ts#runPiAgentCommand");
    expect(text).toContain("src/ai/v2/turn/declare.ts#execute");
    expect(text).toContain("decision=declared:edit");
    expect(text).toContain("make_place");
  });

  it("exposes latest retained trace immediately in memory for one-click copy", () => {
    const projectId = `proj-mem-${Date.now()}`;
    const trace = recordActivityEvent(
      createActivityTrace("테스트 프롬프트", projectId, 2_000),
      buildFlowEvent({
        stage: "turn.init",
        where: "src/ai/v2/turn/context.ts#createTurnContext",
        decision: "direct_no_todo",
        summary: "직행 턴 시작",
        prompt: "테스트 프롬프트",
      }),
      "agent",
      2_100,
    );
    retainActivityTrace(trace);
    expect(latestActivityTrace(projectId)?.id).toBe(trace.id);
  });

  describe("workspace one-click copy button replaces legacy log drawer", () => {
    let restoreDom: (() => void) | null = null;
    let storage: Map<string, string>;

    beforeEach(() => {
      store.replace(createBlankProject());
      resetMapEditHistory();
      restoreDom = installFakeDom({ window: true });
      storage = new Map();
      Object.defineProperty(globalThis, "localStorage", {
        configurable: true,
        writable: true,
        value: {
          getItem: (key: string) => storage.get(key) ?? null,
          setItem: (key: string, value: string) => void storage.set(key, String(value)),
          removeItem: (key: string) => void storage.delete(key),
          clear: () => storage.clear(),
        },
      });
      const mapId = store.getCurrent().startMapId;
      editorState.set({ currentMapId: mapId, layer: "lower", tool: "paint", selection: null });
    });

    afterEach(() => {
      restoreDom?.();
      restoreDom = null;
      Reflect.deleteProperty(globalThis, "localStorage");
      Reflect.deleteProperty(globalThis, "navigator");
    });

    it("mounts single copy button without legacy drawer elements", () => {
      const panel = renderWithFakeDom(() => renderAiChatPanel());
      expect(findByTestId(panel, "ai-workspace-log-copy")).toBeTruthy();
      expect(findByTestId(panel, "ai-workspace-logs")).toBeNull();
      expect(findByTestId(panel, "ai-workspace-logs-toggle")).toBeNull();
      expect(findByTestId(panel, "ai-workspace-log-scope")).toBeNull();
      expect(findByTestId(panel, "ai-workspace-log-manual")).toBeNull();
    });

    it("copies latest event flow trace directly on click", async () => {
      const writeText = vi.fn(async () => undefined);
      Object.defineProperty(globalThis, "navigator", {
        configurable: true,
        value: { clipboard: { writeText } },
      });
      const projectId = store.getProjectIdentity().id;
      const trace = recordActivityEvent(
        createActivityTrace("여관에 NPC 추가해 줘", projectId, 3_000),
        buildFlowEvent({
          stage: "after_main.branch",
          where: "src/ai/v2/turn/afterMain.ts#afterMain",
          decision: "direct_gate_clean_exit",
          summary: "직행 관문 통과 종료",
          prompt: "여관에 NPC 추가해 줘",
        }),
        "agent",
        3_200,
      );
      retainActivityTrace(trace);

      const logCopy = createWorkspaceLogCopy(() => undefined);
      const ok = await logCopy.copy();
      expect(ok).toBe(true);
      expect(writeText).toHaveBeenCalledTimes(1);
      const copiedText = (writeText.mock.calls[0] as unknown as [string])[0];
      expect(copiedText).toContain("여관에 NPC 추가해 줘");
      expect(copiedText).toContain("direct_gate_clean_exit");
      expect(logCopy.button.dataset.copied).toBe("true");
      logCopy.dispose();
    });
  });
});
