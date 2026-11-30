// editor/panels/floatingUnitWindow.ts
// Phase 2 & 5 (SCMDraft 2 × RPG 특화):
// 위로 길게 뜨는 드래그 가능한 플로팅 「유닛 팔레트 (U)」 + RPG 특화 「1초 인라인 편집 카드」.
// - 현재 맵의 시작 위치 ★ + 배치된 NPC·적/보스·이동/문을 실제 캐릭터 스프라이트와 함께 세로 리스트로 표시
// - 유닛 클릭 시 하단에 인라인 퀵 카드가 열려 이름 · 첫 대사 · 외형(◀ ▶ 1클릭 스왑)을 모달 없이 즉시 수정
// - 「✦ AI 확장」으로 플로팅 AI 카드에 @유닛명을 바로 넘겨 역할·대사 확장 가능

import { openAiAssistantPanel } from "@/editor/aiAssistantBridge";
import { projectCharsetAssets } from "@/assets/charsetCatalog";
import { updateEvent } from "@/editor/eventActions";
import { editorState } from "@/editor/editorState";
import { requestEditorCameraFocus } from "@/editor/editorCameraFocus";
import { triggerLabel } from "@/editor/eventMarkerUx";
import { shouldIgnoreEditorShortcut } from "@/editor/hotkeys";
import { resolveCurrentMapId } from "@/editor/mapSelection";
import { renderEventGraphicIcon } from "@/editor/panels/eventEditor/eventGraphicPreview";
import { openEventEditorModal, openNewEventEditorModal } from "@/editor/panels/eventEditor/modal";
import { selectSidebarLayer } from "@/editor/panels/leftLayerSwitcher";
import { hasOpenModalLayer } from "@/editor/ui/modalStack";
import { eventDisplayName } from "@/project/eventDisplayName";
import { isTileCellChange, store } from "@/project/store";
import type { Command, EventPageGraphic, GameEvent, GameMap, MapId, Project } from "@/project/types";
import { clearChildren, el } from "@/util/dom";

type UnitFilterId = "all" | "npc" | "enemy" | "portal";
type UnitKind = Exclude<UnitFilterId, "all">;

const FILTERS: readonly { readonly id: UnitFilterId; readonly label: string }[] = [
  { id: "all", label: "전체" },
  { id: "npc", label: "NPC" },
  { id: "enemy", label: "적·보스" },
  { id: "portal", label: "이동·문" },
];

function hasCommand(commands: readonly Command[] | undefined, kind: Command["kind"]): boolean {
  if (!commands) return false;
  for (const cmd of commands) {
    if (cmd.kind === kind) return true;
    if (cmd.kind === "fork" && (hasCommand(cmd.then, kind) || hasCommand(cmd.else, kind))) return true;
    if (cmd.kind === "choices") {
      if (cmd.options.some((opt) => hasCommand(opt.branch, kind)) || hasCommand(cmd.cancelBranch, kind)) return true;
    }
    if (cmd.kind === "loop" && hasCommand(cmd.body, kind)) return true;
  }
  return false;
}

function classifyUnit(ev: GameEvent): UnitKind {
  const pages = ev.pages?.length ? ev.pages : [{ commands: ev.commands }];
  if (pages.some((p) => hasCommand(p.commands, "transfer"))) return "portal";
  if (pages.some((p) => hasCommand(p.commands, "battleProcessing"))) return "enemy";
  if (/적|몬스터|보스|산적|슬라임|전투|enemy|boss|monster/iu.test(ev.name ?? "")) return "enemy";
  return "npc";
}

function unitGraphic(ev: GameEvent): EventPageGraphic | null {
  if (ev.pages?.length) {
    for (const page of ev.pages) {
      if (page.graphic.sprite) {
        return page.graphic;
      }
    }
    return ev.pages[0]?.graphic ?? null;
  }
  return null;
}

function unitTriggerText(ev: GameEvent): string {
  const trig = ev.pages?.[0]?.trigger ?? ev.trigger;
  return triggerLabel(trig);
}

function firstDialogueLine(ev: GameEvent): string {
  const cmds = ev.pages?.[0]?.commands ?? ev.commands ?? [];
  for (const cmd of cmds) {
    if (cmd.kind === "text") return cmd.body;
  }
  return "";
}

function saveInlineDialogue(mapId: MapId, ev: GameEvent, nextText: string): void {
  const trimmed = nextText.trim();
  const prev = firstDialogueLine(ev).trim();
  if (trimmed === prev) return;
  const labelName = eventDisplayName(ev);
  store.updateEvent(
    mapId,
    ev.id,
    (target) => {
      const cmds = target.pages?.[0]?.commands ?? target.commands;
      const existing = cmds.find((c): c is Extract<Command, { kind: "text" }> => c.kind === "text");
      if (existing) {
        existing.body = trimmed;
      } else if (trimmed) {
        cmds.unshift({ kind: "text", body: trimmed, speaker: target.name || undefined });
      }
    },
    { scope: "map", mapId, eventId: ev.id, label: `유닛 첫 대사 수정: ${labelName}` },
  );
}

function cycleUnitSprite(project: Project, mapId: MapId, ev: GameEvent, step: -1 | 1): void {
  const assets = projectCharsetAssets(project);
  if (assets.length === 0) return;
  const labelName = eventDisplayName(ev);

  store.updateEvent(
    mapId,
    ev.id,
    (target) => {
      const currentGraphic = unitGraphic(target);
      const currentKey = currentGraphic?.sprite?.id ?? target.sprite?.id ?? "";
      const curAssetIdx = Math.max(0, assets.findIndex((a) => a.textureKey === currentKey));
      const nextAssetIdx = (curAssetIdx + step + assets.length) % assets.length;
      const picked = assets[nextAssetIdx]!;
      const nextRef = {
        type: picked.group === "업로드" ? ("uploaded" as const) : ("bundled" as const),
        id: picked.textureKey,
      };
      target.sprite = nextRef;
      if (target.pages?.length) {
        const page = target.pages[0]!;
        page.graphic = {
          ...page.graphic,
          sprite: nextRef,
        };
      }
    },
    { scope: "map", mapId, eventId: ev.id, label: `유닛 외형 변경: ${labelName}` },
  );
}

function handoffUnitToAi(name: string): void {
  openAiAssistantPanel();
  requestAnimationFrame(() => {
    const input = document.querySelector<HTMLTextAreaElement>(".ai-right-dock .ai-assistant-input");
    if (!input) return;
    const token = `@${name} `;
    if (!input.value.startsWith(token)) {
      input.value = input.value.trim().length === 0 ? token : `${token}${input.value}`;
      input.dispatchEvent(new Event("input", { bubbles: true }));
    }
    input.focus();
    const end = input.value.length;
    input.setSelectionRange(end, end);
  });
}

function freeEventCell(map: GameMap): { readonly x: number; readonly y: number } {
  const taken = new Set(map.events.map((ev) => `${ev.x},${ev.y}`));
  const cx = Math.floor(map.width / 2);
  const cy = Math.floor(map.height / 2);
  for (let r = 0; r < Math.max(map.width, map.height); r += 1) {
    for (let y = cy - r; y <= cy + r; y += 1) {
      for (let x = cx - r; x <= cx + r; x += 1) {
        if (x < 0 || y < 0 || x >= map.width || y >= map.height) continue;
        if (!taken.has(`${x},${y}`)) return { x, y };
      }
    }
  }
  return { x: Math.max(0, cx), y: Math.max(0, cy) };
}

export interface FloatingUnitWindowMount {
  readonly isOpen: () => boolean;
  readonly setOpen: (next: boolean) => void;
  readonly toggle: () => void;
  readonly dispose: () => void;
}

export function mountFloatingUnitWindow(
  canvasArea: HTMLElement,
  onOpenChange: (open: boolean) => void = () => {},
): FloatingUnitWindowMount {
  let open = false;
  let activeFilter: UnitFilterId = "all";
  let searchQuery = "";
  let customPos: { x: number; y: number } | null = null;
  let quickCardSig = "";

  const newUnitBtn = el("button", {
    class: "fdw-head-btn is-primary",
    attrs: { type: "button", title: "현재 맵에 새 이벤트(NPC·적·문) 추가" },
    dataset: { testid: "floating-unit-new" },
    text: "+ 새 이벤트",
    on: {
      click: () => {
        const { mapId, map } = currentContext();
        if (!mapId || !map) return;
        selectSidebarLayer("event");
        const cell = freeEventCell(map);
        openNewEventEditorModal(mapId, cell.x, cell.y);
      },
    },
  }) as HTMLButtonElement;

  const closeBtn = el("button", {
    class: "fdw-head-btn",
    attrs: { type: "button", title: "NPC·이벤트 창 닫기 (Esc)", "aria-label": "NPC·이벤트 창 닫기" },
    dataset: { testid: "floating-unit-close" },
    text: "✕",
    on: { click: () => setOpen(false) },
  }) as HTMLButtonElement;

  const titleBar = el("div", {
    class: "fdw-titlebar",
    dataset: { testid: "floating-unit-titlebar" },
    children: [
      el("div", {
        class: "fdw-title",
        children: [
          el("span", { text: "NPC·이벤트" }),
          el("kbd", { class: "fdw-kbd", text: "U" }),
        ],
      }),
      el("div", { class: "fdw-title-actions", children: [newUnitBtn, closeBtn] }),
    ],
  });

  const searchInput = el("input", {
    class: "fdw-search",
    attrs: { type: "search", placeholder: "NPC · 적 · 이동 문 찾기…", "aria-label": "NPC·이벤트 찾기", autocomplete: "off", spellcheck: "false" },
    dataset: { testid: "floating-unit-search" },
  }) as HTMLInputElement;

  const filterBar = el("div", { class: "fdw-tabs", attrs: { role: "tablist", "aria-label": "이벤트 분류" } });
  const filterButtons = new Map<UnitFilterId, HTMLButtonElement>();
  for (const filter of FILTERS) {
    const btn = el("button", {
      class: "fdw-tab" + (filter.id === activeFilter ? " is-active" : ""),
      attrs: { type: "button", role: "tab", "aria-selected": String(filter.id === activeFilter) },
      dataset: { testid: `floating-unit-filter-${filter.id}` },
      text: filter.label,
      on: {
        click: () => {
          activeFilter = filter.id;
          syncFilterButtons();
          renderList();
        },
      },
    }) as HTMLButtonElement;
    filterButtons.set(filter.id, btn);
    filterBar.append(btn);
  }

  const listBody = el("div", { class: "fuw-body", dataset: { testid: "floating-unit-list" } });
  const quickCard = el("div", { class: "fuw-quick-card", dataset: { testid: "floating-unit-quick-card" } });
  quickCard.hidden = true;
  const statusText = el("span", { class: "fdw-status-name", dataset: { testid: "floating-unit-status" }, text: "" });
  const foot = el("div", { class: "fdw-foot", children: [statusText] });

  const win = el("section", {
    class: "floating-doodad-window floating-unit-window",
    attrs: { role: "dialog", "aria-label": "NPC·이벤트" },
    dataset: { testid: "floating-unit-window" },
    children: [titleBar, el("div", { class: "fdw-controls", children: [searchInput, filterBar] }), listBody, quickCard, foot],
  });
  win.hidden = true;

  function currentContext(): { readonly project: Project; readonly mapId: string | null; readonly map: GameMap | undefined } {
    const project = store.getCurrent();
    const mapId = resolveCurrentMapId();
    return { project, mapId, map: mapId ? project.maps[mapId] : undefined };
  }

  function syncFilterButtons(): void {
    for (const [id, btn] of filterButtons.entries()) {
      const active = id === activeFilter;
      btn.classList.toggle("is-active", active);
      btn.setAttribute("aria-selected", String(active));
    }
  }

  function renderQuickCard(project: Project, mapId: string | null, map: GameMap | undefined, selectedEventId: string | null): void {
    const ev = mapId && map && selectedEventId
      ? map.events.find((item) => item.id === selectedEventId) ?? null
      : null;

    if (!ev || !mapId) {
      quickCard.hidden = true;
      quickCardSig = "";
      return;
    }

    const graphic = unitGraphic(ev);
    const dlg = firstDialogueLine(ev);
    const displayName = eventDisplayName(ev);
    const sig = `${mapId}:${ev.id}:${ev.name ?? ""}:${graphic?.sprite?.id ?? ""}:${dlg}`;
    quickCard.hidden = false;

    // Avoid rebuilding while the user is actively typing inside the quick card
    if (sig === quickCardSig || quickCard.contains(document.activeElement)) return;
    quickCardSig = sig;
    clearChildren(quickCard);

    const preview = el("div", { class: "fuw-q-avatar" });
    if (graphic?.sprite) {
      preview.append(renderEventGraphicIcon(graphic, { scale: 1.25 }));
    } else {
      preview.textContent = "●";
    }

    const nameInput = el("input", {
      class: "fuw-q-input",
      attrs: { type: "text", placeholder: "이벤트 이름", "aria-label": "이벤트 이름 빠른 수정" },
      dataset: { testid: "fuw-quick-name" },
      value: ev.name ?? displayName,
    }) as HTMLInputElement;

    const dlgInput = el("input", {
      class: "fuw-q-input",
      attrs: { type: "text", placeholder: "첫 대사 한 줄 입력 (Enter 즉시 저장)…", "aria-label": "첫 대사 빠른 수정" },
      dataset: { testid: "fuw-quick-dialogue" },
      value: dlg,
    }) as HTMLInputElement;

    const saveHint = el("span", { class: "fuw-q-saved", text: "" });

    const commitQuickEdits = (): void => {
      const nextName = nameInput.value.trim();
      if (nextName && nextName !== (ev.name ?? "")) {
        updateEvent(mapId, ev.id, { name: nextName });
      }
      saveInlineDialogue(mapId, ev, dlgInput.value);
      saveHint.textContent = "저장됨";
      window.setTimeout(() => { if (saveHint.isConnected) saveHint.textContent = ""; }, 1400);
    };

    const onEnterSave = (event: KeyboardEvent): void => {
      if (event.isComposing) return;
      if (event.key === "Enter") {
        event.preventDefault();
        commitQuickEdits();
        (event.target as HTMLElement).blur();
      }
    };
    nameInput.addEventListener("keydown", onEnterSave);
    dlgInput.addEventListener("keydown", onEnterSave);
    nameInput.addEventListener("blur", commitQuickEdits);
    dlgInput.addEventListener("blur", commitQuickEdits);

    const prevSpriteBtn = el("button", {
      class: "fuw-q-swap-btn",
      attrs: { type: "button", title: "이전 캐릭터 외형", "aria-label": "이전 캐릭터 외형" },
      dataset: { testid: "fuw-sprite-prev" },
      text: "◀",
      on: {
        click: () => {
          quickCardSig = "";
          cycleUnitSprite(project, mapId, ev, -1);
        },
      },
    });
    const nextSpriteBtn = el("button", {
      class: "fuw-q-swap-btn",
      attrs: { type: "button", title: "다음 캐릭터 외형", "aria-label": "다음 캐릭터 외형" },
      dataset: { testid: "fuw-sprite-next" },
      text: "▶",
      on: {
        click: () => {
          quickCardSig = "";
          cycleUnitSprite(project, mapId, ev, 1);
        },
      },
    });

    quickCard.append(
      el("div", {
        class: "fuw-q-head",
        children: [
          el("span", { class: "fuw-q-label", text: "1초 빠른 편집" }),
          saveHint,
          el("div", {
            class: "fuw-q-swap",
            children: [prevSpriteBtn, el("span", { class: "fuw-q-swap-lbl", text: "외형" }), nextSpriteBtn],
          }),
        ],
      }),
      el("div", {
        class: "fuw-q-top",
        children: [preview, nameInput],
      }),
      dlgInput,
      el("div", {
        class: "fuw-q-actions",
        children: [
          el("button", {
            class: "fuw-q-btn is-primary",
            attrs: { type: "button", title: `${displayName}을(를) AI 조수에 멘션해 역할·대사 확장` },
            dataset: { testid: "fuw-quick-ai" },
            text: "✦ AI로 대사·역할 확장",
            on: { click: () => handoffUnitToAi(nameInput.value.trim() || displayName) },
          }),
          el("button", {
            class: "fuw-q-btn",
            attrs: { type: "button", title: "전체 이벤트 편집기 열기" },
            text: "상세",
            on: { click: () => openEventEditorModal(mapId, ev.id) },
          }),
        ],
      }),
    );
  }

  function syncSelectionInPlace(): void {
    if (!open) return;
    const { project, mapId, map } = currentContext();
    const selectedId = editorState.get().selectedEventId;
    for (const row of listBody.querySelectorAll<HTMLElement>('[data-testid^="floating-unit-row-"]')) {
      const id = row.dataset.testid?.slice("floating-unit-row-".length) ?? "";
      row.classList.toggle("is-active", Boolean(selectedId) && id === selectedId);
    }
    renderQuickCard(project, mapId, map, selectedId);
  }

  let lastListLayoutKey = "";

  function renderList(): void {
    if (!open) return;
    const { project, mapId, map } = currentContext();
    const state = editorState.get();
    const layoutKey = `${mapId ?? ""}|${activeFilter}|${searchQuery.trim().toLowerCase()}`;
    const prevScrollTop = layoutKey === lastListLayoutKey ? listBody.scrollTop : 0;
    lastListLayoutKey = layoutKey;
    clearChildren(listBody);

    if (!mapId || !map) {
      statusText.textContent = "선택된 맵 없음";
      listBody.append(el("div", { class: "fdw-empty", text: "맵을 먼저 선택하세요." }));
      renderQuickCard(project, null, undefined, null);
      return;
    }

    const q = searchQuery.trim().toLowerCase();
    const counts = { all: map.events.length, npc: 0, enemy: 0, portal: 0 };
    const classified = map.events.map((ev) => {
      const kind = classifyUnit(ev);
      counts[kind] += 1;
      return { ev, kind, name: eventDisplayName(ev) };
    });

    for (const filter of FILTERS) {
      const btn = filterButtons.get(filter.id);
      if (btn) btn.textContent = counts[filter.id] > 0 ? `${filter.label} ${counts[filter.id]}` : filter.label;
    }

    if (!q && activeFilter === "all" && project.startMapId === mapId && project.startPos) {
      const startRow = el("button", {
        class: "fuw-row is-start",
        attrs: { type: "button", title: `주인공 시작 위치 (${project.startPos.x}, ${project.startPos.y})로 카메라 이동` },
        dataset: { testid: "floating-unit-start-row" },
        children: [
          el("span", { class: "fuw-kind-bar is-start", attrs: { "aria-hidden": "true" } }),
          el("div", { class: "fuw-thumb is-start-icon", text: "★" }),
          el("div", {
            class: "fuw-info",
            children: [
              el("span", { class: "fuw-name", text: "주인공 시작 위치" }),
              el("span", { class: "fuw-sub", text: `시작점 · (${project.startPos.x}, ${project.startPos.y})` }),
            ],
          }),
        ],
        on: {
          click: () => {
            requestEditorCameraFocus({ mapId, tileX: project.startPos.x + 0.5, tileY: project.startPos.y + 0.5 });
          },
        },
      });
      listBody.append(startRow);
    }

    const filtered = classified.filter(({ kind, name }) => {
      if (activeFilter !== "all" && kind !== activeFilter) return false;
      if (q && !name.toLowerCase().includes(q)) return false;
      return true;
    });

    for (const { ev, kind, name } of filtered) {
      const selected = state.selectedEventId === ev.id;
      const graphic = unitGraphic(ev);
      const thumb = el("div", { class: "fuw-thumb" });
      if (graphic?.sprite) {
        thumb.append(renderEventGraphicIcon(graphic, { scale: 1.25 }));
      } else {
        thumb.textContent = kind === "portal" ? "🚪" : kind === "enemy" ? "⚔" : "●";
        thumb.classList.add("is-fallback");
      }

      const kindLabel = kind === "portal" ? "이동" : kind === "enemy" ? "적·전투" : "NPC";
      const editBtn = el("button", {
        class: "fuw-edit-btn",
        attrs: { type: "button", title: `${name} 이벤트 편집 열기` },
        text: "편집",
        on: {
          click: (event) => {
            event.stopPropagation();
            selectSidebarLayer("event");
            editorState.set({ selectedEventId: ev.id, selectedEventPageId: null });
            openEventEditorModal(mapId, ev.id);
          },
        },
      });

      const row = el("div", {
        class: "fuw-row" + (selected ? " is-active" : ""),
        attrs: { role: "button", tabindex: "0", title: `${name} (${ev.x}, ${ev.y})로 이동` },
        dataset: { testid: `floating-unit-row-${ev.id}` },
        children: [
          el("span", { class: `fuw-kind-bar is-${kind}`, attrs: { "aria-hidden": "true" } }),
          thumb,
          el("div", {
            class: "fuw-info",
            children: [
              el("span", { class: "fuw-name", text: name }),
              el("span", { class: "fuw-sub", text: `${kindLabel} · ${unitTriggerText(ev)} · (${ev.x}, ${ev.y})` }),
            ],
          }),
          editBtn,
        ],
        on: {
          click: () => {
            selectSidebarLayer("event");
            editorState.set({ selectedEventId: ev.id, selectedEventPageId: null });
            requestEditorCameraFocus({ mapId, tileX: ev.x + 0.5, tileY: ev.y + 0.5 });
          },
          dblclick: () => {
            selectSidebarLayer("event");
            editorState.set({ selectedEventId: ev.id, selectedEventPageId: null });
            openEventEditorModal(mapId, ev.id);
          },
          keydown: (event) => {
            if (event.target !== event.currentTarget) return;
            if (!(event instanceof KeyboardEvent)) return;
            if (event.key === "Enter" || event.key === " ") {
              event.preventDefault();
              selectSidebarLayer("event");
              editorState.set({ selectedEventId: ev.id, selectedEventPageId: null });
              requestEditorCameraFocus({ mapId, tileX: ev.x + 0.5, tileY: ev.y + 0.5 });
            }
          },
        },
      });
      listBody.append(row);
    }

    if (filtered.length === 0) {
      listBody.append(el("div", { class: "fdw-empty", text: q ? "일치하는 이벤트가 없습니다." : "배치된 이벤트가 없습니다. 「+ 새 이벤트」로 추가하세요." }));
    }

    renderQuickCard(project, mapId, map, state.selectedEventId);
    statusText.textContent = `이벤트 ${map.events.length}개 · 클릭 빠른편집 · 더블클릭 상세`;
    if (prevScrollTop > 0) listBody.scrollTop = prevScrollTop;
  }

  function applyPosition(): void {
    if (!customPos) return;
    win.style.left = `${customPos.x}px`;
    win.style.top = `${customPos.y}px`;
    win.style.bottom = "auto";
  }

  function setOpen(next: boolean): void {
    if (open === next) return;
    open = next;
    win.hidden = !open;
    if (open) {
      applyPosition();
      renderList();
    }
    onOpenChange(open);
  }

  let dragging = false;
  let offsetX = 0;
  let offsetY = 0;
  titleBar.addEventListener("pointerdown", (event: PointerEvent) => {
    if (event.button !== 0 || (event.target instanceof Element && event.target.closest("button"))) return;
    dragging = true;
    const rect = win.getBoundingClientRect();
    offsetX = event.clientX - rect.left;
    offsetY = event.clientY - rect.top;
    try { titleBar.setPointerCapture(event.pointerId); } catch { /* ignore */ }
  });
  titleBar.addEventListener("pointermove", (event: PointerEvent) => {
    if (!dragging) return;
    const hostRect = canvasArea.getBoundingClientRect();
    const maxX = Math.max(8, hostRect.width - win.offsetWidth - 8);
    const maxY = Math.max(8, hostRect.height - win.offsetHeight - 8);
    const x = Math.max(8, Math.min(maxX, Math.round(event.clientX - hostRect.left - offsetX)));
    const y = Math.max(8, Math.min(maxY, Math.round(event.clientY - hostRect.top - offsetY)));
    customPos = { x, y };
    applyPosition();
  });
  const endDrag = (event: PointerEvent): void => {
    if (!dragging) return;
    dragging = false;
    try {
      if (titleBar.hasPointerCapture?.(event.pointerId)) titleBar.releasePointerCapture(event.pointerId);
    } catch { /* ignore */ }
  };
  titleBar.addEventListener("pointerup", endDrag);
  titleBar.addEventListener("pointercancel", endDrag);

  searchInput.addEventListener("input", () => {
    searchQuery = searchInput.value;
    renderList();
  });

  const onKeyDown = (event: KeyboardEvent): void => {
    if (event.key === "Escape" && open) {
      event.preventDefault();
      setOpen(false);
      return;
    }
    if (event.metaKey || event.ctrlKey || event.altKey) return;
    if (hasOpenModalLayer() || shouldIgnoreEditorShortcut(event)) return;
    if (event.key.toLowerCase() === "u") {
      event.preventDefault();
      selectSidebarLayer("event");
      setOpen(!open);
    }
  };
  window.addEventListener("keydown", onKeyDown);

  let lastUnitEditorState = editorState.get();
  const unsubEditor = editorState.subscribe((state) => {
    const prev = lastUnitEditorState;
    lastUnitEditorState = state;
    if (!open) return;
    if (state.currentMapId === prev.currentMapId && state.selectedEventId === prev.selectedEventId && state.layer === prev.layer) return;
    if (state.currentMapId === prev.currentMapId && state.layer === prev.layer) {
      syncSelectionInPlace();
      return;
    }
    renderList();
  });
  const unsubStore = store.subscribe((_project, change) => {
    if (open && !isTileCellChange(change)) renderList();
  });

  canvasArea.append(win);

  return {
    isOpen: () => open,
    setOpen,
    toggle: () => setOpen(!open),
    dispose: () => {
      window.removeEventListener("keydown", onKeyDown);
      unsubEditor();
      unsubStore();
      win.remove();
    },
  };
}
