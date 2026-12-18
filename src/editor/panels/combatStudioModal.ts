// editor/panels/combatStudioModal.ts
// 상단 독립 「전투 스튜디오」 모달 — 「자료집」과 동일한 Database Studio(--db-studio-*) 시각 규격·토큰을 공유한다.
// 「자료집」과 동일한 SQLite 정본(store)을 복제 없이 1:1 공유하며 양방향으로 즉시 오간다.

import "@/styles/database/index.css";
import { preloadRuntimeStyles } from "@/app/runtimeStyles";
import { handleHistoryHotkey } from "@/editor/hotkeys";
import { setSelectedRecordId } from "@/editor/panels/databaseRecordViewSession";
import { buildSvgIcon, type SvgNodeSpec } from "@/editor/panels/tileToolbarIcons";
import { isTopModal, registerModal, unregisterModal } from "@/editor/ui/modalStack";
import { store } from "@/project/store";
import { el } from "@/util/dom";
import { renderCombatStudioActionFeelTab } from "./combatStudio/combatStudioActionFeelTab";
import { renderCombatStudioArchTab } from "./combatStudio/combatStudioArchTab";
import { renderCombatStudioEnemiesTab } from "./combatStudio/combatStudioEnemiesTab";
import {
  renderCombatStudioBattleCommandsTab,
  renderCombatStudioBattleLookTab,
  renderCombatStudioChoreoTab,
  renderCombatStudioFieldTacticsTab,
  renderCombatStudioMonsterSpeciesTab,
  renderCombatStudioRtsTab,
  renderCombatStudioRulesTab,
  renderCombatStudioSrpgTab,
  renderCombatStudioTroopsTab,
} from "./combatStudio/combatStudioModules";
import {
  applyCombatStudioRequest,
  combatStudioSummaryLabel,
  getCombatStudioState,
  resolveCombatStudioSections,
  setCombatStudioSection,
  type CombatStudioOpenRequest,
  type CombatStudioSectionId,
} from "./combatStudio/combatStudioState";
import type { DatabaseTab } from "./database";

export const COMBAT_STUDIO_ICON_NODES: readonly SvgNodeSpec[] = [
  { tag: "path", attrs: { d: "M13.5 16.5L3 6V3h3l10.5 10.5" } },
  { tag: "path", attrs: { d: "M12 18l6-6M15 15l3.5 3.5M17.5 19.5l2-2" } },
  { tag: "path", attrs: { d: "M13.5 5.5L16 3h3v3l-2.5 2.5" } },
  { tag: "path", attrs: { d: "M5 13l4 4M6.5 15.5l-3 3M2.5 17.5l2 2" } },
];

const BOOK_ICON_NODES: readonly SvgNodeSpec[] = [
  { tag: "path", attrs: { d: "M4 5.5A2.5 2.5 0 0 1 6.5 3H19v16H6.5A2.5 2.5 0 0 0 4 21.5z" } },
  { tag: "path", attrs: { d: "M4 19.5A2.5 2.5 0 0 1 6.5 17H19" } },
];

const MAXIMIZE_ICON_NODES: readonly SvgNodeSpec[] = [
  { tag: "rect", attrs: { x: "4", y: "4", width: "14", height: "14", rx: "2" } },
];

const CLOSE_ICON_NODES: readonly SvgNodeSpec[] = [
  { tag: "path", attrs: { d: "M6 6l10 10M16 6L6 16" } },
];

const SECTION_ICONS: Readonly<Record<CombatStudioSectionId, readonly SvgNodeSpec[]>> = {
  arch: [
    { tag: "rect", attrs: { x: "3.5", y: "3.5", width: "6.5", height: "6.5", rx: "1.5" } },
    { tag: "rect", attrs: { x: "12", y: "3.5", width: "6.5", height: "6.5", rx: "1.5" } },
    { tag: "rect", attrs: { x: "3.5", y: "12", width: "6.5", height: "6.5", rx: "1.5" } },
    { tag: "rect", attrs: { x: "12", y: "12", width: "6.5", height: "6.5", rx: "1.5" } },
  ],
  actionFeel: COMBAT_STUDIO_ICON_NODES,
  troops: [
    { tag: "circle", attrs: { cx: "8", cy: "8", r: "3" } },
    { tag: "circle", attrs: { cx: "15", cy: "9", r: "2.5" } },
    { tag: "path", attrs: { d: "M3.5 17.5c0-2.5 2-4.5 4.5-4.5s4.5 2 4.5 4.5" } },
    { tag: "path", attrs: { d: "M13 17.5c.3-1.8 1.7-3.2 3.5-3.2 1.2 0 2.2.6 2.8 1.6" } },
  ],
  battleCommands: [
    { tag: "path", attrs: { d: "M4 6h14M4 11h14M4 16h10" } },
  ],
  choreo: [
    { tag: "path", attrs: { d: "M11 3l1.8 4.2L17 9l-4.2 1.8L11 15l-1.8-4.2L5 9l4.2-1.8z" } },
  ],
  monsterSpecies: [
    { tag: "circle", attrs: { cx: "11", cy: "11", r: "7" } },
    { tag: "path", attrs: { d: "M4 11h14" } },
    { tag: "circle", attrs: { cx: "11", cy: "11", r: "2.2" } },
  ],
  battleLook: [
    { tag: "rect", attrs: { x: "3", y: "4", width: "16", height: "12", rx: "2" } },
    { tag: "path", attrs: { d: "M8 19h6M11 16v3" } },
  ],
  fieldTactics: [
    { tag: "circle", attrs: { cx: "11", cy: "11", r: "7" } },
    { tag: "circle", attrs: { cx: "11", cy: "11", r: "3" } },
  ],
  enemies: [
    { tag: "path", attrs: { d: "M6 9a5 5 0 0 1 10 0v4a3 3 0 0 1-3 3H9a3 3 0 0 1-3-3z" } },
    { tag: "path", attrs: { d: "M8 5.5L6 3.5M14 5.5l2-2M9 11h.01M13 11h.01" } },
  ],
  rts: [
    { tag: "path", attrs: { d: "M5 3.5v15" } },
    { tag: "path", attrs: { d: "M5 4.5h11l-2.5 3.5L16 11.5H5" } },
  ],
  srpg: [
    { tag: "rect", attrs: { x: "3.5", y: "3.5", width: "15", height: "15", rx: "2" } },
    { tag: "path", attrs: { d: "M8.5 3.5v15M13.5 3.5v15M3.5 8.5h15M3.5 13.5h15" } },
  ],
  rules: [
    { tag: "path", attrs: { d: "M11 3.5c3.5 3.5 5.5 6.2 5.5 8.8a5.5 5.5 0 0 1-11 0c0-2.6 2-5.3 5.5-8.8z" } },
  ],
};

function studioIcon(nodes: readonly SvgNodeSpec[], cls = "db-cs-svg-icon"): SVGSVGElement {
  const svg = buildSvgIcon(nodes);
  svg.setAttribute("class", cls);
  return svg;
}

type ActiveCombatStudioHandle = {
  readonly close: () => void;
  readonly navigate: (req?: CombatStudioOpenRequest) => void;
};

let activeStudio: ActiveCombatStudioHandle | null = null;

export function closeCombatStudioModalIfOpen(): void {
  activeStudio?.close();
}

export function openCombatStudioModal(request?: CombatStudioOpenRequest): void {
  void preloadRuntimeStyles();

  // 자료집 모달이 열려 있는 상태에서 넘어온 경우 깔끔하게 닫고 전환한다.
  void import("./databaseModal").then(({ requestDatabaseModalClose }) => {
    requestDatabaseModalClose("battleTest");
  });

  if (activeStudio && typeof document !== "undefined" && document.querySelector("[data-testid='combat-studio-modal']")) {
    activeStudio.navigate(request);
    return;
  }
  activeStudio?.close();

  const opener = typeof document !== "undefined" && document.activeElement instanceof HTMLElement
    ? document.activeElement
    : null;
  const openerTestId = opener?.dataset.testid;

  const project0 = store.getCurrent();
  applyCombatStudioRequest(project0, request);

  const crumbGroupEl = el("span", { class: "db-cs-crumb-group" });
  const crumbSepEl = el("span", { class: "db-cs-crumb-sep", text: "›", attrs: { "aria-hidden": "true" } });
  const crumbTabEl = el("span", { class: "db-cs-crumb-tab" });
  const crumbEl = el("nav", {
    class: "db-cs-crumb",
    attrs: { "aria-label": "현재 위치" },
    children: [crumbGroupEl, crumbSepEl, crumbTabEl],
  });
  const modeChipEl = el("span", { class: "db-cs-mode-chip", dataset: { testid: "cs-active-mode-chip" } });
  const savePillEl = el("span", { class: "db-cs-save-pill", text: "● 자동 저장됨" });
  const railEl = el("nav", {
    class: "db-cs-rail",
    attrs: { "aria-label": "전투 스튜디오 모듈 목차" },
    dataset: { testid: "cs-rail" },
  });
  const mainEl = el("main", { class: "db-cs-main database-modal-body", dataset: { testid: "cs-main" } });

  let maximized = false;
  const windowEl = el("div", {
    class: "db-cs-modal-window database-modal-window",
    attrs: { role: "dialog", "aria-modal": "true", "aria-label": "전투 스튜디오" },
  });

  const openDatabaseTarget = (tab: DatabaseTab, recordId?: string): void => {
    if (recordId) {
      if (tab === "items") setSelectedRecordId("equipment", recordId);
      else if (tab === "skills") setSelectedRecordId("skills", recordId);
      else if (tab === "enemies") setSelectedRecordId("enemies", recordId);
    }
    close();
    void import("./databaseModalLazy").then(({ openDatabaseModalLazy }) => {
      openDatabaseModalLazy(tab);
    });
  };

  const bridgeToDbBtn = el("button", {
    class: "db-cs-bridge-btn",
    attrs: { type: "button", title: "자료집(세계관·대사·상점·도감)으로 전환" },
    dataset: { testid: "cs-open-database-btn" },
    children: [studioIcon(BOOK_ICON_NODES, "db-cs-btn-icon"), el("span", { text: "자료집 열기" })],
    on: {
      click: () => {
        const curSec = getCombatStudioState().activeSection;
        const targetTab: DatabaseTab = curSec === "actionFeel"
          ? (getCombatStudioState().actionFeelRosterMode === "skills" ? "skills" : "items")
          : "worldCanon";
        openDatabaseTarget(targetTab);
      },
    },
  });

  const maxBtn = el("button", {
    class: "db-cs-win-btn",
    attrs: { type: "button", title: "전체 화면 전환", "aria-label": "전투 스튜디오 전체 화면" },
    dataset: { testid: "cs-maximize-btn" },
    children: [studioIcon(MAXIMIZE_ICON_NODES)],
    on: {
      click: () => {
        maximized = !maximized;
        windowEl.classList.toggle("is-maximized", maximized);
      },
    },
  });

  const closeBtn = el("button", {
    class: "db-cs-win-btn is-close",
    attrs: { type: "button", title: "닫기 (Esc)", "aria-label": "전투 스튜디오 닫기" },
    dataset: { testid: "cs-close-btn" },
    children: [studioIcon(CLOSE_ICON_NODES)],
  });

  const topbar = el("header", {
    class: "db-cs-topbar",
    children: [
      el("div", {
        class: "db-cs-topbar-lead",
        children: [
          el("h2", { class: "db-cs-brand-title", text: "전투 스튜디오" }),
          crumbEl,
          modeChipEl,
        ],
      }),
      el("div", {
        class: "db-cs-topbar-trail",
        children: [savePillEl, bridgeToDbBtn, maxBtn, closeBtn],
      }),
    ],
  });

  const workspace = el("div", { class: "db-cs-workspace", children: [railEl, mainEl] });
  windowEl.append(topbar, workspace);

  const backdrop = el("div", {
    class: "db-cs-modal-backdrop database-modal-backdrop",
    dataset: { testid: "combat-studio-modal" },
    children: [windowEl],
  });

  const renderRailAndHeader = (): void => {
    const project = store.getCurrent();
    const sections = resolveCombatStudioSections(project);
    let currentId = getCombatStudioState().activeSection;
    if (!sections.some((s) => s.id === currentId)) {
      currentId = sections[0]?.id ?? "arch";
      setCombatStudioSection(currentId);
    }

    let currentGroup = "전투";
    let activeLabel = "";
    for (const sec of sections) {
      if (sec.groupLabel) currentGroup = sec.groupLabel;
      if (sec.id === currentId) {
        activeLabel = sec.label;
        break;
      }
    }
    const summary = combatStudioSummaryLabel(project);
    modeChipEl.textContent = summary;
    crumbGroupEl.textContent = currentGroup;
    crumbTabEl.textContent = activeLabel;

    const railNodes: HTMLElement[] = [];
    for (const sec of sections) {
      if (sec.groupLabel) {
        railNodes.push(el("div", { class: "db-cs-rail-group-label", text: sec.groupLabel }));
      }
      const isAct = sec.id === currentId;
      railNodes.push(
        el("button", {
          class: `db-cs-rail-btn${isAct ? " is-active" : ""}`,
          attrs: { type: "button", "aria-current": isAct ? "page" : "false" },
          dataset: { testid: `cs-tab-${sec.id}`, axis: sec.axis },
          children: [
            el("span", {
              class: "db-cs-rail-icon",
              children: [studioIcon(SECTION_ICONS[sec.id], "db-cs-rail-svg")],
            }),
            el("span", { class: "db-cs-rail-label", text: sec.label }),
            ...(sec.tag ? [el("span", { class: "db-cs-rail-tag", text: sec.tag })] : []),
          ],
          on: {
            click: () => {
              if (getCombatStudioState().activeSection === sec.id) return;
              setCombatStudioSection(sec.id);
              renderAll();
            },
          },
        }),
      );
    }
    railEl.replaceChildren(...railNodes);
  };

  const renderSectionBody = (): void => {
    const curId: CombatStudioSectionId = getCombatStudioState().activeSection;
    const isBleed = curId === "actionFeel" || curId === "enemies" || curId === "troops" || curId === "battleCommands";
    mainEl.classList.toggle("is-bleed", isBleed);
    mainEl.replaceChildren();

    switch (curId) {
      case "arch":
        renderCombatStudioArchTab(mainEl, {
          onStructureChange: () => renderAll(),
          onNavigateSection: (sec) => {
            setCombatStudioSection(sec);
            renderAll();
          },
          onCloseForPlay: () => close(),
        });
        break;
      case "actionFeel":
        renderCombatStudioActionFeelTab(mainEl, {
          onOpenDatabaseRecord: (tab, recId) => openDatabaseTarget(tab, recId),
        });
        break;
      case "enemies":
        renderCombatStudioEnemiesTab(mainEl, {
          onOpenDatabaseRecord: (tab, recId) => openDatabaseTarget(tab, recId),
          onCloseForPlay: () => close(),
        });
        break;
      case "rts":
        renderCombatStudioRtsTab(mainEl);
        break;
      case "srpg":
        renderCombatStudioSrpgTab(mainEl, { onCloseStudio: () => close() });
        break;
      case "troops":
        renderCombatStudioTroopsTab(mainEl);
        break;
      case "battleCommands":
        renderCombatStudioBattleCommandsTab(mainEl);
        break;
      case "choreo":
        renderCombatStudioChoreoTab(mainEl);
        break;
      case "monsterSpecies":
        renderCombatStudioMonsterSpeciesTab(mainEl);
        break;
      case "battleLook":
        renderCombatStudioBattleLookTab(mainEl);
        break;
      case "fieldTactics":
        renderCombatStudioFieldTacticsTab(mainEl);
        break;
      case "rules":
        renderCombatStudioRulesTab(mainEl);
        break;
    }
  };

  const renderAll = (): void => {
    renderRailAndHeader();
    renderSectionBody();
  };

  const unsubscribeAutoSave = store.subscribeAutoSave((state) => {
    if (state.kind === "saving") savePillEl.textContent = "● 저장 중…";
    else if (state.kind === "error") savePillEl.textContent = "⚠ 저장 확인 필요";
    else savePillEl.textContent = "● 자동 저장됨";
  });

  const onKeyDown = (ev: KeyboardEvent): void => {
    if (!isTopModal(backdrop)) return;
    if (handleHistoryHotkey(ev)) return;
    if (ev.key === "Escape") {
      ev.preventDefault();
      ev.stopPropagation();
      close();
    }
  };

  let closed = false;
  function close(): void {
    if (closed) return;
    closed = true;
    unsubscribeAutoSave();
    document.removeEventListener("keydown", onKeyDown, true);
    unregisterModal(backdrop);
    backdrop.remove();
    if (activeStudio === handle) activeStudio = null;
    if (opener && opener.isConnected) {
      opener.focus();
    } else if (openerTestId && typeof document !== "undefined") {
      document.querySelector<HTMLElement>(`[data-testid="${openerTestId}"]`)?.focus();
    }
  }

  closeBtn.addEventListener("click", close);
  backdrop.addEventListener("mousedown", (ev) => {
    if (ev.target === backdrop) close();
  });

  const handle: ActiveCombatStudioHandle = {
    close,
    navigate: (req) => {
      applyCombatStudioRequest(store.getCurrent(), req);
      renderAll();
    },
  };
  activeStudio = handle;

  document.body.append(backdrop);
  registerModal(backdrop, close);
  document.addEventListener("keydown", onKeyDown, true);
  renderAll();
  closeBtn.focus();
}
