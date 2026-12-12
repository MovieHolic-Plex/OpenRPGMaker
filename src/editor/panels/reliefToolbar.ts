// 「지형」 막대 — 왼쪽 지형 편집 패널과 지형지물 팝업(스타크래프트 에디터의 두데드 창).
// 높낮이 붓 방식·크기·상한·윗면 풀·절벽 양식을 여기서 고른다.
// 붓 동작은 TilePaintEngine.applyRelief, 지형지물 판정은 reliefDoodads.ts, 고스트는 editSceneHoverPreview.ts.

import "@/styles/editor/relief-toolbar.css";
import { editorState, type EditorState } from "@/editor/editorState";
import { installDelayedTooltips } from "@/editor/delayedTooltipRollout";
import { computeTooltipPlacement, hideDelayedTooltip } from "@/editor/delayedTooltip";
import { hasOpenModalLayer } from "@/editor/ui/modalStack";
import { shouldIgnoreEditorShortcut } from "@/editor/hotkeys";
import { recordMapEditIfChanged } from "@/editor/mapEditHistory";
import { renderTileCellsToCanvas } from "@/editor/harnessSuggestion/kitRender";
import { setReliefStyle, reliefTopGrassTile } from "@/editor/reliefActions";
import { reliefInverseMode } from "@/editor/reliefBrushMode";
import {
  RELIEF_DOODAD_HOVER_EVENT, RELIEF_DOODAD_TABS, reliefDoodadCatalog,
  type ReliefDoodad, type ReliefDoodadHoverDetail, type ReliefDoodadTab,
} from "@/editor/reliefDoodads";
import type { ReliefBrushMode } from "@/project/relief/edit";
import { reliefIsFlat } from "@/project/relief/edit";
import { RELIEF_STYLES } from "@/project/relief/styles";
import { RELIEF_MAX_LEVEL } from "@/project/relief/types";
import { store } from "@/project/store";
import type { TilesetDef } from "@/project/types";
import { el } from "@/util/dom";
import { t } from "@/i18n";
import { terrainMaterialTile, MATERIAL_LABEL, type TerrainMaterial } from "@/editor/terrainMaterials";
import { deleteDoodadGroup } from "@/editor/terrainClusters";
import { mountTerrainDesignPanel } from "./terrainDesignPanel";
import { openTerrainHelpModal } from "./terrainHelpModal";
import { openMapPropertiesDialog } from "./mapPropertiesDialog";
import { terrainToolbarIcon } from "./terrainToolbarIcons";
import { isTerrainDesignTool, selectTerrainDesignTool, TERRAIN_DESIGN_TOOLS, commitTerrainDesign } from "../terrainDesignActions";
import { TERRAIN_PRESETS, type TerrainPreset } from "../terrainPresets";
import { brushSizePatch, TERRAIN_BRUSH_SIZES, TERRAIN_LAND_SIZES, TERRAIN_LANDS, terrainLandLabel, type TerrainLand, type TerrainLandSize } from "../terrainLandBrush";
import { crayonsForContext, detectTerrainContext, resolveActiveCrayon, TERRAIN_CONTEXT_META } from "../terrainCrayons";

const MODES: readonly (readonly [ReliefBrushMode, string, string, string])[] = [
  ["raise", "올리기", "누르고 있으면 계속 쌓인다", '<path d="M4 18h16M7 14l5-8 5 8" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>'],
  ["lower", "내리기", "누르고 있으면 계속 판다", '<path d="M4 6h16M7 10l5 8 5-8" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>'],
  ["flatten", "평탄", "처음 누른 칸 높이로 고른다", '<path d="M3 12h18M3 17h18" stroke="currentColor" stroke-width="2"/><path d="M8 7l4-3 4 3" fill="none" stroke="currentColor" stroke-width="1.6"/>'],
  ["set", "단 지정", "상한 단으로 맞춘다", '<rect x="4" y="13" width="16" height="7" rx="1" fill="none" stroke="currentColor" stroke-width="2"/><path d="M8 13V9h8v4M10 9V5h4v4" fill="none" stroke="currentColor" stroke-width="1.8"/>'],
  ["mountain", "산", "상한 단 봉우리를 한 번에 — 끌면 능선", '<path d="M2 20l7-12 4 6 3-4 6 10z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>'],
  ["canyon", "골짜기", "0단까지 판다 — 끌면 골", '<path d="M2 6h6l3 12h2l3-12h6" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>'],
  ["smooth", "다듬기", "주변 평균으로 부드럽게", '<path d="M3 15c3-6 6-6 9 0s6 6 9 0" fill="none" stroke="currentColor" stroke-width="2"/>'],
  ["rough", "거칠게", "절벽 가장자리를 들쭉날쭉 깎는다", '<path d="M3 16l3-5 2 3 3-6 2 4 3-5 2 6 3-3" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>'],
];
const MODE_LABEL = Object.fromEntries(MODES.map(([mode, label]) => [mode, label])) as Record<ReliefBrushMode, string>;

/** 오른쪽 버튼이 하는 일 — reliefInverseMode 와 같은 표를 글로 옮긴다. */
function rightButtonLabel(mode: ReliefBrushMode): string {
  const inverse = reliefInverseMode(mode);
  return inverse === "set" ? "0단으로 지우기" : MODE_LABEL[inverse];
}

/** 절벽 양식 이름(RELIEF_STYLES 키 → 사람 말). 모르는 키는 키 그대로. */
const STYLE_LABELS: Readonly<Record<string, string>> = {
  "grass-cliff": "풀 절벽", jungle: "정글", tropical: "열대", skyisle: "하늘섬", swamp: "늪", "swamp-peat": "이탄 늪", "swamp-dead": "죽은 늪",
  plague: "역병", mushroom: "버섯", savanna: "사바나", badlands: "황무지", saltflat: "소금 평원", desert: "사막", sandstone: "사암",
  dune: "모래 언덕", "desert-cut": "사막 깎은 길", "dune-cut": "모래 깎은 길", tundra: "툰드라", "tundra-snow": "눈 덮인 툰드라", taiga: "타이가",
  "cliff-earth": "돌 박힌 흙 둑", "cliff-strata": "켜 절벽", "cliff-rubble": "막돌 둑", "cliff-ledge": "턱진 바위", "cliff-crag": "갈비 바위벽", "cliff-rock": "바위 절벽",
  sheer: "깎아지른 절벽",
  "sheer-beodeul-steppe": "깎아지른 절벽 · 버들 초원 단구",
  "sheer-beodeul-coast": "깎아지른 절벽 · 버들 해안 석회벽",
  "sheer-beodeul-mosswood": "깎아지른 절벽 · 버들 이끼숲 계곡",
  "sheer-beodeul-terra": "깎아지른 절벽 · 버들 적토 황토벽",
  "sheer-gerudo": "깎아지른 절벽 · 겔드 사암 협곡",
  "sheer-eldin": "깎아지른 절벽 · 올딘 화산 현무암",
  "sheer-hebra": "깎아지른 절벽 · 헤브라 설산 빙벽",
  "sheer-zora": "깎아지른 절벽 · 조라 청옥 폭포",
  "sheer-faron": "깎아지른 절벽 · 피로네 밀림 유적",
  "sheer-akkala": "깎아지른 절벽 · 아칼라 단풍 고원",
  "sheer-sky": "깎아지른 절벽 · 하늘섬 황금 백석",
  "sheer-depths": "깎아지른 절벽 · 지저 심연 암벽",
  "grass-steps": "풀 둑과 돌계단", "snow-steps": "눈 둑과 돌계단", "sand-steps": "모래 둑과 돌계단", "cave-steps": "동굴 벽과 돌계단", "peat-steps": "이탄 둑과 돌계단",
  "grass-steps@ground-dry": "마른 풀 둑과 돌계단", "grass-steps@ground-clover": "토끼풀 둑과 돌계단", "grass-steps@ground-earth": "흙 둑과 돌계단",
  "grass-steps@ground-terra": "붉은 흙 둑과 돌계단", "grass-steps@ground-sand": "모랫빛 둑과 돌계단",
  elf: "엘프", gothic: "고딕", holy: "신전", steampunk: "증기", dwarf: "드워프", blight: "마른 땅", crystal: "수정 절벽",
};


const TERRAIN_GUIDE_KEY = "oprn.terrainGuide.v1";
function terrainGuideSeen(): boolean {
  try { return globalThis.localStorage?.getItem(TERRAIN_GUIDE_KEY) === "seen"; } catch { return false; }
}
function markTerrainGuideSeen(): void {
  try { globalThis.localStorage?.setItem(TERRAIN_GUIDE_KEY, "seen"); } catch { /* 저장소를 못 쓰면 이번 창에서만 닫힌다 */ }
}

/** 패널 맨 위 기본 도구(땅 올리기·땅 내리기·물·길·숲·지우개). */
type MainTerrainTool = "raise" | "lower" | "water" | "road" | "forest" | "erase";

type ReliefSideMount = {
  readonly panel: HTMLElement;
  readonly sync: (state: EditorState) => void;
};

let activeReliefSide: ReliefSideMount | null = null;

/** 좌측 타일 도크가 다시 그려져도 높이 전용 패널을 같은 자리로 되붙인다. */
export function ensureReliefSidePanel(container: HTMLElement | null): void {
  if (!activeReliefSide || !container) return;
  if (activeReliefSide.panel.parentElement !== container) {
    container.querySelector<HTMLElement>('[data-testid="relief-side-panel"]')?.remove();
    container.append(activeReliefSide.panel);
  }
  activeReliefSide.sync(editorState.get());
}

function svgIcon(path: string): SVGSVGElement {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("viewBox", "0 0 24 24");
  svg.setAttribute("aria-hidden", "true");
  svg.innerHTML = path;
  return svg;
}

function currentMapAndTileset(): { readonly mapId: string | null; readonly tileset: TilesetDef | undefined; readonly hasRelief: boolean; readonly style: string | null } {
  const project = store.getCurrent();
  const mapId = editorState.get().currentMapId ?? project.startMapId ?? null;
  const map = mapId ? project.maps[mapId] : undefined;
  return {
    mapId: map ? mapId : null,
    tileset: map ? project.tilesets[map.tilesetId] : undefined,
    hasRelief: !!map?.relief && !reliefIsFlat(map.relief),
    style: map?.relief?.style ?? null,
  };
}

/** 경사로·계단 견본 그림 — 칩셋과 무관하므로 직접 그린다. */
function rampThumb(stairs: boolean): HTMLCanvasElement {
  const canvas = document.createElement("canvas");
  canvas.width = 48; canvas.height = 36;
  const g = canvas.getContext("2d");
  if (!g) return canvas;
  g.fillStyle = "#6aa845"; g.fillRect(0, 0, 48, 36);
  g.fillStyle = "#7cbc52"; g.fillRect(0, 0, 48, 12);
  g.fillStyle = "#8a5a32"; g.fillRect(0, 12, 48, 12);
  g.fillStyle = "#6e4424"; g.fillRect(0, 21, 48, 3);
  g.fillStyle = stairs ? "#b5b2a8" : "#c49a62"; g.fillRect(14, 10, 20, 26);
  g.fillStyle = stairs ? "#7b786f" : "#a37a45";
  if (stairs) for (let i = 1; i < 5; i++) g.fillRect(14, 10 + i * 5, 20, 2);
  else for (let i = 0; i < 4; i++) { g.fillRect(17 + i, 14 + i * 5, 2, 1); g.fillRect(29 - i, 16 + i * 5, 2, 1); }
  g.fillStyle = "rgba(0,0,0,.35)"; g.fillRect(14, 10, 1, 26); g.fillRect(33, 10, 1, 26);
  return canvas;
}

function doodadThumb(doodad: ReliefDoodad, tileset: TilesetDef | undefined): HTMLCanvasElement {
  if (doodad.kind === "bridge") {
    const canvas = rampThumb(false);
    const g = canvas.getContext("2d");
    if (g) {
      g.fillStyle = "#6e4424"; g.fillRect(0, 12, 48, 24);
      g.fillStyle = "#b79361";
      if (doodad.axis === "horizontal") {
        g.fillRect(0, 16, 48, 12);
        g.fillStyle = "#795637";
        for (let x = 3; x < 48; x += 6) g.fillRect(x, 16, 1, 12);
      } else {
        g.fillRect(14, 0, 20, 36);
        g.fillStyle = "#795637";
        for (let y = 3; y < 36; y += 6) g.fillRect(14, y, 20, 1);
      }
    }
    return canvas;
  }
  if (doodad.kind === "ramp" || !tileset) return rampThumb(doodad.kind === "ramp" && doodad.stairs);
  const { kit } = doodad;
  const cells = [];
  for (let dy = 0; dy < kit.height; dy++) for (let dx = 0; dx < kit.width; dx++) {
    const tile = kit.rows[dy]?.upperTiles?.[dx] ?? -1;
    if (tile >= 0) cells.push({ dx, dy, layer: "upper" as const, tile });
  }
  const canvas = renderTileCellsToCanvas({
    tileset, widthTiles: kit.width, heightTiles: kit.height, cells, scale: 1, transparentBackground: true,
    backgroundTile: doodad.kind === "wall" ? null : reliefTopGrassTile(tileset) ?? null,
  });
  return canvas;
}

type ReliefExampleKind = ReliefBrushMode | "ramp";

let activeReliefExample: { readonly element: HTMLElement; readonly target: HTMLElement } | null = null;
let reliefExampleTimer: ReturnType<typeof setTimeout> | null = null;

function hideReliefExample(): void {
  if (reliefExampleTimer !== null) clearTimeout(reliefExampleTimer);
  reliefExampleTimer = null;
  activeReliefExample?.element.remove();
  activeReliefExample = null;
}

function reliefExampleStage(kind: ReliefExampleKind): HTMLElement {
  return el("div", {
    class: `relief-example-stage is-${kind}`,
    attrs: { "aria-hidden": "true" },
    children: [
      el("span", { class: "relief-example-block block-a" }),
      el("span", { class: "relief-example-block block-b" }),
      el("span", { class: "relief-example-block block-c" }),
      el("span", { class: "relief-example-ramp" }),
      el("span", { class: "relief-example-arrow", text: kind === "ramp" ? "→" : "↕" }),
    ],
  });
}

function showReliefExample(target: HTMLElement, kind: ReliefExampleKind, label: string, help: string): void {
  hideReliefExample();
  hideDelayedTooltip();
  const popover = el("div", {
    class: "relief-example-popover",
    attrs: { role: "tooltip" },
    dataset: { testid: "relief-example-preview", example: kind },
    children: [
      el("div", { class: "relief-example-title", children: [el("b", { text: label }), el("span", { text: "예시" })] }),
      reliefExampleStage(kind),
      el("p", { class: "relief-example-help", text: help }),
    ],
  });
  document.body.append(popover);
  const rect = target.getBoundingClientRect();
  const placement = computeTooltipPlacement({
    size: { width: popover.offsetWidth || 232, height: popover.offsetHeight || 154 },
    target: { left: rect.left, right: rect.right, top: rect.top, bottom: rect.bottom, width: rect.width, height: rect.height },
    viewport: { width: window.innerWidth, height: window.innerHeight },
  });
  popover.classList.add(placement.side === "above" ? "side-above" : "side-below");
  popover.style.left = `${placement.left}px`;
  popover.style.top = `${placement.top}px`;
  activeReliefExample = { element: popover, target };
}

function attachReliefExample(target: HTMLElement, kind: ReliefExampleKind, label: string, help: string): void {
  // 예시 팝오버가 이미 이름·동작을 보여 주므로 지연 툴팁·네이티브 title 중복 표시를 막는다.
  target.dataset.delayedTooltipAttached = "1";
  target.removeAttribute("title");
  const schedule = (): void => {
    hideReliefExample();
    hideDelayedTooltip();
    reliefExampleTimer = setTimeout(() => showReliefExample(target, kind, label, help), 360);
  };
  const reveal = (): void => {
    hideReliefExample();
    hideDelayedTooltip();
    showReliefExample(target, kind, label, help);
  };
  const dismiss = (): void => {
    if (activeReliefExample?.target === target || reliefExampleTimer !== null) hideReliefExample();
  };
  target.addEventListener("pointerenter", schedule);
  target.addEventListener("pointerleave", dismiss);
  target.addEventListener("pointerdown", dismiss);
  target.addEventListener("focus", reveal);
  target.addEventListener("blur", dismiss);
}

/**
 * 캔버스 영역에 지형 막대를 붙인다. 「지형」 도구일 때만 보인다. 해제 함수를 돌려준다.
 */
export function mountReliefToolbar(canvasArea: HTMLElement): () => void {
  const hint = el("div", { class: "relief-bar-hint", dataset: { testid: "relief-brush-hint" } });
  const modes = el("div", { class: "relief-bar-group", attrs: { role: "group", "aria-label": "높낮이 붓 방식" } });
  const modeButtons = new Map<ReliefBrushMode, HTMLButtonElement>();
  for (const [mode, label, help, path] of MODES) {
    const button = el("button", {
      class: "relief-bar-icon relief-bar-mode",
      attrs: { type: "button", "aria-label": label, "aria-pressed": "false", title: `${label} · ${help} · 오른쪽 버튼: ${rightButtonLabel(mode)}` },
      dataset: { testid: `relief-mode-${mode}` },
      children: [svgIcon(path), el("span", { class: "relief-bar-mode-label", text: label })],
      on: { click: () => editorState.set({ reliefMode: mode, reliefDoodad: null, terrainBrush: "height", reliefBridgeStart: null }) },
    }) as HTMLButtonElement;
    modeButtons.set(mode, button);
    modes.append(button);
    attachReliefExample(button, mode, label, help);
  }
  const levelValue = el("b", { class: "relief-bar-level-value", dataset: { testid: "relief-level-value" } });
  const levelLabel = el("span", { class: "relief-bar-level-label", dataset: { testid: "relief-level-label" }, text: "최대 단" });
  const level = el("div", {
    class: "relief-bar-level",
    attrs: { title: "올리기·산은 이 단을 넘지 않고, 단 지정은 이 단으로 맞춘다" },
    children: [
      levelLabel,
      el("button", { text: "−", attrs: { type: "button", "aria-label": "높낮이 한 단 낮추기" }, dataset: { testid: "relief-level-down" },
        on: { click: () => editorState.set({ reliefLevel: Math.max(1, editorState.get().reliefLevel - 1) }) } }),
      levelValue,
      el("button", { text: "+", attrs: { type: "button", "aria-label": "높낮이 한 단 높이기" }, dataset: { testid: "relief-level-up" },
        on: { click: () => editorState.set({ reliefLevel: Math.min(RELIEF_MAX_LEVEL, editorState.get().reliefLevel + 1) }) } }),
    ],
  });
  const grass = el("button", {
    class: "relief-bar-icon relief-bar-labeled-action", children: [terrainToolbarIcon("grass"), el("span", { class: "relief-bar-action-label", text: "윗면 풀" })],
    attrs: { type: "button", title: "올린 칸 윗면을 칩셋의 기본 풀로 덮는다 — 0단으로 내리면 원래 바닥으로 돌린다", "aria-pressed": "true" },
    dataset: { testid: "relief-top-grass" },
    on: { click: () => editorState.set({ reliefTopGrass: !editorState.get().reliefTopGrass }) },
  }) as HTMLButtonElement;
  const style = el("select", {
    class: "relief-bar-style",
    attrs: { "aria-label": "절벽 양식", title: "절벽 양식 — 높이를 칠한 뒤에 고른다" },
    dataset: { testid: "relief-style-select" },
    on: { change: (event) => {
      const { mapId } = currentMapAndTileset();
      if (!mapId || !(event.currentTarget instanceof HTMLSelectElement)) return;
      const value = event.currentTarget.value || null;
      recordMapEditIfChanged(mapId, () => { setReliefStyle(mapId, value); });
    } },
  }) as HTMLSelectElement;
  style.append(el("option", { value: "", text: "흙벽(기본)" }));
  for (const key of Object.keys(RELIEF_STYLES)) style.append(el("option", { value: key, text: STYLE_LABELS[key] ?? key }));
  const doodadButton = el("button", {
    class: "relief-bar-icon relief-bar-labeled-action", children: [terrainToolbarIcon("doodad"), el("span", { class: "relief-bar-action-label", text: "경사로·다리" })],
    attrs: { type: "button", title: "계단·경사로·벽면·나무·바위·다리를 고른다 (D)", "aria-pressed": "false", "aria-haspopup": "dialog", "aria-controls": "relief-doodad-popup", "aria-expanded": "false" },
    dataset: { testid: "relief-doodad-toggle" },
    on: { click: () => {
      const open = !editorState.get().reliefDoodadOpen;
      editorState.set({ reliefDoodadOpen: open, ...(open ? { terrainDesignOpen: false, terrainHouseDrag: null, terrainVisionPreview: false } : { reliefDoodad: null, reliefBridgeStart:null }) });
    } },
  }) as HTMLButtonElement;
  const sep = () => el("span", { class: "relief-bar-sep", attrs: { "aria-hidden": "true" } });
  const terrainTools=el("div",{class:"relief-bar-group",attrs:{role:"group","aria-label":"지형 설치 방식"}});
  const terrainButtons=new Map<string,HTMLButtonElement>();
  for(const [value,label] of [["height","높이 붓"],["surface","바닥 칠"],["river","강"],["group","나무 고르기"]] as const){
    const b=el("button",{class:"relief-bar-icon",children:[terrainToolbarIcon(value), el("span", { class: "relief-side-tool-label", text: label })],attrs:{type:"button","aria-label":label,"aria-pressed":"false"},dataset:{testid:`terrain-tool-${value}`},
      on:{click:()=>editorState.set({terrainBrush:value,terrainDesignOpen:false,reliefDoodadOpen:false,reliefDoodad:null,reliefBridgeStart:null,terrainMoveGroup:false,terrainPoints:null,terrainHouseDrag:null,terrainVisionPreview:false})}}) as HTMLButtonElement;
    terrainButtons.set(value,b);terrainTools.append(b);
  }
  for (const [value, label] of [["house", "집"], ["road", "길"]] as const) {
    const button = el("button", { class: "relief-bar-icon", children: [terrainToolbarIcon(value), el("span", { class: "relief-side-tool-label", text: label })], attrs: { type: "button", "aria-label": label, "aria-pressed": "false" }, dataset: { testid: `terrain-tool-${value}` }, on: { click: () => { selectTerrainDesignTool(value); editorState.set({ terrainVisionPreview: false, ...(value === "road" ? { terrainRoadDrag: true } : {}) }); } } }) as HTMLButtonElement;
    terrainButtons.set(value, button); terrainTools.append(button);
  }
  const material=el("select",{class:"relief-bar-style",attrs:{"aria-label":"표면 재질"},dataset:{testid:"terrain-material"},on:{change:e=>editorState.set({terrainMaterial:(e.target as HTMLSelectElement).value as "grass"|"dirt"|"stone"})}}) as HTMLSelectElement;
  for(const key of ["grass","dirt","stone"] as const)material.append(el("option",{value:key,text:MATERIAL_LABEL[key]}));
  const moveGroup=el("button",{class:"relief-bar-icon",children:[terrainToolbarIcon("move")],attrs:{type:"button","aria-label":"군집 옮기기","aria-pressed":"false"},dataset:{testid:"terrain-group-move"},on:{click:()=>editorState.set({terrainMoveGroup:true})}}) as HTMLButtonElement;
  const deleteGroup=el("button",{class:"relief-bar-icon",children:[terrainToolbarIcon("delete")],attrs:{type:"button","aria-label":"군집 지우기"},dataset:{testid:"terrain-group-delete"},on:{click:()=>{
    const selection=editorState.get().terrainSelectedGroup;if(!selection)return;
    const map=store.getCurrent().maps[selection.mapId],group=map?.doodadGroups?.find(g=>g.id===selection.id);if(!map||!group)return;
    const cells=group.cells.map(c=>({x:c.index%map.width,y:Math.floor(c.index/map.width),layer:"upper" as const}));
    recordMapEditIfChanged(selection.mapId,()=>store.updateMapTiles(selection.mapId,draft=>deleteDoodadGroup(draft,selection.id),{label:"군집 지우기",relief:true,cells}));
    editorState.set({terrainSelectedGroup:null,terrainMoveGroup:false});
  }}}) as HTMLButtonElement;
  let optionsOpen = false;
  const advanced = el("div", { class: "relief-bar-advanced", children: [grass, style, moveGroup, deleteGroup] });
  const optionsToggle = el("button", {
    class: "relief-bar-icon relief-bar-options-toggle",
    text: "옵션",
    attrs: { type: "button", "aria-label": "지형 추가 옵션", "aria-expanded": "false", title: "윗면 풀·절벽 양식·재질·군집 옵션" },
    dataset: { testid: "relief-options-toggle" },
    on: { click: () => { optionsOpen = !optionsOpen; sync(editorState.get()); } },
  }) as HTMLButtonElement;
  const reachable=el("button",{class:"relief-bar-toggle relief-reach-toggle",children:[terrainToolbarIcon("reachable"), el("span", { text: "통행 보기" })],attrs:{type:"button","aria-label":"통행 보기","aria-pressed":"false",title:"시작 위치에서 걸어서 닿는 땅과 못 닿는 땅을 맵에 칠한다"},dataset:{testid:"terrain-reachability"},on:{click:()=>editorState.set({terrainReachability:!editorState.get().terrainReachability})}}) as HTMLButtonElement;
  // 통행 범례는 항상 보인다 — 색의 뜻을 툴팁에만 두면 없는 것과 같다(지형 리뷰 F13). 색은 editSceneRender 통행 덧칠과 같다.
  const reachLegend = el("div", { class: "relief-reach-legend", dataset: { testid: "terrain-reach-legend" }, children: [
    el("span", { class: "relief-reach-key is-ok", text: "걸어서 닿음" }),
    el("span", { class: "relief-reach-key is-bad", text: "못 닿음" }),
    el("small", { text: "시작 위치 기준 · 언덕은 경사로가 있어야 오른다" }),
  ] });
  const reachRow = el("section", { class: "relief-reach-row", children: [reachable, reachLegend] });
  const designButton = el("button", { class: "relief-bar-icon relief-bar-labeled-action", children: [terrainToolbarIcon("design"), el("span", { class: "relief-bar-action-label", text: "설계" })], attrs: { type: "button", "aria-label": "지형 설계", "aria-pressed": "false", "aria-expanded": "false", "aria-controls": "terrain-design-panel" }, dataset: { testid: "terrain-design-toggle" }, on: { click: () => { const s = editorState.get(); if (!s.terrainDesignOpen && !isTerrainDesignTool(s.terrainBrush)) selectTerrainDesignTool("contour"); else editorState.set({ terrainDesignOpen: !s.terrainDesignOpen, reliefDoodadOpen: false }); } } }) as HTMLButtonElement;
  let closeHelp: (() => void) | undefined;
  const helpButton = el("button", { class: "relief-bar-icon relief-bar-help", children: [terrainToolbarIcon("help"), el("span", { class: "relief-side-tool-label", text: "도움말" })], attrs: { type: "button", "aria-label": "지형 도움말", "aria-haspopup": "dialog" }, dataset: { testid: "terrain-help-toggle" }, on: { click: () => { closeHelp = openTerrainHelpModal(helpButton); } } });
  const context = el("div", { class: "relief-bar relief-bar-context", attrs: { role: "group", "aria-label": "선택한 지형 도구 설정" }, dataset: { testid: "terrain-tool-options" }, children: [modes, level, material, optionsToggle, advanced] });
  const landButtons = new Map<TerrainLand, HTMLButtonElement>();
  const landSizeButtons = new Map<TerrainLandSize, HTMLButtonElement>();
  const pickLand = (land: TerrainLand): void => editorState.set({
    terrainBrush: "land", terrainLand: land, terrainLandStep: null, terrainPreset: null, reliefDoodad: null, reliefDoodadOpen: false, reliefBridgeStart: null,
    terrainDesignOpen: false, terrainPoints: null, terrainHouseDrag: null, terrainVisionPreview: false,
  });
  const landSwatches = el("div", { class: "relief-land-swatches", attrs: { role: "group", "aria-label": "땅 칸" } });
  for (const { land, label, key, color } of TERRAIN_LANDS) {
    const button = el("button", {
      class: "relief-land-swatch",
      attrs: { type: "button", "aria-pressed": "false", title: `${label} (${key}) · 끌면 그 땅으로 맞춘다 · 오른쪽 버튼: 낮은 땅` },
      dataset: { testid: `terrain-land-${land}` },
      children: [el("span", { class: "relief-land-chip", attrs: { style: `background:${color}`, "aria-hidden": "true" } }), el("span", { text: label }), el("kbd", { text: key })],
      on: { click: () => pickLand(land) },
    }) as HTMLButtonElement;
    landButtons.set(land, button);
    landSwatches.append(button);
  }
  // 붓 크기는 한 체계(1·3·5·7칸)다. 땅·물·지우개 붓, 길·강·바닥 칠 폭, 높이 붓·나무 반지름이 모두 이 값을 따른다.
  const landSizes = el("div", { class: "relief-land-sizes", attrs: { role: "group", "aria-label": "붓 크기" } });
  for (const size of TERRAIN_LAND_SIZES) {
    const button = el("button", {
      class: "relief-bar-size", text: size === "rect" ? "사각형" : String(size),
      attrs: { type: "button", "aria-pressed": "false", title: size === "rect" ? "끌어서 사각형 하나를 한 번에 (Shift+끌기와 같다)" : `붓 크기 ${size}칸 · [ ] 로 바꾼다` },
      dataset: { testid: `terrain-land-size-${size}` },
      on: { click: () => editorState.set(size === "rect" ? { terrainLandSize: "rect" } : brushSizePatch(size)) },
    }) as HTMLButtonElement;
    landSizeButtons.set(size, button);
    landSizes.append(button);
  }
  // 처음 보이는 자리에는 붓 크기 단추 하나 — 누를 때마다 1·3·5·7·사각형을 돈다. 다섯 칸 줄은 고급에 남는다(버튼 줄이기 2회차).
  const sizeCycleLabel = (size: TerrainLandSize): string => size === "rect" ? "붓 크기 · 사각형" : `붓 크기 · ${size}칸`;
  const sizeCycle = el("button", {
    class: "relief-bar-size relief-size-cycle",
    attrs: { type: "button", title: "누를 때마다 1·3·5·7칸·사각형 · [ ] 로도 바꾼다" },
    dataset: { testid: "terrain-land-size-cycle" },
    on: { click: () => {
      const current = TERRAIN_LAND_SIZES.indexOf(editorState.get().terrainLandSize);
      const next = TERRAIN_LAND_SIZES[(current + 1) % TERRAIN_LAND_SIZES.length]!;
      editorState.set(next === "rect" ? { terrainLandSize: "rect" } : brushSizePatch(next));
    } },
  }) as HTMLButtonElement;
  const frameLock = el("button", {
    class: "relief-bar-toggle relief-frame-lock", text: "땅 모양 잠금 (조수만)",
    attrs: { type: "button", "aria-pressed": "false", title: "조수(AI)가 높이·절벽·물 깊이를 바꾸지 못하게 막는다. 내 붓과 타일 칠하기는 그대로 된다." },
    dataset: { testid: "terrain-frame-lock" },
    on: { click: () => {
      const { mapId } = currentMapAndTileset();
      if (!mapId) return;
      const on = store.getCurrent().maps[mapId]?.terrainDesign?.frameLock !== true;
      recordMapEditIfChanged(mapId, () => store.updateMap(mapId, (draft) => {
        const next = { ...draft.terrainDesign };
        if (on) next.frameLock = true; else delete next.frameLock;
        draft.terrainDesign = Object.keys(next).length ? next : undefined;
      }, { label: on ? "땅 모양 잠금" : "땅 모양 잠금 풀기" }), { label: on ? "땅 모양 잠금" : "땅 모양 잠금 풀기" });
    } },
  }) as HTMLButtonElement;
  // ── 기본 도구 6개 — 처음 쓰는 사람이 설명 없이 고를 수 있는 일상어 이름. 나머지는 아래 세부 도구.
  const treeDoodad = (): ReliefDoodad | undefined => reliefDoodadCatalog(currentMapAndTileset().tileset).find((doodad) => doodad.tab === "tree");
  const MAIN_TOOLS: readonly { readonly id: MainTerrainTool; readonly label: string; readonly help: string; readonly icon: Parameters<typeof terrainToolbarIcon>[0] }[] = [
    { id: "raise", label: "땅 올리기", help: "끌면 누른 칸보다 한 층 높은 언덕이 된다 · 오른쪽 버튼: 땅 내리기", icon: "raise" },
    { id: "lower", label: "땅 내리기", help: "끌면 한 층 낮아진다 · 오른쪽 버튼: 땅 올리기", icon: "lower" },
    { id: "water", label: "물", help: "끌면 물이 된다 · 물가는 저절로 생긴다", icon: "water" },
    { id: "road", label: "길", help: "끌고 놓으면 길이 깔린다 · 언덕을 만나면 경사로를 맞춘다", icon: "road" },
    { id: "forest", label: "숲", help: "누를 때마다 나무 무리를 심는다", icon: "tree" },
    { id: "erase", label: "지우개", help: "끌면 평평한 풀밭으로 돌아간다 · 물도 마른다", icon: "eraser" },
  ];
  const pickMainTool = (tool: MainTerrainTool): void => {
    const clear = { reliefDoodadOpen: false, reliefBridgeStart: null, terrainDesignOpen: false, terrainPoints: null, terrainHouseDrag: null, terrainVisionPreview: false, terrainMoveGroup: false, terrainPreset: null } as const;
    if (tool === "road") { selectTerrainDesignTool("road"); editorState.set({ ...clear, reliefDoodad: null, terrainRoadDrag: true }); return; }
    if (tool === "forest") {
      const tree = treeDoodad();
      if (tree) editorState.set({ ...clear, reliefDoodad: tree.id, terrainBrush: "height", reliefClusterEnabled: true });
      return;
    }
    const land: Partial<EditorState> = tool === "raise" || tool === "lower" ? { terrainLandStep: tool }
      : { terrainLandStep: null, terrainLand: tool === "water" ? "water" : 0 };
    editorState.set({ ...clear, ...land, terrainBrush: "land", reliefDoodad: null });
  };
  const mainButtons = new Map<MainTerrainTool, HTMLButtonElement>();
  const mainGrid = el("div", { class: "relief-main-tools", attrs: { role: "group", "aria-label": "지형 도구" } });
  for (const tool of MAIN_TOOLS) {
    const button = el("button", {
      class: "relief-main-tool",
      attrs: { type: "button", "aria-pressed": "false", title: `${tool.label} · ${tool.help}` },
      dataset: { testid: `terrain-main-${tool.id}` },
      children: [terrainToolbarIcon(tool.icon), el("span", { class: "relief-main-tool-label", text: tool.label })],
      on: { click: () => pickMainTool(tool.id) },
    }) as HTMLButtonElement;
    mainButtons.set(tool.id, button);
    mainGrid.append(button);
  }
  // 한 번에: 프리셋을 고르고 맵을 한 번 누르면 언덕 하나·강 하나·오솔길이 깔린다(terrainPresets.ts).
  const presetButtons = new Map<TerrainPreset, HTMLButtonElement>();
  const presetRow = el("div", { class: "relief-preset-row", attrs: { role: "group", "aria-label": "한 번에" } });
  for (const preset of TERRAIN_PRESETS) {
    const button = el("button", {
      class: "relief-preset", text: preset.label,
      attrs: { type: "button", "aria-pressed": "false", title: `${preset.label} · ${preset.help} · Esc: 그만` },
      dataset: { testid: `terrain-preset-${preset.id}` },
      on: { click: () => editorState.set({
        terrainPreset: editorState.get().terrainPreset === preset.id ? null : preset.id, terrainBrush: "land", terrainLandStep: null, reliefDoodad: null,
        reliefDoodadOpen: false, reliefBridgeStart: null, terrainDesignOpen: false, terrainPoints: null, terrainHouseDrag: null, terrainVisionPreview: false,
      }) },
    }) as HTMLButtonElement;
    presetButtons.set(preset.id, button);
    presetRow.append(button);
  }
  const mainTools = el("section", {
    class: "relief-main-palette", dataset: { testid: "terrain-main-tools" },
    children: [
      el("h4", { class: "relief-side-subtitle", text: "도구" }), mainGrid,
      sizeCycle,
    ],
  });
  const landPalette = el("section", {
    class: "relief-land-palette", dataset: { testid: "terrain-land-palette" },
    children: [el("h4", { class: "relief-side-subtitle", text: "땅 높이 고르기" }), landSwatches, frameLock],
  });
  const rampQuickAction = el("button", {
    class: "relief-ramp-quick-action",
    attrs: {
      type: "button",
      "aria-label": "경사로 붙이기",
      "aria-pressed": "false",
      title: "경사로를 바로 선택한다 — 낮은 땅 가장자리를 캔버스에서 클릭",
    },
    dataset: { testid: "relief-ramp-quick" },
    children: [
      el("span", { class: "relief-ramp-quick-icon", children: [terrainToolbarIcon("doodad")] }),
      el("span", { class: "relief-ramp-quick-copy", children: [
        el("b", { text: "경사로 붙이기" }),
        el("small", { text: "낮은 땅 가장자리를 클릭" }),
      ] }),
      el("span", { class: "relief-ramp-quick-key", text: "다음" }),
    ],
    on: { click: () => {
      const { tileset } = currentMapAndTileset();
      const ramp = reliefDoodadCatalog(tileset).find((doodad) => doodad.kind === "ramp" && !doodad.stairs)
        ?? reliefDoodadCatalog(tileset).find((doodad) => doodad.kind === "ramp");
      if (!ramp) return;
      editorState.set({
        terrainBrush: "land",
        reliefDoodad: ramp.id,
        reliefDoodadOpen: false,
        reliefBridgeStart: null,
        terrainDesignOpen: false,
        terrainHouseDrag: null,
        terrainVisionPreview: false,
      });
    } },
  }) as HTMLButtonElement;
  attachReliefExample(rampQuickAction, "ramp", "경사로 붙이기", "낮은 땅 가장자리를 클릭하면 두 높이를 경사로로 연결합니다.");
  const bar = el("div", {
    class: "relief-bar",
    attrs: { role: "toolbar", "aria-label": "지형 도구" },
    dataset: { testid: "relief-brush-controls" },
    children: [terrainTools, sep(), doodadButton, designButton, el("button", {
      class: "relief-bar-icon", children: [terrainToolbarIcon("sun"), el("span", { class: "relief-side-tool-label", text: "광원" })],
      attrs: { type: "button", "aria-label": "태양과 그림자", title: "태양 방향·고도와 지형 그림자 설정", "aria-haspopup": "dialog" },
      dataset: { testid: "terrain-sunlight-settings" },
      on: { click: () => { const id = editorState.get().currentMapId; const map = id ? store.getCurrent().maps[id] : undefined; if (map) openMapPropertiesDialog(map.id, map.name, { focus: "sunlight" }); } },
    }), sep(), helpButton],
  });

  // ── 지형지물 팝업 ──
  const tabs = el("div", { class: "relief-pop-tabs", attrs: { role: "tablist", "aria-label": "지형지물 종류" } });
  const grid = el("div", { class: "relief-pop-grid", attrs: { id: "relief-doodad-grid", role: "tabpanel" }, dataset: { testid: "relief-doodad-grid" } });
  const foot = el("div", { class: "relief-pop-foot" });
  const options=el("div",{class:"relief-pop-options"});
  const rampWidth=el("select",{class:"relief-bar-style",attrs:{"aria-label":"경사로 폭"},dataset:{testid:"relief-ramp-width"},on:{change:e=>editorState.set({reliefRampWidth:Number((e.target as HTMLSelectElement).value) as 2|4|6})}}) as HTMLSelectElement;
  for(const width of [2,4,6])rampWidth.append(el("option",{value:String(width),text:`폭 ${width}칸`}));
  const clusterToggle=el("button",{class:"relief-bar-toggle",text:"군집 배치",attrs:{type:"button","aria-pressed":"true"},dataset:{testid:"relief-cluster-toggle"},on:{click:()=>editorState.set({reliefClusterEnabled:!editorState.get().reliefClusterEnabled})}}) as HTMLButtonElement;
  const density=el("select",{class:"relief-bar-style",attrs:{"aria-label":"군집 밀도"},dataset:{testid:"relief-cluster-density"},on:{change:e=>editorState.set({reliefClusterDensity:Number((e.target as HTMLSelectElement).value)})}}) as HTMLSelectElement;
  for(const [value,label] of [[15,"성김"],[35,"보통"],[70,"빽빽"]] as const)density.append(el("option",{value:String(value),text:label}));
  options.append(rampWidth,clusterToggle,density);
  const head = el("div", {
    class: "relief-pop-head",
    children: [
      el("b", { text: "◆ 지형지물" }),
      el("span", { text: "언덕·절벽에 붙는 것들" }),
      el("button", { text: "✕", attrs: { type: "button", "aria-label": "지형지물 닫기" }, dataset: { testid: "relief-doodad-close" },
        on: { click: () => editorState.set({ reliefDoodadOpen: false, reliefDoodad: null, reliefBridgeStart:null }) } }),
    ],
  });
  const pop = el("div", {
    class: "relief-pop",
    attrs: { id: "relief-doodad-popup", role: "dialog", "aria-label": "지형지물" },
    dataset: { testid: "relief-doodad-popup" },
    children: [head, tabs, options, grid, foot],
  });
  let activeTab: ReliefDoodadTab = "ramp";
  let gridKey = "";
  const FOOT: Record<ReliefDoodadTab, string> = {
    ramp: "절벽 아래 평지에 놓아 언덕 위로 오르는 길을 만든다.",
    wall: "남쪽 절벽 면에 덩굴·담쟁이를 건다.",
    tree: "같은 높이의 땅이나 언덕 윗면에 놓는다.",
    rock: "같은 높이의 땅이나 언덕 윗면에 놓는다.",
    bridge: "첫 둑 클릭 → 같은 줄의 반대 둑 클릭. 폭 2칸. Esc: 시작점 취소.",
  };
  const renderTabs = (): void => {
    tabs.replaceChildren(...RELIEF_DOODAD_TABS.map(({ id, label }) => el("button", {
      class: "relief-pop-tab" + (id === activeTab ? " is-active" : ""), text: label,
      attrs: { id: `relief-tab-${id}`, type: "button", role: "tab", "aria-controls": "relief-doodad-grid", "aria-selected": String(id === activeTab) },
      dataset: { testid: `relief-doodad-tab-${id}` },
      on: { click: () => { activeTab = id; gridKey = ""; renderTabs(); renderGrid(); } },
    })));
  };
  const renderGrid = (): void => {
    grid.setAttribute("aria-labelledby", `relief-tab-${activeTab}`);
    rampWidth.hidden=activeTab!=="ramp";
    clusterToggle.hidden=density.hidden=activeTab!=="tree" && activeTab!=="rock";
    const { tileset } = currentMapAndTileset();
    const key = `${tileset?.id ?? ""}|${activeTab}`;
    if (key !== gridKey) {
      gridKey = key;
      const items = reliefDoodadCatalog(tileset).filter((doodad) => doodad.tab === activeTab);
      grid.replaceChildren(...items.map((doodad) => {
        const thumb = doodadThumb(doodad, tileset);
        thumb.classList.add("relief-pop-thumb");
        return el("button", {
          class: "relief-pop-item",
          attrs: { type: "button", title: doodad.label, "aria-pressed": "false" },
          dataset: { testid: `relief-doodad-${doodad.id}`, doodadId: doodad.id },
          children: [thumb, el("span", { text: doodad.label })],
          on: { click: () => editorState.set({ reliefDoodad: editorState.get().reliefDoodad === doodad.id ? null : doodad.id, terrainBrush:"height", reliefBridgeStart:null }) },
        });
      }));
      if (items.length === 0) grid.append(el("p", { class: "relief-pop-empty", text: "이 칩셋에는 이 탭에 맞는 키트가 없다." }));
      foot.textContent = FOOT[activeTab];
    }
    const picked = editorState.get().reliefDoodad;
    for (const item of grid.querySelectorAll<HTMLElement>(".relief-pop-item")) {
      const on = item.dataset.doodadId === picked;
      item.classList.toggle("is-active", on);
      item.setAttribute("aria-pressed", String(on));
    }
  };
  // 머리를 잡고 끌어 옮긴다 — 캔버스를 가리는 자리면 비켜 둔다.
  let drag: { readonly sx: number; readonly sy: number; readonly ox: number; readonly oy: number } | null = null;
  head.addEventListener("pointerdown", (event) => {
    if ((event.target as HTMLElement).closest("button")) return;
    const area = canvasArea.getBoundingClientRect(), rect = pop.getBoundingClientRect();
    drag = { sx: event.clientX, sy: event.clientY, ox: rect.left - area.left, oy: rect.top - area.top };
    head.setPointerCapture(event.pointerId);
  });
  head.addEventListener("pointermove", (event) => {
    if (!drag) return;
    pop.style.left = `${Math.min(Math.max(0, canvasArea.clientWidth - pop.offsetWidth), Math.max(0, drag.ox + event.clientX - drag.sx))}px`;
    pop.style.top = `${Math.min(Math.max(0, canvasArea.clientHeight - pop.offsetHeight), Math.max(0, drag.oy + event.clientY - drag.sy))}px`;
    pop.style.right = "auto";
  });
  head.addEventListener("pointerup", () => { drag = null; });
  head.addEventListener("pointercancel", () => { drag = null; });

  // 「타일 그리기」 되돌아가기 단추는 뚝었다 — 상단 「바닥」 칸이 같은 일을 한다(버튼 줄이기 2회차).
  const sideHeader = el("div", {
    class: "relief-side-head",
    children: [el("h3", { text: "지형" })],
  });
  // 처음 열 때만 보이는 3단계 안내 카드. 화면을 덮는 코치 마크가 아니라 패널 안 글이고, 닫으면 다시 뜨지 않는다.
  const guide = el("section", {
    class: "relief-first-guide", dataset: { testid: "terrain-first-guide" },
    attrs: { "aria-label": "지형 처음 쓰기" },
    children: [
      el("b", { text: "처음이세요? 세 단계면 됩니다" }),
      el("ol", { children: [
        el("li", { text: "아래 도구에서 「땅 올리기」를 고릅니다" }),
        el("li", { text: "맵에서 끌면 언덕이 생깁니다" }),
        el("li", { text: "「경사로 붙이기」로 오를 길을 냅니다. 틀리면 Ctrl+Z" }),
      ] }),
      el("button", {
        class: "btn relief-first-guide-close", text: "알겠어요",
        attrs: { type: "button" }, dataset: { testid: "terrain-first-guide-close" },
        on: { click: () => { guide.hidden = true; markTerrainGuideSeen(); } },
      }),
    ],
  });
  guide.hidden = terrainGuideSeen();
  // 고급: 처음 쓰는 사람에게 필요 없는 도구는 접어 둔다. 닫힌 채 시작하고, 열린 상태는 패널이 살아 있는 동안 유지한다.
  const advancedSection = el("details", {
    class: "relief-advanced", dataset: { testid: "terrain-advanced" },
    children: [
      el("summary", { dataset: { testid: "terrain-advanced-toggle" }, children: [el("b", { text: "고급" }), el("small", { text: "붓 크기 칸·한 번에·통행 보기·높이 붓·바닥 칠·절벽 모양·집·설계·땅 모양 잠금" })] }),
      // 드문 조작은 고급 안 — 「한 번에」 언덕·강·오솛길은 영역을 잡고 조수에게 말해도 된다(버튼 줄이기 2회차).
      el("h4", { class: "relief-side-subtitle", text: "붓 크기" }), landSizes,
      el("h4", { class: "relief-side-subtitle", text: "한 번에" }), presetRow,
      reachRow,
      landPalette,
      context,
      el("h4", { class: "relief-side-subtitle", text: "세부 도구" }),
      bar,
    ],
  });
  const sidePanel = el("section", {
    class: "relief-side-panel",
    attrs: { "aria-label": "지형" },
    dataset: { testid: "relief-side-panel" },
    children: [
      sideHeader,
      el("p", { class: "relief-side-description", text: "도구를 고르고 맵에서 끌면 절벽과 물가는 저절로 생깁니다." }),
      guide,
      mainTools,
      rampQuickAction,
      advancedSection,
    ],
  });
  installDelayedTooltips(sidePanel);
  const syncSide = (state: EditorState): void => {
    const visible = state.tool === "relief" && state.layer !== "event";
    let root = sidePanel.parentElement;
    if (!root && typeof document !== "undefined") {
      const paletteRoot = document.querySelector<HTMLElement>('[data-testid="left-palette-root"]');
      if (paletteRoot) {
        paletteRoot.querySelector<HTMLElement>('[data-testid="relief-side-panel"]')?.remove();
        paletteRoot.append(sidePanel);
        root = paletteRoot;
      }
    }
    if (sidePanel.hidden !== !visible) sidePanel.hidden = !visible;
    const tileSurface = root?.querySelector<HTMLElement>(":scope > .palette-work-shell");
    if (tileSurface && tileSurface.hidden !== visible) tileSurface.hidden = visible;
  };
  activeReliefSide = { panel: sidePanel, sync: syncSide };
  const dock = el("div", { class: "relief-bar-dock", children: [hint] });
  const host = el("div", { class: "relief-toolbar-host", dataset: { testid: "relief-toolbar" }, children: [pop, dock] });
  canvasArea.append(host);
  const offDesign = mountTerrainDesignPanel(host);
  installDelayedTooltips(host);

  let hover: ReliefDoodadHoverDetail = null;
  const sync = (state: EditorState): void => {
    const visible = state.tool === "relief" && state.layer !== "event";
    activeReliefSide?.sync(state);
    if (host.hidden !== !visible) host.hidden = !visible;
    if (!visible) return;
    designButton.classList.toggle("is-active", state.terrainDesignOpen);
    designButton.setAttribute("aria-pressed", String(state.terrainDesignOpen));
    designButton.setAttribute("aria-expanded", String(state.terrainDesignOpen));
    const landMode = state.terrainBrush === "land" && !state.reliefDoodad;
    const framed = !!state.currentMapId && store.getCurrent().maps[state.currentMapId]?.terrainDesign?.frameLock === true;
    frameLock.classList.toggle("is-active", framed); frameLock.setAttribute("aria-pressed", String(framed));
    frameLock.textContent = framed ? "땅 모양 잠김 (조수만 막음)" : "땅 모양 잠금 (조수만)";
    const presetOn = landMode && state.terrainPreset ? state.terrainPreset : null;
    for (const [id, button] of presetButtons) { const on = id === presetOn; button.classList.toggle("is-active", on); button.setAttribute("aria-pressed", String(on)); }
    const stepTool: MainTerrainTool | null = presetOn ? null : state.reliefDoodad
      ? (reliefDoodadCatalog(currentMapAndTileset().tileset).find((d) => d.id === state.reliefDoodad)?.tab === "tree" ? "forest" : null)
      : state.terrainBrush === "road" ? "road"
      : landMode ? (state.terrainLandStep ?? (state.terrainLand === "water" ? "water" : state.terrainLand === 0 ? "erase" : null))
      : null;
    for (const [tool, button] of mainButtons) { const on = tool === stepTool; button.classList.toggle("is-active", on); button.setAttribute("aria-pressed", String(on)); }
    mainButtons.get("forest")!.disabled = !treeDoodad();
    for (const [land, button] of landButtons) { const on = landMode && !presetOn && !state.terrainLandStep && land === state.terrainLand; button.classList.toggle("is-active", on); button.setAttribute("aria-pressed", String(on)); }
    for (const [size, button] of landSizeButtons) { const on = size === state.terrainLandSize; button.classList.toggle("is-active", on); button.setAttribute("aria-pressed", String(on)); }
    const cycleText = sizeCycleLabel(state.terrainLandSize);
    if (sizeCycle.textContent !== cycleText) sizeCycle.textContent = cycleText;
    for(const [value,b] of terrainButtons){const on=value===state.terrainBrush&&!state.reliefDoodad;b.classList.toggle("is-active",on);b.setAttribute("aria-pressed",String(on));}
    const heightMode=state.terrainBrush==="height"&&!state.reliefDoodad;
    modes.hidden=level.hidden=grass.hidden=style.hidden=!heightMode;
    optionsToggle.hidden = false;
    optionsToggle.classList.toggle("is-active", optionsOpen);
    optionsToggle.setAttribute("aria-expanded", String(optionsOpen));
    advanced.hidden = !optionsOpen;
    material.hidden=state.terrainBrush!=="surface";
    moveGroup.hidden=deleteGroup.hidden=state.terrainBrush!=="group";
    const selection=state.terrainSelectedGroup;
    const selectedExists=!!selection&&selection.mapId===editorState.get().currentMapId&&!!store.getCurrent().maps[selection.mapId]?.doodadGroups?.some(g=>g.id===selection.id);
    moveGroup.disabled=deleteGroup.disabled=!selectedExists;
    moveGroup.classList.toggle("is-active",state.terrainMoveGroup);
    moveGroup.setAttribute("aria-pressed",String(state.terrainMoveGroup));
    context.hidden = false;
    material.value=state.terrainMaterial;rampWidth.value=String(state.reliefRampWidth);density.value=String(state.reliefClusterDensity);
    clusterToggle.setAttribute("aria-pressed",String(state.reliefClusterEnabled));clusterToggle.classList.toggle("is-active",state.reliefClusterEnabled);
    reachable.setAttribute("aria-pressed",String(state.terrainReachability));reachable.classList.toggle("is-active",state.terrainReachability);
    for (const [mode, button] of modeButtons) {
      const on = mode === state.reliefMode && !state.reliefDoodad;
      button.classList.toggle("is-active", on);
      button.setAttribute("aria-pressed", String(on));
    }
    levelValue.textContent = t("{0}단").replace("{0}", String(state.reliefLevel));
    const levelModeLabel = state.reliefMode === "set" ? "맞출 단" : state.reliefMode === "flatten" ? "기준 단" : state.reliefMode === "canyon" ? "바닥 단" : "최대 단";
    levelLabel.textContent = levelModeLabel;
    level.title = state.reliefMode === "flatten" ? "처음 누른 칸의 높이로 맞춘다" : state.reliefMode === "set" ? "고른 단으로 맞춘다" : state.reliefMode === "canyon" ? "골짜기는 0단까지 판다" : "올리기·산은 이 단을 넘지 않는다";
    grass.classList.toggle("is-active", state.reliefTopGrass);
    grass.setAttribute("aria-pressed", String(state.reliefTopGrass));
    const { tileset, hasRelief, style: currentStyle } = currentMapAndTileset();
    for(const option of material.options)option.disabled=(terrainMaterialTile(tileset,option.value as TerrainMaterial)??-1)<0;
    terrainButtons.get("river")!.disabled=(terrainMaterialTile(tileset,"water")??-1)<0;
    grass.disabled = reliefTopGrassTile(tileset) === undefined;
    style.disabled = !hasRelief;
    style.value = currentStyle ?? "";
    doodadButton.classList.toggle("is-active", state.reliefDoodadOpen || !!state.reliefDoodad);
    doodadButton.setAttribute("aria-pressed", String(state.reliefDoodadOpen || !!state.reliefDoodad));
    doodadButton.setAttribute("aria-expanded", String(state.reliefDoodadOpen));
    pop.hidden = !state.reliefDoodadOpen;
    if (state.reliefDoodadOpen) renderGrid();
    const picked = state.reliefDoodad ? reliefDoodadCatalog(tileset).find((doodad) => doodad.id === state.reliefDoodad) : undefined;
    const rampQuickActive = picked?.kind === "ramp" && !state.reliefDoodadOpen;
    rampQuickAction.classList.toggle("is-active", !!rampQuickActive);
    rampQuickAction.setAttribute("aria-pressed", String(!!rampQuickActive));
    hint.classList.toggle("is-bad", !!picked && hover?.ok === false);
    hint.classList.toggle("is-ok", !!picked && hover?.ok === true);
      hint.textContent = picked
      ? hover && hover.label === picked.label
        ? `${picked.label} — ${hover.ok ? "✓" : "✕"} ${hover.reason} · 오른쪽 버튼·Esc: 그만 놓기`
        : picked.kind === "ramp"
          ? `${picked.label} · 낮은 땅 가장자리를 클릭해 붙이세요`
          : `${picked.label} · 캔버스에서 배치 위치를 고르세요`
      : `지형 · ${MODE_LABEL[state.reliefMode]} · ${MODES.find(([mode]) => mode === state.reliefMode)?.[2] ?? "캔버스에서 드래그"} · 우클릭: ${rightButtonLabel(state.reliefMode)} · Shift: 정밀 붓`;
    if(state.reliefBridgeStart?.mapId===state.currentMapId)hint.textContent="첫 둑 선택됨 — 같은 줄의 반대편 둑을 누른다 · Esc: 시작점 취소";
    if (state.terrainBrush === "crayon" && !state.reliefDoodad) {
      const map = state.currentMapId ? store.getCurrent().maps[state.currentMapId] : undefined;
      const ctx = state.terrainContextOverride ?? detectTerrainContext(map, tileset);
      const active = resolveActiveCrayon(ctx, tileset, state.terrainCrayonId);
      const sizeText = state.terrainLandSize === "rect" ? "사각형" : state.terrainLandSize <= 1 ? "작게" : state.terrainLandSize <= 3 ? "보통" : "크게";
      hint.textContent = `${active.hint} · 크기 ${sizeText} · 우클릭: ${TERRAIN_CONTEXT_META[ctx].eraserLabel}`;
    } else if (presetOn) {
      const preset = TERRAIN_PRESETS.find((entry) => entry.id === presetOn)!;
      hint.textContent = `한 번에 · ${preset.label} · ${preset.help} · 맵을 한 번 누르세요 · Esc: 그만`;
    } else if (landMode && state.terrainLandStep) {
      const size = state.terrainLandSize === "rect" ? "사각형" : `${state.terrainLandSize}×${state.terrainLandSize}`;
      hint.textContent = state.terrainLandStep === "raise"
        ? `땅 올리기 · 누른 칸보다 한 층 높게 · 붓 ${size} · 오른쪽 버튼: 땅 내리기 · Shift+끌기: 사각형`
        : `땅 내리기 · 누른 칸보다 한 층 낮게 · 붓 ${size} · 오른쪽 버튼: 땅 올리기 · Shift+끌기: 사각형`;
    } else if (landMode && (state.terrainLand === 0 || state.terrainLand === "water")) {
      const size = state.terrainLandSize === "rect" ? "사각형" : `${state.terrainLandSize}×${state.terrainLandSize}`;
      hint.textContent = state.terrainLand === 0
        ? `지우개 · 끌면 평평한 풀밭으로 · 붓 ${size} · Shift+끌기: 사각형`
        : `물 · 끌면 물이 된다 · 붓 ${size} · 오른쪽 버튼: 땅으로 · Shift+끌기: 사각형`;
    } else if (landMode) {
      const land = terrainLandLabel(state.terrainLand);
      const size = state.terrainLandSize;
      hint.textContent = size === "rect"
        ? `땅 칸 · ${land} · 끌어서 사각형 · 오른쪽 버튼: 낮은 땅 · 1~4 땅 · [ ] 크기`
        : `땅 칸 · ${land} · 붓 ${size}×${size} · 오른쪽 버튼: 낮은 땅 · Shift+끌기: 사각형 · 1~4 땅 · [ ] 크기`;
    }
    if(state.terrainBrush==="surface")hint.textContent=(terrainMaterialTile(tileset,state.terrainMaterial)??-1)<0?"이 칩셋에 선택한 재질이 없다 — 다른 재질을 고르라":`표면 ${MATERIAL_LABEL[state.terrainMaterial]} · 높이 유지 · 폭 ${state.terrainWidth}칸`;
    if(state.terrainBrush==="river")hint.textContent=`강 · 끌어서 그리기 · 폭 ${state.terrainWidth}칸`;
    if(state.terrainBrush==="group")hint.textContent=state.terrainMoveGroup?"옮길 자리를 누른다 · 오른쪽 버튼·Esc: 취소":selectedExists?"군집 선택됨 — 옮기기·군집 지우기":"나무·바위 군집을 눌러 선택한다";
    if(isTerrainDesignTool(state.terrainBrush)) hint.textContent = `${TERRAIN_DESIGN_TOOLS.find(([key]) => key === state.terrainBrush)![1]} · ${state.terrainBrush === "mix" || state.terrainBrush === "mixedCluster" ? "캔버스를 눌러 배치" : state.terrainBrush === "route" ? "출발점 → 목적지" : state.terrainBrush === "stamp" ? "지형 설계에서 도장을 고르세요" : "점을 찍고 Enter: 적용"}`;
    if (state.terrainBrush === "house") {
      hint.classList.toggle("is-bad", hover?.ok === false); hint.classList.toggle("is-ok", hover?.ok === true);
      hint.textContent = hover?.label === "집 외관" ? hover.reason : state.terrainHouseResize === "roof" ? "집 · 지붕에서 좌우로 끌어 너비 조절" : "집 · 끌어서 크기 정하기";
    }
    if (state.terrainBrush === "road" && state.terrainRoadDrag && !state.terrainFeatureId) hint.textContent = `길 · 폭 ${state.terrainWidth}칸 · 끌고 놓으면 적용 · Esc: 취소`;
    if(state.terrainReachability && store.getCurrent().startMapId!==state.currentMapId)hint.textContent+=" · 시작 맵에서 통행을 확인한다";
  };
  renderTabs();
  sync(editorState.get());
  const offState = editorState.subscribe(sync);
  // 칠하면 절벽 양식 칸(높이가 생겨야 켜진다)과 지형지물 탭(맵·칩셋)이 달라진다.
  const offStore = store.subscribe(() => { if (!host.hidden) sync(editorState.get()); });
  const onHover = (event: Event): void => {
    hover = (event as CustomEvent<ReliefDoodadHoverDetail>).detail ?? null;
    if (!host.hidden) sync(editorState.get());
  };
  const onKey = (event: KeyboardEvent): void => {
    const state = editorState.get();
    const activeReliefTool = state.tool === "relief" && state.layer !== "event";
    if (!activeReliefTool || event.defaultPrevented || hasOpenModalLayer() || shouldIgnoreEditorShortcut(event)) return;
    if (event.key === "Enter" && isTerrainDesignTool(state.terrainBrush) && state.terrainPoints) {
      event.preventDefault(); event.stopPropagation(); commitTerrainDesign(); return;
    }
    if (!event.ctrlKey && !event.metaKey && !event.altKey && !event.shiftKey) {
      if (state.terrainBrush === "crayon" && !state.reliefDoodad) {
        const map = state.currentMapId ? store.getCurrent().maps[state.currentMapId] : undefined;
        const tileset = map ? store.getCurrent().tilesets[map.tilesetId] : undefined;
        const ctx = state.terrainContextOverride ?? detectTerrainContext(map, tileset);
        const crayon = crayonsForContext(ctx, tileset).find((entry) => event.code === `Digit${entry.hotkey}`);
        if (crayon) {
          event.preventDefault();
          editorState.set({
            terrainBrush: "crayon",
            terrainCrayonId: crayon.id,
            reliefDoodad: null,
            reliefDoodadOpen: false,
            terrainDesignOpen: false,
            terrainPoints: null,
            terrainLandRect: null,
          });
          return;
        }
      }
      const land = TERRAIN_LANDS.find((entry) => event.code === `Digit${entry.key}`);
      if (land) { event.preventDefault(); pickLand(land.land); return; }
      if (event.code === "BracketLeft" || event.code === "BracketRight") {
        const current = state.terrainLandSize === "rect" ? state.terrainWidth : state.terrainLandSize;
        const at = Math.max(0, TERRAIN_BRUSH_SIZES.indexOf(current as typeof TERRAIN_BRUSH_SIZES[number]));
        const next = TERRAIN_BRUSH_SIZES[Math.max(0, Math.min(TERRAIN_BRUSH_SIZES.length - 1, at + (event.code === "BracketLeft" ? -1 : 1)))]!;
        event.preventDefault(); editorState.set(brushSizePatch(next)); return;
      }
    }
    if (event.code === "KeyD" && !event.ctrlKey && !event.metaKey && !event.altKey) {
      event.preventDefault();
      const open = !state.reliefDoodadOpen;
      editorState.set({ reliefDoodadOpen: open, ...(open ? { terrainDesignOpen: false, terrainHouseDrag: null, terrainVisionPreview: false } : { reliefDoodad: null, reliefBridgeStart:null }) });
      return;
    }
    if (event.key !== "Escape") return;
    if (state.terrainPreset) editorState.set({ terrainPreset: null });
    else if (state.terrainHouseDrag) editorState.set({ terrainHouseDrag: null });
    else if (document.querySelector('[data-testid="delayed-tooltip"]')) hideDelayedTooltip();
    else if (state.reliefBridgeStart) editorState.set({ reliefBridgeStart: null });
    else if (state.terrainMoveGroup || state.terrainSelectedGroup) editorState.set({terrainMoveGroup:false,terrainSelectedGroup:null});
    else if (state.reliefDoodad) editorState.set({ reliefDoodad: null, reliefBridgeStart:null });
    else if (state.reliefDoodadOpen) editorState.set({ reliefDoodadOpen: false });
    else return;
    event.preventDefault();
    event.stopPropagation();
  };
  window.addEventListener(RELIEF_DOODAD_HOVER_EVENT, onHover);
  document.addEventListener("keydown", onKey, true);
  return () => {
    hideReliefExample();
    closeHelp?.();
    offDesign();
    offState();
    offStore();
    window.removeEventListener(RELIEF_DOODAD_HOVER_EVENT, onHover);
    document.removeEventListener("keydown", onKey, true);
    if (activeReliefSide?.panel === sidePanel) {
      sidePanel.remove();
      activeReliefSide = null;
    }
    host.remove();
  };
}
