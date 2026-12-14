// editor/panels/combatStudio/combatStudioModules.ts
// 전투 스튜디오 착탈식 모듈 렌더러:
// - RTS 다진영 외교 행렬 & 분대 자율 교전 시뮬레이터
// - 8×6 전술 격자 SRPG 전장 보드 & 프로젝트 이벤트 스캐너
// - 턴제·포획·현장 전술 주 엔진 모듈 및 공통 속성·상태이상 규칙

import { editorState } from "@/editor/editorState";
import { recordProjectSnapshot } from "@/editor/mapEditHistory";
import { selectEditorMap } from "@/editor/mapSelection";
import { renderBattleScreenTab, renderFieldHudSkinThumb } from "@/editor/panels/databaseBattleScreenTab";
import { selectField } from "@/editor/panels/databaseControls";
import { renderComboTechTab } from "@/editor/panels/databaseComboTechView";
import { renderFactionsTab } from "@/editor/panels/databaseFactionView";
import { renderMonsterSpeciesTab } from "@/editor/panels/databaseMonsterSpeciesView";
import { renderRecordTab } from "@/editor/panels/databaseRecordViews";
import { renderRetroChoreographyTab } from "@/editor/panels/databaseRetroChoreographyView";
import { renderBattleCommandsTab, renderElementsTab, renderTerrainTab } from "@/editor/panels/databaseUtilityRecordViews";
import { isActionBattleMode } from "@/project/battleMethod";
import { factionStance, resolveFactionTable } from "@/project/factions";
import {
  applyFieldCommandPreset,
  FIELD_COMMAND_HUD_SKINS,
  FIELD_COMMAND_HUD_SKIN_SPECS,
  FIELD_COMMAND_HUD_WINDOW_LABELS,
  FIELD_COMMAND_HUD_WINDOWS,
  FIELD_COMMAND_PRESET_DESCRIPTIONS,
  FIELD_COMMAND_PRESET_LABELS,
  FIELD_COMMAND_PRESETS,
  isFieldCommandHudWindow,
  normalizeFieldCommandConfig,
  resolveFieldCommandConfig,
  selectFieldCommandHudSkin,
} from "@/project/fieldCommandCombat";
import { store } from "@/project/store";
import { el } from "@/util/dom";
import { toast } from "@/util/toast";
import { CS_SPRITE_URLS, drawCharsetCell, drawStudioTileGrid, loadCombatStudioSheet } from "./combatStudioSprites";
import { countProjectTacticsEvents, getCombatStudioState, setCombatStudioSelection } from "./combatStudioState";

// ── 1. RTS Multi-Faction Diplomacy & Autonomous Skirmish Workbench ──
function drawRtsSkirmishCanvas(canvas: HTMLCanvasElement): void {
  const ctx = canvas.getContext("2d");
  if (!ctx) return;
  const w = canvas.width;
  const h = canvas.height;
  const project = store.getCurrent();
  const table = resolveFactionTable(project.factions);
  drawStudioTileGrid(ctx, w, h, 28, "#0f172a", "#1e293b");

  void Promise.all([
    loadCombatStudioSheet(CS_SPRITE_URLS.actor1, true),
    loadCombatStudioSheet(CS_SPRITE_URLS.people1, false),
    loadCombatStudioSheet(CS_SPRITE_URLS.monster1, true),
    loadCombatStudioSheet(CS_SPRITE_URLS.monster2, true),
  ]).then(([actorSheet, peopleSheet, mon1Sheet, mon2Sheet]) => {
    drawStudioTileGrid(ctx, w, h, 28, "#0f172a", "#1e293b");
    const f0Id = table.ids[0];
    const f0Name = table.names[0];
    const f1Id = table.ids[1];
    const f1Name = table.names[1];
    const f2Name = table.names[2];

    // Left Faction Squad Aura
    ctx.fillStyle = "rgba(59, 130, 246, 0.16)";
    ctx.strokeStyle = "#38bdf8";
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    ctx.arc(140, 108, 66, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();

    // Right Hostile Faction Squad Aura
    ctx.fillStyle = "rgba(239, 68, 68, 0.16)";
    ctx.strokeStyle = "#f87171";
    ctx.beginPath();
    ctx.arc(385, 108, 68, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();

    if (f0Id && f1Id) {
      const stance = factionStance(table, f0Id, f1Id);
      ctx.strokeStyle = stance < 0 ? "#f87171" : stance > 0 ? "#4ade80" : "#94a3b8";
      ctx.lineWidth = 2.4;
      ctx.beginPath();
      ctx.moveTo(186, 98);
      ctx.lineTo(334, 98);
      ctx.stroke();

      ctx.fillStyle = "#090d16";
      ctx.fillRect(212, 74, 108, 20);
      ctx.strokeStyle = ctx.strokeStyle;
      ctx.strokeRect(212.5, 74.5, 107, 19);
      ctx.fillStyle = "#f8fafc";
      ctx.font = "bold 10px sans-serif";
      ctx.fillText(
        stance <= -2 ? "적대 -2 자율교전" : stance < 0 ? "경계 -1 응전" : stance > 0 ? "동맹 엄호" : "중립 비선공",
        220,
        88,
      );
    }

    drawCharsetCell(ctx, actorSheet, 0, 1, 1, 96, 84, 1.75);
    drawCharsetCell(ctx, peopleSheet, 0, 1, 1, 146, 66, 1.7);
    drawCharsetCell(ctx, peopleSheet, 1, 1, 1, 142, 118, 1.7);

    drawCharsetCell(ctx, mon1Sheet, 1, 3, 1, 344, 68, 1.75);
    drawCharsetCell(ctx, mon1Sheet, 2, 3, 1, 348, 118, 1.75);
    drawCharsetCell(ctx, mon2Sheet, 3, 3, 1, 396, 92, 1.75);

    ctx.fillStyle = "#1d4ed8";
    ctx.fillRect(84, 18, 122, 19);
    ctx.fillStyle = "#f8fafc";
    ctx.font = "bold 10.5px sans-serif";
    ctx.fillText(`🚩 ${f0Name ?? "플레이어 진영"}`, 92, 31);

    ctx.fillStyle = "#b91c1c";
    ctx.fillRect(326, 18, 122, 19);
    ctx.fillStyle = "#f8fafc";
    ctx.fillText(`🚩 ${f1Name ?? "적대 세력"}`, 334, 31);

    if (f2Name) {
      const f2Id = table.ids[2];
      if (f2Id && f0Id) {
        const s02 = factionStance(table, f0Id, f2Id);
        ctx.strokeStyle = s02 > 0 ? "#4ade80" : s02 < 0 ? "#f87171" : "#94a3b8";
        ctx.lineWidth = 1.8;
        ctx.setLineDash([4, 3]);
        ctx.beginPath();
        ctx.moveTo(164, 158);
        ctx.lineTo(222, 192);
        ctx.stroke();
      }
      if (f2Id && f1Id) {
        const s12 = factionStance(table, f1Id, f2Id);
        ctx.strokeStyle = s12 < 0 ? "#f87171" : s12 > 0 ? "#4ade80" : "#94a3b8";
        ctx.lineWidth = 1.8;
        ctx.setLineDash([4, 3]);
        ctx.beginPath();
        ctx.moveTo(362, 158);
        ctx.lineTo(314, 192);
        ctx.stroke();
      }
      ctx.setLineDash([]);
      ctx.fillStyle = "#854d0e";
      ctx.fillRect(206, 186, 124, 22);
      ctx.strokeStyle = "#facc15";
      ctx.lineWidth = 1;
      ctx.strokeRect(206.5, 186.5, 123, 21);
      ctx.fillStyle = "#fef08a";
      ctx.fillText(`🚩 ${f2Name}`, 216, 201);
    }
  });
}

export function renderCombatStudioRtsTab(host: HTMLElement): void {
  const rerender = (): void => {
    host.replaceChildren();
    renderCombatStudioRtsTab(host);
  };

  const canvas = el("canvas", {
    dataset: { testid: "cs-rts-skirmish-canvas" },
    attrs: { width: "540", height: "222", "aria-label": "RTS 다진영 자율 교전 시뮬레이션" },
  }) as HTMLCanvasElement;
  canvas.style.width = "100%";
  canvas.style.maxWidth = "680px";
  canvas.style.height = "auto";
  canvas.style.borderRadius = "8px";
  canvas.style.imageRendering = "pixelated";
  drawRtsSkirmishCanvas(canvas);

  const previewCard = el("section", {
    class: "db-cs-card",
    children: [
      el("div", {
        class: "db-cs-card-head",
        children: [
          el("div", {
            children: [
              el("h2", {
                class: "db-cs-card-title",
                children: [
                  el("span", { text: "🚩 RTS 다진영 자율 교전 · 분대 시야 프리뷰" }),
                  el("span", { class: "db-cs-badge is-warn", text: "심리스 필드 연동" }),
                ],
              }),
              el("p", {
                class: "db-cs-card-sub",
                text: "필드 위 심볼 몬스터·진영 NPC끼리 아래 우호·적대 행렬(-2~+2)에 따라 시야 내 자율 교전 및 동맹 엄호를 수행합니다.",
              }),
            ],
          }),
        ],
      }),
      el("div", { class: "db-cs-dark-stage", children: [canvas] }),
    ],
  });

  const factionHost = el("div", { class: "db-cs-card" });
  renderFactionsTab(factionHost, rerender);
  host.replaceChildren(previewCard, factionHost);
}

// ── 2. 8x6 Tactical Grid SRPG Board & Event Scanner ──
let srpgHeroCell = { col: 2, row: 3 };

function drawSrpgBoardCanvas(canvas: HTMLCanvasElement): void {
  const ctx = canvas.getContext("2d");
  if (!ctx) return;
  const w = canvas.width;
  const h = canvas.height;
  ctx.fillStyle = "#111827";
  ctx.fillRect(0, 0, w, h);

  const cols = 8;
  const rows = 6;
  const cs = 38;
  const ox = Math.floor((w - cols * cs) / 2);
  const oy = Math.floor((h - rows * cs) / 2);
  const coverSet = new Set(["3,2", "3,4", "4,1"]);

  void Promise.all([
    loadCombatStudioSheet(CS_SPRITE_URLS.actor1, true),
    loadCombatStudioSheet(CS_SPRITE_URLS.fantasyBoss, false),
    loadCombatStudioSheet(CS_SPRITE_URLS.monster1, true),
  ]).then(([actorSheet, bossSheet, monSheet]) => {
    ctx.fillStyle = "#111827";
    ctx.fillRect(0, 0, w, h);
    for (let r = 0; r < rows; r += 1) {
      for (let c = 0; c < cols; c += 1) {
        const key = `${c},${r}`;
        const x = ox + c * cs;
        const y = oy + r * cs;
        const dist = Math.abs(c - srpgHeroCell.col) + Math.abs(r - srpgHeroCell.row);
        let fill = "#1f2937";
        if (coverSet.has(key)) fill = "#475569";
        else if (dist <= 2) fill = "rgba(37, 99, 235, 0.44)";
        else if (dist === 3) fill = "rgba(220, 38, 38, 0.36)";
        ctx.fillStyle = fill;
        ctx.fillRect(x + 1, y + 1, cs - 2, cs - 2);
        ctx.strokeStyle = "#374151";
        ctx.strokeRect(x + 0.5, y + 0.5, cs - 1, cs - 1);
        if (coverSet.has(key)) {
          ctx.fillStyle = "#e2e8f0";
          ctx.font = "bold 10px sans-serif";
          ctx.fillText("엄폐", x + 9, y + 23);
        }
      }
    }
    drawCharsetCell(ctx, actorSheet, 0, 1, 1, ox + srpgHeroCell.col * cs + 2, oy + srpgHeroCell.row * cs - 12, 1.45);
    drawCharsetCell(ctx, monSheet, 1, 3, 1, ox + 5 * cs + 2, oy + 2 * cs - 12, 1.45);
    drawCharsetCell(ctx, bossSheet, 0, 3, 1, ox + 6 * cs - 16, oy + 3 * cs - 22, 1.35, 48, 48);
  });
}

export function renderCombatStudioSrpgTab(
  host: HTMLElement,
  callbacks: { readonly onCloseStudio: () => void },
): void {
  const project = store.getCurrent();
  const scan = countProjectTacticsEvents(project);

  const canvas = el("canvas", {
    dataset: { testid: "cs-srpg-grid-canvas" },
    attrs: { width: "440", height: "256", "aria-label": "8x6 격자 SRPG 전장 보드 미리보기" },
  }) as HTMLCanvasElement;
  canvas.style.width = "100%";
  canvas.style.maxWidth = "480px";
  canvas.style.height = "auto";
  canvas.style.borderRadius = "8px";
  canvas.style.cursor = "pointer";
  canvas.style.imageRendering = "pixelated";

  drawSrpgBoardCanvas(canvas);
  canvas.addEventListener("click", (ev) => {
    const rect = canvas.getBoundingClientRect();
    const scaleX = canvas.width / Math.max(1, rect.width);
    const scaleY = canvas.height / Math.max(1, rect.height);
    const cx = (ev.clientX - rect.left) * scaleX;
    const cy = (ev.clientY - rect.top) * scaleY;
    const cs = 38;
    const ox = Math.floor((canvas.width - 8 * cs) / 2);
    const oy = Math.floor((canvas.height - 6 * cs) / 2);
    const col = Math.floor((cx - ox) / cs);
    const row = Math.floor((cy - oy) / cs);
    if (col >= 0 && col < 8 && row >= 0 && row < 6) {
      srpgHeroCell = { col, row };
      drawSrpgBoardCanvas(canvas);
    }
  });

  const boardCard = el("section", {
    class: "db-cs-card",
    children: [
      el("div", {
        class: "db-cs-card-head",
        children: [
          el("div", {
            children: [
              el("h2", {
                class: "db-cs-card-title",
                children: [
                  el("span", { text: "♟ 8×6 전술 격자 SRPG 전장 보드" }),
                  el("span", { class: "db-cs-badge is-accent", text: "이벤트 명령에만 숨어 있던 격자전 시각화" }),
                ],
              }),
              el("p", {
                class: "db-cs-card-sub",
                text: "격자 칸을 클릭해 출격 유닛을 옮기면 파란 이동 반경(2칸)·빨간 사거리(3칸)·엄폐 기물 배치를 미리 검증할 수 있습니다.",
              }),
            ],
          }),
        ],
      }),
      el("div", {
        class: "db-cs-addon-grid",
        children: [
          el("div", { class: "db-cs-dark-stage", children: [canvas] }),
          el("div", {
            attrs: { style: "display:flex;flex-direction:column;gap:10px;justify-content:center;" },
            children: [
              el("div", {
                class: "db-cs-slider-row",
                children: [
                  el("strong", { text: "기본 전장 규격: 8×6 전술 격자 (아군 턴 ↔ 적군 턴)" }),
                  el("span", { class: "db-cs-card-sub", text: "주 전투가 실시간 액션이나 턴제여도 특정 공성전·보스 이벤트에서 「전술 전투(격자)」 명령 한 줄로 호출합니다." }),
                ],
              }),
              el("div", {
                class: "db-cs-slider-row",
                children: [
                  el("strong", { text: "엄폐 · 측면 전술 보정" }),
                  el("span", { class: "db-cs-card-sub", text: "엄폐 기물 인접 시 원거리 피해 경감 · 아군 포위 협공으로 전술적 보스전을 연출합니다." }),
                ],
              }),
            ],
          }),
        ],
      }),
    ],
  });

  const eventRows = scan.entries.map((entry) =>
    el("tr", {
      children: [
        el("td", { children: [el("strong", { text: entry.mapName })] }),
        el("td", { text: `${entry.eventName} (${entry.x}, ${entry.y})` }),
        el("td", {
          children: [
            el("button", {
              class: "db-cs-btn is-primary",
              attrs: { type: "button" },
              text: "맵에서 해당 이벤트로 이동 ↗",
              on: {
                click: () => {
                  selectEditorMap(entry.mapId);
                  editorState.set({ layer: "event", tool: "event", selectedEventId: entry.eventId });
                  callbacks.onCloseStudio();
                  toast(`「${entry.mapName}」의 격자 전투 이벤트(${entry.eventName})를 선택했습니다`, "ok");
                },
              },
            }),
          ],
        }),
      ],
    }),
  );

  const listCard = el("section", {
    class: "db-cs-card",
    children: [
      el("div", {
        class: "db-cs-card-head",
        children: [
          el("h3", { class: "db-cs-card-title", text: `프로젝트 내 연결된 격자 SRPG 이벤트 (${scan.count}건)` }),
        ],
      }),
      scan.count > 0
        ? el("table", {
            class: "db-cs-table",
            children: [
              el("thead", {
                children: [el("tr", { children: [el("th", { text: "맵" }), el("th", { text: "이벤트 (좌표)" }), el("th", { text: "바로가기" })] })],
              }),
              el("tbody", { children: eventRows }),
            ],
          })
        : el("p", {
            class: "db-cs-card-sub",
            text: "아직 맵 이벤트에 「전술 전투(격자)」 명령이 배치되지 않았습니다. 맵 이벤트 편집기 > 전투 명령에서 추가하면 이곳에 자동 집계됩니다.",
          }),
    ],
  });

  host.replaceChildren(boardCard, listCard);
}

// ── 3. Other Primary Engine Plug-in Modules & Common Rules ──
let choreoSubMode: "choreo" | "combo" = "choreo";

export function renderCombatStudioTroopsTab(host: HTMLElement): void {
  const wrap = el("div", { class: "database-panel", attrs: { style: "width:100%;height:100%;overflow:auto;" } });
  const redraw = (): void => {
    wrap.replaceChildren();
    renderRecordTab(wrap, "troops", redraw);
  };
  host.replaceChildren(wrap);
  redraw();
}

export function renderCombatStudioBattleCommandsTab(host: HTMLElement): void {
  const wrap = el("div", { class: "database-panel", attrs: { style: "width:100%;height:100%;overflow:auto;" } });
  host.replaceChildren(wrap);
  renderBattleCommandsTab(wrap);
}

export function renderCombatStudioChoreoTab(host: HTMLElement): void {
  const rerender = (): void => {
    host.replaceChildren();
    renderCombatStudioChoreoTab(host);
  };
  const seg = el("div", {
    class: "db-cs-seg",
    attrs: { style: "max-width:340px;" },
    children: [
      el("button", {
        class: choreoSubMode === "choreo" ? "is-active" : "",
        attrs: { type: "button" },
        text: "🎬 20칸 도트 연출",
        on: { click: () => { choreoSubMode = "choreo"; rerender(); } },
      }),
      el("button", {
        class: choreoSubMode === "combo" ? "is-active" : "",
        attrs: { type: "button" },
        text: "🤝 합동 연계기",
        on: { click: () => { choreoSubMode = "combo"; rerender(); } },
      }),
    ],
  });
  const body = el("div", { class: "db-cs-card" });
  const redrawBody = (): void => {
    body.replaceChildren();
    if (choreoSubMode === "choreo") renderRetroChoreographyTab(body, redrawBody);
    else renderComboTechTab(body, redrawBody);
  };
  redrawBody();
  host.replaceChildren(seg, body);
}

export function renderCombatStudioMonsterSpeciesTab(host: HTMLElement): void {
  const body = el("div", { class: "db-cs-card" });
  const redraw = (): void => {
    body.replaceChildren();
    renderMonsterSpeciesTab(body, redraw);
  };
  redraw();
  host.replaceChildren(body);
}

export function renderCombatStudioBattleLookTab(host: HTMLElement): void {
  const body = el("div", { class: "db-cs-card" });
  renderBattleScreenTab(body);
  host.replaceChildren(body);
}

export function renderCombatStudioFieldTacticsTab(host: HTMLElement): void {
  const rerender = (): void => {
    host.replaceChildren();
    renderCombatStudioFieldTacticsTab(host);
  };
  const project = store.getCurrent();
  const cfg = resolveFieldCommandConfig(project);

  const presetBtns = FIELD_COMMAND_PRESETS.map((preset) =>
    el("button", {
      class: `db-cs-engine-card${cfg.preset === preset ? " is-selected" : ""}`,
      attrs: { type: "button" },
      children: [
        el("strong", { text: FIELD_COMMAND_PRESET_LABELS[preset] }),
        el("span", { class: "db-cs-engine-card-desc", text: FIELD_COMMAND_PRESET_DESCRIPTIONS[preset] }),
      ],
      on: {
        click: () => {
          recordProjectSnapshot();
          store.update((draft) => {
            draft.system.fieldCommand = applyFieldCommandPreset(preset, draft.system.fieldCommand);
          }, { scope: "system", label: "현장 전술 프리셋 변경" });
          rerender();
        },
      },
    }),
  );

  const presetCard = el("section", {
    class: "db-cs-card",
    children: [
      el("h2", { class: "db-cs-card-title", text: "🎯 심리스 현장 전술 이동 반경 · 물리 연쇄 프리셋" }),
      el("div", { class: "db-cs-addon-grid", attrs: { style: "grid-template-columns:repeat(3,1fr);" }, children: presetBtns }),
    ],
  });

  const hudSkinBtns = FIELD_COMMAND_HUD_SKINS.map((skin) => {
    const spec = FIELD_COMMAND_HUD_SKIN_SPECS[skin];
    const selected = cfg.hudSkin === skin;
    return el("button", {
      class: `db-cs-engine-card${selected ? " is-selected" : ""}`,
      attrs: { type: "button", "aria-pressed": String(selected) },
      dataset: { testid: `cs-fc-hud-skin-${skin}` },
      children: [
        renderFieldHudSkinThumb(skin, "auto"),
        el("strong", { text: spec.label }),
        el("span", { class: "db-cs-engine-card-desc", text: spec.summary }),
      ],
      on: {
        click: () => {
          if (selected && !cfg.hudCustomized) return;
          recordProjectSnapshot();
          store.update((draft) => {
            draft.system.fieldCommand = selectFieldCommandHudSkin(draft.system.fieldCommand, skin);
          }, { scope: "system", label: `현장 전투 HUD 전환: ${spec.label}` });
          toast(`현장 전투 HUD를 「${spec.label}」으로 전환했습니다`, "ok");
          rerender();
        },
      },
    });
  });

  const hudCard = el("section", {
    class: "db-cs-card",
    dataset: { testid: "cs-fc-hud-skin-card" },
    children: [
      el("div", {
        class: "db-cs-card-head",
        children: [
          el("h2", { class: "db-cs-card-title", text: "🖼 현장 전투 HUD 프리셋 (8종) & 창 질감" }),
          selectField(
            "창 질감",
            "cs-fc-hud-window",
            cfg.hudWindow,
            FIELD_COMMAND_HUD_WINDOWS.map((id) => ({ id, name: FIELD_COMMAND_HUD_WINDOW_LABELS[id] })),
            (value) => {
              if (!isFieldCommandHudWindow(value)) return;
              recordProjectSnapshot();
              store.update((draft) => {
                const base = draft.system.fieldCommand ?? applyFieldCommandPreset(cfg.preset);
                draft.system.fieldCommand = normalizeFieldCommandConfig({ ...base, enabled: true, hudWindow: value });
              }, { scope: "system", label: "현장 전투 창 질감 변경" });
              rerender();
            },
          ),
        ],
      }),
      el("div", { class: "db-cs-addon-grid", attrs: { style: "grid-template-columns:repeat(4,1fr);" }, children: hudSkinBtns }),
    ],
  });

  const terrainCard = el("section", { class: "db-cs-card" });
  renderTerrainTab(terrainCard);
  host.replaceChildren(presetCard, hudCard, terrainCard);
}

export function renderCombatStudioRulesTab(host: HTMLElement): void {
  const rerender = (): void => {
    host.replaceChildren();
    renderCombatStudioRulesTab(host);
  };
  const project = store.getCurrent();
  const actionMode = isActionBattleMode(project);
  const sub = getCombatStudioState().rulesSubMode;

  const topRow = el("div", {
    class: "db-cs-card-head",
    children: [
      el("div", {
        class: "db-cs-seg",
        attrs: { style: "width:320px;" },
        children: [
          el("button", {
            class: sub === "elements" ? "is-active" : "",
            attrs: { type: "button" },
            dataset: { testid: "cs-rules-subtab-elements" },
            text: "🔥 속성 상성표",
            on: { click: () => { setCombatStudioSelection({ rulesMode: "elements" }); rerender(); } },
          }),
          el("button", {
            class: sub === "states" ? "is-active" : "",
            attrs: { type: "button" },
            dataset: { testid: "cs-rules-subtab-states" },
            text: `🧪 상태이상 (${project.database.states.length})`,
            on: { click: () => { setCombatStudioSelection({ rulesMode: "states" }); rerender(); } },
          }),
        ],
      }),
      ...(actionMode
        ? [
            el("span", {
              class: "db-cs-badge is-accent",
              text: "⚡ 실시간 액션 연동: 독·둔화·경직은 턴 대신 실시간 초(ms) 단위로 필드 적용",
            }),
          ]
        : []),
    ],
  });

  const body = el("div", { class: "db-cs-card", attrs: { style: "flex:1;min-height:520px;" } });
  if (sub === "elements") {
    renderElementsTab(body);
  } else {
    const redrawStates = (): void => {
      body.replaceChildren();
      renderRecordTab(body, "states", redrawStates);
    };
    redrawStates();
  }
  host.replaceChildren(topRow, body);
}
