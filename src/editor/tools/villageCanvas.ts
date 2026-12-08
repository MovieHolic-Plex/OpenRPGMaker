// 칩셋 공용 얇은 평면 야외 캔버스 시공기(탈빌더 Track C 전 야외 칩셋 + #5757 4층 합성기·buildingRows·vignettes·lines·scatter·patch 모드 통합).
// 절차적 배치 공식은 0%다 — 모델이 좌표·곡선 길·강·연못·건물·담장·가로수 열·소품을 직접 JSON 으로 쓰고,
// 이 모듈은 단일 draft 위에서 오토타일/왕 타일 재계산·4층 깊이 정렬 합성·구조물 배치 기록·겹침/물위/문앞 도달성·밀도 검사만 즉시 수행한다.
// 신규 생성(mode:"replace", 기본)과 기존 맵 배치 꾸미기(mode:"patch")를 모두 지원하며 전 평면 야외 칩셋에 공통 적용된다.
import { isPassable } from "@/project/collision";
import { autotileGroupsForTileset } from "@/project/defaults/autotileGroups";
import { autotileEditTriggersGroup, autotileLayerView, shapeAutotileGroupAround } from "@/project/defaults/autotileEngine";
import { activeTilesetLook, lookKit } from "@/project/kitLook";
import { compactMapLayers, layerTileAt, setLayerTileAt } from "@/project/mapLayers";
import { addMapLocation } from "@/project/mapNamedLocations";
import { captureStructureTiles, makeStructurePlacement, structureRectFitsMap } from "@/project/structurePlacements";
import { projectTilesetLook } from "@/project/tilesetLook";
import type { AutotileGroup, GameMap, Project, StructureKitDef, StructurePlacement, TilesetDef, TilesetLook } from "@/project/types";
import { dressBeodeulGround } from "./beodeulGroundTools";
import { layBeodeulGroundCover } from "./beodeulGroundCover";
import { layBeodeulGrassGrain } from "./beodeulGrassGrain";
import { stampTownWall, townWallAvailable, type TownWallPlan, type WallGap, type WallGate, type WallTower } from "./beodeulTownWall";
import { layBeodeulWaterSurface } from "./beodeulWater";
import { cellsAlongPath, cellsInFillShape, CONSTRUCTION_TOOLS_V3 } from "./v3/constructionTools";
import { resolveAutotile } from "./v3/rmTypeExpander";
import { polishMapTerrain } from "./v3/terrainPolish";
import { ToolError, type ToolExecResult } from "./types";

type TilesetGroup = NonNullable<TilesetDef["tileGroups"]>[number];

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
  readonly width?: number;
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
    background: { type: "boolean", description: "true for rear skyline/backdrop building behind front row (skips door reachability check)" },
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
    "(outdoor chipset — works on ALL world/theme chipsets: beodeul_city, joseon_baram, snow_north, desert_east, steampunk_city, cyberpunk_city, wizarding_world, farm_valley, murim_wuxia, sengoku_edo, pirate_isles, gothic_manor, sf_station, prehistoric, sky_island, hunter_gate, occult_zombie, wasteland_ruins, jp_city, modern_city, modern_campus) batch outdoor canvas authored directly in one call: paints surfaces (autotiles, Wang/4x4 tileGroups, kit:<terrain-kit>, or tile:<id>), repeats lines (fences, hedges, tree rows, road lanes), stamps wallRings/bridges/buildings/buildingRows/vignettes/stamps/scatter, records structure placements, and verifies overlaps & door reachability. Use mode:'replace' (default) to author a fresh map or mode:'patch' to enrich an existing map while preserving events.",
  properties: {
    mode: { type: "string", enum: ["replace", "patch"], description: "replace (default): build fresh map; patch: preserve existing map & events and layer surfaces/lines/buildings/stamps on top" },
    name: { type: "string" },
    tilesetId: { type: "string", description: "chipset id (inferred from spec.style or target map if omitted)" },
    width: { type: "integer", description: "map width in tiles (20–80; typical 44–54 villages, 56–64 large walled capitals/ports; optional in patch mode)" },
    height: { type: "integer", description: "map height in tiles (16–80; typical 34–42 villages, 44–50 large towns/cities; optional in patch mode)" },
    baseMaterial: { type: "string", description: "optional base fill material id/name from catalog replacing default ground (replace mode only)" },
    clearUpperRects: { type: "array", items: RECT_ITEM, description: "optional upper-layer cleanup rectangles (useful in patch mode)" },
    surfaces: {
      type: "array",
      description: "ground/water/road/sidewalk/yard/plaza/paddy/forest/canal surfaces painted IN ORDER. Accepts autotile ids/names, tileGroup ids/names, 'kit:<terrainKitId>', or 'tile:<id>'.",
      items: {
        type: "object",
        properties: {
          material: { type: "string", description: "exact material id or name from the catalog" },
          organic: { type: "boolean", description: "round corners & add subtle natural wobble to autotile rects/ellipses/paths" },
          feather: { type: "integer", description: "edge feathering strength (0–3) for organic autotiles" },
          rects: { type: "array", items: RECT_ITEM },
          ellipses: { type: "array", items: RECT_ITEM, description: "organic rounded ponds, groves, hills, plazas" },
          paths: {
            type: "array",
            description: "winding roads, rivers, canals, stone avenues along polyline points",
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
      description: "optional rectangular walled/fenced compounds with optional south gate (beodeul_city auto-builds 3/4 ashlar battlements + towers + arched gatehouse; Joseon supports mud|palace|fort; other chipsets support wallKitH/wallKitV or upper material).",
      items: {
        type: "object",
        properties: {
          x: { type: "integer" }, y: { type: "integer" }, w: { type: "integer" }, h: { type: "integer" },
          style: { type: "string", enum: ["mud", "palace", "fort"] },
          wallKitH: { type: "string", description: "optional horizontal wall/fence kit id" },
          wallKitV: { type: "string", description: "optional vertical wall/fence kit id" },
          material: { type: "string", description: "optional upper-layer fence/wall autotile id" },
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
    bridges: { type: "array", items: STAMP_ITEM, description: "bridges/piers/catwalks stamped over water or canals (auto-registered in structurePlacements)" },
    buildings: { type: "array", items: STAMP_ITEM, description: "distinct buildings & gates stamped on dry land (each door front must be reachable)" },
    buildingRows: {
      type: "array",
      description: "dense urban shoulder-to-shoulder building rows (gap:0 default, auto-aligns mixed building heights to baselineY, optional auto-sidewalk, supports 3/4 back-to-front skyline roof stacking with background:true)",
      items: {
        type: "object",
        properties: {
          x: { type: "integer" },
          baselineY: { type: "integer", description: "shared bottom Y facade line (y + height)" },
          gap: { type: "integer", description: "default horizontal gap between buildings in tiles (0 = wall-to-wall)" },
          background: { type: "boolean", description: "true for rear skyline/backdrop row packed behind front-row shops" },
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
      description: "transparent irregular focal clusters (optional feathered apron + focal building + tightly coupled relative props/trees/signs)",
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
    stamps: { type: "array", items: STAMP_ITEM, description: "trees, bushes, stalls, vehicles, benches, signs, rocks, docks, boats, ships, props" },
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
          minSpacing: { type: "number" },
          clump: { type: "number" },
          overlap: { type: "boolean" },
          grassOnly: { type: "boolean" },
          seed: { type: "integer" },
        },
        required: ["kitIds"],
      },
    },
  },
} as const;

const fillRegionTool = CONSTRUCTION_TOOLS_V3.find((t) => t.name === "fill_region")!;

/** 기본 바닥이 비어 있거나(-1) 4×4 텍스처가 있는 야외 칩셋의 기본 바탕 재료 id. */
const DEFAULT_BASE_MATERIAL: Readonly<Record<string, string>> = {
  snow_north: "sn:sn-snow",
  desert_east: "de:de-sand",
  pirate_isles: "pi:floor:sand",
  sky_island: "si:si-grass",
  steampunk_city: "sp:sp-v2-ter-cinder-yard",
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
  "street", "crosswalk",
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

const TALL_TREE_RE = /(?:tree|zelkova|ginkgo|pine|oak|apple|peach|cherry|pear|citrus|persimmon|bamboo|palm|cedar|willow|cypress|maple|birch|sakura|나무|가로수|느티|소나무|은행|벚꽃|대나무|오크)/i;
const FOLIAGE_OVERLAP_RE = /(?:tree|bush|hedge|azalea|shrub|zelkova|ginkgo|pine|oak|apple|peach|cherry|pear|citrus|persimmon|bamboo|palm|cedar|willow|cypress|maple|birch|sakura|flower|plant|grass|weed|fern|moss|reed|나무|가로수|덤불|관목|꽃|수풀|갈대|잡초|화단)/i;
const WALL_MOUNT_RE = /(?:out-ivy|ivy-wall|ivy-corner|vine-wall|sconce|wall-lamp|wall_lamp|lantern-wall|torch-wall|cav_torch|cav_moss|banner-hang|banner-aurora|furn-banner|crack-patch|벽\s*횃불|벽등|담쟁이|현수막)/i;
const INDOOR_KIT_RE = /(?:^mc-in-|^mc-c-|-in-|실내|interior|bedroom|bathroom|kitchen|classroom|office-desk)/i;
const TREE_KIT_RE = /(?:tree|bush|hedge|azalea|shrub|zelkova|ginkgo|pine|sakura|cherry|willow|flower|plant|나무|가로수|덤불|관목|꽃|수풀)/i;
const FENCE_KIT_RE = /(?:fence|wall|hedge|railing|guardrail|barrier|gate|담장|울타리|생울타리|난간|옹벽|돌담)/i;
const VARIANT_SUFFIX_RE = /(?:-(?:cream|gray|rose|blue|green|red|beige|brown|white|dark|light|warm|cool|roof-[a-z0-9]+)|-[BC])$/i;
const AQUATIC_STAMP_RE = /(?:bridge|dock|pier|jetty|boat|ship|barge|longship|raft|buoy|lily|lotus|reed|waterwheel|sluice|stepping|fountain|canal|bank|다리|부두|잔교|배|선박|범선|부표|연꽃|연잎|갈대|물레방아|징검돌|분수|수문)/i;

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

function cellHash(x: number, y: number): number {
  let h = (x * 374761393 + y * 668265263) >>> 0;
  h = ((h ^ (h >>> 13)) * 1274126177) >>> 0;
  return (h ^ (h >>> 16)) >>> 0;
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

function isRetiredKit(k: StructureKitDef): boolean {
  return Boolean((k as { ai?: { supersededBy?: string } }).ai?.supersededBy);
}

function isIndoorKit(k: StructureKitDef): boolean {
  const tags = (k.ai?.tags ?? []).join(" ");
  if (INDOOR_KIT_RE.test(`${k.id} ${tags} ${k.name ?? ""}`)) return true;
  if (hasToken(`${k.id} ${tags}`, INDOOR_KIT_TOKENS)) return true;
  return false;
}

function isBuildingKit(k: StructureKitDef): boolean {
  const role = String(k.ai?.role ?? "");
  const tags = k.ai?.tags ?? [];
  return role === "building" || tags.includes("building") || /(?:^|-)bld-|^bd-house-|^bd-bgen-/i.test(k.id);
}

function isBlockedTileInTileset(ts: TilesetDef, tile: number): boolean {
  if (tile < 0) return false;
  const p = ts.passability?.[tile];
  return !!p && !p.up && !p.down && !p.left && !p.right;
}

function isWallMountKit(kit: StructureKitDef): boolean {
  if (kit.width > 4 || kit.height > 3 || isBuildingKit(kit)) return false;
  return WALL_MOUNT_RE.test(`${kit.id} ${kit.name ?? ""}`);
}

function isTallTreeKit(kit: StructureKitDef): boolean {
  if (kit.height < 3 || isBuildingKit(kit)) return false;
  return TALL_TREE_RE.test(`${kit.id} ${kit.name ?? ""}`);
}

function isFoliageOverlapKit(kit: StructureKitDef): boolean {
  if (isBuildingKit(kit)) return false;
  return FOLIAGE_OVERLAP_RE.test(`${kit.id} ${kit.name ?? ""}`);
}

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

function kitsOfTileset(ts: TilesetDef): Map<string, StructureKitDef> {
  return new Map((ts.structureKits ?? []).map((k) => [k.id, k]));
}

type KitEntrancePart = { id?: string; kind: string; dx: number; dy: number; w?: number; h?: number };

function entrancePartsOf(k: StructureKitDef): KitEntrancePart[] {
  const parts = (k as unknown as { parts?: KitEntrancePart[] }).parts ?? [];
  return parts.filter((p) => p.kind === "entrance");
}

function entrancePartOf(k: StructureKitDef): KitEntrancePart | undefined {
  const ents = entrancePartsOf(k);
  return ents.find((p) => p.id === "door") ?? ents[0];
}

/** 2칸 높이 문(bd-house-rv-* · bd-house-mk-* · bd-bld-ref-*)의 아랫칸(문턱) 상대 y. */
function entranceStepDy(k: StructureKitDef, ent: KitEntrancePart): number {
  if (ent.h && ent.h > 1 && ent.dy + ent.h <= k.height) return ent.dy + ent.h - 1;
  return ent.dy;
}

/** 타일셋 메타만 보고 건물의 실제 문 앞 접근 칸 상대 y 를 계산한다(중정/테라스 건물은 kit.height 가 아니라 문 바로 아래). */
function entranceFrontDy(ts: TilesetDef | undefined, k: StructureKitDef, ent: KitEntrancePart): number {
  const sy = entranceStepDy(k, ent);
  const row = k.rows[sy];
  const tLow = row?.tiles?.[ent.dx] ?? -1;
  const tUp = row?.upperTiles?.[ent.dx] ?? -1;
  const meta = ts?.tileMeta;
  const blocked = (t: number) => t >= 0 && meta?.[t]?.passage !== undefined && meta[t]!.passage !== "passable" && meta[t]!.passage !== "star";
  // 디딤돌(passable) entrance(조선·bd-v5-bld-*)면 sy 자체가 문 앞 칸이고, 막힌 문 칸(전 야외 칩셋 대부분)이면 sy + 1 이 문 앞 칸이다.
  return blocked(tLow) || blocked(tUp) ? sy + 1 : sy;
}

/** 맵에 실제로 찍힌 건물 입구의 (문 칸, 문 앞 접근 칸) — solid 문은 step 자체가 door, passable 디딤돌은 바로 위 solid 칸이 door. */
function resolveCanvasDoorPair(
  draft: Project,
  map: GameMap,
  bx: number,
  by: number,
  kit: StructureKitDef,
  ent: KitEntrancePart,
): { door: readonly [number, number]; step: readonly [number, number]; front: readonly [number, number]; width: number } {
  const stepX = bx + ent.dx;
  const stepY = by + entranceStepDy(kit, ent);
  const width = Math.max(1, ent.w ?? 1);
  if (stepX >= 0 && stepY >= 0 && stepX < map.width && stepY < map.height && !isPassable(draft, map, stepX, stepY)) {
    return { door: [stepX, stepY], step: [stepX, stepY], front: [stepX, stepY + 1], width };
  }
  // passable 디딤돌(joseon_baram · bd-v5-bld-*): 위쪽 첫 막힌 칸이 문, 그 바로 아래가 문 앞.
  let doorY = Math.max(0, stepY - 1);
  for (let dy = 1; dy <= 3; dy++) {
    const ty = stepY - dy;
    if (ty >= 0 && ty < map.height && !isPassable(draft, map, stepX, ty)) { doorY = ty; break; }
  }
  const frontY = Math.min(map.height - 1, doorY + 1);
  return { door: [stepX, doorY], step: [stepX, stepY], front: [stepX, frontY], width };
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

function buildingsCollide(
  p1: { kit: StructureKitDef; x: number; y: number; background?: boolean },
  p2: { kit: StructureKitDef; x: number; y: number; background?: boolean },
): boolean {
  const ox = Math.min(p1.x + p1.kit.width, p2.x + p2.kit.width) - Math.max(p1.x, p2.x);
  const oy = Math.min(p1.y + p1.kit.height, p2.y + p2.kit.height) - Math.max(p1.y, p2.y);
  if (ox <= 0 || oy <= 0) return false;
  const b1 = p1.y + p1.kit.height;
  const b2 = p2.y + p2.kit.height;
  // 앞뒤 스카이라인 배경 동 적층(background:true, baselineGap>=3)은 허용한다.
  if ((p1.background || p2.background) && Math.abs(b1 - b2) >= 3) {
    const maxSkyline = Math.max(0, Math.min(p1.kit.height, p2.kit.height) - 3);
    if (oy <= maxSkyline) return false;
  }
  const front = b1 > b2 ? p1 : b2 > b1 ? p2 : null;
  const rear = front === p1 ? p2 : front === p2 ? p1 : null;
  const allowRoofRows = front && rear && Math.abs(b1 - b2) >= 2 ? kitRoofOverhangRows(front.kit) : 0;
  const rearDoors = rear ? new Set(buildingDoorCells(rear.kit, rear.x, rear.y).map((c) => `${c.x},${c.y}`)) : null;
  const frontDoors = front ? new Set(buildingDoorCells(front.kit, front.x, front.y).map((c) => `${c.x},${c.y}`)) : null;

  const x0 = Math.max(p1.x, p2.x), x1 = Math.min(p1.x + p1.kit.width, p2.x + p2.kit.width);
  const y0 = Math.max(p1.y, p2.y), y1 = Math.min(p1.y + p1.kit.height, p2.y + p2.kit.height);
  for (let gy = y0; gy < y1; gy++) {
    for (let gx = x0; gx < x1; gx++) {
      const h1 = kitHasCell(p1.kit, gx - p1.x, gy - p1.y);
      const h2 = kitHasCell(p2.kit, gx - p2.x, gy - p2.y);
      if (!h1 || !h2) continue;
      if (front && rear && allowRoofRows > 0) {
        const fdy = gy - front.y;
        const k = `${gx},${gy}`;
        if (fdy < allowRoofRows && !rearDoors?.has(k) && !frontDoors?.has(k)) continue;
      }
      return true;
    }
  }
  if (rear && front && rearDoors) {
    for (const c of buildingDoorCells(rear.kit, rear.x, rear.y)) {
      if (c.x >= front.x && c.x < front.x + front.kit.width && c.y >= front.y && c.y < front.y + front.kit.height) {
        if (kitHasCell(front.kit, c.x - front.x, c.y - front.y)) return true;
      }
    }
  }
  return false;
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

/**
 * 4층(1층 바닥 · 2층 바닥덧그림 · 3층 상위 · 4층 상위덧그림) 깊이 정렬 합성기.
 * 나무 수관·덤불·건물 처마 앞뒤 소품·벽면 부착물·beodeulHouseSets 겉모습 치환을 Y-sort 로 조립한 뒤 한 번에 플러시한다.
 */
class CanvasLayerComposer {
  readonly stacks = new Map<number, UpperStackEntry[]>();
  readonly solidFoot = new Set<number>();
  readonly nonFoliageUpper = new Set<number>();
  readonly buildingFoot = new Set<number>();
  readonly buildingCore = new Set<number>();
  readonly buildingLowerWall = new Set<number>();
  readonly bridgeCells = new Set<number>();
  private seq = 0;

  constructor(
    private readonly map: GameMap,
    private readonly ts: TilesetDef,
    seedExisting: boolean,
    private readonly lookKey?: string,
  ) {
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

  canStamp(kit: StructureKitDef, x: number, y: number, opts: StampLayeredOptions = {}): boolean {
    const W = this.map.width;
    const H = this.map.height;
    if (x < 0 || y < 0 || x + kit.width > W || y + kit.height > H) return false;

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
        if (foliage && this.nonFoliageUpper.has(idx)) return false;
        const existing = this.stacks.get(idx);
        if (!existing?.length) continue;
        if (!allowOverlap) return false;
        const hasSolid = isBlockedTileInTileset(this.ts, up) || existing.some((e) => e.solid);
        const canUseL2 = foliage && existing.every((e) => e.foliage) && (this.map.lowerOverlayTiles?.[idx] ?? -1) < 0 && hasSolid;
        const maxDepth = canUseL2 ? 3 : 2;
        if (existing.length >= maxDepth) return false;
      }
    }
    return true;
  }

  stamp(rawKit: StructureKitDef, x: number, y: number, opts: StampLayeredOptions = {}): void {
    const kit = lookKit(
      this.ts,
      rawKit,
      this.lookKey ?? (this.ts.look ? (this.map.name || this.map.id) : undefined),
      `${x},${y}`,
    );
    const W = this.map.width;
    const H = this.map.height;
    const isBuilding = opts.isBuilding === true;
    const isBridge = opts.isBridge === true;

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

function isWaterTile(ts: TilesetDef, tile: number): boolean {
  if (tile < 0) return false;
  if (ts.id === "modern_city" && tile === 23) return true;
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
  if (ts.id === "joseon_baram" && tile >= 4 && tile <= 7) return true;
  if (ts.id === "modern_city" && ((tile >= 1 && tile <= 16) || (tile >= 20 && tile <= 22) || (tile >= 77 && tile <= 92))) return true;
  for (const ag of autotileGroupsForTileset(ts)) {
    if (ag.layer === "upper") continue;
    if (ag.memberTileIds.includes(tile) && hasToken(`${ag.id} ${ag.name ?? ""}`, ROAD_TOKENS)) return true;
  }
  for (const tg of ts.tileGroups ?? []) {
    if (tg.role === "wall" || tg.role === "prop" || tg.role === "building" || tg.role === "water") continue;
    if (tg.tileIds.includes(tile) && hasToken(`${tg.id} ${tg.name ?? ""}`, ROAD_TOKENS)) return true;
  }
  const meta = ts.tileMeta?.[tile];
  return meta?.role === "road" || !!meta?.tags?.some((t: string) => hasToken(t, ROAD_TOKENS));
}

function isBaseGrassTile(ts: TilesetDef, tile: number, baseTiles?: ReadonlySet<number>): boolean {
  if (tile < 0) return false;
  if (baseTiles && baseTiles.size > 0) return baseTiles.has(tile);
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

function normMatKey(s: string): string {
  return s.trim().toLowerCase().replace(/[\s·\-_/()]+/g, "");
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
      const isEndpoint = (i === 0 && s === 0);
      const disp = isEndpoint ? 0 : Math.sin(t * Math.PI) * ((smoothNoise2D(bx, by, 4.5, 41) - 0.5) * 3.0);
      wobbled.push({ x: Math.round(bx + px * disp), y: Math.round(by + py * disp) });
    }
  }
  wobbled.push(pts[pts.length - 1]!);
  return cellsForPath(W, H, { points: wobbled, width: p.width });
}

function paintCellsWithMaterial(
  draft: Project,
  map: GameMap,
  ts: TilesetDef,
  kits: Map<string, StructureKitDef>,
  material: string,
  cells: readonly { x: number; y: number }[],
  fallback?: () => void,
): { painted: readonly number[]; ok: boolean; error?: string } {
  if (!cells.length) return { painted: [], ok: true };
  const raw = material.trim().replace(/^[`"']+|[`"']+$/g, "").trim();
  if (!raw) return { painted: [], ok: true };
  const low = raw.toLowerCase();

  // 1) 직접 타일 번호(tile:N / N) 및 지형 키트(kit:<id>)
  const tileMatch = /^(?:tile:)?(\d+)$/i.exec(raw);
  if (tileMatch) {
    const tid = Number(tileMatch[1]);
    if (Number.isInteger(tid) && tid >= 0 && tid < ts.count) {
      const prevs = cells.map((c) => map.lowerTiles[c.y * map.width + c.x] ?? -1);
      for (const c of cells) map.lowerTiles[c.y * map.width + c.x] = tid;
      for (const ag of autotileGroupsForTileset(ts)) {
        if ((ag.layer ?? "lower") !== "lower") continue;
        if (prevs.some((prev) => autotileEditTriggersGroup(ag, prev, tid))) shapeAutotileGroupAround(map, ag, cells);
      }
      return { painted: [tid], ok: true };
    }
  }
  const normKit = normKitId(ts.id, raw);
  const terrainKit = raw.startsWith("kit:") ? kits.get(normKit) : kits.get(raw);
  if (terrainKit && terrainKit.rows.some((r) => r.tiles.some((t) => t >= 0))) {
    const minX = Math.min(...cells.map((c) => c.x));
    const minY = Math.min(...cells.map((c) => c.y));
    const prevs: number[] = [];
    const nexts: number[] = [];
    const painted = new Set<number>();
    for (const c of cells) {
      const idx = c.y * map.width + c.x;
      const prev = map.lowerTiles[idx] ?? -1;
      prevs.push(prev);
      const rx = ((c.x - minX) % terrainKit.width + terrainKit.width) % terrainKit.width;
      const ry = ((c.y - minY) % terrainKit.height + terrainKit.height) % terrainKit.height;
      const row = terrainKit.rows[ry];
      const lo = row?.tiles[rx] ?? -1;
      const up = row?.upperTiles?.[rx] ?? -1;
      if (lo >= 0) { map.lowerTiles[idx] = lo; painted.add(lo); }
      if (up >= 0) map.upperTiles[idx] = up;
      nexts.push(lo >= 0 ? lo : prev);
    }
    for (const ag of autotileGroupsForTileset(ts)) {
      if ((ag.layer ?? "lower") !== "lower") continue;
      if (prevs.some((prev, i) => autotileEditTriggersGroup(ag, prev, nexts[i]!))) shapeAutotileGroupAround(map, ag, cells);
    }
    return { painted: [...painted], ok: true };
  }

  // 2) 칩셋별 특수 기준 바닥(modern_city mc:green, beodeul_city beodeul_grass / beodeul_stone_court → 47-blob plaza)
  if (ts.id === "modern_city" && low === "mc:green") {
    const ids = [17, 18];
    const prevs = cells.map((c) => map.lowerTiles[c.y * map.width + c.x] ?? -1);
    const nexts: number[] = [];
    for (const c of cells) {
      const t = ids[cellHash(c.x, c.y) % ids.length]!;
      map.lowerTiles[c.y * map.width + c.x] = t;
      nexts.push(t);
    }
    for (const ag of autotileGroupsForTileset(ts)) {
      if ((ag.layer ?? "lower") !== "lower") continue;
      if (prevs.some((prev, i) => autotileEditTriggersGroup(ag, prev, nexts[i]!))) shapeAutotileGroupAround(map, ag, cells);
    }
    return { painted: ids, ok: true };
  }

  if (ts.id === "beodeul_city") {
    if (low === "beodeul_stone_court" || low === "beodeul:plaza") {
      const plazaAg = (ts.autotileGroups ?? []).find((g) => g.id === "beodeul_plaza_autotile");
      if (plazaAg) return paintCellsWithMaterial(draft, map, ts, kits, "beodeul_plaza_autotile", cells, fallback);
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

  // 3) 오토타일 그룹 우선(타일 그룹이 같은 이름으로 63개 엣지 변형을 담는 경우 방지)
  const ag = findMatchingAutotileGroup(ts, raw);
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
      const agMembers = new Set<number>(ag.memberTileIds);
      for (const other of autotileGroupsForTileset(ts)) {
        if (other.id === ag.id || other.layer === "upper") continue;
        // 내부 몸통 타일을 공유하는 형제 오토타일 그룹(예: cobble-on-turf ↔ cobble-on-cinder)은 방금 칠한 칸을 덮어쓰지 않도록 건너뛴다.
        if (other.memberTileIds.some((t) => agMembers.has(t))) continue;
        shapeAutotileGroupAround(view, other, cells);
      }
    }
    return { painted: ag.memberTileIds, ok: true };
  }

  // 4) 타일 그룹(연결 오토타일 · Wang 16-mask · 4×4 토로이달 · 다변형)
  const tg = findMatchingTileGroup(ts, raw);
  if (tg && tg.tileIds.length > 0) {
    const linkedAg = autotileForTileGroup(ts, tg);
    if (linkedAg) return paintCellsWithMaterial(draft, map, ts, kits, linkedAg.id, cells, fallback);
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
  const isAutotileMat = Boolean(findMatchingAutotileGroup(ts, mat))
    || (ts.id === "beodeul_city" && (mat.toLowerCase() === "beodeul_stone_court" || mat.toLowerCase() === "beodeul:plaza"));
  const wantsOrganic = Boolean(s.organic) || (typeof s.feather === "number" && s.feather > 0);
  // 비오토타일 사각 타일에 organic 흔들기를 걸면 16px 레고 계단이 생기므로 실제 오토타일에만 적용한다.
  const organic = wantsOrganic && isAutotileMat;
  const feather = organic ? (typeof s.feather === "number" && s.feather > 0 ? s.feather : 1) : 0;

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
    const cells = shape === "rect"
      ? (organic ? cellsForOrganicRect(map.width, map.height, payload as CanvasRect, feather) : cellsForRect(map.width, map.height, payload as CanvasRect))
      : shape === "ellipse"
        ? (organic ? cellsForOrganicEllipse(map.width, map.height, payload as CanvasRect, feather) : cellsForEllipse(map.width, map.height, payload as CanvasRect))
        : (organic ? cellsForOrganicPath(map.width, map.height, payload as CanvasPath) : cellsAlongPath(map, (payload as CanvasPath).points, Math.max(1, Math.min(8, Math.floor((payload as CanvasPath).width ?? 2)))));
    const res = paintCellsWithMaterial(draft, map, ts, kits, mat, cells, () => {
      if (shape === "path") {
        const p = payload as CanvasPath;
        fillRegionTool.run(draft, { mapId: map.id, path: p.points, width: Math.max(1, Math.min(8, Math.floor(p.width ?? 2))), material: mat });
      } else {
        const r = payload as CanvasRect;
        fillRegionTool.run(draft, { mapId: map.id, rect: { x: r.x, y: r.y, w: r.w, h: r.h }, material: mat, shape });
      }
    });
    if (!res.ok) errors.push(`surface ${mat} ${shape}: ${res.error ?? "failed"}`);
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
    const body = autotileBodyTile(g);
    const isWater = !isUpper && body >= 0 && isWaterTile(ts, body);
    const tag = isUpper
      ? "upper wall/fence"
      : isWater
        ? "water, blocked"
        : (g.neighborhood ?? 4) === 8
          ? "47-blob autotile (supports organic:true)"
          : "autotile";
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
  return { autotiles: autotiles.slice(0, 24), groundGroups };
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

/** 칩셋의 야외 재료·오토타일·키트 카탈로그. query/tag 지정 시 필터링된 카탈로그를, 기본은 칩셋별 정선 사전을 돌려준다. */
export function villageCanvasCatalog(ts: TilesetDef, options?: VillageCanvasCatalogOptions): string {
  const query = (options?.query ?? "").trim();
  const tag = (options?.tag ?? "").trim();
  if (query || tag) return filteredCanvasCatalog(ts, query, tag, options?.maxPerGroup);
  if (ts.id === "joseon_baram") return joseonCanvasCatalog(ts);
  if (ts.id === "beodeul_city") return beodeulCanvasCatalog(ts);
  return genericCanvasCatalog(ts);
}

function filteredCanvasCatalog(ts: TilesetDef, query: string, tag: string, rawMaxPerGroup?: number): string {
  const maxPerGroup = Math.max(10, Math.min(80, rawMaxPerGroup ?? 48));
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
      ? "47-blob autotile — smooth edges, supports organic:true"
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
    if (isRetiredKit(k)) continue;
    const idAndTags = `${k.id} ${(k.ai?.tags ?? []).join(" ")} ${k.name ?? ""}`;
    if (!includeIndoor && isIndoorKit(k)) continue;
    if (!includeNicheCourse && /-course-/i.test(k.id)) continue;
    let score = kitMatchesFilter(k, queryWords, tagLower);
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
    lines.push("- Repeating Ground/Road Kits (flat non-autotile slabs — straight edges only):");
    for (const { kit } of terrainKits.slice(0, 24)) {
      lines.push(`  - kit:${kit.id} (${kit.width}×${kit.height}) — ${kit.name ?? kit.id}`);
    }
  }
  if (ts.id === "modern_city") {
    lines.push("- Handy Korean urban/rural defaults: `mc-at-dirt-on-grass` (47-blob organic dirt road on grass), `mc-at-pave-on-grass` (47-blob stone paving on grass), `kit:mc-prop-kr-compound-asphalt` (urban road asphalt — pair with `mc-sidewalk-curb` or `mc-prop-kr-road-4lane`/`mc-prop-kr-road-2lane-ns` in lines[]), natural grass trees `mc-prop-park-tree-a` / `mc-prop-ginkgo-big-a` / `mc-ogv2-prop-street-tree-a/b` / `mc-prop-azalea-a/b`.");
  }

  const seenBldBase = new Set<string>();
  sortScored(buildings);
  const dedupBuildings = buildings.filter(({ kit }) => {
    const base = kit.id.replace(VARIANT_SUFFIX_RE, "");
    if (seenBldBase.has(base)) return false;
    seenBldBase.add(base);
    return true;
  });

  const fmtLine = (k: StructureKitDef) => {
    const ent = entrancePartOf(k);
    const door = ent ? ` door(${ent.dx},${entranceStepDy(k, ent)}) front(x+${ent.dx},y+${entranceFrontDy(ts, k, ent)})` : "";
    return `- ${k.id} (${k.width}×${k.height}${door}) — ${k.name ?? k.id}`;
  };

  lines.push("", `## 2. Buildings (${dedupBuildings.length} distinct families${buildings.length > dedupBuildings.length ? `, ${buildings.length} total variants` : ""})`);
  for (const { kit } of dedupBuildings.slice(0, maxPerGroup)) lines.push(fmtLine(kit));
  sortScored(trees);
  lines.push("", `## 3. Trees, Bushes & Foliage (${trees.length})`);
  for (const { kit } of trees.slice(0, maxPerGroup)) lines.push(fmtLine(kit));
  sortScored(fences);
  lines.push("", `## 4. Fences, Walls, Hedges & Borders (great for lines[]) (${fences.length})`);
  for (const { kit } of fences.slice(0, maxPerGroup)) lines.push(fmtLine(kit));
  sortScored(props);
  lines.push("", `## 5. Street, Village & Theme Props (${props.length})`);
  for (const { kit } of props.slice(0, maxPerGroup)) lines.push(fmtLine(kit));

  lines.push(
    "",
    "## 6. Usage Rules (Build in ONE atomic call!)",
    "- Use `buildingRows:[{ x, baselineY, gap:0, background?:true, sidewalk?:{material,depth}, items:[{kitId, props?:[{kitId,dx,dy,wallMount?}]}] }]` for dense urban blocks, `vignettes[]` for focal building+prop clusters, `lines[]` for fences/street trees/lamps, and `scatter:[{region:'border', overlap:true, kitIds:[...]}]` for interlocking perimeter groves.",
    "- Always use 47-blob autotiles (Section 1) with `organic:true` + `feather:1..2` for natural paths/yards/ponds.",
  );
  return lines.join("\n");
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

  const sampleRoad = (ts.id === "steampunk_city" ? autotiles.find((m) => m.id === "sp-v2-at-cobble-on-cinder")?.id : undefined)
    ?? autotiles.find((m) => m.tag.includes("autotile") && hasToken(`${m.id} ${m.name}`, ROAD_TOKENS))?.id
    ?? autotiles.find((m) => m.tag.includes("autotile"))?.id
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
      ? "Build a DENSE, WALL-TO-WALL CITY DISTRICT — NOT a sparse village with wavy blobs and empty tarmac voids! Pack 10–18 buildings shoulder-to-shoulder using `buildingRows[]` (gap: 0, auto-aligned baselineY & sidewalk, optional `background: true` rear skyline row!) or tight `buildings[]` along crisp orthogonal sidewalk `rects` framing 2–4 tile alleys and 4–6 tile avenues (~45–60% building coverage). Layer rich vertical & street-level density: overhead cables/holo-ribbons/pipe-arches spanning across streets & alleys, streetlamps (`lines[]`), vending/stall banks, lanterns, wall-mounted signs/banners (`wallMount: true`), and vehicles in road lanes. Vary the macro layout so every district is genuinely distinct."
      : "Design a genuinely distinct outdoor map tailored to the user's request — DO NOT fall back to a generic centered box + straight vertical main road! Vary the road topology (winding trails, diagonal avenues, oasis/riverbanks, terraced clusters, walled compounds, cul-de-sacs), use 47-blob autotiles with `organic: true` + `feather: 1..2`, use `vignettes[]` (focal building + tightly grouped props) / `buildingRows[]` / `lines[]` (fences, lanterns, trees) / `scatter[]` (perimeter groves with `overlap: true`), and frame every district richly.",
    "",
    "## 1. Ground & Autotile Materials (pass exact `id` in surfaces[].material or baseMaterial)",
    ...(autotiles.length ? autotiles.map((m) => `- \`${m.id}\` (${m.tag}) — ${m.name}`) : []),
    ...(groundGroups.length ? groundGroups.map((m) => `- \`${m.id}\` (${m.tag}) — ${m.name}`) : []),
    "",
    "## 2. Buildings & Landmarks — kitId(WxH door(dx,dy)); door front = (x+dx, y+H) must touch walkable road/sidewalk",
    ...(majorBlds.length ? [`- Major / Row Blocks / Landmarks: ${majorBlds.map(fmtKit).join(", ")}`] : []),
    ...(smallBlds.length ? [`- Shops / Houses / Corner Blocks: ${smallBlds.map(fmtKit).join(", ")}`] : []),
    "",
    "## 3. Overheads, Signs/Lighting/Decals, Vehicles, Stalls, Walls & Nature (kitId for bridges[] / lines[] / wallRings[] / stamps[] / scatter[])",
    ...(bridges.length ? [`- Bridges / Overheads / Arches (walkable underneath!): ${bridges.map(fmtKit).join(", ")}`] : []),
    ...(signsAndLights.length ? [`- Signs / Neon / Lanterns / Streetlamps / Wet Reflections & Decals: ${signsAndLights.map(fmtKit).join(", ")}`] : []),
    ...(vehicles.length ? [`- Vehicles / Transit: ${vehicles.map(fmtKit).join(", ")}`] : []),
    ...(streetLife.length ? [`- Stalls / Seating / Kiosks / Street Life: ${streetLife.map(fmtKit).join(", ")}`] : []),
    ...(walls.length ? [`- Walls / Fences / Barriers (great for lines[] / wallRings[]): ${walls.map(fmtKit).join(", ")}`] : []),
    ...(nature.length ? [`- Trees / Planters / Rocks / Nature (great for scatter[]): ${nature.map(fmtKit).join(", ")}`] : []),
    ...(props.length ? [`- Other Props: ${props.map(fmtKit).join(", ")}`] : []),
    "",
    "## 4. Layout Rules (validated automatically)",
    isUrban
      ? "- Use crisp orthogonal `rects` for city sidewalk blocks, straight/stepped avenues, tight 2–4 tile cross-alleys, and recessed plazas; reserve `paths`/`ellipses` with `organic: true` for canals or parks — avoid wavy rural blobs or empty voids."
      : "- Use multi-point stepped/curving `paths` (`width: 2–3`, gentle lateral jogs, `organic: true` on 47-blob autotiles — NOT rigid straight crossbars!) and `ellipses` (ponds, oases, plazas, groves, yards) alongside `rects` so the map feels handcrafted, not boxy.",
    isUrban
      ? "- Pack buildings tightly along both sides of streets & alleys (use `buildingRows[]` with `gap: 0` and optional `background: true` skyline row, 10–18 buildings total) and dress streets richly with overhead cables/pipes, lamps (`lines[]`), stalls, wall-mounts (`wallMount: true`), and vehicles."
      : "- Cluster buildings tightly along streets/squares (`buildingRows[]` or `vignettes[]`, 0–2 tile side gaps, staggered 3/4 depth rows — the 4-layer engine auto Y-sorts buildings/trees north-to-south and composites front roofs & canopies onto Layer 4 cleanly) and frame perimeters with `scatter:[{region:'border', overlap:true, kitIds:[...]}]`.",
    "- Never overlap solid building walls or place dry buildings on water (put bridges, piers, and ships/boats in `bridges[]` or `stamps[]` — water-borne kits are auto-registered & protected). Every building's door front `(x+dx, y+H)` must touch walkable ground/road and be reachable on foot from a map-edge road.",
    "- Once `make_place` succeeds with 0 errors, DO NOT run `fill_region`, `tile_erase`, or `repair_terrain` to repaint floors — autotile seams and structure registrations are finalized automatically! Stay 100% within `" + ts.id + "`'s native art style (do NOT import mismatched neon/modern props from other chipsets via `store_search`/`stamp_object`).",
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
      { kitId: "bd-bgen-m100-tshape-town-hall", x: 44, y: 11, label: "시청사" },
      { kitId: "bd-bgen-m100-timber-2f-townhouse", x: 5, y: 27, label: "반목조 주택" },
      { kitId: "bd-bgen-m100-brick-narrow-shop", x: 14, y: 26, label: "적벽돌 상점" },
      { kitId: "bd-bgen-m100-brick-awning-inn", x: 20, y: 29, label: "벽돌 여관" },
      { kitId: "bd-bgen-m100-marble-townhouse", x: 34, y: 28, label: "백대리석 저택" },
      { kitId: "bd-bgen-m100-village-bakery", x: 43, y: 30, label: "빵집" },
      { kitId: "bd-bgen-m100-thatch-cottage-1f", x: 51, y: 29, label: "살림집" },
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
    "- **Curbed Focal Plazas & Harbour Quays (`beodeul_plaza_autotile`, alias `beodeul_stone_court`)**: 4×4 varied flagstones with rounded 47-blob curbed edges! Use ONLY for genuine gathering squares (royal forecourt, cathedral parvis, market plaza `12×7–18×9`, village well square `6×5–9×6`, and the harbour stone wharf strip along the water) — compose stepped/chamfered shapes rather than one huge monotonous box!",
    "- **Stepped Medieval Stone Avenues (`beodeul_road_autotile`, width `2`)**: curbed stone streets that seamlessly open into `beodeul_plaza_autotile` squares! Use `width: 2` and multi-point stepped/gently-jogging paths (`1–2` tile lateral jogs around blocks/corners) so avenues read like authentic medieval streets.",
    "- **Organic Wavy Dirt/Sand Lanes & Rural Trails (`beodeul_sand_autotile`, width `2`)**: feathered wavy-edged earthen lane that blends organically into every biome ground! ALWAYS use `beodeul_sand_autotile` for rural/riverside village lanes, outer countryside exits, hillside trails, residential back-alleys, smithy/service yards, and coastal fringes (list `beodeul_sand_autotile` BEFORE stone roads/plazas in `surfaces[]`).",
    "- **Water / Harbour / River / Canal (`beodeul_canal_lake_47`, blocked unless bridged)**: ONLY use this water material! Engine auto-renders crisp 3/4 stone quay embankment walls wherever it borders `beodeul_plaza_autotile`/`beodeul_road_autotile`, organic rounded grassy banks wherever it borders `beodeul_grass`, and 3-band shimmering water depth!",
    "- **Rural Farmland & Fields**: `farmland` (tilled brown crop fields), `farmland_watered` (dark watered furrows), `beodeul_farm_lane` (farm dirt path) — dress fields with `bd-c-wheat-patch`, `bd-pick-riverside-mill-haystack`, `bd-pick-riverside-mill-scarecrow`, `bd-pick-riverside-mill-wheat-stooks-a/b`, and paddock rails!",
    "- **STRICT PALETTE DISCIPLINE**: Use ONLY the materials above! Do NOT mix random unlooked biome floors.",
    "",
    "## 2. Official 3/4 Stone Town Walls (`wallRings`) — for Walled Capitals & Citadel Cities",
    "- Pass `wallRings: [{ x, y, w, h, gate: { x } }]` (no wallKitH/material needed!). Code automatically builds official 3/4 medieval ashlar stone walls with battlements, 4 corner + mid watchtowers, north parapet stairs, a 4×8 arched south gatehouse (auto-snapped to your incoming south road!), and automatic N/W/E postern gates!",
    "- Exact wall safe bounds: for a walled capital use `width: 62, height: 50` and `wallRings: [{ x: 2, y: 2, w: 58, h: 46, gate: { x: 30 } }]` → safe interior is `x = 4..57`, `y = 8..40` (keep EVERY building inside `x + 2 .. x + w - 3` and `y + 6 .. y + h - 8`).",
    "",
    "## 3. Grand `building-gen` Compounds & Castles (26 Modular XL Landmarks!) + Stone/Blue-Slate Civic Halls",
    `- Royal Palaces, Cathedrals, Guildhalls & Harbour Compounds (\`bd-bgen-*\`): ${fmt([
      "bd-bgen-royal-terrace-palace",
      "bd-bgen-twin-spire-cathedral",
      "bd-bgen-royal-sunlight-cathedral",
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
      "bd-bgen-archmage-arcane-spire",
      "bd-bgen-adventurer-grand-guildhall",
      "bd-bgen-royal-paladin-cloister",
    ])}`,
    `- Castles, Citadels & European Regional XL Landmarks (\`bd-bgen-*\`): ${fmt([
      "bd-bgen-granite-royal-citadel",
      "bd-bgen-basalt-ironclad-keep",
      "bd-bgen-sandstone-frontier-bastion",
      "bd-bgen-crimson-garrison-castle",
      "bd-bgen-venetian-doge-palazzo",
      "bd-bgen-hanseatic-stepped-guildrow",
      "bd-bgen-baroque-verdigris-opera",
      "bd-bgen-andalusian-mudejar-alcazar",
      "bd-bgen-byzantine-polychrome-basilica",
      "bd-bgen-nordic-dragon-stave-hall",
    ])}`,
    `- Modular 2-Layer Civic Halls, Cathedrals, Keeps, Palaces & Guilds (\`bd-bgen-m100-*\`, 1,000-type catalog): ${fmt([
      "bd-bgen-m100-tshape-town-hall",
      "bd-bgen-m100-double-cross-cathedral",
      "bd-bgen-m100-grand-metropolitan-cathedral",
      "bd-bgen-m100-tall-cathedral-belfry-tower",
      "bd-bgen-m100-inner-castle-keep",
      "bd-bgen-m100-heavy-machicolated-keep",
      "bd-bgen-m100-beodeul-millennium-grand-palace",
      "bd-bgen-m100-supreme-rooftop-garden-plaza-hotel",
      "bd-bgen-m100-arcade-market-hall",
      "bd-bgen-m100-colonnade-covered-market",
      "bd-bgen-m100-flatroof-harbour-customs",
      "bd-bgen-m100-imperial-grand-port-citadel",
      "bd-bgen-m100-balcony-grand-tavern",
      "bd-bgen-m100-storybook-country-inn",
      "bd-bgen-m100-rooftop-beer-garden",
      "bd-bgen-m100-coaching-courtyard-inn",
    ])}`,
    "",
    "## 4. Modular 2-Layer Townhouses, Shops, Inns, Workshops, 026 Flat-Roof Villas & Cottages (`bd-bgen-m100-*`)",
    `- Inns, Taverns, Shops, Bakeries, Smithies & Harbour Facilities: ${fmt([
      "bd-bgen-m100-brick-awning-inn",
      "bd-bgen-m100-savory-pie-tavern",
      "bd-bgen-m100-flatroof-pergola-inn",
      "bd-bgen-m100-flatroof-sunlit-bakery",
      "bd-bgen-m100-village-bakery",
      "bd-bgen-m100-village-smithy",
      "bd-bgen-m100-grain-windmill",
      "bd-bgen-m100-river-watermill",
      "bd-bgen-m100-dockside-crane-workshop",
      "bd-bgen-m100-port-authority-office",
      "bd-bgen-m100-flatroof-maritime-warehouse",
      "bd-bgen-m100-courier-post-office",
      "bd-bgen-m100-oriel-general-store",
      "bd-bgen-m100-old-bookshop",
      "bd-bgen-m100-tailor-boutique",
      "bd-bgen-m100-jeweler-watchmaker",
    ])}`,
    `- Compact Cottages, Townhouses, 026 Flat-Roof Homes & Rural Cabins: ${fmt([
      "bd-bgen-m100-thatch-cottage-1f",
      "bd-bgen-m100-narrow-thatch-gable",
      "bd-bgen-m100-thatch-ext-stair-2f",
      "bd-bgen-m100-mossy-stone-cottage",
      "bd-bgen-m100-timber-2f-townhouse",
      "bd-bgen-m100-flat-stone-hut-1f",
      "bd-bgen-m100-moss-parapet-stone-home",
      "bd-bgen-m100-timber-deck-bungalow",
      "bd-bgen-m100-porch-flat-cottage",
      "bd-bgen-m100-marble-townhouse",
      "bd-bgen-m100-brick-narrow-shop",
      "bd-bgen-m100-narrow-slate-alley-home",
      "bd-bgen-m100-skylight-artist-loft",
      "bd-bgen-m100-green-turf-roof-cottage",
      "bd-bgen-m100-fishermans-moss-hut",
      "bd-bgen-m100-honey-apiary-parlor",
    ])}`,
    "",
    "## 5. Bridges, Harbour, Rural/Farm/River, Market Stalls, Royal Plaza & Foliage (`bridges[]` / `lines[]` / `stamps[]` / `scatter[]`)",
    `- Bridges & Piers (ALWAYS place in \`bridges[]\` over water — auto-registered & protected!): ${fmt(["bd-bridge-arch", "bd-v5-bridge-stone-ew", "bd-pick-riverside-mill-plank-footbridge", "bd-v5-bridge-rope-ns", "bd-v5-wooden-jetty-pier"])} (bd-bridge-arch 4×5, bd-v5-bridge-stone-ew 4×3 & bd-pick-riverside-mill-plank-footbridge 5×4 cross N-S rivers/canals width 3–4 E-W; bd-v5-wooden-jetty-pier 3×2: place \`y\` on the last row of your stone quay so row \`y\` meets the wharf and row \`y+1\` extends into harbour water!)`,
    `- Harbour Ships, Boats & Dockyard (water-borne ships/boats/buoys in \`stamps[]\` are auto-registered & safe over water!): ${fmt(["bd-v4-norse-longship-prow", "bd-v4-boat-bobbing", "bd-obj-canal-barge", "bd-obj-boat-on-rollers", "bd-v5-continent-dock-crane", "bd-obj-dock-crane", "bd-prop-mooring_bollard", "bd-prop-anchor_display", "bd-prop-net_rack", "bd-prop-fish_crates", "bd-obj-harbour-light", "bd-obj-buoy"])} (for trade ports, berth 1–2 large ships \`bd-v4-norse-longship-prow\` 4×5 directly in the harbour water beside your piers & cranes — not just tiny boats!)`,
    `- Rural, Riverside Mill, Farm & Forest Hamlet Kits (buildings + props): ${fmt(["bd-bgen-m100-grain-windmill", "bd-bgen-m100-river-watermill", "bd-out-cabin", "bd-out-cabin-small", "bd-v4-waterwheel-mill", "bd-pick-riverside-mill-waterwheel", "bd-pick-riverside-mill-sluice-gate", "bd-c-wheat-patch", "bd-pick-riverside-mill-haystack", "bd-pick-riverside-mill-wheat-stooks-a", "bd-pick-riverside-mill-wheat-stooks-b", "bd-pick-riverside-mill-scarecrow", "bd-pick-riverside-mill-flour-cart", "bd-pick-riverside-mill-laundry-line", "bd-pick-riverside-mill-millstones", "bd-obj-well-pump", "bd-obj-well-sweep", "bd-obj-paddock-rail", "bd-obj-paddock-gate", "bd-obj-picket-fence", "bd-out-woodpile", "bd-v4-campfire-kettle"])}`,
    `- Market Stalls, Carts & Trade Goods: ${fmt(["bd-prop-stall_cheese_meat", "bd-prop-stall_jug_bottle", "bd-prop-stall_herb_flower", "bd-prop-stall_veg", "bd-obj-bread-stall", "bd-obj-spice-stall", "bd-prop-flower_cart", "bd-prop-veg_cart", "bd-obj-loaded-wagon", "bd-prop-table_mugs", "bd-prop-parasol_table", "bd-prop-goods_pile", "bd-obj-barrel-pyramid"])}`,
    `- Royal Plaza, Gardens & Civic Props: ${fmt(["bd-capital-fountain", "bd-garden-formal", "bd-prop-statue_sage", "bd-prop-column_monument", "bd-prop-well_roofed", "bd-capital-banner-pole", "bd-capital-lamp-double", "bd-capital-lamp", "bd-prop-bench_wood", "bd-obj-bench-stone", "bd-obj-lion-statue", "bd-prop-flowerbed", "bd-obj-rose-arch"])}`,
    `- Trees & Hedges (auto-styled in project tree stand): ${fmt(["bd-tree-d43edd", "bd-tree-5844f6", "bd-tree-1a786c", "bd-tree-d61d7e", "bd-tree-03a8f7", "bd-tree-3e8732", "bd-tree-f4f319", "bd-prop-tree_planter", "bd-prop-hedge", "bd-mpart-cypress-tub"])}`,
    "",
    "## 6. Layout Rules (Cohesive Medieval Art Style, Flush Terraced Rows & Clean 3/4 Depth Stacking!)",
    "- **100% Unified Medieval Style**: Use ONLY the hand-pixelled medieval kits listed above (`bd-bgen-*`, `bd-house-mk-*`, `bd-house-rv-*`, `bd-bld-ref-*`, `bd-manor-*`, `beodeulHouseSets` `bd-house-h*`, `bd-v5/v6-bld-*`). Do NOT fetch off-style decorative sprites or retired block kits!",
    "- **Tight Flush Row-Blocks & Staggered 3/4 Depth Stacking**: Pack townhouses FLUSH side-by-side (`buildingRows[]` with `gap: 0` or `x2 = x1 + w1`) along both sides of avenues, and use staggered 3/4 depth rows — the 4-layer engine automatically Y-sorts buildings back-to-front by baseline (`y + h`) and composites front-building upper roofs onto Layer 4 cleanly!",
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
    "Design a genuinely distinct Joseon map matching the user's theme — NEVER copy a static reference snapshot (`joseon-v20-64x56` / `gungnae-96x96`) unless the user explicitly requested that preset. Mix terrains, curved paths, ellipses, L/U/courtyard hanok, multi-story inns, fortress walls, rocky cliffs, dark forests, ponds, docks or markets to fit the story.",
    "",
    "## 0. Reference Composition Patterns (Inspiration Only — Adapt Density & Layout, Never Clone)",
    "- Rural / Riverside Village (ref: 조선 마을 20호): 48x38..60x48, curving dirt lane (`paths` w:3) + meandering stream/pond (`조선 강·연못`) crossed by `jb-bridge`, 8–14 thatch/giwa houses grouped into 3–4 yards (`조선 마당`) framed by `jb-toldam`/fences, rice paddies (`조선 모 논`/`조선 밭이랑`) & `jb-waterwheel` along the outer edge, `jb-zelkova_*`/`jb-pine_*` forest border (`scatter`).",
    "- Walled Capital / Market Street (ref: 국내성): 54x44..68x52, outer `wallRings` (style:`fort`|`palace`) + `jb-gungnae_gate_great_8`, stone avenue (`국내성 석판 길`) T/crossroads, `jb-gwanah_7` / `jb-gn_g2_inn_6` / `jb-gn_l_giwa_6` + market cluster (`jb-market_stall*` + `jb-well`) + moat/lotus pond (`국내성 해자·못 (푸른 물)`).",
    "- Port / Mountain Temple / Hunting Wilds (ref: 조선 사냥터): port (`jb-ogv2-port-sailship`·`jb-ogv2-port-pier`·`jb-dock` on water), temple (`jb-ogv2-tpl-iljumun` → `jb-ogv2-tpl-pagoda5` → `jb-ogv2-tpl-buddha-shrine`), hunting wilds (`사냥터 숲 바닥(낙엽)` + `사냥터 짐승길` + `사냥터 바위산 윗면` + `jb-fld_cave_a`·`jb-fld_boulder_mass`, or 47-Blob snow/haunted/volcano/dragon-palace biomes).",
    "",
    "## 1. Ground & Autotile Materials (exact strings for surfaces[].material / baseMaterial)",
    "- Rural/Village: `조선 풀` (bright grass) · `조선 흙길 (4변형)` (dirt road) · `조선 마당 (4변형)` (courtyard dirt, blends w/ road) · `조선 모 논` (green rice paddy) · `조선 빈 논` (fallow paddy) · `조선 밭이랑` (tilled crops)",
    "- Capital/Palace: `국내성 석판 길` (stone avenue autotile) · `조선 판석` (stone paving) · `궁궐 마당` (palace court) · `국내성 해자·못 (푸른 물)` (blue fortress moat water)",
    "- Water: `조선 강·연못` (natural river/pond water, blocked unless bridged)",
    "- Mountain/Forest/Wilds: `사냥터 숲 바닥(낙엽)` (deep forest leaf floor) · `사냥터 키 큰 풀·억새` (tall reeds/grass) · `사냥터 짐승길` (forest trail) · `사냥터 바위산 윗면` (rocky mountain mesa/cliff) · `사냥터 늪` (marsh/bog)",
    "- Expanded Baram Biomes (47-blob remastered): `숲속 화강암 돌길 (47-Blob)` · `숲속 계곡 강물 (47-Blob·애니)` · `극지방 설원 눈밭 (47-Blob)` · `극지방 빙판 (47-Blob)` · `용궁 해저 모래바닥 (47-Blob)` · `흉가·유령굴 저주받은 흙 (47-Blob)` · `해골굴·지하묘지 석판 (47-Blob)` · `화산·지옥굴 현무암 (47-Blob)`",
    "",
    "## 2. Buildings & Landmarks — kitId(WxH door(dx,dy)); door front = (x+dx, y+H) must touch road/yard",
    `- 4 Sinsu Shrines & Class Guilds (OGv2): ${fmt(["jb-ogv2-shrine-cheongryong", "jb-ogv2-shrine-baekho", "jb-ogv2-shrine-jujak", "jb-ogv2-shrine-hyeonmu", "jb-ogv2-guild-martial", "jb-ogv2-guild-arcane"])}`,
    `- Port, Mountain, Temple & Capital Landmarks (OGv2): ${fmt(["jb-ogv2-port-sailship", "jb-ogv2-port-pier", "jb-ogv2-port-beacon-tower", "jb-ogv2-port-fish-stall", "jb-ogv2-port-fish-rack", "jb-ogv2-port-net-stand", "jb-ogv2-mtn-shingle-hut", "jb-ogv2-mtn-post-stable", "jb-ogv2-mtn-charcoal-kiln", "jb-ogv2-mtn-herb-rack", "jb-ogv2-mtn-oxcart", "jb-ogv2-mtn-rope-bridge", "jb-ogv2-tpl-buddha-shrine", "jb-ogv2-tpl-iljumun", "jb-ogv2-tpl-bell-pavilion", "jb-ogv2-tpl-pagoda5", "jb-ogv2-tpl-lotus-lantern", "jb-ogv2-tpl-sacred-tree", "jb-ogv2-cap-apothecary", "jb-ogv2-cap-lantern-arch", "jb-ogv2-cap-mask-stage", "jb-ogv2-cap-palanquin", "jb-ogv2-cap-side-giwa", "jb-ogv2-cap-side-thatch"])}`,
    `- Baram Biomes & Hunting Dungeon Landmarks (OGv2): ${fmt(["jb-ogv2-biome-seonang-tree", "jb-ogv2-biome-haunted-house", "jb-ogv2-biome-bone-altar", "jb-ogv2-biome-ice-igloo", "jb-ogv2-biome-dragon-gate", "jb-ogv2-biome-dungeon-stairs"])}`,
    `- Commoner Thatch & Guilds: ${fmt(["jb-thatch_jumak", "jb-thatch_smithy", "jb-thatch_bangatgan", "jb-thatch_house_6", "jb-thatch_house_5", "jb-thatch_house_4", "jb-thatch_house_3", "jb-thatch_hut_2", "jb-thatch_porch_5", "jb-thatch_gotgan", "jb-thatch_maguan", "jb-wondumak"])}`,
    `- Noble Giwa & Offices: ${fmt(["jb-giwa_house_6", "jb-giwa_house_5", "jb-giwa_house_4", "jb-giwa_house_3", "jb-giwa_seodang", "jb-giwa_seowon", "jb-giwa_haengnang_7", "jb-giwa_numa", "jb-giwa_sadang", "jb-gwanah_7", "jb-gwanah_5", "jb-pavilion_5", "jb-pavilion_5g", "jb-nugak"])}`,
    `- L/U/Courtyard Hanok & Multi-Story Inns/Shops: ${fmt(["jb-gn_l_giwa_6", "jb-gn_l_brown_5g", "jb-gn_l_teal_7", "jb-gn_l_thatch_5", "jb-gn_u_giwa_7", "jb-gn_u_brown_8g", "jb-gn_u_thatch_6", "jb-gn_g2_nugak_5", "jb-gn_g2_inn_6", "jb-gn_g3_nugak_4t", "jb-gn_g3_inn_7", "jb-gn_shop_smithy", "jb-gn_shop_butcher", "jb-gn_shop_cloth", "jb-gn_shop_armory"])}`,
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
    "- Use `paths` (curved roads/rivers) and `ellipses` (ponds/forest clearings/hills) alongside `rects`, `lines[]`, `vignettes[]`, and `scatter[]` so the village feels organic, not boxy.",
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

interface PlacedBuildingEntry {
  readonly kitId: string;
  readonly kit: StructureKitDef;
  readonly x: number;
  readonly y: number;
  readonly label?: string;
  readonly background?: boolean;
  readonly stoodOnWater?: boolean;
}

interface PendingPlacement {
  readonly kitId: string;
  readonly rect: { readonly x: number; readonly y: number; readonly w: number; readonly h: number };
  readonly before: ReturnType<typeof captureStructureTiles>;
  readonly label?: string;
}

function hitsStoneWallBand(band: StoneWallBand, x: number, y: number, w: number, h: number): boolean {
  const bx1 = x + w - 1;
  const by1 = y + h - 1;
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
  composer: CanvasLayerComposer,
  kits: Map<string, StructureKitDef>,
  wr: CanvasWallRing,
  errors: string[],
  placedBuildings: PlacedBuildingEntry[],
  pendingPlacements: PendingPlacement[],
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
    const southRoadRunNear = (targetX?: number): number => {
      let bestStart = -1, bestDist = 999, bestLen = 0;
      let runStart = -1, runLen = 0;
      const flush = () => {
        if (runStart < 0) return;
        const leftX = Math.max(x0 + 4, Math.min(x1 - 5, runStart));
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
      const res = paintCellsWithMaterial(draft, map, ts, kits, matName, inBounds);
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
        for (let wx = rx; wx < rx + rw; wx += stepH) { composer.stamp(kitH, wx, ry); count++; }
        for (let wx = rx; wx < rx + rw; wx += stepH) {
          if (wx + stepH - 1 >= gateX0 && wx <= gateX1) continue;
          composer.stamp(kitH, wx, ry + rh - topH); count++;
        }
      }
      if (kitV) {
        for (let wy = ry + topH; wy < ry + rh - topH; wy += stepV) {
          composer.stamp(kitV, rx, wy);
          composer.stamp(kitV, rx + rw - Math.max(1, kitV.width), wy);
          count += 2;
        }
      }
    }
    if (gate && gateKit && gateKitId) {
      const gy = ry + rh - gateKit.height;
      const rect = { x: gate.x, y: gy, w: gateKit.width, h: gateKit.height };
      const before = structureRectFitsMap(rect, map) ? captureStructureTiles(map, rect) : undefined;
      const stoodOnWater = before ? before.lower.some((t) => isWaterTile(ts, t)) : false;
      composer.stamp(gateKit, gate.x, gy, { isBuilding: true });
      if (before) pendingPlacements.push({ kitId: gateKitId, rect, before, label: gateKit.name });
      placedBuildings.push({ kitId: gateKitId, kit: gateKit, x: gate.x, y: gy, label: gateKit.name, stoodOnWater });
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
    const rect = { x: gate.x, y: gy, w: gateKit.width, h: gateKit.height };
    const before = structureRectFitsMap(rect, map) ? captureStructureTiles(map, rect) : undefined;
    const stoodOnWater = before ? before.lower.some((t) => isWaterTile(ts, t)) : false;
    composer.stamp(gateKit, gate.x, gy, { isBuilding: true });
    if (before) pendingPlacements.push({ kitId: gateKitId, rect, before, label: gateKit.name });
    placedBuildings.push({ kitId: gateKitId, kit: gateKit, x: gate.x, y: gy, label: gateKit.name, stoodOnWater });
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
  stoneWallBands: readonly StoneWallBand[],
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
    if (stoneWallBands.some((wb) => hitsStoneWallBand(wb, gx, gy, kit.width, kit.height))) {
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
  placedBuildings: PlacedBuildingEntry[],
  pendingPlacements: PendingPlacement[],
  buildingBodyCells: Set<number>,
  stoneWallBands: readonly StoneWallBand[],
  errors: string[],
  warnings: string[],
): { stamped: number; skipped: number } {
  const W = map.width;
  const H = map.height;
  let stamped = 0;
  let skipped = 0;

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

  const recordBuilding = (kid: string, kit: StructureKitDef, gx: number, gy: number, label?: string) => {
    const rect = { x: gx, y: gy, w: kit.width, h: kit.height };
    const before = structureRectFitsMap(rect, map) ? captureStructureTiles(map, rect) : undefined;
    const stoodOnWater = before ? before.lower.some((t) => isWaterTile(ts, t)) : false;
    composer.stamp(kit, gx, gy, { isBuilding: true });
    if (before) pendingPlacements.push({ kitId: kid, rect, before, label: label?.trim() || kit.name });
    for (let dy = 0; dy < kit.height; dy++) {
      for (let dx = 0; dx < kit.width; dx++) {
        if (kitHasCell(kit, dx, dy)) buildingBodyCells.add((gy + dy) * W + (gx + dx));
      }
    }
    placedBuildings.push({ kitId: kid, kit, x: gx, y: gy, label, stoodOnWater });
  };

  if (vig.building?.kitId) {
    const kid = normKitId(tilesetId, vig.building.kitId);
    const kit = kits.get(kid);
    if (!kit) {
      errors.push(`vignette unknown building kitId "${vig.building.kitId}"`);
    } else if (vig.x < 0 || vig.y < 0 || vig.x + kit.width > W || vig.y + kit.height > H) {
      errors.push(`vignette building ${kid}@(${vig.x},${vig.y}) out of bounds ${W}x${H}`);
    } else if (stoneWallBands.some((wb) => hitsStoneWallBand(wb, vig.x, vig.y, kit.width, kit.height))) {
      errors.push(`vignette building ${kid}@(${vig.x},${vig.y}) overlaps stone wall ring`);
    } else {
      recordBuilding(kid, kit, vig.x, vig.y, vig.building.label ?? vig.label);
    }
  }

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
    if (stoneWallBands.some((wb) => hitsStoneWallBand(wb, gx, gy, kit.width, kit.height))) {
      skipped++;
      continue;
    }
    resolvedParts.push({ part, kid, kit, gx, gy });
  }
  resolvedParts.sort((a, b) => (a.gy + a.kit.height) - (b.gy + b.kit.height) || a.gx - b.gx);

  const avoid = vig.avoidOverlap !== false;
  for (const item of resolvedParts) {
    if (item.part.isBuilding) {
      recordBuilding(item.kid, item.kit, item.gx, item.gy, item.part.label ?? vig.label);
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
  stoneWallBands: readonly StoneWallBand[],
  baseTileIds: ReadonlySet<number>,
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
    const tongue = (smoothNoise2D(x, y, 8.0, seed + 13) - 0.45) * Math.max(3.5, borderDepth * 1.15);
    const fine = (smoothNoise2D(x, y, 3.8, seed + 29) - 0.5) * 2.0;
    const d = Math.max(1, Math.round(borderDepth + tongue + fine));
    if (sides.has("N") && y < d) return true;
    if (sides.has("S") && y >= H - d) return true;
    if (sides.has("W") && x < d) return true;
    if (sides.has("E") && x >= W - d) return true;
    return false;
  };

  const candidates: { x: number; y: number; kit: StructureKitDef; score: number }[] = [];
  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) {
      const patchField = smoothNoise2D(x, y, 7.5, seed + 41);
      const jitter = (((cellHash(x + seed * 17, y + seed * 53) & 0xff) / 255) - 0.5) * 0.28;
      const specIdx = Math.max(0, Math.min(resolvedKits.length - 1, Math.floor((patchField + jitter) * resolvedKits.length)));
      const kit = resolvedKits[specIdx]!;
      if (x + kit.width > W || y + kit.height > H) continue;
      if (stoneWallBands.some((wb) => hitsStoneWallBand(wb, x, y, kit.width, kit.height))) continue;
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
    const tx = cand.x + (cand.kit.width - 1) / 2;
    const ty = cand.y + cand.kit.height - 1;
    const tooClose = chosen.some((p) => {
      const pairAuto = overlap
        ? Math.max(1.25, (cand.kit.width + p.kit.width) * 0.33)
        : defaultSpacing;
      let minDist = explicitSpacing != null ? (overlap ? Math.min(explicitSpacing, pairAuto) : explicitSpacing) : pairAuto;
      const sameAxis = Math.abs(p.tx - tx) < 0.5 || Math.abs(p.ty - ty) < 0.5;
      if (overlap && sameAxis && p.kit.id === cand.kit.id) minDist *= 1.55;
      else if (overlap && sameAxis) minDist *= 1.25;
      return Math.hypot(p.tx - tx, p.ty - ty) < minDist;
    });
    if (tooClose) continue;

    const foot = kitFootCells(ts, cand.kit, cand.x, cand.y, W, H, false);
    if (!foot.length) { skipped++; continue; }
    let ok = true;
    for (const f of foot) {
      const lo = map.lowerTiles[f.idx] ?? -1;
      if (protectedCells.has(f.idx) || isWaterTile(ts, lo)) { ok = false; break; }
      if (grassOnly && (isRoadOrYardTile(ts, lo) || !isBaseGrassTile(ts, lo, baseTileIds.size ? baseTileIds : undefined))) { ok = false; break; }
    }
    if (ok) {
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

/**
 * 도시·번화가 벽-맞댐 밀집 상가/스카이라인 열(`buildingRows[]`)을 baselineY 기준으로 조립한다.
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
  pendingPlacements: PendingPlacement[],
  buildingBodyCells: Set<number>,
  stoneWallBands: readonly StoneWallBand[],
  errors: string[],
  warnings: string[],
): { stamped: number; skipped: number } {
  const W = map.width;
  const H = map.height;
  let stamped = 0;
  let skipped = 0;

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
      if (stoneWallBands.some((wb) => hitsStoneWallBand(wb, gx, gy, kit.width, kit.height))) {
        errors.push(`buildingRow ${kid}@(${gx},${gy}) ${kit.width}x${kit.height} overlaps stone wall ring`);
        continue;
      }
      minX = Math.min(minX, gx);
      maxX = Math.max(maxX, gx + kit.width);
      maxBottomY = Math.max(maxBottomY, bottomY);
      resolved.push({ item, kid, kit, gx, gy, bottomY });
    }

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

    resolved.sort((a, b) => a.bottomY - b.bottomY || a.gx - b.gx);
    for (const r of resolved) {
      const rect = { x: r.gx, y: r.gy, w: r.kit.width, h: r.kit.height };
      const before = structureRectFitsMap(rect, map) ? captureStructureTiles(map, rect) : undefined;
      const stoodOnWater = before ? before.lower.some((t) => isWaterTile(ts, t)) : false;
      composer.stamp(r.kit, r.gx, r.gy, { isBuilding: true });
      if (before) pendingPlacements.push({ kitId: r.kid, rect, before, label: r.item.label?.trim() || r.kit.name });
      for (let dy = 0; dy < r.kit.height; dy++) {
        for (let dx = 0; dx < r.kit.width; dx++) {
          if (kitHasCell(r.kit, dx, dy)) buildingBodyCells.add((r.gy + dy) * W + (r.gx + dx));
        }
      }
      placedBuildings.push({
        kitId: r.kid,
        kit: r.kit,
        x: r.gx,
        y: r.gy,
        label: r.item.label,
        background: r.item.background ?? row.background,
        stoodOnWater,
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
        if (stoneWallBands.some((wb) => hitsStoneWallBand(wb, px, py, pkit.width, pkit.height))) {
          skipped++;
          continue;
        }
        deferredProps.push({ kit: pkit, gx: px, gy: py, wallMount: p.wallMount });
      }
    }
  }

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

function polishBeodeulCanvas(
  draft: Project,
  map: GameMap,
  ts: TilesetDef,
  kits: Map<string, StructureKitDef>,
  placedBuildings: readonly PlacedBuildingEntry[],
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

  // 1b. 넓게 비어 있는 석조 마당(beodeul_plaza_autotile) 한가운데에 둥근 연석 화단 자동 삽입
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

  // 2. 성곽 바깥 및 외곽 미사용 풀밭(737)에 자연 수림 테두리 프레이밍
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

  // 2c. 길·광장 ↔ 주변 타일 경계 유기적 블렌딩(연석 가로등·돌 화분·오목 모서리 덤불·통행 가능 풀/잔돌 데칼)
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
    const fy = ent ? b.y + entranceFrontDy(ts, b.kit, ent) : b.y + b.kit.height;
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
  const baseTileIds = new Set<number>();

  if (mode === "replace") {
    // edit_place 재시공 시 이전 턴 건물·소품 잔상(ghost)이 남지 않도록 4개 레이어를 완전히 비우고 새로 깐다.
    map.lowerTiles = new Array<number>(W * H).fill(-1);
    map.upperTiles = new Array<number>(W * H).fill(-1);
    if (map.lowerOverlayTiles) map.lowerOverlayTiles = new Array<number>(W * H).fill(-1);
    if (map.upperOverlayTiles) map.upperOverlayTiles = new Array<number>(W * H).fill(-1);
    delete (map as { shadowBits?: unknown }).shadowBits;

    const wholeCells = cellsInFillShape(map, { x: 0, y: 0, w: W, h: H }, "rect");
    const explicitBase = layout.baseMaterial?.trim();
    const autoBase = !explicitBase ? DEFAULT_BASE_MATERIAL[tilesetId] : undefined;
    const baseMat = explicitBase || autoBase;
    if (baseMat) {
      const res = paintCellsWithMaterial(draft, map, ts, kits, baseMat, wholeCells, () => {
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
      const fallbackTile = safeTile >= 0 ? safeTile : 0;
      for (let i = 0; i < map.lowerTiles.length; i++) if (map.lowerTiles[i]! < 0) map.lowerTiles[i] = fallbackTile;
      baseTileIds.add(fallbackTile);
    }
  } else {
    // Patch mode: optional upper cleanup rects
    for (const r of layout.clearUpperRects ?? []) {
      for (const c of cellsForRect(W, H, r)) {
        const idx = c.y * W + c.x;
        map.upperTiles[idx] = -1;
        if (map.upperOverlayTiles) map.upperOverlayTiles[idx] = -1;
      }
    }
  }

  // 1. Surfaces (rects, ellipses, curved paths) — autotile, Wang, tileGroup, kit:<id>, or tile:<n>
  for (const s of layout.surfaces ?? []) {
    paintSurface(draft, map, ts, kits, s, errors);
  }

  // 1b. 대각 강 굽이나 도로 접합부가 남긴 1칸 폭 톱니 물가·고립 물웅덩이를 주변 땅 타일로 정돈한다(jagged-water-spur 0 유지).
  if (mode === "replace" || (layout.surfaces?.length ?? 0) > 0) {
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
  }

  // Depth-sorted 4-layer compositor (2층 ground decals · 3층 upperTiles · 4층 upperOverlayTiles)
  const composer = new CanvasLayerComposer(map, ts, mode === "patch", options.lookKey);

  const placedBuildings: PlacedBuildingEntry[] = [];
  const pendingPlacements: PendingPlacement[] = [];
  const stoneWallBands: StoneWallBand[] = [];
  const bridgeCells = new Set<number>();
  const buildingBodyCells = new Set<number>();
  let stampedProps = 0;
  let skippedOverlaps = 0;

  // 2. Wall rings
  for (const wr of layout.wallRings ?? []) {
    stampedProps += stampWallRing(draft, map, ts, composer, kits, wr, errors, placedBuildings, pendingPlacements, stoneWallBands);
  }

  // 3. Repeating lines (fences, hedges, tree rows, 2-lane roads, utility poles, pavers)
  for (const line of layout.lines ?? []) {
    const res = stampLine(map, ts, composer, tilesetId, kits, line, mode === "patch", stoneWallBands, warnings);
    stampedProps += res.stamped;
    skippedOverlaps += res.skipped;
  }

  // 4. Bridges & piers (spanning bridges auto-center over water span; piers stay anchored to quay; all auto-registered in structurePlacements)
  for (const br of layout.bridges ?? []) {
    const kid = normKitId(tilesetId, br.kitId);
    const kit = kits.get(kid);
    if (!kit) {
      errors.push(`unknown bridge kitId "${br.kitId}"`);
      continue;
    }
    let bx = br.x;
    const by = br.y;
    const isPierOrJetty = /pier|jetty|잔교|부두/i.test(`${kid} ${kit.name ?? ""}`);
    if (!isPierOrJetty) {
      const midY = Math.max(0, Math.min(H - 1, by + Math.floor(kit.height / 2)));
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
        const waterGroup = (ts.autotileGroups ?? []).find((ag) => hasWaterToken(`${ag.id} ${ag.name ?? ""}`) && !ag.id.includes("ice"));
        const waterTile = waterGroup?.variantMap?.["255"] ?? map.lowerTiles[midY * W + bestStart]!;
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
    }
    const rect = { x: bx, y: by, w: kit.width, h: kit.height };
    const before = structureRectFitsMap(rect, map) ? captureStructureTiles(map, rect) : undefined;
    composer.stamp(kit, bx, by, { isBridge: true });
    if (before) {
      pendingPlacements.push({
        kitId: kid,
        rect,
        before,
        label: br.label?.trim() || kit.name,
      });
    }
    for (let dy = 0; dy < kit.height; dy++) {
      for (let dx = 0; dx < kit.width; dx++) {
        if (!kitHasCell(kit, dx, dy)) continue;
        const gx = bx + dx, gy = by + dy;
        if (gx >= 0 && gy >= 0 && gx < W && gy < H) bridgeCells.add(gy * W + gx);
      }
    }
    stampedProps += 1;
  }

  // 5. Buildings (north-to-south by bottomY for 3/4 depth stacking + auto-nudging around stone wall bands, solid wall/door collisions, water, and blocked doorways)
  const validBuildings: { b: CanvasStamp; kid: string; kit: StructureKitDef; order: number }[] = [];
  for (let i = 0; i < (layout.buildings ?? []).length; i++) {
    const b = layout.buildings![i]!;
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

  for (const { b, kid, kit } of validBuildings) {
    let bx = b.x;
    let by = b.y;
    const collidesPlaced = (nx: number, ny: number) => placedBuildings.some((p) =>
      buildingsCollide(p, { kit, x: nx, y: ny, background: b.background }),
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
      if (b.background) return false;
      for (const ent of entrancePartsOf(kit)) {
        const fx = nx + ent.dx;
        const fy = ny + ent.dy + (ent.h ?? 1);
        if (fx < 0 || fy < 0 || fx >= W || fy >= H) return true;
        const fi = fy * W + fx;
        if (isWaterTile(ts, map.lowerTiles[fi] ?? -1)) return true;
        if (stoneWallBands.some((wb) => hitsStoneWallBand(wb, fx, fy, 1, 1))) return true;
        if (composer.solidFoot.has(fi) || composer.buildingFoot.has(fi)) return true;
        for (const layer of [3, 4] as const) {
          const ut = layerTileAt(map, layer, fi);
          if (ut >= 0 && isBlockedTileInTileset(ts, ut)) return true;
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
    composer.stamp(kit, bx, by, { isBuilding: true });
    if (before) {
      pendingPlacements.push({
        kitId: kid,
        rect,
        before,
        label: b.label?.trim() || kit.name,
      });
    }
    for (let dy = 0; dy < kit.height; dy++) {
      for (let dx = 0; dx < kit.width; dx++) {
        if (kitHasCell(kit, dx, dy)) buildingBodyCells.add((by + dy) * W + (bx + dx));
      }
    }
    placedBuildings.push({ kitId: kid, kit, x: bx, y: by, label: b.label, background: b.background, stoodOnWater });
  }

  // 5a. Dense Urban Building Rows (shoulder-to-shoulder wall-to-wall packing + auto-aligned baselineY & sidewalk + 3/4 skyline stacking)
  if (layout.buildingRows?.length) {
    const res = stampBuildingRows(draft, map, ts, composer, tilesetId, kits, layout.buildingRows, placedBuildings, pendingPlacements, buildingBodyCells, stoneWallBands, errors, warnings);
    stampedProps += res.stamped;
    skippedOverlaps += res.skipped;
  }

  // 5b. Transparent irregular Vignettes (focal building/landmark + tightly coupled relative props + feathered apron)
  for (const vig of layout.vignettes ?? []) {
    const res = stampVignette(draft, map, ts, composer, tilesetId, kits, vig, placedBuildings, pendingPlacements, buildingBodyCells, stoneWallBands, errors, warnings);
    stampedProps += res.stamped;
    skippedOverlaps += res.skipped;
  }

  // 6. Stamps (trees, stalls, props, vehicles, signs, rocks, caves, docks, boats, ships, waterwheels)
  const reservedDoorFronts = new Set<string>();
  for (const pb of placedBuildings) {
    if (pb.background) continue;
    for (const dc of buildingDoorCells(pb.kit, pb.x, pb.y)) reservedDoorFronts.add(`${dc.x},${dc.y}`);
  }
  const defaultAvoid = mode === "patch";
  const waterwheelsToTrim: { x: number; y: number; w: number; h: number }[] = [];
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
      skippedOverlaps += 1;
      continue;
    }
    const wallMount = st.wallMount === true || isWallMountKit(kit);
    if (!wallMount && !AQUATIC_STAMP_RE.test(`${kid} ${kit.name ?? ""}`)) {
      const foot = kitFootCells(ts, kit, st.x, st.y, W, H, false);
      if (foot.some((f) => isWaterTile(ts, map.lowerTiles[f.idx] ?? -1))) {
        warnings.push(`stamp ${kid}@(${st.x},${st.y}) foot on water skipped`);
        skippedOverlaps += 1;
        continue;
      }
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
        const solid = t >= 0 && isBlockedTileInTileset(ts, t);
        if (solid && !wallMount && reservedDoorFronts.has(`${gx},${gy}`)) blocksDoor = true;
        if (solid && !wallMount && buildingBodyCells.has(ci)) hitsBuildingBody = true;
      }
    }
    if (blocksDoor) {
      warnings.push(`stamp ${kid}@(${st.x},${st.y}) blocks a building doorway — skipped`);
      skippedOverlaps += 1;
      continue;
    }
    if (hitsBuildingBody) {
      warnings.push(`stamp ${kid}@(${st.x},${st.y}) overlaps a building body — skipped`);
      skippedOverlaps += 1;
      continue;
    }
    const avoid = st.avoidOverlap ?? defaultAvoid;
    if (avoid && !composer.canStamp(kit, st.x, st.y, { allowOverlap: true, wallMount: st.wallMount })) {
      skippedOverlaps += 1;
      continue;
    }
    const rect = { x: st.x, y: st.y, w: kit.width, h: kit.height };
    const before = stampOnWater && structureRectFitsMap(rect, map) ? captureStructureTiles(map, rect) : undefined;
    composer.stamp(kit, st.x, st.y, { wallMount: st.wallMount });
    if (tilesetId === "beodeul_city" && kid === "bd-pick-riverside-mill-waterwheel") {
      waterwheelsToTrim.push({ x: st.x, y: st.y, w: kit.width, h: kit.height });
    }
    if (stampOnWater && before) {
      pendingPlacements.push({
        kitId: kid,
        rect,
        before,
        label: st.label?.trim() || kit.name,
      });
    }
    stampedProps += 1;
  }

  // 6b. Organic perimeter forest framing & clumped undergrowth scatter (auto-protects building doors!)
  if (layout.scatter?.length) {
    const protectedCells = new Set<number>();
    for (const b of placedBuildings) {
      for (const ent of entrancePartsOf(b.kit)) {
        const fx = b.x + ent.dx;
        const fy = b.y + entranceFrontDy(ts, b.kit, ent);
        const w = Math.max(1, ent.w ?? 1);
        for (let dy = -1; dy <= 1; dy++) {
          for (let dx = -1; dx <= w; dx++) {
            const gx = fx + dx, gy = fy + dy;
            if (gx >= 0 && gy >= 0 && gx < W && gy < H) protectedCells.add(gy * W + gx);
          }
        }
      }
    }
    for (const sc of layout.scatter) {
      const res = stampScatter(map, ts, composer, tilesetId, kits, sc, protectedCells, stoneWallBands, baseTileIds, warnings);
      stampedProps += res.stamped;
    }
  }

  // Flush Y-sorted multi-layer stacks into 2층(lowerOverlayTiles) · 3층(upperTiles) · 4층(upperOverlayTiles)
  const { layeredCells, threeDeepCells } = composer.flush();

  // 들판 자연 강가에서 bd-pick-riverside-mill-waterwheel 맨 아래 줄(석축 운하용 파란 물보라 기둥)이 풀밭에 떠 보이지 않게 정리한다.
  for (const ww of waterwheelsToTrim) {
    const botY = ww.y + ww.h - 1;
    if (botY < 0 || botY >= H) continue;
    let anyDryBot = false;
    for (let dx = 0; dx < ww.w; dx++) {
      if (!isWaterTile(ts, map.lowerTiles[botY * W + ww.x + dx] ?? -1)) { anyDryBot = true; break; }
    }
    if (anyDryBot) {
      for (let dx = 0; dx < ww.w; dx++) {
        const ci = botY * W + ww.x + dx;
        map.upperTiles[ci] = -1;
        setLayerTileAt(map, 4, ci, -1);
      }
    }
  }

  // Materialize structurePlacements after flush so `afterHash` reflects the exact 4-layer tiles
  const newPlacements: StructurePlacement[] = pendingPlacements.map((pp) =>
    makeStructurePlacement(map, {
      kitId: pp.kitId,
      rect: pp.rect,
      before: pp.before,
      source: "ai",
      ...(pp.label ? { label: pp.label } : {}),
    }),
  );
  const existingPlacements = mode === "replace"
    ? (map.structurePlacements ?? []).filter((pl) => pl.source !== "ai")
    : (map.structurePlacements ?? []);
  map.structurePlacements = [...existingPlacements, ...newPlacements];

  // 6c. 마감 패스:
  // - 버들항(beodeul_city, replace): 물 깊이·돌둑/자연둑 + 외곽 수림 프레이밍 + 길↔광장·풀밭 유기 블렌딩 + 바닥 꾸밈·풀 결(2층)
  // - 전 야외 칩셋: 건물·표면 중첩 뒤 남은 모든 하층 오토타일 경계 재정렬(audit_terrain autotile-seam 0 보장)
  const protectedStructCells = new Set<number>();
  for (const pl of map.structurePlacements) {
    for (let y = pl.y; y < pl.y + pl.h; y++) {
      for (let x = pl.x; x < pl.x + pl.w; x++) {
        if (x >= 0 && y >= 0 && x < W && y < H) protectedStructCells.add(y * W + x);
      }
    }
  }
  if (tilesetId === "beodeul_city" && mode === "replace") {
    stampedProps += polishBeodeulCanvas(draft, map, ts, kits, placedBuildings, stoneWallBands, bridgeCells, options.lookKey, options.lookTaken);
    polishMapTerrain(map, ts, undefined, (x, y) => !protectedStructCells.has(y * W + x));
  } else {
    polishMapTerrain(map, ts, undefined, (x, y) => !protectedStructCells.has(y * W + x));
  }

  if (mode === "replace") {
    map.locations = (map.locations ?? []).filter((l) => !(l.tags ?? []).includes("canvas-building"));
    for (const b of placedBuildings) {
      const locName = b.label?.trim() || b.kit.name || b.kitId;
      if (locName) {
        const ent = entrancePartOf(b.kit);
        const note = ent
          ? (() => {
            const pair = resolveCanvasDoorPair(draft, map, b.x, b.y, b.kit, ent);
            return `종류 ${b.kitId} · 문 (${pair.door[0]},${pair.door[1]}) · 문 앞 접근칸 (${pair.front[0]},${pair.front[1]})`;
          })()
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
  }

  // 7. Machine checks: coverage, edge entrance, BFS reachability, overlaps, building variety & door fronts
  let grassOnly = 0, upperFilled = 0, waterCells = 0, roadCells = 0, passableCells = 0;
  const edgeRoads: { x: number; y: number }[] = [];
  const baseCheck = baseTileIds.size > 0 ? baseTileIds : undefined;
  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) {
      const i = y * W + x;
      const lo = map.lowerTiles[i] ?? -1;
      const hasUpper = (map.upperTiles[i] ?? -1) >= 0 || (map.upperOverlayTiles?.[i] ?? -1) >= 0;
      const hasDecal = (map.lowerOverlayTiles?.[i] ?? -1) >= 0;
      if (hasUpper) upperFilled++;
      if (isWaterTile(ts, lo)) waterCells++;
      if (isRoadOrYardTile(ts, lo)) roadCells++;
      if (isBaseGrassTile(ts, lo, baseCheck) && !hasUpper && !hasDecal) grassOnly++;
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

  // 시작 맵을 다시 칠하거나 건물을 세워 기존 startPos 가 막혔으면 가장 가까운 도달 가능 보행 칸으로 자동 보정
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
      const ox = Math.min(ba.x + ba.kit.width, bb.x + bb.kit.width) - Math.max(ba.x, bb.x);
      const oy = Math.min(ba.y + ba.kit.height, bb.y + bb.kit.height) - Math.max(ba.y, bb.y);
      if (ox > 0 && oy > 0 && buildingsCollide(ba, bb)) {
        const bottomA = ba.y + ba.kit.height;
        const bottomB = bb.y + bb.kit.height;
        const baselineGap = Math.abs(bottomA - bottomB);
        const maxSkylineOverlap = Math.max(0, Math.min(ba.kit.height, bb.kit.height) - 3);
        const isValidSkylineStack = (ba.background || bb.background) && baselineGap >= 3 && oy <= maxSkylineOverlap;
        if (!isValidSkylineStack) {
          buildingOverlaps++;
          errors.push(`buildings overlap: ${ba.kitId}@(${ba.x},${ba.y}) & ${bb.kitId}@(${bb.x},${bb.y})`);
        }
      }
    }

    const ents = entrancePartsOf(ba.kit);
    let doorPair: readonly [number, number] | undefined;
    let frontPair: readonly [number, number] | undefined;

    if (!ba.background && ents.length === 1) {
      const ent = ents[0]!;
      const resolved = resolveCanvasDoorPair(draft, map, ba.x, ba.y, ba.kit, ent);
      const [frontX, frontY] = resolved.front;
      const [stepX, stepY] = resolved.step;
      const frontOccludedBySouthBuilding = placedBuildings.some((other, idx) =>
        idx !== a && (other.y + other.kit.height) > (ba.y + ba.kit.height)
        && frontX >= other.x && frontX < other.x + other.kit.width
        && frontY >= other.y && frontY < other.y + other.kit.height,
      );
      if (!frontOccludedBySouthBuilding) {
        doorPair = resolved.door;
        frontPair = resolved.front;
        doors.push({
          piece: ba.kitId,
          name: ba.label?.trim() || ba.kit.name || ba.kitId,
          door: doorPair,
          step: resolved.step,
          front: frontPair,
          ...(resolved.width > 1 ? { width: resolved.width } : {}),
        });
        doorsTotal++;
        const inB = frontX >= 0 && frontY >= 0 && frontX < W && frontY < H;
        const reach = (inB && visited[frontY * W + frontX] === 1)
          || (stepX >= 0 && stepX < W && stepY >= 0 && stepY < H && visited[stepY * W + stepX] === 1)
          || (stepX >= 0 && stepX < W && stepY + 1 >= 0 && stepY + 1 < H && visited[(stepY + 1) * W + stepX] === 1);
        if (reach) doorsReachable++;
        else unreachableDoors.push(`${ba.kitId}@(${ba.x},${ba.y}) front=(${frontX},${frontY})`);
        if (inB && isRoadOrYardTile(ts, map.lowerTiles[frontY * W + frontX] ?? -1)) doorsOnRoad++;
      }
    } else if (!ba.background && ents.length === 0 && isSignatureBuildingKit(ba.kitId)) {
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
      doorPair = [frontX, doorY];
      frontPair = [frontX, frontY];
      doors.push({
        piece: ba.kitId,
        name: baseName,
        door: doorPair,
        step: [frontX, doorY],
        front: frontPair,
      });
      doorsTotal++;
      const inB = frontX >= 0 && frontY >= 0 && frontX < W && frontY < H;
      if (reach || waterAllowed) doorsReachable++;
      else unreachableDoors.push(`${ba.kitId}@(${ba.x},${ba.y}) front=(${frontX},${frontY})`);
      if (inB && isRoadOrYardTile(ts, map.lowerTiles[frontY * W + frontX] ?? -1)) doorsOnRoad++;
    } else if (!ba.background && ents.length > 1) {
      const baseName = ba.label?.trim() || ba.kit.name || ba.kitId;
      let anyReached = false;
      const bottomEnts = ents.filter((e) => entranceStepDy(ba.kit, e) === ba.kit.height - 1);
      const checked = bottomEnts.length ? bottomEnts : [entrancePartOf(ba.kit)!];
      for (const ent of ents) {
        const resolved = resolveCanvasDoorPair(draft, map, ba.x, ba.y, ba.kit, ent);
        const [frontX, frontY] = resolved.front;
        const [stepX, stepY] = resolved.step;
        const inB = frontX >= 0 && frontY >= 0 && frontX < W && frontY < H;
        const reach = (inB && visited[frontY * W + frontX] === 1)
          || (stepX >= 0 && stepX < W && stepY >= 0 && stepY < H && visited[stepY * W + stepX] === 1);
        if (reach) {
          anyReached = true;
          if (!doorPair) {
            doorPair = resolved.door;
            frontPair = resolved.front;
          }
          doors.push({
            piece: ba.kitId,
            name: baseName,
            door: resolved.door,
            step: resolved.step,
            front: resolved.front,
            ...(resolved.width > 1 ? { width: resolved.width } : {}),
          });
        }
      }
      const primary = resolveCanvasDoorPair(draft, map, ba.x, ba.y, ba.kit, checked[0]!);
      const [pFrontX, pFrontY] = primary.front;
      doorsTotal++;
      if (anyReached) {
        doorsReachable++;
      } else {
        doorPair = primary.door;
        frontPair = primary.front;
        doors.push({
          piece: ba.kitId,
          name: baseName,
          door: doorPair,
          step: primary.step,
          front: frontPair,
          ...(primary.width > 1 ? { width: primary.width } : {}),
        });
        unreachableDoors.push(`${ba.kitId}@(${ba.x},${ba.y}) front=(${pFrontX},${pFrontY})`);
      }
      if (pFrontX >= 0 && pFrontY >= 0 && pFrontX < W && pFrontY < H && isRoadOrYardTile(ts, map.lowerTiles[pFrontY * W + pFrontX] ?? -1)) {
        doorsOnRoad++;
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
