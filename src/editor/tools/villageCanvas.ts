// 칩셋 공용 얇은 평면 마을·야외 캔버스 시공기(탈빌더 Track C — 전 야외 칩셋 확장).
// 절차적 배치 공식은 0%다 — 모델이 좌표·곡선 길·강·연못·건물·담장·소품을 직접 JSON 으로 쓰고,
// 이 모듈은 단일 draft 위에서 오토타일/지형 그룹 재계산·스탬프·구조물 배치 기록·겹침/물위/문앞 도달성 검사만 즉시 수행한다.
// joseon_baram 뿐만 아니라 snow_north·desert_east·steampunk_city·cyberpunk_city·wizarding_world·farm_valley·
// murim_wuxia·sengoku_edo·pirate_isles·gothic_manor·sf_station·prehistoric·sky_island·hunter_gate·occult_zombie·
// wasteland_ruins·jp_city·modern_city·modern_campus·beodeul_city 등 모든 야외 칩셋을 공용 계약으로 지원한다.
import { isPassable } from "@/project/collision";
import { autotileGroupsForTileset } from "@/project/defaults/autotileGroups";
import { autotileLayerView, shapeAutotileGroupAround } from "@/project/defaults/autotileEngine";
import { layerTileAt, setLayerTileAt } from "@/project/mapLayers";
import { addMapLocation } from "@/project/mapNamedLocations";
import { captureStructureTiles, makeStructurePlacement, structureRectFitsMap } from "@/project/structurePlacements";
import { activeTilesetLook, lookKit } from "@/project/kitLook";
import { projectTilesetLook } from "@/project/tilesetLook";
import type { AutotileGroup, GameMap, Project, StructureKitDef, StructurePlacement, TilesetDef, TilesetLook } from "@/project/types";

type TilesetGroup = NonNullable<TilesetDef["tileGroups"]>[number];
import { cellsAlongPath, cellsInFillShape, CONSTRUCTION_TOOLS_V3 } from "./v3/constructionTools";
import { resolveAutotile } from "./v3/rmTypeExpander";
import { polishMapTerrain } from "./v3/terrainPolish";
import { stampTownWall, townWallAvailable, type TownWallPlan, type WallGap, type WallGate, type WallTower } from "./beodeulTownWall";
import { dressBeodeulGround } from "./beodeulGroundTools";
import { layBeodeulGroundCover } from "./beodeulGroundCover";
import { layBeodeulGrassGrain } from "./beodeulGrassGrain";
import { layBeodeulWaterSurface } from "./beodeulWater";
import { ToolError, type ToolExecResult } from "./types";

export interface CanvasRect {
  readonly x: number;
  readonly y: number;
  readonly w: number;
  readonly h: number;
}

export interface CanvasPath {
  readonly points: readonly { readonly x: number; readonly y: number }[];
  readonly width?: number;
}

export interface CanvasSurface {
  readonly material: string;
  readonly rects?: readonly CanvasRect[];
  readonly ellipses?: readonly CanvasRect[];
  readonly paths?: readonly CanvasPath[];
}

export interface CanvasWallRing {
  readonly x: number;
  readonly y: number;
  readonly w: number;
  readonly h: number;
  readonly style?: "mud" | "palace" | "fort";
  readonly wallKitH?: string;
  readonly wallKitV?: string;
  readonly material?: string;
  readonly gate?: { readonly x: number; readonly kitId?: string };
}

export interface CanvasStamp {
  readonly kitId: string;
  readonly x: number;
  readonly y: number;
  readonly label?: string;
}

export interface VillageCanvasLayout {
  readonly name?: string;
  readonly tilesetId?: string;
  readonly width: number;
  readonly height: number;
  readonly baseMaterial?: string;
  readonly surfaces: readonly CanvasSurface[];
  readonly wallRings?: readonly CanvasWallRing[];
  readonly bridges?: readonly CanvasStamp[];
  readonly buildings: readonly CanvasStamp[];
  readonly stamps?: readonly CanvasStamp[];
}

export interface CanvasDoorRecord {
  readonly piece: string;
  readonly name: string;
  readonly door: readonly [number, number];
  readonly step: readonly [number, number];
  readonly front: readonly [number, number];
}

export interface VillageCanvasStats {
  readonly width: number;
  readonly height: number;
  readonly bareGrassPct: number;
  readonly waterCells: number;
  readonly roadCells: number;
  readonly passableCells: number;
  readonly reachableCells: number;
  readonly reachRatioPct: number;
  readonly edgeRoadCount: number;
  readonly buildingsCount: number;
  readonly buildingOverlaps: number;
  readonly buildingsOnWater: number;
  readonly doorsTotal: number;
  readonly doorsReachable: number;
  readonly doorsOnRoad: number;
  readonly stampedProps: number;
}

export const VILLAGE_CANVAS_FORMAT =
  `{"width":48,"height":40,"surfaces":[{"material":"조선 강·연못","paths":[{"points":[{"x":24,"y":0},{"x":26,"y":18},{"x":22,"y":39}],"width":3}],"ellipses":[{"x":34,"y":8,"w":8,"h":6}]},{"material":"조선 흙길 (4변형)","paths":[{"points":[{"x":0,"y":20},{"x":47,"y":20}],"width":2}],"rects":[{"x":12,"y":20,"w":2,"h":20}]}],"wallRings":[{"x":4,"y":3,"w":16,"h":13,"style":"mud","gate":{"x":7,"kitId":"jb-gate_solseul"}}],"bridges":[{"kitId":"jb-bridge","x":23,"y":19}],"buildings":[{"kitId":"jb-giwa_house_6","x":8,"y":5,"label":"양반댁"}],"stamps":[{"kitId":"jb-zelkova_a","x":2,"y":22}]}`;

const RECT_ITEM = {
  type: "object",
  properties: { x: { type: "integer" }, y: { type: "integer" }, w: { type: "integer" }, h: { type: "integer" } },
  required: ["x", "y", "w", "h"],
} as const;

const STAMP_ITEM = {
  type: "object",
  properties: { kitId: { type: "string" }, x: { type: "integer" }, y: { type: "integer" }, label: { type: "string" } },
  required: ["kitId", "x", "y"],
} as const;

export const VILLAGE_CANVAS_SCHEMA = {
  type: "object",
  description:
    "(outdoor chipset — works on ALL world/theme chipsets: joseon_baram, snow_north, desert_east, steampunk_city, cyberpunk_city, wizarding_world, farm_valley, murim_wuxia, sengoku_edo, pirate_isles, gothic_manor, sf_station, prehistoric, sky_island, hunter_gate, occult_zombie, wasteland_ruins, jp_city, modern_city, modern_campus, beodeul_city) exact cell-by-cell outdoor canvas you author directly — zero procedural layout; code paints surfaces (autotiles auto-shape), stamps wallRings/bridges/buildings/stamps, records structure placements, and checks overlaps & door reachability.",
  properties: {
    name: { type: "string" },
    tilesetId: { type: "string", description: "chipset id (inferred from spec.style if omitted)" },
    width: { type: "integer", description: "map width in tiles (20–80; typical 44–54 villages, 60–76 large walled towns/capitals/port cities)" },
    height: { type: "integer", description: "map height in tiles (18–80; typical 34–42 villages, 46–58 large towns/cities)" },
    baseMaterial: { type: "string", description: "optional base fill material id/name from catalog replacing default ground" },
    surfaces: {
      type: "array",
      description: "ground/water/road/yard/plaza/paddy/forest/canal surfaces painted IN ORDER. Use exact material id or name from the chipset catalog. Prefer curved paths & ellipses for organic rivers, ponds, plazas and winding streets!",
      items: {
        type: "object",
        properties: {
          material: { type: "string", description: "exact material id or name from the catalog" },
          rects: { type: "array", items: RECT_ITEM },
          ellipses: { type: "array", items: RECT_ITEM, description: "organic rounded ponds, groves, hills, plazas" },
          paths: {
            type: "array",
            description: "winding roads, rivers, canals, stone avenues along polyline points",
            items: {
              type: "object",
              properties: {
                points: { type: "array", items: { type: "object", properties: { x: { type: "integer" }, y: { type: "integer" } }, required: ["x", "y"] } },
                width: { type: "integer", description: "path width in cells (2–5)" },
              },
              required: ["points"],
            },
          },
        },
        required: ["material"],
      },
    },
    wallRings: {
      type: "array",
      description: "optional rectangular walled/fenced compounds with optional south gate. Pass wallKitH/wallKitV or upper wall material id for non-Joseon chipsets (or omit to auto-pick the chipset's wall/fence kits).",
      items: {
        type: "object",
        properties: {
          x: { type: "integer" }, y: { type: "integer" }, w: { type: "integer" }, h: { type: "integer" },
          style: { type: "string", enum: ["mud", "palace", "fort"] },
          wallKitH: { type: "string", description: "optional horizontal wall/fence kit id" },
          wallKitV: { type: "string", description: "optional vertical wall/fence kit id" },
          material: { type: "string", description: "optional upper-layer fence/wall autotile id (e.g. gm-fence-iron, jp-wall-block)" },
          gate: { type: "object", properties: { x: { type: "integer" }, kitId: { type: "string" } }, required: ["x"] },
        },
        required: ["x", "y", "w", "h"],
      },
    },
    bridges: { type: "array", items: STAMP_ITEM, description: "bridges/catwalks stamped over water or canals" },
    buildings: { type: "array", items: STAMP_ITEM, description: "buildings & gates stamped on dry land (each door front must be reachable)" },
    stamps: { type: "array", items: STAMP_ITEM, description: "trees, bushes, stalls, rocks, caves, wells, lamps, benches, vehicles, props" },
  },
  required: ["width", "height", "surfaces", "buildings"],
} as const;

const fillRegionTool = CONSTRUCTION_TOOLS_V3.find((t) => t.name === "fill_region")!;

/** 기본 바닥이 비어 있거나(-1) 4×4 텍스처가 있는 야외 칩셋의 기본 바탕 재료 id. */
const DEFAULT_BASE_MATERIAL: Readonly<Record<string, string>> = {
  snow_north: "sn:sn-snow",
  desert_east: "de:de-sand",
  pirate_isles: "pi:floor:sand",
  sky_island: "si:si-grass",
  steampunk_city: "sp:sp-v2-ter-soot-turf",
  prehistoric: "ph:ph-grass",
  sengoku_edo: "se:se-grass",
  sf_station: "sf:floor:deck-plate",
  cyberpunk_city: "cp:cp-v1-ter-wet-tarmac",
  wasteland_ruins: "wl:floor:dirt-b",
  wizarding_world: "wz:wz-v3-ter-highland-grass",
  gothic_manor: "gm:floor:gm-ground-grass-a",
  murim_wuxia: "mu:mu-grass-a",
  farm_valley: "fm:fm-ter-meadow-grass",
  hunter_gate: "hg:hg-ter-city-asphalt",
  occult_zombie: "oz:oz-ter-alley-asphalt",
  jp_city: "jp-lawn-dirt",
  modern_city: "mc:green",
  modern_campus: "mc:mc-lawn",
  beodeul_city: "beodeul_grass",
};

const BEODEUL_GRASS_TILE = 737;
const BEODEUL_STONE_COURT_TILE = 1509;

const WATER_ASCII_WORDS = new Set([
  "water", "pool", "bog", "canal", "lake", "pond", "sea", "ocean", "river",
  "stream", "moat", "marsh", "oasis", "void", "lava", "fissure", "lagoon", "creek",
]);
const WATER_KO_SUBSTRINGS = [
  "조선 강·연못", "강물", "계곡물", "시냇물", "연못", "호수", "바다", "운하",
  "개울", "해자", "배수로", "늪지", "사냥터 늪", "용암", "수면", "물웅덩이",
] as const;

const ROAD_TOKENS = [
  "road", "yard", "slab", "palace_court", "trail", "path", "pack", "plaza",
  "cobble", "pave", "sidewalk", "alley", "catwalk", "boardwalk", "quay",
  "flagstone", "flag", "slate", "lane", "dirt", "earth", "gravel", "asphalt",
  "tarmac", "deck", "regolith", "brick", "court", "sandpath", "stone", "curb",
  "흙길", "마당", "포석", "광장", "보도", "도로", "판석", "골목", "눈길", "아스팔트", "참배길", "박석",
] as const;

const INDOOR_KIT_TOKENS = [
  "-in-", "_in_", "in-r10-", "interior", "-wall-face-", "ceiling", "floor-wood",
  "room-", "indoor", "wallpaper", "wainscot", "indoor-",
] as const;

const URBAN_CHIPSETS: ReadonlySet<string> = new Set([
  "cyberpunk_city", "steampunk_city", "jp_city", "modern_city", "hunter_gate", "sf_station",
]);

const WALL_KIT_TOKENS = ["wall", "fence", "palisade", "hedge", "barrier", "railing", "toldam", "dolmadam", "sarip", "bollard"] as const;
const BRIDGE_KIT_TOKENS = ["bridge", "catwalk", "pier", "jetty", "footbridge", "walkway", "gangplank", "skybridge", "gantry", "over-cable", "over-holo", "over-pipe", "pipe-arch", "checkpoint-gate"] as const;
const NEON_SIGN_TOKENS = [
  "sign", "neon", "standee", "holo", "totem", "chochin", "lamp", "streetlamp",
  "decal", "refl", "puddle", "lantern", "banner", "billboard", "fascia", "blade",
  "antenna", "arcade", "signal", "crosswalk", "light",
] as const;
const VEHICLE_KIT_TOKENS = [
  "spinner", "taxi", "coupe", "bike", "van", "apc", "maglev", "car", "bus",
  "truck", "train", "tram", "carriage", "cart", "boat", "ship", "sled", "drone-pad",
] as const;
const STREET_LIFE_TOKENS = [
  "stall", "yatai", "kiosk", "vending", "gachapon", "table", "bench", "stool",
  "fountain", "well", "booth", "terminal", "market", "counter", "umbrella",
] as const;
const NATURE_KIT_TOKENS = [
  "tree", "pine", "oak", "birch", "palm", "bamboo", "willow", "zelkova", "maple", "sakura",
  "bush", "shrub", "flower", "reed", "grass", "moss", "fern", "rock", "boulder", "stone",
  "stump", "log", "cactus", "drift", "snowdrift", "cliff", "crag", "crop", "hay", "vine",
  "planter", "ginkgo", "cybertree", "weed",
  "나무", "소나무", "덤불", "바위", "꽃", "갈대",
] as const;

function hasToken(text: string, tokens: readonly string[]): boolean {
  const low = text.toLowerCase();
  return tokens.some((tok) => low.includes(tok));
}

function hasWaterToken(text: string): boolean {
  const low = text.toLowerCase();
  if (WATER_KO_SUBSTRINGS.some((tok) => low.includes(tok))) return true;
  // ASCII 단어 경계 분리: "화강암"·"건물"·"season"·"spool" 같은 부분 일치 오탐을 차단한다.
  let word = "";
  for (let i = 0; i <= low.length; i++) {
    const ch = i < low.length ? low.charCodeAt(i) : 0;
    const isAlnum = (ch >= 97 && ch <= 122) || (ch >= 48 && ch <= 57);
    if (isAlnum) {
      word += low[i]!;
    } else if (word) {
      if (WATER_ASCII_WORDS.has(word)) return true;
      word = "";
    }
  }
  return false;
}

function spatialHash(x: number, y: number): number {
  let h = (Math.imul(x, 374761393) ^ Math.imul(y, 668265263)) >>> 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177) >>> 0;
  return (h ^ (h >>> 16)) >>> 0;
}

/** 같은 칩셋의 structureKit 을 맵의 lower/upper 타일에 직접 찍는다(-1 칸은 기존 땅을 보존).
 * overlayUpper=true(소품·상공 네온 케이블·간판·반사광 데칼)이면 기존 upperTiles 를 지우지 않고 4층(upperOverlayTiles)에 겹친다.
 * ts 를 주면 lookKit(집 벌 beodeulHouseSets · 숲 수종 standVariantKit · 변형 가족)을 적용해 신형 외관으로 찍는다. */
function stampKitDirect(
  map: GameMap,
  kit: StructureKitDef,
  x: number,
  y: number,
  overlayUpper = false,
  ts?: TilesetDef,
  lookKey?: string,
): void {
  const effectiveKit = ts
    ? lookKit(ts, kit, lookKey ?? (ts.look ? (map.name || map.id) : undefined), `${x},${y}`)
    : kit;
  const W = map.width;
  const H = map.height;
  for (let dy = 0; dy < effectiveKit.rows.length; dy++) {
    const gy = y + dy;
    if (gy < 0 || gy >= H) continue;
    const row = effectiveKit.rows[dy]!;
    const lower = row.tiles;
    const upper = row.upperTiles;
    const cols = Math.max(lower.length, upper?.length ?? 0);
    for (let dx = 0; dx < cols; dx++) {
      const gx = x + dx;
      if (gx < 0 || gx >= W) continue;
      const idx = gy * W + gx;
      const lo = lower[dx] ?? -1;
      const up = upper?.[dx] ?? -1;
      if (lo >= 0) map.lowerTiles[idx] = lo;
      if (up >= 0) {
        if (overlayUpper && (map.upperTiles[idx] ?? -1) >= 0 && map.upperTiles[idx] !== up) {
          setLayerTileAt(map, 4, idx, up);
        } else {
          map.upperTiles[idx] = up;
        }
      }
    }
  }
}

function normKitId(tilesetId: string, raw: string): string {
  const s = String(raw ?? "").trim();
  const prefix = `kit:${tilesetId}/`;
  if (s.startsWith(prefix)) return s.slice(prefix.length);
  if (s.startsWith("kit:")) {
    const slash = s.indexOf("/");
    return slash >= 0 ? s.slice(slash + 1) : s;
  }
  return s;
}

function isWaterTile(ts: TilesetDef, tile: number): boolean {
  if (tile < 0) return false;
  const meta = ts.tileMeta?.[tile];
  if (meta?.role === "water") return true;
  const pass = ts.passability?.[tile];
  if (pass && pass.up && pass.down && pass.left && pass.right) return false;
  for (const ag of autotileGroupsForTileset(ts)) {
    if (!ag.memberTileIds.includes(tile)) continue;
    const text = `${ag.id} ${ag.name ?? ""}`;
    if (hasWaterToken(text) && !ag.id.includes("ice")) return true;
  }
  for (const tg of ts.tileGroups ?? []) {
    if (!tg.tileIds.includes(tile)) continue;
    if (tg.role === "water") return true;
    const wTable = wangMaskTable(ts, tg);
    if (wTable && hasWaterToken(`${tg.id} ${tg.name ?? ""}`) && tile !== wTable[0]) return true;
  }
  return false;
}

function isRoadOrYardTile(ts: TilesetDef, tile: number): boolean {
  if (tile < 0) return false;
  if (isWaterTile(ts, tile)) return false;
  if (ts.id === "beodeul_city" && tile === BEODEUL_STONE_COURT_TILE) return true;
  for (const ag of autotileGroupsForTileset(ts)) {
    if (ag.layer === "upper") continue;
    if (ag.memberTileIds.includes(tile) && hasToken(`${ag.id} ${ag.name ?? ""}`, ROAD_TOKENS)) return true;
  }
  for (const tg of ts.tileGroups ?? []) {
    if (tg.role === "wall" || tg.role === "prop" || tg.role === "building" || tg.role === "water") continue;
    if (tg.tileIds.includes(tile) && hasToken(`${tg.id} ${tg.name ?? ""}`, ROAD_TOKENS)) return true;
  }
  return ts.id === "joseon_baram" && tile >= 4 && tile <= 7;
}

function isBaseGrassTile(ts: TilesetDef, tile: number, baseTiles?: ReadonlySet<number>): boolean {
  if (tile < 0) return false;
  if (baseTiles && baseTiles.size > 0) return baseTiles.has(tile);
  if (ts.id === "joseon_baram") return tile >= 0 && tile <= 3;
  const meta = ts.tileMeta?.[tile];
  return !!meta?.tags?.some((t: string) => t === "grass" || t === "meadow");
}

function kitsOfTileset(ts: TilesetDef): Map<string, StructureKitDef> {
  return new Map((ts.structureKits ?? []).map((k) => [k.id, k]));
}

type KitEntrancePart = { id?: string; kind: string; dx: number; dy: number; w?: number; h?: number };

function entrancePartsOf(k: StructureKitDef): KitEntrancePart[] {
  const parts = (k as unknown as { parts?: KitEntrancePart[] }).parts ?? [];
  return parts.filter((p) => p.kind === "entrance");
}

/** 2칸 높이 문(bd-house-rv-* · bd-house-mk-* · bd-bld-ref-*)의 아랫칸(문턱) 상대 y. */
function entranceStepDy(k: StructureKitDef, ent: KitEntrancePart): number {
  if (ent.h && ent.h > 1 && ent.dy + ent.h <= k.height) return ent.dy + ent.h - 1;
  return ent.dy;
}

function isSignatureBuildingKit(kitId: string): boolean {
  return kitId.startsWith("bd-object:sig_");
}

function kitHasCell(kit: StructureKitDef, dx: number, dy: number): boolean {
  const row = kit.rows[dy];
  if (!row) return false;
  return (row.tiles[dx] ?? -1) >= 0 || (row.upperTiles?.[dx] ?? -1) >= 0;
}

/** 3/4 시점에서 남쪽 앞 건물이 북쪽 뒤 건물 앞쪽으로 자연스럽게 겹쳐 올라갈 수 있는 상단 지붕/박공 행 수. */
function kitRoofOverhangRows(kit: StructureKitDef): number {
  if (kit.height >= 7) return 2;
  if (kit.height >= 5) return 1;
  return 0;
}

/** 건물의 문 칸과 문 바로 앞 통행 칸(다른 건물·소품이 덮어 막으면 안 되는 자리). */
function buildingDoorCells(kit: StructureKitDef, bx: number, by: number): { x: number; y: number }[] {
  const out: { x: number; y: number }[] = [];
  const ents = entrancePartsOf(kit);
  if (ents.length > 0) {
    for (const ent of ents) {
      const sy = entranceStepDy(kit, ent);
      out.push({ x: bx + ent.dx, y: by + sy });
      out.push({ x: bx + ent.dx, y: sy === kit.height - 1 ? by + kit.height : by + sy + 1 });
    }
  } else if (isSignatureBuildingKit(kit.id)) {
    const mx = bx + Math.floor(kit.width / 2);
    out.push({ x: mx, y: by + kit.height - 1 });
    out.push({ x: mx, y: by + kit.height });
  }
  return out;
}

/**
 * 두 건물 배치의 실제 충돌 판정(3/4 원근 겹침 지원):
 * - 빈 투명 모서리(-1 칸)끼리의 바운딩박스 겹침은 허용(L자 집·첨탑·중정 건물 밀착 배치).
 * - 남쪽 앞 건물(baseline 이 2칸 이상 아래)의 상단 지붕(1~2행)만 북쪽 뒤 건물에 겹치고, 뒤 건물의 문/문앞 통로를 막지 않으면
 *   깔끔한 3/4 깊이 겹침(Layer 4 합성)으로 허용한다.
 * - 그 외 실체 벽·본체 충돌 또는 문/문앞 침범은 충돌(true)로 판정한다.
 */
function buildingsCollide(
  p1: { kit: StructureKitDef; x: number; y: number },
  p2: { kit: StructureKitDef; x: number; y: number },
): boolean {
  const back = p1.y + p1.kit.height <= p2.y + p2.kit.height ? p1 : p2;
  const front = back === p1 ? p2 : p1;
  // 앞 건물의 실제 채워진 칸이 뒤 건물의 문·문앞 접근칸을 덮으면 무조건 충돌
  for (const dc of buildingDoorCells(back.kit, back.x, back.y)) {
    const fdx = dc.x - front.x;
    const fdy = dc.y - front.y;
    if (fdx >= 0 && fdy >= 0 && fdx < front.kit.width && fdy < front.kit.height && kitHasCell(front.kit, fdx, fdy)) {
      return true;
    }
  }
  const ix0 = Math.max(back.x, front.x);
  const iy0 = Math.max(back.y, front.y);
  const ix1 = Math.min(back.x + back.kit.width, front.x + front.kit.width);
  const iy1 = Math.min(back.y + back.kit.height, front.y + front.kit.height);
  if (ix0 >= ix1 || iy0 >= iy1) return false;
  const frontDepthDelta = (front.y + front.kit.height) - (back.y + back.kit.height);
  const roofRows = kitRoofOverhangRows(front.kit);
  for (let gy = iy0; gy < iy1; gy++) {
    for (let gx = ix0; gx < ix1; gx++) {
      const bHas = kitHasCell(back.kit, gx - back.x, gy - back.y);
      const fHas = kitHasCell(front.kit, gx - front.x, gy - front.y);
      if (!bHas || !fHas) continue;
      const frontDy = gy - front.y;
      if (frontDepthDelta >= 2 && frontDy < roofRows) continue;
      return true;
    }
  }
  return false;
}

function entrancePartOf(k: StructureKitDef): KitEntrancePart | undefined {
  const ents = entrancePartsOf(k);
  if (!ents.length) return undefined;
  const named = ents.find((p) => p.id === "door");
  if (named) return named;
  // 다문 시가지 블록(bd-block-*)은 안쪽 골목 문보다 남쪽 대로변(dy 최대, 중앙 근접) 문을 대표 출입구로 잡는다.
  const cx = (k.width - 1) / 2;
  return [...ents].sort((a, b) => (b.dy - a.dy) || (Math.abs(a.dx - cx) - Math.abs(b.dx - cx)))[0];
}

function isIndoorKit(k: StructureKitDef): boolean {
  const low = `${k.id} ${k.name ?? ""}`.toLowerCase();
  if (INDOOR_KIT_TOKENS.some((tok) => low.includes(tok))) return true;
  if (low.includes("실내") && !entrancePartOf(k)) return true;
  return false;
}

function normMatKey(s: string): string {
  return s.trim().toLowerCase().replaceAll("(오토타일)", "").replaceAll("(4변형)", "").trim();
}

function autotileBodyTile(ag: AutotileGroup): number {
  return ag.variantMap?.["255"] ?? ag.variantMap?.["15"] ?? ag.memberTileIds[0] ?? -1;
}

function findMatchingAutotileGroup(ts: TilesetDef, material: string): AutotileGroup | undefined {
  const ags = autotileGroupsForTileset(ts);
  const raw = material.trim().toLowerCase();
  const norm = normMatKey(material);
  return ags.find((g) => g.id.toLowerCase() === raw || (g.name ?? "").trim().toLowerCase() === raw)
    ?? ags.find((g) => normMatKey(g.name ?? "") === norm || g.id.toLowerCase() === norm);
}

function findMatchingTileGroup(ts: TilesetDef, material: string): TilesetGroup | undefined {
  const tgs = ts.tileGroups ?? [];
  const raw = material.trim().toLowerCase();
  const norm = normMatKey(material);
  const exactId = tgs.find((g) => g.id.toLowerCase() === raw);
  if (exactId) return exactId;
  const surface = (g: TilesetGroup) => g.role !== "wall" && g.role !== "prop" && g.role !== "building";
  return tgs.find((g) => surface(g) && (g.name ?? "").trim().toLowerCase() === raw)
    ?? tgs.find((g) => surface(g) && normMatKey(g.name ?? "") === norm);
}

function autotileForTileGroup(ts: TilesetDef, tg: TilesetGroup): AutotileGroup | undefined {
  const ags = autotileGroupsForTileset(ts);
  const tail = tg.id.includes(":") ? tg.id.slice(tg.id.indexOf(":") + 1).toLowerCase() : tg.id.toLowerCase();
  const byId = ags.find((g) => g.id.toLowerCase() === tail || g.id.toLowerCase() === tg.id.toLowerCase());
  if (byId) return byId;
  if (tg.tileIds.length >= 16) {
    const set = new Set(tg.tileIds);
    return ags.find((g) => g.memberTileIds.length > 0 && g.memberTileIds.filter((t) => set.has(t)).length >= Math.min(12, g.memberTileIds.length));
  }
  return undefined;
}

function siblingVariantTiles(ts: TilesetDef, tg: TilesetGroup): number[] {
  if (tg.tileIds.length !== 1) return [...tg.tileIds];
  const base = tg.tileIds[0]!;
  const id = tg.id;
  const stem = id.endsWith("-a") ? id.slice(0, -2) : id;
  const out = [base];
  for (const suffix of ["-b", "-c", "-d"]) {
    const sib = (ts.tileGroups ?? []).find((g) => g.id === `${stem}${suffix}` && g.tileIds.length === 1);
    if (sib) out.push(sib.tileIds[0]!);
  }
  return out;
}

function clampRect(map: GameMap, r: CanvasRect): CanvasRect | undefined {
  const x0 = Math.max(0, Math.floor(r.x));
  const y0 = Math.max(0, Math.floor(r.y));
  const x1 = Math.min(map.width, Math.floor(r.x + r.w));
  const y1 = Math.min(map.height, Math.floor(r.y + r.h));
  return x1 > x0 && y1 > y0 ? { x: x0, y: y0, w: x1 - x0, h: y1 - y0 } : undefined;
}

/** 단일 셀 집합에 재료(오토타일 그룹 · 타일 그룹 · fill_region 폴백)를 칠하고 오토타일 경계를 재계산한다. */
function wangMaskTable(ts: TilesetDef, tg: TilesetGroup): readonly number[] | undefined {
  if (tg.tileIds.length !== 16) return undefined;
  const low = `${tg.id} ${tg.name ?? ""}`.toLowerCase();
  if (!low.includes("wang") && !low.includes("왕 타일")) return undefined;
  const table = new Array<number>(16).fill(-1);
  const unlabeled: number[] = [];
  for (const tid of tg.tileIds) {
    const label = ts.tileMeta?.[tid]?.label ?? "";
    const marker = label.indexOf("(모서리 ");
    if (marker >= 0) {
      const bits = label.slice(marker + 5, marker + 9);
      if (bits.length === 4 && [...bits].every((c) => c === "A" || c === "B")) {
        const mask = (bits[0] === "B" ? 1 : 0) | (bits[1] === "B" ? 2 : 0) | (bits[2] === "B" ? 4 : 0) | (bits[3] === "B" ? 8 : 0);
        table[mask] = tid;
        continue;
      }
    }
    unlabeled.push(tid);
  }
  const decoded = table.filter((t) => t >= 0).length;
  if (decoded < 14) return tg.tileIds;
  if (table[0]! < 0 && unlabeled.length > 0) table[0] = unlabeled.shift()!;
  if (table[15]! < 0 && unlabeled.length > 0) table[15] = unlabeled.shift()!;
  if (table[15]! < 0) table[15] = table[14]!;
  if (table[0]! < 0) table[0] = table[1]!;
  return table;
}

function findCompanionWangGroup(ts: TilesetDef, tg: TilesetGroup): { group: TilesetGroup; table: readonly number[] } | undefined {
  const direct = wangMaskTable(ts, tg);
  if (direct) return { group: tg, table: direct };
  const tail = tg.id.includes(":") ? tg.id.slice(tg.id.indexOf(":") + 1) : tg.id;
  const dash = tail.indexOf("-");
  const stem = dash >= 0 ? tail.slice(dash + 1) : tail;
  if (!stem) return undefined;
  for (const g of ts.tileGroups ?? []) {
    if (g.id === tg.id) continue;
    const gTail = g.id.includes(":") ? g.id.slice(g.id.indexOf(":") + 1) : g.id;
    if (gTail === `wang-${stem}`) {
      const table = wangMaskTable(ts, g);
      if (table) return { group: g, table };
    }
  }
  return undefined;
}

function paintCellsWithWang(
  map: GameMap,
  wangTable: readonly number[],
  interiorVariants: readonly number[],
  cells: readonly { x: number; y: number }[],
  blocks: boolean,
): readonly number[] {
  const W = map.width;
  const H = map.height;
  const activeTiles = new Set<number>(wangTable.slice(1));
  for (const v of interiorVariants) activeTiles.add(v);
  // 기존 맵에 이미 같은 왕 재질(내부 칸)이 칠해져 있으면 병합해 T자·십자 교차점도 부드럽게 잇는다.
  const fullTileSet = new Set<number>([wangTable[15]!, ...interiorVariants]);
  const inCell = new Uint8Array(W * H);
  for (let i = 0; i < W * H; i++) {
    if (fullTileSet.has(map.lowerTiles[i] ?? -1)) inCell[i] = 1;
  }
  for (const c of cells) inCell[c.y * W + c.x] = 1;
  const vAt = (vx: number, vy: number): number => {
    const cx = Math.max(0, Math.min(W - 1, vx));
    const cy = Math.max(0, Math.min(H - 1, vy));
    return inCell[cy * W + cx]!;
  };
  let minX = W, maxX = -1, minY = H, maxY = -1;
  for (const c of cells) {
    if (c.x < minX) minX = c.x;
    if (c.x > maxX) maxX = c.x;
    if (c.y < minY) minY = c.y;
    if (c.y > maxY) maxY = c.y;
  }
  const x0 = Math.max(0, minX - 1), x1 = Math.min(W - 1, maxX + 1);
  const y0 = Math.max(0, minY - 1), y1 = Math.min(H - 1, maxY + 1);
  for (let y = y0; y <= y1; y++) {
    for (let x = x0; x <= x1; x++) {
      const mask = vAt(x, y) | (vAt(x + 1, y) << 1) | (vAt(x, y + 1) << 2) | (vAt(x + 1, y + 1) << 3);
      if (mask === 0) continue;
      const idx = y * W + x;
      let tile: number;
      if (mask === 15 && interiorVariants.length > 0) {
        const h = spatialHash(x, y) % 100;
        tile = interiorVariants.length > 1 && h >= 72
          ? interiorVariants[1 + (h % (interiorVariants.length - 1))]!
          : interiorVariants[0]!;
      } else {
        tile = wangTable[mask]!;
      }
      map.lowerTiles[idx] = tile;
      if (blocks) map.upperTiles[idx] = -1;
    }
  }
  return [...activeTiles];
}

function paintCellsWithMaterial(
  draft: Project,
  map: GameMap,
  ts: TilesetDef,
  material: string,
  cells: readonly { x: number; y: number }[],
  fallback?: () => void,
): { painted: readonly number[]; ok: boolean; error?: string } {
  if (!cells.length) return { painted: [], ok: true };
  // 버들항(beodeul_city) 겉모습(tilesetLook) 100% 통합 기준 바닥:
  // - 풀밭(beodeul_grass)은 737 (bd-garden-formal·dressBeodeulGround·layBeodeulGroundCover 와 완벽히 일치).
  // - 석조 마당(beodeul_stone_court / beodeul:plaza)은 47-블롭 둥근 연석 + 4×4 변형 판석인 beodeul_plaza_autotile 로
  //   자동 승격해 풀밭·흙·모랫길 경계에서 사각형 칼날 절단선이 생기지 않게 한다(합성 최소 테스트 타일셋에서는 1509 폴백).
  if (ts.id === "beodeul_city") {
    const low = material.trim().toLowerCase();
    if (low === "beodeul_stone_court" || low === "beodeul:plaza") {
      const plazaAg = (ts.autotileGroups ?? []).find((g) => g.id === "beodeul_plaza_autotile");
      if (plazaAg) {
        return paintCellsWithMaterial(draft, map, ts, "beodeul_plaza_autotile", cells, fallback);
      }
    }
    const fixedTile = low === "beodeul_grass" || low === "beodeul_meadow_4x4" || low === "beodeul:grass"
      ? BEODEUL_GRASS_TILE
      : low === "beodeul_stone_court" || low === "beodeul:plaza"
        ? BEODEUL_STONE_COURT_TILE
        : -1;
    if (fixedTile >= 0) {
      for (const c of cells) map.lowerTiles[c.y * map.width + c.x] = fixedTile;
      const view = autotileLayerView(map, 1);
      for (const other of autotileGroupsForTileset(ts)) {
        if (other.layer === "upper") continue;
        shapeAutotileGroupAround(view, other, cells);
      }
      return { painted: [fixedTile], ok: true };
    }
  }
  const ag = findMatchingAutotileGroup(ts, material);
  if (ag) {
    const body = autotileBodyTile(ag);
    if (body < 0) return { painted: [], ok: false, error: `autotile group "${ag.id}" has no tiles` };
    const isUpper = ag.layer === "upper";
    const layerNo = isUpper ? 3 : 1;
    const blocks = !isUpper && (isWaterTile(ts, body) || ts.tileMeta?.[body]?.passage === "solid");
    for (const c of cells) {
      const idx = c.y * map.width + c.x;
      if (isUpper) {
        map.upperTiles[idx] = body;
      } else {
        map.lowerTiles[idx] = body;
        if (blocks) map.upperTiles[idx] = -1;
      }
    }
    const view = autotileLayerView(map, layerNo);
    resolveAutotile(ag, cells, view);
    if (!isUpper) {
      for (const other of autotileGroupsForTileset(ts)) {
        if (other.id === ag.id || other.layer === "upper") continue;
        shapeAutotileGroupAround(view, other, cells);
      }
    }
    return { painted: ag.memberTileIds, ok: true };
  }

  const tg = findMatchingTileGroup(ts, material);
  if (tg && tg.tileIds.length > 0) {
    const linkedAg = autotileForTileGroup(ts, tg);
    if (linkedAg) return paintCellsWithMaterial(draft, map, ts, linkedAg.id, cells, fallback);
    const wang = findCompanionWangGroup(ts, tg);
    if (wang) {
      const isDirectWang = wang.group.id === tg.id;
      const variants = isDirectWang ? [wang.table[15]!] : siblingVariantTiles(ts, tg);
      const blocks = tg.role === "water" || hasWaterToken(`${wang.group.id} ${wang.group.name ?? ""}`) || ts.tileMeta?.[wang.table[15]!]?.passage === "solid";
      const painted = paintCellsWithWang(map, wang.table, variants, cells, blocks);
      return { painted, ok: true };
    }
    const ids = tg.tileIds;
    const is4x4 = ids.length === 16;
    const variants = ids.length === 1 ? siblingVariantTiles(ts, tg) : ids;
    const blocks = tg.role === "water" || ts.tileMeta?.[ids[0]!]?.passage === "solid";
    for (const c of cells) {
      const idx = c.y * map.width + c.x;
      let tile: number;
      if (is4x4) {
        tile = ids[(c.y % 4) * 4 + (c.x % 4)]!;
      } else if (variants.length > 1 && ids.length === 1) {
        const h = spatialHash(c.x, c.y) % 100;
        tile = h < 72 ? variants[0]! : variants[1 + (h % (variants.length - 1))]!;
      } else if (variants.length > 1) {
        tile = variants[spatialHash(c.x, c.y) % variants.length]!;
      } else {
        tile = ids[0]!;
      }
      map.lowerTiles[idx] = tile;
      if (blocks) map.upperTiles[idx] = -1;
    }
    const view = autotileLayerView(map, 1);
    for (const other of autotileGroupsForTileset(ts)) {
      if (other.layer === "upper") continue;
      shapeAutotileGroupAround(view, other, cells);
    }
    return { painted: variants, ok: true };
  }

  if (fallback) {
    try {
      fallback();
      return { painted: [], ok: true };
    } catch (err) {
      return { painted: [], ok: false, error: err instanceof Error ? err.message : String(err) };
    }
  }
  return { painted: [], ok: false, error: `unknown material "${material}" for chipset ${ts.id}` };
}

/** 칩셋의 야외 재료 목록(카탈로그·예시 생성 공용). */
function catalogMaterials(ts: TilesetDef): {
  readonly autotiles: readonly { id: string; name: string; tag: string }[];
  readonly groundGroups: readonly { id: string; name: string; tag: string }[];
} {
  const ags = autotileGroupsForTileset(ts);
  const agIds = new Set(ags.map((g) => g.id.toLowerCase()));
  const autotiles: { id: string; name: string; tag: string }[] = [];
  for (const g of ags) {
    const low = `${g.id} ${g.name ?? ""}`.toLowerCase();
    if (low.includes("wall-ship") || low.includes("wall-tavern") || low.includes("wall-hut") || low.includes("wall-cave") || low.includes("ceiling")) continue;
    const isUpper = g.layer === "upper";
    const isWater = !isUpper && hasWaterToken(low) && !g.id.includes("ice");
    const tag = isUpper ? "upper wall/fence" : isWater ? "water, blocked" : "autotile";
    const shortName = (g.name ?? g.id).slice(0, 64);
    autotiles.push({ id: g.id, name: shortName, tag });
  }
  const groundGroups: { id: string; name: string; tag: string }[] = [];
  const seenNames = new Set<string>();
  for (const g of ts.tileGroups ?? []) {
    if (g.role === "wall" || g.role === "prop" || g.role === "building") continue;
    if (!g.tileIds.length) continue;
    const tail = g.id.includes(":") ? g.id.slice(g.id.indexOf(":") + 1).toLowerCase() : g.id.toLowerCase();
    if (agIds.has(tail) || agIds.has(g.id.toLowerCase())) continue;
    const low = `${g.id} ${g.name ?? ""}`.toLowerCase();
    if (low.includes("ogv2-f180") || low.includes("실내") || low.includes("천장") || low.includes("-ceil") || low.includes("ceiling") || low.includes("-floor-") || low.includes("dungeon_gap") || low.includes("dungeon_theme") || low.includes("edge") || low.includes("가장자리") || low.includes("모서리") || low.includes("변주") || low.includes("marking") || low.includes("shadow") || low.includes("decals")) continue;
    if (g.id.endsWith("-b") || g.id.endsWith("-c") || g.id.endsWith("-d")) continue;
    const shortName = (g.name ?? g.id).slice(0, 56);
    if (seenNames.has(shortName)) continue;
    seenNames.add(shortName);
    const isWang = Boolean(wangMaskTable(ts, g));
    const isWater = g.role === "water" || (isWang && hasWaterToken(`${g.id} ${g.name ?? ""}`));
    const tag = isWater ? "water, blocked" : isWang ? "wang autotile" : g.tileIds.length === 16 ? "4x4 terrain" : "ground";
    groundGroups.push({ id: g.id, name: shortName, tag });
    if (groundGroups.length >= 16) break;
  }
  return { autotiles: autotiles.slice(0, 20), groundGroups };
}

/** 칩셋의 야외 재료·오토타일·키트 카탈로그(영어 안내 + 정확한 id·크기·문 좌표). */
export function villageCanvasCatalog(ts: TilesetDef): string {
  if (ts.id === "joseon_baram") return joseonCanvasCatalog(ts);
  if (ts.id === "beodeul_city") return beodeulCanvasCatalog(ts);
  return genericCanvasCatalog(ts);
}

function shortKitName(k: StructureKitDef): string {
  return String(k.name ?? k.id).replaceAll("\n", " ").trim().slice(0, 32);
}

function fmtKit(k: StructureKitDef): string {
  const ent = entrancePartOf(k);
  const d = ent
    ? ` door(${ent.dx},${entranceStepDy(k, ent)})`
    : isSignatureBuildingKit(k.id)
      ? ` front(${Math.floor(k.width / 2)},${k.height})`
      : "";
  return `${k.id}(${k.width}x${k.height}${d} · ${shortKitName(k)})`;
}

function isRetiredKit(k: StructureKitDef): boolean {
  return Boolean((k as { ai?: { supersededBy?: string } }).ai?.supersededBy);
}

function genericCanvasCatalog(ts: TilesetDef): string {
  const { autotiles, groundGroups } = catalogMaterials(ts);
  const isUrban = URBAN_CHIPSETS.has(ts.id);
  const outdoorKits = (ts.structureKits ?? []).filter((k) => !isIndoorKit(k) && !isRetiredKit(k) && k.width > 0 && k.height > 0);
  const withDoor = outdoorKits.filter((k) => !!entrancePartOf(k));
  const majorBlds = withDoor
    .filter((k) => k.width * k.height >= 24 || k.id.includes("-bgen-"))
    .sort((a, b) => (Number(b.id.includes("-bgen-")) - Number(a.id.includes("-bgen-"))) || ((b.width * b.height) - (a.width * a.height)))
    .slice(0, 28);
  const majorSet = new Set(majorBlds.map((k) => k.id));
  const smallBlds = withDoor.filter((k) => !majorSet.has(k.id)).slice(0, 32);
  const doorSet = new Set(withDoor.map((k) => k.id));
  const nonDoor = outdoorKits.filter((k) => !doorSet.has(k.id));

  const taken = new Set<string>();
  const take = (pred: (k: StructureKitDef) => boolean, limit: number): StructureKitDef[] => {
    const picked: StructureKitDef[] = [];
    for (const k of nonDoor) {
      if (taken.has(k.id) || !pred(k)) continue;
      taken.add(k.id);
      picked.push(k);
      if (picked.length >= limit) break;
    }
    return picked;
  };
  const keyText = (k: StructureKitDef) => `${k.id} ${k.name ?? ""}`;

  const bridges = take((k) => hasToken(keyText(k), BRIDGE_KIT_TOKENS), 14);
  const signsAndLights = take((k) => hasToken(keyText(k), NEON_SIGN_TOKENS), 28);
  const vehicles = take((k) => hasToken(keyText(k), VEHICLE_KIT_TOKENS), 16);
  const streetLife = take((k) => hasToken(keyText(k), STREET_LIFE_TOKENS), 24);
  const walls = take((k) => hasToken(keyText(k), WALL_KIT_TOKENS), 12);
  const nature = take((k) => hasToken(keyText(k), NATURE_KIT_TOKENS), 22);
  const props = take(() => true, 16);

  const sampleRoad = autotiles.find((m) => m.tag === "autotile" && hasToken(`${m.id} ${m.name}`, ROAD_TOKENS))?.id
    ?? autotiles.find((m) => m.tag === "autotile")?.id
    ?? groundGroups.find((m) => m.tag !== "water, blocked" && hasToken(`${m.id} ${m.name}`, ROAD_TOKENS))?.id
    ?? groundGroups[0]?.id
    ?? "";
  const sampleWater = autotiles.find((m) => m.tag === "water, blocked")?.id
    ?? groundGroups.find((m) => m.tag === "water, blocked")?.id;
  const sampleBld = smallBlds[0] ?? majorBlds[0];
  const sampleMajor = majorBlds[0];
  const sampleSmall2 = smallBlds[1] ?? smallBlds[0];
  const sampleOverhead = bridges.find((k) => k.id.includes("over-") || k.id.includes("arch")) ?? bridges[0];
  const sampleSign = signsAndLights[0];
  const sampleProp = nature[0] ?? streetLife[0] ?? props[0];

  const exampleObj: Record<string, unknown> = isUrban
    ? {
        tilesetId: ts.id,
        width: 50,
        height: 38,
        surfaces: [
          ...(sampleRoad
            ? [{
                material: sampleRoad,
                rects: [
                  { x: 0, y: 0, w: 30, h: 15 },
                  { x: 34, y: 0, w: 16, h: 24 },
                ],
              }]
            : []),
        ],
        buildings: [
          ...(sampleMajor ? [{ kitId: sampleMajor.id, x: 2, y: Math.max(1, 13 - sampleMajor.height), label: shortKitName(sampleMajor) }] : []),
          ...(sampleBld ? [{ kitId: sampleBld.id, x: 35, y: Math.max(1, 12 - sampleBld.height), label: shortKitName(sampleBld) }] : []),
          ...(sampleSmall2 ? [{ kitId: sampleSmall2.id, x: 2 + (sampleMajor?.width ?? 10) + 1, y: Math.max(1, 13 - sampleSmall2.height), label: shortKitName(sampleSmall2) }] : []),
        ],
        stamps: [
          ...(sampleOverhead ? [{ kitId: sampleOverhead.id, x: 30, y: 14 }] : []),
          ...(sampleSign ? [{ kitId: sampleSign.id, x: 18, y: 16 }] : []),
        ],
      }
    : {
        tilesetId: ts.id,
        width: 48,
        height: 38,
        surfaces: [
          ...(sampleWater ? [{ material: sampleWater, ellipses: [{ x: 32, y: 6, w: 10, h: 7 }] }] : []),
          ...(sampleRoad ? [{ material: sampleRoad, paths: [{ points: [{ x: 0, y: 20 }, { x: 24, y: 18 }, { x: 47, y: 21 }], width: 3 }], ellipses: [{ x: 18, y: 14, w: 10, h: 8 }] }] : []),
        ],
        buildings: sampleBld ? [{ kitId: sampleBld.id, x: 12, y: Math.max(2, 18 - sampleBld.height), label: shortKitName(sampleBld) }] : [],
        ...(sampleProp ? { stamps: [{ kitId: sampleProp.id, x: 4, y: 24 }] } : {}),
      };

  const lines: string[] = [
    isUrban
      ? `# Dense Urban Streetscape Canvas Catalog (chipset ${ts.id}, 16px cells) — direct LLM authoring`
      : `# Outdoor Village Canvas Catalog (chipset ${ts.id}, 16px cells) — direct LLM authoring`,
    isUrban
      ? "Build a DENSE, WALL-TO-WALL CITY DISTRICT — NOT a sparse village with wavy blobs and empty tarmac voids! Pack 10–18 buildings shoulder-to-shoulder (0–1 tile gap along blocks; combine wide 10–16 tile 2-row/3-row/arcade/megacorp blocks with narrow 5–8 tile alley shops) on crisp orthogonal sidewalk `rects` framing tight 2–4 tile alleys and 4–6 tile avenues (~45–60% building coverage). Layer rich vertical & street-level density: overhead neon cables/holo-ribbons/pipe-arches spanning across streets & alleys (walkable underneath, auto-layered on layer 4), glowing wet-road neon reflections & mirror puddles, standees, lanterns, streetlamps, vending/gachapon/arcade banks, yatai stalls + tables, and vehicles in road lanes. Vary the urban macro layout (Kowloon back-alley canyon, megacorp boulevard + cross-arcade, canal waterfront + twin bridges, stepped terraced shopping district, transit hub + subway plaza) so every district is genuinely distinct."
      : "Design a genuinely distinct outdoor map tailored to the user's request — DO NOT fall back to a generic centered box + straight vertical main road! Vary the road topology (diagonal avenues, winding riverbanks, split plazas, hillside terraces, alleys, waterfronts, walled compounds, cul-de-sacs), building clusters, focal landmarks, and natural framing.",
    "",
    "## 1. Ground & Autotile Materials (pass exact `id` in surfaces[].material or baseMaterial)",
    ...(autotiles.length ? autotiles.map((m) => `- \`${m.id}\` (${m.tag}) — ${m.name}`) : []),
    ...(groundGroups.length ? groundGroups.map((m) => `- \`${m.id}\` (${m.tag}) — ${m.name}`) : []),
    "",
    "## 2. Buildings & Landmarks — kitId(WxH door(dx,dy)); door front = (x+dx, y+H) must touch walkable road/sidewalk",
    ...(majorBlds.length ? [`- Major / Row Blocks / Landmarks: ${majorBlds.map(fmtKit).join(", ")}`] : []),
    ...(smallBlds.length ? [`- Shops / Houses / Corner Blocks: ${smallBlds.map(fmtKit).join(", ")}`] : []),
    "",
    "## 3. Overheads, Signs/Lighting/Decals, Vehicles, Stalls, Walls & Nature (kitId for bridges[] / wallRings[] / stamps[])",
    ...(bridges.length ? [`- Bridges / Overheads / Arches (walkable underneath!): ${bridges.map(fmtKit).join(", ")}`] : []),
    ...(signsAndLights.length ? [`- Signs / Neon / Lanterns / Streetlamps / Wet Reflections & Decals: ${signsAndLights.map(fmtKit).join(", ")}`] : []),
    ...(vehicles.length ? [`- Vehicles / Transit: ${vehicles.map(fmtKit).join(", ")}`] : []),
    ...(streetLife.length ? [`- Stalls / Seating / Kiosks / Street Life: ${streetLife.map(fmtKit).join(", ")}`] : []),
    ...(walls.length ? [`- Walls / Fences / Barriers: ${walls.map(fmtKit).join(", ")}`] : []),
    ...(nature.length ? [`- Trees / Planters / Rocks / Nature: ${nature.map(fmtKit).join(", ")}`] : []),
    ...(props.length ? [`- Other Props: ${props.map(fmtKit).join(", ")}`] : []),
    "",
    "## 4. Layout Rules (validated automatically)",
    isUrban
      ? "- Use crisp orthogonal `rects` for city sidewalk blocks, straight/stepped avenues, tight 2–4 tile cross-alleys, and recessed plazas; reserve `paths`/`ellipses` for canals or accent plazas — avoid wavy rural blobs or empty black voids."
      : "- Use multi-point stepped/curving `paths` (`width: 2–3`, gentle lateral jogs — NOT rigid straight crossbars!) and `ellipses` (ponds, plazas, groves, yards) alongside `rects` so the map feels handcrafted, not boxy.",
    isUrban
      ? "- Pack buildings tightly along both sides of streets & alleys (0–1 tile side gaps between facades, 10–18 buildings total) and dress streets richly with overhead cables/ribbons, wet reflections, standees, lamps, stalls, and vehicles (stamps auto-layer onto layer 4 without erasing decals/roofs beneath)."
      : "- Cluster buildings tightly along streets/squares (0–2 tile side gaps, staggered 3/4 depth rows — the engine auto Y-sorts buildings north-to-south and composites front roofs onto Layer 4 cleanly) and frame road corners & plazas with lanterns, trees, stalls, carts, benches, or rocks.",
    "- Never overlap solid building walls or place dry buildings on water (put bridges, piers, and ships/boats in `bridges[]` or `stamps[]` — water-borne kits are protected automatically). Every building's door front `(x+dx, y+H)` must touch walkable ground/road and be reachable on foot from a map-edge road.",
    "- Once `make_place` succeeds with 0 errors, DO NOT run `fill_region`, `tile_erase`, or `repair_terrain` to repaint floors — autotile seams and structure registrations are finalized automatically!",
    `- JSON shape example for ${ts.id}: ${JSON.stringify(exampleObj)}`,
  ];
  return lines.join("\n");
}

function beodeulCanvasCatalog(ts: TilesetDef): string {
  const byId = kitsOfTileset(ts);
  const fmt = (ids: readonly string[]) =>
    ids
      .map((id) => {
        const k = byId.get(id);
        if (!k || isRetiredKit(k)) return undefined;
        return fmtKit(k);
      })
      .filter(Boolean)
      .join(", ");

  const sampleJson = JSON.stringify({
    tilesetId: "beodeul_city",
    width: 62,
    height: 50,
    baseMaterial: "beodeul_grass",
    surfaces: [
      {
        material: "beodeul_sand_autotile",
        paths: [
          { points: [{ x: 11, y: 24 }, { x: 11, y: 35 }, { x: 14, y: 37 }, { x: 29, y: 37 }], width: 2 },
          { points: [{ x: 46, y: 24 }, { x: 46, y: 15 }, { x: 51, y: 14 }], width: 2 },
        ],
      },
      { material: "beodeul_plaza_autotile", rects: [{ x: 22, y: 20, w: 17, h: 8 }, { x: 24, y: 18, w: 13, h: 2 }] },
      {
        material: "beodeul_road_autotile",
        paths: [
          { points: [{ x: 30, y: 49 }, { x: 30, y: 37 }, { x: 29, y: 35 }, { x: 29, y: 27 }], width: 2 },
          { points: [{ x: 4, y: 24 }, { x: 14, y: 24 }, { x: 16, y: 23 }, { x: 23, y: 23 }], width: 2 },
          { points: [{ x: 38, y: 24 }, { x: 47, y: 24 }, { x: 49, y: 25 }, { x: 57, y: 25 }], width: 2 },
        ],
      },
    ],
    wallRings: [{ x: 2, y: 2, w: 58, h: 46, gate: { x: 29 } }],
    buildings: [
      { kitId: "bd-bgen-royal-terrace-palace", x: 21, y: 9, label: "왕궁" },
      { kitId: "bd-house-mk-town-hall", x: 44, y: 11, label: "시청사" },
      { kitId: "bd-house-rv-r8-07", x: 5, y: 27, label: "돌벽 연립집" },
      { kitId: "bd-house-rv-r7-08", x: 11, y: 26, label: "쌍박공 상가" },
      { kitId: "bd-house-mk-jetty-house", x: 20, y: 29, label: "돌출 2층집" },
      { kitId: "bd-house-mk-merchant-house", x: 34, y: 28, label: "상인 저택" },
      { kitId: "bd-house-mk-bakery", x: 41, y: 30, label: "빵집" },
      { kitId: "bd-house-h106_1", x: 47, y: 27, label: "살림집" },
    ],
    stamps: [
      { kitId: "bd-capital-fountain", x: 29, y: 22 },
      { kitId: "bd-prop-stall_cheese_meat", x: 23, y: 21 },
      { kitId: "bd-prop-stall_herb_flower", x: 35, y: 21 },
      { kitId: "bd-garden-formal", x: 8, y: 12 },
      { kitId: "bd-prop-hedge", x: 22, y: 27 },
      { kitId: "bd-capital-lamp", x: 27, y: 25 },
      { kitId: "bd-capital-lamp", x: 33, y: 25 },
    ],
  });

  return [
    "# Medieval Fantasy Village, Town & Grand City Canvas Catalog (chipset beodeul_city, 16px cells) — direct LLM authoring",
    "Design a DENSE, COHESIVE, HANDCRAFTED medieval fantasy settlement tailored to the user's request! Right-size the canvas so buildings pack tightly with ZERO empty wasteland: **rural/riverside/farm/forest villages `44×34–52×40`** (8–14 cottages/farmhouses/mills + fields/rivers/bridges), **large walled capitals / port trade cities `56×44–64×50`** (16–24 buildings — DO NOT oversize to `76×56` with sparse scattered kits!).",
    "",
    "## 1. Organic Ground, Road & Plaza Blending (NEVER make rigid rectangular Lego slabs!)",
    "- **Living Town Ground (`beodeul_grass`)**: default base — engine auto-dresses open grass/earth with look-matched grass grain, organic 1–2 tile road shoulders/verges, roadside wildflowers/pebbles/bushes, tree stands, and foundations! **KEEP living green gardens, courtyard lawns, tree pockets & hedges woven between building rows even inside walled capitals** — NEVER flood 100% of an entire city or open harbour with one giant flat stone rectangle!",
    "- **Curbed Focal Plazas & Harbour Quays (`beodeul_plaza_autotile`, alias `beodeul_stone_court`)**: 4×4 varied flagstones with rounded 47-blob curbed edges! Use ONLY for genuine gathering squares (royal forecourt, cathedral parvis, market plaza `12×7–18×9`, village well square `6×5–9×6`, and the harbour stone wharf strip along the water) — compose stepped/chamfered shapes (e.g. a main rect + narrower stepped apron) rather than one huge monotonous box! Do NOT pave empty residential backyards or hillsides!",
    "- **Stepped Medieval Stone Avenues (`beodeul_road_autotile`, width `2`)**: curbed stone streets that seamlessly open into `beodeul_plaza_autotile` squares! **Use `width: 2` (NOT chunky `width: 3–4` highways!) and multi-point stepped/gently-jogging paths** (`1–2` tile lateral jogs around blocks/corners) so avenues read like authentic medieval streets instead of rigid T-shaped rectangular bars! Let `beodeul_road_autotile` border `beodeul_grass` yards/gardens (where its full 3D curb + organic grass verge & roadside shrubs/flowers shine) and merge cleanly into focal `beodeul_plaza_autotile` squares — AVOID slashing bright `beodeul_road_autotile` stripes across giant contrasting stone slabs!",
    "- **Organic Wavy Dirt/Sand Lanes & Rural Trails (`beodeul_sand_autotile`, width `2`)**: feathered wavy-edged earthen lane that blends organically into every biome ground! **ALWAYS use `beodeul_sand_autotile`** for rural/riverside village lanes, outer countryside exits, hillside trails, residential back-alleys, smithy/service yards, and coastal fringes (and list `beodeul_sand_autotile` BEFORE `beodeul_road_autotile`/`beodeul_plaza_autotile` in `surfaces[]` so side dirt alleys cleanly meet stone avenues without cutting across them!) — NEVER poke a blunt straight `beodeul_road_autotile` concrete slab out into empty rural grass/dirt!",
    "- **Water / Harbour / River / Canal (`beodeul_canal_lake_47`, blocked unless bridged)**: ONLY use this water material! Engine auto-renders crisp 3/4 stone quay embankment walls wherever it borders `beodeul_plaza_autotile`/`beodeul_road_autotile`, organic rounded grassy banks wherever it borders `beodeul_grass`, and 3-band shimmering water depth!",
    "- **Rural Farmland & Fields**: `farmland` (tilled brown crop fields), `farmland_watered` (dark watered furrows), `beodeul_farm_lane` (farm dirt path) — dress fields with `bd-c-wheat-patch`, `bd-pick-riverside-mill-haystack`, `bd-pick-riverside-mill-scarecrow`, `bd-pick-riverside-mill-wheat-stooks-a/b`, and paddock rails!",
    "- **STRICT PALETTE DISCIPLINE**: Use ONLY the materials above! Do NOT mix random unlooked biome floors (no `elven_marble`, `golden_cobble`, `forest_humus`, `grass_moss`, `yard_dirt`, `water_deep_sea`).",
    "",
    "## 2. Official 3/4 Stone Town Walls (`wallRings`) — for Walled Capitals & Citadel Cities",
    "- Pass `wallRings: [{ x, y, w, h, gate: { x } }]` (no wallKitH/material needed!). Code automatically builds official 3/4 medieval ashlar stone walls with battlements, 4 corner watchtowers, mid-wall watchtowers, north parapet stairs, a 4×8 arched south gatehouse (2-tile walkable tunnel at `gate.x..gate.x+1`), and automatic north/west/east postern gates wherever your `beodeul_road_autotile` avenues cross those walls!",
    "- Exact wall safe bounds: for a walled capital use `width: 62, height: 50` and `wallRings: [{ x: 2, y: 2, w: 58, h: 46, gate: { x: 30 } }]` → safe interior is `x = 4..57`, `y = 8..40` (**33 full rows**: e.g. north landmarks `y=9..21`, central plaza/avenue `y=22..26`, south townhouse rows `y=27..39`, south inner street `y=40`!). In general, keep EVERY building inside `x + 2 .. x + w - 3` and `y + 6 .. y + h - 8` (`b.y + b.h <= y + h - 7`).",
    "",
    "## 3. Grand `building-gen` Compounds & Stone/Blue-Slate Civic Landmarks — pick 3–5 focal landmarks! (100% Unified Hand-Pixelled Medieval Style)",
    `- Brand-New Modular Grand Compounds (\`bd-bgen-*\`): ${fmt([
      "bd-bgen-royal-terrace-palace",
      "bd-bgen-twin-spire-cathedral",
      "bd-bgen-harbour-bastion-citadel",
      "bd-bgen-royal-academy-cloister",
      "bd-bgen-grand-arcade-market-hall",
      "bd-bgen-harbour-customs-skybridge",
      "bd-bgen-coaching-inn-courtyard",
      "bd-bgen-guild-canopy-forge-hall",
      "bd-bgen-clocktower-city-hall",
      "bd-bgen-grand-library-rotunda",
      "bd-bgen-alchemist-apothecary-lodge",
      "bd-bgen-blacksmith-foundry-courtyard",
    ])}`,
    `- Medieval Kingdom Stone & Blue-Slate Halls, Castles, Churches & Manors (\`bd-house-mk-*\` / \`bd-house-rv-*\` / \`bd-bld-ref-*\`): ${fmt([
      "bd-house-mk-town-hall",
      "bd-house-mk-great-hall",
      "bd-house-mk-chapel",
      "bd-house-mk-manor",
      "bd-house-mk-barracks",
      "bd-house-mk-market-hall",
      "bd-house-mk-wizard-tower",
      "bd-house-rv-r2-09",
      "bd-house-rv-r3-07",
      "bd-house-rv-r6-10",
      "bd-bld-ref-keep-a",
      "bd-bld-ref-gatehall-a",
      "bd-bld-ref-cathedral-a",
      "bd-bld-ref-tavern-a",
      "bd-bld-ref-tavern-b",
      "bd-bld-ref-guildhall-a",
      "bd-manor-tower",
      "bd-manor-timber",
    ])}`,
    "",
    "## 4. Modern Medieval Kingdom Houses (`bd-house-mk-*`), Human-Approved Multi-Story Rowhouses (`bd-house-rv-*`) & Remastered House-Set Townhouses (`beodeulHouseSets`)",
    `- Medieval Kingdom Houses, Inns, Shops & Harbour Warehouses (\`bd-house-mk-*\`, auto-shadow & foundation; \`warehouse/tower-house/manor/chapel/granary-mill\` also auto-skin in project's \`beodeulHouseSets\`!): ${fmt([
      "bd-house-mk-inn",
      "bd-house-mk-cross-house",
      "bd-house-mk-tower-house",
      "bd-house-mk-thouse",
      "bd-house-mk-merchant-house",
      "bd-house-mk-jetty-house",
      "bd-house-mk-bakery",
      "bd-house-mk-smithy",
      "bd-house-mk-warehouse",
      "bd-house-mk-granary-mill",
      "bd-house-mk-tithe-barn",
      "bd-house-mk-l-farmhouse",
      "bd-house-mk-longhouse",
      "bd-house-mk-gable-cottage",
      "bd-house-mk-cottage",
      "bd-house-mk-lighthouse",
    ])}`,
    `- Human-Approved Multi-Story Slate Mansards, Twin-Gable Rowhouses, Inns & Stone Shops (\`bd-house-rv-*\`, auto-shadow & foundation): ${fmt([
      "bd-house-rv-r6-02",
      "bd-house-rv-r7-09",
      "bd-house-rv-r7-08",
      "bd-house-rv-r9-05",
      "bd-house-rv-r9-14",
      "bd-house-rv-r6-08",
      "bd-house-rv-r9-16",
      "bd-house-rv-r9-06",
      "bd-house-rv-r3-02",
      "bd-house-rv-r3-06",
      "bd-house-rv-r3-08",
      "bd-house-rv-r3-10",
      "bd-house-rv-r6-03",
      "bd-house-rv-r6-09",
      "bd-house-rv-r6-05",
      "bd-house-rv-r3-05",
      "bd-house-rv-r2-03",
      "bd-house-rv-r3-03",
      "bd-house-rv-r3-04",
      "bd-house-rv-r8-07",
      "bd-house-rv-r8-06",
      "bd-house-rv-r9-15",
      "bd-house-rv-r6-01",
      "bd-house-rv-r10-04",
    ])}`,
    `- Remastered House-Set Townhouses & Fantasy Specialty Guilds (auto-styled in project's \`beodeulHouseSets\` white-slate / stone-thatch / dark-timber / terracotta-brick skin — great for compact flush row-filling!): ${fmt([
      "bd-house-inn",
      "bd-house-h106_1",
      "bd-house-h107_1",
      "bd-house-h116_1",
      "bd-house-h123_1",
      "bd-house-h131_0",
      "bd-house-h119_0",
      "bd-house-h112_0",
      "bd-house-h104_1",
      "bd-house-h122_0",
      "bd-house-h103_0",
      "bd-house-h134_0",
      "bd-v5-bld-frontier-inn",
      "bd-v5-bld-mercenary-guild",
      "bd-v5-bld-witch-atelier",
      "bd-v5-bld-mage-sanctum-tower",
      "bd-v6-bld-magic-association-hq",
      "bd-v6-bld-noble-ballroom-hall",
    ])}`,
    "",
    "## 5. Bridges, Harbour, Rural/Farm/River, Market Stalls, Royal Plaza & Foliage (`bridges[]` / `stamps[]`)",
    `- Bridges & Piers (ALWAYS place in \`bridges[]\` over water — auto-registered & protected!): ${fmt(["bd-bridge-arch", "bd-v5-bridge-stone-ew", "bd-pick-riverside-mill-plank-footbridge", "bd-v5-bridge-rope-ns", "bd-v5-wooden-jetty-pier"])} (bd-bridge-arch 4×5, bd-v5-bridge-stone-ew 4×3 & bd-pick-riverside-mill-plank-footbridge 5×4 cross N-S rivers/canals width 3–4 E-W; bd-v5-wooden-jetty-pier 3×2: place \`y\` on the last row of your stone quay so row \`y\` touches the wharf and row \`y+1\` extends into harbour water!)`,
    `- Harbour Ships, Boats & Dockyard (water-borne ships/boats/buoys in \`stamps[]\` are auto-registered & safe over water!): ${fmt(["bd-v4-norse-longship-prow", "bd-v4-boat-bobbing", "bd-obj-canal-barge", "bd-obj-boat-on-rollers", "bd-v5-continent-dock-crane", "bd-obj-dock-crane", "bd-prop-mooring_bollard", "bd-prop-anchor_display", "bd-prop-net_rack", "bd-prop-fish_crates", "bd-obj-harbour-light", "bd-obj-buoy"])} (for trade ports, berth 1–2 large ships \`bd-v4-norse-longship-prow\` 4×5 directly in the harbour water beside your piers & cranes — not just tiny boats!)`,
    `- Rural, Riverside Mill, Farm & Forest Hamlet Kits (buildings + props): ${fmt(["bd-house-mill1", "bd-bld-ref-plankfarm-a", "bd-out-cabin", "bd-out-cabin-small", "bd-v4-waterwheel-mill", "bd-pick-riverside-mill-waterwheel", "bd-pick-riverside-mill-sluice-gate", "bd-c-wheat-patch", "bd-pick-riverside-mill-haystack", "bd-pick-riverside-mill-wheat-stooks-a", "bd-pick-riverside-mill-wheat-stooks-b", "bd-pick-riverside-mill-scarecrow", "bd-pick-riverside-mill-flour-cart", "bd-pick-riverside-mill-laundry-line", "bd-pick-riverside-mill-millstones", "bd-obj-well-pump", "bd-obj-well-sweep", "bd-obj-paddock-rail", "bd-obj-paddock-gate", "bd-obj-picket-fence", "bd-out-woodpile", "bd-v4-campfire-kettle"])}`,
    `- Market Stalls, Carts & Trade Goods: ${fmt(["bd-prop-stall_cheese_meat", "bd-prop-stall_jug_bottle", "bd-prop-stall_herb_flower", "bd-prop-stall_veg", "bd-obj-bread-stall", "bd-obj-spice-stall", "bd-prop-flower_cart", "bd-prop-veg_cart", "bd-obj-loaded-wagon", "bd-prop-table_mugs", "bd-prop-parasol_table", "bd-prop-goods_pile", "bd-obj-barrel-pyramid"])}`,
    `- Royal Plaza, Gardens & Civic Props: ${fmt(["bd-capital-fountain", "bd-garden-formal", "bd-prop-statue_sage", "bd-prop-column_monument", "bd-prop-well_roofed", "bd-capital-banner-pole", "bd-capital-lamp-double", "bd-capital-lamp", "bd-prop-bench_wood", "bd-obj-bench-stone", "bd-obj-lion-statue", "bd-prop-flowerbed", "bd-obj-rose-arch"])}`,
    `- Trees & Hedges (auto-styled in project tree stand): ${fmt(["bd-tree-d43edd", "bd-tree-5844f6", "bd-tree-1a786c", "bd-tree-d61d7e", "bd-tree-03a8f7", "bd-tree-3e8732", "bd-tree-f4f319", "bd-prop-tree_planter", "bd-prop-hedge", "bd-mpart-cypress-tub"])}`,
    "",
    "## 6. Layout Rules (Cohesive Medieval Art Style, Flush Terraced Rows & Clean 3/4 Depth Stacking!)",
    "- **100% Unified Medieval Style**: Use ONLY the hand-pixelled medieval kits listed above (`bd-bgen-*`, `bd-house-mk-*`, `bd-house-rv-*`, `bd-bld-ref-*`, `bd-manor-*`, `beodeulHouseSets` `bd-house-h*`, `bd-v5/v6-bld-*`). Do NOT fetch off-style decorative sprites or retired block kits!",
    "- **Tight Flush Row-Blocks & Staggered 3/4 Depth Stacking (16–24 buildings!)**: DO NOT scatter isolated houses 4–6 tiles apart like chess pieces! Pack townhouses **FLUSH side-by-side (`x2 = x1 + w1`, 0-tile gap)** along both sides of avenues to build continuous medieval streetscapes, and use **staggered 3/4 depth rows**: the engine automatically Y-sorts buildings back-to-front by baseline (`y + h`) and composites front-building upper roofs (1–2 rows) onto Layer 4 over rear-building backs/yards cleanly! Keep solid walls & every rear building's door front `(x + dx, y + h)` unobstructed on a street or alley.",
    "- **Dense lively plazas**: keep focal squares `12×8–16×10` and group 8–12 stalls tightly around a central fountain/well + carts, crates, benches, and double lamps so the market bustles!",
    "- **No post-build floor patchwork**: once `make_place` succeeds with 0 errors, DO NOT run `fill_region`, `move_region`, `tile_erase`, or `repair_terrain` to repaint floors — ground cover, stone quays, water depth, remastered house skins, and shadows/foundations are already finished automatically!",
    `- JSON syntax snippet: ${sampleJson}`,
  ].join("\n");
}

function joseonCanvasCatalog(ts: TilesetDef): string {
  const byId = kitsOfTileset(ts);
  const fmt = (ids: readonly string[]) =>
    ids
      .map((id) => {
        const k = byId.get(id);
        if (!k) return undefined;
        const ent = entrancePartOf(k);
        const d = ent ? ` door(${ent.dx},${ent.dy})` : "";
        return `${k.id}(${k.width}x${k.height}${d})`;
      })
      .filter(Boolean)
      .join(", ");

  return [
    "# Joseon Village Canvas Catalog (chipset joseon_baram, 16px cells)",
    "Design a genuinely distinct village matching the user's theme — DO NOT default to a generic green-grass + rectangular-grid crossroads! Mix terrains, curved paths, ellipses, L/U/courtyard hanok, multi-story inns, fortress walls, rocky cliffs, dark forests, ponds, docks or markets to fit the story.",
    "",
    "## 1. Ground & Autotile Materials (exact strings for surfaces[].material / baseMaterial)",
    "- Rural/Village: `조선 풀` (bright grass) · `조선 흙길 (4변형)` (dirt road) · `조선 마당 (4변형)` (courtyard dirt, blends w/ road) · `조선 모 논` (green rice paddy) · `조선 빈 논` (fallow paddy) · `조선 밭이랑` (tilled crops)",
    "- Capital/Palace: `국내성 석판 길` (stone avenue autotile) · `조선 판석` (stone paving) · `궁궐 마당` (palace court) · `국내성 해자·못 (푸른 물)` (blue fortress moat water)",
    "- Water: `조선 강·연못` (natural river/pond water, blocked unless bridged)",
    "- Mountain/Forest/Wilds: `사냥터 숲 바닥(낙엽)` (deep forest leaf floor — great for mountain/hermit villages!) · `사냥터 키 큰 풀·억새` (tall reeds/grass) · `사냥터 짐승길` (forest trail) · `사냥터 바위산 윗면` (rocky mountain mesa/cliff) · `사냥터 늪` (marsh/bog)",
    "- Expanded Baram Biomes (47-blob remastered): `숲속 화강암 돌길 (47-Blob)` (stone road on forest, zero green halo) · `숲속 계곡 강물 (47-Blob·애니)` (animated river on forest) · `극지방 설원 눈밭 (47-Blob)` · `극지방 빙판 (47-Blob)` · `용궁 해저 모래바닥 (47-Blob)` · `흉가·유령굴 저주받은 흙 (47-Blob)` · `해골굴·지하묘지 석판 (47-Blob)` · `화산·지옥굴 현무암 (47-Blob)`",
    "",
    "## 2. Buildings & Landmarks — kitId(WxH door(dx,dy)); door front = (x+dx, y+H) must touch road/yard",
    `- 4 Sinsu Shrines & Class Guilds (OGv2): ${fmt(["jb-ogv2-shrine-cheongryong", "jb-ogv2-shrine-baekho", "jb-ogv2-shrine-jujak", "jb-ogv2-shrine-hyeonmu", "jb-ogv2-guild-martial", "jb-ogv2-guild-arcane"])}`,
    `- Port, Mountain, Temple & Capital Landmarks (OGv2): ${fmt(["jb-ogv2-port-sailship", "jb-ogv2-port-pier", "jb-ogv2-port-beacon-tower", "jb-ogv2-port-fish-stall", "jb-ogv2-port-fish-rack", "jb-ogv2-port-net-stand", "jb-ogv2-mtn-shingle-hut", "jb-ogv2-mtn-post-stable", "jb-ogv2-mtn-charcoal-kiln", "jb-ogv2-mtn-herb-rack", "jb-ogv2-mtn-oxcart", "jb-ogv2-mtn-rope-bridge", "jb-ogv2-tpl-buddha-shrine", "jb-ogv2-tpl-iljumun", "jb-ogv2-tpl-bell-pavilion", "jb-ogv2-tpl-pagoda5", "jb-ogv2-tpl-lotus-lantern", "jb-ogv2-tpl-sacred-tree", "jb-ogv2-cap-apothecary", "jb-ogv2-cap-lantern-arch", "jb-ogv2-cap-mask-stage", "jb-ogv2-cap-palanquin", "jb-ogv2-cap-side-giwa", "jb-ogv2-cap-side-thatch"])}`,
    `- Baram Biomes & Hunting Dungeon Landmarks (OGv2): ${fmt(["jb-ogv2-biome-seonang-tree", "jb-ogv2-biome-haunted-house", "jb-ogv2-biome-bone-altar", "jb-ogv2-biome-ice-igloo", "jb-ogv2-biome-dragon-gate", "jb-ogv2-biome-dungeon-stairs"])}`,
    `- Commoner Thatch & Guilds: ${fmt(["jb-thatch_jumak", "jb-thatch_smithy", "jb-thatch_bangatgan", "jb-thatch_house_6", "jb-thatch_house_5", "jb-thatch_house_4", "jb-thatch_house_3", "jb-thatch_hut_2", "jb-thatch_porch_5", "jb-thatch_gotgan", "jb-thatch_maguan", "jb-wondumak"])}`,
    `- Noble Giwa & Offices: ${fmt(["jb-giwa_house_6", "jb-giwa_house_5", "jb-giwa_house_4", "jb-giwa_house_3", "jb-giwa_seodang", "jb-giwa_seowon", "jb-giwa_haengnang_7", "jb-giwa_numa", "jb-giwa_sadang", "jb-gwanah_7", "jb-gwanah_5", "jb-pavilion_5", "jb-pavilion_5g", "jb-nugak"])}`,
    `- L/U/Courtyard Hanok & Multi-Story Inns/Shops (great for varied silhouettes!): ${fmt(["jb-gn_l_giwa_6", "jb-gn_l_brown_5g", "jb-gn_l_teal_7", "jb-gn_l_thatch_5", "jb-gn_u_giwa_7", "jb-gn_u_brown_8g", "jb-gn_u_thatch_6", "jb-gn_g2_nugak_5", "jb-gn_g2_inn_6", "jb-gn_g3_nugak_4t", "jb-gn_g3_inn_7", "jb-gn_shop_smithy", "jb-gn_shop_butcher", "jb-gn_shop_cloth", "jb-gn_shop_armory"])}`,
    `- Fortress, Palace & Towers: ${fmt(["jb-gate_solseul", "jb-gate_4", "jb-gate_pyeong", "jb-fort_gate", "jb-gungnae_gate_great_8", "jb-gungnae_gate_small_6", "jb-palace_gate_4", "jb-palace_hall_5", "jb-palace_jeongak_a", "jb-tower_sulsa_5", "jb-gungnae_tower_corner_4", "jb-hongsalmun", "jb-deungrong_mun"])}`,
    "",
    "## 3. Bridges, Waterside, Market, Mountain & Rural Props",
    `- Bridges: ${fmt(["jb-bridge", "jb-gungnae_bridge_h5", "jb-gungnae_bridge_v5", "jb-gungnae_bridge_narrow_h", "jb-gungnae_bridge_narrow_v"])} (jb-bridge 5x4 spans N-S river width 3–4; rows y+1..y+2 = walkable E-W deck)`,
    `- Market & Town Life: ${fmt(["jb-market_stall", "jb-market_stall_thatch", "jb-market_stall_cloth", "jb-market_stall_pots", "jb-well", "jb-jars", "jb-jangdokdae", "jb-bench", "jb-pyeongsang", "jb-mat_peppers", "jb-firewood", "jb-stove_pot", "jb-lantern", "jb-flower_bed"])}`,
    `- Farms, Water & Rituals: ${fmt(["jb-waterwheel", "jb-yeonja_mill", "jb-dilbang", "jb-millstone", "jb-laundry", "jb-dock", "jb-boat", "jb-stepping_stones", "jb-bank_stairs", "jb-haystack", "jb-scarecrow", "jb-seonangdang", "jb-geumjul_altar", "jb-jangseung_m", "jb-jangseung_f", "jb-sotdae", "jb-stone_pagoda", "jb-stele"])}`,
    `- Mountain/Wilds/Camps: ${fmt(["jb-fld_cave_a", "jb-fld_cave_b", "jb-fld_boulder_mass", "jb-fld_rock_l_a", "jb-fld_rock_m_a", "jb-fld_rock_s_a", "jb-fld_tent_a", "jb-fld_tent_b", "jb-fld_campfire", "jb-fld_rack", "jb-fld_signpost", "jb-fld_ruin_pagoda", "jb-fld_grave_a", "jb-fld_tombstone", "jb-fld_dead_a", "jb-fld_log_a", "jb-fld_stump_a", "jb-fld_flowers_a"])}`,
    `- Trees & Foliage: ${fmt(["jb-zelkova_a", "jb-zelkova_b", "jb-zelkova_c", "jb-pine_a", "jb-pine_b", "jb-pine_c", "jb-palace_pine_a", "jb-persimmon_a", "jb-persimmon_b", "jb-willow", "jb-bamboo_grove", "jb-bamboo", "jb-bush_l_a", "jb-bush_a", "jb-bush_b", "jb-bush_s_a", "jb-small_z_a", "jb-small_p", "jb-reeds", "jb-rocks"])}`,
    `- Walls & Fences (or use wallRings): ${fmt(["jb-wall_h", "jb-wall_v", "jb-palace_wall_h", "jb-palace_wall_v", "jb-fort_wall_h", "jb-fence_h", "jb-toldam", "jb-dolmadam", "jb-sarip"])}`,
    "",
    "## 4. Layout Rules (validated automatically)",
    "- Use `paths` (curved roads/rivers) and `ellipses` (ponds/forest clearings/hills) alongside `rects` so the village feels organic, not boxy.",
    "- Never overlap buildings with each other or with water. Every building's door front `(x+dx, y+H)` must be reachable on foot from a map-edge road.",
    `- JSON shape: ${VILLAGE_CANVAS_FORMAT}`,
  ].join("\n");
}

function autoWallKitsFor(ts: TilesetDef): { h?: StructureKitDef; v?: StructureKitDef; upperAg?: AutotileGroup } {
  const kits = (ts.structureKits ?? []).filter((k) => !isIndoorKit(k));
  const candidates = kits.filter((k) => hasToken(k.id, ["wall", "fence", "palisade", "barrier", "hedge"]) && !k.id.includes("gate") && !k.id.includes("tower") && !k.id.includes("post"));
  const h = candidates.find((k) => k.id.endsWith("-h") || k.id.endsWith("_h")) ?? candidates.find((k) => !k.id.endsWith("-v") && !k.id.endsWith("_v") && k.width <= 3 && k.height <= 3);
  const v = candidates.find((k) => k.id.endsWith("-v") || k.id.endsWith("_v")) ?? h;
  const upperAg = autotileGroupsForTileset(ts).find((g) => g.layer === "upper" && hasToken(`${g.id} ${g.name ?? ""}`, ["wall", "fence", "hedge"]));
  return { h, v, upperAg };
}

interface StoneWallBand {
  readonly x0: number;
  readonly y0: number;
  readonly x1: number;
  readonly y1: number;
  readonly southTowerXs: readonly number[];
}

function hitsStoneWallBand(band: StoneWallBand, x: number, y: number, w: number, h: number): boolean {
  const bx1 = x + w - 1;
  const by1 = y + h - 1;
  // 북쪽 성벽 띠 (y0-2..y0+5), 남쪽 성벽·문루 띠 (y1-1..y1+6), 남쪽 망루 솟은 윗면(y1-2, tx..tx+2), 서·동 성벽 띠 (x0..x0+1, x1-1..x1)
  const overlapsRect = (ax0: number, ay0: number, ax1: number, ay1: number) =>
    x <= ax1 && bx1 >= ax0 && y <= ay1 && by1 >= ay0;
  if (
    overlapsRect(band.x0, band.y0 - 2, band.x1, band.y0 + 5)
    || overlapsRect(band.x0, band.y1 - 1, band.x1, band.y1 + 6)
    || overlapsRect(band.x0, band.y0, band.x0 + 1, band.y1 + 5)
    || overlapsRect(band.x1 - 1, band.y0, band.x1, band.y1 + 5)
  ) return true;
  for (const tx of band.southTowerXs) {
    if (overlapsRect(tx, band.y1 - 2, tx + 2, band.y1 - 1)) return true;
  }
  return false;
}

function stampWallRing(
  draft: Project,
  map: GameMap,
  ts: TilesetDef,
  kits: Map<string, StructureKitDef>,
  wr: CanvasWallRing,
  errors: string[],
  placedBuildings: { kitId: string; kit: StructureKitDef; x: number; y: number; label?: string }[],
  stoneWallBands: StoneWallBand[],
): number {
  const tilesetId = ts.id;
  const { x: rx, y: ry, w: rw, h: rh, gate } = wr;
  if (rw < 6 || rh < 6) {
    errors.push(`wallRing too small (${rx},${ry},${rw}x${rh}, min 6x6)`);
    return 0;
  }

  // 버들항(beodeul_city) 공식 3/4 중세 석조 성벽 조립기(흉벽·4모서리 망루·중간 망루·계단·아치 성문루·동서 쪽문 자동 개방)
  if (tilesetId === "beodeul_city" && townWallAvailable(ts) && !wr.material && !wr.wallKitH && !wr.wallKitV) {
    if (rw < 14 || rh < 16) {
      errors.push(`beodeul_city stone wallRing too small (${rx},${ry},${rw}x${rh}, min 14x16)`);
      return 0;
    }
    const W = map.width;
    const H = map.height;
    const x0 = Math.max(1, Math.min(W - 14, Math.floor(rx)));
    const x1 = Math.max(x0 + 12, Math.min(W - 2, Math.floor(rx + rw - 1)));
    const y0 = Math.max(2, Math.min(H - 16, Math.floor(ry)));
    const y1 = Math.max(y0 + 10, Math.min(H - 8, Math.floor(ry + rh - 6)));
    const roadAt = (x: number, y: number) =>
      x >= 0 && y >= 0 && x < W && y < H && isRoadOrYardTile(ts, map.lowerTiles[y * W + x] ?? -1);

    const gates: WallGate[] = [];
    // 남쪽 대문: 성벽 안팎을 지나는 주 도로 축을 우선 찾아 2칸 아치 통로(g.x..g.x+1)가 큰길과 정확히 일치하게 맞춘다.
    const southRoadRunNear = (targetX?: number): number => {
      let bestStart = -1, bestDist = 999, bestLen = 0;
      let runStart = -1, runLen = 0;
      const flush = () => {
        if (runStart < 0) return;
        const leftX = Math.max(x0 + 4, Math.min(x1 - 5, runLen >= 2 ? runStart : runStart));
        const dist = targetX !== undefined ? Math.abs(leftX - targetX) : 0;
        const better = targetX !== undefined
          ? (dist <= 4 && (dist < bestDist || (dist === bestDist && runLen > bestLen)))
          : (runLen > bestLen);
        if (better) { bestStart = leftX; bestDist = dist; bestLen = runLen; }
        runStart = -1; runLen = 0;
      };
      for (let x = x0 + 4; x <= x1 - 4; x++) {
        const hitRoad = roadAt(x, y1 - 2) || roadAt(x, y1 - 1) || roadAt(x, y1 + 5) || roadAt(x, y1 + 6);
        if (hitRoad) {
          if (runStart < 0) runStart = x;
          runLen++;
        } else {
          flush();
        }
      }
      flush();
      return bestStart;
    };
    if (gate) {
      const reqX = Math.max(x0 + 4, Math.min(x1 - 5, Math.floor(gate.x)));
      const aligned = roadAt(reqX, y1 - 2) && roadAt(reqX + 1, y1 - 2);
      const snapped = aligned ? reqX : southRoadRunNear(reqX);
      gates.push({ side: "S", x: snapped >= 0 ? snapped : reqX });
    } else {
      const snapped = southRoadRunNear();
      gates.push({ side: "S", x: snapped >= 0 ? snapped : Math.floor((x0 + x1) / 2) });
    }
    // 남문 아치 통로(g.x..g.x+1) 밑바닥이 안쪽·바깥쪽 큰길과 끊기지 않도록 길 바닥을 이어 둔다.
    {
      const sg = gates[0]!;
      let sampleRoad = -1;
      for (const py of [y1 - 3, y1 - 2, y1 + 6, y1 + 7]) {
        for (const px of [sg.x, sg.x + 1]) {
          if (roadAt(px, py)) { sampleRoad = map.lowerTiles[py * W + px]!; break; }
        }
        if (sampleRoad >= 0) break;
      }
      if (sampleRoad >= 0) {
        for (let py = Math.max(0, y1 - 2); py <= Math.min(H - 1, y1 + 6); py++) {
          for (const px of [sg.x, sg.x + 1]) {
            if (px >= 0 && px < W && !isWaterTile(ts, map.lowerTiles[py * W + px] ?? -1)) {
              map.lowerTiles[py * W + px] = sampleRoad;
            }
          }
        }
      }
    }
    // 북쪽 성문: 성벽 안팎(y0-1 과 y0+6)을 모두 가로지르는 길이 있으면 자동 개방
    {
      let runStart = -1, runLen = 0, bestStart = -1, bestLen = 0;
      for (let x = x0 + 5; x <= x1 - 6; x++) {
        if (roadAt(x, y0 - 1) && roadAt(x, y0 + 6)) {
          if (runStart < 0) runStart = x;
          runLen++;
          if (runLen > bestLen) { bestLen = runLen; bestStart = runStart; }
        } else {
          runStart = -1; runLen = 0;
        }
      }
      if (bestStart >= 0 && bestLen >= 1) {
        gates.push({ side: "N", x: Math.max(x0 + 4, Math.min(x1 - 5, bestStart + Math.floor((bestLen - 1) / 2))) });
      }
    }

    // 서·동쪽 쪽문(postern): 세로 성벽을 가로지르는 길이 있으면 측면당 1곳 자동 개방
    const gaps: WallGap[] = [];
    for (const [side, inX, outX] of [["W", x0 + 2, x0 - 1], ["E", x1 - 2, x1 + 1]] as const) {
      let runStart = -1, runLen = 0, bestStart = -1, bestLen = 0;
      for (let y = y0 + 9; y <= y1 - 4; y++) {
        if (roadAt(inX, y) && roadAt(outX, y)) {
          if (runStart < 0) runStart = y;
          runLen++;
          if (runLen > bestLen) { bestLen = runLen; bestStart = runStart; }
        } else {
          runStart = -1; runLen = 0;
        }
      }
      if (bestStart >= 0 && bestLen >= 1) {
        gaps.push({ side, y: bestStart, rows: Math.min(3, bestLen) });
      }
    }

    // 망루: 4모서리 망루 + 넓은 성벽(폭 30 이상)에는 중간 망루 2개씩(성문·모서리와 겹치지 않게)
    const towers: WallTower[] = [
      { side: "N", x: x0, corner: true },
      { side: "N", x: x1 - 2, corner: true },
      { side: "S", x: x0, corner: true },
      { side: "S", x: x1 - 2, corner: true },
    ];
    const span = x1 - x0;
    if (span >= 30) {
      const fracs = span >= 48 ? [0.27, 0.73] : [0.32, 0.68];
      for (const side of ["N", "S"] as const) {
        const sideGates = gates.filter((g) => g.side === side);
        for (const f of fracs) {
          const tx = Math.round(x0 + span * f) - 1;
          if (tx < x0 + 5 || tx > x1 - 7) continue;
          if (sideGates.some((g) => tx <= g.x + 3 && tx + 2 >= g.x - 1)) continue;
          towers.push({ side, x: tx });
        }
      }
    }

    // 북쪽 성벽 흉벽 계단 1개(망루·북문과 겹치지 않는 첫 자리)
    const stairs: number[] = [];
    const nGates = gates.filter((g) => g.side === "N");
    const nTowers = towers.filter((t) => t.side === "N");
    for (const sx of [x0 + 5, x1 - 8, Math.floor((x0 + x1) / 2) - 1]) {
      if (sx < x0 + 3 || sx + 3 > x1 - 2) continue;
      if (nGates.some((g) => sx <= g.x + 3 && sx + 3 >= g.x - 1)) continue;
      if (nTowers.some((t) => sx <= t.x + 3 && sx + 3 >= t.x)) continue;
      stairs.push(sx);
      break;
    }

    const plan: TownWallPlan = { x0, y0, x1, y1, gates, gaps, towers, stairs };
    stoneWallBands.push({ x0, y0, x1, y1, southTowerXs: towers.filter((t) => t.side === "S").map((t) => t.x) });
    return stampTownWall(map, plan, null);
  }

  // 비-조선 칩셋이거나 명시적 상층 울타리 오토타일(material) / wallKitH 지정 시 범용 경로
  if (tilesetId !== "joseon_baram" || wr.material || wr.wallKitH || wr.wallKitV) {
    const gateKitId = gate?.kitId ? normKitId(tilesetId, gate.kitId) : undefined;
    const gateKit = gateKitId ? kits.get(gateKitId) : undefined;
    const gateW = gateKit?.width ?? 2;
    const gateX0 = gate ? gate.x : -999;
    const gateX1 = gate ? gate.x + gateW - 1 : -999;

    const auto = autoWallKitsFor(ts);
    const matName = wr.material?.trim() || (!wr.wallKitH && !auto.h ? auto.upperAg?.id : undefined);
    let count = 0;
    if (matName) {
      const cells: { x: number; y: number }[] = [];
      for (let wx = rx; wx < rx + rw; wx++) {
        cells.push({ x: wx, y: ry });
        if (wx < gateX0 || wx > gateX1) cells.push({ x: wx, y: ry + rh - 1 });
      }
      for (let wy = ry + 1; wy < ry + rh - 1; wy++) {
        cells.push({ x: rx, y: wy }, { x: rx + rw - 1, y: wy });
      }
      const inBounds = cells.filter((c) => c.x >= 0 && c.y >= 0 && c.x < map.width && c.y < map.height);
      const res = paintCellsWithMaterial(draft, map, ts, matName, inBounds);
      if (!res.ok) errors.push(`wallRing material "${matName}": ${res.error ?? "failed"}`);
      else count += inBounds.length;
    } else {
      const kitH = wr.wallKitH ? kits.get(normKitId(tilesetId, wr.wallKitH)) : auto.h;
      const kitV = wr.wallKitV ? kits.get(normKitId(tilesetId, wr.wallKitV)) : (auto.v ?? kitH);
      if (!kitH && !kitV) {
        errors.push(`wallRing: chipset ${tilesetId} has no matching wall/fence kit (pass wallKitH/wallKitV or material)`);
        return 0;
      }
      const stepH = Math.max(1, kitH?.width ?? 1);
      const stepV = Math.max(1, kitV?.height ?? 1);
      const topH = Math.max(1, kitH?.height ?? 1);
      if (kitH) {
        for (let wx = rx; wx < rx + rw; wx += stepH) { stampKitDirect(map, kitH, wx, ry); count++; }
        for (let wx = rx; wx < rx + rw; wx += stepH) {
          if (wx + stepH - 1 >= gateX0 && wx <= gateX1) continue;
          stampKitDirect(map, kitH, wx, ry + rh - topH); count++;
        }
      }
      if (kitV) {
        for (let wy = ry + topH; wy < ry + rh - topH; wy += stepV) {
          stampKitDirect(map, kitV, rx, wy);
          stampKitDirect(map, kitV, rx + rw - Math.max(1, kitV.width), wy);
          count += 2;
        }
      }
    }
    if (gate && gateKit && gateKitId) {
      const gy = ry + rh - gateKit.height;
      stampKitDirect(map, gateKit, gate.x, gy);
      placedBuildings.push({ kitId: gateKitId, kit: gateKit, x: gate.x, y: gy, label: gateKit.name });
      count += 1;
    }
    return count;
  }

  // 조선 칩셋 정밀 담장(모서리 4종 + 흙담/궁담/성곽)
  const style = wr.style ?? "mud";
  const prefix = style === "palace" ? "jb-palace_wall" : "jb-wall";
  const cNW = kits.has(`${prefix}_corner_nw`) ? `${prefix}_corner_nw` : kits.has(`${prefix}_nw`) ? `${prefix}_nw` : "jb-wall_corner_nw";
  const cNE = kits.has(`${prefix}_corner_ne`) ? `${prefix}_corner_ne` : kits.has(`${prefix}_ne`) ? `${prefix}_ne` : "jb-wall_corner_ne";
  const cSW = kits.has(`${prefix}_corner_sw`) ? `${prefix}_corner_sw` : kits.has(`${prefix}_sw`) ? `${prefix}_sw` : "jb-wall_corner_sw";
  const cSE = kits.has(`${prefix}_corner_se`) ? `${prefix}_corner_se` : kits.has(`${prefix}_se`) ? `${prefix}_se` : "jb-wall_corner_se";
  const wallH = style === "fort" && kits.has("jb-fort_wall_h") ? "jb-fort_wall_h" : kits.has(`${prefix}_h`) ? `${prefix}_h` : "jb-wall_h";
  const wallV = kits.has(`${prefix}_v`) ? `${prefix}_v` : "jb-wall_v";
  const topH = kits.get(wallH)?.height ?? 2;

  const gateKitId = gate ? normKitId(tilesetId, gate.kitId ?? (style === "palace" ? "jb-palace_gate_4" : style === "fort" ? "jb-fort_gate" : "jb-gate_solseul")) : undefined;
  const gateKit = gateKitId ? kits.get(gateKitId) : undefined;
  const gateX0 = gate && gateKit ? gate.x : -999;
  const gateX1 = gate && gateKit ? gate.x + gateKit.width - 1 : -999;

  let count = 0;
  const stamp = (kitId: string, x: number, y: number) => {
    const kit = kits.get(kitId);
    if (!kit) return;
    stampKitDirect(map, kit, x, y);
    count += 1;
  };

  if (style === "fort") {
    for (let wx = rx; wx < rx + rw; wx++) stamp(wallH, wx, ry);
    for (let wy = ry + topH; wy < ry + rh - topH; wy++) {
      stamp(wallV, rx, wy);
      stamp(wallV, rx + rw - 1, wy);
    }
    for (let wx = rx; wx < rx + rw; wx++) {
      if (wx >= gateX0 && wx <= gateX1) continue;
      stamp(wallH, wx, ry + rh - topH);
    }
  } else {
    stamp(cNW, rx, ry);
    stamp(cNE, rx + rw - 1, ry);
    for (let wx = rx + 1; wx < rx + rw - 1; wx++) stamp(wallH, wx, ry);
    for (let wy = ry + 2; wy < ry + rh - 2; wy++) {
      stamp(wallV, rx, wy);
      stamp(wallV, rx + rw - 1, wy);
    }
    stamp(cSW, rx, ry + rh - 2);
    stamp(cSE, rx + rw - 1, ry + rh - 2);
    for (let wx = rx + 1; wx < rx + rw - 1; wx++) {
      if (wx >= gateX0 && wx <= gateX1) continue;
      stamp(wallH, wx, ry + rh - 2);
    }
  }

  if (gate && gateKit && gateKitId) {
    const gy = ry + rh - gateKit.height;
    stampKitDirect(map, gateKit, gate.x, gy);
    placedBuildings.push({ kitId: gateKitId, kit: gateKit, x: gate.x, y: gy, label: gateKit.name });
    count += 1;
  }
  return count;
}

function polishBeodeulCanvas(
  draft: Project,
  map: GameMap,
  ts: TilesetDef,
  kits: Map<string, StructureKitDef>,
  placedBuildings: readonly { kitId: string; kit: StructureKitDef; x: number; y: number }[],
  stoneWallBands: readonly StoneWallBand[],
  bridgeCells: ReadonlySet<number>,
  lookKey?: string,
  lookTaken?: readonly (TilesetLook | undefined)[],
): number {
  const W = map.width;
  const H = map.height;
  const N = W * H;
  const seed = (spatialHash(W * 13 + placedBuildings.length, H * 17 + stoneWallBands.length) & 0x7fffffff) || 1004;
  let extraProps = 0;

  const activeLook = activeTilesetLook(ts) ?? projectTilesetLook(draft, ts.id, lookKey, lookTaken);

  // 0. 건물·표면 중첩 뒤 남은 길·광장·모랫길 오토타일 경계 재정렬(audit_terrain autotile-seam 0 유지)
  // terra/frontier/heath 겉모습에서는 원시 beodeul_road_autotile 이 지나치게 밝은 흰 판석(road-flag)이고,
  // steppe 에서는 적벽돌 길과 청회색 석판 광장이 강하게 부딪히므로, 이 네 겉모습에서는 길과 광장을
  // 47-blob 둥근 연석 광장 오토타일(beodeul_plaza_autotile)로 통일해 길↔광장·길↔바닥 조화를 맞춘다.
  const UNIFIED_ROAD_SURFACES = new Set(["terra", "frontier", "heath", "steppe"]);
  {
    const lowerView = autotileLayerView(map, 1);
    if (activeLook?.surface && UNIFIED_ROAD_SURFACES.has(activeLook.surface)) {
      const roadAg = (ts.autotileGroups ?? []).find((g) => g.id === "beodeul_road_autotile");
      const plazaAg = (ts.autotileGroups ?? []).find((g) => g.id === "beodeul_plaza_autotile");
      const plazaBody = plazaAg ? autotileBodyTile(plazaAg) : -1;
      if (roadAg && plazaAg && plazaBody >= 0) {
        const roadMem = new Set(roadAg.memberTileIds);
        for (let i = 0; i < N; i++) {
          if (roadMem.has(map.lowerTiles[i] ?? -1)) map.lowerTiles[i] = plazaBody;
        }
      }
    }
    for (const agId of ["beodeul_road_autotile", "beodeul_plaza_autotile", "beodeul_sand_autotile", "farmland", "farmland_watered", "beodeul_farm_lane"] as const) {
      const ag = (ts.autotileGroups ?? []).find((g) => g.id === agId);
      if (!ag) continue;
      const members = new Set(ag.memberTileIds);
      const cells: { x: number; y: number }[] = [];
      for (let y = 0; y < H; y++) {
        for (let x = 0; x < W; x++) {
          if (members.has(map.lowerTiles[y * W + x] ?? -1)) cells.push({ x, y });
        }
      }
      if (cells.length) resolveAutotile(ag, cells, lowerView);
    }
  }

  // 1. 물 표면 다단 깊이 + 석조 부두 둑(포장 인접) / 자연 풀 둑(풀밭 인접) 마감
  const canalGroup = (ts.autotileGroups ?? []).find((g) => g.id === "beodeul_canal_lake_47");
  const canalBody = canalGroup?.variantMap?.["255"] ?? 23152;
  const canalMembers = new Set<number>(canalGroup?.memberTileIds ?? [canalBody]);
  const wetMask = new Uint8Array(N);
  let hasCanalWater = false;
  for (let i = 0; i < N; i++) {
    if (canalMembers.has(map.lowerTiles[i] ?? -1)) {
      wetMask[i] = 1;
      hasCanalWater = true;
    }
  }
  if (hasCanalWater) {
    const hardMask = new Uint8Array(N);
    for (let y = 0; y < H; y++) {
      for (let x = 0; x < W; x++) {
        const c = y * W + x;
        if (!wetMask[c]) continue;
        if (bridgeCells.has(c)) continue;
        let touchesPaved = false;
        let touchesLand = false;
        for (let dy = -1; dy <= 1; dy++) {
          for (let dx = -1; dx <= 1; dx++) {
            if (!dx && !dy) continue;
            const nx = x + dx, ny = y + dy;
            if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
            const ni = ny * W + nx;
            if (wetMask[ni] || bridgeCells.has(ni)) continue;
            touchesLand = true;
            if (isRoadOrYardTile(ts, map.lowerTiles[ni] ?? -1)) touchesPaved = true;
          }
        }
        if (touchesPaved) {
          hardMask[c] = 1;
        } else if (touchesLand) {
          // 풀밭과 닿는 자연 해안·연못·강가는 직선 돌둑 대신 자연 물 몸통으로 돌려 2층 풀 둑이 둥글게 감싸게 한다.
          map.lowerTiles[c] = canalBody;
        }
      }
    }
    try {
      layBeodeulWaterSurface(map, ts, {
        wet: (c) => wetMask[c] === 1 || bridgeCells.has(c),
        open: (c) => map.lowerTiles[c] === canalBody && !bridgeCells.has(c) && layerTileAt(map, 2, c) < 0 && layerTileAt(map, 3, c) < 0,
        hardEdge: (c) => hardMask[c] === 1,
        seed,
      });
    } catch {
      // ignore if bundled water texture unavailable in synthetic test
    }
  }

  // 1b. 넓게 비어 있는 석조 마당(beodeul_plaza_autotile) 한가운데에 둥근 연석 화단(풀밭 + 나무/덤불 + 꽃)을
  // 자동 삽입해 광대한 단색 사각형 돌판을 자연스럽게 나눈다(건물·문앞·길·성벽·물과 최소 2칸 이격).
  {
    const plazaAg = (ts.autotileGroups ?? []).find((g) => g.id === "beodeul_plaza_autotile");
    const roadAg = (ts.autotileGroups ?? []).find((g) => g.id === "beodeul_road_autotile");
    if (plazaAg && N >= 900) {
      const plazaSet = new Set<number>(plazaAg.memberTileIds);
      const roadSet = new Set<number>(roadAg?.memberTileIds ?? []);
      const bedBlocked = new Uint8Array(N);
      const blockPad = (x0: number, y0: number, x1: number, y1: number, pad: number) => {
        const ax0 = Math.max(0, x0 - pad), ay0 = Math.max(0, y0 - pad);
        const ax1 = Math.min(W - 1, x1 + pad), ay1 = Math.min(H - 1, y1 + pad);
        for (let y = ay0; y <= ay1; y++) for (let x = ax0; x <= ax1; x++) bedBlocked[y * W + x] = 1;
      };
      for (const b of placedBuildings) {
        blockPad(b.x, b.y, b.x + b.kit.width - 1, b.y + b.kit.height - 1, 2);
        for (const ent of entrancePartsOf(b.kit)) {
          const fx = b.x + ent.dx, fy = b.y + ent.dy + (ent.h ?? 1);
          blockPad(fx, fy, fx, fy + 2, 2);
        }
      }
      for (let y = 0; y < H; y++) {
        for (let x = 0; x < W; x++) {
          const i = y * W + x;
          const lo = map.lowerTiles[i] ?? -1;
          if (!plazaSet.has(lo) || roadSet.has(lo) || wetMask[i] || layerTileAt(map, 2, i) >= 0 || layerTileAt(map, 3, i) >= 0 || layerTileAt(map, 4, i) >= 0) {
            blockPad(x, y, x, y, roadSet.has(lo) || wetMask[i] ? 1 : 2);
          }
        }
      }
      const bedTrees = ["bd-tree-3e8732", "bd-tree-03a8f7", "bd-tree-f4f319", "bd-mpart-bush-c", "bd-mpart-bush-e"]
        .map((id) => kits.get(id))
        .filter((k): k is StructureKitDef => Boolean(k));
      const bedDecals = ["bd-pick-deep-forest-path-wild-a", "bd-pick-deep-forest-path-wild-b", "bd-pick-wheat-roman-road-wild-a"]
        .map((id) => kits.get(id))
        .filter((k): k is StructureKitDef => Boolean(k));
      const carvedBeds: { x: number; y: number; w: number; h: number }[] = [];
      const changedPlazaCells: { x: number; y: number }[] = [];
      for (let y = 4; y < H - 6 && carvedBeds.length < 4; y += 2) {
        for (let x = 4; x < W - 6 && carvedBeds.length < 4; x += 2) {
          const bw = (spatialHash(x + seed, y * 13) % 2 === 0) ? 4 : 3;
          const bh = 3;
          if (x + bw + 1 >= W || y + bh + 1 >= H) continue;
          if (carvedBeds.some((cb) => Math.abs(cb.x - x) < 9 && Math.abs(cb.y - y) < 8)) continue;
          let ok = true;
          for (let dy = -1; dy <= bh && ok; dy++) {
            for (let dx = -1; dx <= bw; dx++) {
              const ci = (y + dy) * W + (x + dx);
              if (bedBlocked[ci] || !plazaSet.has(map.lowerTiles[ci] ?? -1)) { ok = false; break; }
            }
          }
          if (!ok) continue;
          for (let dy = 0; dy < bh; dy++) {
            for (let dx = 0; dx < bw; dx++) {
              map.lowerTiles[(y + dy) * W + (x + dx)] = BEODEUL_GRASS_TILE;
              changedPlazaCells.push({ x: x + dx, y: y + dy });
            }
          }
          carvedBeds.push({ x, y, w: bw, h: bh });
          blockPad(x, y, x + bw - 1, y + bh - 1, 5);
        }
      }
      if (changedPlazaCells.length) {
        const lowerView = autotileLayerView(map, 1);
        shapeAutotileGroupAround(lowerView, plazaAg, changedPlazaCells);
        for (const bed of carvedBeds) {
          const fitTrees = bedTrees.filter((k) => k.width <= bed.w && k.height <= bed.h);
          if (fitTrees.length) {
            const tk = fitTrees[spatialHash(bed.x * 7 + seed, bed.y * 11) % fitTrees.length]!;
            const tx = bed.x + Math.floor((bed.w - tk.width) / 2);
            const ty = bed.y + bed.h - tk.height;
            stampKitDirect(map, tk, tx, ty, true, ts, lookKey);
            extraProps += 1;
          }
          for (let dy = 0; dy < bed.h; dy++) {
            for (let dx = 0; dx < bed.w; dx++) {
              const ci = (bed.y + dy) * W + (bed.x + dx);
              if (layerTileAt(map, 3, ci) >= 0 || layerTileAt(map, 4, ci) >= 0) continue;
              if (bedDecals.length && (spatialHash(bed.x + dx + seed, bed.y + dy * 17) % 3) === 0) {
                const dk = bedDecals[spatialHash(bed.x + dx, bed.y + dy + seed) % bedDecals.length]!;
                stampKitDirect(map, dk, bed.x + dx, bed.y + dy, true, ts, lookKey);
              }
            }
          }
        }
      }
    }
  }

  // 2. 성곽 바깥 및 외곽 미사용 풀밭(737)에 자연 수림 테두리 프레이밍(길·문앞·광장·건물·성벽 2칸 이격)
  if (N >= 900) {
    const treeKits = ["bd-tree-3e8732", "bd-tree-03a8f7", "bd-tree-f4f319", "bd-mpart-bush-c", "bd-mpart-bush-e"]
      .map((id) => kits.get(id))
      .filter((k): k is StructureKitDef => Boolean(k));
    if (treeKits.length > 0) {
      const blocked = new Uint8Array(N);
      const markPad = (x0: number, y0: number, x1: number, y1: number, pad: number) => {
        const ax0 = Math.max(0, x0 - pad), ay0 = Math.max(0, y0 - pad);
        const ax1 = Math.min(W - 1, x1 + pad), ay1 = Math.min(H - 1, y1 + pad);
        for (let y = ay0; y <= ay1; y++) for (let x = ax0; x <= ax1; x++) blocked[y * W + x] = 1;
      };
      for (let y = 0; y < H; y++) {
        for (let x = 0; x < W; x++) {
          const i = y * W + x;
          const lo = map.lowerTiles[i] ?? -1;
          const up = map.upperTiles[i] ?? -1;
          if (lo !== BEODEUL_GRASS_TILE || up >= 0 || layerTileAt(map, 2, i) >= 0) {
            markPad(x, y, x, y, up >= 0 || isRoadOrYardTile(ts, lo) || isWaterTile(ts, lo) ? 1 : 0);
          }
        }
      }
      for (const b of placedBuildings) markPad(b.x, b.y, b.x + b.kit.width - 1, b.y + b.kit.height - 1, 2);
      const inAnyWallInterior = (x: number, y: number, w: number, h: number) =>
        stoneWallBands.some((wb) => x + w - 1 >= wb.x0 && x <= wb.x1 && y + h - 1 >= wb.y0 - 2 && y <= wb.y1 + 6);

      for (let y = 0; y < H - 2; y += 2) {
        for (let x = 0; x < W - 2; x += 2) {
          const isOuterEdge = x <= 4 || y <= 4 || x >= W - 6 || y >= H - 6;
          if (!isOuterEdge && stoneWallBands.length === 0) continue;
          const hval = spatialHash(x + seed, y * 7 + seed);
          if ((hval % 100) > (isOuterEdge ? 52 : 34)) continue;
          const kit = treeKits[hval % treeKits.length]!;
          if (x + kit.width > W || y + kit.height > H) continue;
          if (stoneWallBands.length > 0 && inAnyWallInterior(x, y, kit.width, kit.height)) continue;
          let ok = true;
          for (let dy = 0; dy < kit.height && ok; dy++) {
            for (let dx = 0; dx < kit.width; dx++) {
              const idx = (y + dy) * W + (x + dx);
              if (blocked[idx] || map.lowerTiles[idx] !== BEODEUL_GRASS_TILE || map.upperTiles[idx]! >= 0) {
                ok = false;
                break;
              }
            }
          }
          if (!ok) continue;
          stampKitDirect(map, kit, x, y, true, ts, lookKey);
          markPad(x, y, x + kit.width - 1, y + kit.height - 1, 1);
          extraProps += 1;
        }
      }
    }
  }

  // 2b. 승인 건물(bd-house-rv-*)·중세 왕국 건물(bd-house-mk-*) 전용 그림자(2층)·기초(4층) 덧찍기
  // (다른 건물 본체가 차지한 칸에는 그림자·기초가 침범하지 않도록 보호한다.)
  const REVIEWED_OVERLAYS = [
    { house: "bd-house-rv-", shadow: "bd-rv-shadow-", foundation: "bd-rv-foundation-" },
    { house: "bd-house-mk-", shadow: "bd-mk-shadow-", foundation: "bd-mk-foundation-" },
  ] as const;
  const ownerAt = new Int32Array(N).fill(-1);
  for (let bi = 0; bi < placedBuildings.length; bi++) {
    const b = placedBuildings[bi]!;
    for (let dy = 0; dy < b.kit.height; dy++) {
      for (let dx = 0; dx < b.kit.width; dx++) {
        if (!kitHasCell(b.kit, dx, dy)) continue;
        const gx = b.x + dx, gy = b.y + dy;
        if (gx >= 0 && gy >= 0 && gx < W && gy < H) ownerAt[gy * W + gx] = bi;
      }
    }
  }
  for (let bi = 0; bi < placedBuildings.length; bi++) {
    const b = placedBuildings[bi]!;
    const spec = REVIEWED_OVERLAYS.find((r) => b.kitId.startsWith(r.house));
    if (!spec) continue;
    const stem = b.kitId.slice(spec.house.length);
    for (const [prefix, layer] of [[spec.shadow, 2], [spec.foundation, 4]] as const) {
      const overlay = kits.get(prefix + stem);
      if (!overlay) continue;
      for (let dy = 0; dy < overlay.rows.length; dy++) {
        const upRow = overlay.rows[dy]?.upperTiles ?? [];
        for (let dx = 0; dx < upRow.length; dx++) {
          const t = upRow[dx] ?? -1;
          const gx = b.x + dx;
          const gy = b.y + dy;
          if (t < 0 || gx < 0 || gy < 0 || gx >= W || gy >= H) continue;
          const ci = gy * W + gx;
          if (wetMask[ci]) continue;
          if (ownerAt[ci] !== -1 && ownerAt[ci] !== bi) continue;
          if (layerTileAt(map, layer, ci) < 0) setLayerTileAt(map, layer, ci, t);
        }
      }
    }
  }

  // 2c. 길·광장 ↔ 주변 타일 경계 유기적 블렌딩(연석 가로등·돌 화분·산울타리·오목 모서리 덤불·통행 가능 풀/잔돌 데칼)
  // 사각형 덩어리처럼 보이는 직각 오토타일 경계를 문앞·좁은 통로를 막지 않는 범위에서 자연스럽게 풀어 준다.
  {
    const roadAg = (ts.autotileGroups ?? []).find((g) => g.id === "beodeul_road_autotile");
    const plazaAg = (ts.autotileGroups ?? []).find((g) => g.id === "beodeul_plaza_autotile");
    const roadTiles = new Set<number>(roadAg?.memberTileIds ?? []);
    const plazaTiles = new Set<number>([...(plazaAg?.memberTileIds ?? []), BEODEUL_STONE_COURT_TILE]);
    const isPaved = (c: number): boolean => {
      const t = map.lowerTiles[c] ?? -1;
      return roadTiles.has(t) || plazaTiles.has(t);
    };
    const guard = new Uint8Array(N);
    const guardPad = (x0: number, y0: number, x1: number, y1: number, pad: number) => {
      const ax0 = Math.max(0, x0 - pad), ay0 = Math.max(0, y0 - pad);
      const ax1 = Math.min(W - 1, x1 + pad), ay1 = Math.min(H - 1, y1 + pad);
      for (let y = ay0; y <= ay1; y++) for (let x = ax0; x <= ax1; x++) guard[y * W + x] = 1;
    };
    for (const b of placedBuildings) {
      guardPad(b.x, b.y, b.x + b.kit.width - 1, b.y + b.kit.height - 1, 0);
      for (const ent of entrancePartsOf(b.kit)) {
        const fx = b.x + ent.dx, fy = b.y + ent.dy + (ent.h ?? 1);
        guardPad(fx, fy, fx, fy + 2, 1);
      }
      if (isSignatureBuildingKit(b.kitId)) {
        const fx = b.x + Math.floor(b.kit.width / 2), fy = b.y + b.kit.height;
        guardPad(fx, fy, fx, fy + 2, 1);
      }
    }
    for (const wb of stoneWallBands) {
      guardPad(wb.x0, wb.y0, wb.x1, wb.y0 + 5, 1);
      guardPad(wb.x0, wb.y1 - 2, wb.x1, wb.y1 + 5, 1);
      guardPad(wb.x0, wb.y0, wb.x0 + 2, wb.y1, 1);
      guardPad(wb.x1 - 2, wb.y0, wb.x1, wb.y1, 1);
      for (const tx of wb.southTowerXs) guardPad(tx, wb.y1 - 2, tx + 2, wb.y1, 1);
    }
    const cellEmpty = (x: number, y: number): boolean => {
      if (x < 1 || y < 1 || x >= W - 1 || y >= H - 1) return false;
      const i = y * W + x;
      return !guard[i] && !wetMask[i] && layerTileAt(map, 3, i) < 0 && layerTileAt(map, 4, i) < 0;
    };
    // 1×1~2×2 차단 소품을 놓아도 주변 통행 칸이 끊기지 않는지 빠른 국소 확인(4이웃 중 2칸 이상 열려 있어야 함)
    const safeForSolidProp = (x: number, y: number, w: number, h: number): boolean => {
      for (let dy = 0; dy < h; dy++) {
        for (let dx = 0; dx < w; dx++) {
          if (!cellEmpty(x + dx, y + dy)) return false;
        }
      }
      let openAround = 0;
      for (let dy = -1; dy <= h; dy++) {
        for (let dx = -1; dx <= w; dx++) {
          if (dx >= 0 && dx < w && dy >= 0 && dy < h) continue;
          const nx = x + dx, ny = y + dy;
          if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
          const ni = ny * W + nx;
          if (!wetMask[ni] && layerTileAt(map, 3, ni) < 0 && isPassable(draft, map, nx, ny)) openAround++;
        }
      }
      return openAround >= 4;
    };

    // (a) 길 ↔ 광장 경계 건축 프레임(가로등·돌 화분·화단 상자·돌 의자) — 광장 쪽 경계 칸에 일정 간격으로 세워
    // 두 포장 타일 사이의 1px 직선 경계를 의도된 중세 거리 경계석처럼 읽히게 한다.
    const lampKit = kits.get("bd-capital-lamp") ?? kits.get("bd-prop-lamp_crook");
    const curbProps = ["bd-prop-planter_round", "bd-prop-flowerbox_long", "bd-obj-bench-stone", "bd-obj-lantern-ground"]
      .map((id) => kits.get(id))
      .filter((k): k is StructureKitDef => Boolean(k));
    const placedLamps: { x: number; y: number }[] = [];
    const placedCurbs: { x: number; y: number }[] = [];
    const farFrom = (pts: readonly { x: number; y: number }[], x: number, y: number, dist: number) =>
      pts.every((p) => Math.max(Math.abs(p.x - x), Math.abs(p.y - y)) >= dist);

    for (let y = 3; y < H - 2; y++) {
      for (let x = 2; x < W - 2; x++) {
        const i = y * W + x;
        if (!plazaTiles.has(map.lowerTiles[i] ?? -1) || roadTiles.has(map.lowerTiles[i] ?? -1)) continue;
        const adjRoad =
          roadTiles.has(map.lowerTiles[i - 1] ?? -1) ||
          roadTiles.has(map.lowerTiles[i + 1] ?? -1) ||
          roadTiles.has(map.lowerTiles[i - W] ?? -1) ||
          roadTiles.has(map.lowerTiles[i + W] ?? -1);
        if (!adjRoad) continue;
        // 광장 쪽 이웃이 2칸 이상 이어져 있어야 좁은 목을 막지 않는다.
        let plazaNbrs = 0;
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
          const ni = (y + dy) * W + (x + dx);
          if (plazaTiles.has(map.lowerTiles[ni] ?? -1) && !roadTiles.has(map.lowerTiles[ni] ?? -1) && layerTileAt(map, 3, ni) < 0) plazaNbrs++;
        }
        if (plazaNbrs < 2) continue;
        const hval = spatialHash(x * 13 + seed, y * 19 + seed);
        if (lampKit && farFrom(placedLamps, x, y, 8) && farFrom(placedCurbs, x, y, 4) && hval % 5 === 0) {
          const ly = y - lampKit.height + 1;
          if (ly >= 1 && cellEmpty(x, y) && cellEmpty(x, y - 1) && cellEmpty(x, ly) && safeForSolidProp(x, y, 1, 1)) {
            stampKitDirect(map, lampKit, x, ly, true, ts, lookKey);
            placedLamps.push({ x, y });
            guardPad(x, ly, x, y, 0);
            extraProps += 1;
            continue;
          }
        }
        if (curbProps.length && farFrom(placedCurbs, x, y, 5) && farFrom(placedLamps, x, y, 4) && hval % 4 === 1) {
          const pk = curbProps[hval % curbProps.length]!;
          if (pk.height === 1 && safeForSolidProp(x, y, pk.width, 1)) {
            let allPlaza = true;
            for (let dx = 0; dx < pk.width; dx++) {
              const ci = y * W + (x + dx);
              if (!plazaTiles.has(map.lowerTiles[ci] ?? -1) || roadTiles.has(map.lowerTiles[ci] ?? -1)) { allPlaza = false; break; }
            }
            if (allPlaza) {
              stampKitDirect(map, pk, x, y, true, ts, lookKey);
              placedCurbs.push({ x, y });
              guardPad(x, y, x + pk.width - 1, y, 0);
              extraProps += 1;
            }
          }
        }
      }
    }

    // (b) 포장 길·광장 ↔ 풀밭/흙 경계: 오목 L-모서리 덤불/화분/꽃밭/가로등 + 통행 가능한 자연 풀·들꽃·잔돌 데칼 군집
    const cornerBreakers = ["bd-prop-planter_round", "bd-prop-flowerbed", "bd-prop-bench_wood", "bd-obj-lantern-ground", "bd-mpart-bush-c", "bd-mpart-bush-e"]
      .map((id) => kits.get(id))
      .filter((k): k is StructureKitDef => Boolean(k));
    const aridLook = activeLook?.surface === "terra" || activeLook?.surface === "frontier" || activeLook?.surface === "coast";
    const subtleDecals = [
      "bd-obj-grass-tuft",
      "bd-pick-deep-forest-path-stones-a",
      "bd-pick-deep-forest-path-stones-b",
      "bd-obj-grass-tuft",
    ]
      .map((id) => kits.get(id))
      .filter((k): k is StructureKitDef => Boolean(k));
    const flowerDecals = [
      "bd-pick-deep-forest-path-wild-a",
      "bd-pick-deep-forest-path-wild-b",
      "bd-pick-deep-forest-path-wild-c",
      "bd-pick-wheat-roman-road-wild-a",
      "bd-pick-wheat-roman-road-wild-b",
    ]
      .map((id) => kits.get(id))
      .filter((k): k is StructureKitDef => Boolean(k));
    const placedBreakers: { x: number; y: number }[] = [];
    const placedDecals = new Uint8Array(N);
    const nearbyDecals = (x: number, y: number): number => {
      let c = 0;
      for (let dy = -1; dy <= 1; dy++) {
        for (let dx = -2; dx <= 2; dx++) {
          const nx = x + dx, ny = y + dy;
          if (nx >= 0 && ny >= 0 && nx < W && ny < H && placedDecals[ny * W + nx]) c++;
        }
      }
      return c;
    };

    for (let y = 2; y < H - 2; y++) {
      for (let x = 2; x < W - 2; x++) {
        const i = y * W + x;
        if (map.lowerTiles[i] !== BEODEUL_GRASS_TILE || !cellEmpty(x, y)) continue;
        const pN = isPaved(i - W), pS = isPaved(i + W), pW = isPaved(i - 1), pE = isPaved(i + 1);
        if (!pN && !pS && !pW && !pE) continue;
        const isConcaveCorner = (pN || pS) && (pW || pE);
        const hval = spatialHash(x * 17 + seed, y * 23 + seed);
        // 오목 L-모서리 또는 긴 직선 연석 구간(7칸 간격)에 작은 덤불·꽃밭·화분·등 배치
        if (
          cornerBreakers.length &&
          farFrom(placedBreakers, x, y, isConcaveCorner ? 4 : 7) &&
          farFrom(placedLamps, x, y, 3) &&
          (isConcaveCorner ? hval % 100 < 62 : hval % 100 < 24)
        ) {
          const candidates = cornerBreakers.filter((k) => {
            if (k.width === 1 && k.height === 1) return safeForSolidProp(x, y, 1, 1);
            if (!safeForSolidProp(x, y, k.width, k.height)) return false;
            for (let dy = 0; dy < k.height; dy++) {
              for (let dx = 0; dx < k.width; dx++) {
                if (map.lowerTiles[(y + dy) * W + (x + dx)] !== BEODEUL_GRASS_TILE) return false;
              }
            }
            return true;
          });
          if (candidates.length) {
            const bk = candidates[hval % candidates.length]!;
            stampKitDirect(map, bk, x, y, true, ts, lookKey);
            placedBreakers.push({ x, y });
            guardPad(x, y, x + bk.width - 1, y + bk.height - 1, 0);
            extraProps += 1;
            continue;
          }
        }
        // 남은 길가 풀밭 칸에 통행 가능한 잔돌·바람풀·들꽃(1×1)을 줄 서지 않게 흩뿌려 직선 경계를 자연스럽게 푼다.
        if (nearbyDecals(x, y) === 0 && (hval % 100) < 28) {
          const useFlower = !aridLook && flowerDecals.length > 0 && ((hval >> 3) % 100) < 35;
          const pool = useFlower ? flowerDecals : subtleDecals.length ? subtleDecals : flowerDecals;
          if (pool.length) {
            const dk = pool[hval % pool.length]!;
            stampKitDirect(map, dk, x, y, true, ts, lookKey);
            placedDecals[i] = 1;
          }
        }
      }
    }
  }

  // 3. 버들항 바닥 꾸밈(기초·나무 그늘·들꽃·풀포기) + 겉모습 풀 결·얼룩(2층)
  try {
    dressBeodeulGround(draft, map.id, "living", seed, true);
  } catch {
    // ignore in minimal synthetic tileset tests
  }
  const worn: number[] = [];
  for (const b of placedBuildings) {
    const ent = entrancePartOf(b.kit);
    const fx = ent ? b.x + ent.dx : isSignatureBuildingKit(b.kitId) ? b.x + Math.floor(b.kit.width / 2) : -1;
    const fy = b.y + b.kit.height;
    if (fx >= 0 && fy >= 0 && fx < W && fy < H) worn.push(fy * W + fx);
  }
  try {
    if (activeLook) {
      layBeodeulGroundCover(draft, map, activeLook, {
        seed,
        worn,
        road: (c) => isRoadOrYardTile(ts, map.lowerTiles[c] ?? -1),
        water: (c) => isWaterTile(ts, map.lowerTiles[c] ?? -1),
        softRoadVerge: true,
      });
    } else {
      layBeodeulGrassGrain(draft, map, "tufted", { seed });
    }
  } catch {
    // ignore in minimal synthetic tileset tests
  }
  return extraProps;
}

export function layVillageCanvasInDraft(
  draft: Project,
  layout: VillageCanvasLayout,
  options: {
    readonly tilesetId?: string;
    readonly lookKey?: string;
    readonly lookTaken?: readonly (TilesetLook | undefined)[];
    readonly prepare: (W: number, H: number, tilesetId: string) => { map: GameMap };
  },
): ToolExecResult {
  const tilesetId = layout.tilesetId?.trim() || options.tilesetId || "joseon_baram";
  const ts = draft.tilesets[tilesetId];
  if (!ts) throw new ToolError(`tileset "${tilesetId}" is not in this project.`, { code: "tileset-missing" });

  const W = Math.max(16, Math.min(80, Math.floor(Number(layout.width) || 48)));
  const H = Math.max(16, Math.min(80, Math.floor(Number(layout.height) || 40)));
  const { map } = options.prepare(W, H, tilesetId);
  // edit_place 재시공 시 이전 턴 건물·소품 잔상(ghost)이 upperTiles 에 남지 않도록 4개 레이어를 완전히 비우고 새로 깐다.
  map.lowerTiles = new Array<number>(W * H).fill(-1);
  map.upperTiles = new Array<number>(W * H).fill(-1);
  if (map.lowerOverlayTiles) map.lowerOverlayTiles = new Array<number>(W * H).fill(-1);
  if (map.upperOverlayTiles) map.upperOverlayTiles = new Array<number>(W * H).fill(-1);
  delete (map as { shadowBits?: unknown }).shadowBits;
  const mapId = map.id;
  const kits = kitsOfTileset(ts);
  const errors: string[] = [];
  const warnings: string[] = [];
  const baseTileIds = new Set<number>();

  // 0. Base ground fill (explicit baseMaterial, or fill -1 void / canonical 4x4 ground for non-Joseon chipsets)
  const wholeCells = cellsInFillShape(map, { x: 0, y: 0, w: W, h: H }, "rect");
  const explicitBase = layout.baseMaterial?.trim();
  const autoBase = !explicitBase && (map.lowerTiles[0] === undefined || map.lowerTiles[0]! < 0 || DEFAULT_BASE_MATERIAL[tilesetId])
    ? DEFAULT_BASE_MATERIAL[tilesetId]
    : undefined;
  const baseMat = explicitBase || autoBase;
  if (baseMat) {
    const res = paintCellsWithMaterial(draft, map, ts, baseMat, wholeCells, () => {
      fillRegionTool.run(draft, { mapId, rect: { x: 0, y: 0, w: W, h: H }, material: baseMat, shape: "rect" });
    });
    if (!res.ok) {
      if (explicitBase) warnings.push(`baseMaterial "${baseMat}": ${res.error ?? "failed"}`);
    } else {
      for (const t of res.painted) baseTileIds.add(t);
    }
  }
  if (baseTileIds.size === 0) {
    for (let i = 0; i < Math.min(32, map.lowerTiles.length); i++) {
      const t = map.lowerTiles[i]!;
      if (t >= 0) baseTileIds.add(t);
    }
  }
  // 최후 안전장치: 여전히 -1 칸이 남았으면 첫 통행 가능 지면 타일로 메운다
  if (map.lowerTiles.some((t) => t < 0)) {
    const safeTile = (ts.tileMeta ?? []).findIndex((m) => m && m.passage !== "solid" && m.role !== "wall" && m.role !== "prop");
    if (safeTile >= 0) {
      for (let i = 0; i < map.lowerTiles.length; i++) if (map.lowerTiles[i]! < 0) map.lowerTiles[i] = safeTile;
      baseTileIds.add(safeTile);
    }
  }

  // 1. Surfaces (rects, ellipses, curved paths) — single-draft in-place autotile/terrain painting
  for (const s of layout.surfaces ?? []) {
    const mat = String(s.material ?? "").trim();
    if (!mat) continue;
    for (const r of s.rects ?? []) {
      const cr = clampRect(map, r);
      if (!cr) continue;
      const cells = cellsInFillShape(map, cr, "rect");
      const res = paintCellsWithMaterial(draft, map, ts, mat, cells, () => {
        fillRegionTool.run(draft, { mapId, rect: cr, material: mat, shape: "rect" });
      });
      if (!res.ok) errors.push(`surface ${mat} rect(${r.x},${r.y},${r.w}x${r.h}): ${res.error ?? "failed"}`);
    }
    for (const e of s.ellipses ?? []) {
      const ce = clampRect(map, e);
      if (!ce) continue;
      const cells = cellsInFillShape(map, ce, "ellipse");
      const res = paintCellsWithMaterial(draft, map, ts, mat, cells, () => {
        fillRegionTool.run(draft, { mapId, rect: ce, material: mat, shape: "ellipse" });
      });
      if (!res.ok) errors.push(`surface ${mat} ellipse(${e.x},${e.y},${e.w}x${e.h}): ${res.error ?? "failed"}`);
    }
    for (const p of s.paths ?? []) {
      if (!p.points || p.points.length < 2) continue;
      const width = Math.max(1, Math.min(8, Math.floor(p.width ?? 2)));
      const cells = cellsAlongPath(map, p.points, width);
      const res = paintCellsWithMaterial(draft, map, ts, mat, cells, () => {
        fillRegionTool.run(draft, { mapId, path: p.points, width, material: mat });
      });
      if (!res.ok) errors.push(`surface ${mat} path(${p.points.length}pts): ${res.error ?? "failed"}`);
    }
  }

  // 1b. 대각 강 굽이나 도로 접합부가 남긴 1칸 폭 톱니 물가·고립 물웅덩이를 주변 땅 타일로 부드럽게 정돈한다(audit_terrain jagged-water-spur 0 유지).
  for (let pass = 0; pass < 6; pass++) {
    const spurs: { idx: number; tile: number }[] = [];
    for (let y = 1; y < H - 1; y++) {
      for (let x = 1; x < W - 1; x++) {
        const idx = y * W + x;
        if (!isWaterTile(ts, map.lowerTiles[idx] ?? -1)) continue;
        let waterNbrs = 0;
        let landTile = -1;
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
          const nt = map.lowerTiles[(y + dy) * W + (x + dx)] ?? -1;
          if (isWaterTile(ts, nt)) waterNbrs++;
          else if (nt >= 0 && landTile < 0) landTile = nt;
        }
        if (waterNbrs <= 1 && landTile >= 0) spurs.push({ idx, tile: landTile });
      }
    }
    if (!spurs.length) break;
    for (const sp of spurs) map.lowerTiles[sp.idx] = sp.tile;
  }

  const placedBuildings: { kitId: string; kit: StructureKitDef; x: number; y: number; label?: string; stoodOnWater?: boolean }[] = [];
  const newPlacements: StructurePlacement[] = [];
  const stoneWallBands: StoneWallBand[] = [];
  const bridgeCells = new Set<number>();
  let stampedProps = 0;

  // 2. Wall rings
  for (const wr of layout.wallRings ?? []) {
    stampedProps += stampWallRing(draft, map, ts, kits, wr, errors, placedBuildings, stoneWallBands);
  }

  // 3. Bridges (구조물 배치에 등록해 audit_terrain/repair_terrain 이 물 위 다리·잔교를 삭제하지 않게 보호한다)
  for (const br of layout.bridges ?? []) {
    const kid = normKitId(tilesetId, br.kitId);
    const kit = kits.get(kid);
    if (!kit) {
      errors.push(`unknown bridge kitId "${br.kitId}"`);
      continue;
    }
    const rect = { x: br.x, y: br.y, w: kit.width, h: kit.height };
    const before = structureRectFitsMap(rect, map) ? captureStructureTiles(map, rect) : undefined;
    stampKitDirect(map, kit, br.x, br.y, true, ts, options.lookKey);
    if (before) {
      newPlacements.push(makeStructurePlacement(map, {
        kitId: kid,
        rect,
        before,
        source: "ai",
        ...(br.label?.trim() ? { label: br.label.trim() } : kit.name ? { label: kit.name } : {}),
      }));
    }
    for (let dy = 0; dy < kit.height; dy++) {
      for (let dx = 0; dx < kit.width; dx++) {
        if (!kitHasCell(kit, dx, dy)) continue;
        const gx = br.x + dx, gy = br.y + dy;
        if (gx >= 0 && gy >= 0 && gx < W && gy < H) bridgeCells.add(gy * W + gx);
      }
    }
    stampedProps += 1;
  }

  // 4. Buildings — 3/4 원근 깊이 순(바닥 기준선 y + h 오름차순, 북→남)으로 정렬해 찍는다.
  // 남쪽 앞 건물의 상단 지붕이 북쪽 뒤 건물 앞쪽에 자연스럽게 겹칠 때는 Layer 4(upperOverlayTiles)에 합성해
  // 투명 박공 모서리 뒤의 건물 벽이 뚫리지 않게 한다. 실체 벽·문 충돌·성벽/망루 침범·문앞 막힘·물 침범을 자동 보정한다.
  const validBuildings: { b: VillageCanvasLayout["buildings"][number]; kid: string; kit: StructureKitDef; order: number }[] = [];
  for (let i = 0; i < (layout.buildings ?? []).length; i++) {
    const b = layout.buildings[i]!;
    const kid = normKitId(tilesetId, b.kitId);
    const kit = kits.get(kid);
    if (!kit) {
      errors.push(`unknown building kitId "${b.kitId}"`);
      continue;
    }
    if (b.x < 0 || b.y < 0 || b.x + kit.width > W || b.y + kit.height > H) {
      errors.push(`building ${kid}@(${b.x},${b.y}) ${kit.width}x${kit.height} out of bounds ${W}x${H}`);
      continue;
    }
    validBuildings.push({ b, kid, kit, order: i });
  }
  validBuildings.sort((a, b) =>
    ((a.b.y + a.kit.height) - (b.b.y + b.kit.height))
    || (a.b.x - b.b.x)
    || (a.order - b.order),
  );

  const buildingBodyCells = new Set<number>();
  for (const { b, kid, kit } of validBuildings) {
    let bx = b.x;
    let by = b.y;
    const collidesPlaced = (nx: number, ny: number) => placedBuildings.some((p) =>
      buildingsCollide(p, { kit, x: nx, y: ny }),
    );
    const bodyDry = (nx: number, ny: number) => {
      if (kid === "bd-object:sig_stilt_boathouse") return true;
      for (let y0 = ny; y0 < ny + kit.height; y0++) {
        for (let x0 = nx; x0 < nx + kit.width; x0++) {
          if (isWaterTile(ts, map.lowerTiles[y0 * W + x0] ?? -1)) return false;
        }
      }
      return true;
    };
    const doorFrontBad = (nx: number, ny: number) => {
      for (const ent of entrancePartsOf(kit)) {
        const fx = nx + ent.dx;
        const fy = ny + ent.dy + (ent.h ?? 1);
        if (fx < 0 || fy < 0 || fx >= W || fy >= H) return true;
        const fi = fy * W + fx;
        if (isWaterTile(ts, map.lowerTiles[fi] ?? -1)) return true;
        if (stoneWallBands.some((wb) => hitsStoneWallBand(wb, fx, fy, 1, 1))) return true;
        for (const layer of [3, 4] as const) {
          const ut = layerTileAt(map, layer, fi);
          if (ut >= 0) {
            const pa = ts.passability?.[ut];
            if (pa && (!pa.up || !pa.down || !pa.left || !pa.right)) return true;
          }
        }
      }
      return false;
    };
    const tryNudge = (reason: string, requireSuccess: boolean): boolean => {
      for (let dist = 1; dist <= 5; dist++) {
        const offsets: [number, number][] = [
          [0, -dist], [0, dist], [-dist, 0], [dist, 0],
          [-dist, -dist], [dist, -dist], [-dist, dist], [dist, dist],
        ];
        for (const [dx, dy] of offsets) {
          const nx = bx + dx, ny = by + dy;
          if (nx < 0 || ny < 0 || nx + kit.width > W || ny + kit.height > H) continue;
          if (stoneWallBands.some((wb) => hitsStoneWallBand(wb, nx, ny, kit.width, kit.height))) continue;
          if (collidesPlaced(nx, ny)) continue;
          if (!bodyDry(nx, ny)) continue;
          if (doorFrontBad(nx, ny)) continue;
          warnings.push(`building ${kid} nudged (${bx},${by})→(${nx},${ny}) to clear ${reason}`);
          bx = nx;
          by = ny;
          return true;
        }
      }
      return !requireSuccess;
    };

    const wallHit = stoneWallBands.find((wb) => hitsStoneWallBand(wb, bx, by, kit.width, kit.height));
    if (wallHit) {
      // 성벽·망루 띠에 1~5칸 걸친 건물은 안전 내벽(x0+2..x1-2, y0+6..y1-2) 안쪽으로 자동 보정한다.
      const minX = wallHit.x0 + 2;
      const maxX = wallHit.x1 - 1 - kit.width;
      const minY = wallHit.y0 + 6;
      const maxY = wallHit.y1 - 2 - kit.height;
      const nx = Math.max(minX, Math.min(maxX, bx));
      const ny = Math.max(minY, Math.min(maxY, by));
      const shift = Math.abs(nx - bx) + Math.abs(ny - by);
      if (minX <= maxX && minY <= maxY && shift <= 5 && !hitsStoneWallBand(wallHit, nx, ny, kit.width, kit.height) && !collidesPlaced(nx, ny) && bodyDry(nx, ny) && !doorFrontBad(nx, ny)) {
        warnings.push(`building ${kid} nudged (${bx},${by})→(${nx},${ny}) to clear stone wall band`);
        bx = nx;
        by = ny;
      } else if (!tryNudge("stone wall band", true)) {
        errors.push(`building ${kid}@(${bx},${by}) ${kit.width}x${kit.height} overlaps stone wall ring (safe interior: x=${minX}..${wallHit.x1 - 2}, y=${minY}..${wallHit.y1 - 2})`);
        continue;
      }
    } else if (collidesPlaced(bx, by)) {
      if (!tryNudge("solid wall/door collision", true)) {
        errors.push(`building ${kid}@(${bx},${by}) ${kit.width}x${kit.height} collides with an existing building's solid wall or doorway — skipped`);
        continue;
      }
    } else if (!bodyDry(bx, by)) {
      tryNudge("water overlap", false);
    } else if (doorFrontBad(bx, by)) {
      tryNudge("blocked doorway front", false);
    }
    const rect = { x: bx, y: by, w: kit.width, h: kit.height };
    const before = structureRectFitsMap(rect, map) ? captureStructureTiles(map, rect) : undefined;
    const stoodOnWater = before ? before.lower.some((t) => isWaterTile(ts, t)) : false;
    // overlayUpper=true: 빈 칸은 Layer 3 에, 뒤 건물 위 3/4 지붕 겹침 칸은 Layer 4 에 합성해 픽셀 뚫림을 방지한다.
    stampKitDirect(map, kit, bx, by, true, ts, options.lookKey);
    if (before) {
      newPlacements.push(makeStructurePlacement(map, {
        kitId: kid,
        rect,
        before,
        source: "ai",
        ...(b.label?.trim() ? { label: b.label.trim() } : kit.name ? { label: kit.name } : {}),
      }));
    }
    for (let dy = 0; dy < kit.height; dy++) {
      for (let dx = 0; dx < kit.width; dx++) {
        if (!kitHasCell(kit, dx, dy)) continue;
        buildingBodyCells.add((by + dy) * W + (bx + dx));
      }
    }
    placedBuildings.push({ kitId: kid, kit, x: bx, y: by, label: b.label, stoodOnWater });
  }

  // 5. Stamps (trees, stalls, props, rocks, caves, docks, boats, ships, waterwheels)
  const reservedDoorFronts = new Set<string>();
  for (const pb of placedBuildings) {
    for (const dc of buildingDoorCells(pb.kit, pb.x, pb.y)) reservedDoorFronts.add(`${dc.x},${dc.y}`);
  }
  for (const st of layout.stamps ?? []) {
    const kid = normKitId(tilesetId, st.kitId);
    const kit = kits.get(kid);
    if (!kit) {
      warnings.push(`unknown stamp kitId "${st.kitId}" skipped`);
      continue;
    }
    if (st.x < 0 || st.y < 0 || st.x + kit.width > W || st.y + kit.height > H) {
      warnings.push(`out-of-bounds stamp ${kid}@(${st.x},${st.y}) skipped`);
      continue;
    }
    if (stoneWallBands.some((wb) => hitsStoneWallBand(wb, st.x, st.y, kit.width, kit.height))) {
      warnings.push(`stamp ${kid}@(${st.x},${st.y}) overlaps stone wall band — skipped`);
      continue;
    }
    let blocksDoor = false;
    let hitsBuildingBody = false;
    let stampOnWater = false;
    for (let dy = 0; dy < kit.height; dy++) {
      for (let dx = 0; dx < kit.width; dx++) {
        if (!kitHasCell(kit, dx, dy)) continue;
        const gx = st.x + dx, gy = st.y + dy;
        const ci = gy * W + gx;
        if (isWaterTile(ts, map.lowerTiles[ci] ?? -1)) stampOnWater = true;
        const t = kit.rows[dy]?.upperTiles?.[dx] ?? kit.rows[dy]?.tiles?.[dx] ?? -1;
        const p = t >= 0 ? ts.passability[t] : undefined;
        const solid = p ? (!p.up || !p.down || !p.left || !p.right) : false;
        if (solid && reservedDoorFronts.has(`${gx},${gy}`)) blocksDoor = true;
        if (solid && buildingBodyCells.has(ci)) hitsBuildingBody = true;
      }
    }
    if (blocksDoor) {
      warnings.push(`stamp ${kid}@(${st.x},${st.y}) blocks a building doorway — skipped`);
      continue;
    }
    if (hitsBuildingBody) {
      warnings.push(`stamp ${kid}@(${st.x},${st.y}) overlaps a building body — skipped`);
      continue;
    }
    const rect = { x: st.x, y: st.y, w: kit.width, h: kit.height };
    const before = stampOnWater && structureRectFitsMap(rect, map) ? captureStructureTiles(map, rect) : undefined;
    stampKitDirect(map, kit, st.x, st.y, true, ts, options.lookKey);
    // 들판 자연 강가에서 bd-pick-riverside-mill-waterwheel 맨 아래 줄(석축 운하용 파란 물보라 기둥)이 풀밭에 떠 보이지 않게 정리한다.
    if (tilesetId === "beodeul_city" && kid === "bd-pick-riverside-mill-waterwheel") {
      const botY = st.y + kit.height - 1;
      let anyDryBot = false;
      for (let dx = 0; dx < kit.width; dx++) {
        if (!isWaterTile(ts, map.lowerTiles[botY * W + st.x + dx] ?? -1)) { anyDryBot = true; break; }
      }
      if (anyDryBot) {
        for (let dx = 0; dx < kit.width; dx++) {
          const ci = botY * W + st.x + dx;
          map.upperTiles[ci] = -1;
          setLayerTileAt(map, 4, ci, -1);
        }
      }
    }
    // 배·보트·부표·물레방아·부두처럼 물 위에 의도적으로 놓인 소품은 structurePlacements 에 등록해
    // audit_terrain / repair_terrain 이 water-prop-conflict 로 오판해 삭제하지 않도록 보호한다.
    if (stampOnWater && before) {
      newPlacements.push(makeStructurePlacement(map, {
        kitId: kid,
        rect,
        before,
        source: "ai",
        ...(st.label?.trim() ? { label: st.label.trim() } : kit.name ? { label: kit.name } : {}),
      }));
    }
    stampedProps += 1;
  }

  // Record structurePlacements & named locations so downstream polishMapTerrain / audit_terrain / doorHouse / indoor linking recognize canvas structures
  const existingPlacements = (map.structurePlacements ?? []).filter((pl) => pl.source !== "ai");
  map.structurePlacements = [...existingPlacements, ...newPlacements];

  // 5b. 마감 패스:
  // - 버들항(beodeul_city): 물 깊이·돌둑/자연둑 + 외곽 수림 프레이밍 + 길↔광장·풀밭 유기 블렌딩 + 바닥 꾸밈·풀 결(2층)
  // - 그 외 20개 전 야외 칩셋: 건물·표면 중첩 뒤 남은 모든 하층 오토타일 경계 재정렬(audit_terrain autotile-seam 0 보장)
  const protectedStructCells = new Set<number>();
  for (const pl of map.structurePlacements) {
    for (let y = pl.y; y < pl.y + pl.h; y++) {
      for (let x = pl.x; x < pl.x + pl.w; x++) {
        if (x >= 0 && y >= 0 && x < W && y < H) protectedStructCells.add(y * W + x);
      }
    }
  }
  if (tilesetId === "beodeul_city") {
    stampedProps += polishBeodeulCanvas(draft, map, ts, kits, placedBuildings, stoneWallBands, bridgeCells, options.lookKey, options.lookTaken);
    polishMapTerrain(map, ts, undefined, (x, y) => !protectedStructCells.has(y * W + x));
  } else {
    polishMapTerrain(map, ts, undefined, (x, y) => !protectedStructCells.has(y * W + x));
  }
  map.locations = (map.locations ?? []).filter((l) => !(l.tags ?? []).includes("canvas-building"));
  for (const b of placedBuildings) {
    const locName = b.label?.trim() || b.kit.name || b.kitId;
    if (locName) {
      const ent = entrancePartOf(b.kit);
      const note = ent
        ? `종류 ${b.kitId} · 문 (${b.x + ent.dx},${b.y + entranceStepDy(b.kit, ent)}) · 문 앞 접근칸 (${b.x + ent.dx},${b.y + b.kit.height})`
        : isSignatureBuildingKit(b.kitId)
          ? `종류 ${b.kitId} · 문 앞 접근칸 (${b.x + Math.floor(b.kit.width / 2)},${b.y + b.kit.height})`
          : `종류 ${b.kitId}`;
      addMapLocation(map, {
        name: locName,
        x: b.x,
        y: b.y,
        w: b.kit.width,
        h: b.kit.height,
        tags: ["canvas-building", b.kitId],
        note,
      });
    }
  }

  // 6. Machine checks: coverage, edge entrance, BFS reachability, overlaps & door fronts
  let grassOnly = 0, waterCells = 0, roadCells = 0, passableCells = 0;
  const edgeRoads: { x: number; y: number }[] = [];
  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) {
      const i = y * W + x;
      const lo = map.lowerTiles[i] ?? -1;
      const up = map.upperTiles[i] ?? -1;
      if (isWaterTile(ts, lo)) waterCells++;
      if (isRoadOrYardTile(ts, lo)) roadCells++;
      if (isBaseGrassTile(ts, lo, baseTileIds) && up < 0) grassOnly++;
      const walk = isPassable(draft, map, x, y);
      if (walk) {
        passableCells++;
        if ((x === 0 || y === 0 || x === W - 1 || y === H - 1) && isRoadOrYardTile(ts, lo)) edgeRoads.push({ x, y });
      }
    }
  }

  // Pick entrance: prefer south-center edge road, else any edge road, else south-center passable cell
  const cx = Math.floor(W / 2);
  edgeRoads.sort((a, b) => (b.y === H - 1 ? 1 : 0) - (a.y === H - 1 ? 1 : 0) || Math.abs(a.x - cx) - Math.abs(b.x - cx));
  let entrance: { x: number; y: number } | null = edgeRoads[0] ?? null;
  if (!entrance) {
    outer: for (let y = H - 1; y >= 0; y--) {
      for (let d = 0; d < W; d++) {
        for (const x of [cx + d, cx - d]) {
          if (x >= 0 && x < W && isPassable(draft, map, x, y)) { entrance = { x, y }; break outer; }
        }
      }
    }
  }

  const visited = new Uint8Array(W * H);
  let reachableCells = 0;
  if (entrance) {
    const q: number[] = [entrance.y * W + entrance.x];
    visited[entrance.y * W + entrance.x] = 1;
    let head = 0;
    while (head < q.length) {
      const cur = q[head++]!;
      reachableCells++;
      const ux = cur % W, uy = Math.floor(cur / W);
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
        const nx = ux + dx, ny = uy + dy;
        if (nx < 0 || ny < 0 || nx >= W || ny >= H) continue;
        const ni = ny * W + nx;
        if (visited[ni] || !isPassable(draft, map, nx, ny)) continue;
        visited[ni] = 1;
        q.push(ni);
      }
    }
  }

  let buildingOverlaps = 0;
  let buildingsOnWater = 0;
  let doorsTotal = 0;
  let doorsReachable = 0;
  let doorsOnRoad = 0;
  const doors: CanvasDoorRecord[] = [];
  const unreachableDoors: string[] = [];

  for (let a = 0; a < placedBuildings.length; a++) {
    const ba = placedBuildings[a]!;
    let hitsWater = Boolean(ba.stoodOnWater);
    if (!hitsWater && ba.stoodOnWater === undefined) {
      for (let dy = 0; dy < ba.kit.height && !hitsWater; dy++) {
        for (let dx = 0; dx < ba.kit.width; dx++) {
          const gx = ba.x + dx, gy = ba.y + dy;
          if (gx >= 0 && gy >= 0 && gx < W && gy < H && isWaterTile(ts, map.lowerTiles[gy * W + gx] ?? -1)) {
            hitsWater = true;
            break;
          }
        }
      }
    }
    const waterAllowed = ba.kitId === "bd-object:sig_stilt_boathouse";
    if (hitsWater && !waterAllowed) {
      buildingsOnWater++;
      errors.push(`building ${ba.kitId}@(${ba.x},${ba.y}) stands on water`);
    }
    for (let b = a + 1; b < placedBuildings.length; b++) {
      const bb = placedBuildings[b]!;
      if (buildingsCollide(ba, bb)) {
        buildingOverlaps++;
        errors.push(`buildings overlap: ${ba.kitId}@(${ba.x},${ba.y}) & ${bb.kitId}@(${bb.x},${bb.y})`);
      }
    }
    const ents = entrancePartsOf(ba.kit);
    if (ents.length === 1) {
      const ent = ents[0]!;
      const stepX = ba.x + ent.dx;
      const stepY = ba.y + entranceStepDy(ba.kit, ent);
      const frontX = ba.x + ent.dx;
      const frontY = ba.y + ba.kit.height;
      let doorY = Math.max(0, stepY - 1);
      for (let dy = 1; dy <= 3; dy++) {
        const ty = stepY - dy;
        if (ty >= 0 && !isPassable(draft, map, stepX, ty)) { doorY = ty; break; }
      }
      doors.push({
        piece: ba.kitId,
        name: ba.label?.trim() || ba.kit.name || ba.kitId,
        door: [stepX, doorY],
        step: [stepX, stepY],
        front: [frontX, frontY],
      });
      doorsTotal++;
      const inB = frontX >= 0 && frontY >= 0 && frontX < W && frontY < H;
      const reach = (inB && visited[frontY * W + frontX] === 1)
        || (stepX >= 0 && stepX < W && stepY >= 0 && stepY < H && visited[stepY * W + stepX] === 1)
        || (stepX >= 0 && stepX < W && stepY + 1 >= 0 && stepY + 1 < H && visited[(stepY + 1) * W + stepX] === 1);
      if (reach) doorsReachable++;
      else unreachableDoors.push(`${ba.kitId}@(${ba.x},${ba.y}) front=(${frontX},${frontY})`);
      if (inB && isRoadOrYardTile(ts, map.lowerTiles[frontY * W + frontX] ?? -1)) doorsOnRoad++;
    } else if (ents.length === 0 && isSignatureBuildingKit(ba.kitId)) {
      // 시그니처 건물(bd-object:sig_*): 별도 entrance 파트가 없으므로 하단 중앙 접근칸을 문 앞으로 등록한다.
      const baseName = ba.label?.trim() || ba.kit.name || ba.kitId;
      const midX = ba.x + Math.floor(ba.kit.width / 2);
      const frontY = ba.y + ba.kit.height;
      let frontX = midX;
      let reach = false;
      for (const ox of [0, -1, 1, -2, 2]) {
        const cx2 = midX + ox;
        if (cx2 < ba.x || cx2 >= ba.x + ba.kit.width || cx2 < 0 || cx2 >= W || frontY < 0 || frontY >= H) continue;
        if (visited[frontY * W + cx2] === 1) {
          frontX = cx2;
          reach = true;
          break;
        }
      }
      const doorY = Math.max(0, ba.y + ba.kit.height - 1);
      doors.push({
        piece: ba.kitId,
        name: baseName,
        door: [frontX, doorY],
        step: [frontX, doorY],
        front: [frontX, frontY],
      });
      doorsTotal++;
      const inB = frontX >= 0 && frontY >= 0 && frontX < W && frontY < H;
      if (reach || waterAllowed) doorsReachable++;
      else unreachableDoors.push(`${ba.kitId}@(${ba.x},${ba.y}) front=(${frontX},${frontY})`);
      if (inB && isRoadOrYardTile(ts, map.lowerTiles[frontY * W + frontX] ?? -1)) doorsOnRoad++;
    } else if (ents.length > 1) {
      // 다문 시가지 블록(bd-block-*): 도달 가능한 모든 문을 등록하고, 남쪽 가로변 문 기준으로 도달성을 집계한다.
      const baseName = ba.label?.trim() || ba.kit.name || ba.kitId;
      let anyReached = false;
      const bottomEnts = ents.filter((e) => e.dy === ba.kit.height - 1);
      const checked = bottomEnts.length ? bottomEnts : [entrancePartOf(ba.kit)!];
      for (const ent of ents) {
        const stepX = ba.x + ent.dx;
        const stepY = ba.y + ent.dy;
        const frontX = stepX;
        const frontY = ent.dy === ba.kit.height - 1 ? ba.y + ba.kit.height : stepY + 1;
        const inB = frontX >= 0 && frontY >= 0 && frontX < W && frontY < H;
        const reach = (inB && visited[frontY * W + frontX] === 1)
          || (stepX >= 0 && stepX < W && stepY >= 0 && stepY < H && visited[stepY * W + stepX] === 1);
        if (reach) {
          anyReached = true;
          doors.push({
            piece: ba.kitId,
            name: baseName,
            door: [stepX, Math.max(0, stepY - 1)],
            step: [stepX, stepY],
            front: [frontX, frontY],
          });
        }
      }
      const primary = checked[0]!;
      const pFrontX = ba.x + primary.dx;
      const pFrontY = ba.y + ba.kit.height;
      doorsTotal++;
      if (anyReached) {
        doorsReachable++;
      } else {
        doors.push({
          piece: ba.kitId,
          name: baseName,
          door: [pFrontX, Math.max(0, ba.y + primary.dy - 1)],
          step: [pFrontX, ba.y + primary.dy],
          front: [pFrontX, pFrontY],
        });
        unreachableDoors.push(`${ba.kitId}@(${ba.x},${ba.y}) front=(${pFrontX},${pFrontY})`);
      }
      if (pFrontX >= 0 && pFrontY >= 0 && pFrontX < W && pFrontY < H && isRoadOrYardTile(ts, map.lowerTiles[pFrontY * W + pFrontX] ?? -1)) {
        doorsOnRoad++;
      }
    }
  }

  if (unreachableDoors.length) warnings.push(`Unreachable building door(s): ${unreachableDoors.join(", ")}`);
  if (edgeRoads.length === 0) warnings.push("No road reaches a map edge — consider extending a main road to a map border.");

  const stats: VillageCanvasStats = {
    width: W,
    height: H,
    bareGrassPct: Math.round((grassOnly / Math.max(1, W * H)) * 1000) / 10,
    waterCells,
    roadCells,
    passableCells,
    reachableCells,
    reachRatioPct: Math.round((reachableCells / Math.max(1, passableCells)) * 1000) / 10,
    edgeRoadCount: edgeRoads.length,
    buildingsCount: placedBuildings.length,
    buildingOverlaps,
    buildingsOnWater,
    doorsTotal,
    doorsReachable,
    doorsOnRoad,
    stampedProps,
  };

  if (errors.length) {
    warnings.unshift(...errors.map((e) => `[canvas] ${e}`));
  }

  return {
    summary: `${map.name}: ${tilesetId} canvas (${W}×${H}, ${placedBuildings.length} buildings, ${stampedProps} props/walls/bridges, doors ${doorsReachable}/${doorsTotal} reachable, untouched ground ${stats.bareGrassPct}%)`,
    warnings,
    data: { mapId, tilesetId, entrance, doors, stats, errors },
  };
}
