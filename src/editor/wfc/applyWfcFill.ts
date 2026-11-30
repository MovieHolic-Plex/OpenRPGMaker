import { resizeMap } from "@/editor/actions";
import { editorState, type EditorZoom } from "@/editor/editorState";
import { canEditMap, mapEditLockNotice } from "@/editor/mapEditLocks";
import { recordMapEditIfChanged } from "@/editor/mapEditHistory";
import { paintTilesBulk } from "@/editor/tileActions";
import { solveWfcOffThread } from "@/editor/wfc/client";
import { forestTilesReady, paintForestRegion, prepareForestTiles } from "@/editor/wfc/forestPaint";
import { beodeulGroundModel } from "@/editor/wfc/model";
import { buildSolveRequest } from "@/editor/wfc/problem";
import type { WfcThemeId } from "@/editor/wfc/types";
import { shapeAllAutotileGroupsAround } from "@/project/defaults/autotileEngine";
import { blankFillTileFor } from "@/project/defaults/defaultMaps";
import { setLayerTileAt } from "@/project/mapLayers";
import type { ProjectChangeCell } from "@/project/store";
import { store } from "@/project/store";
import { toast } from "@/util/toast";

export type WfcFillRecord = {
  readonly mapId: string;
  readonly x: number;
  readonly y: number;
  readonly width: number;
  readonly height: number;
  readonly theme: WfcThemeId;
  readonly seed: number;
  readonly ms: number;
  readonly restarts: number;
  readonly backtracks: number;
  readonly chunks: number;
  readonly cells: number;
  readonly props: number;
  readonly pond: boolean;
  readonly density: "sparse" | "normal" | "dense";
};

const log: WfcFillRecord[] = [];
let last: WfcFillRecord | null = null;

export function wfcFillLog(): readonly WfcFillRecord[] {
  return log;
}

export function wfcLastFill(): WfcFillRecord | null {
  return last;
}

export async function runWfcFill(theme: WfcThemeId, seed?: number, options: { readonly pond?: boolean; readonly density?: "sparse" | "normal" | "dense" } = {}): Promise<void> {
  const state = editorState.get();
  if (state.wfcBusy) return;
  const selection = state.selection;
  if (!selection || selection.width < 1 || selection.height < 1) return;
  if (!canEditMap(selection.mapId)) {
    toast(mapEditLockNotice(selection.mapId), "error");
    return;
  }
  const map = store.getCurrent().maps[selection.mapId];
  const tileset = map ? store.getCurrent().tilesets[map.tilesetId] : undefined;
  if (!map || !tileset) return;
  const model = beodeulGroundModel();
  const usedSeed = (seed ?? Math.floor(Math.random() * 0x7fffffff)) >>> 0;
  const density = options.density ?? (theme === "forest" ? "dense" : "normal");
  if (theme === "forest") {
    await paintForestFill(selection, map, usedSeed, density, options.pond === true);
    return;
  }
  const request = buildSolveRequest({
    model,
    mapWidth: map.width,
    mapHeight: map.height,
    tiles: map.lowerTiles,
    region: { x: selection.x, y: selection.y, width: selection.width, height: selection.height },
    theme,
    seed: usedSeed,
    pond: options.pond,
    density,
  });
  if (!request) {
    toast("채우지 못했다", "error");
    return;
  }
  editorState.set({ wfcBusy: true });
  const started = performance.now();
  const solved = await solveWfcOffThread(request);
  const ms = performance.now() - started;
  if (!solved.ok) {
    editorState.set({ wfcBusy: false });
    toast("채우지 못했다", "error");
    return;
  }
  const region = { x: selection.x, y: selection.y, width: selection.width, height: selection.height };
  const changed = recordMapEditIfChanged(selection.mapId, () => {
    store.updateMap(selection.mapId, (draft) => {
      for (let y = 0; y < region.height; y += 1) {
        for (let x = 0; x < region.width; x += 1) {
          const symbol = solved.grid[y * region.width + x] ?? 0;
          draft.lowerTiles[(region.y + y) * draft.width + (region.x + x)] = model.tiles[symbol] ?? model.tiles[0] ?? 0;
        }
      }
      const groups = tileset.autotileGroups ?? [];
      shapeAllAutotileGroupsAround(draft, groups, haloPoints(region, draft.width, draft.height));
      const upper = draft.upperTiles ?? new Array<number>(draft.width * draft.height).fill(-1);
      draft.upperTiles = upper;
      for (let y = 0; y < region.height; y += 1) {
        for (let x = 0; x < region.width; x += 1) upper[(region.y + y) * draft.width + (region.x + x)] = -1;
      }
      for (const cell of solved.upper ?? []) {
        const x = region.x + cell.x;
        const y = region.y + cell.y;
        if (x < 0 || y < 0 || x >= draft.width || y >= draft.height) continue;
        upper[y * draft.width + x] = cell.tile;
      }
    }, { label: "자동 채우기", cells: [...haloCells(region, map.width, map.height), ...upperCells(region)] });
  }, { label: "자동 채우기" });
  const record: WfcFillRecord = {
    mapId: selection.mapId,
    x: region.x,
    y: region.y,
    width: region.width,
    height: region.height,
    theme,
    seed: usedSeed,
    ms: Math.round(ms),
    restarts: solved.restarts,
    backtracks: solved.backtracks,
    chunks: solved.chunks,
    cells: region.width * region.height,
    props: solved.upper?.length ?? 0,
    pond: options.pond === true,
    density,
  };
  if (changed) {
    last = record;
    log.push(record);
  }
  publishLog();
  editorState.set({ wfcBusy: false, wfcSerial: editorState.get().wfcSerial + 1 });
}

async function paintForestFill(
  selection: { mapId: string; x: number; y: number; width: number; height: number },
  map: { width: number; height: number },
  seed: number,
  density: "sparse" | "normal" | "dense",
  pond: boolean,
): Promise<void> {
  editorState.set({ wfcBusy: true });
  const started = performance.now();
  let props = 0;
  let canopy = 0;
  const region = { x: selection.x, y: selection.y, width: selection.width, height: selection.height };
  const tilesetId = store.getCurrent().maps[selection.mapId]?.tilesetId;
  const current = tilesetId ? store.getCurrent().tilesets[tilesetId] : undefined;
  if (tilesetId && current && !forestTilesReady(current)) {
    store.update((draft) => {
      const tileset = draft.tilesets[tilesetId];
      if (tileset) prepareForestTiles(draft, tileset);
    });
  }
  const changed = recordMapEditIfChanged(selection.mapId, () => {
    store.updateMap(selection.mapId, (draft) => {
      const project = store.getCurrent();
      const tileset = project.tilesets[draft.tilesetId];
      if (!tileset) return;
      const painted = paintForestRegion(project, draft, tileset, { ...region, seed, density, pond });
      props = painted.props;
      canopy = painted.canopy;
    }, { label: "자동 채우기", cells: [...haloCells(region, map.width, map.height), ...upperCells(region)] });
  }, { label: "자동 채우기" });
  const record: WfcFillRecord = {
    mapId: selection.mapId,
    x: region.x,
    y: region.y,
    width: region.width,
    height: region.height,
    theme: "forest",
    seed,
    ms: Math.round(performance.now() - started),
    restarts: 0,
    backtracks: 0,
    chunks: 1,
    cells: region.width * region.height,
    props,
    pond,
    density,
  };
  if (changed) {
    last = record;
    log.push(record);
  }
  void canopy;
  publishLog();
  editorState.set({ wfcBusy: false, wfcSerial: editorState.get().wfcSerial + 1 });
}

/** Repaint the last forest at the same seed with another density, so only the thickness changes. */
export async function redensifyWfcFill(density: "sparse" | "normal" | "dense"): Promise<boolean> {
  if (!last || last.theme !== "forest" || last.density === density) return false;
  const selection = editorState.get().selection;
  if (!selection || selection.mapId !== last.mapId || selection.x !== last.x || selection.y !== last.y || selection.width !== last.width || selection.height !== last.height) return false;
  await runWfcFill("forest", last.seed, { pond: last.pond, density });
  return true;
}

export async function rerollWfcFill(): Promise<void> {
  if (!last) return;
  const selection = editorState.get().selection;
  if (!selection || selection.mapId !== last.mapId || selection.x !== last.x || selection.y !== last.y || selection.width !== last.width || selection.height !== last.height) return;
  await runWfcFill(last.theme, (last.seed + 1) >>> 0, { pond: last.pond, density: last.density });
}

function haloPoints(region: { x: number; y: number; width: number; height: number }, mapWidth: number, mapHeight: number): { x: number; y: number }[] {
  const points: { x: number; y: number }[] = [];
  for (let y = region.y - 1; y <= region.y + region.height; y += 1) {
    for (let x = region.x - 1; x <= region.x + region.width; x += 1) {
      if (x < 0 || y < 0 || x >= mapWidth || y >= mapHeight) continue;
      points.push({ x, y });
    }
  }
  return points;
}

function haloCells(region: { x: number; y: number; width: number; height: number }, mapWidth: number, mapHeight: number): ProjectChangeCell[] {
  return haloPoints(region, mapWidth, mapHeight).map((point) => ({ ...point, layer: "lower" as const }));
}

function upperCells(region: { x: number; y: number; width: number; height: number }): ProjectChangeCell[] {
  const cells: ProjectChangeCell[] = [];
  for (let y = region.y; y < region.y + region.height; y += 1) {
    for (let x = region.x; x < region.x + region.width; x += 1) cells.push({ x, y, layer: "upper" });
  }
  return cells;
}

function publishLog(): void {
  if (typeof window === "undefined") return;
  (window as unknown as { __oprnWfcLog?: readonly WfcFillRecord[] }).__oprnWfcLog = log;
}

type WfcDevWindow = Window & {
  __oprnWfcLog?: readonly WfcFillRecord[];
  __oprnWfc?: {
    paintLower: (x: number, y: number, width: number, height: number, tile: number) => void;
    readLower: (x: number, y: number) => number | null;
    selection: () => { x: number; y: number; width: number; height: number } | null;
    fill: (theme: "forest" | "village" | "field", seed: number, density?: "sparse" | "normal" | "dense") => Promise<void>;
    clearSelection: () => void;
    select: (rect: { x: number; y: number; width: number; height: number }) => void;
    useTileset: (id: string) => boolean;
    resize: (width: number, height: number) => void;
    zoom: (zoom: EditorZoom) => void;
  };
};

/** Dev-only so a screenshot pass can paint a border with the real brush path. Not shown in the UI. */
function installWfcDevHook(): void {
  if (!import.meta.env.DEV || typeof window === "undefined") return;
  const target = window as WfcDevWindow;
  target.__oprnWfc = {
    paintLower: (x, y, width, height, tile) => {
      const mapId = editorState.get().currentMapId;
      if (!mapId) return;
      const cells: { layer: "lower"; x: number; y: number; tile: number }[] = [];
      for (let yy = y; yy < y + height; yy += 1) {
        for (let xx = x; xx < x + width; xx += 1) cells.push({ layer: "lower" as const, x: xx, y: yy, tile });
      }
      recordMapEditIfChanged(mapId, () => {
        paintTilesBulk(mapId, cells, { autoConnect: true, clusterExpand: false });
      }, { label: "칠하기" });
    },
    readLower: (x, y) => {
      const mapId = editorState.get().currentMapId;
      const map = mapId ? store.getCurrent().maps[mapId] : undefined;
      if (!map || x < 0 || y < 0 || x >= map.width || y >= map.height) return null;
      return map.lowerTiles[y * map.width + x] ?? null;
    },
    selection: () => {
      const selection = editorState.get().selection;
      if (!selection) return null;
      return { x: selection.x, y: selection.y, width: selection.width, height: selection.height };
    },
    fill: (theme, seed, density) => runWfcFill(theme, seed >>> 0, theme === "forest" ? { density: density ?? "dense" } : {}),
    clearSelection: () => {
      editorState.set({ selection: null });
    },
    select: (rect) => {
      const mapId = editorState.get().currentMapId;
      if (!mapId) return;
      editorState.set({ selection: { mapId, ...rect } });
    },
    useTileset: (id) => {
      const mapId = editorState.get().currentMapId;
      if (!mapId) return false;
      const project = store.getCurrent();
      const tileset = project.tilesets[id];
      const map = project.maps[mapId];
      if (!tileset || !map) return false;
      const grass = blankFillTileFor(id, 0, tileset);
      store.update((draft) => {
        const next = draft.maps[mapId];
        if (!next) return;
        next.tilesetId = id;
        for (let index = 0; index < next.lowerTiles.length; index += 1) {
          next.lowerTiles[index] = grass;
          if (next.upperTiles) next.upperTiles[index] = -1;
          setLayerTileAt(next, 2, index, -1);
          setLayerTileAt(next, 3, index, -1);
          setLayerTileAt(next, 4, index, -1);
        }
      });
      editorState.set({ selection: null });
      return true;
    },
    resize: (width: number, height: number) => {
      const mapId = editorState.get().currentMapId;
      if (mapId) resizeMap(mapId, width, height);
    },
    zoom: (zoom: EditorZoom) => {
      editorState.set({ zoom });
    },
  };
}

installWfcDevHook();
