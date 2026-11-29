// @vitest-environment happy-dom
// 이벤트 내 AI 왼쪽 위 숫자 아이콘 + 같은 맵 다중 이벤트 병렬 실행 + 오른쪽 조수 분리 회귀 테스트.
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createBlankProject } from "@/project/defaults";
import { store } from "@/project/store";
import type { EventPage, GameEvent, MapId } from "@/project/types";
import { editorState } from "@/editor/editorState";
import { eventAiQueue } from "@/editor/eventAiQueue/eventAiQueue";
import { mountEventAiQueueView, unmountEventAiQueueView } from "@/editor/eventAiQueue/eventAiQueueView";
import {
  cancelEventAiRuns,
  eventAiBadgeForEvent,
  eventAiBadgesForMap,
  registerEventAiRun,
  resetEventAiStatusForTest,
} from "@/editor/eventAiStatus";
import { computeJobSummary } from "@/editor/panels/aiJobList";
import { renderEventEditorDynamic } from "@/editor/panels/eventEditor/content";
import { resetEventEditLineForTest, setEventAiEditExecutorForTest } from "@/editor/panels/eventEditor/eventEditLine";
import { openEventEditorModal } from "@/editor/panels/eventEditor/modal";
import { clearCommandInspector } from "@/editor/panels/eventEditor/commandInspector";
import { _resetEventDraftVaultForTest } from "@/project/eventDraftVault";
import { isolateTimers } from "./mergedTeardown";

function makeEvent(id: string, name: string, x: number, y: number, body: string): GameEvent {
  const page: EventPage = {
    id: `${id}_p1`,
    name: "처음",
    conditions: [],
    graphic: {},
    trigger: { kind: "action" },
    priority: "same",
    movement: { type: "fixed", speed: 3, frequency: 3 },
    commands: [{ kind: "text", body }],
  };
  return { id, name, x, y, trigger: { kind: "action" }, commands: [], pages: [page] };
}

describe("eventAiStatusBadges", () => {
  isolateTimers();
  let mapId: MapId;

  beforeEach(() => {
    resetEventEditLineForTest();
    resetEventAiStatusForTest();
    eventAiQueue.reset();
    _resetEventDraftVaultForTest();
    const project = createBlankProject();
    mapId = project.startMapId;
    project.maps[mapId]!.events.push(
      makeEvent("ev_a", "촌장", 3, 4, "어서 오게."),
      makeEvent("ev_b", "보물상자", 6, 4, "닫혀 있다."),
    );
    store.replace(project);
    editorState.set({ currentMapId: mapId, selectedEventId: "ev_a", selectedEventPageId: "ev_a_p1" });
    document.body.innerHTML = '<div class="canvas-area"><div data-testid="edit-canvas" style="position:relative;width:400px;height:300px"></div></div>';
  });

  afterEach(() => {
    unmountEventAiQueueView();
    document.querySelector('[data-testid="event-editor-modal"]')?.remove();
    document.body.replaceChildren();
    clearCommandInspector();
    resetEventEditLineForTest();
    resetEventAiStatusForTest();
    eventAiQueue.reset();
    _resetEventDraftVaultForTest();
  });

  it("서로 다른 이벤트 두 개는 같은 맵에서 동시에 병렬 실행되고, 각 이벤트 왼쪽 위에 숫자 1 배지를 띄운다", async () => {
    const resolvers = new Map<string, () => void>();
    let activeNow = 0;
    let peak = 0;

    setEventAiEditExecutorForTest(async (request) => {
      activeNow += 1;
      peak = Math.max(peak, activeNow);
      await new Promise<void>((resolve) => { resolvers.set(request.eventId, resolve); });
      activeNow -= 1;
      const after = structuredClone(request.before);
      const ev = after.maps[mapId]!.events.find((entry) => entry.id === request.eventId)!;
      (ev.pages![0]!.commands[0] as { body: string }).body = `${request.eventId}:${request.prompt}`;
      return { ok: true, after };
    });

    const hostA = document.createElement("div");
    const hostB = document.createElement("div");
    document.body.append(hostA, hostB);

    editorState.set({ selectedEventPageId: "ev_a_p1" });
    renderEventEditorDynamic(hostA, mapId, "ev_a");
    const inputA = hostA.querySelector<HTMLInputElement>('[data-testid="event-edit-line-input"]')!;
    inputA.value = "따뜻하게";
    inputA.dispatchEvent(new Event("input"));
    inputA.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter", bubbles: true }));

    editorState.set({ selectedEventPageId: "ev_b_p1" });
    renderEventEditorDynamic(hostB, mapId, "ev_b");
    const inputB = hostB.querySelector<HTMLInputElement>('[data-testid="event-edit-line-input"]')!;
    inputB.value = "포션 추가";
    inputB.dispatchEvent(new Event("input"));
    inputB.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter", bubbles: true }));

    await vi.waitFor(() => expect(resolvers.size).toBe(2));
    expect(peak).toBe(2);

    const badges = eventAiBadgesForMap(mapId);
    expect(badges).toHaveLength(2);
    expect(badges.every((b) => b.state === "running" && b.text === "1")).toBe(true);
    // 오른쪽 조수 작업 목록 요약에는 이벤트 AI 가 올라오지 않는다.
    expect(computeJobSummary().total).toBe(0);

    resolvers.get("ev_a")?.();
    resolvers.get("ev_b")?.();

    await vi.waitFor(() => {
      const events = store.getCurrent().maps[mapId]!.events;
      expect((events.find((e) => e.id === "ev_a")!.pages![0]!.commands[0] as { body: string }).body).toBe("ev_a:따뜻하게");
      expect((events.find((e) => e.id === "ev_b")!.pages![0]!.commands[0] as { body: string }).body).toBe("ev_b:포션 추가");
    });
  });

  it("같은 이벤트에 연속으로 2건을 시키면 FIFO 로 차례 실행되며 배지에 2가 표시된다", async () => {
    const order: string[] = [];
    const resolvers: Array<() => void> = [];

    setEventAiEditExecutorForTest(async (request) => {
      order.push(`start:${request.prompt}`);
      await new Promise<void>((resolve) => { resolvers.push(resolve); });
      order.push(`end:${request.prompt}`);
      const after = structuredClone(request.before);
      const ev = after.maps[mapId]!.events.find((entry) => entry.id === "ev_a")!;
      const prev = (ev.pages![0]!.commands[0] as { body: string }).body;
      (ev.pages![0]!.commands[0] as { body: string }).body = `${prev} + ${request.prompt}`;
      return { ok: true, after };
    });

    const host = document.createElement("div");
    document.body.append(host);
    renderEventEditorDynamic(host, mapId, "ev_a");
    const input = host.querySelector<HTMLInputElement>('[data-testid="event-edit-line-input"]')!;

    input.value = "첫번째";
    input.dispatchEvent(new Event("input"));
    input.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter", bubbles: true }));

    input.value = "두번째";
    input.dispatchEvent(new Event("input"));
    input.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter", bubbles: true }));

    await vi.waitFor(() => expect(resolvers).toHaveLength(1));
    const badge = eventAiBadgeForEvent(mapId, "ev_a");
    expect(badge?.text).toBe("2");
    expect(badge?.runningCount).toBe(1);
    expect(badge?.queuedCount).toBe(1);
    expect(order).toEqual(["start:첫번째"]);

    resolvers.shift()?.();
    await vi.waitFor(() => expect(resolvers).toHaveLength(1));
    expect(order).toEqual(["start:첫번째", "end:첫번째", "start:두번째"]);

    resolvers.shift()?.();
    await vi.waitFor(() => {
      const body = (store.getCurrent().maps[mapId]!.events.find((e) => e.id === "ev_a")!.pages![0]!.commands[0] as { body: string }).body;
      expect(body).toBe("어서 오게. + 첫번째 + 두번째");
    });
  });

  it("맵 오버레이와 열린 이벤트 편집기 헤더 왼쪽 위에 동일한 숫자 아이콘이 뜨고, 오른쪽 작업함은 생기지 않는다", async () => {
    mountEventAiQueueView();
    const handle = registerEventAiRun({
      mapId,
      eventId: "ev_a",
      kind: "small-task",
      prompt: "대사 다듬기",
    });

    await vi.waitFor(() => {
      const mapBadge = document.querySelector<HTMLButtonElement>('[data-testid="event-ai-badge"]');
      expect(mapBadge).not.toBeNull();
      expect(mapBadge?.textContent).toBe("1");
      expect(mapBadge?.dataset.state).toBe("running");
    });

    // 맵 위 숫자 아이콘을 누르면 작은 상태 팝오버가 열린다.
    document.querySelector<HTMLButtonElement>('[data-testid="event-ai-badge"]')?.click();
    expect(document.querySelector('[data-testid="event-ai-status-pop"]')).not.toBeNull();

    openEventEditorModal(mapId, "ev_a");
    const headerBadge = document.querySelector<HTMLButtonElement>('[data-testid="event-editor-ai-badge"]');
    expect(headerBadge).not.toBeNull();
    expect(headerBadge?.hidden).toBe(false);
    expect(headerBadge?.textContent).toBe("1");
    expect(headerBadge?.dataset.state).toBe("running");

    // 별도 우측 작업함(event-ai-tray)은 생성되지 않는다.
    expect(document.querySelector('[data-testid="event-ai-tray"]')).toBeNull();

    handle.dismiss();
    expect(headerBadge?.hidden).toBe(true);
    await vi.waitFor(() => {
      expect(document.querySelector('[data-testid="event-ai-badge"]')).toBeNull();
    });
  });

  it("에디터 공용 eventAiQueue 는 완료 즉시 자동 배치되도록 기본 autoPlace 가 켜져 있다", () => {
    expect(eventAiQueue.settings.autoPlace).toBe(true);
  });

  it("같은 이벤트의 실행 중+대기 중 요청을 중단할 때 대기 요청이 시작되지 않는다", async () => {
    const started: string[] = [];
    const resolvers: Array<() => void> = [];
    setEventAiEditExecutorForTest(async (request) => {
      started.push(request.prompt);
      await new Promise<void>((resolve) => { resolvers.push(resolve); });
      return { ok: true, after: structuredClone(request.before) };
    });

    const host = document.createElement("div");
    document.body.append(host);
    renderEventEditorDynamic(host, mapId, "ev_a");
    const input = host.querySelector<HTMLInputElement>('[data-testid="event-edit-line-input"]')!;

    input.value = "요청1";
    input.dispatchEvent(new Event("input"));
    input.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter", bubbles: true }));

    input.value = "요청2";
    input.dispatchEvent(new Event("input"));
    input.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter", bubbles: true }));

    await vi.waitFor(() => expect(started).toEqual(["요청1"]));
    cancelEventAiRuns(mapId, "ev_a");
    resolvers.shift()?.();
    await new Promise((r) => setTimeout(r, 10));

    expect(started).toEqual(["요청1"]);
    expect(eventAiBadgeForEvent(mapId, "ev_a")).toBeNull();
  });

  it("헤더 숫자 아이콘을 누르면 포커스 가능한 중단 버튼이 든 상태 팝오버가 열리고, 대기 중에는 숨은 배지에 초점이 가지 않는다", () => {
    openEventEditorModal(mapId, "ev_a");
    const headerBadge = document.querySelector<HTMLButtonElement>('[data-testid="event-editor-ai-badge"]')!;
    expect(headerBadge.hidden).toBe(true);
    expect(document.activeElement).not.toBe(headerBadge);

    const handle = registerEventAiRun({
      mapId,
      eventId: "ev_a",
      kind: "small-task",
      prompt: "상자 보상 변경",
    });
    expect(headerBadge.hidden).toBe(false);
    headerBadge.click();
    const pop = document.querySelector<HTMLElement>('[data-testid="event-editor-ai-status-pop"]');
    const stopBtn = document.querySelector<HTMLButtonElement>('[data-testid="event-editor-ai-stop"]');
    expect(pop?.hidden).toBe(false);
    expect(stopBtn).not.toBeNull();
    expect(document.activeElement).toBe(stopBtn);

    stopBtn?.click();
    expect(pop?.hidden).toBe(true);
    expect(eventAiBadgeForEvent(mapId, "ev_a")).toBeNull();
    handle.dismiss();
  });
});
