import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { AssistantSession, type TurnResult } from "@/ai/assistantSession";
import { defaultAiConfig } from "@/ai/llmClient";
import { createAiTurnRunner, type AiTurnRunnerDeps } from "@/editor/panels/aiTurnRunner";
import { createAiRegionTaskRunner } from "@/editor/panels/aiRegionTaskRunner";
import { claimComposer } from "@/editor/panels/aiComposerLock";
import type { AiRunSurface } from "@/editor/panels/aiRunSurface";
import type { AiRunSurface } from "@/editor/panels/aiRunSurface";
import { agentBlueprintForMap, clearAgentBlueprint, getAgentBlueprintState, syncAgentBlueprintWithSpec } from "@/editor/agentBlueprint";
import { appendAgentGhostPreviewForToolCall, clearAgentGhostPreview, getAgentGhostPreviewState, setAgentGhostRunningTool, replaceAgentGhostPreviewFromProjectDiff, getAgentGhostDraftMap } from "@/editor/agentGhostPreview";
import { getPendingRegionApply, setPendingRegionApply } from "@/editor/regionTask/pendingRegionApply";
import { createSharedTilesetBlankProject } from "./support/sharedBlankProject";
import { store } from "@/project/store";
import { editorState } from "@/editor/editorState";
import { installFakeDom } from "./fakeDom";

const observed = vi.hoisted(() => ({ activity: vi.fn(async () => ({})), gate: vi.fn() }));
vi.mock("@/ai/activityLog", async (original) => ({
  ...await original<typeof import("@/ai/activityLog")>(), recordAiActivity: observed.activity,
}));
vi.mock("@/ai/preferenceSignals", () => ({ observeTurn: () => ({}), shouldDistillPreferences: () => false }));
vi.mock("@/editor/ui/aiGateModal", () => ({ showAiGateNotice: observed.gate }));

const spec = {
  mapId: "map_blank_start", title: "plan",
  assets: [{ id: "house", kind: "house", x: 4, y: 4, w: 6, h: 5 }],
};
let restoreDom: (() => void) | undefined;
beforeEach(() => {
  restoreDom = installFakeDom();
  clearAgentBlueprint(); clearAgentGhostPreview(); observed.activity.mockClear();
  store._setPersistenceStateForTest({ loaded: false, remotePersistenceEnabled: false, disabledReason: null });
  store.replace(createSharedTilesetBlankProject());
});
afterEach(() => {
  getPendingRegionApply()?.discard();
  clearAgentBlueprint(); clearAgentGhostPreview(); restoreDom?.(); vi.restoreAllMocks();
});

function setup() {
  const session = new AssistantSession(store.getCurrent(), { config: defaultAiConfig() });
  vi.spyOn(session, "getActiveSpec").mockReturnValue(spec);
  const audit = session.getAuditEntries();
  const log = document.createElement("div");
  const appendBubble = (_role: unknown, text: string) => {
    const bubble = document.createElement("div"); bubble.textContent = text; log.append(bubble); return bubble;
  };
  const surface = {
    panel: document.createElement("div"), log, sendButton: document.createElement("button"),
    controller: { session, auditHistory: [] }, turnBusy: false, disposed: false, collapsed: false,
    conversationId: "cleanup", conversationScope: "cleanup-scope", appendBubble,
    setStatus: vi.fn(), expandForAiWork: vi.fn(), beginTurnProgress: vi.fn(), endTurnProgress: vi.fn(),
    refreshAbortButton: vi.fn(), persistConversation: vi.fn(), notifyIfObscuredByTestPlay: vi.fn(), drainPendingSends: vi.fn(),
    // tool_call 이벤트는 활동 줄을 닫는다(AiRunSurface.completeLiveActivity) — 스텁이 없으면 턴이 「오류」로 끝난다.
    startLiveActivity: vi.fn(), completeLiveActivity: vi.fn(), closeToolActivity: vi.fn(), scheduleCollapseAfterAiWork: vi.fn(),
  } as unknown as AiRunSurface;
  const deps = {
    surface, applyingProposal: false, projectIdentityId: "cleanup", workPlanSurfaceState: null,
    applyProposal: vi.fn<AiTurnRunnerDeps["applyProposal"]>(async () => "applied"),
    beginWorkPlanTurn: vi.fn(), showAcceptance: vi.fn(),
    noteNoChanges: vi.fn(), settleWorkPlanTurn: vi.fn(), refreshWorkPlanSurface: vi.fn(), showWorkPlan: vi.fn(),
    noteWorkPlanActivity: vi.fn(), appendMilestoneFeedLine: vi.fn(), appendTileThumbs: vi.fn(), appendTileGrid: vi.fn(),
    appendAiDocument: vi.fn(), hasPendingQuestion: () => false, openAiSettings: vi.fn(), renderQuickReplies: vi.fn(), refreshContextMeter: vi.fn(),
  } satisfies AiTurnRunnerDeps;
  return { session, audit, surface, deps, runner: createAiTurnRunner(deps) };
}

describe("assistant owner-turn presentation cleanup", () => {
  it.each(["final", "aborted"] as const)("keeps a later human selection after highlight cleanup on %s", async ending => {
    const h = setup();
    const selection = { mapId: spec.mapId, x: 1, y: 2, width: 3, height: 2 };
    await h.runner.executeTurn(h.session, "inspect", async onEvent => {
      onEvent({ type: "tool_call", name: "highlight_map_region", args: { mapId: spec.mapId, x: 4, y: 4, w: 2, h: 2 }, result: { ok: true, summary: "highlight", data: { mapId: spec.mapId, x: 4, y: 4, w: 2, h: 2 } } });
      editorState.set({ selection });
      return { assistantText: "answer", proposedCalls: [], stoppedReason: ending };
    }, { composerMode: "ask" });
    expect(editorState.get().selection).toEqual(selection);
    editorState.set({ selection: null });
  });

  it.each(["final", "error", "aborted", "throw", "abort-throw"] as const)("retires visible planning on %s without changing retained data", async (ending) => {
    const h = setup();
    const before = store.getCurrent();
    const regionDraft = structuredClone(before);
    regionDraft.maps[spec.mapId].lowerTiles[0] += 1;
    const regionPreviews = replaceAgentGhostPreviewFromProjectDiff(before, regionDraft);
    expect(regionPreviews.length).toBeGreaterThan(0);
    const onDiscard = vi.fn();
    const pending = setPendingRegionApply({
      baseProject: before, clippedProject: regionDraft, mapId: spec.mapId,
      region: { x: 0, y: 0, width: 2, height: 2 }, changedCells: 0, changedEvents: 0,
      instruction: "independent region approval", getCurrentProject: () => store.getCurrent(),
      onApply: vi.fn(), onDiscard, onSettle: vi.fn(),
    });
    const visibleCounts: number[] = [];
    const onSettled = vi.fn();
    await h.runner.executeTurn(h.session, "inspect", async (onEvent) => {
      visibleCounts.push(agentBlueprintForMap(getAgentBlueprintState(), spec.mapId).length);
      appendAgentGhostPreviewForToolCall(before, "fill_region", { mapId: spec.mapId, rect: { x: 4, y: 4, w: 6, h: 5 } });
      setAgentGhostRunningTool("fill_region");
      onEvent({ type: "assistant_message", content: "retained answer" });
      if (ending === "abort-throw") h.surface.activeAbortController?.abort();
      if (ending === "throw" || ending === "abort-throw") throw new Error("scripted transport failure");
      return { assistantText: "retained answer", proposedCalls: [], stoppedReason: ending };
    }, { composerMode: "ask", onSettled });
    const expectedError = ending === "throw" ? "scripted transport failure"
      : ending === "error" ? "조수 실행에 실패했습니다."
      : ending === "final" ? undefined : "사용자가 중단했습니다.";
    expect(onSettled).toHaveBeenCalledExactlyOnceWith(expectedError);
    expect(h.surface.turnBusy).toBe(false);
    expect(getAgentBlueprintState().entries).toHaveLength(0);
    expect(getAgentGhostPreviewState()).toMatchObject({ previews: regionPreviews, runningToolName: "" });
    expect(getAgentGhostDraftMap(spec.mapId)).toBe(regionDraft.maps[spec.mapId]);
    expect(h.session.getActiveSpec()).toBe(spec);
    expect(h.session.getAuditEntries()).toEqual(h.audit);
    expect(store.getCurrent()).toBe(before);
    expect(getPendingRegionApply()).toBe(pending);
    expect(pending.settled).toBe(false);
    expect(onDiscard).not.toHaveBeenCalled();
    expect(h.surface.log.textContent).toContain("retained answer");
    expect(h.deps.applyProposal).not.toHaveBeenCalled();
    expect(observed.activity).toHaveBeenLastCalledWith(expect.objectContaining({ result: expect.objectContaining({ appliedCalls: 0 }) }));
    await h.runner.executeTurn(h.session, "follow-up", async () => {
      visibleCounts.push(agentBlueprintForMap(getAgentBlueprintState(), spec.mapId).length);
      return { assistantText: "follow-up answer", proposedCalls: [], stoppedReason: "final" };
    }, { composerMode: "ask" });
    expect(getAgentBlueprintState().entries).toHaveLength(0);
    expect(visibleCounts).toEqual([1, 0]);
  });

  it.each(["final", "error", "aborted", "throw", "abort-throw"] as const)("clears the owner ghost on %s when no region approval owns it", async (ending) => {
    const h = setup();
    await h.runner.executeTurn(h.session, "ghost", async () => {
      setAgentGhostRunningTool("fill_region");
      if (ending === "abort-throw") h.surface.activeAbortController?.abort();
      if (ending === "throw" || ending === "abort-throw") throw new Error("scripted failure");
      return { assistantText: "answer", proposedCalls: [], stoppedReason: ending };
    }, { composerMode: "ask" });
    expect(getAgentGhostPreviewState()).toMatchObject({ previews: [], runningToolName: "" });
    expect(getAgentGhostDraftMap(spec.mapId)).toBeUndefined();
  });

  it.each(["applied", "rejected"] as const)("retires after an %s proposal without altering outcome accounting", async (outcome) => {
    const h = setup();
    h.deps.applyProposal.mockResolvedValue(outcome);
    const proof = vi.spyOn(h.session, "proveAppliedRevision");
    const approvedIdentity = JSON.stringify(h.session.getProposedProject());
    vi.spyOn(h.session, "isDraftReviewApproved").mockImplementation((project = h.session.getProposedProject()) =>
      JSON.stringify(project) === approvedIdentity
    );
    const result: TurnResult = {
      assistantText: "answer", stoppedReason: "final",
      review: { status: "approved", revision: 1, summary: "Fixture review", findings: [] },
      proposedCalls: [{ name: "set_title_screen", args: { title: "title" }, destructive: false, summary: "title", result: { ok: true, summary: "title" } }],
    };
    await h.runner.executeTurn(h.session, "title", async () => result, { composerMode: "do" });
    expect(getAgentBlueprintState().entries).toHaveLength(0);
    expect(h.deps.applyProposal).toHaveBeenCalledWith(result.proposedCalls, expect.anything());
    expect(proof).toHaveBeenCalledTimes(outcome === "applied" ? 1 : 0);
    if (outcome === "applied") expect(proof).toHaveBeenCalledWith(expect.any(Function), expect.any(AbortSignal));
    expect(observed.activity).toHaveBeenLastCalledWith(expect.objectContaining({ result: expect.objectContaining({ appliedCalls: outcome === "applied" ? 1 : 0 }) }));
  });

  it("retires an Ask owner without applying executor-supplied proposals", async () => {
    const h = setup();
    const before = structuredClone(store.getCurrent());
    const proof = vi.spyOn(h.session, "proveAppliedRevision");
    const result: TurnResult = {
      assistantText: "answer", stoppedReason: "final",
      proposedCalls: [{ name: "set_title_screen", args: { title: "title" }, destructive: false, summary: "title", result: { ok: true, summary: "title" } }],
    };
    let visibleCount = 0;
    await h.runner.executeTurn(h.session, "title", async () => {
      visibleCount = agentBlueprintForMap(getAgentBlueprintState(), spec.mapId).length;
      return result;
    }, { composerMode: "ask" });
    expect(visibleCount).toBe(1);
    expect(getAgentBlueprintState().entries).toHaveLength(0);
    expect(h.deps.applyProposal).not.toHaveBeenCalled();
    expect(proof).not.toHaveBeenCalled();
    expect(observed.activity).toHaveBeenLastCalledWith(expect.objectContaining({ result: expect.objectContaining({ appliedCalls: 0 }) }));
    expect(store.getCurrent()).toEqual(before);
  });

  it("retires unseen automatic spec expansion before a follow-up turn can sync it", async () => {
    const h = setup();
    await h.runner.executeTurn(h.session, "expand", async () => {
      vi.mocked(h.session.getActiveSpec).mockReturnValue({
        ...spec, assets: [...spec.assets, { id: "new", kind: "house", x: 12, y: 4, w: 6, h: 5 }],
      });
      return { assistantText: "answer", proposedCalls: [], stoppedReason: "final" };
    }, { composerMode: "ask" });
    const observedCounts: number[] = [];
    await h.runner.executeTurn(h.session, "follow-up", async () => {
      observedCounts.push(agentBlueprintForMap(getAgentBlueprintState(), spec.mapId).length);
      return { assistantText: "answer", proposedCalls: [], stoppedReason: "final" };
    }, { composerMode: "ask" });
    expect(observedCounts).toEqual([0]);
  });

  it("an orphaned completion cannot retire its replacement turn's blueprint", async () => {
    const h = setup();
    await h.runner.executeTurn(h.session, "old", async () => {
      h.surface.activeAbortController = new AbortController();
      setAgentGhostRunningTool("replacement-tool");
      return { assistantText: "old", proposedCalls: [], stoppedReason: "final" };
    });
    expect(getAgentGhostPreviewState().runningToolName).toBe("replacement-tool");
    expect(getAgentBlueprintState().entries).toHaveLength(1);
    syncAgentBlueprintWithSpec(spec);
    expect(agentBlueprintForMap(getAgentBlueprintState(), spec.mapId)).toHaveLength(1);
  });

  it("opens the composer when the abort slot is dropped and nobody else claimed it", async () => {
    const h = setup();
    h.surface.sendButton.disabled = true;
    await h.runner.executeTurn(h.session, "drop", async () => {
      h.surface.activeAbortController = null;
      return { assistantText: "dropped", proposedCalls: [], stoppedReason: "final" };
    });
    expect(h.surface.turnBusy).toBe(false);
    expect(h.surface.sendButton.disabled).toBe(false);
  });

  it("does not clear a newer turn's composer lock when an older turn settles", async () => {
    const h = setup();
    let releaseNewer: (() => boolean) | undefined;
    await h.runner.executeTurn(h.session, "old", async () => {
      h.surface.activeAbortController = new AbortController();
      releaseNewer = claimComposer(h.surface).release;
      return { assistantText: "old", proposedCalls: [], stoppedReason: "final" };
    });
    expect(h.surface.turnBusy).toBe(true);
    releaseNewer?.();
    expect(h.surface.turnBusy).toBe(false);
    expect(h.surface.sendButton.disabled).toBe(false);
  });

  it("opens the region composer when that run loses its abort slot", async () => {
    const log = document.createElement("div");
    const surface = {
      panel: document.createElement("div"), log, sendButton: document.createElement("button"),
      controller: { session: null, auditHistory: [] }, turnBusy: false, disposed: false, collapsed: false,
      abortNoticeShown: false, activeAbortController: null as AbortController | null, collapseAfterAiWork: false,
      conversationId: "region", conversationScope: "region-scope", runningPhaseStatus: null, runningProgress: null,
      appendBubble: (_role: unknown, text: string) => {
        const bubble = document.createElement("div"); bubble.textContent = text; log.append(bubble); return bubble;
      },
      setStatus: vi.fn(), expandForAiWork: vi.fn(), beginTurnProgress: vi.fn(), endTurnProgress: vi.fn(),
      refreshAbortButton: vi.fn(), persistConversation: vi.fn(), notifyIfObscuredByTestPlay: vi.fn(),
      drainPendingSends: vi.fn(), startLiveActivity: vi.fn(), completeLiveActivity: vi.fn(), closeToolActivity: vi.fn(),
      scheduleCollapseAfterAiWork: vi.fn(), sendText: vi.fn(async () => undefined),
      appendReasoning: () => ({ box: document.createElement("div"), body: document.createElement("div") }),
      clearLastReasoning: vi.fn(), isLastReasoningBox: () => false, refreshRunningStatus: vi.fn(),
    };
    surface.sendButton.disabled = true;
    const mapId = store.getCurrent().startMapId;
    const regionDeps = {
      surface: surface as unknown as AiRunSurface,
      status: document.createElement("div"),
      selectionTaskActive: true,
      activeSelectionRegionController: null as AbortController | null,
      activeSelectionRegionKey: null as string | null,
      currentSelectionForRegionTask: () => ({ mapId, region: { x: 0, y: 0, width: 2, height: 2 } }),
      refreshContextChips: vi.fn(),
      declareIntent: async () => ({
        intent: {
          mode: "modify" as const, source: "llm" as const, space: "none" as const, facility: null, targetMapId: null,
          useSelection: true, clarify: null, clarifyOptions: [], needsPlan: false, resetsContext: false, tools: [],
          summary: "modify",
        },
        elapsedMs: 1,
      }),
      runRegion: async () => {
        surface.activeAbortController = null;
        regionDeps.activeSelectionRegionController = null;
        return { ok: false, applied: false, changedCells: 0, changedEvents: 0, clippedCells: 0, proposedCalls: 0, assistantText: "", error: "network down" };
      },
    };
    await createAiRegionTaskRunner(regionDeps).sendSelectionRegionTask("길을 깔아 줘");
    expect(surface.turnBusy).toBe(false);
    expect(surface.sendButton.disabled).toBe(false);
  });
});
