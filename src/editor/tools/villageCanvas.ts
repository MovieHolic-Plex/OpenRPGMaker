// 칩셋 공용 얇은 평면 야외 캔버스 시공기(2026-12-01 탈빌더 방향 · 2026-12-04 전 칩셋 일반화 + lines + patch 모드).
// 절차적 배치 공식은 0%다 — 모델이 좌표·곡선 길·강·연못·건물·담장·가로수 열·소품을 직접 JSON 으로 쓰고,
// 이 모듈은 단일 draft 위에서 오토타일 재계산·지형 그룹/키트 칠하기·반복 줄 스탬프·겹침/물위/문앞 도달성·밀도 검사만 즉시 수행한다.
// 신규 생성(mode:"replace", 기본)과 기존 맵 배치 꾸미기(mode:"patch")를 모두 지원하며 전 평면 칩셋(44종)에 공통 적용된다.
import { isPassable } from "@/project/collision";
import { autotileEditTriggersGroup, shapeAutotileGroupAround } from "@/project/defaults/autotileEngine";
import { compactMapLayers, setLayerTileAt } from "@/project/mapLayers";
import type { GameMap, Project, StructureKitDef, TilesetDef } from "@/project/types";
import { CONSTRUCTION_TOOLS_V3 } from "./v3/constructionTools";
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
  /** true 면 직각 모서리와 직선 경로에 결정론적 유기 노이즈(둥근 모서리·살짝 굽은 경계)를 적용해 사각형 티를 없앤다. */
  readonly organic?: boolean;
  /** 가장자리 페더링 강도(0~3). >0 이면 바깥 1~2칸에 자연스러운 들쭉날쭉 경계를 넣는다. */
  readonly feather?: number;
}

export interface CanvasVignettePart {
  readonly kitId: string;
  readonly dx: number;
  readonly dy: number;
  readonly isBuilding?: boolean;
  /** true 면 성벽·건물·폐허 벽면 위에 바로 얹히는 4층 부착 장식(덩굴·이끼·벽등·횃불·깃발·현수막). */
  readonly wallMount?: boolean;
  readonly label?: string;
}

export interface CanvasVignette {
  readonly x: number;
  readonly y: number;
  readonly label?: string;
  /** 초점 아래에만 살짝 깔리는 유기적 마당/바닥(사각형 블록 금지 — 기본 organic:true 타원). */
  readonly apron?: {
    readonly material: string;
    readonly dx?: number;
    readonly dy?: number;
    readonly w: number;
    readonly h: number;
    readonly organic?: boolean;
  };
  /** 초점 건물(선택). 찍고 placedBuildings·문 도달성에 자동 등록된다. */
  readonly building?: { readonly kitId: string; readonly label?: string };
  /** 초점 주변에 밀착 배치할 소품·나무·간판·평상 등 상대 좌표 목록(자동 Y정렬). */
  readonly parts?: readonly CanvasVignettePart[];
  /** 기존 위층 물체와 겹치는 파츠는 건너뛴다(기본 true). */
  readonly avoidOverlap?: boolean;
}

export interface CanvasScatter {
  /** 섞어 놓을 나무·덤불·꽃·바위 키트 id 목록. */
  readonly kitIds: readonly string[];
  /** 'border'=맵 외곽 방풍림/수풀 마감 · 'rects'=지정 영역 · 'all'=맵 전체 빈 잔디. */
  readonly region?: "border" | "rects" | "all";
  /** region:'border' 일 때 외곽 깊이(칸, 기본 4). */
  readonly borderDepth?: number;
  /** region:'border' 일 때 적용할 변 목록(생략 시 N/S/E/W 전체). */
  readonly sides?: readonly ("N" | "S" | "E" | "W")[];
  /** region:'rects' 일 때 대상 사각형 목록. */
  readonly rects?: readonly CanvasRect[];
  /** 채움 밀도 0.05~0.85 (기본 0.28). */
  readonly density?: number;
  /** 중심/밑동 간 최소 간격(칸, 소수 허용. 생략 시 겹침 모드에 맞춰 자동). */
  readonly minSpacing?: number;
  /** 군락화 강도 0~1 (기본 0.65 — 등간격 대신 2~4그루 자연 무리 형성). */
  readonly clump?: number;
  /** true(기본)면 나무 수관·덤불이 3·4층(upperTiles/upperOverlayTiles)에 자연스럽게 겹쳐 울창한 숲·덤불 덩어리를 만든다. */
  readonly overlap?: boolean;
  /** true(기본)면 기본 잔디 위에만 밑동이 놓여 도로·물·마당을 침범하지 않는다(수관은 가장자리에 살짝 걸칠 수 있음). */
  readonly grassOnly?: boolean;
  /** 결정론적 씨앗(기본 1). */
  readonly seed?: number;
}

export interface CanvasWallRing {
  readonly x: number;
  readonly y: number;
  readonly w: number;
  readonly h: number;
  readonly style?: "mud" | "palace" | "fort";
  readonly gate?: { readonly x: number; readonly kitId?: string };
}

export interface CanvasStamp {
  readonly kitId: string;
  readonly x: number;
  readonly y: number;
  readonly label?: string;
  /** true 면 이미 위층 타일이 있는 칸과 겹칠 때 건너뛴다(patch 모드 기본 true). */
  readonly avoidOverlap?: boolean;
  /** true 면 앞줄 건물 뒤에 빽빽하게 겹쳐 서는 도시 스카이라인/배경 동(남쪽 문 도달성 검사 제외). */
  readonly background?: boolean;
  /** true 면 성벽·건물·폐허 벽면 위에 바로 얹히는 4층 부착 장식(덩굴·이끼·벽등·횃불·깃발·현수막). */
  readonly wallMount?: boolean;
}

export interface CanvasBuildingRowItem {
  readonly kitId: string;
  readonly label?: string;
  /** 이전 건물과의 가로 간격(칸, 생략 시 row.gap, 기본 0 = 도시 벽-맞댐 밀집 상가). */
  readonly gap?: number;
  /** 기준선(baselineY) 대비 앞뒤 들쑥날쑥 오프셋(칸, 예: -1 후퇴, +1 돌출). */
  readonly dy?: number;
  /** true 면 앞줄 건물 뒤 스카이라인/배경 동(남쪽 문 도달성 검사 제외). */
  readonly background?: boolean;
  /** 건물 앞·옆에 밀착시킬 소품·간판·자판기·화분·가로등(건물 원점 기준 dx, dy). */
  readonly props?: readonly CanvasVignettePart[];
}

export interface CanvasBuildingRow {
  /** 첫 건물 왼쪽 시작 x. */
  readonly x: number;
  /** 모든 건물의 앞벽 바닥선이 맞춰지는 기준 y (bottomY = y + h). 건물 높이가 달라도 앞벽이 자동 정렬된다. */
  readonly baselineY: number;
  /** 건물 사이 기본 가로 간격(칸, 기본 0 = 벽 맞댐 밀집 상가!). */
  readonly gap?: number;
  /** true 면 이 열 전체가 뒤편 스카이라인/배경 동(앞줄 건물 지붕이 아래 1~3줄 겹쳐도 정상 3/4 원근 처리). */
  readonly background?: boolean;
  /** 열 전체 아래·앞 보도/포장을 건물 폭에 맞춰 자동으로 깔아 준다(건물↔보도 어긋남 0). */
  readonly sidewalk?: {
    readonly material: string;
    /** 앞쪽 보도 깊이(칸, 기본 3). */
    readonly depth?: number;
    /** 좌우 추가 여유(칸, 기본 1). */
    readonly padX?: number;
    /** true(기본)면 건물 바닥 아래 2줄까지 함께 포장해 틈새 잔디를 없앤다. */
    readonly underBuildings?: boolean;
  };
  /** 왼쪽→오른쪽 순서대로 빽빽하게 채울 건물 목록. */
  readonly items: readonly CanvasBuildingRowItem[];
}

export interface CanvasLine {
  readonly kitId: string;
  readonly from: { readonly x: number; readonly y: number };
  readonly to: { readonly x: number; readonly y: number };
  /** 축 방향 간격(칸). 생략 시 가로/세로 방향 키트 크기 + gap. */
  readonly step?: number;
  /** 연속 배치 사이 추가 빈칸 수(기본 0). */
  readonly gap?: number;
  /** true 면 기존 위층 물체와 겹치는 칸은 건너뛴다(patch 모드 기본 true). */
  readonly avoidOverlap?: boolean;
}

export interface VillageCanvasLayout {
  readonly mode?: "replace" | "patch";
  readonly name?: string;
  readonly tilesetId?: string;
  readonly width?: number;
  readonly height?: number;
  readonly baseMaterial?: string;
  /** patch 모드에서 깨진/중복 상층 타일을 먼저 비울 사각형 목록. */
  readonly clearUpperRects?: readonly CanvasRect[];
  readonly surfaces?: readonly CanvasSurface[];
  readonly wallRings?: readonly CanvasWallRing[];
  /** 담장·생울타리·가로수·전봇대·2차선 도로 단면 등을 두 점 사이로 한 번에 반복 배치. */
  readonly lines?: readonly CanvasLine[];
  readonly bridges?: readonly CanvasStamp[];
  readonly buildings?: readonly CanvasStamp[];
  /** 도시·번화가용 벽-맞댐 밀집 상가/스카이라인 열(높이가 달라도 baselineY 기준 앞벽 자동 정렬 + 앞뒤 3/4 지붕 겹침 허용). */
  readonly buildingRows?: readonly CanvasBuildingRow[];
  /** 투명 비정형 비네트(건물+주변 소품/나무 묶음 + 선택적 유기적 마당). 사각형 블록 경계를 없앤다. */
  readonly vignettes?: readonly CanvasVignette[];
  readonly stamps?: readonly CanvasStamp[];
  /** 외곽 방풍림·군락 덤불·들꽃 등 유기적 포아송+군락 흩뿌리기(도로·물·건물·문 앞 자동 회피, Y깊이 정렬). */
  readonly scatter?: readonly CanvasScatter[];
}

export interface CanvasDoorRecord {
  readonly piece: string;
  readonly name: string;
  readonly door: readonly [number, number];
  readonly step: readonly [number, number];
  readonly front: readonly [number, number];
}

export interface CanvasPlacedBuilding {
  readonly kitId: string;
  readonly name: string;
  readonly x: number;
  readonly y: number;
  readonly w: number;
  readonly h: number;
  readonly door?: readonly [number, number];
  readonly front?: readonly [number, number];
}

export interface VillageCanvasStats {
  readonly width: number;
  readonly height: number;
  readonly bareGrassPct: number;
  readonly upperCoveragePct: number;
  readonly waterCells: number;
  readonly roadCells: number;
  readonly passableCells: number;
  readonly reachableCells: number;
  readonly reachRatioPct: number;
  readonly edgeRoadCount: number;
  readonly buildingsCount: number;
  readonly duplicateBuildingMax: number;
  readonly buildingOverlaps: number;
  readonly buildingsOnWater: number;
  readonly doorsTotal: number;
  readonly doorsReachable: number;
  readonly doorsOnRoad: number;
  readonly stampedProps: number;
  readonly skippedOverlaps: number;
  readonly layeredCells: number;
  readonly threeDeepCells: number;
}

export const VILLAGE_CANVAS_FORMAT =
  `{"mode":"replace","width":48,"height":40,"surfaces":[{"material":"<autotile/tileGroup/kit:id/tile:N>","paths":[{"points":[{"x":0,"y":20},{"x":47,"y":20}],"width":3}],"rects":[{"x":10,"y":12,"w":12,"h":8}]}],"lines":[{"kitId":"<fence/tree/road-kit>","from":{"x":2,"y":2},"to":{"x":44,"y":2},"gap":2}],"buildings":[{"kitId":"<building-kit>","x":8,"y":5,"label":"마을회관"}],"stamps":[{"kitId":"<prop-kit>","x":14,"y":12}]}`;

const RECT_ITEM = {
  type: "object",
  properties: { x: { type: "integer" }, y: { type: "integer" }, w: { type: "integer" }, h: { type: "integer" } },
  required: ["x", "y", "w", "h"],
} as const;

const POINT_ITEM = {
  type: "object",
  properties: { x: { type: "integer" }, y: { type: "integer" } },
  required: ["x", "y"],
} as const;

const STAMP_ITEM = {
  type: "object",
  properties: {
    kitId: { type: "string" },
    x: { type: "integer" },
    y: { type: "integer" },
    label: { type: "string" },
    avoidOverlap: { type: "boolean", description: "skip if upper footprint overlaps an existing object (default true in patch mode)" },
    wallMount: { type: "boolean", description: "true for wall-mounted decor (vines, ivy, moss, banners, wall-lanterns, torches) layered on Layer 4 over buildings/walls" },
  },
  required: ["kitId", "x", "y"],
} as const;

const LINE_ITEM = {
  type: "object",
  properties: {
    kitId: { type: "string", description: "fence, hedge, street tree, utility pole, or repeating road/paving kit id" },
    from: POINT_ITEM,
    to: POINT_ITEM,
    step: { type: "integer", description: "optional center-to-center cell step (defaults to kit width/height + gap)" },
    gap: { type: "integer", description: "optional extra empty cells between stamps (default 0)" },
    avoidOverlap: { type: "boolean", description: "skip individual stamps that collide with existing upperTiles (default true in patch mode)" },
  },
  required: ["kitId", "from", "to"],
} as const;

export const VILLAGE_CANVAS_SCHEMA = {
  type: "object",
  description:
    "(any outdoor flat chipset — joseon_baram, modern_city, jp_city, farm_valley, snow_north, desert_east, etc.) batch outdoor canvas authored directly in one call: paints surfaces (autotiles, tileGroups, kit:<terrain-kit>, or tile:<id>), repeats lines (fences, hedges, tree rows, 2-lane roads, poles), stamps wallRings/bridges/buildings/props, and verifies overlaps, door reachability & ground density. Use mode:'replace' to author a fresh map or mode:'patch' to richly dress an existing map while preserving events & layout.",
  properties: {
    mode: { type: "string", enum: ["replace", "patch"], description: "replace (default): build fresh map; patch: preserve existing map & events and layer surfaces/lines/buildings/stamps on top" },
    name: { type: "string" },
    tilesetId: { type: "string", description: "chipset id (defaults to target map's tileset or joseon_baram)" },
    width: { type: "integer", description: "map width in tiles (20–80; optional in patch mode)" },
    height: { type: "integer", description: "map height in tiles (16–80; optional in patch mode)" },
    baseMaterial: { type: "string", description: "optional base fill material replacing default ground (replace mode only)" },
    clearUpperRects: { type: "array", items: RECT_ITEM, description: "optional upper-layer cleanup rectangles (useful in patch mode to remove stray tiles or copy-pasted buildings before replacing)" },
    surfaces: {
      type: "array",
      description: "ground/water/road/sidewalk/yard/paddy/forest surfaces painted IN ORDER. Accepts autotile names, tileGroup ids/names (e.g. 'mc:lawn', 'mc:road'), 'kit:<terrainKitId>', or 'tile:<id>'.",
      items: {
        type: "object",
        properties: {
          material: { type: "string", description: "exact material name/id from read_village_canvas_catalog" },
          organic: { type: "boolean", description: "round corners & add subtle natural wobble to rects/paths so terrain does not look boxy" },
          feather: { type: "integer", description: "edge feathering strength (0–3) for natural grass/dirt transition" },
          rects: { type: "array", items: RECT_ITEM },
          ellipses: { type: "array", items: RECT_ITEM, description: "organic rounded ponds, groves, hills, plazas" },
          paths: {
            type: "array",
            description: "winding roads, rivers, stone avenues along polyline points",
            items: {
              type: "object",
              properties: {
                points: { type: "array", items: POINT_ITEM },
                width: { type: "integer", description: "path width in cells (1–8)" },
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
      description: "optional rectangular walled compounds (mud | palace | fort, Joseon wall kits) with optional south gate",
      items: {
        type: "object",
        properties: {
          x: { type: "integer" }, y: { type: "integer" }, w: { type: "integer" }, h: { type: "integer" },
          style: { type: "string", enum: ["mud", "palace", "fort"] },
          gate: { type: "object", properties: { x: { type: "integer" }, kitId: { type: "string" } }, required: ["x"] },
        },
        required: ["x", "y", "w", "h"],
      },
    },
    lines: {
      type: "array",
      items: LINE_ITEM,
      description: "repeating rows/columns of fences, hedges, trees, street lamps, utility poles, pavers, or road lane kits",
    },
    bridges: { type: "array", items: STAMP_ITEM, description: "bridges stamped over water (align road with deck rows)" },
    buildings: { type: "array", items: STAMP_ITEM, description: "distinct buildings & gates stamped on dry land (avoid copy-pasting 3+ identical kits)" },
    buildingRows: {
      type: "array",
      description: "dense urban shoulder-to-shoulder building rows (gap:0 default, auto-aligns mixed building heights to baselineY, optional auto-sidewalk, supports 3/4 back-to-front skyline roof stacking with background:true)",
      items: {
        type: "object",
        properties: {
          x: { type: "integer" },
          baselineY: { type: "integer", description: "shared bottom Y facade line (y + height) so mixed 5~12 tile tall buildings align flush along the street" },
          gap: { type: "integer", description: "default horizontal gap between buildings in tiles (0 = wall-to-wall dense urban block, 1 = tight alley)" },
          background: { type: "boolean", description: "true for rear skyline/backdrop row packed behind front-row shops (3/4 roof overlap allowed, skips door reachability check)" },
          sidewalk: {
            type: "object",
            properties: {
              material: { type: "string" },
              depth: { type: "integer" },
              padX: { type: "integer" },
              underBuildings: { type: "boolean" },
            },
            required: ["material"],
          },
          items: {
            type: "array",
            items: {
              type: "object",
              properties: {
                kitId: { type: "string" },
                label: { type: "string" },
                gap: { type: "integer" },
                dy: { type: "integer" },
                background: { type: "boolean" },
                props: {
                  type: "array",
                  items: {
                    type: "object",
                    properties: {
                      kitId: { type: "string" },
                      dx: { type: "integer" },
                      dy: { type: "integer" },
                      wallMount: { type: "boolean" },
                      label: { type: "string" },
                    },
                    required: ["kitId", "dx", "dy"],
                  },
                },
              },
              required: ["kitId"],
            },
          },
        },
        required: ["x", "baselineY", "items"],
      },
    },
    vignettes: {
      type: "array",
      description: "transparent irregular focal clusters (optional feathered apron + focal building + tightly coupled relative props/trees/signs) — eliminates boxy zone borders!",
      items: {
        type: "object",
        properties: {
          x: { type: "integer" },
          y: { type: "integer" },
          label: { type: "string" },
          apron: {
            type: "object",
            properties: {
              material: { type: "string" },
              dx: { type: "integer" },
              dy: { type: "integer" },
              w: { type: "integer" },
              h: { type: "integer" },
              organic: { type: "boolean" },
            },
            required: ["material", "w", "h"],
          },
          building: {
            type: "object",
            properties: { kitId: { type: "string" }, label: { type: "string" } },
            required: ["kitId"],
          },
          parts: {
            type: "array",
            items: {
              type: "object",
              properties: {
                kitId: { type: "string" },
                dx: { type: "integer" },
                dy: { type: "integer" },
                isBuilding: { type: "boolean" },
                wallMount: { type: "boolean" },
                label: { type: "string" },
              },
              required: ["kitId", "dx", "dy"],
            },
          },
          avoidOverlap: { type: "boolean" },
        },
        required: ["x", "y"],
      },
    },
    stamps: { type: "array", items: STAMP_ITEM, description: "trees, bushes, stalls, vehicles, benches, signs, rocks, docks, boats, props" },
    scatter: {
      type: "array",
      description: "organic clustered tree groves, perimeter forest framing, and undergrowth clumps (auto-avoids roads, water, buildings, door fronts; Y-sorted)",
      items: {
        type: "object",
        properties: {
          kitIds: { type: "array", items: { type: "string" } },
          region: { type: "string", enum: ["border", "rects", "all"] },
          borderDepth: { type: "integer" },
          sides: { type: "array", items: { type: "string", enum: ["N", "S", "E", "W"] } },
          rects: { type: "array", items: RECT_ITEM },
          density: { type: "number" },
          minSpacing: { type: "number", description: "minimum trunk/foot spacing in tiles (float ok; e.g. 1.8 for overlapping 3x4 tree canopies)" },
          clump: { type: "number" },
          overlap: { type: "boolean", description: "true (default): allow tree canopies & undergrowth to overlap smoothly across layer 3 (upperTiles) & layer 4 (upperOverlayTiles)" },
          grassOnly: { type: "boolean" },
          seed: { type: "integer" },
        },
        required: ["kitIds"],
      },
    },
  },
} as const;

const fillRegionTool = CONSTRUCTION_TOOLS_V3.find((t) => t.name === "fill_region")!;

const TALL_TREE_RE = /(?:tree|zelkova|ginkgo|pine|oak|apple|peach|cherry|pear|citrus|persimmon|bamboo|palm|cedar|willow|cypress|maple|birch|sakura|나무|가로수|느티|소나무|은행|벚꽃|대나무|오크)/i;
const FOLIAGE_OVERLAP_RE = /(?:tree|bush|hedge|azalea|shrub|zelkova|ginkgo|pine|oak|apple|peach|cherry|pear|citrus|persimmon|bamboo|palm|cedar|willow|cypress|maple|birch|sakura|flower|plant|grass|weed|fern|moss|reed|나무|가로수|덤불|관목|꽃|수풀|갈대|잡초|화단)/i;
const WALL_MOUNT_RE = /(?:out-ivy|ivy-wall|ivy-corner|vine-wall|sconce|wall-lamp|wall_lamp|lantern-wall|torch-wall|cav_torch|cav_moss|banner-hang|banner-aurora|furn-banner|crack-patch|벽\s*횃불|벽등|담쟁이|현수막)/i;

interface UpperStackEntry {
  readonly z: number;
  readonly tile: number;
  readonly solid: boolean;
  readonly foliage: boolean;
}

interface StampLayeredOptions {
  readonly isBuilding?: boolean;
  readonly isBridge?: boolean;
  readonly allowOverlap?: boolean;
  readonly wallMount?: boolean;
  readonly zBias?: number;
}

function isWallMountKit(kit: StructureKitDef): boolean {
  if (kit.width > 4 || kit.height > 3 || isBuildingKit(kit)) return false;
  return WALL_MOUNT_RE.test(`${kit.id} ${kit.name ?? ""}`);
}

function isBlockedTileInTileset(ts: TilesetDef, tile: number): boolean {
  if (tile < 0) return false;
  const p = ts.passability?.[tile];
  return !!p && !p.up && !p.down && !p.left && !p.right;
}

function isTallTreeKit(kit: StructureKitDef): boolean {
  if (kit.height < 3 || isBuildingKit(kit)) return false;
  return TALL_TREE_RE.test(`${kit.id} ${kit.name ?? ""}`);
}

function isFoliageOverlapKit(kit: StructureKitDef): boolean {
  if (isBuildingKit(kit)) return false;
  return FOLIAGE_OVERLAP_RE.test(`${kit.id} ${kit.name ?? ""}`);
}

/** 1×1~2×1 크기의 통행 가능한 바닥 장식(꽃·잡초·조약돌 등)은 2층(lowerOverlayTiles)에 깔아 3·4층 나무·소품과 자연스럽게 겹친다. */
function isGroundDecalKit(ts: TilesetDef, kit: StructureKitDef): boolean {
  if (kit.height !== 1 || kit.width > 2 || isBuildingKit(kit)) return false;
  if (/(?:fence|wall|gate|bridge|bench|sign|vehicle|car|truck|bus|pole|lamp|post|stall|crate|barrel|table|chair|울타리|담장|다리|벤치|표지|차량|기둥|가로등|상자|통)/i.test(`${kit.id} ${kit.name ?? ""}`)) {
    return false;
  }
  let hasUpper = false;
  for (const row of kit.rows) {
    if (row.tiles.some((t) => t >= 0)) return false;
    for (const u of row.upperTiles ?? []) {
      if (u < 0) continue;
      hasUpper = true;
      if (isBlockedTileInTileset(ts, u)) return false;
    }
  }
  return hasUpper;
}

/** 키트의 "지면 접촉 발자국(밑동·받침)" 칸 목록을 돌려준다 — 나무는 수관(위층)을 제외하고 맨 아래 줄기 칸만 발자국으로 본다. */
function kitFootCells(
  ts: TilesetDef,
  kit: StructureKitDef,
  x: number,
  y: number,
  W: number,
  H: number,
  isBuilding = false,
): { gx: number; gy: number; idx: number }[] {
  const out: { gx: number; gy: number; idx: number }[] = [];
  const add = (dx: number, dy: number) => {
    const gx = x + dx;
    const gy = y + dy;
    if (gx >= 0 && gy >= 0 && gx < W && gy < H) out.push({ gx, gy, idx: gy * W + gx });
  };

  if (isBuilding) {
    for (let dy = 0; dy < kit.rows.length; dy++) {
      const row = kit.rows[dy]!;
      const cols = Math.max(row.tiles.length, row.upperTiles?.length ?? 0);
      for (let dx = 0; dx < cols; dx++) {
        if ((row.tiles[dx] ?? -1) >= 0 || (row.upperTiles?.[dx] ?? -1) >= 0) add(dx, dy);
      }
    }
    return out;
  }

  if (isTallTreeKit(kit)) {
    const dy = kit.rows.length - 1;
    const row = kit.rows[dy];
    if (!row) return out;
    const cols = Math.max(row.tiles.length, row.upperTiles?.length ?? 0);
    // 3칸 이상 폭 나무는 가운데 줄기 열(1..w-2)만 단단한 밑동으로 잡아 좌우 수관이 겹칠 수 있게 한다.
    const xStart = cols >= 3 ? 1 : 0;
    const xEnd = cols >= 3 ? cols - 2 : cols - 1;
    for (let dx = xStart; dx <= xEnd; dx++) {
      if ((row.upperTiles?.[dx] ?? -1) >= 0 || (row.tiles[dx] ?? -1) >= 0) add(dx, dy);
    }
    if (!out.length) {
      for (let dx = 0; dx < cols; dx++) {
        if ((row.upperTiles?.[dx] ?? -1) >= 0 || (row.tiles[dx] ?? -1) >= 0) add(dx, dy);
      }
    }
    return out;
  }

  // 일반 소품·덤불·가로등·울타리: 일부 줄만 막혀 있으면 막힌 칸만 발자국, 아니면 맨 아래 줄이 발자국.
  const drawn: { dx: number; dy: number; blocked: boolean }[] = [];
  for (let dy = 0; dy < kit.rows.length; dy++) {
    const row = kit.rows[dy]!;
    const cols = Math.max(row.tiles.length, row.upperTiles?.length ?? 0);
    for (let dx = 0; dx < cols; dx++) {
      const up = row.upperTiles?.[dx] ?? -1;
      const lo = row.tiles[dx] ?? -1;
      if (up < 0 && lo < 0) continue;
      drawn.push({ dx, dy, blocked: (up >= 0 && isBlockedTileInTileset(ts, up)) || (lo >= 0 && isBlockedTileInTileset(ts, lo)) });
    }
  }
  if (!drawn.length) return out;
  const maxDy = Math.max(...drawn.map((c) => c.dy));
  const blockedCells = drawn.filter((c) => c.blocked);
  const partialBlocked = blockedCells.length > 0 && blockedCells.length < drawn.length && blockedCells.some((c) => c.dy === maxDy);
  const footList = partialBlocked ? blockedCells : drawn.filter((c) => c.dy === maxDy);
  for (const c of footList) add(c.dx, c.dy);
  return out;
}

/**
 * 4층(1층 바닥 · 2층 바닥덧그림 · 3층 상위 · 4층 상위덧그림) 깊이 정렬 합성기.
 * 나무 수관·덤불·건물 처마 앞뒤 소품이 3층/4층(필요 시 2층)에 자연스럽게 겹쳐 쌓이도록 Y-sort 로 조립한 뒤 한 번에 플러시한다.
 */
class CanvasLayerComposer {
  readonly stacks = new Map<number, UpperStackEntry[]>();
  readonly solidFoot = new Set<number>();
  readonly nonFoliageUpper = new Set<number>();
  readonly buildingFoot = new Set<number>();
  readonly buildingCore = new Set<number>();
  /** 건물 하단 벽(dy = h-2, 문 제외) — 1칸 폭 가로등·전봇대·표지판·자판기가 앞 보도에서 4층으로 겹칠 수 있게 허용. */
  readonly buildingLowerWall = new Set<number>();
  readonly bridgeCells = new Set<number>();
  private seq = 0;

  constructor(private readonly map: GameMap, private readonly ts: TilesetDef, seedExisting: boolean) {
    if (!seedExisting) return;
    const W = map.width;
    const H = map.height;
    for (let y = 0; y < H; y++) {
      for (let x = 0; x < W; x++) {
        const idx = y * W + x;
        const u3 = map.upperTiles[idx] ?? -1;
        const u4 = map.upperOverlayTiles?.[idx] ?? -1;
        if (u3 < 0 && u4 < 0) continue;
        const list: UpperStackEntry[] = [];
        const baseZ = y * 1024 - 200;
        if (u3 >= 0) {
          const solid = isBlockedTileInTileset(ts, u3);
          list.push({ z: baseZ, tile: u3, solid, foliage: false });
          if (solid) this.solidFoot.add(idx);
        }
        if (u4 >= 0) {
          const solid = isBlockedTileInTileset(ts, u4);
          list.push({ z: baseZ + 1, tile: u4, solid, foliage: false });
          if (solid) this.solidFoot.add(idx);
        }
        if (list.length) this.stacks.set(idx, list);
      }
    }
  }

  /** 기존 3·4층과 발자국 충돌 없이(단 수관·처마 겹침은 허용) 키트를 놓을 수 있는지 검사한다. */
  canStamp(kit: StructureKitDef, x: number, y: number, opts: StampLayeredOptions = {}): boolean {
    const W = this.map.width;
    const H = this.map.height;
    if (x < 0 || y < 0 || x + kit.width > W || y + kit.height > H) return false;

    // 1×1 바닥 장식(꽃·잡초): 2층이 비어 있고 건물·다리·물 위가 아니면 어디든 얹을 수 있다.
    if (!opts.isBuilding && !opts.isBridge && isGroundDecalKit(this.ts, kit)) {
      for (let dy = 0; dy < kit.rows.length; dy++) {
        const upper = kit.rows[dy]!.upperTiles;
        if (!upper) continue;
        for (let dx = 0; dx < upper.length; dx++) {
          if ((upper[dx] ?? -1) < 0) continue;
          const idx = (y + dy) * W + (x + dx);
          if (this.buildingFoot.has(idx) || this.bridgeCells.has(idx)) return false;
          if ((this.map.lowerOverlayTiles?.[idx] ?? -1) >= 0) return false;
          if (isWaterTile(this.ts, this.map.lowerTiles[idx] ?? -1)) return false;
        }
      }
      return true;
    }

    // 성벽·건물·폐허 벽면 부착 장식(덩굴·이끼·벽등·횃불·깃발·현수막): 건물 벽/발자국 위에 4층으로 바로 얹는다.
    const isWallMount = opts.wallMount === true || (!opts.isBuilding && !opts.isBridge && isWallMountKit(kit));
    if (isWallMount) {
      for (let dy = 0; dy < kit.rows.length; dy++) {
        const upper = kit.rows[dy]!.upperTiles;
        if (!upper) continue;
        for (let dx = 0; dx < upper.length; dx++) {
          if ((upper[dx] ?? -1) < 0) continue;
          const idx = (y + dy) * W + (x + dx);
          if (this.bridgeCells.has(idx)) return false;
          const existing = this.stacks.get(idx);
          if (existing && existing.length >= 2) return false;
        }
      }
      return true;
    }

    const foot = kitFootCells(this.ts, kit, x, y, W, H, opts.isBuilding);
    for (const f of foot) {
      if (this.solidFoot.has(f.idx) || this.buildingFoot.has(f.idx) || this.bridgeCells.has(f.idx)) return false;
    }

    const allowOverlap = opts.allowOverlap !== false;
    const foliage = isFoliageOverlapKit(kit);
    const slenderStreetFixture = !foliage && !opts.isBuilding && kit.width === 1 && kit.height <= 3;
    for (let dy = 0; dy < kit.rows.length; dy++) {
      const upper = kit.rows[dy]!.upperTiles;
      if (!upper) continue;
      for (let dx = 0; dx < upper.length; dx++) {
        const up = upper[dx] ?? -1;
        if (up < 0) continue;
        const idx = (y + dy) * W + (x + dx);
        if (this.bridgeCells.has(idx)) return false;
        if (!opts.isBuilding && this.buildingCore.has(idx)) {
          if (!(slenderStreetFixture && this.buildingLowerWall.has(idx))) return false;
        }
        // 나무·덤불 수관이 탁자·노점·우물·작물·벤치 같은 비식생 소품을 덮어 묻지 않도록 막는다.
        if (foliage && this.nonFoliageUpper.has(idx)) return false;
        const existing = this.stacks.get(idx);
        if (!existing?.length) continue;
        if (!allowOverlap) return false;
        // 3·4층(최대 2겹), 숲·덤불 밀집 구역은 2층(lowerOverlayTiles)이 비어 있고 막힌 칸이면 3겹까지 허용.
        const hasSolid = isBlockedTileInTileset(this.ts, up) || existing.some((e) => e.solid);
        const canUseL2 = foliage && existing.every((e) => e.foliage) && (this.map.lowerOverlayTiles?.[idx] ?? -1) < 0 && hasSolid;
        const maxDepth = canUseL2 ? 3 : 2;
        if (existing.length >= maxDepth) return false;
      }
    }
    return true;
  }

  stamp(kit: StructureKitDef, x: number, y: number, opts: StampLayeredOptions = {}): void {
    const W = this.map.width;
    const H = this.map.height;
    const isBuilding = opts.isBuilding === true;
    const isBridge = opts.isBridge === true;

    // 1×1 통행 바닥 장식(꽃·풀포기) → 2층(lowerOverlayTiles)
    if (!isBuilding && !isBridge && isGroundDecalKit(this.ts, kit)) {
      for (let dy = 0; dy < kit.rows.length; dy++) {
        const gy = y + dy;
        if (gy < 0 || gy >= H) continue;
        const upper = kit.rows[dy]!.upperTiles;
        if (!upper) continue;
        for (let dx = 0; dx < upper.length; dx++) {
          const up = upper[dx] ?? -1;
          const gx = x + dx;
          if (up < 0 || gx < 0 || gx >= W) continue;
          const idx = gy * W + gx;
          if ((this.map.lowerOverlayTiles?.[idx] ?? -1) < 0) setLayerTileAt(this.map, 2, idx, up);
        }
      }
      return;
    }

    // 3/4 시점 깊이: 지면에 닿는 맨 아래 행(y + height - 1)이 클수록(남쪽일수록) 앞에 그려진다.
    // 벽면 부착 장식(덩굴·벽등·횃불·깃발)은 부착 대상 건물/성벽의 최대 z 보다 항상 앞에 오게 올려 4층에 그린다!
    const isWallMount = opts.wallMount === true || (!isBuilding && !isBridge && isWallMountKit(kit));
    const bottomY = y + Math.max(1, kit.rows.length) - 1;
    let maxOverlapZ = -Infinity;
    if (isWallMount) {
      for (let dy = 0; dy < kit.rows.length; dy++) {
        const gy = y + dy;
        if (gy < 0 || gy >= H) continue;
        const upper = kit.rows[dy]!.upperTiles;
        if (!upper) continue;
        for (let dx = 0; dx < upper.length; dx++) {
          const gx = x + dx;
          if ((upper[dx] ?? -1) < 0 || gx < 0 || gx >= W) continue;
          const list = this.stacks.get(gy * W + gx);
          if (list) for (const e of list) if (e.z > maxOverlapZ) maxOverlapZ = e.z;
        }
      }
    }
    const baseZ = isBridge
      ? bottomY * 1024 - 512
      : bottomY * 1024 + (opts.zBias ?? 0) + ((this.seq++ & 255));
    const z = isWallMount && maxOverlapZ > -Infinity ? Math.max(baseZ, maxOverlapZ + 64) : baseZ;
    const foliage = isFoliageOverlapKit(kit);
    const ent = isBuilding ? entrancePartOf(kit) : undefined;

    for (let dy = 0; dy < kit.rows.length; dy++) {
      const gy = y + dy;
      if (gy < 0 || gy >= H) continue;
      const row = kit.rows[dy]!;
      const lower = row.tiles;
      const upper = row.upperTiles;
      const cols = Math.max(lower.length, upper?.length ?? 0);
      for (let dx = 0; dx < cols; dx++) {
        const gx = x + dx;
        if (gx < 0 || gx >= W) continue;
        const idx = gy * W + gx;
        const lo = lower[dx] ?? -1;
        const up = upper?.[dx] ?? -1;
        if (lo >= 0) this.map.lowerTiles[idx] = lo;
        if (up >= 0) {
          const entry: UpperStackEntry = {
            z,
            tile: up,
            solid: isBlockedTileInTileset(this.ts, up),
            foliage,
          };
          const list = this.stacks.get(idx);
          if (list) list.push(entry);
          else this.stacks.set(idx, [entry]);
          if (!foliage && !isBuilding && !isBridge) this.nonFoliageUpper.add(idx);
        }
        if (isBridge && (lo >= 0 || up >= 0)) this.bridgeCells.add(idx);
        if (isBuilding && (lo >= 0 || up >= 0)) {
          this.buildingFoot.add(idx);
          // 건물의 가운데 벽/창문 칸은 나무·덤불이 덮지 못하게 보호하고, 최상단 처마(dy=0)와 문 없는 하단 끝줄은 앞뒤 겹침 허용
          const isTopEave = dy === 0;
          const isBottomTrim = dy === kit.rows.length - 1 && kit.rows.length >= 4 && (!ent || Math.abs(dx - ent.dx) > 1);
          const isLowerWall = dy === kit.rows.length - 2 && kit.rows.length >= 5 && (!ent || Math.abs(dx - ent.dx) > 1);
          if (!isTopEave && !isBottomTrim) this.buildingCore.add(idx);
          if (isLowerWall) this.buildingLowerWall.add(idx);
        }
      }
    }

    if (!isBridge && !isWallMount) {
      for (const f of kitFootCells(this.ts, kit, x, y, W, H, isBuilding)) {
        this.solidFoot.add(f.idx);
      }
    }
  }

  /** 모인 모든 칸 스택을 깊이(z) 오름차순으로 정렬해 실제 2·3·4층에 기록한다. */
  flush(): { layeredCells: number; threeDeepCells: number } {
    let layeredCells = 0;
    let threeDeepCells = 0;
    for (const [idx, raw] of this.stacks) {
      if (!raw.length) continue;
      raw.sort((a, b) => a.z - b.z);
      const dedup: UpperStackEntry[] = [];
      for (const e of raw) {
        if (!dedup.length || dedup[dedup.length - 1]!.tile !== e.tile) dedup.push(e);
      }
      if (dedup.length === 1) {
        this.map.upperTiles[idx] = dedup[0]!.tile;
        if (this.map.upperOverlayTiles) this.map.upperOverlayTiles[idx] = -1;
      } else if (dedup.length === 2) {
        this.map.upperTiles[idx] = dedup[0]!.tile;
        setLayerTileAt(this.map, 4, idx, dedup[1]!.tile);
        layeredCells += 1;
      } else {
        const n = dedup.length;
        const a = dedup[n - 3]!;
        const b = dedup[n - 2]!;
        const c = dedup[n - 1]!;
        if ((this.map.lowerOverlayTiles?.[idx] ?? -1) < 0 && (a.solid || b.solid || c.solid)) {
          setLayerTileAt(this.map, 2, idx, a.tile);
          this.map.upperTiles[idx] = b.tile;
          setLayerTileAt(this.map, 4, idx, c.tile);
          threeDeepCells += 1;
        } else {
          this.map.upperTiles[idx] = b.tile;
          setLayerTileAt(this.map, 4, idx, c.tile);
        }
        layeredCells += 1;
      }
    }
    compactMapLayers(this.map);
    return { layeredCells, threeDeepCells };
  }
}

function normKitId(tilesetId: string, raw: string): string {
  const s = String(raw ?? "").trim();
  const prefix = `kit:${tilesetId}/`;
  if (s.startsWith(prefix)) return s.slice(prefix.length);
  if (s.startsWith("kit:")) {
    const slash = s.indexOf("/");
    return slash >= 0 ? s.slice(slash + 1) : s.slice(4);
  }
  return s;
}

function isWaterTile(ts: TilesetDef, tile: number): boolean {
  if (tile < 0) return false;
  for (const ag of ts.autotileGroups ?? []) {
    if (/water|pool|bog|pond|river|lake|sea/i.test(ag.id) && ag.memberTileIds.includes(tile)) return true;
  }
  if (ts.id === "modern_city" && tile === 23) return true;
  const meta = ts.tileMeta?.[tile];
  return meta?.role === "water" || !!meta?.tags?.some((t: string) => /water|river|pond|lake|sea/i.test(t));
}

function isRoadOrYardTile(ts: TilesetDef, tile: number): boolean {
  if (tile < 0) return false;
  for (const ag of ts.autotileGroups ?? []) {
    if (/road|yard|slab|palace_court|trail|sidewalk|curb|pave|path|street|dirt|lane|cobble/i.test(ag.id) && ag.memberTileIds.includes(tile)) return true;
  }
  for (const tg of ts.tileGroups ?? []) {
    if (/road|sidewalk|curb|crosswalk|brick|pave|yard|path|plaza|street|alley|dirt|lane|cobble/i.test(tg.id) && tg.tileIds.includes(tile)) return true;
  }
  if (ts.id === "joseon_baram" && tile >= 4 && tile <= 7) return true;
  if (ts.id === "modern_city" && ((tile >= 1 && tile <= 16) || (tile >= 20 && tile <= 22) || (tile >= 77 && tile <= 92))) return true;
  const meta = ts.tileMeta?.[tile];
  return meta?.role === "road" || !!meta?.tags?.some((t: string) => /road|sidewalk|pave|plaza|asphalt|path|curb|dirt|cobble/i.test(t));
}

function isBaseGrassTile(ts: TilesetDef, tile: number): boolean {
  if (tile < 0) return false;
  if (ts.id === "joseon_baram") return tile >= 0 && tile <= 3;
  if (ts.id === "modern_city") {
    if (tile === 17 || tile === 18 || tile === 10743) return true;
    for (const tg of ts.tileGroups ?? []) {
      if (tg.id === "mc:lawn" && tg.tileIds.includes(tile)) return true;
    }
    return false;
  }
  if (isWaterTile(ts, tile) || isRoadOrYardTile(ts, tile)) return false;
  const meta = ts.tileMeta?.[tile];
  if (meta?.tags?.some((t: string) => /^(?:grass|meadow|lawn|snow|sand|desert|tundra|moss|잔디|풀|눈|눈밭|모래|설원|사막|초원)$/i.test(t))) return true;
  if (meta?.role === "terrain" && meta?.passage === "passable") return true;
  return false;
}

function kitsOfTileset(ts: TilesetDef): Map<string, StructureKitDef> {
  return new Map((ts.structureKits ?? []).map((k) => [k.id, k]));
}

function entrancePartOf(k: StructureKitDef) {
  const parts = (k as unknown as { parts?: { id?: string; kind: string; dx: number; dy: number; w?: number; h?: number }[] }).parts ?? [];
  return parts.find((p) => p.kind === "entrance" && p.id === "door") ?? parts.find((p) => p.kind === "entrance");
}

function cellHash(x: number, y: number): number {
  let h = (x * 374761393 + y * 668265263) >>> 0;
  h = ((h ^ (h >>> 13)) * 1274126177) >>> 0;
  return (h ^ (h >>> 16)) >>> 0;
}

function cellsForRect(W: number, H: number, r: CanvasRect): { x: number; y: number }[] {
  const out: { x: number; y: number }[] = [];
  const x0 = Math.max(0, Math.floor(r.x));
  const y0 = Math.max(0, Math.floor(r.y));
  const x1 = Math.min(W, Math.floor(r.x + r.w));
  const y1 = Math.min(H, Math.floor(r.y + r.h));
  for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) out.push({ x, y });
  return out;
}

function cellsForEllipse(W: number, H: number, r: CanvasRect): { x: number; y: number }[] {
  const out: { x: number; y: number }[] = [];
  const rx = Math.max(0.5, r.w / 2);
  const ry = Math.max(0.5, r.h / 2);
  const cx = r.x + rx;
  const cy = r.y + ry;
  const x0 = Math.max(0, Math.floor(r.x));
  const y0 = Math.max(0, Math.floor(r.y));
  const x1 = Math.min(W, Math.ceil(r.x + r.w));
  const y1 = Math.min(H, Math.ceil(r.y + r.h));
  for (let y = y0; y < y1; y++) {
    for (let x = x0; x < x1; x++) {
      const dx = (x + 0.5 - cx) / rx;
      const dy = (y + 0.5 - cy) / ry;
      if (dx * dx + dy * dy <= 1.0) out.push({ x, y });
    }
  }
  return out;
}

function cellsForPath(W: number, H: number, p: CanvasPath): { x: number; y: number }[] {
  const pts = p.points ?? [];
  if (!pts.length) return [];
  const width = Math.max(1, Math.min(8, Math.floor(p.width ?? 2)));
  const halfLo = Math.floor((width - 1) / 2);
  const halfHi = width - 1 - halfLo;
  const seen = new Set<number>();
  const out: { x: number; y: number }[] = [];
  const mark = (cx: number, cy: number) => {
    for (let dy = -halfLo; dy <= halfHi; dy++) {
      for (let dx = -halfLo; dx <= halfHi; dx++) {
        const gx = cx + dx, gy = cy + dy;
        if (gx < 0 || gy < 0 || gx >= W || gy >= H) continue;
        const idx = gy * W + gx;
        if (seen.has(idx)) continue;
        seen.add(idx);
        out.push({ x: gx, y: gy });
      }
    }
  };
  for (let i = 0; i < pts.length; i++) {
    const a = pts[i]!;
    const b = pts[i + 1] ?? a;
    const steps = Math.max(1, Math.abs(b.x - a.x), Math.abs(b.y - a.y));
    for (let s = 0; s <= steps; s++) {
      const gx = Math.round(a.x + ((b.x - a.x) * s) / steps);
      const gy = Math.round(a.y + ((b.y - a.y) * s) / steps);
      mark(gx, gy);
    }
  }
  return out;
}

function smoothNoise2D(x: number, y: number, scale = 4, seed = 1): number {
  const fx = x / scale;
  const fy = y / scale;
  const ix = Math.floor(fx);
  const iy = Math.floor(fy);
  const tx = fx - ix;
  const ty = fy - iy;
  const ux = tx * tx * (3 - 2 * tx);
  const uy = ty * ty * (3 - 2 * ty);
  const h = (gx: number, gy: number) => ((cellHash(gx + seed * 97, gy + seed * 193) & 0xffff) / 0xffff);
  const a = h(ix, iy);
  const b = h(ix + 1, iy);
  const c = h(ix, iy + 1);
  const d = h(ix + 1, iy + 1);
  return (a * (1 - ux) + b * ux) * (1 - uy) + (c * (1 - ux) + d * ux) * uy;
}

function cellsForOrganicRect(W: number, H: number, r: CanvasRect, feather: number): { x: number; y: number }[] {
  const out: { x: number; y: number }[] = [];
  const f = Math.max(1, Math.min(3, Math.round(feather || 1)));
  const x0 = Math.max(0, Math.floor(r.x) - 1);
  const y0 = Math.max(0, Math.floor(r.y) - 1);
  const x1 = Math.min(W, Math.ceil(r.x + r.w) + 1);
  const y1 = Math.min(H, Math.ceil(r.y + r.h) + 1);
  const cx = r.x + r.w / 2;
  const cy = r.y + r.h / 2;
  const hw = Math.max(1, r.w / 2);
  const hh = Math.max(1, r.h / 2);
  for (let y = y0; y < y1; y++) {
    for (let x = x0; x < x1; x++) {
      // Superellipse (p=3.2) rounds sharp 90° box corners while preserving usable interior area
      const nx = Math.abs((x + 0.5 - cx) / hw);
      const ny = Math.abs((y + 0.5 - cy) / hh);
      const superDist = Math.pow(Math.pow(nx, 3.2) + Math.pow(ny, 3.2), 1 / 3.2);
      const n = (smoothNoise2D(x, y, 3.2, 17) - 0.5) * (0.22 * f);
      if (superDist + n <= 1.0) out.push({ x, y });
    }
  }
  return out;
}

function cellsForOrganicEllipse(W: number, H: number, r: CanvasRect, feather: number): { x: number; y: number }[] {
  const out: { x: number; y: number }[] = [];
  const f = Math.max(1, Math.min(3, Math.round(feather || 1)));
  const rx = Math.max(0.5, r.w / 2);
  const ry = Math.max(0.5, r.h / 2);
  const cx = r.x + rx;
  const cy = r.y + ry;
  const x0 = Math.max(0, Math.floor(r.x) - 1);
  const y0 = Math.max(0, Math.floor(r.y) - 1);
  const x1 = Math.min(W, Math.ceil(r.x + r.w) + 1);
  const y1 = Math.min(H, Math.ceil(r.y + r.h) + 1);
  for (let y = y0; y < y1; y++) {
    for (let x = x0; x < x1; x++) {
      const dx = (x + 0.5 - cx) / rx;
      const dy = (y + 0.5 - cy) / ry;
      const dist = Math.hypot(dx, dy);
      const n = (smoothNoise2D(x, y, 3.0, 29) - 0.5) * (0.28 * f);
      if (dist + n <= 1.0) out.push({ x, y });
    }
  }
  return out;
}

function cellsForOrganicPath(W: number, H: number, p: CanvasPath): { x: number; y: number }[] {
  const pts = p.points ?? [];
  if (pts.length < 2) return cellsForPath(W, H, p);
  const wobbled: { x: number; y: number }[] = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i]!;
    const b = pts[i + 1]!;
    const dx = b.x - a.x;
    const dy = b.y - a.y;
    const len = Math.hypot(dx, dy);
    const segs = Math.max(1, Math.floor(len / 5));
    const px = len > 0 ? -dy / len : 0;
    const py = len > 0 ? dx / len : 0;
    for (let s = 0; s < segs; s++) {
      const t = s / segs;
      const bx = a.x + dx * t;
      const by = a.y + dy * t;
      // Keep exact start/end endpoints pinned so map-edge/bridge joints stay aligned
      const isEndpoint = (i === 0 && s === 0);
      const disp = isEndpoint ? 0 : Math.sin(t * Math.PI) * ((smoothNoise2D(bx, by, 4.5, 41) - 0.5) * 3.0);
      wobbled.push({ x: Math.round(bx + px * disp), y: Math.round(by + py * disp) });
    }
  }
  wobbled.push(pts[pts.length - 1]!);
  return cellsForPath(W, H, { points: wobbled, width: p.width });
}

type ResolvedDirectSurface =
  | { readonly kind: "tiles"; readonly tileIds: readonly number[] }
  | { readonly kind: "kit"; readonly kit: StructureKitDef };

function resolveDirectSurface(ts: TilesetDef, kits: Map<string, StructureKitDef>, material: string): ResolvedDirectSurface | undefined {
  const raw = material.trim().replace(/^[`"']+|[`"']+$/g, "").trim();
  if (!raw) return undefined;
  const tileMatch = /^(?:tile:)?(\d+)$/i.exec(raw);
  if (tileMatch) {
    const tid = Number(tileMatch[1]);
    if (Number.isInteger(tid) && tid >= 0 && tid < ts.count) return { kind: "tiles", tileIds: [tid] };
  }
  const normKit = normKitId(ts.id, raw);
  const kitHit = raw.startsWith("kit:") ? kits.get(normKit) : kits.get(raw);
  if (kitHit) return { kind: "kit", kit: kitHit };
  const lower = raw.toLowerCase();
  // mc:green 은 팔레트 묶음(잔디 17·18 + 꽃밭 19 + 모래길 22)이라 통째 해시하면 모래 바둑판이 된다 — 순수 잔디(17·18)만 칠한다.
  if (ts.id === "modern_city" && lower === "mc:green") {
    return { kind: "tiles", tileIds: [17, 18] };
  }
  // Autotile groups MUST resolve before tileGroups (many tilesets mirror the autotile name as a raw tileGroup of all 63 edge variants!)
  const ag = (ts.autotileGroups ?? []).find((g) => g.id.toLowerCase() === lower || g.name.toLowerCase() === lower || g.name.toLowerCase().includes(lower));
  if (ag && ag.memberTileIds.length) {
    const body = ag.variantMap[String((ag.neighborhood ?? 4) === 8 ? 255 : 15)] ?? ag.memberTileIds[0]!;
    return { kind: "tiles", tileIds: [body] };
  }
  const tg = (ts.tileGroups ?? []).find((g) => g.id.toLowerCase() === lower || g.name.toLowerCase() === lower || g.name.toLowerCase().includes(lower));
  if (tg && tg.tileIds.length) return { kind: "tiles", tileIds: tg.tileIds };
  return undefined;
}

/** fill_region 이 지원하지 않는 tileGroup / tile:<n> / terrain kit:<id> 표면을 직접 칠하고 주변 오토타일을 자동 정합한다. */
function paintDirectSurface(
  map: GameMap,
  ts: TilesetDef,
  resolved: ResolvedDirectSurface,
  cells: readonly { x: number; y: number }[],
): void {
  if (!cells.length) return;
  const W = map.width;
  const minX = Math.min(...cells.map((c) => c.x));
  const minY = Math.min(...cells.map((c) => c.y));
  const previous: number[] = [];
  const nextTiles: number[] = [];

  for (const c of cells) {
    const idx = c.y * W + c.x;
    const prev = map.lowerTiles[idx] ?? -1;
    previous.push(prev);
    let nextLo = prev;
    if (resolved.kind === "tiles") {
      const ids = resolved.tileIds;
      nextLo = ids.length === 1 ? ids[0]! : ids[cellHash(c.x, c.y) % ids.length]!;
      map.lowerTiles[idx] = nextLo;
    } else {
      const k = resolved.kit;
      const rx = ((c.x - minX) % k.width + k.width) % k.width;
      const ry = ((c.y - minY) % k.height + k.height) % k.height;
      const row = k.rows[ry];
      const lo = row?.tiles[rx] ?? -1;
      const up = row?.upperTiles?.[rx] ?? -1;
      if (lo >= 0) {
        map.lowerTiles[idx] = lo;
        nextLo = lo;
      }
      if (up >= 0) map.upperTiles[idx] = up;
    }
    nextTiles.push(nextLo);
  }

  for (const ag of ts.autotileGroups ?? []) {
    if ((ag.layer ?? "lower") !== "lower") continue;
    if (previous.some((prev, i) => autotileEditTriggersGroup(ag, prev, nextTiles[i]!))) {
      shapeAutotileGroupAround(map, ag, cells);
    }
  }
}

function paintSurface(
  draft: Project,
  map: GameMap,
  ts: TilesetDef,
  kits: Map<string, StructureKitDef>,
  s: CanvasSurface,
  errors: string[],
): void {
  const mat = String(s.material ?? "").trim().replace(/^[`"']+|[`"']+$/g, "").trim();
  if (!mat) return;
  const matLower = mat.toLowerCase();
  const exactAutotile = (ts.autotileGroups ?? []).some((g) => g.id.toLowerCase() === matLower || g.name.toLowerCase() === matLower);
  const isAutotileMat = exactAutotile || (ts.autotileGroups ?? []).some((g) => g.name.toLowerCase().includes(matLower));
  const wantsOrganic = Boolean(s.organic) || (typeof s.feather === "number" && s.feather > 0);
  // 비오토타일 사각 타일(tile:22, kit:asphalt/pave 등)에 organic/feather 흔들기를 걸면 16px 레고 계단이 생기므로 실제 오토타일에만 적용한다.
  const organic = wantsOrganic && isAutotileMat;
  const feather = organic ? (typeof s.feather === "number" && s.feather > 0 ? s.feather : 1) : 0;
  const directPreferred = organic || exactAutotile || /^(?:tile:\d+|\d+|kit:|[a-z]{2,3}:)/i.test(mat) || kits.has(mat);
  const direct = resolveDirectSurface(ts, kits, mat);

  const normPath = (raw: unknown): CanvasPath | null => {
    if (!raw || typeof raw !== "object") return null;
    const obj = raw as { points?: unknown[]; width?: number };
    const arr = Array.isArray(raw) ? raw : Array.isArray(obj.points) ? obj.points : null;
    if (!arr?.length) return null;
    const pts: { x: number; y: number }[] = [];
    for (const p of arr) {
      if (Array.isArray(p) && p.length >= 2) pts.push({ x: Number(p[0]), y: Number(p[1]) });
      else if (p && typeof p === "object" && "x" in p && "y" in p) pts.push({ x: Number((p as { x: number }).x), y: Number((p as { y: number }).y) });
    }
    return pts.length ? { points: pts, width: typeof obj.width === "number" ? obj.width : undefined } : null;
  };

  const runShape = (shape: "rect" | "ellipse" | "path", payload: CanvasRect | CanvasPath) => {
    if (!directPreferred) {
      try {
        if (shape === "path") {
          const p = payload as CanvasPath;
          fillRegionTool.run(draft, { mapId: map.id, path: p.points, width: Math.max(1, Math.min(8, Math.floor(p.width ?? 2))), material: mat });
        } else {
          const r = payload as CanvasRect;
          fillRegionTool.run(draft, { mapId: map.id, rect: { x: r.x, y: r.y, w: r.w, h: r.h }, material: mat, shape });
        }
        return;
      } catch (err) {
        if (!direct) {
          errors.push(`surface ${mat} ${shape}: ${err instanceof Error ? err.message : String(err)}`);
          return;
        }
      }
    }
    if (!direct) {
      errors.push(`unknown surface material "${mat}" for tileset ${ts.id}`);
      return;
    }
    const cells = shape === "rect"
      ? (organic ? cellsForOrganicRect(map.width, map.height, payload as CanvasRect, feather) : cellsForRect(map.width, map.height, payload as CanvasRect))
      : shape === "ellipse"
        ? (organic ? cellsForOrganicEllipse(map.width, map.height, payload as CanvasRect, feather) : cellsForEllipse(map.width, map.height, payload as CanvasRect))
        : (organic ? cellsForOrganicPath(map.width, map.height, payload as CanvasPath) : cellsForPath(map.width, map.height, payload as CanvasPath));
    paintDirectSurface(map, ts, direct, cells);
  };

  const rawAny = s as unknown as {
    rect?: CanvasRect; ellipse?: CanvasRect; path?: unknown; points?: unknown[]; width?: number;
    x?: number; y?: number; w?: number; h?: number; shape?: string;
  };
  let ranAny = false;
  for (const r of s.rects ?? (rawAny.rect ? [rawAny.rect] : [])) { runShape("rect", r); ranAny = true; }
  for (const e of s.ellipses ?? (rawAny.ellipse ? [rawAny.ellipse] : [])) { runShape("ellipse", e); ranAny = true; }
  const pathList = s.paths ?? (rawAny.path ? [rawAny.path] : rawAny.points ? [{ points: rawAny.points, width: rawAny.width }] : []);
  for (const p of pathList) {
    const np = normPath(p);
    if (np) { runShape("path", np); ranAny = true; }
  }
  if (!ranAny && typeof rawAny.x === "number" && typeof rawAny.y === "number" && typeof rawAny.w === "number" && typeof rawAny.h === "number") {
    runShape(rawAny.shape === "ellipse" ? "ellipse" : "rect", { x: rawAny.x, y: rawAny.y, w: rawAny.w, h: rawAny.h });
  }
}

export interface VillageCanvasCatalogOptions {
  readonly query?: string;
  readonly tag?: string;
  readonly maxPerGroup?: number;
}

const INDOOR_KIT_RE = /(?:^mc-in-|^mc-c-|-in-|실내|interior|bedroom|bathroom|kitchen|classroom|office-desk)/i;
const TREE_KIT_RE = /(?:tree|bush|hedge|azalea|shrub|zelkova|ginkgo|pine|sakura|cherry|willow|flower|plant|나무|가로수|덤불|관목|꽃|수풀)/i;
const FENCE_KIT_RE = /(?:fence|wall|hedge|railing|guardrail|barrier|gate|담장|울타리|생울타리|난간|옹벽|돌담)/i;
const VARIANT_SUFFIX_RE = /(?:-(?:cream|gray|rose|blue|green|red|beige|brown|white|dark|light|warm|cool|roof-[a-z0-9]+)|-[BC])$/i;

function isBuildingKit(k: StructureKitDef): boolean {
  const role = String(k.ai?.role ?? "");
  const tags = k.ai?.tags ?? [];
  return role === "building" || tags.includes("building") || /(?:^|-)bld-|^bd-house-/i.test(k.id);
}

function kitMatchesFilter(k: StructureKitDef, queryWords: readonly string[], tagLower: string): number {
  const tags = (k.ai?.tags ?? []).map((t) => t.toLowerCase());
  const hay = `${k.id} ${k.name ?? ""} ${k.ai?.description ?? ""} ${tags.join(" ")}`.toLowerCase();
  if (tagLower && !tags.some((t) => t === tagLower || t.includes(tagLower)) && !hay.includes(tagLower)) return -1;
  if (queryWords.length && !queryWords.every((w) => hay.includes(w))) return -1;
  let score = 0;
  if (tagLower && tags.includes(tagLower)) score += 10;
  if (tags.includes("country:kr")) score += 3;
  if (tags.includes("OGV2 감사 재작화") || tags.includes("Carbon 그림")) score += 2;
  return score;
}

/** 칩셋의 야외 재료·오토타일·키트 카탈로그(역할별 자동 압축). 조선은 359종 전용 사전을 유지하고, 나머지 43개 칩셋은 메타데이터에서 자동 생성한다. */
export function villageCanvasCatalog(ts: TilesetDef, options?: VillageCanvasCatalogOptions): string {
  const query = (options?.query ?? "").trim();
  const tag = (options?.tag ?? "").trim();
  if (ts.id === "joseon_baram" && !query && !tag) return joseonCanvasCatalog(ts);

  const maxPerGroup = Math.max(10, Math.min(80, options?.maxPerGroup ?? 48));
  const queryWords = query ? query.toLowerCase().split(/\s+/u).filter(Boolean) : [];
  const tagLower = tag.toLowerCase();
  const includeIndoor = queryWords.some((w) => /실내|indoor|interior|room/i.test(w));

  const lines: string[] = [
    `# Outdoor Village Canvas Catalog (chipset: ${ts.id} · ${ts.name ?? ts.id}, 16px flat cells)${tag ? ` [tag: ${tag}]` : ""}${query ? ` [query: "${query}"]` : ""}`,
    "Author a rich, varied, non-barren outdoor map using exact material IDs and kitIds below. Call read_village_canvas_catalog at most 1–2 times, then IMMEDIATELY call lay_village_canvas in one batch!",
    "",
    "## 1. Ground & Surface Materials (pass the exact backticked ID/name to surfaces[].material / baseMaterial)",
  ];

  const autotileMemberTiles = new Set<number>();
  for (const g of (ts.autotileGroups ?? []).slice(0, 24)) {
    for (const t of g.memberTileIds) autotileMemberTiles.add(t);
    const kindNote = (g.neighborhood ?? 4) === 8
      ? "47-blob autotile — smooth edges on grass, great with organic:true"
      : "4-dir autotile";
    lines.push(`- \`${g.id}\` — ${g.name} (${kindNote})`);
  }
  const OUTDOOR_TG_SKIP = /(?:interior|parking|building:|prop:|shadow|marking|floor-|wall-|:at-|curb|roadkit|^mc:green$)/i;
  for (const tg of (ts.tileGroups ?? []).filter((g) => {
    if (OUTDOOR_TG_SKIP.test(g.id)) return false;
    if (g.tileIds.length > 8 && g.tileIds.every((t) => autotileMemberTiles.has(t))) return false;
    return g.role === "terrain" || g.role === "water" || String(g.role) === "road" || /ground|road|sidewalk|lawn|brick|park|water|grass|dirt|sand|plaza|snow|pack|ice/i.test(g.id);
  }).slice(0, 20)) {
    lines.push(`- \`${tg.id}\` — ${tg.name} (${tg.tileIds.length} tile variants)`);
  }

  const terrainKits: { kit: StructureKitDef; score: number }[] = [];
  const buildings: { kit: StructureKitDef; score: number }[] = [];
  const trees: { kit: StructureKitDef; score: number }[] = [];
  const fences: { kit: StructureKitDef; score: number }[] = [];
  const props: { kit: StructureKitDef; score: number }[] = [];
  const includeNicheCourse = queryWords.some((w) => /course|운전|학원/i.test(w));

  for (const k of ts.structureKits ?? []) {
    const idAndTags = `${k.id} ${(k.ai?.tags ?? []).join(" ")} ${k.name ?? ""}`;
    if (!includeIndoor && INDOOR_KIT_RE.test(idAndTags)) continue;
    if (!includeNicheCourse && /-course-/i.test(k.id)) continue;
    let score = kitMatchesFilter(k, queryWords, tagLower);
    // tag 필터(예: country:kr) 시에도 일반 자연목·덤불·가로등·벤치·정류장은 함께 노출해 추가 검색 루프를 막는다.
    if (score < 0 && tagLower && !queryWords.length && !isBuildingKit(k) && /(?:park-tree|ginkgo|azalea|shrub|hedge|street-tree|shelter|busstop|bench|lamp|vending|mailbox|bike|planter)/i.test(k.id)) {
      score = 1;
    }
    if (score < 0) continue;
    const role = String(k.ai?.role ?? "");
    if (role === "terrain" || (k.rows.every((r) => !r.upperTiles || r.upperTiles.every((u) => u < 0)) && k.rows.some((r) => r.tiles.some((t) => t >= 0)))) {
      terrainKits.push({ kit: k, score });
    } else if (isBuildingKit(k)) {
      buildings.push({ kit: k, score });
    } else if (FENCE_KIT_RE.test(idAndTags) && k.width <= 6 && k.height <= 4) {
      fences.push({ kit: k, score });
    } else if (TREE_KIT_RE.test(idAndTags)) {
      trees.push({ kit: k, score });
    } else {
      props.push({ kit: k, score });
    }
  }

  const sortScored = (list: { kit: StructureKitDef; score: number }[]) =>
    list.sort((a, b) => b.score - a.score || a.kit.id.localeCompare(b.kit.id));

  if (terrainKits.length) {
    sortScored(terrainKits);
    lines.push("- Repeating Ground/Road Kits (flat non-autotile slabs — straight edges only, do NOT scatter with organic:true on bare grass!):");
    for (const { kit } of terrainKits.slice(0, 24)) {
      lines.push(`  - kit:${kit.id} (${kit.width}×${kit.height}) — ${kit.name ?? kit.id}`);
    }
  }
  if (ts.id === "modern_city") {
    lines.push("- Handy Korean urban/rural defaults: `mc-at-dirt-on-grass` (47-blob organic dirt road & rural yard on grass — smooth tufted edges, NO square blocks!), `mc-at-pave-on-grass` (47-blob eupnae stone paving on grass — crisp 3/4 curb for building aprons/bus stops), `kit:mc-prop-kr-compound-asphalt` (urban road asphalt — pair with `mc-sidewalk-curb` or `mc-prop-kr-road-4lane`/`mc-prop-kr-road-2lane-ns` in lines[], do NOT dump raw asphalt slabs onto grass), natural grass trees `mc-prop-park-tree-a` / `mc-prop-ginkgo-big-a` / `mc-ogv2-prop-street-tree-a/b` / `mc-ogv2-prop-ginkgo-a/b` / `mc-prop-azalea-a/b` (use `mc-prop-kr-street-*` ONLY on paved sidewalks!).");
  }

  // Collapse building color/letter variants so many distinct silhouettes fit in the catalog
  const seenBldBase = new Set<string>();
  sortScored(buildings);
  const dedupBuildings = buildings.filter(({ kit }) => {
    const base = kit.id.replace(VARIANT_SUFFIX_RE, "");
    if (seenBldBase.has(base)) return false;
    seenBldBase.add(base);
    return true;
  });

  const fmtKit = (k: StructureKitDef) => {
    const ent = entrancePartOf(k);
    const door = ent ? ` door(${ent.dx},${ent.dy}) front(x+${ent.dx},y+${k.height})` : "";
    return `- ${k.id} (${k.width}×${k.height}${door}) — ${k.name ?? k.id}`;
  };

  lines.push("", `## 2. Buildings (${dedupBuildings.length} distinct families${buildings.length > dedupBuildings.length ? `, ${buildings.length} total variants` : ""})`);
  for (const { kit } of dedupBuildings.slice(0, maxPerGroup)) lines.push(fmtKit(kit));

  sortScored(trees);
  lines.push("", `## 3. Trees, Bushes & Foliage (${trees.length})`);
  for (const { kit } of trees.slice(0, maxPerGroup)) lines.push(fmtKit(kit));

  sortScored(fences);
  lines.push("", `## 4. Fences, Walls, Hedges & Borders (great for lines[]) (${fences.length})`);
  for (const { kit } of fences.slice(0, maxPerGroup)) lines.push(fmtKit(kit));

  sortScored(props);
  lines.push("", `## 5. Street, Village & Theme Props (${props.length})`);
  for (const { kit } of props.slice(0, maxPerGroup)) lines.push(fmtKit(kit));

  lines.push(
    "",
    "## 6. Usage Rules (Build in ONE atomic call!)",
    "- New or full-remodel outdoor map: `lay_village_canvas({ mapId?, canvas: { mode:'replace', width, height, surfaces, buildingRows?, vignettes?, lines?, buildings?, stamps?, scatter? }, tilesetId })`.",
    "- Dense cities/casbahs: use `buildingRows:[{ x, baselineY, gap:0, background?:true, sidewalk?:{material,depth}, items:[{kitId, props?:[{kitId,dx,dy,wallMount?}]}] }]` to pack mixed-height buildings wall-to-wall with 3/4 rear skyline stacking (Layer 4 front over Layer 3 back).",
    "- Rural/fantasy towns: vary topology naturally — do NOT force a rectangular central plaza in every village! Use winding roadside lanes, T-junction hamlets, riverside strips, hillside clusters, or woodland clearings. Always use 47-blob autotiles (Section 1) with `organic:true` + `feather:1..2` for dirt paths/yards/ponds/paved aprons on grass (never raw square tiles/slabs in grass), `vignettes[]` (focal building + relative trees/benches/wallMount banners/vines/torches on Layer 4), and `scatter:[{region:'border', overlap:true, kitIds:[...]}]` for species-zoned interlocking multi-layer forests.",
    "- STOP browsing after 1–2 catalog calls — pick kits from above and call `lay_village_canvas` immediately!",
  );
  return lines.join("\n");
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
    `- Walls & Fences (or use wallRings / lines): ${fmt(["jb-wall_h", "jb-wall_v", "jb-palace_wall_h", "jb-palace_wall_v", "jb-fort_wall_h", "jb-fence_h", "jb-toldam", "jb-dolmadam", "jb-sarip"])}`,
    "",
    "## 4. Layout Rules (validated automatically)",
    "- Use `paths` (curved roads/rivers) and `ellipses` (ponds/forest clearings/hills) alongside `rects` so the village feels organic, not boxy.",
    "- Never overlap buildings with each other or with water. Every building's door front `(x+dx, y+H)` must be reachable on foot from a map-edge road.",
    `- JSON shape: ${VILLAGE_CANVAS_FORMAT}`,
  ].join("\n");
}

function stampWallRing(
  composer: CanvasLayerComposer,
  tilesetId: string,
  kits: Map<string, StructureKitDef>,
  wr: CanvasWallRing,
  errors: string[],
  placedBuildings: { kitId: string; kit: StructureKitDef; x: number; y: number; label?: string }[],
): number {
  const { x: rx, y: ry, w: rw, h: rh, gate } = wr;
  if (rw < 6 || rh < 6) {
    errors.push(`wallRing too small (${rx},${ry},${rw}x${rh}, min 6x6)`);
    return 0;
  }
  const style = wr.style ?? "mud";
  const prefix = style === "palace" ? "jb-palace_wall" : "jb-wall";
  const cNW = kits.has(`${prefix}_corner_nw`) ? `${prefix}_corner_nw` : kits.has(`${prefix}_nw`) ? `${prefix}_nw` : "jb-wall_corner_nw";
  const cNE = kits.has(`${prefix}_corner_ne`) ? `${prefix}_corner_ne` : kits.has(`${prefix}_ne`) ? `${prefix}_ne` : "jb-wall_corner_ne";
  const cSW = kits.has(`${prefix}_corner_sw`) ? `${prefix}_corner_sw` : kits.has(`${prefix}_sw`) ? `${prefix}_sw` : "jb-wall_corner_sw";
  const cSE = kits.has(`${prefix}_corner_se`) ? `${prefix}_corner_se` : kits.has(`${prefix}_se`) ? `${prefix}_se` : "jb-wall_corner_se";
  const wallH = style === "fort" && kits.has("jb-fort_wall_h") ? "jb-fort_wall_h" : kits.has(`${prefix}_h`) ? `${prefix}_h` : "jb-wall_h";
  const wallV = style === "fort" && kits.has("jb-fort_wall_v") ? "jb-fort_wall_v" : kits.has(`${prefix}_v`) ? `${prefix}_v` : "jb-wall_v";
  const topH = kits.get(wallH)?.height ?? 2;

  const gateKitId = gate ? normKitId(tilesetId, gate.kitId ?? (style === "palace" ? "jb-palace_gate_4" : style === "fort" ? "jb-fort_gate" : "jb-gate_solseul")) : undefined;
  const gateKit = gateKitId ? kits.get(gateKitId) : undefined;
  const gateX0 = gate && gateKit ? gate.x : -999;
  const gateX1 = gate && gateKit ? gate.x + gateKit.width - 1 : -999;

  let count = 0;
  const stamp = (kitId: string, x: number, y: number) => {
    const kit = kits.get(kitId);
    if (!kit) return;
    composer.stamp(kit, x, y);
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
    composer.stamp(gateKit, gate.x, gy, { isBuilding: true });
    placedBuildings.push({ kitId: gateKitId, kit: gateKit, x: gate.x, y: gy, label: gateKit.name });
    count += 1;
  }
  return count;
}

function stampLine(
  map: GameMap,
  ts: TilesetDef,
  composer: CanvasLayerComposer,
  tilesetId: string,
  kits: Map<string, StructureKitDef>,
  line: CanvasLine,
  defaultAvoidOverlap: boolean,
  warnings: string[],
): { stamped: number; skipped: number } {
  const kid = normKitId(tilesetId, line.kitId);
  const kit = kits.get(kid);
  if (!kit) {
    warnings.push(`unknown line kitId "${line.kitId}" skipped`);
    return { stamped: 0, skipped: 0 };
  }
  const dxTotal = line.to.x - line.from.x;
  const dyTotal = line.to.y - line.from.y;
  const dist = Math.hypot(dxTotal, dyTotal);
  const horizontal = Math.abs(dxTotal) >= Math.abs(dyTotal);
  const gap = Math.max(0, Math.floor(line.gap ?? 0));
  const step = Math.max(1, Math.floor(line.step ?? ((horizontal ? kit.width : kit.height) + gap)));
  const count = dist === 0 ? 1 : Math.floor(dist / step) + 1;
  const avoidOverlap = line.avoidOverlap ?? defaultAvoidOverlap;
  const isLowerOnly = kit.rows.every((r) => !r.upperTiles || r.upperTiles.every((u) => u < 0));

  let stamped = 0;
  let skipped = 0;
  const paintedLowerPts: { x: number; y: number }[] = [];
  for (let i = 0; i < count; i++) {
    const t = count === 1 ? 0 : (i * step) / dist;
    const gx = Math.round(line.from.x + dxTotal * Math.min(1, t));
    const gy = Math.round(line.from.y + dyTotal * Math.min(1, t));
    if (gx < 0 || gy < 0 || gx + kit.width > map.width || gy + kit.height > map.height) {
      skipped++;
      continue;
    }
    if (avoidOverlap && !isLowerOnly && !composer.canStamp(kit, gx, gy, { allowOverlap: true })) {
      skipped++;
      continue;
    }
    composer.stamp(kit, gx, gy);
    stamped++;
    if (isLowerOnly) {
      for (let ry = 0; ry < kit.height; ry++) {
        for (let rx = 0; rx < kit.width; rx++) paintedLowerPts.push({ x: gx + rx, y: gy + ry });
      }
    }
  }
  if (paintedLowerPts.length) {
    for (const ag of ts.autotileGroups ?? []) {
      if ((ag.layer ?? "lower") === "lower") shapeAutotileGroupAround(map, ag, paintedLowerPts);
    }
  }
  return { stamped, skipped };
}

function stampVignette(
  draft: Project,
  map: GameMap,
  ts: TilesetDef,
  composer: CanvasLayerComposer,
  tilesetId: string,
  kits: Map<string, StructureKitDef>,
  vig: CanvasVignette,
  placedBuildings: { kitId: string; kit: StructureKitDef; x: number; y: number; label?: string }[],
  errors: string[],
  warnings: string[],
): { stamped: number; skipped: number } {
  const W = map.width;
  const H = map.height;
  let stamped = 0;
  let skipped = 0;

  // 1. Optional organic feathered ground apron right under the focal cluster
  if (vig.apron?.material?.trim()) {
    const ax = vig.x + (vig.apron.dx ?? 0);
    const ay = vig.y + (vig.apron.dy ?? 0);
    const organic = vig.apron.organic !== false;
    paintSurface(draft, map, ts, kits, {
      material: vig.apron.material.trim(),
      organic,
      ...(organic ? { feather: 1 } : {}),
      ellipses: [{ x: ax, y: ay, w: vig.apron.w, h: vig.apron.h }],
    }, warnings);
  }

  // 2. Optional focal building at (vig.x, vig.y)
  if (vig.building?.kitId) {
    const kid = normKitId(tilesetId, vig.building.kitId);
    const kit = kits.get(kid);
    if (!kit) {
      errors.push(`vignette unknown building kitId "${vig.building.kitId}"`);
    } else if (vig.x < 0 || vig.y < 0 || vig.x + kit.width > W || vig.y + kit.height > H) {
      errors.push(`vignette building ${kid}@(${vig.x},${vig.y}) out of bounds ${W}x${H}`);
    } else {
      composer.stamp(kit, vig.x, vig.y, { isBuilding: true });
      placedBuildings.push({ kitId: kid, kit, x: vig.x, y: vig.y, label: vig.building.label ?? vig.label });
    }
  }

  // 3. Tightly coupled relative parts — layered across L2/L3/L4 with solid-foot protection so trees/bushes/props nestle cleanly around eaves!
  const resolvedParts: { part: CanvasVignettePart; kid: string; kit: StructureKitDef; gx: number; gy: number }[] = [];
  for (const part of vig.parts ?? []) {
    const kid = normKitId(tilesetId, part.kitId);
    const kit = kits.get(kid);
    if (!kit) {
      warnings.push(`vignette unknown part kitId "${part.kitId}" skipped`);
      continue;
    }
    const gx = vig.x + part.dx;
    const gy = vig.y + part.dy;
    if (gx < 0 || gy < 0 || gx + kit.width > W || gy + kit.height > H) {
      skipped++;
      continue;
    }
    resolvedParts.push({ part, kid, kit, gx, gy });
  }
  resolvedParts.sort((a, b) => (a.gy + a.kit.height) - (b.gy + b.kit.height) || a.gx - b.gx);

  const avoid = vig.avoidOverlap !== false;
  for (const item of resolvedParts) {
    if (item.part.isBuilding) {
      composer.stamp(item.kit, item.gx, item.gy, { isBuilding: true });
      placedBuildings.push({ kitId: item.kid, kit: item.kit, x: item.gx, y: item.gy, label: item.part.label ?? vig.label });
      continue;
    }
    if (avoid && !composer.canStamp(item.kit, item.gx, item.gy, { allowOverlap: true, wallMount: item.part.wallMount })) {
      skipped++;
      continue;
    }
    composer.stamp(item.kit, item.gx, item.gy, { wallMount: item.part.wallMount });
    stamped++;
  }
  return { stamped, skipped };
}

function stampScatter(
  map: GameMap,
  ts: TilesetDef,
  composer: CanvasLayerComposer,
  tilesetId: string,
  kits: Map<string, StructureKitDef>,
  sc: CanvasScatter,
  protectedCells: ReadonlySet<number>,
  warnings: string[],
): { stamped: number; skipped: number } {
  const W = map.width;
  const H = map.height;
  const resolvedKits = (sc.kitIds ?? [])
    .map((raw) => kits.get(normKitId(tilesetId, raw)))
    .filter((k): k is StructureKitDef => Boolean(k));
  if (!resolvedKits.length) {
    warnings.push(`scatter has no valid kitIds (${(sc.kitIds ?? []).join(", ")})`);
    return { stamped: 0, skipped: 0 };
  }

  const region = sc.region ?? "border";
  const borderDepth = Math.max(1, Math.min(12, Math.floor(sc.borderDepth ?? 4)));
  const sides = new Set(sc.sides?.length ? sc.sides : ["N", "S", "E", "W"]);
  const density = Math.max(0.03, Math.min(0.85, Number(sc.density ?? 0.32)));
  const clump = Math.max(0, Math.min(1, Number(sc.clump ?? 0.65)));
  const overlap = sc.overlap !== false;
  const grassOnly = sc.grassOnly !== false;
  const seed = Math.floor(Number(sc.seed ?? 1));
  const avgW = resolvedKits.reduce((s, k) => s + k.width, 0) / resolvedKits.length;
  const avgH = resolvedKits.reduce((s, k) => s + k.height, 0) / resolvedKits.length;
  const defaultSpacing = overlap
    ? (avgH >= 3 ? Math.max(1.6, avgW * 0.6) : Math.max(1.25, avgW * 0.78))
    : Math.max(2, Math.round(Math.max(avgW, avgH)) - 1);
  const explicitSpacing = sc.minSpacing != null ? Math.max(1, Number(sc.minSpacing)) : undefined;

  const inTarget = (x: number, y: number): boolean => {
    if (region === "all") return true;
    if (region === "rects") {
      return (sc.rects ?? []).some((r) => x >= r.x && y >= r.y && x < r.x + r.w && y < r.y + r.h);
    }
    // Organic undulating forest tongues (breaks boxy picture-frame borders by jutting inward in clumps!)
    const tongue = (smoothNoise2D(x, y, 8.0, seed + 13) - 0.45) * Math.max(3.5, borderDepth * 1.15);
    const fine = (smoothNoise2D(x, y, 3.8, seed + 29) - 0.5) * 2.0;
    const d = Math.max(1, Math.round(borderDepth + tongue + fine));
    if (sides.has("N") && y < d) return true;
    if (sides.has("S") && y >= H - d) return true;
    if (sides.has("W") && x < d) return true;
    if (sides.has("E") && x >= W - d) return true;
    return false;
  };

  // Collect candidate anchors scored by clumping noise + botanical species patch zoning (real groves, not catalog polka-dots!)
  const candidates: { x: number; y: number; kit: StructureKitDef; score: number }[] = [];
  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) {
      // Species patch zoning: smooth low-frequency noise selects species clusters with subtle edge mixing
      const patchField = smoothNoise2D(x, y, 7.5, seed + 41);
      const jitter = (((cellHash(x + seed * 17, y + seed * 53) & 0xff) / 255) - 0.5) * 0.28;
      const specIdx = Math.max(0, Math.min(resolvedKits.length - 1, Math.floor((patchField + jitter) * resolvedKits.length)));
      const kit = resolvedKits[specIdx]!;
      if (x + kit.width > W || y + kit.height > H) continue;
      const anchorX = x + Math.floor(kit.width / 2);
      const anchorY = y + kit.height - 1;
      if (!inTarget(anchorX, anchorY) && !inTarget(x, y)) continue;
      const hVal = (cellHash(x + seed * 31, y + seed * 71) & 0xffff) / 0xffff;
      const clumpNoise = smoothNoise2D(anchorX, anchorY, 4.5, seed + 5);
      const threshold = density * (1 - clump * 0.55 + clump * 1.55 * clumpNoise);
      if (hVal > threshold) continue;
      candidates.push({ x, y, kit, score: clumpNoise * 0.45 + hVal * 0.55 });
    }
  }
  candidates.sort((a, b) => b.score - a.score);

  const chosen: { x: number; y: number; kit: StructureKitDef; tx: number; ty: number }[] = [];
  let skipped = 0;
  for (const cand of candidates) {
    // Adaptive canopy-aware pairwise trunk spacing + anti-alignment stagger (breaks robotic rows/columns!)
    const tx = cand.x + (cand.kit.width - 1) / 2;
    const ty = cand.y + cand.kit.height - 1;
    const tooClose = chosen.some((p) => {
      const pairAuto = overlap
        ? Math.max(1.25, (cand.kit.width + p.kit.width) * 0.33)
        : defaultSpacing;
      let minDist = explicitSpacing != null ? (overlap ? Math.min(explicitSpacing, pairAuto) : explicitSpacing) : pairAuto;
      // Avoid robotic straight lines of identical trees along the exact same x or y row/column
      const sameAxis = Math.abs(p.tx - tx) < 0.5 || Math.abs(p.ty - ty) < 0.5;
      if (overlap && sameAxis && p.kit.id === cand.kit.id) minDist *= 1.55;
      else if (overlap && sameAxis) minDist *= 1.25;
      return Math.hypot(p.tx - tx, p.ty - ty) < minDist;
    });
    if (tooClose) continue;

    // Validate solid foot cells (trunk/base): MUST be on dry grass, never in water, road, yard, or door front.
    // Overhanging upper canopy (rows 0..h-2) MAY extend softly over lawn/bank/road edges, just never over doors or building walls!
    const foot = kitFootCells(ts, cand.kit, cand.x, cand.y, W, H, false);
    if (!foot.length) { skipped++; continue; }
    let ok = true;
    for (const f of foot) {
      const lo = map.lowerTiles[f.idx] ?? -1;
      if (protectedCells.has(f.idx) || isWaterTile(ts, lo)) { ok = false; break; }
      if (grassOnly && (isRoadOrYardTile(ts, lo) || !isBaseGrassTile(ts, lo))) { ok = false; break; }
    }
    if (ok) {
      // Keep doorway clear AND never let a blocked (impassable) canopy cell land on a road/yard/water cell (preserves walkability!)
      for (let dy = 0; dy < cand.kit.height && ok; dy++) {
        const upperRow = cand.kit.rows[dy]?.upperTiles;
        for (let dx = 0; dx < cand.kit.width && ok; dx++) {
          const idx = (cand.y + dy) * W + (cand.x + dx);
          if (protectedCells.has(idx)) { ok = false; break; }
          const up = upperRow?.[dx] ?? -1;
          if (up >= 0 && isBlockedTileInTileset(ts, up)) {
            const lo = map.lowerTiles[idx] ?? -1;
            if (isWaterTile(ts, lo) || (grassOnly && isRoadOrYardTile(ts, lo))) { ok = false; break; }
          }
        }
      }
    }
    if (!ok || !composer.canStamp(cand.kit, cand.x, cand.y, { allowOverlap: overlap })) {
      skipped++;
      continue;
    }
    chosen.push({ ...cand, tx, ty });
  }

  // Stamp top-to-bottom by bottom Y into the multi-layer depth composer
  chosen.sort((a, b) => (a.y + a.kit.height) - (b.y + b.kit.height) || a.x - b.x);
  let stamped = 0;
  for (const item of chosen) {
    if (!composer.canStamp(item.kit, item.x, item.y, { allowOverlap: overlap })) {
      skipped++;
      continue;
    }
    composer.stamp(item.kit, item.x, item.y);
    stamped++;
  }
  return { stamped, skipped };
}

interface PlacedBuildingEntry {
  readonly kitId: string;
  readonly kit: StructureKitDef;
  readonly x: number;
  readonly y: number;
  readonly label?: string;
  readonly background?: boolean;
}

/**
 * 도시·번화가 벽-맞댐 밀집 상가/스카이라인 열(`buildingRows[]`)을 baselineY 기준으로 조립한다.
 * - 높이가 다른 건물(5~12칸)도 앞벽 바닥선(`baselineY + dy`)이 자동으로 맞춰지고, 기본 `gap: 0` 으로 빈틈없이 붙는다.
 * - 뒤편 스카이라인 열(`background: true`)을 먼저(북→남) 찍고 앞줄 상가를 나중에 찍어 3·4층으로 3/4 원근 지붕 겹침을 자연스럽게 만든다.
 */
function stampBuildingRows(
  draft: Project,
  map: GameMap,
  ts: TilesetDef,
  composer: CanvasLayerComposer,
  tilesetId: string,
  kits: Map<string, StructureKitDef>,
  rows: readonly CanvasBuildingRow[],
  placedBuildings: PlacedBuildingEntry[],
  errors: string[],
  warnings: string[],
): { stamped: number; skipped: number } {
  const W = map.width;
  const H = map.height;
  let stamped = 0;
  let skipped = 0;

  // 북→남(baselineY 오름차순)으로 처리해 뒷줄 스카이라인 건물이 3층, 앞줄 상가 건물이 4층에 쌓이게 한다.
  const orderedRows = [...rows].sort((a, b) => a.baselineY - b.baselineY || a.x - b.x);
  const deferredProps: { kit: StructureKitDef; gx: number; gy: number; wallMount?: boolean }[] = [];

  for (const row of orderedRows) {
    const rowGap = Math.max(0, Math.floor(row.gap ?? 0));
    let cursorX = Math.floor(row.x);
    const resolved: { item: CanvasBuildingRowItem; kid: string; kit: StructureKitDef; gx: number; gy: number; bottomY: number }[] = [];
    let minX = Infinity;
    let maxX = -Infinity;
    let maxBottomY = row.baselineY;

    for (let idx = 0; idx < (row.items ?? []).length; idx++) {
      const item = row.items[idx]!;
      const kid = normKitId(tilesetId, item.kitId);
      const kit = kits.get(kid);
      if (!kit) {
        errors.push(`buildingRow unknown kitId "${item.kitId}"`);
        continue;
      }
      if (idx > 0) cursorX += Math.max(0, Math.floor(item.gap ?? rowGap));
      const gx = cursorX;
      const bottomY = Math.floor(row.baselineY + (item.dy ?? 0));
      const gy = bottomY - kit.height;
      cursorX += kit.width;
      if (gx < 0 || gy < 0 || gx + kit.width > W || bottomY > H) {
        errors.push(`buildingRow ${kid}@(${gx},${gy}) ${kit.width}x${kit.height} out of bounds ${W}x${H}`);
        continue;
      }
      minX = Math.min(minX, gx);
      maxX = Math.max(maxX, gx + kit.width);
      maxBottomY = Math.max(maxBottomY, bottomY);
      resolved.push({ item, kid, kit, gx, gy, bottomY });
    }

    // 선택적 보도/포장 자동 정렬: 건물 폭 + padX, 건물 바닥 아래 2줄 + 앞 depth 줄까지 틈새 잔디 없이 포장!
    if (resolved.length && row.sidewalk?.material?.trim()) {
      const padX = Math.max(0, Math.floor(row.sidewalk.padX ?? 1));
      const depth = Math.max(1, Math.floor(row.sidewalk.depth ?? 3));
      const under = row.sidewalk.underBuildings !== false ? 2 : 0;
      const sx = Math.max(0, minX - padX);
      const sw = Math.min(W - sx, (maxX - minX) + padX * 2);
      const sy = Math.max(0, row.baselineY - under);
      const sh = Math.min(H - sy, (maxBottomY - row.baselineY) + under + depth);
      if (sw > 0 && sh > 0) {
        paintSurface(draft, map, ts, kits, {
          material: row.sidewalk.material.trim(),
          rects: [{ x: sx, y: sy, w: sw, h: sh }],
        }, warnings);
      }
    }

    // 열 내 건물도 bottomY 오름차순으로 스탬프 (dy 들쑥날쑥이 있어도 Y-sort 정확!)
    resolved.sort((a, b) => a.bottomY - b.bottomY || a.gx - b.gx);
    for (const r of resolved) {
      composer.stamp(r.kit, r.gx, r.gy, { isBuilding: true });
      placedBuildings.push({
        kitId: r.kid,
        kit: r.kit,
        x: r.gx,
        y: r.gy,
        label: r.item.label,
        background: r.item.background ?? row.background,
      });
      for (const p of r.item.props ?? []) {
        const pkid = normKitId(tilesetId, p.kitId);
        const pkit = kits.get(pkid);
        if (!pkit) {
          warnings.push(`buildingRow unknown prop kitId "${p.kitId}" skipped`);
          continue;
        }
        const px = r.gx + p.dx;
        const py = r.gy + p.dy;
        if (px < 0 || py < 0 || px + pkit.width > W || py + pkit.height > H) {
          skipped++;
          continue;
        }
        deferredProps.push({ kit: pkit, gx: px, gy: py, wallMount: p.wallMount });
      }
    }
  }

  // 모든 건물 열을 먼저 스탬프한 뒤 소품을 Y-sort 로 4층에 올려 뒷건물·앞건물과 깔끔하게 겹친다.
  deferredProps.sort((a, b) => (a.gy + a.kit.height) - (b.gy + b.kit.height) || a.gx - b.gx);
  for (const dp of deferredProps) {
    if (!composer.canStamp(dp.kit, dp.gx, dp.gy, { allowOverlap: true, wallMount: dp.wallMount })) {
      skipped++;
      continue;
    }
    composer.stamp(dp.kit, dp.gx, dp.gy, { wallMount: dp.wallMount });
    stamped++;
  }
  return { stamped, skipped };
}

export function layVillageCanvasInDraft(
  draft: Project,
  layout: VillageCanvasLayout,
  options: {
    readonly tilesetId?: string;
    readonly prepare: (W: number, H: number, tilesetId: string, mode: "replace" | "patch") => { map: GameMap };
  },
): ToolExecResult {
  const mode: "replace" | "patch" = layout.mode === "patch" ? "patch" : "replace";
  const tilesetId = layout.tilesetId?.trim() || options.tilesetId || "joseon_baram";
  const ts = draft.tilesets[tilesetId];
  if (!ts) throw new ToolError(`tileset "${tilesetId}" is not in this project.`, { code: "tileset-missing" });

  const reqW = Math.max(16, Math.min(80, Math.floor(Number(layout.width) || 48)));
  const reqH = Math.max(16, Math.min(80, Math.floor(Number(layout.height) || 40)));
  const { map } = options.prepare(reqW, reqH, tilesetId, mode);
  const W = map.width;
  const H = map.height;
  const mapId = map.id;
  const kits = kitsOfTileset(ts);
  const errors: string[] = [];
  const warnings: string[] = [];

  // 0a. Optional upper cleanup rects (patch mode — remove stray/broken tiles or copy-pasted boxes)
  for (const r of layout.clearUpperRects ?? []) {
    for (const c of cellsForRect(W, H, r)) {
      const idx = c.y * W + c.x;
      map.upperTiles[idx] = -1;
      if (map.upperOverlayTiles) map.upperOverlayTiles[idx] = -1;
    }
  }

  // 0b. Optional base material (replace mode only)
  if (mode === "replace" && layout.baseMaterial?.trim()) {
    paintSurface(draft, map, ts, kits, { material: layout.baseMaterial.trim(), rects: [{ x: 0, y: 0, w: W, h: H }] }, warnings);
  }

  // 1. Surfaces (rects, ellipses, curved paths) — autotile, tileGroup, kit:<id>, or tile:<n>
  for (const s of layout.surfaces ?? []) {
    paintSurface(draft, map, ts, kits, s, errors);
  }

  // Depth-sorted 4-layer compositor (2층 ground decals · 3층 upperTiles · 4층 upperOverlayTiles)
  const composer = new CanvasLayerComposer(map, ts, mode === "patch");

  const placedBuildings: PlacedBuildingEntry[] = [];
  let stampedProps = 0;
  let skippedOverlaps = 0;

  // 2. Wall rings
  for (const wr of layout.wallRings ?? []) {
    stampedProps += stampWallRing(composer, tilesetId, kits, wr, errors, placedBuildings);
  }

  // 3. Repeating lines (fences, hedges, tree rows, 2-lane roads, utility poles, pavers)
  for (const line of layout.lines ?? []) {
    const res = stampLine(map, ts, composer, tilesetId, kits, line, mode === "patch", warnings);
    stampedProps += res.stamped;
    skippedOverlaps += res.skipped;
  }

  // 4. Bridges (auto-center over nearby water span & keep inner deck cleanly over water)
  for (const br of layout.bridges ?? []) {
    const kid = normKitId(tilesetId, br.kitId);
    const kit = kits.get(kid);
    if (!kit) {
      errors.push(`unknown bridge kitId "${br.kitId}"`);
      continue;
    }
    let bx = br.x;
    const by = br.y;
    const midY = Math.max(0, Math.min(H - 1, by + Math.floor(kit.height / 2)));
    // Find contiguous water span near bridge center along midY so organic creek wobble never misaligns abutments
    const searchX0 = Math.max(0, bx - 4);
    const searchX1 = Math.min(W - 1, bx + kit.width + 3);
    let bestStart = -1, bestEnd = -1, bestDist = 999;
    let curStart = -1;
    for (let x = searchX0; x <= searchX1 + 1; x++) {
      const water = x <= searchX1 && isWaterTile(ts, map.lowerTiles[midY * W + x] ?? -1);
      if (water && curStart < 0) curStart = x;
      if (!water && curStart >= 0) {
        const curEnd = x - 1;
        const midW = (curStart + curEnd) / 2;
        const midB = bx + (kit.width - 1) / 2;
        const d = Math.abs(midW - midB);
        if (d < bestDist) { bestDist = d; bestStart = curStart; bestEnd = curEnd; }
        curStart = -1;
      }
    }
    if (bestStart >= 0 && bestEnd >= bestStart) {
      const snapped = Math.round((bestStart + bestEnd + 1 - kit.width) / 2);
      if (snapped >= 0 && snapped + kit.width <= W) bx = snapped;
      // Ensure water fills every inner deck column across bridge height so no grass slivers peek under the bridge
      const waterGroup = (ts.autotileGroups ?? []).find((ag) => /water|pool|river|creek|stream/i.test(ag.id));
      const waterTile = waterGroup?.variantMap["255"] ?? map.lowerTiles[midY * W + bestStart]!;
      const innerX0 = bx + (kit.width >= 4 ? 1 : 0);
      const innerX1 = bx + kit.width - (kit.width >= 4 ? 2 : 1);
      const bridgeWaterPts: { x: number; y: number }[] = [];
      for (let gy = Math.max(0, by); gy < Math.min(H, by + kit.height); gy++) {
        for (let gx = innerX0; gx <= innerX1; gx++) {
          if (!isWaterTile(ts, map.lowerTiles[gy * W + gx] ?? -1)) {
            map.lowerTiles[gy * W + gx] = waterTile;
            bridgeWaterPts.push({ x: gx, y: gy });
          }
        }
      }
      if (bridgeWaterPts.length && waterGroup) shapeAutotileGroupAround(map, waterGroup, bridgeWaterPts);
    }
    composer.stamp(kit, bx, by, { isBridge: true });
    stampedProps += 1;
  }

  // 5. Buildings (sorted north-to-south by bottomY so dense 3/4 skyline stacking renders back-to-front!)
  const resolvedBuildings: { b: CanvasStamp; kid: string; kit: StructureKitDef }[] = [];
  for (const b of layout.buildings ?? []) {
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
    resolvedBuildings.push({ b, kid, kit });
  }
  resolvedBuildings.sort((a, b) => (a.b.y + a.kit.height) - (b.b.y + b.kit.height) || a.b.x - b.b.x);
  for (const { b, kid, kit } of resolvedBuildings) {
    composer.stamp(kit, b.x, b.y, { isBuilding: true });
    placedBuildings.push({ kitId: kid, kit, x: b.x, y: b.y, label: b.label, background: b.background });
  }

  // 5a. Dense Urban Building Rows (shoulder-to-shoulder wall-to-wall packing + auto-aligned baselineY & sidewalk + 3/4 skyline stacking)
  if (layout.buildingRows?.length) {
    const res = stampBuildingRows(draft, map, ts, composer, tilesetId, kits, layout.buildingRows, placedBuildings, errors, warnings);
    stampedProps += res.stamped;
    skippedOverlaps += res.skipped;
  }

  // 5b. Transparent irregular Vignettes (focal building/landmark + tightly coupled relative props + feathered apron)
  for (const vig of layout.vignettes ?? []) {
    const res = stampVignette(draft, map, ts, composer, tilesetId, kits, vig, placedBuildings, errors, warnings);
    stampedProps += res.stamped;
    skippedOverlaps += res.skipped;
  }

  // 6. Stamps (trees, stalls, props, vehicles, signs, rocks, caves, docks, boats)
  const AQUATIC_STAMP_RE = /(?:bridge|dock|pier|boat|ship|raft|buoy|lily|lotus|reed|waterwheel|stepping|fountain|canal|bank|다리|부두|잔교|배|선박|부표|연꽃|연잎|갈대|물레방아|징검돌|분수|수문)/i;
  const defaultAvoid = mode === "patch";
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
    // 육상 나무·소품의 발자국이 물 칸 위에 직접 찍히는 것을 자동 방지한다(부두·배·다리·연꽃·징검돌 등은 허용).
    if (!st.wallMount && !AQUATIC_STAMP_RE.test(`${kid} ${kit.name ?? ""}`)) {
      const foot = kitFootCells(ts, kit, st.x, st.y, W, H, false);
      if (foot.some((f) => isWaterTile(ts, map.lowerTiles[f.idx] ?? -1))) {
        warnings.push(`stamp ${kid}@(${st.x},${st.y}) foot on water skipped`);
        skippedOverlaps += 1;
        continue;
      }
    }
    const avoid = st.avoidOverlap ?? defaultAvoid;
    if (avoid && !composer.canStamp(kit, st.x, st.y, { allowOverlap: true, wallMount: st.wallMount })) {
      skippedOverlaps += 1;
      continue;
    }
    composer.stamp(kit, st.x, st.y, { wallMount: st.wallMount });
    stampedProps += 1;
  }

  // 6b. Organic perimeter forest framing & clumped undergrowth scatter (auto-protects building doors!)
  if (layout.scatter?.length) {
    const protectedCells = new Set<number>();
    for (const b of placedBuildings) {
      const ent = entrancePartOf(b.kit);
      if (ent) {
        const fx = b.x + ent.dx;
        const fy = b.y + b.kit.height;
        for (let dy = -1; dy <= 1; dy++) {
          for (let dx = -1; dx <= 1; dx++) {
            const gx = fx + dx, gy = fy + dy;
            if (gx >= 0 && gy >= 0 && gx < W && gy < H) protectedCells.add(gy * W + gx);
          }
        }
      }
    }
    for (const sc of layout.scatter) {
      const res = stampScatter(map, ts, composer, tilesetId, kits, sc, protectedCells, warnings);
      stampedProps += res.stamped;
    }
  }

  // Flush Y-sorted multi-layer stacks into 2층(lowerOverlayTiles) · 3층(upperTiles) · 4층(upperOverlayTiles)
  const { layeredCells, threeDeepCells } = composer.flush();

  // 7. Machine checks: coverage, edge entrance, BFS reachability, overlaps, building variety & door fronts
  let grassOnly = 0, upperFilled = 0, waterCells = 0, roadCells = 0, passableCells = 0;
  const edgeRoads: { x: number; y: number }[] = [];
  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) {
      const i = y * W + x;
      const lo = map.lowerTiles[i] ?? -1;
      const hasUpper = (map.upperTiles[i] ?? -1) >= 0 || (map.upperOverlayTiles?.[i] ?? -1) >= 0;
      const hasDecal = (map.lowerOverlayTiles?.[i] ?? -1) >= 0;
      if (hasUpper) upperFilled++;
      if (isWaterTile(ts, lo)) waterCells++;
      if (isRoadOrYardTile(ts, lo)) roadCells++;
      if (isBaseGrassTile(ts, lo) && !hasUpper && !hasDecal) grassOnly++;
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

  // 시작 맵을 다시 칠하거나 건물을 세워 기존 startPos 가 막혔으면 가장 가까운 도달 가능 보행 칸으로 자동 보정해 커밋 거부를 방지한다.
  if (draft.startMapId === map.id && draft.startPos) {
    const sx = draft.startPos.x;
    const sy = draft.startPos.y;
    const okStart = sx >= 0 && sy >= 0 && sx < W && sy < H && isPassable(draft, map, sx, sy);
    if (!okStart) {
      let bestX = entrance?.x ?? -1;
      let bestY = entrance?.y ?? -1;
      let bestDist = Infinity;
      for (let y = 0; y < H; y++) {
        for (let x = 0; x < W; x++) {
          const idx = y * W + x;
          if (!visited[idx]) continue;
          const d = Math.hypot(x - sx, y - sy) - (isRoadOrYardTile(ts, map.lowerTiles[idx] ?? -1) ? 3 : 0);
          if (d < bestDist) { bestDist = d; bestX = x; bestY = y; }
        }
      }
      if (bestX >= 0 && bestY >= 0) {
        draft.startPos = { ...draft.startPos, x: bestX, y: bestY };
      }
    }
  }

  let buildingOverlaps = 0;
  let buildingsOnWater = 0;
  let doorsTotal = 0;
  let doorsReachable = 0;
  let doorsOnRoad = 0;
  const doors: CanvasDoorRecord[] = [];
  const placedBuildingRecords: CanvasPlacedBuilding[] = [];
  const unreachableDoors: string[] = [];
  const bldCounts = new Map<string, number>();

  for (let a = 0; a < placedBuildings.length; a++) {
    const ba = placedBuildings[a]!;
    bldCounts.set(ba.kitId, (bldCounts.get(ba.kitId) ?? 0) + 1);
    let hitsWater = false;
    for (let dy = 0; dy < ba.kit.height && !hitsWater; dy++) {
      for (let dx = 0; dx < ba.kit.width; dx++) {
        const gx = ba.x + dx, gy = ba.y + dy;
        if (gx >= 0 && gy >= 0 && gx < W && gy < H && isWaterTile(ts, map.lowerTiles[gy * W + gx] ?? -1)) {
          hitsWater = true;
          break;
        }
      }
    }
    if (hitsWater) {
      buildingsOnWater++;
      errors.push(`building ${ba.kitId}@(${ba.x},${ba.y}) stands on water`);
    }
    for (let b = a + 1; b < placedBuildings.length; b++) {
      const bb = placedBuildings[b]!;
      const ox = Math.min(ba.x + ba.kit.width, bb.x + bb.kit.width) - Math.max(ba.x, bb.x);
      const oy = Math.min(ba.y + ba.kit.height, bb.y + bb.kit.height) - Math.max(ba.y, bb.y);
      if (ox > 0 && oy > 0) {
        // 3/4 원근 도시 스카이라인 적층 허용: 앞건물과 뒷건물의 바닥선(bottomY)이 3칸 이상 떨어져 있고
        // 세로 겹침이 지붕·상단 처마 범위(작은 건물 높이 - 3 이하)면 정상적인 밀집 도시 원근 겹침으로 통과시킨다!
        const bottomA = ba.y + ba.kit.height;
        const bottomB = bb.y + bb.kit.height;
        const baselineGap = Math.abs(bottomA - bottomB);
        const maxSkylineOverlap = Math.max(0, Math.min(ba.kit.height, bb.kit.height) - 3);
        const isValidSkylineStack = baselineGap >= 3 && oy <= maxSkylineOverlap;
        if (!isValidSkylineStack) {
          buildingOverlaps++;
          errors.push(`buildings overlap: ${ba.kitId}@(${ba.x},${ba.y}) & ${bb.kitId}@(${bb.x},${bb.y})`);
        }
      }
    }
    const ent = entrancePartOf(ba.kit);
    let doorPair: readonly [number, number] | undefined;
    let frontPair: readonly [number, number] | undefined;
    if (ent && !ba.background) {
      const stepX = ba.x + ent.dx;
      const stepY = ba.y + ent.dy;
      const frontX = ba.x + ent.dx;
      const frontY = ba.y + ba.kit.height;
      // 앞줄 건물에 의해 문 앞이 의도적으로 가려진 스카이라인 뒷동이면 도달성 경고에서 자동 제외한다.
      const frontOccludedBySouthBuilding = placedBuildings.some((other, idx) =>
        idx !== a && (other.y + other.kit.height) > (ba.y + ba.kit.height)
        && frontX >= other.x && frontX < other.x + other.kit.width
        && frontY >= other.y && frontY < other.y + other.kit.height,
      );
      if (!frontOccludedBySouthBuilding) {
        let doorY = Math.max(0, stepY - 1);
        for (let dy = 1; dy <= 3; dy++) {
          const ty = stepY - dy;
          if (ty >= 0 && !isPassable(draft, map, stepX, ty)) { doorY = ty; break; }
        }
        doorPair = [stepX, doorY];
        frontPair = [frontX, frontY];
        doors.push({
          piece: ba.kitId,
          name: ba.label?.trim() || ba.kit.name || ba.kitId,
          door: doorPair,
          step: [stepX, stepY],
          front: frontPair,
        });
        doorsTotal++;
        const inB = frontX >= 0 && frontY >= 0 && frontX < W && frontY < H;
        const reach = inB && (visited[frontY * W + frontX] === 1 || (stepY < H && visited[stepY * W + stepX] === 1));
        if (reach) doorsReachable++;
        else unreachableDoors.push(`${ba.kitId}@(${ba.x},${ba.y}) front=(${frontX},${frontY})`);
        if (inB && isRoadOrYardTile(ts, map.lowerTiles[frontY * W + frontX] ?? -1)) doorsOnRoad++;
      }
    }
    placedBuildingRecords.push({
      kitId: ba.kitId,
      name: ba.label?.trim() || ba.kit.name || ba.kitId,
      x: ba.x,
      y: ba.y,
      w: ba.kit.width,
      h: ba.kit.height,
      ...(doorPair ? { door: doorPair } : {}),
      ...(frontPair ? { front: frontPair } : {}),
    });
  }

  let duplicateBuildingMax = 0;
  for (const [kid, cnt] of bldCounts) {
    if (cnt > duplicateBuildingMax) duplicateBuildingMax = cnt;
    if (cnt >= 3) warnings.push(`building kit "${kid}" repeated ${cnt} times — vary building silhouettes so facilities look distinct.`);
  }

  if (unreachableDoors.length) warnings.push(`Unreachable building door(s): ${unreachableDoors.join(", ")}`);
  if (mode === "replace" && edgeRoads.length === 0) warnings.push("No road reaches a map edge — consider extending a main road to a map border.");

  const totalCells = Math.max(1, W * H);
  const bareGrassPct = Math.round((grassOnly / totalCells) * 1000) / 10;
  const upperCoveragePct = Math.round((upperFilled / totalCells) * 1000) / 10;
  if (bareGrassPct > 60) {
    warnings.push(`Map is ${bareGrassPct}% bare uniform ground — add ground variety (paths, yards, soil, plazas), border trees/hedges via lines[], and district props.`);
  }
  if (skippedOverlaps > 0) {
    warnings.push(`${skippedOverlaps} prop/line stamp(s) skipped to avoid overlapping existing upper objects.`);
  }

  const stats: VillageCanvasStats = {
    width: W,
    height: H,
    bareGrassPct,
    upperCoveragePct,
    waterCells,
    roadCells,
    passableCells,
    reachableCells,
    reachRatioPct: Math.round((reachableCells / Math.max(1, passableCells)) * 1000) / 10,
    edgeRoadCount: edgeRoads.length,
    buildingsCount: placedBuildings.length,
    duplicateBuildingMax,
    buildingOverlaps,
    buildingsOnWater,
    doorsTotal,
    doorsReachable,
    doorsOnRoad,
    stampedProps,
    skippedOverlaps,
    layeredCells,
    threeDeepCells,
  };

  if (errors.length) {
    warnings.unshift(...errors.map((e) => `[canvas] ${e}`));
  }

  return {
    summary: `${map.name}: ${tilesetId} canvas (${mode}, ${W}×${H}, ${placedBuildings.length} buildings, ${stampedProps} props/lines/walls, ${layeredCells} layered cells, doors ${doorsReachable}/${doorsTotal} reachable, bare grass ${bareGrassPct}%, upper ${upperCoveragePct}%)`,
    warnings,
    data: { mapId, tilesetId, mode, entrance, doors, buildings: placedBuildingRecords, stats, errors },
  };
}
