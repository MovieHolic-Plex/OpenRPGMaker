// editor/panels/canvasLiveLine.ts
// 아래 한 줄 바 바로 위의 얇은 진행 줄(방향 C, 2026-11-30, 시안 mock-C-working.png).
// 「◌ 집 짓는 중 · 실바나 마을 · 3/5 | ● 별모래 신전 ■」 — 지금 도는 일과 다른 맵에서 같이 도는 일, 그리고 멈춤 하나.
//
// 원천은 aiPresence 하나다(aiStatusBar 와 같다 — 그 줄은 2026-11-28 에 꺼졌고 이 줄이 자리를 잇는다).
// 예전 왼쪽 위 「AI 작업」 카드(aiCanvasActivity) · 오른쪽 팀 날개(aiTeamWing) · 상태 줄이 각자 말하던 것을 여기 한 줄로 모은다.
// 항목을 누르면 지도 이름표와 같은 작업 팝오버(aiPresencePopover: 자세히 · 대화 열기 · 맵에서 보기 · 멈춤)가 줄 위로 열린다.
// 넘치는 일은 「+N」 — 작업 목록(aiJobListView)을 연다. ■ 는 도는 일을 모두 멈춘다.
//
// DOM 계약: `canvas-live-line`(루트, 일이 없으면 hidden) · `canvas-live-item`(data-presence-id, data-state) ·
// `canvas-live-more` · `canvas-live-stop`.
import { editorState } from "@/editor/editorState";
import { store } from "@/project/store";
import { el } from "@/util/dom";
import { createFrameBatch } from "@/util/frameBatch";
import { markJobListEntry, toggleAiJobList } from "./aiJobListView";
import { isActive, needsUser, stopAllPresences, subscribeAiPresence, urgencyRank, type Presence } from "./aiPresence";
import { closePresencePopoverBySource, togglePresencePopover } from "./aiPresencePopover";

/** 끝난 일(적용됨)은 이 시간 뒤 줄에서 물러난다. 실패·내 차례는 사람이 처리할 때까지 남는다. */
const SETTLED_HIDE_MS = 6000;
/** 줄에 직접 놓는 일 수 — 넘치면 「+N」. */
const MAX_ITEMS = 3;

function mapNameOf(presence: Presence): string {
  if (presence.mapName) return presence.mapName;
  const map = presence.mapId ? store.getCurrent().maps[presence.mapId] : undefined;
  return map?.name ?? "";
}

/** 첫 항목은 동작을 굵게, 나머지(· 맵 · 단계)를 옅게 — 시안 mock-C-working. */
function liveLineParts(presence: Presence, lead: boolean): HTMLElement[] {
  const text = liveLineText(presence, lead);
  if (!lead) return [el("span", { class: "canvas-live-text", text })];
  const action = presence.action || presence.name;
  const rest = text.startsWith(action) ? text.slice(action.length) : "";
  return [el("span", {
    class: "canvas-live-text",
    children: [el("strong", { class: "canvas-live-action", text: rest ? action : text }), ...(rest ? [el("span", { class: "canvas-live-detail", text: rest })] : [])],
  })];
}

/** 첫 항목의 글: 「집 짓는 중 · 실바나 마을 · 3단계」. 다른 항목은 맵 이름만(점 색이 상태를 말한다). */
export function liveLineText(presence: Presence, lead: boolean): string {
  const map = mapNameOf(presence);
  if (!lead) return map || presence.name;
  const parts = [presence.action || presence.name];
  if (map) parts.push(map);
  if (presence.steps > 0 && presence.state === "working") parts.push(`${presence.steps}단계`);
  return parts.join(" · ");
}

export function mountCanvasLiveLine(host: HTMLElement): () => void {
  let presences: readonly Presence[] = [];
  let settledSince: number | null = null;
  let hiddenBySettle = false;
  let lastSignature = "";
  const items = el("div", { class: "canvas-live-items" });
  const stop = el("button", {
    class: "canvas-live-stop",
    attrs: { type: "button", title: "지금 도는 AI 작업을 모두 멈춥니다", "aria-label": "모두 멈추기" },
    dataset: { testid: "canvas-live-stop" },
    on: { click: () => { stopAllPresences(); } },
  });
  const root = el("div", {
    class: "canvas-live-line",
    attrs: { role: "status", "aria-live": "polite", "aria-label": "AI 작업 진행", hidden: "" },
    dataset: { testid: "canvas-live-line" },
    children: [items, stop],
  });
  host.append(root);

  const frame = createFrameBatch(() => renderNow());
  const render = (): void => frame.schedule();

  function renderNow(): void {
    const visible = presences.length > 0 && !hiddenBySettle;
    if (root.hidden === visible) root.hidden = !visible;
    if (!visible) { closePresencePopoverBySource("bar"); return; }
    const here = editorState.get().currentMapId;
    const ordered = [...presences].sort((a, b) => {
      // 지금 맵의 일이 앞, 그다음 급한 순.
      const ah = a.mapId === here ? 0 : 1;
      const bh = b.mapId === here ? 0 : 1;
      return ah - bh || urgencyRank(a) - urgencyRank(b);
    });
    const shown = ordered.length > MAX_ITEMS ? ordered.slice(0, MAX_ITEMS - 1) : ordered;
    const rest = ordered.slice(shown.length);
    const signature = JSON.stringify([shown.map((p) => [p.id, p.state, p.action, p.steps, p.mapId, p.mapName, p.name]), rest.length, rest.some(needsUser)]);
    if (signature !== lastSignature) {
      lastSignature = signature;
      const nodes: HTMLElement[] = [];
      shown.forEach((presence, index) => {
        if (index > 0) nodes.push(el("span", { class: "canvas-live-sep", attrs: { "aria-hidden": "true" } }));
        const lead = index === 0;
        nodes.push(el("button", {
          class: "canvas-live-item" + (lead ? " is-lead" : ""),
          attrs: { type: "button", title: `${presence.name} · ${presence.action}` },
          dataset: { testid: "canvas-live-item", presenceId: presence.id, state: presence.state, attention: String(needsUser(presence)) },
          children: [
            el("span", { class: `canvas-live-glyph${isActive(presence) && lead ? " is-spinner" : ""}`, dataset: { state: presence.state }, attrs: { "aria-hidden": "true" } }),
            ...liveLineParts(presence, lead),
          ],
          on: { click: (event) => togglePresencePopover(presence.id, event.currentTarget as HTMLElement, { source: "bar", placement: "above", barEl: root }) },
        }));
      });
      if (rest.length > 0) {
        nodes.push(el("span", { class: "canvas-live-sep", attrs: { "aria-hidden": "true" } }));
        const more = el("button", {
          class: "canvas-live-item is-more",
          attrs: { type: "button", title: "나머지 작업 모두 보기", "aria-haspopup": "dialog" },
          dataset: { testid: "canvas-live-more", attention: String(rest.some(needsUser)) },
          text: `+${rest.length}`,
          on: { click: (event) => toggleAiJobList(event.currentTarget as HTMLElement) },
        });
        markJobListEntry(more);
        nodes.push(more);
      }
      items.replaceChildren(...nodes);
    }
    stop.hidden = !presences.some(isActive);
  }

  const tick = (): void => {
    if (settledSince !== null && !hiddenBySettle && Date.now() - settledSince >= SETTLED_HIDE_MS) {
      hiddenBySettle = true;
      render();
    }
  };
  const off = subscribeAiPresence((next) => {
    presences = next;
    const settled = next.length > 0 && next.every((p) => p.state === "applied");
    if (settled) { if (settledSince === null) settledSince = Date.now(); }
    else { settledSince = null; hiddenBySettle = false; }
    render();
  });
  const offMap = editorState.subscribe(() => render());
  const timer = typeof window !== "undefined" && typeof window.setInterval === "function" ? window.setInterval(tick, 1000) : null;
  return () => {
    off();
    offMap();
    frame.cancel();
    if (timer !== null) window.clearInterval(timer);
    closePresencePopoverBySource("bar");
    root.remove();
  };
}
