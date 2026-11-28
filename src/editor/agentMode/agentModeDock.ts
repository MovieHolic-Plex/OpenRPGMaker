// 조수 창 위에 「조수 | 에이전트」 탭을 붙인다. 「조수」는 내장 Pi 조수, 「에이전트」는 항상 로컬 ACP 에이전트 패널을 연다.
import { el } from "@/util/dom";
import { AGENT_MODE_SETTING_EVENT, agentModeAvailable, isAgentModeEnabled } from "./agentModeSetting";
import { renderAgentModePanel } from "./agentModePanel";

export function mountAgentModeDock(host: HTMLElement): () => void {
  let unmount: (() => void) | undefined;

  const mount = (): void => {
    const bridge = window.oprn?.agent;
    if (unmount || !bridge) return;
    let selectedAgent = false;
    let userPicked = false;
    let localReady: boolean | undefined;

    const select = (agent: boolean): void => {
      userPicked = true;
      selectedAgent = agent;
      render();
    };
    const assistantTab = el("button", {
      class: "agent-mode-tab", text: "조수", attrs: { type: "button", role: "tab" },
      dataset: { testid: "agent-mode-tab-assistant" }, on: { click: () => select(false) },
    });
    const setupLabel = el("span", { class: "agent-mode-tab-setup", text: "설정 필요", attrs: { hidden: "" } });
    const agentTab = el("button", {
      class: "agent-mode-tab", attrs: { type: "button", role: "tab" },
      dataset: { testid: "agent-mode-tab-agent" }, on: { click: () => select(true) },
      children: [el("span", { text: "에이전트" }), setupLabel],
    });
    const closeButton = el("button", {
      class: "agent-mode-close",
      text: "✕",
      attrs: { type: "button", title: "조수 접기", "aria-label": "조수 접기" },
      dataset: { testid: "agent-mode-close" },
      on: {
        click: () => {
          host.querySelector<HTMLButtonElement>(".ai-chat-collapse")?.click();
        },
      },
    });
    const tabs = el("div", {
      class: "agent-mode-tabs", attrs: { role: "tablist", "aria-label": "AI 작업 방식" }, children: [assistantTab, agentTab, closeButton],
      on: { keydown: (event) => {
        if ((event.target as HTMLElement | null)?.getAttribute("role") !== "tab") return;
        const key = (event as KeyboardEvent).key;
        if (!["ArrowLeft", "ArrowRight", "Home", "End"].includes(key)) return;
        event.preventDefault();
        const agent = key === "End" || (key !== "Home" && !selectedAgent);
        select(agent);
        (agent ? agentTab : assistantTab).focus();
      } },
    });

    function render(): void {
      const needsSetup = localReady === false;
      host.classList.toggle("is-agent-mode", selectedAgent);
      assistantTab.setAttribute("aria-selected", String(!selectedAgent));
      agentTab.setAttribute("aria-selected", String(selectedAgent));
      assistantTab.tabIndex = selectedAgent ? -1 : 0;
      agentTab.tabIndex = selectedAgent ? 0 : -1;
      setupLabel.hidden = !needsSetup;
      agentTab.title = needsSetup ? "에이전트 설치·로그인이 필요합니다" : "";
    }

    const panel = renderAgentModePanel(bridge, (ready) => {
      localReady = ready;
      if (!userPicked && ready) selectedAgent = true;
      render();
    });
    host.classList.add("has-agent-mode");
    host.prepend(tabs);
    host.append(panel.root);
    render();
    unmount = () => {
      panel.dispose();
      tabs.remove();
      panel.root.remove();
      host.classList.remove("has-agent-mode", "is-agent-mode");
      unmount = undefined;
    };
  };

  const sync = (): void => {
    if (isAgentModeEnabled() && agentModeAvailable()) mount();
    else unmount?.();
  };
  window.addEventListener(AGENT_MODE_SETTING_EVENT, sync);
  sync();
  return () => {
    window.removeEventListener(AGENT_MODE_SETTING_EVENT, sync);
    unmount?.();
  };
}
