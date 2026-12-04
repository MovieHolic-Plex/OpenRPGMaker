import { switchDatabaseActiveTab, type DatabaseTab } from "@/editor/panels/database";
import { databasePanelRootFrom } from "@/editor/panels/databaseLifeUi";
import { makeDatabaseTabIcon } from "@/editor/panels/databaseTabIcons";
import { isFieldBattleMode } from "@/project/battleMethod";
import { store } from "@/project/store";
import { el } from "@/util/dom";

export type BattleStudioTab = "animations" | "retroChoreographies" | "battleScreen" | "battleCommands" | "terrain";

const BATTLE_STUDIO_TABS: readonly { readonly id: BattleStudioTab; readonly label: string }[] = [
  { id: "retroChoreographies", label: "도트 연출" },
  { id: "battleScreen", label: "전투 화면" },
  { id: "battleCommands", label: "전투 명령" },
  { id: "terrain", label: "지형 효과" },
];

export function battleStudioNav(active: BattleStudioTab): HTMLElement {
  const fieldSpace = isFieldBattleMode(store.getCurrent());
  return el("nav", {
    class: "db-battle-studio-nav",
    attrs: { "aria-label": "전투 스튜디오" },
    dataset: { testid: "db-battle-studio-nav" },
    children: BATTLE_STUDIO_TABS.map(({ id, label }) => {
      const btn = battleStudioNavButton(id, label, active);
      if (fieldSpace && id === "retroChoreographies" && active !== "retroChoreographies") {
        btn.hidden = true;
        btn.style.display = "none";
      }
      return btn;
    }),
  });
}

export function battleStudioHeading(active: BattleStudioTab, title: string, description: string): HTMLElement {
  return el("header", {
    class: "db-battle-studio-heading",
    children: [
      el("div", {
        class: "db-battle-studio-title-block",
        children: [
          el("h3", { text: title }),
          ...(description ? [el("p", { class: "db-battle-studio-sub", text: description })] : []),
        ],
      }),
      battleStudioNav(active),
    ],
  });
}

function battleStudioNavButton(id: BattleStudioTab, label: string, active: BattleStudioTab): HTMLElement {
  const isActive = id === active;
  return el("button", {
    class: `db-battle-studio-nav-button${isActive ? " active" : ""}`,
    attrs: {
      type: "button",
      ...(isActive ? { "aria-current": "page" } : {}),
    },
    dataset: { testid: `db-battle-studio-nav-${id}` },
    children: [makeDatabaseTabIcon(id as DatabaseTab), el("span", { text: label })],
    on: {
      click: (event) => {
        if (isActive) return;
        const panelRoot = databasePanelRootFrom(event.currentTarget as HTMLElement | null);
        if (panelRoot) switchDatabaseActiveTab(id as DatabaseTab, panelRoot);
      },
    },
  });
}
