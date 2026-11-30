import { activityEntryIndex } from "./aiActivityIndex";
import { createKeyedRows } from "./aiKeyedRows";
import { createActivityMedia } from "./aiActivityMedia";
import { createActivityView } from "./aiActivityView";
import { bindActivityLevel } from "./aiActivityPreference";
import { friendlyExecutionError } from "@/ai/piAgent/userFacingCopy";
// Live team members share the workspace and retain their scoped follow-up lifecycle.
import { el } from "@/util/dom";
import { store } from "@/project/store";
import { currentTeamReviewActions, subscribeTeamActivity } from "@/ai/piAgent/teamActivity";
import type { TeamBoardAgent, TeamBoardState } from "@/ai/piAgent/teamBoardState";
import type { LaneState } from "@/ai/piAgent/lane";
import { loadTeamSpec } from "@/ai/piAgent/teamSpecStore";
import { enabledMembers, type PiTeamMember } from "@/ai/piAgent/teamSpec";
import { deckIcon, type DeckIconName } from "./aiDeckIcons";
import { createTeamTranscript } from "./aiTeamTranscript";
import { laneSession } from "./aiLaneSession";
import { teamActivityAge, teamObservation, type TeamObservation } from "./aiTeamObservation";
import { canOpenEditorMap, selectEditorMap } from "@/editor/mapSelection";
import type { AiLogSelection } from "./aiWorkspaceLogs";

interface Member {
  key: string;
  name: string;
  state: string;
  icon: DeckIconName;
  agent?: TeamBoardAgent;
  lane?: LaneState;
  pending?: PiTeamMember;
}

const laneLabel: Record<LaneState["status"], string> = {
  idle: "대기", running: "실행 중", review: "검토 대기", applied: "적용됨",
  discarded: "버림", failed: "실패", stopped: "중단",
};
const terminalPhases = new Set(["적용됨", "완료", "버림", "중단", "실패"]);
const COLLAPSED_KEY = "oprn:ai-team-sidebar-collapsed";

function setText(node: HTMLElement, text: string): void {
  if (node.textContent === text) return;
  const only = node.firstChild;
  if (only && only.nodeType === 3 && only === node.lastChild) (only as Text).data = text;
  else node.textContent = text;
}
function setHidden(node: HTMLElement, hidden: boolean): void {
  if (node.hidden !== hidden) node.hidden = hidden;
}
function setAttr(node: HTMLElement, name: string, value: string): void {
  if (node.getAttribute(name) !== value) node.setAttribute(name, value);
}
function setInert(node: HTMLElement, inert: boolean): void {
  if (node.inert !== inert) node.inert = inert;
}
function setClass(node: HTMLElement, name: string, on: boolean): void {
  if (node.classList.contains(name) !== on) node.classList.toggle(name, on);
}

export function createAiTeamSidebar(options: { settings: HTMLElement }): { root: HTMLElement; openSettings(): void; openFirstMember(): void; openMember(id?: string): boolean; getLogSelection(): AiLogSelection | undefined; setEmbedded(on: boolean): void; dispose(): void } {
  const manager = laneSession();
  let activity: TeamBoardState | null = null;
  let selected: string | null = null;
  let view: "team" | "settings" = "team";
  let tab: "chat" | "changes" = "chat";
  let disposed = false;
  let collapsed = false;
  let embedded = false;
  try { collapsed = localStorage.getItem(COLLAPSED_KEY) === "1"; } catch { /* Storage can be unavailable. */ }
  const drafts = new Map<string, string>();
  const followUps = new Map<string, string>();
  const notices = new Map<string, string>();
  const transcript = createTeamTranscript({ detail: true });

  const activityView = createActivityView({ archive: false });
  const processBody = el("div", { class: "ai-team-process-body" });
  const process = el("details", { class: "ai-team-process", dataset: { testid: "ai-member-process" }, children: [el("summary", { text: "작업 과정" }), processBody] });
  const resultText = el("p", { class: "ai-team-result", dataset: { testid: "ai-member-result" } });
  const nextText = el("p", { class: "ai-team-next-action", dataset: { testid: "ai-member-next" } });
  const reportText = el("p", { class: "ai-team-report-text" });
  const report = el("details", { class: "ai-team-member-report", children: [el("summary", { text: "보고서" }), reportText] });
  const assignment = el("p", { class: "ai-team-member-assignment", dataset: { testid: "ai-member-assignment" }, attrs: { translate: "no" } });
  const currentAction = el("p", { class: "ai-team-current-action", dataset: { testid: "ai-member-current-action" }, attrs: { role: "status", "aria-live": "polite" } });
  const recent = el("ol", { class: "ai-team-recent", dataset: { testid: "ai-member-recent" }, attrs: { "aria-label": "최근 활동" } });
  const records = el("details", { class: "ai-team-member-records", dataset: { testid: "ai-member-records" }, children: [el("summary", { text: "작업 기록" }), report, recent, activityView.root, process] });
  // 이 조수가 남긴 작업 그림(맵 미리보기 등) — 기록 위에 크게 둔다. 같은 그림이면 노드를 그대로 둔다(읽던 그림이 깜박이지 않게).
  const memberMedia = el("div", { class: "ai-team-member-media", dataset: { testid: "ai-member-media" }, attrs: { hidden: "" } });
  const conversation = el("div", { children: [assignment, el("dl", { class: "ai-team-work-summary", children: [
    el("dt", { text: "지금" }), el("dd", { children: [currentAction] }),
    el("dt", { text: "결과" }), el("dd", { children: [resultText] }),
    el("dt", { text: "다음" }), el("dd", { children: [nextText] }),
  ] }), memberMedia, records] });
  let hasDetailedTrace = false;
  let processOwner: string | null = null;
  bindActivityLevel(conversation, level => { process.hidden = hasDetailedTrace || level === "none" || level === "brief"; process.open = level === "detail" || level === "trace"; });
  const title = el("strong");
  const stateText = el("span", { class: "ai-team-member-subtitle" });
  const avatar = el("span", { class: "ai-team-member-avatar" });
  const content = el("div", { class: "ai-team-member-content", dataset: { testid: "ai-member-content", editorNavigationOwner: "true" } });
  const changes = el("div", { class: "ai-team-member-changes" });
  const actions = el("div", { class: "ai-team-member-actions" });
  const notice = el("p", { class: "ai-team-member-notice", attrs: { role: "status" } });
  const receiver = el("label", { class: "ai-team-member-receiver", attrs: { for: "ai-member-input" } });
  const input = el("textarea", {
    attrs: { id: "ai-member-input", rows: "2", placeholder: "이 담당에게 후속 요청…", "aria-label": "팀원 후속 요청" },
    dataset: { testid: "ai-member-input" },
    on: { input: () => { if (selected) drafts.set(selected, input.value); updateSend(); } },
  }) as HTMLTextAreaElement;
  const hint = el("span", { class: "ai-team-member-input-hint" });
  const send = el("button", {
    class: "ai-team-member-send", attrs: { type: "button", "aria-label": "선택한 팀원에게 후속 요청 보내기" },
    dataset: { testid: "ai-member-send" }, children: [deckIcon("arrow-up")],
    on: { click: () => { void sendFollowUp(); } },
  }) as HTMLButtonElement;
  const composer = el("div", { class: "ai-team-member-composer", children: [receiver, input, el("div", { class: "ai-team-member-composer-foot", children: [hint, send] })] });
  const close = el("button", {
    class: "ai-team-member-close", attrs: { type: "button", "aria-label": "팀원 상세 닫기" },
    dataset: { testid: "ai-member-close" }, children: [deckIcon("x")],
    on: { click: () => closeDetail() },
  });
  const mapView = el("button", { class: "ai-team-member-map", text: "맵 보기", attrs: { type: "button" }, dataset: { testid: "ai-member-map" }, on: { click: () => {
    const m = member(); const mapId = m?.agent?.mapId ?? m?.lane?.spec.mapIds[0];
    if (mapId && selectEditorMap(mapId, { checkoutForEditing: false })) root.dispatchEvent(new Event("oprn:ai-workspace-map", { bubbles: true }));
  } } }) as HTMLButtonElement;
  const tabs = el("div", { class: "ai-team-member-tabs", attrs: { "aria-label": "팀원 보기" } });
  for (const [id, label] of [["chat", "대화 · 진행"], ["changes", "변경 내용"]] as const) tabs.append(el("button", {
    attrs: { type: "button", "aria-pressed": String(id === tab) }, text: label, dataset: { memberTab: id },
    on: { click: () => { tab = id; renderDetail(); } },
  }));
  const detail = el("section", {
    class: "ai-team-member-detail", attrs: { id: "ai-team-sidebar-detail", hidden: "", "aria-label": "선택한 팀원" }, dataset: { testid: "ai-member-detail" },
    children: [el("header", { class: "ai-team-member-head", children: [avatar, el("div", { children: [title, stateText] }), mapView, close] }), tabs, content, notice, actions, composer],
  });
  const team = el("button", { class: "ai-team-rail-tab", attrs: { type: "button", "aria-pressed": "true" }, text: "AI 팀", on: { click: () => { setCollapsed(false); view = "team"; render(); } } });
  const counts = el("span", { class: "ai-team-counts", dataset: { testid: "ai-team-counts" } });
  const collapseStatus = el("span", { class: "ai-team-collapse-status", attrs: { "aria-hidden": "true" } });
  const collapse = el("button", {
    class: "ai-team-collapse", attrs: { type: "button", "aria-controls": "ai-team-sidebar-roster ai-team-sidebar-detail" },
    dataset: { testid: "ai-team-sidebar-collapse" }, children: [deckIcon("chevron-right"), collapseStatus],
    on: { click: () => setCollapsed(!collapsed) },
  });
  const request = el("p", { class: "ai-team-request", attrs: { translate: "no" } });
  const leadText = el("span");
  const lead = el("div", { class: "ai-team-lead", dataset: { testid: "ai-team-lead" }, children: [deckIcon("user"), leadText] });
  const overview = el("div", { class: "ai-team-overview", children: [el("span", { class: "ai-team-overview-label", text: "팀에 맡긴 일" }), request, lead] });
  const outcome = el("p", { class: "ai-team-outcome", dataset: { testid: "ai-team-outcome" }, attrs: { role: "status" } });
  const roster = el("div", { class: "ai-team-avatar-list", dataset: { testid: "ai-team-avatar-list" }, attrs: { id: "ai-team-sidebar-roster", "aria-label": "팀원" } });
  const empty = el("p", { class: "ai-team-sidebar-empty", text: "팀 작업\n없음" });
  const settings = el("button", {
    class: "ai-team-settings-button", attrs: { type: "button", "aria-label": "AI 팀 설정", title: "AI 팀 설정" },
    children: [deckIcon("gear"), el("span", { text: "팀 설정" })],
    on: { click: () => { view = "settings"; render(); } },
  });
  const root = el("aside", {
    class: "ai-team-sidebar", dataset: { testid: "ai-team-sidebar" }, attrs: { "aria-label": "AI 팀 패널" },
    children: [el("div", { class: "ai-team-rail-tabs", children: [team, counts, collapse] }), overview, roster, empty, detail, outcome, settings],
  });

  function syncCollapsed(): void {
    const shut = collapsed && !embedded;
    setClass(root, "is-collapsed", shut);
    const collapsedVal = String(shut);
    if (root.dataset.collapsed !== collapsedVal) root.dataset.collapsed = collapsedVal;
    const label = collapsed ? "AI 팀 펼치기" : "AI 팀 접기";
    setAttr(collapse, "aria-expanded", String(!collapsed));
    setAttr(collapse, "aria-label", label);
    setAttr(collapse, "title", label);
    // Keep the same live nodes and drafts; hidden controls must leave the tab order.
    for (const node of [overview, roster, empty, detail, outcome, settings]) setInert(node, shut);
  }
  function setCollapsed(next: boolean): void {
    if (next === collapsed) return;
    collapsed = next;
    try { localStorage.setItem(COLLAPSED_KEY, collapsed ? "1" : "0"); } catch { /* Folding still works without storage. */ }
    syncCollapsed();
    root.dispatchEvent(new Event("oprn:ai-team-sidebar-collapse", { bubbles: true }));
  }

  const members = (): Member[] => [
    ...(activity?.mode === "team" ? activity.agents : []).filter(a =>
      a.role !== "orchestrator" && !followUps.has(a.agentId)
      // The reducer's flat top-level report placeholder is not a spawned worker.
      && !(a.agentId === "agent" && !a.memberId && !a.task),
    ).map(agent => ({
      key: agent.agentId, name: agent.roleLabel, state: agent.state,
      icon: (agent.role === "reviewer" ? "shield" : /장식|정원|숲/.test(agent.roleLabel) ? "tree" : /이벤트|대화/.test(agent.roleLabel) ? "user" : "house") as DeckIconName, agent,
    })),
    ...manager.lanes().map(lane => ({ key: `lane:${lane.spec.id}`, name: lane.spec.agentLabel, state: laneLabel[lane.status], icon: (lane.spec.readOnly ? "shield" : "user") as DeckIconName, lane })),
    ...(activity?.mode === "team" && !terminalPhases.has(activity.phase) ? enabledMembers(loadTeamSpec()).filter(spec =>
      !activity?.agents.some(agent => agent.memberId === spec.id),
    ).map(pending => ({ key: `pending:${pending.id}`, name: pending.label, state: "대기", icon: (pending.kind === "reviewer" ? "shield" : "house") as DeckIconName, pending })) : []),
  ];
  const member = (): Member | undefined => members().find(m => m.key === selected);
  function blocked(m: Member): string | null {
    if (m.pending) return "팀장의 작업 배정을 기다리고 있어요.";
    if (activity && !terminalPhases.has(activity.phase)) return activity.phase === "검토 대기" ? "팀 결과를 적용하거나 버린 뒤 보낼 수 있어요." : "현재 팀 작업이 끝나면 보낼 수 있어요.";
    if (manager.lanes().some(l => l.status === "running")) return "진행 중인 작업이 끝나면 보낼 수 있어요.";
    if (m.lane?.status === "review") return "결과를 적용하거나 버린 뒤 보낼 수 있어요.";
    if (m.agent && !m.agent.mapId) return "맵 범위가 없는 작업은 왼쪽 AI에 요청하세요.";
    return null;
  }
  function updateSend(): void {
    const m = member(); const reason = m ? blocked(m) : "팀원을 선택하세요.";
    send.disabled = !!reason || !input.value.trim();
    hint.textContent = reason ?? "이전 작업을 이어받는 새 실행";
  }
  function closeDetail(): void {
    const previous = selected; selected = null; view = "team"; render();
    Array.from(roster.querySelectorAll<HTMLButtonElement>("button")).find(b => b.dataset.agentId === previous)?.focus();
  }
  function action(label: string, id: string, fn: () => void): HTMLButtonElement {
    return el("button", { text: label, attrs: { type: "button" }, dataset: { testid: id }, on: { click: fn } }) as HTMLButtonElement;
  }
  let lastSelectionSig = "";
  function renderDetail(): void {
    if (disposed) return;
    const hideDetail = view === "team" && selected === null;
    setHidden(detail, hideDetail);
    if (hideDetail) return;
    setHidden(tabs, view !== "team");
    setHidden(composer, view !== "team");
    setHidden(mapView, view !== "team");
    setHidden(notice, true);
    actions.replaceChildren();
    if (view === "settings") {
      title.textContent = "AI 팀 설정"; stateText.textContent = "역할 · 모델 · 작업 범위"; avatar.replaceChildren(deckIcon("gear"));
      if (!content.contains(options.settings)) content.replaceChildren(options.settings);
      const toggle = options.settings.querySelector<HTMLButtonElement>("[data-testid=ai-team-panel-toggle]");
      if (toggle?.getAttribute("aria-expanded") === "false") toggle.click();
      return;
    }
    const m = member();
    if (!m) { selected = null; detail.hidden = true; return; }
    const observed = observe(m);
    title.textContent = m.name; stateText.textContent = `${m.state} · ${observed.scope}`;
    const mapId = m.agent?.mapId ?? m.lane?.spec.mapIds[0];
    mapView.disabled = !mapId || !canOpenEditorMap(mapId);
    avatar.replaceChildren(deckIcon(m.icon)); avatar.dataset.state = m.state;
    receiver.textContent = `${m.name}에게 · 후속 요청`;
    // Keep the textarea node, selection and draft intact during streamed updates.
    if (input.dataset.owner !== m.key) { input.dataset.owner = m.key; input.value = drafts.get(m.key) ?? ""; }
    tabs.querySelectorAll<HTMLElement>("button").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.memberTab === tab)));
    // 조수를 고르면 작업 기록·과정을 펼친 채로 보여 준다 — 접혀 있으면 「뭘 하는지」가 화면에 하나도 안 보였다(2026-10-18).
    if (processOwner !== m.key) { records.open = true; process.open = true; processOwner = m.key; }
    hasDetailedTrace = Boolean(m.agent ? activity?.trace : m.lane?.trace);
    if (tab === "chat") {
      if (!content.contains(conversation)) content.replaceChildren(conversation);
      assignment.textContent = observed.assignment || "아직 작업을 배정받지 않았어요.";
      if (currentAction.textContent !== observed.action) currentAction.textContent = observed.action;
      recent.replaceChildren(...observed.recent.map(entry => el("li", {
        class: entry.failed ? "is-failed" : "", children: [el("span", { text: entry.failed ? "!" : "·", attrs: { "aria-hidden": "true" } }),
          el("span", { text: entry.label }), el("time", { text: entry.at ? new Date(entry.at).toLocaleTimeString(undefined, { hour: "2-digit", minute: "2-digit", second: "2-digit" }) : "", attrs: { translate: "no" } })],
      })));
      const media = mediaFor(m);
      const mediaKey = media?.length ? media.slice(-2).map(ref => ref.id).join("|") : "";
      if (memberMedia.dataset.mediaId !== mediaKey) {
        memberMedia.dataset.mediaId = mediaKey;
        memberMedia.replaceChildren(...(media?.length ? [createActivityMedia(media.slice(-2), "")] : []));
        memberMedia.hidden = !mediaKey;
      }
      if (m.agent) {
        resultText.textContent = observed.report || (m.state === "실행 중" ? "맡은 작업을 진행하고 있어요." : "아직 결과가 없어요.");
        if (!processBody.contains(transcript.root)) processBody.replaceChildren(transcript.root);
        if (!hasDetailedTrace && !process.hidden && process.open) transcript.update(m.agent);
        activityView.update(activity?.trace, m.agent.agentId);
        if (activity?.trace) process.hidden = true;
      } else if (m.lane) {
        const lane = m.lane;
        activityView.update(lane.trace);
        if (lane.trace) process.hidden = true;
        resultText.textContent = lane.status === "review" ? "결과가 준비됐어요. 변경 내용을 확인하고 적용해 주세요."
          : lane.status === "applied" ? "변경 내용을 적용했어요."
          : lane.status === "discarded" ? "변경안을 버렸어요."
          : lane.status === "stopped" ? "작업을 중단했어요."
          : lane.status === "failed" ? "작업을 끝내지 못했어요."
          : lane.status === "running" ? "맡은 작업을 진행하고 있어요." : "요청을 기다리고 있어요.";
        if (lane.result?.answer) resultText.textContent = lane.result.answer + "\n\n" + resultText.textContent;
        if (lane.result?.spills.length) resultText.textContent += "\n선택한 범위를 벗어난 변경은 제외해요.";
        processBody.replaceChildren(el("p", { class: "ai-team-member-assignment", text: lane.spec.instruction }),
          ...lane.steps.map(step => el("p", { class: `ai-team-member-step is-${step.kind}`, text: step.text })),
          ...(lane.error ? [el("p", { text: lane.error })] : []),
          ...(notices.has(m.key) ? [el("p", { text: notices.get(m.key)! })] : []));
      } else {
        activityView.update(undefined); resultText.textContent = "아직 처리 결과가 없어요"; processBody.replaceChildren();
      }
      reportText.textContent = resultText.textContent;
      report.hidden = !reportText.textContent || reportText.textContent === observed.result;
      resultText.textContent = observed.result;
      nextText.textContent = blocked(m) ?? (terminalPhases.has(m.state) ? "후속 요청을 보낼 수 있어요." : "완료 후 결과를 확인하세요.");
    } else {
      const keys = m.agent?.changedKeys ?? m.lane?.result?.changedKeys ?? [];
      changes.replaceChildren(el("p", { text: observed.report || (keys.length ? "변경 내용이 있어요. 적용하기 전에 확인해 주세요." : "변경한 내용이 없어요.") }));
      if (m.agent?.review) changes.append(el("p", { text: m.agent.review.ok ? "확인을 마쳤어요." : m.agent.review.findings.join("\n") }));
      if (!content.contains(changes)) content.replaceChildren(changes);
    }
    if (m.lane) {
      const lane = m.lane;
      if (lane.status === "running") actions.append(action("이 작업 중지", "ai-member-stop", () => manager.stop(lane.spec.id)));
      if (lane.status === "review") {
        actions.append(action("적용", "ai-member-apply", () => { void manager.apply(lane.spec.id).then(outcome => { if (!outcome.ok) notices.set(m.key, outcome.issue); renderDetail(); }); }));
        actions.append(action("버리기", "ai-member-discard", () => manager.discard(lane.spec.id)));
      }
    } else if (activity?.phase === "검토 대기") {
      const review = currentTeamReviewActions();
      if (review) {
        if (review.openReport) actions.append(action("팀 변경 보기", "ai-member-report", review.openReport));
        actions.append(action("팀 결과 적용", "ai-member-team-apply", review.apply));
        actions.append(action("팀 결과 버리기", "ai-member-team-discard", review.discard));
      }
    }
    const error = notices.get(m.key) ?? m.lane?.error;
    if (error) { notice.textContent = friendlyExecutionError(error); notice.hidden = false; }
    updateSend();
  }
  process.addEventListener("toggle", () => { if (process.open && !process.hidden) renderDetail(); });
  const observe = (m: Member): TeamObservation => m.pending
    ? { scope: "배정 전", assignment: m.pending.summary, action: "팀장의 작업 배정을 기다리는 중", result: "아직 실행하지 않았어요", recent: [] }
    : teamObservation(m.agent, m.agent ? activity?.trace : m.lane?.trace, m.lane);
  const mediaFor = (m: Member) => m.agent
    ? activity?.trace && activityEntryIndex(activity.trace).mediaByActor.get(m.agent.agentId)
    : m.lane?.trace && activityEntryIndex(m.lane.trace).latestMedia;
  const reconcileRoster = createKeyedRows(roster, (m: Member, previous) => {
    const mark = m.state === "완료" || m.state === "적용됨" ? "✓" : m.state === "실패" || m.state === "검토 대기" ? "!" : "";
    const media = mediaFor(m);
    const observed = observe(m);
    const label = `${m.name} · ${m.state} · ${observed.scope} · ${observed.action} · 활동 보기`;
    const texts = { badge: mark, name: m.name, state: m.state, scope: observed.scope, task: observed.action,
      assignment: observed.assignment, result: `최근 처리 · ${observed.result}`, signal: m.pending ? "배정 후 시작합니다" : teamActivityAge(observed.lastAt) };
    if (previous) {
      previous.setAttribute("aria-pressed", String(view === "team" && selected === m.key));
      previous.setAttribute("aria-label", label);
      previous.dataset.state = m.state;
      const avatar = previous.querySelector<HTMLElement>(".ai-team-member-avatar")!;
      if (avatar.dataset.icon !== m.icon) {
        avatar.replaceChildren(deckIcon(m.icon, { size: 22 }), el("span", { class: "ai-team-member-badge", attrs: { "aria-hidden": "true" } }));
        avatar.dataset.icon = m.icon;
      }
      for (const [selector, text] of Object.entries(texts)) {
        const node = previous.querySelector<HTMLElement>(`.ai-team-member-${selector}`)!;
        if (node.textContent !== text) node.textContent = text;
      }
      previous.querySelector<HTMLElement>(".ai-team-member-signal")!.dataset.at = String(observed.lastAt ?? "");
      const mediaId = media?.at(-1)?.id ?? "";
      if (previous.dataset.mediaId !== mediaId) {
        previous.querySelector(".ai-activity-media")?.remove();
        if (media?.length) previous.prepend(createActivityMedia(media, "", true));
        previous.dataset.mediaId = mediaId;
      }
      return previous;
    }
    return el("button", {
      class: "ai-team-member", attrs: { type: "button", "aria-pressed": String(view === "team" && selected === m.key), "aria-label": label },
      dataset: { testid: "ai-team-member", agentId: m.key, state: m.state, mediaId: media?.at(-1)?.id ?? "" },
      children: [...(media?.length ? [createActivityMedia(media, "", true)] : []), el("span", { class: "ai-team-member-avatar", dataset: { icon: m.icon }, children: [deckIcon(m.icon, { size: 22 }), el("span", { class: "ai-team-member-badge", text: mark, attrs: { "aria-hidden": "true" } })] }),
        ...Object.entries(texts).filter(([key]) => key !== "badge").map(([key, text]) => el("span", {
          class: `ai-team-member-${key}`, text, ...(key === "signal" ? { dataset: { at: String(observed.lastAt ?? "") } } : {}),
          ...(["scope", "assignment"].includes(key) ? { attrs: { translate: "no" } } : {}),
        }))],
      on: { click: () => { selected = m.key; view = "team"; tab = "chat"; render(); } },
    });
  });
  function render(): void {
    if (disposed) return;
    const rows = members();
    if (selected?.startsWith("pending:")) {
      const assigned = rows.find(m => m.agent?.memberId === selected?.slice("pending:".length));
      if (assigned) {
        const pendingKey = selected;
        const draft = input.dataset.owner === pendingKey ? input.value : drafts.get(pendingKey);
        if (draft !== undefined) drafts.set(assigned.key, draft);
        drafts.delete(pendingKey);
        if (input.dataset.owner === pendingKey) input.dataset.owner = assigned.key;
        selected = assigned.key;
      }
    }
    if (selected && !rows.some(m => m.key === selected)) selected = null;
    reconcileRoster(rows, m => m.key, m => JSON.stringify([m.name, m.state, m.icon, observe(m), mediaFor(m)?.at(-1)?.id, view === "team" && selected === m.key]));
    setHidden(empty, rows.length > 0);
    const hideTeamOverview = !activity || activity.mode !== "team";
    setHidden(overview, hideTeamOverview);
    setText(request, activity?.task ?? "");
    const leader = activity?.agents.find(agent => agent.role === "orchestrator");
    setText(leadText, leader ? `팀장 · ${teamObservation(leader, activity?.trace).action}` : "팀장 · 작업 배정을 준비하는 중");
    const running = rows.filter(m => m.state === "실행 중").length;
    const waiting = rows.filter(m => m.state === "대기").length;
    const complete = rows.filter(m => ["완료", "적용됨"].includes(m.state)).length;
    const countsText = [`활동 중 ${running}`, waiting ? `대기 ${waiting}` : "", complete ? `완료 ${complete}` : ""].filter(Boolean).join(" · ");
    setText(counts, countsText);
    setText(collapseStatus, running ? String(running) : "");
    setAttr(collapse, "aria-description", countsText);
    setHidden(outcome, hideTeamOverview);
    setText(outcome, activity?.error ? friendlyExecutionError(activity.error) : activity?.applied || (activity ? `팀 작업 · ${activity.phase}` : ""));
    setClass(root, "has-detail", selected !== null || view === "settings");
    // 팀 작업이 없으면 레일을 톱니 하나 폭으로 접는다 — 84px 가 「팀 작업 없음」 한 줄을 위해 늘 캔버스를 먹었다.
    setClass(root, "is-idle", rows.length === 0 && view === "team" && selected === null);
    setAttr(team, "aria-pressed", String(view === "team"));
    renderDetail();
    syncCollapsed();
    const selectionSig = `${view}|${selected ?? ""}`;
    if (selectionSig !== lastSelectionSig) {
      lastSelectionSig = selectionSig;
      root.dispatchEvent(new Event("oprn:ai-member-selection", { bubbles: true }));
    }
  }
  async function sendFollowUp(): Promise<void> {
    const m = member(); const text = input.value.trim();
    if (!m || !text || blocked(m)) { updateSend(); return; }
    const sourceKey = m.key;
    let lane = m.lane;
    if (!lane && m.agent?.mapId) {
      const agent = m.agent;
      const mapId = agent.mapId;
      if (!mapId) return;
      const spec = loadTeamSpec().members.find(s => s.id === agent.memberId);
      const defaults = manager.defaults();
      const id = `follow_${crypto.randomUUID()}`;
      lane = manager.add({
        id, label: agent.mapName ?? mapId, mapIds: [mapId], agentLabel: agent.roleLabel,
        ...defaults, ...(spec?.model ? { model: spec.model } : {}),
        instruction: [spec?.prompt, `이전 작업: ${agent.task}`, `이전 보고: ${agent.summary || agent.lastLine}`].filter(Boolean).join("\n"),
        memberId: agent.memberId ?? undefined,
        readOnly: agent.role === "reviewer", ...(spec ? { toolDomains: spec.toolDomains, maxTurns: spec.maxTurns } : {}),
      });
      followUps.set(agent.agentId, id);
    }
    if (!lane) return;
    const instruction = [lane.spec.instruction, lane.result?.summary ? `이전 보고: ${lane.result.summary}` : "", `후속 요청: ${text}`].filter(Boolean).join("\n");
    selected = `lane:${lane.spec.id}`;
    notices.delete(selected);
    drafts.set(selected, text); render();
    // start() publishes running before yielding. Only clear a draft after that
    // acknowledgement; a rejected launch must leave the user's message intact.
    const maxTurns = loadTeamSpec().workBudget ?? 300;
    const pending = manager.start(lane.spec.id, { instruction, maxTurns });
    if (manager.get(lane.spec.id)?.status === "running") {
      drafts.delete(sourceKey); drafts.delete(`lane:${lane.spec.id}`);
      if (selected === `lane:${lane.spec.id}`) input.value = "";
    }
    const outcome = await pending;
    if (!outcome.ok) {
      const key = `lane:${lane.spec.id}`;
      notices.set(key, outcome.issue ?? "후속 작업을 시작하지 못했습니다.");
      // Preserve a newer draft, but recover the failed request for an easy retry.
      if (!drafts.get(key)) {
        drafts.set(key, text);
        if (selected === key && !input.value) input.value = text;
      }
    }
    if (!disposed) render();
  }
  const onKey = (event: KeyboardEvent): void => { if (event.key === "Escape" && !collapsed && !detail.hidden && root.contains(document.activeElement)) { event.stopPropagation(); closeDetail(); } };
  root.addEventListener("keydown", onKey);
  const unsubscribeTeam = subscribeTeamActivity(next => {
    // A task label can change within a run; the trace identifies the execution.
    if ((activity?.trace?.id ?? activity?.task) !== (next?.trace?.id ?? next?.task)) {
      if (!selected?.startsWith("lane:")) selected = null;
      followUps.clear();
    }
    activity = next; render();
  });
  const unsubscribeLanes = manager.subscribe(() => render());
  // Tick clocks without rebuilding cards, transcript, focus or drafts.
  const clock = setInterval(() => {
    if (typeof document === "undefined" || document.hidden || !root.isConnected) return;
    roster.querySelectorAll<HTMLElement>(".ai-team-member-signal[data-at]").forEach(node => {
      if (node.dataset.at) node.textContent = teamActivityAge(Number(node.dataset.at));
    });
  }, 1000);

  const unsubscribeStore = store.subscribe((_project, change) => {
    if (change?.projectSwitch) { selected = null; view = "team"; drafts.clear(); followUps.clear(); activity = null; render(); }
  });
  render();
  return { root,
    getLogSelection: () => { const m = member(); return m ? { name: m.name, trace: m.agent ? activity?.trace : m.lane?.trace, actor: m.agent?.agentId } : undefined; },
    setEmbedded: on => { embedded = on; root.classList.toggle("is-embedded", on); syncCollapsed(); },
    openFirstMember: () => { if (!selected && view === "team") { selected = members()[0]?.key ?? null; render(); } },
    // 상태 줄 칩·「조수 상세」가 이 조수를 연다. id 는 Presence.id(= 보드 agentId) · memberId · 레인 id 중 무엇이든.
    openMember: id => {
      const rows = members();
      const bare = id?.replace(/^(board|lane|pending|bg\d+):/, "");
      const match = id ? rows.find(m => m.key === id || m.agent?.agentId === bare || m.agent?.memberId === bare || m.key === `lane:${bare}` || m.key === `pending:${bare}`) : undefined;
      // id 를 줬는데 맞는 팀원이 없으면(팀장 칩 등) 앞서 고른 팀원을 남기지 않고 팀 개요로 간다.
      if (id && !match) {
        selected = null; view = "team"; tab = "chat"; setCollapsed(false); render();
        return false;
      }
      const next = match ?? (selected ? undefined : rows[0]);
      if (!next && !selected) return false;
      if (next) selected = next.key;
      view = "team"; tab = "chat"; setCollapsed(false); render();
      return true;
    },
    openSettings: () => { setCollapsed(false); view = "settings"; render(); root.dispatchEvent(new Event("oprn:ai-workspace-team", { bubbles: true })); options.settings.querySelector<HTMLElement>("button")?.focus(); }, dispose: () => { disposed = true; clearInterval(clock); unsubscribeTeam(); unsubscribeLanes(); unsubscribeStore(); root.removeEventListener("keydown", onKey); root.remove(); } };
}
