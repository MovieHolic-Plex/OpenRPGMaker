// 드래그 선택 영역의 작업 범위(확장 여부)와 내부/주변 구조물·실내 연결 스냅샷.
// 순수 함수(DOM·store·네트워크 무의존). 패널(aiChatPanel)·범위 노트(intentDeclaration)·테스트가 같은 판정을 쓴다.
import { layerTileAt } from "@/project/mapLayers";
import { TILE } from "@/project/defaults/constants";
import type { GameEvent, GameMap, MapLayoutRegion, Project, TilesetDef } from "@/project/types";
import { formatEraGuidanceLine } from "@/project/mapSettingIntent";
import { HOUSE_WALL_LADDER, houseFootprintCells, roofDeckLadderAttachment } from "@/editor/tools/houseProtection";

export interface RegionBox {
  readonly x: number;
  readonly y: number;
  readonly width: number;
  readonly height: number;
}

export interface SelectedHouseInfo {
  readonly source: "layout" | "placement";
  readonly id: string;
  readonly label: string;
  readonly rect: { readonly x: number; readonly y: number; readonly w: number; readonly h: number };
  /** 북쪽 용마루·지붕 데크 사다리까지 포함한 실제 보호 셀 경계. */
  readonly footprint: RegionBox;
  readonly doorAt?: { readonly x: number; readonly y: number };
  readonly overlapCells: number;
  readonly overlapRatio: number;
}

export interface ReturnTransferInfo {
  readonly eventId: string;
  readonly eventName: string;
  readonly x: number;
  readonly y: number;
  readonly toX: number;
  readonly toY: number;
}

export interface SelectedTransferLink {
  readonly eventId: string;
  readonly eventName: string;
  readonly x: number;
  readonly y: number;
  readonly targetMapId: string;
  readonly targetMapName: string;
  readonly toX: number;
  readonly toY: number;
  readonly returnEvents: readonly ReturnTransferInfo[];
}

export interface SelectedEventBrief {
  readonly id: string;
  readonly name: string;
  readonly x: number;
  readonly y: number;
}

export interface RegionTileBreakdown {
  readonly buildingCount: number;
  readonly buildingPct: number;
  readonly forestPct: number;
  readonly roadPct: number;
  readonly waterPct: number;
  readonly groundPct: number;
  readonly north: string;
  readonly south: string;
  readonly east: string;
  readonly west: string;
}

export interface EffectiveRegionScope {
  readonly mapId: string;
  /** 사용자가 실제로 드래그한 원래 영역. */
  readonly selected: RegionBox;
  /** 실제 쓰기 잠금·가드(lockRegion / regionWriteGuard)에 쓰는 작업 범위. */
  readonly effective: RegionBox;
  readonly expanded: boolean;
  readonly expandReason: string | null;
  readonly overlappingHouses: readonly SelectedHouseInfo[];
  readonly doorTransfers: readonly SelectedTransferLink[];
  readonly insideEvents: readonly SelectedEventBrief[];
  readonly tileBreakdown: RegionTileBreakdown | null;
  readonly eraGuidanceLine: string | null;
}

/** 선택 영역 둘레에 자동으로 부여하는 순수 기하 작업 여유(이웃 집과 겹치지 않는 선에서 최대 +4칸). */
const DEFAULT_GEOMETRIC_WORK_PAD = 4;

const META_BUILDING_TOKENS = ["지붕", "벽", "외벽", "집", "건물", "창문", "문", "기둥", "울타리", "담장", "roof", "wall", "house", "building", "window", "door", "fence"] as const;
const META_WATER_TOKENS = ["물", "바다", "호수", "강", "연못", "수면", "하천", "폭포", "water", "sea", "river", "lake", "pond", "ocean", "shore"] as const;
const META_ROAD_TOKENS = ["길", "포석", "광장", "도로", "보도", "바닥돌", "오솔길", "road", "path", "cobble", "plaza", "street", "pave", "sidewalk"] as const;
const META_FOREST_TOKENS = ["나무", "숲", "전나무", "소나무", "활엽", "수관", "덤불", "풀숲", "tree", "forest", "wood", "pine", "bush", "canopy", "trunk"] as const;
const META_DOOR_TOKENS = ["문", "출입", "입구", "door", "entrance", "gate"] as const;
const META_WINDOW_TOKENS = ["창문", "window"] as const;

function hasAnyToken(text: string, tokens: readonly string[]): boolean {
  const lower = text.toLowerCase();
  return tokens.some((tok) => lower.includes(tok));
}

function clampBox(box: RegionBox, map: Pick<GameMap, "width" | "height">): RegionBox {
  const x0 = Math.max(0, Math.min(map.width - 1, Math.floor(box.x)));
  const y0 = Math.max(0, Math.min(map.height - 1, Math.floor(box.y)));
  const x1 = Math.max(x0 + 1, Math.min(map.width, Math.ceil(box.x + box.width)));
  const y1 = Math.max(y0 + 1, Math.min(map.height, Math.ceil(box.y + box.height)));
  return { x: x0, y: y0, width: x1 - x0, height: y1 - y0 };
}

function unionBox(a: RegionBox, b: RegionBox): RegionBox {
  const x0 = Math.min(a.x, b.x);
  const y0 = Math.min(a.y, b.y);
  const x1 = Math.max(a.x + a.width, b.x + b.width);
  const y1 = Math.max(a.y + a.height, b.y + b.height);
  return { x: x0, y: y0, width: x1 - x0, height: y1 - y0 };
}

function padBox(box: RegionBox, left: number, top: number, right: number, bottom: number): RegionBox {
  return {
    x: box.x - left,
    y: box.y - top,
    width: box.width + left + right,
    height: box.height + top + bottom,
  };
}

function inBox(x: number, y: number, box: RegionBox): boolean {
  return x >= box.x && y >= box.y && x < box.x + box.width && y < box.y + box.height;
}

function isRoofDeck(region: MapLayoutRegion): boolean {
  return region.shape === "rooftop-deck"
    || region.tags?.includes("roof-deck") === true
    || region.tags?.includes("shape:rooftop-deck") === true;
}

function collectHouseCells(map: GameMap, region: MapLayoutRegion): { x: number; y: number }[] {
  const cells = houseFootprintCells(region, map);
  if (region.doorAt && isRoofDeck(region)) {
    const ladder = roofDeckLadderAttachment(region, region.doorAt);
    if (
      ladder.x >= 0 && ladder.y >= 0 && ladder.x < map.width && ladder.y < map.height
      && map.upperTiles[ladder.y * map.width + ladder.x] === HOUSE_WALL_LADDER
    ) {
      cells.push(ladder);
    }
  }
  return cells;
}

function boundsOfCells(cells: readonly { x: number; y: number }[], fallback: { x: number; y: number; w: number; h: number }): RegionBox {
  if (cells.length === 0) return { x: fallback.x, y: fallback.y, width: Math.max(1, fallback.w), height: Math.max(1, fallback.h) };
  let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
  for (const c of cells) {
    if (c.x < minX) minX = c.x;
    if (c.y < minY) minY = c.y;
    if (c.x > maxX) maxX = c.x;
    if (c.y > maxY) maxY = c.y;
  }
  return { x: minX, y: minY, width: maxX - minX + 1, height: maxY - minY + 1 };
}

function inferPlacementDoorAt(
  map: GameMap,
  tileset: TilesetDef | undefined,
  placement: { readonly x: number; readonly y: number; readonly w: number; readonly h: number; readonly kitId?: string },
): { readonly x: number; readonly y: number } | undefined {
  // 1) 킷 의미 좌표(structureKits[].parts[kind="entrance"]) 우선
  if (tileset?.structureKits && placement.kitId) {
    const kit = tileset.structureKits.find((k) => k.id === placement.kitId);
    const entrance = kit?.parts?.find((p) => p.kind === "entrance");
    if (entrance) {
      const dx = placement.x + entrance.dx + Math.floor(Math.max(1, entrance.w ?? 1) / 2);
      const dy = placement.y + entrance.dy + Math.max(1, entrance.h ?? 1) - 1;
      if (dx >= 0 && dy >= 0 && dx < map.width && dy < map.height) return { x: dx, y: dy };
    }
  }
  // 2) 타일 메타(문/door/entrance)로 건물 하단 2줄 스캔
  if (tileset?.tileMeta) {
    const yStart = Math.max(0, placement.y + placement.h - 2);
    const yEnd = Math.min(map.height - 1, placement.y + placement.h - 1);
    for (let y = yEnd; y >= yStart; y -= 1) {
      for (let x = Math.max(0, placement.x); x < Math.min(map.width, placement.x + placement.w); x += 1) {
        const idx = y * map.width + x;
        for (const layer of [3, 4, 1, 2] as const) {
          const tile = layerTileAt(map, layer, idx);
          if (tile <= 0) continue;
          const meta = tileset.tileMeta[tile];
          const text = `${meta?.label ?? ""} ${(meta?.tags ?? []).join(" ")}`;
          if (hasAnyToken(text, META_DOOR_TOKENS) && !hasAnyToken(text, META_WINDOW_TOKENS)) {
            return { x, y };
          }
        }
      }
    }
  }
  // 3) 기본 하단 중앙(문앞은 y+1)
  if (placement.w >= 3 && placement.h >= 4) {
    const dx = Math.min(map.width - 1, Math.max(0, placement.x + Math.floor(placement.w / 2)));
    const dy = Math.min(map.height - 1, Math.max(0, placement.y + placement.h - 1));
    return { x: dx, y: dy };
  }
  return undefined;
}

function partitionHousesBySelection(
  map: GameMap,
  tileset: TilesetDef | undefined,
  selected: RegionBox,
): { overlapping: SelectedHouseInfo[]; neighborFootprints: RegionBox[] } {
  const overlapping: SelectedHouseInfo[] = [];
  const neighborFootprints: RegionBox[] = [];
  for (const region of map.layoutPlan?.regions ?? []) {
    if (region.role !== "house") continue;
    const cells = collectHouseCells(map, region);
    if (cells.length === 0) continue;
    const footprint = boundsOfCells(cells, region);
    let overlapCells = 0;
    for (const c of cells) if (inBox(c.x, c.y, selected)) overlapCells += 1;
    const overlapRatio = overlapCells / cells.length;
    // 우연히 모서리 1칸만 스친 이웃 집은 선택 대상으로 오인하지 않는다.
    if (overlapCells === 0 || (overlapCells < 2 && overlapRatio < 0.15)) {
      neighborFootprints.push(footprint);
      continue;
    }
    const doorAt = region.doorAt
      ? { x: region.doorAt.x, y: region.doorAt.y }
      : inferPlacementDoorAt(map, tileset, region);
    overlapping.push({
      source: "layout",
      id: region.id,
      label: region.label || region.id,
      rect: { x: region.x, y: region.y, w: region.w, h: region.h },
      footprint,
      ...(doorAt ? { doorAt } : {}),
      overlapCells,
      overlapRatio,
    });
  }
  for (const placement of map.structurePlacements ?? []) {
    const cells: { x: number; y: number }[] = [];
    for (let y = Math.max(0, placement.y); y < Math.min(map.height, placement.y + placement.h); y += 1) {
      for (let x = Math.max(0, placement.x); x < Math.min(map.width, placement.x + placement.w); x += 1) {
        cells.push({ x, y });
      }
    }
    if (cells.length === 0) continue;
    const footprint = boundsOfCells(cells, placement);
    let overlapCells = 0;
    for (const c of cells) if (inBox(c.x, c.y, selected)) overlapCells += 1;
    const overlapRatio = overlapCells / cells.length;
    if (overlapCells === 0 || (overlapCells < 2 && overlapRatio < 0.15)) {
      neighborFootprints.push(footprint);
      continue;
    }
    const doorAt = inferPlacementDoorAt(map, tileset, placement);
    overlapping.push({
      source: "placement",
      id: placement.id,
      label: placement.kitId || placement.id,
      rect: { x: placement.x, y: placement.y, w: placement.w, h: placement.h },
      footprint,
      ...(doorAt ? { doorAt } : {}),
      overlapCells,
      overlapRatio,
    });
  }
  return { overlapping, neighborFootprints };
}

/**
 * core(원본 선택 + 겹친 집 용마루·문앞)를 사방 pad 칸까지 확장하되,
 * 선택하지 않은 이웃 집(neighborFootprints) 안으로는 확장 여유가 침범하지 않도록 순수 기하로 각 변을 자른다.
 */
function expandAvoidingNeighbors(
  core: RegionBox,
  neighborFootprints: readonly RegionBox[],
  map: Pick<GameMap, "width" | "height">,
  pad: number,
): RegionBox {
  const cx0 = core.x;
  const cy0 = core.y;
  const cx1 = core.x + core.width;
  const cy1 = core.y + core.height;
  let x0 = Math.max(0, cx0 - pad);
  let y0 = Math.max(0, cy0 - pad);
  let x1 = Math.min(map.width, cx1 + pad);
  let y1 = Math.min(map.height, cy1 + pad);

  // 1) core 와 이미 모서리가 겹친 이웃 집은 그 이웃 쪽으로 절대 더 확장하지 않는다.
  //    core 와 같은 행/열 띠에 놓인 상하좌우 이웃 집은 해당 방향 여유만 이웃 경계까지 줄인다.
  for (const nb of neighborFootprints) {
    const nx0 = nb.x;
    const ny0 = nb.y;
    const nx1 = nb.x + nb.width;
    const ny1 = nb.y + nb.height;
    const coreIntersects = nx0 < cx1 && nx1 > cx0 && ny0 < cy1 && ny1 > cy0;
    if (coreIntersects) {
      if (nx1 > cx1) x1 = cx1;
      if (nx0 < cx0) x0 = cx0;
      if (ny1 > cy1) y1 = cy1;
      if (ny0 < cy0) y0 = cy0;
      continue;
    }
    if (ny0 < cy1 && ny1 > cy0) {
      if (nx0 >= cx1 && nx0 < x1) x1 = Math.max(cx1, nx0);
      if (nx1 <= cx0 && nx1 > x0) x0 = Math.min(cx0, nx1);
    }
    if (nx0 < cx1 && nx1 > cx0) {
      if (ny0 >= cy1 && ny0 < y1) y1 = Math.max(cy1, ny0);
      if (ny1 <= cy0 && ny1 > y0) y0 = Math.min(cy0, ny1);
    }
  }
  // 2) 대각선 모서리에서 여전히 겹치는 이웃 집은 손실 폭이 작은 축의 여유를 잘라 분리한다.
  for (const nb of neighborFootprints) {
    const nx0 = nb.x;
    const ny0 = nb.y;
    const nx1 = nb.x + nb.width;
    const ny1 = nb.y + nb.height;
    if (x1 <= nx0 || x0 >= nx1 || y1 <= ny0 || y0 >= ny1) continue;
    const cutRight = nx0 >= cx1 ? x1 - Math.max(cx1, nx0) : Number.POSITIVE_INFINITY;
    const cutLeft = nx1 <= cx0 ? Math.min(cx0, nx1) - x0 : Number.POSITIVE_INFINITY;
    const cutBottom = ny0 >= cy1 ? y1 - Math.max(cy1, ny0) : Number.POSITIVE_INFINITY;
    const cutTop = ny1 <= cy0 ? Math.min(cy0, ny1) - y0 : Number.POSITIVE_INFINITY;
    const minCut = Math.min(cutRight, cutLeft, cutBottom, cutTop);
    if (!Number.isFinite(minCut)) continue;
    if (minCut === cutRight) x1 = Math.max(cx1, nx0);
    else if (minCut === cutLeft) x0 = Math.min(cx0, nx1);
    else if (minCut === cutBottom) y1 = Math.max(cy1, ny0);
    else y0 = Math.min(cy0, ny1);
  }
  return clampBox({ x: x0, y: y0, width: Math.max(1, x1 - x0), height: Math.max(1, y1 - y0) }, map);
}

function collectTransferCommands(commands: readonly unknown[] | undefined, out: { mapId: string; x: number; y: number }[]): void {
  if (!commands) return;
  for (const raw of commands) {
    if (!raw || typeof raw !== "object") continue;
    const cmd = raw as Record<string, unknown>;
    if (cmd.kind === "transfer" && typeof cmd.mapId === "string") {
      out.push({ mapId: cmd.mapId, x: Number(cmd.x ?? 0), y: Number(cmd.y ?? 0) });
    }
    if (Array.isArray(cmd.thenCommands)) collectTransferCommands(cmd.thenCommands, out);
    if (Array.isArray(cmd.elseCommands)) collectTransferCommands(cmd.elseCommands, out);
    if (Array.isArray(cmd.options)) {
      for (const option of cmd.options) {
        if (option && typeof option === "object" && Array.isArray((option as Record<string, unknown>).branch)) {
          collectTransferCommands((option as Record<string, unknown>).branch as readonly unknown[], out);
        }
      }
    }
    if (Array.isArray(cmd.branches)) {
      for (const branch of cmd.branches) {
        if (branch && typeof branch === "object" && Array.isArray((branch as Record<string, unknown>).commands)) {
          collectTransferCommands((branch as Record<string, unknown>).commands as readonly unknown[], out);
        }
      }
    }
  }
}

function eventTransfers(event: GameEvent): { mapId: string; x: number; y: number }[] {
  const out: { mapId: string; x: number; y: number }[] = [];
  if (event.pages?.length) {
    for (const page of event.pages) collectTransferCommands(page.commands, out);
  }
  collectTransferCommands(event.commands, out);
  return out;
}

function findDoorTransfers(
  project: Project,
  map: GameMap,
  searchBoxes: readonly RegionBox[],
): SelectedTransferLink[] {
  const out: SelectedTransferLink[] = [];
  const seen = new Set<string>();
  for (const ev of map.events ?? []) {
    if (!searchBoxes.some((box) => inBox(ev.x, ev.y, box))) continue;
    for (const tr of eventTransfers(ev)) {
      if (tr.mapId === map.id) continue;
      const key = `${ev.id}->${tr.mapId}`;
      if (seen.has(key)) continue;
      seen.add(key);
      const targetMap = project.maps[tr.mapId];
      const returnEvents: ReturnTransferInfo[] = [];
      if (targetMap) {
        for (const retEv of targetMap.events ?? []) {
          for (const back of eventTransfers(retEv)) {
            if (back.mapId === map.id) {
              returnEvents.push({
                eventId: retEv.id,
                eventName: retEv.name || retEv.id,
                x: retEv.x,
                y: retEv.y,
                toX: back.x,
                toY: back.y,
              });
              break;
            }
          }
        }
      }
      out.push({
        eventId: ev.id,
        eventName: ev.name || ev.id,
        x: ev.x,
        y: ev.y,
        targetMapId: tr.mapId,
        targetMapName: targetMap?.name || tr.mapId,
        toX: tr.x,
        toY: tr.y,
        returnEvents,
      });
    }
  }
  return out;
}

type CellKind = "building" | "forest" | "road" | "water" | "ground";

function classifyMapCell(map: GameMap, ts: TilesetDef | undefined, x: number, y: number): CellKind {
  const idx = y * map.width + x;
  if ((map.terrainDesign?.waterDepth?.[idx] ?? 0) > 0) return "water";
  const inspect = (tileId: number): CellKind | null => {
    if (tileId < 0 || tileId === TILE.EMPTY) return null;
    const meta = ts?.tileMeta?.[tileId];
    if (!meta) return null;
    const hay = `${meta.label ?? ""} ${meta.role ?? ""} ${(meta.tags ?? []).join(" ")}`;
    if (hasAnyToken(hay, META_BUILDING_TOKENS)) return "building";
    if (hasAnyToken(hay, META_WATER_TOKENS)) return "water";
    if (hasAnyToken(hay, META_FOREST_TOKENS)) return "forest";
    if (hasAnyToken(hay, META_ROAD_TOKENS)) return "road";
    return null;
  };
  for (const layer of [4, 3, 2, 1] as const) {
    const hit = inspect(layerTileAt(map, layer, idx));
    if (hit) return hit;
  }
  const upper = layerTileAt(map, 3, idx);
  if (upper >= 0) return "building";
  return "ground";
}

const KIND_KO: Record<CellKind, string> = {
  building: "건물·기물",
  forest: "숲·나무",
  road: "길·포석",
  water: "물",
  ground: "빈 땅",
};

function dominantEdgeKind(map: GameMap, ts: TilesetDef | undefined, x0: number, y0: number, x1: number, y1: number): string {
  const counts: Record<CellKind, number> = { building: 0, forest: 0, road: 0, water: 0, ground: 0 };
  let total = 0;
  for (let y = Math.max(0, y0); y < Math.min(map.height, y1); y += 1) {
    for (let x = Math.max(0, x0); x < Math.min(map.width, x1); x += 1) {
      counts[classifyMapCell(map, ts, x, y)] += 1;
      total += 1;
    }
  }
  if (total === 0) return "맵 끝";
  const sorted = (Object.entries(counts) as [CellKind, number][]).sort((a, b) => b[1] - a[1]);
  const top = sorted[0]!;
  return KIND_KO[top[0]];
}

function summarizeTiles(map: GameMap, ts: TilesetDef | undefined, box: RegionBox): RegionTileBreakdown {
  const counts: Record<CellKind, number> = { building: 0, forest: 0, road: 0, water: 0, ground: 0 };
  let total = 0;
  for (let y = box.y; y < box.y + box.height; y += 1) {
    for (let x = box.x; x < box.x + box.width; x += 1) {
      counts[classifyMapCell(map, ts, x, y)] += 1;
      total += 1;
    }
  }
  const pct = (n: number) => (total > 0 ? Math.round((n / total) * 100) : 0);
  const strip = 2;
  return {
    buildingCount: counts.building,
    buildingPct: pct(counts.building),
    forestPct: pct(counts.forest),
    roadPct: pct(counts.road),
    waterPct: pct(counts.water),
    groundPct: pct(counts.ground),
    north: dominantEdgeKind(map, ts, box.x, box.y - strip, box.x + box.width, box.y),
    south: dominantEdgeKind(map, ts, box.x, box.y + box.height, box.x + box.width, box.y + box.height + strip),
    east: dominantEdgeKind(map, ts, box.x + box.width, box.y, box.x + box.width + strip, box.y + box.height),
    west: dominantEdgeKind(map, ts, box.x - strip, box.y, box.x, box.y + box.height),
  };
}

/**
 * 사용자의 드래그 선택에서 실제 쓰기 허용 범위(effective)와 영역 안·주변 팩트를 순수 기하·메타데이터로만 계산한다.
 * 자연어 정규식으로 요청 의도를 추측하지 않는다:
 * - 선택한 집의 용마루·문 앞 1칸을 포용해 부분 잘림·롤백을 막는다.
 * - 주변 꾸미기·교체 크기 차이·인접 이동·문 앞 연결이 모두 막히지 않도록 이웃 집을 침범하지 않는 선에서
 *   최대 사방 +4칸의 안전 작업 여유를 부여하고, 실제 편집 범위 판단은 LLM이 사용자 원문을 보고 결정한다.
 */
export function resolveEffectiveRegionScope(
  project: Project,
  mapId: string,
  selectedRegion: RegionBox,
): EffectiveRegionScope {
  const map = project.maps[mapId];
  if (!map || map.width <= 0 || map.height <= 0) {
    return {
      mapId,
      selected: selectedRegion,
      effective: selectedRegion,
      expanded: false,
      expandReason: null,
      overlappingHouses: [],
      doorTransfers: [],
      insideEvents: [],
      tileBreakdown: null,
      eraGuidanceLine: null,
    };
  }
  const selected = clampBox(selectedRegion, map);
  const tileset = project.tilesets[map.tilesetId];
  const { overlapping: overlappingHouses, neighborFootprints } = partitionHousesBySelection(map, tileset, selected);

  let core: RegionBox = selected;
  const reasons: string[] = [];

  // 1) 선택한 집이 있으면 용마루(footprint) + 문 앞 1칸을 포함해 교체/정리 시 집 경계 롤백을 막는다.
  if (overlappingHouses.length > 0) {
    for (const house of overlappingHouses) {
      const withDoorFront: RegionBox = {
        x: house.footprint.x,
        y: house.footprint.y,
        width: house.footprint.width,
        height: house.footprint.height + 1,
      };
      core = unionBox(core, withDoorFront);
    }
    core = clampBox(core, map);
    if (
      core.x !== selected.x || core.y !== selected.y
      || core.width !== selected.width || core.height !== selected.height
    ) {
      reasons.push("선택한 집 전체·문 앞 포용");
    }
  }

  // 2) 선택하지 않은 이웃 집을 침범하지 않는 한도 내에서 사방 +4칸 작업 여유를 일관되게 부여한다(자연어 의도 추측 없음).
  const effective = expandAvoidingNeighbors(core, neighborFootprints, map, DEFAULT_GEOMETRIC_WORK_PAD);
  if (
    effective.x !== core.x || effective.y !== core.y
    || effective.width !== core.width || effective.height !== core.height
  ) {
    reasons.push("주변·교체·이동 안전 여유(이웃 집 제외)");
  }

  const expanded = effective.x !== selected.x
    || effective.y !== selected.y
    || effective.width !== selected.width
    || effective.height !== selected.height;

  // 문 transfer 검색은 패딩된 작업 영역이 아니라 원본 선택 영역과 겹친 집 본체(+남쪽 문 앞 1칸)로만 제한해 이웃 집 출입구를 오인하지 않는다.
  const doorSearchBoxes: RegionBox[] = [
    clampBox(padBox(selected, 0, 0, 0, 1), map),
    ...overlappingHouses.map((h) => clampBox(padBox({ x: h.rect.x, y: h.rect.y, width: h.rect.w, height: h.rect.h }, 0, 0, 0, 1), map)),
  ];
  const doorTransfers = findDoorTransfers(project, map, doorSearchBoxes);
  const insideEvents: SelectedEventBrief[] = (map.events ?? [])
    .filter((ev) => inBox(ev.x, ev.y, selected))
    .slice(0, 12)
    .map((ev) => ({ id: ev.id, name: ev.name || ev.id, x: ev.x, y: ev.y }));
  const tileBreakdown = summarizeTiles(map, tileset, selected);
  const eraGuidanceLine = formatEraGuidanceLine(
    project,
    mapId,
    overlappingHouses.map((h) => h.label),
  );

  return {
    mapId,
    selected,
    effective,
    expanded,
    expandReason: expanded && reasons.length > 0 ? reasons.join(" · ") : null,
    overlappingHouses,
    doorTransfers,
    insideEvents,
    tileBreakdown,
    eraGuidanceLine,
  };
}

/** 모델이 선택 영역의 실물(기존 집·실내 연결·작업 허용 범위·주변 지형·시대 기준)을 첫 턴에 바로 읽도록 중립 사실 스냅샷을 만든다. */
export function formatRegionSnapshotLines(scope: EffectiveRegionScope): string[] {
  const lines: string[] = [];
  if (scope.expanded) {
    lines.push(
      `- 작업 허용 범위(${scope.expandReason ?? "기하 여유"}): (${scope.effective.x},${scope.effective.y}) ${scope.effective.width}×${scope.effective.height} (x=${scope.effective.x}..${scope.effective.x + scope.effective.width - 1}, y=${scope.effective.y}..${scope.effective.y + scope.effective.height - 1}). 사용자가 직접 드래그한 원본 대상은 (${scope.selected.x},${scope.selected.y}) ${scope.selected.width}×${scope.selected.height} 이며, 주변 꾸미기·건물 크기 차이·문 앞 연결·인접 이동이 필요할 때 이 허용 범위 안의 좌표를 쓸 수 있다(선택 영역 안만 수정하는 요청이면 원본 선택 범위 안에 맞춘다).`,
    );
  }
  if (scope.overlappingHouses.length > 0) {
    const houseDesc = scope.overlappingHouses
      .slice(0, 4)
      .map((h) => {
        const fp = h.footprint;
        const door = h.doorAt ? ` · 문(${h.doorAt.x},${h.doorAt.y}) [문앞(${h.doorAt.x},${h.doorAt.y + 1})]` : "";
        return `${h.label}[${h.id}] (${h.rect.x},${h.rect.y} ${h.rect.w}×${h.rect.h}, 용마루 포함 ${fp.x},${fp.y} ${fp.width}×${fp.height}${door})`;
      })
      .join(" / ");
    lines.push(`- 선택 안에 기존 집이 있다: ${houseDesc}.`);
    const first = scope.overlappingHouses[0]!;
    const fp = first.footprint;
    lines.push(
      `- 기존 집 처리 방법(사용자 요청에 맞는 경로 선택):`
      + ` ① 교체·철거면 먼저 tile_erase({mapId:"${scope.mapId}", rect:{x:${fp.x},y:${fp.y},w:${fp.width},h:${fp.height}}, includeHouses:true})로 기존 집을 깨끗이 철거한 뒤 list_spatial_designs({kind:"object", query:"...", mapId:"${scope.mapId}"})→stamp_object로 배치(또는 stamp_object에 onOverlap:"replace").`
      + ` ② 주변 꾸미기·조경이면 기존 집 본체는 건드리지 말고 집 바깥 허용 범위의 빈 땅에 furnish_outdoor_area / lay_beodeul_grass / stamp_object(onOverlap:"nearest") / place_props / paint_road 사용.`
      + (first.doorAt
        ? ` ③ 실내 신축·연결이면 외관은 보존하고(build_region_place 금지) 되묻지 말고 위 추론된 문(${first.doorAt.x},${first.doorAt.y})·문앞(${first.doorAt.x},${first.doorAt.y + 1}) 좌표로 실내 맵 생성 후 create_transfer_pair 로 바로 왕복 연결.`
        : ""),
    );
  }
  if (scope.doorTransfers.length > 0) {
    const linkDesc = scope.doorTransfers
      .slice(0, 4)
      .map((l) => {
        const ret = l.returnEvents.length > 0
          ? ` (실내 복귀: ${l.returnEvents.map((r) => `${r.eventId}@(${r.x},${r.y})→(${r.toX},${r.toY})`).join(", ")})`
          : "";
        return `${l.eventName}[${l.eventId}]@(${l.x},${l.y}) → 실내 맵 ${l.targetMapId}「${l.targetMapName}」${ret}`;
      })
      .join(" / ");
    lines.push(`- 기존 실내 연결: ${linkDesc} — 기존 집을 교체할 때는 새 실내 맵을 중복으로 만들지 말고 새 건물의 입구 문/문앞 좌표에 맞춰 위 이동 이벤트와 실내 복귀 이벤트의 좌표만 갱신해 연결을 유지한다.`);
  }
  if (scope.insideEvents.length > 0 && scope.doorTransfers.length === 0) {
    const evList = scope.insideEvents.slice(0, 6).map((e) => `${e.name}[${e.id}](${e.x},${e.y})`).join(", ");
    lines.push(`- 선택 안 기존 이벤트: ${evList}.`);
  }
  if (scope.tileBreakdown) {
    const t = scope.tileBreakdown;
    const parts = [
      t.buildingPct > 0 ? `건물·기물 ${t.buildingPct}%` : null,
      t.groundPct > 0 ? `빈 땅 ${t.groundPct}%` : null,
      t.roadPct > 0 ? `길 ${t.roadPct}%` : null,
      t.forestPct > 0 ? `숲·나무 ${t.forestPct}%` : null,
      t.waterPct > 0 ? `물 ${t.waterPct}%` : null,
    ].filter((x): x is string => x !== null);
    lines.push(
      `- 영역 현황: ${parts.join(" · ") || "빈 땅"} | 인접 지형(북:${t.north}, 남:${t.south}, 동:${t.east}, 서:${t.west}).`,
    );
  }
  if (scope.eraGuidanceLine) {
    lines.push(scope.eraGuidanceLine);
  }
  return lines;
}
