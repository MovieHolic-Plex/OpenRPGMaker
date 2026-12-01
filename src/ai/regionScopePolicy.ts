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

export type RegionEditIntentKind = "surroundings" | "replace" | "modify" | "general";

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
  readonly intentKind: RegionEditIntentKind;
  readonly overlappingHouses: readonly SelectedHouseInfo[];
  readonly doorTransfers: readonly SelectedTransferLink[];
  readonly insideEvents: readonly SelectedEventBrief[];
  readonly tileBreakdown: RegionTileBreakdown | null;
  readonly eraGuidanceLine: string | null;
}

const SURROUNDINGS_INTENT_RE =
  /주변|주위|근처|둘레|근방|앞마당|뒷마당|마당|앞에|옆에|뒤에|앞쪽|옆쪽|뒤쪽|테두리|경계|배경|환경|조경|정원|꾸며|꾸미|가꿔|가꾸|어울리게/u;

const REPLACE_INTENT_RE =
  /바꿔|바꾸|교체|변경|갈아|대체|대신|리모델|새로\s*(?:지어|만들|깔아|놓아|놔)|철거|없애|지워|치워|밀고|헐고|부수|부숴|초가|기와|한옥|오두막|통나무집|산장|텐트|천막|지붕|외관|모양|스타일/u;

const MOVE_INTENT_RE =
  /옮겨|옮기|이동|밀어|당겨|자리\s*(?:를\s*)?바꿔|옆으로|오른쪽으로|왼쪽으로|위쪽으로|아래쪽으로|동쪽으로|서쪽으로|북쪽으로|남쪽으로/u;

const DOOR_INTERIOR_INTENT_RE = /실내|안쪽|내부|들어가|출입문|출입구|문.*(?:연결|이어|달아|만들)|문으로/u;

const MODIFY_INTENT_RE = /수정|고쳐|고치|다듬|손봐|손보|개선|보완|정리|편집|바꾸|바꿔|꾸며|꾸미/u;

const META_BUILDING_RE = /지붕|벽|외벽|집|건물|창문|문|기둥|울타리|담장|roof|wall|house|building|window|door|fence/iu;
const META_WATER_RE = /물|바다|호수|강|연못|수면|하천|폭포|water|sea|river|lake|pond|ocean|shore/iu;
const META_ROAD_RE = /길|포석|광장|도로|보도|바닥돌|오솔길|road|path|cobble|plaza|street|pave|sidewalk/iu;
const META_FOREST_RE = /나무|숲|전나무|소나무|활엽|수관|덤불|풀숲|tree|forest|wood|pine|bush|canopy|trunk/iu;

export function hasSurroundingsIntent(text: string): boolean {
  return SURROUNDINGS_INTENT_RE.test(text);
}

export function hasReplaceIntent(text: string): boolean {
  return REPLACE_INTENT_RE.test(text);
}

export function classifyRegionEditIntent(text: string): RegionEditIntentKind {
  const trimmed = text.trim();
  if (!trimmed) return "general";
  const surroundings = hasSurroundingsIntent(trimmed);
  const replace = hasReplaceIntent(trimmed);
  // "집을 초가집으로 바꾸고 주변도 꾸며줘" 같이 둘 다 있으면 replace를 우선하되 아래 확장은 둘 다 합산한다.
  if (replace) return "replace";
  if (surroundings) return "surroundings";
  if (MODIFY_INTENT_RE.test(trimmed)) return "modify";
  return "general";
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
          if (/문|출입|입구|door|entrance|gate/i.test(text) && !/창문|window/i.test(text)) {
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

function findOverlappingHouses(map: GameMap, tileset: TilesetDef | undefined, selected: RegionBox): SelectedHouseInfo[] {
  const out: SelectedHouseInfo[] = [];
  for (const region of map.layoutPlan?.regions ?? []) {
    if (region.role !== "house") continue;
    const cells = collectHouseCells(map, region);
    if (cells.length === 0) continue;
    let overlapCells = 0;
    for (const c of cells) if (inBox(c.x, c.y, selected)) overlapCells += 1;
    if (overlapCells === 0) continue;
    const overlapRatio = overlapCells / cells.length;
    // 우연히 모서리 1칸만 스친 이웃 집은 선택 대상으로 오인하지 않는다.
    if (overlapCells < 2 && overlapRatio < 0.15) continue;
    const doorAt = region.doorAt
      ? { x: region.doorAt.x, y: region.doorAt.y }
      : inferPlacementDoorAt(map, tileset, region);
    out.push({
      source: "layout",
      id: region.id,
      label: region.label || region.id,
      rect: { x: region.x, y: region.y, w: region.w, h: region.h },
      footprint: boundsOfCells(cells, region),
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
    let overlapCells = 0;
    for (const c of cells) if (inBox(c.x, c.y, selected)) overlapCells += 1;
    if (overlapCells === 0) continue;
    const overlapRatio = overlapCells / cells.length;
    if (overlapCells < 2 && overlapRatio < 0.15) continue;
    const doorAt = inferPlacementDoorAt(map, tileset, placement);
    out.push({
      source: "placement",
      id: placement.id,
      label: placement.kitId || placement.id,
      rect: { x: placement.x, y: placement.y, w: placement.w, h: placement.h },
      footprint: boundsOfCells(cells, placement),
      ...(doorAt ? { doorAt } : {}),
      overlapCells,
      overlapRatio,
    });
  }
  return out;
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
    if (META_BUILDING_RE.test(hay)) return "building";
    if (META_WATER_RE.test(hay)) return "water";
    if (META_FOREST_RE.test(hay)) return "forest";
    if (META_ROAD_RE.test(hay)) return "road";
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
 * 사용자의 드래그 선택과 요청 문장에서 실제 쓰기 허용 범위(effective)와 영역 안·주변 팩트를 계산한다.
 * - 선택한 집의 용마루·문 앞 1칸을 포용해 부분 잘림·롤백을 막는다.
 * - "주변 꾸미기/수정" 요청은 선택 사각형 바깥 +4칸 띠까지 쓰기 허용한다.
 * - 기존 집/오브젝트 교체 요청은 크기 차이·문 앞 정리를 위해 +2칸 여유를 둔다.
 */
export function resolveEffectiveRegionScope(
  project: Project,
  mapId: string,
  selectedRegion: RegionBox,
  instruction = "",
): EffectiveRegionScope {
  const map = project.maps[mapId];
  const intentKind = classifyRegionEditIntent(instruction);
  if (!map || map.width <= 0 || map.height <= 0) {
    return {
      mapId,
      selected: selectedRegion,
      effective: selectedRegion,
      expanded: false,
      expandReason: null,
      intentKind,
      overlappingHouses: [],
      doorTransfers: [],
      insideEvents: [],
      tileBreakdown: null,
      eraGuidanceLine: null,
    };
  }
  const selected = clampBox(selectedRegion, map);
  const tileset = project.tilesets[map.tilesetId];
  const overlappingHouses = findOverlappingHouses(map, tileset, selected);

  let working: RegionBox = selected;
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
      working = unionBox(working, withDoorFront);
    }
    if (
      working.x !== selected.x || working.y !== selected.y
      || working.width !== selected.width || working.height !== selected.height
    ) {
      reasons.push("선택한 집 전체·문 앞 포용");
    }
  }

  // 2) 이동/주변/교체 의도에 따라 작업 범위를 자동 확장한다.
  const surroundings = hasSurroundingsIntent(instruction);
  const replace = hasReplaceIntent(instruction);
  const move = MOVE_INTENT_RE.test(instruction);
  if (move) {
    const distMatch = instruction.match(/(\d+)\s*칸/u);
    const delta = Math.min(6, Math.max(2, distMatch ? Number(distMatch[1]) + 1 : 3));
    const goRight = /오른쪽|동쪽|우측/u.test(instruction);
    const goLeft = /왼쪽|서쪽|좌측/u.test(instruction);
    const goUp = /위쪽|위로|북쪽/u.test(instruction);
    const goDown = /아래쪽|아래로|밑으로|남쪽/u.test(instruction);
    const anyDir = goRight || goLeft || goUp || goDown;
    working = padBox(
      working,
      anyDir ? (goLeft ? delta : 1) : delta,
      anyDir ? (goUp ? delta : 1) : delta,
      anyDir ? (goRight ? delta : 1) : delta,
      anyDir ? (goDown ? delta : 1) : delta,
    );
    reasons.push(`이동 목적지 여유(+${delta}칸)`);
  } else if (surroundings) {
    working = padBox(working, 4, 4, 4, 4);
    reasons.push("주변 수정·꾸미기(+4칸)");
  } else if (replace && overlappingHouses.length > 0) {
    // 3) 집 교체 요청: 새 건물(초가집 등)이 기존 집보다 1~2칸 더 넓거나 높을 수 있으므로 사방 +2칸 여유.
    working = padBox(working, 2, 2, 2, 2);
    reasons.push("건물 교체 크기·문 앞 여유(+2칸)");
  } else if (replace && selected.width <= 4 && selected.height <= 4) {
    working = padBox(working, 1, 1, 1, 1);
    reasons.push("오브젝트 교체 여유(+1칸)");
  } else if (DOOR_INTERIOR_INTENT_RE.test(instruction) && overlappingHouses.length === 0) {
    // stamp_object 로 놓은 건물(structurePlacements 미등록)을 드래그해 실내·출입문을 연결할 때도
    // 문 앞 1칸(남쪽 +1줄)에 출입구 이벤트를 놓을 수 있게 여유를 포함한다.
    working = padBox(working, 0, 0, 0, 1);
    reasons.push("출입문 앞 1칸 포용");
  }

  const effective = clampBox(working, map);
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
    instruction,
  );

  return {
    mapId,
    selected,
    effective,
    expanded,
    expandReason: expanded && reasons.length > 0 ? reasons.join(" · ") : null,
    intentKind,
    overlappingHouses,
    doorTransfers,
    insideEvents,
    tileBreakdown,
    eraGuidanceLine,
  };
}

/** 모델이 선택 영역의 실물(기존 집·실내 연결·확장 작업 범위·주변 지형)을 첫 턴에 바로 읽도록 요약 줄을 만든다. */
export function formatRegionSnapshotLines(scope: EffectiveRegionScope): string[] {
  const lines: string[] = [];
  if (scope.expanded) {
    lines.push(
      `- 작업 허용 범위(${scope.expandReason ?? "확장"}): (${scope.effective.x},${scope.effective.y}) ${scope.effective.width}×${scope.effective.height} (x=${scope.effective.x}..${scope.effective.x + scope.effective.width - 1}, y=${scope.effective.y}..${scope.effective.y + scope.effective.height - 1}). 선택 대상 (${scope.selected.x},${scope.selected.y}) ${scope.selected.width}×${scope.selected.height} 과 그 주변 작업에 이 허용 범위 안의 좌표를 써라.`,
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
    if (first.doorAt) {
      lines.push(
        `- 기존 집의 실내를 새로 만들어 연결할 때는 외관을 덮어쓰지 말고(build_region_place 금지), 사용자에게 문 타일을 다시 찍어 달라고 되묻지 말고 위 추론된 문(${first.doorAt.x},${first.doorAt.y})·문앞(${first.doorAt.x},${first.doorAt.y + 1}) 좌표를 그대로 사용해 make_place(type:"interior", target:"new") 또는 build_hand_interior_room 으로 실내 맵을 만든 뒤 create_transfer_pair 로 바로 왕복 연결한다.`,
      );
    }
    if (scope.intentKind === "replace" || scope.intentKind === "modify") {
      const fp = first.footprint;
      lines.push(
        `- 기존 집을 다른 건물(초가집·오두막·한옥 등)로 교체하려면 먼저 tile_erase({mapId:"${scope.mapId}", rect:{x:${fp.x},y:${fp.y},w:${fp.width},h:${fp.height}}, includeHouses:true})로 기존 집과 보호 영역을 깨끗이 철거한 뒤, list_spatial_designs({kind:"object", query:"...", mapId:"${scope.mapId}"})(없으면 store_search)로 맞는 건물 킷을 찾아 stamp_object({objectId, mapId:"${scope.mapId}", x, y, site:"exact"})로 배치한다(또는 stamp_object에 onOverlap:"replace"를 써도 기존 집이 정리된다).`,
      );
    } else if (scope.intentKind === "surroundings") {
      lines.push(
        `- 요청이 주변 꾸미기·조경이면 위 기존 집 자체는 건드리지 말고, 집 바깥 허용 범위 (${scope.effective.x},${scope.effective.y}) ${scope.effective.width}×${scope.effective.height} 의 빈 땅에 furnish_outdoor_area / lay_beodeul_grass / stamp_object(onOverlap:"nearest") / place_props / paint_road 로 마당·꽃밭·울타리·길·소품을 조화롭게 꾸민다.`,
      );
    }
  } else if (scope.intentKind === "surroundings") {
    lines.push(
      `- 주변 꾸미기 요청: 허용 범위 (${scope.effective.x},${scope.effective.y}) ${scope.effective.width}×${scope.effective.height} 안에서 기존 건물·이벤트를 보존하며 furnish_outdoor_area / lay_beodeul_grass / stamp_object(onOverlap:"nearest") / place_props / paint_road 로 주변을 꾸민다.`,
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
    lines.push(`- 기존 실내 연결: ${linkDesc}.`);
    if (scope.intentKind === "replace" || scope.intentKind === "modify") {
      lines.push(
        `- 기존 집을 교체할 때 새 실내 맵을 중복으로 만들지 말고, 새 건물의 입구 문/문앞 좌표에 맞춰 위 기존 이동 이벤트와 실내 복귀 이벤트의 좌표만 갱신(upsert_event 또는 delete_event + create_transfer_pair)해 기존 실내 연결을 유지한다.`,
      );
    }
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
