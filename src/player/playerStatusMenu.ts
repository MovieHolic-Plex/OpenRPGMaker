import { currentObjectiveText } from "@/player/zoneFeedback";
import { getSessionPluginHost } from "@/player/plugins/pluginHost";
import { renderPluginUiNode } from "@/player/plugins/uiRenderer";
import { resolvePluginGameTheme } from "@/player/plugins/gameUiTheme";
import { fieldGuidesOn, objectiveSentence } from "@/player/objectiveTarget";
import { dialogueUiLocale, dialogueUiText } from "@/player/dialogueUiStrings";
import { runtimeUiLocale } from "@/player/runtimeUiStrings";
import { formatStatusMenuControlsForDevice, type InputDeviceKind } from "@/player/inputGlyphs";
import { defaultDialogueSystem, resolveDialogueSystem, type AuthoredDialogueSystem } from "@/project/dialogueSystem";
import { usesMonsterParty } from "@/player/playerMonsterPartyModel";
import {
  createPlayerStatusMenuSnapshot,
  isStatusMenuGroupEntryId,
  statusMenuCommandGroupLabel,
  statusMenuCommandSummary,
  statusMenuRailIdForCommand,
  type StatusMenuCommandId,
  type StatusMenuGroupEntryId,
  type StatusMenuRailId,
  type PlayerStatusMenuPartyRow,
  type PlayerStatusMenuSnapshot,
  type StatusMenuCommand,
} from "@/player/playerStatusMenuModel";
import { resolveAssetResourceUrl } from "@/assets/generatedAssetResourceResolver";
import { createStatusMenuDetail, type StatusMenuDetail, type StatusMenuDetailOptions } from "@/player/playerStatusMenuDetails";
import { renderStatusMenuDetailPanel } from "@/player/playerStatusMenuDetailRenderer";
import { applySystemGraphic, markClassicWindowSkin } from "@/player/systemGraphics";
import { findCharsetAsset } from "@/assets/charsetCatalog";
import { applyCharsetFrameCrop } from "@/assets/charsetFrameCrop";
import { resolvePlayerSpriteResource } from "@/player/playerSpriteResources";
import { resolveActorAppearance } from "@/project/characterAppearances";
import { menuSkinFor } from "@/player/menuSkins/registry";
import { resolveVnLook, vnLookAttributes } from "@/project/vnLook";
import { partyWalker } from "@/player/partyWalker";
import type { PlayerStatusMenuActions, PlayerStatusMenuOptions } from "@/player/playerStatusMenuTypes";
import { el } from "@/util/dom";
import { stampEmeraldSurface } from "@/player/emeraldSurfaces";
import { resolvePlayResolution } from "@/project/playResolution";

export {
  createPlayerStatusMenuSnapshot,
  listStatusMenuCommandIds,
  STATUS_MENU_COMMAND_IDS,
  statusMenuCommandLabel,
} from "@/player/playerStatusMenuModel";
export type { StatusMenuCommandId } from "@/player/playerStatusMenuModel";

export function renderPlayerStatusMenu(options: PlayerStatusMenuOptions): HTMLElement {
  const selectedCommand = options.selectedCommand ?? "items";
  const mode = options.mode ?? "main";
  const waitModeEnabled = options.waitModeEnabled ?? true;
  const snapshot = createPlayerStatusMenuSnapshot(options.project, options.session, {
    waitModeEnabled,
  });
  // 스킨(자료집 → 시스템 → 화면)은 DOM 골격을 바꾸지 않는다 — 루트 속성만 쓰고 CSS 가 배치·색·아이콘을 갈아입는다.
  // 렌더러가 갈라지는 곳은 첫 화면(landing)·사이드 파티·허브 요약뿐이다. 기본 workbench 는 지금 화면 그대로.
  const skin = menuSkinFor(options.project);
  const panel = el("div", {
    class: "main-menu oprn-status-menu system-panel",
    attrs: {
      "aria-label": "플레이어 상태 메뉴",
      "aria-modal": "true",
      role: "dialog",
    },
    dataset: {
      testid: "main-menu",
      statusMenuScreen: mode,
      statusMenuLayout: "workbench",
      menuSkin: skin.id,
      menuSkinTone: skin.tone,
      menuSkinLanding: skin.landing,
      menuSkinIcons: skin.railIcons,
      menuSkinRail: skin.railStyle,
      ...(skin.partyStats ? { menuSkinStats: "true" } : {}),
    },
  });
  // 미연시 대사창 룩과 같은 색·모서리·그림자 토큰(uiTheme=match). 룩이 없거나 legacy 면 아무것도 심지 않는다(옛 청색 창 그대로).
  const vnLook = resolveVnLook(options.project);
  if (vnLook?.uiTheme === "match") {
    const attrs = vnLookAttributes(vnLook);
    panel.dataset.vnTheme = "match";
    for (const [name, value] of Object.entries(attrs.vars)) panel.style.setProperty(name, value);
  }
  const emerald = stampEmeraldSurface(panel, options.project, "menu");
  if (emerald) {
    panel.dataset.emeraldPage = selectedCommand === "monsters"
      ? options.monsterInstanceId ? "summary" : options.monsterView === "box" ? "box" : "party"
      : selectedCommand === "monster-dex"
        ? options.campaignSpeciesId ? "dex-detail" : "dex-list"
      : selectedCommand === "items"
        ? options.targetItemId ? "item-target" : options.itemActionId ? "item-context" : "bag"
        : selectedCommand;
    panel.dataset.bagPocket = usesMonsterParty(options.project) ? options.inventoryView?.pocket ?? "items" : options.inventoryView?.filter ?? "all";
    panel.style.setProperty("--emerald-command-count", String(snapshot.commands.length));
  }
  // 메뉴 스킨은 전부 320×240 논리 무대 기준으로 짰다. 고해상도 프로젝트(연애 프리셋 1024×768 등)에서는 무대를 꽉 채운 창 안에
  // 글자·레일이 원래 크기 그대로라 1280×720 에서 10px 남짓으로 눌렸다(2026-10-25 S6 club-festival). 정수배로 키워 같은 배치를 그린다.
  const stageRes = options.stageResolution ?? resolvePlayResolution(options.project.system);
  const zoom = statusMenuZoom(stageRes);
  if (!emerald && zoom > 1) {
    panel.dataset.menuZoom = String(zoom);
    panel.style.setProperty("--status-menu-zoom", String(zoom));
  }
  if (!emerald && stageRes.height < 210) panel.dataset.menuShort = "true";
  if (!emerald && stageRes.width < 260) panel.dataset.menuNarrow = "true";
  // 도트 스킨 명령 창은 높이를 항목 수로 잡는다(pixelWindows.css --px-dock-h) — 7항목 연애 메뉴에서 「타이틀로」 가 창 밖으로 나갔다(R10).
  panel.style.setProperty("--status-menu-command-count", String(snapshot.commands.length));
  applySystemGraphic(panel);
  // Keep authored metadata while the shared runtime palette paints the menu.
  panel.style.removeProperty("border-image-source");
  panel.style.removeProperty("border-image-slice");
  // 고전 윈도스킨 게임은 메뉴 창(명령·파티·상세·돈)도 같은 그림으로 — 칠은 windowSkinSurfaces.css.
  markClassicWindowSkin(panel, options.project);

  if (mode === "function") panel.classList.add("status-menu-detail-focus");
  const detail = createStatusMenuDetail(statusMenuDetailOptions(options, selectedCommand));
  const presentation = selectedCommand === "to-title"
    ? "confirmation-card"
    : isStatusMenuGroupEntryId(selectedCommand)
      ? "context-tray"
      : "work-panel";
  // 사이드 파티(스킨 옵션)는 작업 패널에서만 — 트레이·확인 카드·대상 선택은 파티 정보를 따로 갖거나 필요 없다.
  // Effects, equipment comparisons and tabbed pages need the full detail layout.
  // Never hide decision-making information to make room for a second party view.
  const needsFullDetail = Boolean(detail.layout?.startsWith("campaign-")) || selectedCommand === "options" || selectedCommand === "items" || selectedCommand === "gallery" || selectedCommand === "endings" || selectedCommand === "backlog" || Boolean(detail.tabs?.length) || detail.entries.some((entry) => entry.statDelta || entry.facts?.length || entry.sheet);
  const sideParty = skin.sideParty && !snapshot.relationship && !snapshot.story && !needsFullDetail && mode === "function" && presentation === "work-panel" && !options.targetItemId
    ? renderSidePartyMini(options.project, snapshot)
    : undefined;
  const plainSaveList = (selectedCommand === "save" || selectedCommand === "load")
    && !options.slots.some((slot) => slot.kind === "present" && slot.snapshot.monsterSummary);
  const detailPanel = renderStatusMenuDetailPanel(options.project, detail, {
    selectedActionIndex: options.selectedDetailActionIndex,
    // 쇼케이스는 작업 패널에서만 — 트레이·확인 카드는 명령 버튼 목록이라 그릴 그림이 없다.
    // 저장·불러오기는 행이 장소·플레이 시간·레벨을, 아래 안내 줄이 저장 날짜를 보인다 — 같은 저장 정보를 요약으로 한 번 더 그리지 않는다(2026-11-14 QA minor 9).
    showcase: (!detail.layout?.startsWith("campaign-") || detail.layout === "campaign-box") && selectedCommand !== "options" && !plainSaveList && !options.targetItemId && presentation === "work-panel",
    side: sideParty,
  });
  detailPanel.dataset.statusMenuPresentation = presentation;
  detailPanel.dataset.statusMenuCommand = selectedCommand;
  if (emerald && panel.dataset.emeraldPage !== "party" && panel.dataset.emeraldPage !== "box") {
    const listEl = detailPanel.querySelector<HTMLElement>(".status-menu-detail-list:not(:has(.with-vitals, .has-description))");
    if (listEl) {
      listEl.style.setProperty("--oprn-menu-row-step", "32px");
      listEl.style.height = "min(100%, round(down, 100%, 32px))";
    }
  }
  if (emerald && selectedCommand === "items" && !options.targetItemId) {
    detailPanel.append(el("div", { class: "emerald-bag", attrs: { role: "img", "aria-label": "가방" }, children: [
      el("span", { class: "emerald-bag-handle" }), el("span", { class: "emerald-bag-pocket" }),
    ] }));
    // 포켓 표시: 가방 그림 아래 점 다섯, 제목 양옆 ◀ ▶(좌우 키·누르기 모두 같은 전환). 목록 단계(행동 화면 제외)에서만 보인다.
    const pockets = detail.pockets;
    if (pockets?.length && !options.itemActionId) {
      const at = Math.max(0, pockets.findIndex((pocket) => pocket.selected));
      const arrow = (glyph: string, label: string, side: "prev" | "next", delta: number): HTMLElement => el("button", {
        class: `emerald-bag-arrow emerald-bag-arrow-${side}`, text: glyph,
        attrs: { type: "button", "aria-label": label, tabindex: "-1" }, dataset: { testid: `bag-pocket-${side}` },
        on: { click: () => pockets[(at + delta + pockets.length) % pockets.length]?.onActivate?.() },
      });
      detailPanel.append(
        arrow("◀", "이전 포켓", "prev", -1), arrow("▶", "다음 포켓", "next", 1),
        el("div", { class: "emerald-bag-dots", attrs: { role: "tablist", "aria-label": "가방 포켓" }, children: pockets.map((pocket) => el("button", {
          class: `emerald-bag-dot${pocket.selected ? " active" : ""}${pocket.count === 0 ? " empty" : ""}`,
          attrs: { type: "button", role: "tab", "aria-selected": String(pocket.selected), "aria-label": `${pocket.label} ${pocket.count}종`, title: pocket.label, tabindex: "-1" },
          dataset: { testid: pocket.testId }, on: { click: () => pocket.onActivate?.() },
        })) }),
      );
    }
  }
  // 첫 화면이 작업 패널이 아닌 스킨(파티 퍼스트·허브·시트)은 main 모드에서 작업 패널을 그리지 않는다.
  const landingOnly = mode === "main" && skin.landing !== "work";
  if (mode === "main") {
    detailPanel.setAttribute("inert", "");
  }
  const showParty = selectedCommand === "party-menu" && !landingOnly;
  panel.classList.toggle("has-party-overview", showParty);
  panel.append(
    el("header", {
      class: "status-menu-header",
      children: [
        el("span", { class: "status-menu-heading", text: "메뉴" }),
        el("span", { class: "status-menu-location", text: options.project.maps[options.session.currentMapId]?.name ?? "" }),
        ...(snapshot.chapterLabel
          ? [el("span", { class: "status-menu-chapter", text: snapshot.chapterLabel, dataset: { testid: "status-menu-chapter" } })]
          : []),
        // 관계 중심(연애) 게임은 돈을 쓰지 않는다 — 머리줄에 「0G」 를 두지 않는다(첫사랑 VQA 1차).
        // 돈을 쓰지 않는 게임(공포·이야기)도 「0G」 를 두지 않는다(J88).
        ...(!(snapshot.showGold ?? !snapshot.relationship) ? [] : [el("span", { class: "status-menu-gold", text: snapshot.goldLabel, dataset: { testid: "status-menu-gold" } })]),
        // 연애 게임에서는 플레이 시간 알약도 뜻이 없다 — 관계 패널이 머리줄을 대신한다(첫사랑 VQA 2차).
        ...(snapshot.relationship ? [] : [el("span", { class: "status-menu-time", text: snapshot.timeLabel, dataset: { testid: "status-menu-time" } })]),
      ],
    }),
    el("div", {
      class: "status-menu-sidebar",
      dataset: { testid: "status-menu-sidebar" },
      children: [
        renderCommandRail({
          project: options.project,
          session: options.session,
          snapshot,
          selectedCommand,
          actions: options.actions,
          summaries: skin.landing === "hub" ? { slots: options.slots, waitModeEnabled } : undefined,
        }),
      ],
    }),
    ...(landingOnly
      ? [withObjectiveCard(options.project, options.session, snapshot.relationship
        ? renderRelationshipOverview(options.project, options.session, snapshot)
        : snapshot.story
          ? renderStoryOverview(options.project, options.session, snapshot)
        : skin.landing === "hub"
          ? renderPartyStrip(options.project, snapshot)
          // 사이드 시트는 140px 폭에 4행이라 얼굴을 22px 로 줄인다(파티 퍼스트는 30px).
          : renderPartyOverview(options.project, snapshot, skin.landing === "sheet" ? 22 : 30, skin.partyArt === "character" ? options.session : undefined, skin.partyStats === true))]
      : [detailPanel]),
    ...(showParty ? [renderPartyPanel(options.project, snapshot)] : []),
    renderFooter(
      mode,
      options.message ?? (mode === "function"
        ? selectedEntryDescription(detail, options.selectedDetailActionIndex) ?? interactiveHint(detail)
        : selectedCommand === "items" ? "목록 끝에서 분류·정렬 변경 (본문에서 ↑ 두 번)" : undefined),
      skin.railColumns, skin.id === "field-list",
      options.message === undefined && mode === "function" && selectedEntryDescription(detail, options.selectedDetailActionIndex) !== undefined ? "description" : undefined,
      { ...(resolveDialogueSystem(options.project) ?? defaultDialogueSystem()), language: runtimeUiLocale(options.project) },
      mode === "function" && detail.entries.filter((entry) => entry.onActivate && !entry.disabled)[options.selectedDetailActionIndex ?? -1]?.onAdjust !== undefined,
    )
  );
  panel.append(statusMenuDebug(selectedCommand, mode));
  return panel;
}

const activePluginMenuTabBySession = new WeakMap<object, string>();

/**
 * Mounts a crisp 1× unscaled floating dock of active plugin menu tabs (Phase 2) onto the menu's viewport
 * (or the menu panel itself in headless/unit tests) and auto-cleans it when `panel` is removed from DOM.
 */
export function attachPluginMenuTabs(
  panel: HTMLElement,
  project: PlayerStatusMenuOptions["project"],
  session: PlayerStatusMenuOptions["session"],
  viewport?: HTMLElement | null,
): void {
  const host = viewport ?? panel;
  host.querySelector('[data-testid="plugin-menu-dock"]')?.remove();
  // Hub menu renders plugin tabs natively inside `.hub-sys .btns` and full `.hub-plugin` pages.
  if (panel.dataset.hubMenu === "true") return;
  const pluginHost = getSessionPluginHost(session);
  const pluginMenuTabs = pluginHost?.listMenuTabs() ?? [];
  if (!pluginHost || pluginMenuTabs.length === 0) return;

  const theme = resolvePluginGameTheme(project, "hud");
  const dock = el("div", { dataset: { testid: "plugin-menu-dock", playInputOwner: "play-ui" } });
  dock.style.position = "absolute";
  dock.style.left = "calc(var(--play-stage-left, 0px) + 24px)";
  dock.style.top = "calc(var(--play-stage-top, 0px) + var(--play-stage-height, 100%) - 84px)";
  dock.style.transform = "translateY(-100%)";
  dock.style.maxWidth = "calc(var(--play-stage-width, 100%) - 48px)";
  dock.style.zIndex = "75";
  dock.style.display = "flex";
  dock.style.flexDirection = "column";
  dock.style.alignItems = "flex-start";
  dock.style.gap = "6px";
  dock.style.pointerEvents = "auto";
  // Prevent clicks inside the plugin dock from bubbling to viewport/menu redraw listeners.
  for (const evName of ["pointerdown", "mousedown", "click"] as const) {
    dock.addEventListener(evName, (e) => e.stopPropagation());
  }

  const contentHost = el("div", { dataset: { testid: "plugin-menu-tab-body" } });
  contentHost.style.minWidth = "280px";
  contentHost.style.maxWidth = "440px";
  contentHost.style.maxHeight = "380px";
  contentHost.style.overflow = "auto";
  contentHost.hidden = true;

  const bar = el("div", { dataset: { testid: "plugin-menu-tabs" } });
  bar.style.display = "flex";
  bar.style.flexWrap = "wrap";
  bar.style.alignItems = "center";
  bar.style.gap = "5px";
  bar.style.padding = "5px 9px";
  bar.style.borderRadius = theme.panelRadius;
  bar.style.background = theme.panelBg;
  bar.style.color = theme.toneColor.default;
  bar.style.border = theme.panelBorder;
  bar.style.boxShadow = theme.panelShadow;
  bar.style.fontFamily = theme.fontSmall;
  bar.style.textShadow = theme.textShadow;

  const caption = el("span", { text: "확장" });
  caption.style.fontSize = "11px";
  caption.style.color = theme.accent;
  caption.style.marginRight = "4px";
  bar.append(caption);

  const allowedAssets = new Set(Object.keys(project.assets.uploaded));
  const buttons = new Map<string, HTMLButtonElement>();
  let activeKey = "";

  const syncActiveStyles = (): void => {
    for (const [key, b] of buttons) {
      const on = key === activeKey;
      b.style.background = on ? theme.cellSelectedBg : theme.cellBg;
      b.style.border = on ? theme.cellSelectedBorder : theme.cellBorder;
      b.style.color = on ? theme.accent : theme.toneColor.default;
    }
  };

  const renderTabContent = (pluginId: string, pluginName: string, tabId: string): void => {
    const key = `${pluginId}:${tabId}`;
    activeKey = key;
    activePluginMenuTabBySession.set(session, key);
    const node = pluginHost.renderMenuTab(pluginId, tabId, allowedAssets);
    contentHost.replaceChildren();
    if (node) {
      contentHost.hidden = false;
      contentHost.append(
        renderPluginUiNode(node, {
          provenanceLabel: pluginName,
          theme,
          resolveResourceUrl: (id) => project.assets.uploaded[id]?.dataUrl,
          onAction: (actionId, payload) => {
            pluginHost.dispatchMenuTabAction(pluginId, tabId, actionId, payload);
            renderTabContent(pluginId, pluginName, tabId);
          },
        }),
      );
    } else {
      contentHost.hidden = true;
    }
    syncActiveStyles();
  };

  const openTab = (pluginId: string, pluginName: string, tabId: string): void => {
    const key = `${pluginId}:${tabId}`;
    if (activeKey === key) {
      activeKey = "";
      activePluginMenuTabBySession.delete(session);
      contentHost.hidden = true;
      contentHost.replaceChildren();
      syncActiveStyles();
      return;
    }
    renderTabContent(pluginId, pluginName, tabId);
  };

  for (const entry of pluginMenuTabs) {
    const key = `${entry.pluginId}:${entry.tab.id}`;
    const btn = el("button", {
      text: entry.tab.label,
      attrs: { type: "button" },
      dataset: { testid: `plugin-menu-tab-${entry.pluginId}-${entry.tab.id}` },
    }) as HTMLButtonElement;
    btn.style.padding = "3px 9px";
    btn.style.fontSize = "11px";
    btn.style.fontFamily = theme.fontSmall;
    btn.style.textShadow = theme.textShadow;
    btn.style.borderRadius = theme.buttonRadius;
    btn.style.border = theme.cellBorder;
    btn.style.background = theme.cellBg;
    btn.style.color = theme.toneColor.default;
    btn.style.cursor = "pointer";
    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      openTab(entry.pluginId, entry.pluginName, entry.tab.id);
    });
    buttons.set(key, btn);
    bar.append(btn);
  }

  // Restore currently selected plugin tab across menu redraws.
  const prevKey = activePluginMenuTabBySession.get(session);
  if (prevKey) {
    const match = pluginMenuTabs.find((e) => `${e.pluginId}:${e.tab.id}` === prevKey);
    if (match) renderTabContent(match.pluginId, match.pluginName, match.tab.id);
  }

  dock.append(contentHost, bar);
  host.append(dock);

  // Auto-remove dock when the status menu panel is closed/removed from its parent.
  const menuParent = panel.parentElement;
  if (viewport && menuParent && typeof MutationObserver !== "undefined") {
    const observer = new MutationObserver(() => {
      if (!menuParent.querySelector('[data-testid="main-menu"]')) {
        activePluginMenuTabBySession.delete(session);
        dock.remove();
        observer.disconnect();
      }
    });
    observer.observe(menuParent, { childList: true });
  }
}

/** 메뉴 옵션 → 상세 목록 옵션(옛 메뉴와 허브 메뉴가 같은 항목·같은 동작을 쓴다). */
export function statusMenuDetailOptions(options: PlayerStatusMenuOptions, selectedCommand: StatusMenuRailId): StatusMenuDetailOptions {
  return {
    project: options.project,
    session: options.session,
    selectedCommand,
    slots: options.slots,
    autosave: options.autosave,
    onLoadAutosave: options.actions.onLoadAutosave,
    waitModeEnabled: options.waitModeEnabled ?? true,
    inventoryView: options.inventoryView,
    onInventoryViewChange: options.actions.onInventoryViewChange,
    onOptionsChanged: options.actions.onOptionsChanged,
    onToggleWait: options.actions.onToggleWait,
    onRest: options.actions.onRest,
    targetItemId: options.targetItemId,
    skillActorId: options.skillActorId,
    selectedSkillId: options.selectedSkillId,
    growthTab: options.growthTab,
    onSelectGrowthTab: options.actions.onSelectGrowthTab,
    onGrowthMutation: options.actions.onGrowthMutation,
    equipmentActorId: options.equipmentActorId,
    equipmentSlotId: options.equipmentSlotId,
    formationActorId: options.formationActorId,
    battleReportIndex: options.battleReportIndex,
    onSelectBattleReport: options.actions.onSelectBattleReport,
    bestiaryEntryId: options.bestiaryEntryId,
    onSelectBestiaryEntry: options.actions.onSelectBestiaryEntry,
    campaignSpeciesId: options.campaignSpeciesId,
    onSelectCampaignSpecies: options.actions.onSelectCampaignSpecies,
    dexPage: options.dexPage,
    onDexPage: options.actions.onDexPage,
    monsterView: options.monsterView,
    monsterInstanceId: options.monsterInstanceId,
    monsterCollect: options.monsterCollect,
    onSelectMonster: options.actions.onSelectMonster,
    lifeLedgerTab: options.lifeLedgerTab,
    confirmSaveSlot: options.confirmSaveSlot,
    confirmToTitle: options.confirmToTitle,
    confirmQuitGame: options.confirmQuitGame,
    optionsSubscreen: options.optionsSubscreen,
    capturingKeyAction: options.capturingKeyAction,
    onOpenKeyBindings: options.actions.onOpenKeyBindings,
    onStartKeyCapture: options.actions.onStartKeyCapture,
    onResetKeyBindings: options.actions.onResetKeyBindings,
    onQuitGame: options.actions.onQuitGame,
    saveEnabled: options.saveEnabled,
    onSaveSlot: options.actions.onSaveSlot,
    onLoadSlot: options.actions.onLoadSlot,
    onSelectItemTarget: options.actions.onSelectItemTarget,
    onUseItem: options.actions.onUseItem,
    itemActionId: options.itemActionId,
    canUseItemOnFacedTarget: options.canUseItemOnFacedTarget,
    onOpenItemActions: options.actions.onOpenItemActions,
    onCombineItems: options.actions.onCombineItems,
    onUseItemOnFacedTarget: options.actions.onUseItemOnFacedTarget,
    onToggleSkillLoadout: options.actions.onToggleSkillLoadout,
    onSelectSkillActor: options.actions.onSelectSkillActor,
    onSelectSkill: options.actions.onSelectSkill,
    onSelectEquipmentActor: options.actions.onSelectEquipmentActor,
    onSelectEquipmentSlot: options.actions.onSelectEquipmentSlot,
    onEquipItem: options.actions.onEquipItem,
    onUnequipItem: options.actions.onUnequipItem,
    onOptimizeEquipment: options.actions.onOptimizeEquipment,
    onSelectStatusActor: options.actions.onSelectStatusActor,
    onToggleRow: options.actions.onToggleRow,
    onSelectFormationActor: options.actions.onSelectFormationActor,
    onMoveFormationActor: options.actions.onMoveFormationActor,
    onToggleMonsterView: options.actions.onToggleMonsterView,
    onMonsterCollect: options.actions.onMonsterCollect,
    onMoveMonster: options.actions.onMoveMonster,
    onTakeHeldItem: options.actions.onTakeHeldItem,
    onUseMonsterFieldSkill: options.actions.onUseMonsterFieldSkill,
    onReplacePendingMonsterSkill: options.actions.onReplacePendingMonsterSkill,
    onRejectPendingMonsterSkill: options.actions.onRejectPendingMonsterSkill,
    onSelectLifeLedgerTab: options.actions.onSelectLifeLedgerTab,
    onLifeLedgerMutation: options.actions.onLifeLedgerMutation,
    readLive: options.readLive,
    placementDirection: options.placementDirection,
    getPlacementDirection: options.getPlacementDirection,
    getScene: options.getScene,
    onCommand: options.actions.onCommand,
  };
}

type CommandRailRenderOptions = {
  readonly project: PlayerStatusMenuOptions["project"];
  readonly session: PlayerStatusMenuOptions["session"];
  readonly snapshot: PlayerStatusMenuSnapshot;
  readonly selectedCommand: StatusMenuRailId;
  readonly actions: PlayerStatusMenuActions;
  /** 허브 타일: 명령마다 한 줄 요약(몇 종·몇 명·하위 명령)을 라벨 아래에 단다. */
  readonly summaries?: { readonly slots: PlayerStatusMenuOptions["slots"]; readonly waitModeEnabled: boolean };
};

function renderCommandRail(options: CommandRailRenderOptions): HTMLElement {
  const selectedRailId = statusMenuRailIdForCommand(options.selectedCommand, options.project, options.session);
  const selectedRailIndex = Math.max(0, options.snapshot.commands.findIndex((command) => command.id === selectedRailId));
  const rail = el("nav", {
    class: "status-menu-command-rail status-menu-primary-dock",
    attrs: {
      role: "menu",
      "aria-label": "게임 메뉴",
      tabindex: "0",
      "aria-activedescendant": `status-menu-command-${selectedRailId}`,
      // y 픽셀은 workbench 행 간격(26px) 기준. 행 높이가 다른 스킨(평탄 레일)은 index 로 자기 간격을 곱한다.
      // rail-count 는 workbench 레일이 행 높이를 남은 세로 길이로 나누는 데 쓴다(statusMenuEdgeDock.css) —
      // 8명령이 240px 판에서 23px 고정 행으로 넘쳐 「설정」이 도움말 줄을 덮고 「타이틀로」가 화면 밖으로 나갔다(2026-10-31 jb3a jrpg).
      style: `--status-menu-cursor-y:${selectedRailIndex * 26}px;--status-menu-cursor-index:${selectedRailIndex};--status-menu-rail-count:${Math.max(1, options.snapshot.commands.length)}`,
    },
    dataset: { testid: "status-menu-command-rail" },
  });
  for (const command of options.snapshot.commands) {
    // 그룹 라벨은 role=menu 의 자식이지만 menuitem 이 아니다(커서가 멈추지 않음).
    // 커서 이동은 snapshot.commands 배열 순서를 쓰므로 라벨 노드는 내비게이션에 영향이 없다.
    if (command.groupStart) {
      rail.append(el("div", {
        class: "status-menu-command-group-label",
        text: statusMenuCommandGroupLabel(command.groupId),
        attrs: { "aria-hidden": "true" },
        dataset: { testid: `status-menu-command-group-${command.groupId}` },
      }));
    }
    const label = command.label.replace(/\s*▸\s*$/u, "");
    const selected = command.id === selectedRailId;
    const button = el("button", {
      class: "status-menu-command",
      attrs: {
        id: `status-menu-command-${command.id}`,
        role: "menuitem",
        "aria-label": label,
        "aria-current": selected ? "true" : "false",
        tabindex: selected ? "0" : "-1",
      },
      dataset: { testid: `status-menu-command-${command.id}` },
      children: [
        el("span", {
          class: "status-menu-command-icon",
          attrs: { "aria-hidden": "true" },
          dataset: {
            testid: `status-menu-command-icon-${command.id}`,
            icon: statusMenuCommandIcon(command.id),
            // 컬러 아이콘 스킨의 CSS 가 배경 이미지를 고르는 이름. 글리프(data-icon)는 기본 스킨용으로 남긴다.
            iconName: statusMenuCommandIconName(command.id),
          },
        }),
        el("span", { class: "status-menu-command-label", text: label }),
        ...(options.summaries
          ? [el("span", {
              class: "status-menu-command-summary",
              text: statusMenuCommandSummary(command.id, options.project, options.session, options.summaries.slots, options.summaries.waitModeEnabled),
              dataset: { testid: `status-menu-command-summary-${command.id}` },
            })]
          : []),
        ...(command.opensGroup
          ? [el("span", { class: "status-menu-command-legacy-suffix", text: " ▸", attrs: { "aria-hidden": "true" } })]
          : []),
      ],
      on: { click: () => runCommand(command, options.actions) },
    });
    if (command.destructive) button.classList.add("destructive");
    if (selected) button.classList.add("selected");
    rail.append(button);
  }
  return rail;
}

function statusMenuCommandIcon(commandId: StatusMenuRailId): string {
  switch (commandId) {
    case "items": return "◇";
    case "skills": return "✦";
    case "equipment": return "◈";
    case "party-menu": return "●●";
    case "record-menu": return "▤";
    case "options":
    case "system-menu": return "⚙";
    case "status": return "○";
    case "row": return "↔";
    case "formation": return "◆";
    case "monsters": return "♢";
    case "monster-dex": return "▣";
    case "region-map": return "▧";
    case "campaign-progress": return "◆";
    case "trainer-card": return "▤";
    case "battle-reports": return "▤";
    case "bestiary": return "✦";
    case "quests": return "✓";
    case "relationships": return "∞";
    case "gallery": return "▣";
    case "life-ledger": return "▦";
    case "endings": return "★";
    case "backlog": return "≡";
    case "journal": return "✎";
    case "save": return "↓";
    case "load": return "↑";
    case "rest": return "☾";
    case "wait": return "Ⅱ";
    case "to-title": return "⌂";
  }
  return assertNever(commandId);
}

/** 컬러 아이콘 스킨의 아이콘 이름 — styles/runtime/statusMenuSkins.css 의 [data-icon-name] 규칙과 1:1.
    그림은 전투 HUD 가 이미 쓰는 starter battle-icon-* 와 CC0 아이템 아이콘(crystal·map·clock·gear…)이다. */
function statusMenuCommandIconName(commandId: StatusMenuRailId): string {
  switch (commandId) {
    case "items": return "bag";
    case "skills": return "fire";
    case "equipment": return "sword";
    case "party-menu": return "cross";
    case "record-menu": return "map";
    case "options":
    case "system-menu": return "gear";
    case "status": return "cross";
    case "row": return "next";
    case "formation": return "shield";
    case "monsters": return "shard";
    case "monster-dex": return "book-magic";
    case "region-map": return "map";
    case "campaign-progress": return "shield";
    case "trainer-card": return "book-magic";
    case "battle-reports": return "book-magic";
    case "bestiary": return "book-magic";
    case "quests": return "map";
    case "relationships": return "world";
    case "gallery": return "map";
    case "life-ledger": return "book-magic";
    case "endings": return "badge";
    case "backlog": return "book-magic";
    case "journal": return "book-magic";
    case "save": return "crystal";
    case "load": return "warp-scroll";
    case "rest": return "clock";
    case "wait": return "clock";
    case "to-title": return "boot";
  }
  return assertNever(commandId);
}

function runCommand(command: StatusMenuCommand, actions: PlayerStatusMenuActions): void {
  // 접힌 그룹 열기 — 기능 실행이 아니라 작업 영역에 그 그룹의 명령 목록을 띄운다.
  if (command.opensGroup) {
    actions.onOpenGroup(command.id as StatusMenuGroupEntryId);
    return;
  }
  switch (command.id as StatusMenuCommandId) {
    case "to-title":
      actions.onToTitle();
      return;
    case "options":
    // 「전투 대기」는 목록에서 고르는 순간 값을 뒤집지 않는다 — 화면을 열고 그 화면의 행에서 바꾼다
    // (열기만 해도 값이 뒤집히고 화면 안에서는 못 바꾸던 결함, 2026-10-23).
    case "wait":
    case "rest":
    case "items":
    case "skills":
    case "equipment":
    case "monsters":
    case "monster-dex":
    case "region-map":
    case "campaign-progress":
    case "trainer-card":
    case "save":
    case "load":
    case "status":
    case "row":
    case "formation":
    case "battle-reports":
    case "bestiary":
    case "quests":
    case "relationships":
    case "gallery":
    case "endings":
    case "life-ledger":
    case "backlog":
    case "journal":
      actions.onCommand(command.id as StatusMenuCommandId);
      return;
    default:
      assertNever(command.id as never);
  }
}

function renderPartyPanel(project: PlayerStatusMenuOptions["project"], snapshot: PlayerStatusMenuSnapshot): HTMLElement {
  const party = el("section", {
    class: "status-menu-party status-menu-party-glance",
    attrs: { "aria-label": "파티 상태" },
    dataset: { testid: "status-menu-party" },
  });
  if (snapshot.emptyPartyLabel) {
    party.append(el("div", {
      class: "status-menu-empty",
      text: snapshot.emptyPartyLabel,
      dataset: { testid: "status-menu-empty" },
    }));
    return party;
  }
  snapshot.partyRows.forEach((row, index) => {
    party.append(renderPartyRow(project, row, index));
  });
  return party;
}

function renderPartyRow(
  project: PlayerStatusMenuOptions["project"],
  row: PlayerStatusMenuPartyRow,
  index: number,
): HTMLElement {
  // Party overview belongs to the party page; task pages own their target information.
  const info = el("div", { class: "status-menu-party-info" });
  info.append(
    el("div", {
      class: "status-menu-party-headline",
      children: [
        el("span", { class: "status-menu-actor-name", text: row.name }),
        el("span", { class: "status-menu-actor-subline", text: row.levelLabel }),
      ],
    }),
    renderVitalLine(row.monsterInstanceId ? `HP ${row.hpValueLabel}` : row.hpValueLabel, row.hpRatio, `hp ${row.hpLevel}`, `status-menu-hp-gauge-${index}`),
    renderVitalLine(row.resourceLabel ? `${row.resourceLabel} ${row.mpValueLabel}` : row.mpValueLabel, row.mpRatio, "mp", `status-menu-mp-gauge-${index}`)
  );
  return el("article", {
    class: "status-menu-party-row",
    children: [renderPartyFace(project, row, index), info],
    attrs: { "aria-label": `${row.name} ${row.levelLabel} ${row.hpLabel} ${row.mpLabel}` },
    dataset: { testid: `status-menu-party-row-${index}` },
  });
}

function renderPartyFace(
  project: PlayerStatusMenuOptions["project"],
  row: PlayerStatusMenuPartyRow,
  index: number,
  boxSize = 22,
  testId = `status-menu-face-${index}`,
): HTMLElement {
  // 파티 얼굴 상자는 기본 22×22px 로 그린다(파티 개요 30px · 사이드 파티 12px). 얼굴은 낱장 파일(48×48)
  // 한 장이므로 상자 크기로 축소해 통째로 건다 — 시트 열/행 계산은 없다.
  // 그리는 기하를 인라인으로 잡는다 — 예전 `.actor-sheet-crop` 공용 생상은 진짜 시트(charset)
  // 후손이라 얼굴은 이제 그 생상을 실지 않는다.
  const url = resolveAssetResourceUrl(row.faceResourceId, { project });
  if (!url) {
    return el("span", {
      class: "status-menu-face missing",
      text: row.name.trim().slice(0, 1),
      attrs: { role: "img", "aria-label": row.name },
      dataset: { testid: testId },
    });
  }
  const isBust = Boolean(row.faceResourceId && /(?:^appearance-bust|-bust(?:-|$))/iu.test(row.faceResourceId));
  const bgFit = isBust
    ? "background-size:cover;background-position:center 15%"
    : `background-size:${boxSize}px ${boxSize}px`;
  return el("span", {
    class: "status-menu-face",
    attrs: {
      role: "img",
      "aria-label": row.name,
      style: [
        `background-image:url("${url}")`,
        bgFit,
        "background-repeat:no-repeat",
        "image-rendering:pixelated",
        `width:${boxSize}px`,
        `height:${boxSize}px`,
      ].join(";"),
    },
    dataset: { testid: testId },
  });
}

/** The same actor appearance and session override as the field sprite. */
function renderPartyCharacter(project: PlayerStatusMenuOptions["project"], session: PlayerStatusMenuOptions["session"], row: PlayerStatusMenuPartyRow, index: number, faceSize: number): HTMLElement {
  if (row.monsterInstanceId) return renderPartyFace(project, row, index, faceSize, `status-menu-overview-face-${index}`);
  // 도트 창 스킨(partyStats)은 상점 파티 창과 같은 정면 걷기 그림을 쓴다 — 멈춘 한 프레임이 아니라 걷는다.
  if (menuSkinFor(project).partyStats) {
    const walker = partyWalker(project, session, row.actorId, row.name, { className: "status-menu-character", testId: `status-menu-overview-character-${index}` });
    if (walker) return walker;
  }
  const actor = project.database.actors.find((entry) => entry.id === row.actorId);
  const effective = actor ? resolveActorAppearance(project, actor) : undefined;
  const override = session.actorCharacterResourceIds?.[row.actorId];
  const sprite = resolvePlayerSpriteResource(project, { ...session, partyActorIds: [row.actorId] });
  const url = resolveAssetResourceUrl(sprite.resourceId, { project });
  if (!url) return renderPartyFace(project, row, index, faceSize, `status-menu-overview-face-${index}`);
  const node = el("span", {
    class: "status-menu-character",
    attrs: { role: "img", "aria-label": row.name },
    dataset: { testid: `status-menu-overview-character-${index}` },
  });
  const requested = override ?? effective?.characterResourceId;
  const requestedId = requested ? findCharsetAsset(requested)?.id ?? requested : undefined;
  const characterIndex = override !== undefined ? sprite.characterIndex : requestedId === sprite.resourceId ? effective?.characterIndex ?? 0 : 0;
  applyCharsetFrameCrop(node, url, { characterIndex, direction: "down", pattern: 1 }, 1);
  return node;
}

/**
 * 메뉴 첫 화면 개요 밑에 「현재 목표」를 붙인다. 한 사람뿐인 이야기·방탈출 게임은 개요가 주인공 한 줄이라
 * 화면 대부분을 차지하는 판이 비어 미완성 상태창처럼 보였다(장부 hud #5·#15·#25·#48·#83·#90·#94·#96·#112).
 * 목표 줄을 닫고 메뉴를 연 사람에게도 지금 할 일이 보인다. 목표가 없으면 아무것도 붙이지 않는다.
 */
function withObjectiveCard(project: PlayerStatusMenuOptions["project"], session: PlayerStatusMenuOptions["session"], overview: HTMLElement): HTMLElement {
  const raw = currentObjectiveText(session.m2Runtime?.ui);
  if (!raw) return overview;
  // 필드 안내를 끈 게임은 메뉴에서도 목표 문장만 보인다(목표 창과 같은 규칙).
  const objective = fieldGuidesOn(project) ? raw : objectiveSentence(project, raw);
  overview.append(el("section", {
    class: "status-menu-objective-card",
    attrs: { "aria-label": "현재 목표" },
    dataset: { testid: "status-menu-objective" },
    children: [
      el("span", { class: "status-menu-objective-label", text: "현재 목표" }),
      el("p", { class: "status-menu-objective-text", text: objective }),
    ],
  }));
  return overview;
}

// ── 관계 중심(연애) 게임의 첫 화면 — 전투 수치(HP·MP·EX·직업·Lv) 없이 주인공, 오늘 남은 시간, 호감 높은 순 몇 사람 ──
function renderRelationshipOverview(project: PlayerStatusMenuOptions["project"], session: PlayerStatusMenuOptions["session"], snapshot: PlayerStatusMenuSnapshot): HTMLElement {
  const info = snapshot.relationship!;
  const lead = snapshot.partyRows[0];
  const overview = el("section", {
    class: "status-menu-party-overview status-menu-rel-overview",
    attrs: { "aria-label": "호감도" },
    dataset: { testid: "status-menu-party-overview" },
  });
  overview.append(el("article", {
    class: "status-menu-overview-row status-menu-rel-lead",
    dataset: { testid: "status-menu-rel-lead" },
    children: [
      ...(lead ? [renderPartyCharacter(project, session, lead, 0, 30)] : []),
      el("div", {
        class: "status-menu-overview-info",
        children: [
          el("span", { class: "status-menu-actor-name", text: info.leadName || project.meta.title }),
          ...(info.timeLine ? [el("span", { class: "status-menu-actor-subline", text: info.timeLine })] : []),
        ],
      }),
    ],
  }));
  if (info.rows.length === 0) {
    overview.append(el("div", { class: "status-menu-empty", text: "아직 마음을 나눈 사람이 없어요", dataset: { testid: "status-menu-rel-empty" } }));
    return overview;
  }
  info.rows.forEach((row, index) => overview.append(el("div", {
    class: "status-menu-rel-row",
    attrs: { "aria-label": `${row.name} 호감 ${row.value}` },
    dataset: { testid: `status-menu-rel-row-${index}` },
    children: [
      el("span", { class: "status-menu-rel-name", text: row.name }),
      el("span", { class: "status-menu-rel-hearts", text: row.hearts }),
      ...(row.tierLabel ? [el("span", { class: "status-menu-rel-tier", text: row.tierLabel })] : []),
      ...(row.note ? [el("span", { class: "status-menu-rel-note", text: row.note })] : []),
    ],
  })));
  return overview;
}

// ── 전투 없는 게임(공포·추리·이야기)의 첫 화면 — 주인공 모습·역할·위치 + 현재 단서/진행 요약(빈 우측 공백 방지) ──
function renderStoryOverview(project: PlayerStatusMenuOptions["project"], session: PlayerStatusMenuOptions["session"], snapshot: PlayerStatusMenuSnapshot): HTMLElement {
  const lead = snapshot.partyRows[0];
  const actor = lead ? project.database.actors.find((entry) => entry.id === lead.actorId) : project.database.actors[0];
  const overview = el("section", {
    class: "status-menu-party-overview status-menu-rel-overview status-menu-story-overview",
    attrs: { "aria-label": "주인공" },
    dataset: { testid: "status-menu-party-overview" },
  });
  overview.append(el("article", {
    class: "status-menu-overview-row status-menu-rel-lead",
    dataset: { testid: "status-menu-story-lead" },
    children: [
      ...(lead ? [renderPartyCharacter(project, session, lead, 0, 30)] : []),
      el("div", {
        class: "status-menu-overview-info",
        children: [
          el("span", { class: "status-menu-actor-name", text: snapshot.story?.leadName || project.meta.title }),
          el("span", { class: "status-menu-actor-subline", text: [actor?.nickname, project.maps[session.currentMapId]?.name].filter(Boolean).join(" · ") }),
        ],
      }),
    ],
  }));
  const subtitle = project.system.titleScreen?.logoSubtitle?.trim();
  if (subtitle) {
    overview.append(el("section", {
      class: "status-menu-objective",
      attrs: { "aria-label": "현재 목표" },
      dataset: { testid: "status-menu-objective" },
      children: [
        el("span", { class: "status-menu-objective-label", text: "조사 목표" }),
        el("p", { class: "status-menu-objective-text", text: subtitle }),
      ],
    }));
  }
  const activeFlags = project.switches.filter((sw) => Boolean(session.switches?.[sw.id])).map((sw) => sw.name).filter(Boolean);
  const ownedItems = Object.entries(session.inventory ?? {}).filter(([, qty]) => qty > 0);
  overview.append(el("div", {
    class: "status-menu-rel-row",
    dataset: { testid: "status-menu-story-progress" },
    children: [
      el("span", { class: "status-menu-rel-name", text: activeFlags.length > 0 ? `확보 기록 (${activeFlags.length})` : "진행 기록" }),
      el("span", { class: "status-menu-rel-tier", text: `소지품 ${ownedItems.length}종` }),
      el("span", { class: "status-menu-rel-note", text: activeFlags.length > 0 ? activeFlags.slice(0, 3).join(" · ") : "주변 인물과 오브젝트를 조사해 단서를 모으세요." }),
    ],
  }));
  return overview;
}

// ── 스킨 첫 화면: 파티 개요(party·sheet) ──
// 작업 패널 자리에 파티 4명을 크게 그린다 — 얼굴 30px · 이름 · 직업 · Lv · HP/MP 게이지+숫자 · 「위험」 칩.
// 상태이상 칩은 세션에 필드 상태이상 데이터가 없어 아직 없다(스펙 §2).
function renderPartyOverview(project: PlayerStatusMenuOptions["project"], snapshot: PlayerStatusMenuSnapshot, faceSize: number, characterSession?: PlayerStatusMenuOptions["session"], stats = false): HTMLElement {
  const overview = el("section", {
    class: "status-menu-party-overview",
    attrs: { "aria-label": "파티 상태" },
    dataset: { testid: "status-menu-party-overview" },
  });
  if (snapshot.emptyPartyLabel) {
    overview.append(el("div", { class: "status-menu-empty", text: snapshot.emptyPartyLabel }));
    return overview;
  }
  snapshot.partyRows.forEach((row, index) => {
    overview.append(el("article", {
      class: `status-menu-overview-row ${row.hpLevel}`,
      attrs: { "aria-label": `${row.name} ${row.levelLabel} ${row.hpLabel} ${row.mpLabel}` },
      dataset: { testid: `status-menu-overview-row-${index}` },
      children: [
        characterSession
          ? renderPartyCharacter(project, characterSession, row, index, faceSize)
          : renderPartyFace(project, row, index, faceSize, `status-menu-overview-face-${index}`),
        el("div", {
          class: "status-menu-overview-info",
          children: [
            el("div", {
              class: "status-menu-overview-head",
              children: [
                el("span", { class: "status-menu-actor-name", text: row.name }),
                el("span", { class: "status-menu-actor-subline", text: `${row.className} · Lv ${row.level}` }),
                ...(row.hpLevel === "crit" ? [el("span", { class: "status-menu-overview-chip crit", text: (() => {
                  const loc = dialogueUiLocale(resolveDialogueSystem(project)?.language ?? project.meta.language);
                  return loc === "en" ? "Danger" : loc === "ja" ? "危険" : loc === "zh" ? "危险" : "위험";
                })() })] : []),
              ],
            }),
            // 상태이상은 이름 바로 아래 — 해독초를 누구에게 쓸지 메뉴 첫 화면에서 판단한다.
            ...(stats
              ? [el("div", {
                  class: `status-menu-overview-states${row.stateNames.length ? " has-state" : ""}`,
                  text: row.stateNames.length ? row.stateNames.join(" · ") : (() => {
                    const loc = dialogueUiLocale(resolveDialogueSystem(project)?.language ?? project.meta.language);
                    return loc === "en" ? "OK" : loc === "ja" ? "正常" : loc === "zh" ? "正常" : "정상";
                  })(),
                  dataset: { testid: `status-menu-overview-states-${index}` },
                })]
              : []),
            renderOverviewVital("HP", row.hpValueLabel, row.hpRatio, `hp ${row.hpLevel}`, `status-menu-overview-hp-${index}`),
            renderOverviewVital(row.resourceLabel ?? "MP", row.mpValueLabel, row.mpRatio, "mp", `status-menu-overview-mp-${index}`),
            ...(stats && row.nextLevel
              ? [renderOverviewVital("EX", (() => {
                  const loc = dialogueUiLocale(resolveDialogueSystem(project)?.language ?? project.meta.language);
                  return loc === "en" ? `Next ${row.nextLevel.remaining}` : loc === "ja" ? `次 ${row.nextLevel.remaining}` : loc === "zh" ? `下一级 ${row.nextLevel.remaining}` : `다음 ${row.nextLevel.remaining}`;
                })(), row.nextLevel.ratio, "xp", `status-menu-overview-exp-${index}`)]
              : []),
          ],
        }),
      ],
    }));
  });
  return overview;
}

/** 라벨 + 트랙 + 숫자 한 줄. 트랙은 renderOverviewTrack 이 그려 사이드 파티와 같은 모양을 쓴다. */
function renderOverviewVital(label: string, value: string, ratio: number, variant: string, testId: string): HTMLElement {
  return el("div", {
    class: "status-menu-overview-vital",
    children: [
      el("span", { class: "status-menu-overview-vital-label", text: label }),
      renderOverviewTrack(ratio, variant, testId),
      el("span", { class: "status-menu-overview-value", text: value }),
    ],
  });
}

/** 허브 첫 화면의 파티 스트립 — 타일 격자 아래 4칸(얼굴 24px·이름·HP/MP 트랙·HP 수치). */
function renderPartyStrip(project: PlayerStatusMenuOptions["project"], snapshot: PlayerStatusMenuSnapshot): HTMLElement {
  return el("section", {
    class: "status-menu-party-strip",
    attrs: { "aria-label": "파티" },
    dataset: { testid: "status-menu-party-strip" },
    children: snapshot.partyRows.map((row, index) => el("div", {
      class: `status-menu-strip-card ${row.hpLevel}`,
      dataset: { testid: `status-menu-strip-card-${index}` },
      children: [
        renderPartyFace(project, row, index, 24, `status-menu-strip-face-${index}`),
        el("div", {
          class: "status-menu-strip-body",
          children: [
            el("span", { class: "status-menu-actor-name", text: row.name }),
            renderOverviewTrack(row.hpRatio, `hp ${row.hpLevel}`, `status-menu-strip-hp-${index}`),
            renderOverviewTrack(row.mpRatio, "mp", `status-menu-strip-mp-${index}`),
            el("span", { class: "status-menu-strip-value", text: row.hpValueLabel }),
          ],
        }),
      ],
    })),
  });
}

function renderOverviewTrack(ratio: number, variant: string, testId: string): HTMLElement {
  const percent = `${Math.round(ratio * 1000) / 10}%`;
  return el("div", {
    class: `status-menu-overview-track ${variant}`,
    attrs: {
      role: "meter",
      "aria-valuemin": "0",
      "aria-valuemax": "100",
      "aria-valuenow": String(Math.round(ratio * 100)),
    },
    dataset: { testid: testId },
    children: [el("span", { class: "status-menu-overview-fill", attrs: { style: `width:${percent}` } })],
  });
}

// ── 스킨 사이드 파티: 작업 패널 오른쪽 열의 파티 미니(function 모드) ──
// 회복약을 고르면서 누가 아픈지 보이게 한다 — 얼굴 12px · 이름 · HP 숫자 · HP/MP 트랙.
function renderSidePartyMini(project: PlayerStatusMenuOptions["project"], snapshot: PlayerStatusMenuSnapshot): HTMLElement {
  const aside = el("aside", {
    class: "status-menu-side-party",
    attrs: { "aria-label": "파티 상태" },
    dataset: { testid: "status-menu-side-party" },
    children: [el("div", { class: "status-menu-side-party-title", text: "파티" })],
  });
  if (snapshot.emptyPartyLabel) {
    aside.append(el("div", { class: "status-menu-empty", text: snapshot.emptyPartyLabel }));
    return aside;
  }
  snapshot.partyRows.forEach((row, index) => {
    aside.append(el("div", {
      class: `status-menu-side-party-row ${row.hpLevel}`,
      attrs: { "aria-label": `${row.name} ${row.hpLabel} ${row.mpLabel}` },
      dataset: { testid: `status-menu-side-party-row-${index}` },
      children: [
        renderPartyFace(project, row, index, 10, `status-menu-side-party-face-${index}`),
        el("div", {
          class: "status-menu-side-party-body",
          children: [
            el("div", {
              class: "status-menu-side-party-head",
              children: [
                el("span", { class: "status-menu-actor-name", text: row.name }),
                el("span", { class: "status-menu-side-party-value", text: row.hpValueLabel }),
              ],
            }),
            renderOverviewTrack(row.hpRatio, `hp ${row.hpLevel}`, `status-menu-side-party-hp-${index}`),
            renderOverviewTrack(row.mpRatio, "mp", `status-menu-side-party-mp-${index}`),
          ],
        }),
      ],
    }));
  });
  return aside;
}

/** 숫자 한 줄 + 그 줄을 덮는 게이지. 행도 폭도 늘지 않는다. */
function renderVitalLine(label: string, ratio: number, variant: string, testId: string): HTMLElement {
  return el("div", {
    class: "status-menu-vital-line",
    children: [
      el("span", { class: "status-menu-actor-vitals", text: label }),
      renderVitalGauge(ratio, variant, testId),
    ],
  });
}

function renderVitalGauge(ratio: number, variant: string, testId: string): HTMLElement {
  const percent = `${Math.round(ratio * 1000) / 10}%`;
  return el("div", {
    class: `status-menu-vital-gauge ${variant}`,
    attrs: {
      role: "meter",
      "aria-valuemin": "0",
      "aria-valuemax": "100",
      "aria-valuenow": String(Math.round(ratio * 100)),
    },
    dataset: { testid: testId },
    children: [el("span", {
      class: "status-menu-vital-gauge-fill",
      attrs: { style: `width:${percent}` },
    })],
  });
}

/** 상세 패널의 actionIndex 배정 규칙(renderStatusMenuDetailPanel)과 같은 순서로 세어
    커서가 올라간 조작 가능 항목의 설명을 찾는다. */
function selectedEntryDescription(detail: StatusMenuDetail, selectedActionIndex: number | undefined): string | undefined {
  if (selectedActionIndex === undefined) return undefined;
  let actionIndex = 0;
  for (const entry of detail.entries) {
    if (!entry.onActivate || entry.disabled) continue;
    if (actionIndex === selectedActionIndex) return entry.unavailableReason ?? entry.description;
    actionIndex += 1;
  }
  return undefined;
}

/** 조작 가능한 목록은 힌트 줄을 패널에 그리지 않으므로(renderStatusMenuDetailPanel) 푸터가 받아 쓴다.
    장비 슬롯처럼 행별 설명이 없는 화면에서는 이게 유일한 안내문이다. */
function interactiveHint(detail: StatusMenuDetail): string | undefined {
  if (detail.entries.length === 0) return undefined;
  return detail.entries.some((entry) => Boolean(entry.onActivate)) ? detail.hint : undefined;
}

function renderFooter(
  mode: "main" | "function",
  message: string | undefined,
  railColumns: number, compact = false,
  messageKind?: "description",
  system?: AuthoredDialogueSystem,
  adjustable = false,
): HTMLElement {
  const footer = el("footer", { class: "status-menu-footer" });
  footer.append(el("div", {
    class: "status-menu-message",
    text: message ?? "",
    attrs: { role: "status" },
    dataset: { testid: "status-menu-message", ...(messageKind ? { messageKind } : {}) },
  }));
  const defaultControls = statusMenuControls(mode, railColumns, compact, system);
  const adjustControls = statusMenuAdjustControls(system);
  footer.append(el("span", {
    class: "status-menu-controls",
    text: mode === "function" && adjustable ? adjustControls : defaultControls,
    // 좌우로 값을 바꾸는 줄(설정의 음량)에 커서가 오면 「← 메뉴」 대신 「←→ 조절」을 보인다 — 커서만 옮길 때는 다시 그리지 않으므로 두 글을 실어 둔다.
    dataset: { testid: "status-menu-controls", ...(mode === "function" ? { controlsDefault: defaultControls, controlsAdjust: adjustControls } : {}) },
  }));
  return footer;
}

export function statusMenuAdjustControls(system?: AuthoredDialogueSystem, device?: InputDeviceKind): string {
  const formatted = formatStatusMenuControlsForDevice("function", {
    adjustable: true,
    locale: dialogueUiLocale(system?.language),
    device,
  });
  return formatted ?? dialogueUiText(system, "controls.adjust");
}

export function statusMenuControls(
  mode: "main" | "function",
  railColumns = 1,
  compact = false,
  system?: AuthoredDialogueSystem,
  device?: InputDeviceKind,
): string {
  const formatted = formatStatusMenuControlsForDevice(mode, {
    railColumns,
    compact,
    locale: dialogueUiLocale(system?.language),
    device,
  });
  if (formatted !== null) return formatted;
  // 대사 시스템이 있는 게임(연애 기본 구성 포함)은 저작한 언어로, 없으면 예전 한국어 그대로다.
  const text = (key: "controls.compact" | "controls.function" | "controls.grid" | "controls.list"): string => dialogueUiText(system, key);
  if (compact && mode === "main") return text("controls.compact");
  if (mode === "function") return text("controls.function");
  // 격자 레일(허브 타일)은 → 가 선택이 아니라 이동이다.
  return railColumns > 1 ? text("controls.grid") : text("controls.list");
}

function statusMenuDebug(selectedCommand: StatusMenuRailId, mode: "function" | "main"): HTMLElement {
  return el("script", {
    text: JSON.stringify({ selectedCommand, mode }),
    attrs: { type: "application/json" },
    dataset: { testid: "status-menu-debug-json" },
  });
}

function assertNever(value: never): never {
  throw new Error(`Unhandled status menu command: ${String(value)}`);
}

/** 320×240 기준 메뉴를 논리 해상도에 맞춰 키우는 정수 배율(1 = 그대로). 도트 글꼴이 번지지 않게 정수만 쓴다. */
export function statusMenuZoom(resolution: { readonly width: number; readonly height: number }): number {
  const fit = Math.min(resolution.width / 320, resolution.height / 240);
  return Number.isFinite(fit) && fit >= 2 ? Math.floor(fit) : 1;
}
