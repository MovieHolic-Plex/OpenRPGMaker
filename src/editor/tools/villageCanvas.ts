// 칩셋 공용 얇은 평면 마을 캔버스 시공기(2026-12-01 탈빌더 방향).
// 절차적 배치 공식은 0%다 — 모델이 좌표·곡선 길·강·연못·건물·담장·소품을 직접 JSON 으로 쓰고,
// 이 모듈은 단일 draft 위에서 오토타일 재계산·스탬프·겹침/물위/문앞 도달성 검사만 즉시 수행한다.
// 우선 joseon_baram(조선·바람의나라풍) 야외 359종 키트와 19종 오토타일 전체를 해금하며,
// 같은 계약으로 다른 평면 칩셋(무림·에도·사막 등)에도 확장 가능하다.
import { isPassable } from "@/project/collision";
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
    "(outdoor flat chipset, e.g. joseon_baram) exact cell-by-cell village canvas you author directly — code adds nothing on its own; it only paints surfaces (autotiles auto-shape), stamps wallRings/bridges/buildings/stamps, and checks overlaps & door reachability.",
  properties: {
    name: { type: "string" },
    tilesetId: { type: "string", description: "chipset id (defaults to joseon_baram when style is joseon)" },
    width: { type: "integer", description: "map width in tiles (24–72, typical 48)" },
    height: { type: "integer", description: "map height in tiles (20–64, typical 40)" },
    baseMaterial: { type: "string", description: "optional base fill material replacing default grass (e.g. '사냥터 숲 바닥(낙엽)' or '조선 풀')" },
    surfaces: {
      type: "array",
      description: "ground/water/road/yard/paddy/forest/rock surfaces painted IN ORDER. Prefer curved paths & ellipses for organic rivers, ponds, hills and winding roads!",
      items: {
        type: "object",
        properties: {
          material: { type: "string", description: "exact material name from the catalog" },
          rects: { type: "array", items: RECT_ITEM },
          ellipses: { type: "array", items: RECT_ITEM, description: "organic rounded ponds, groves, hills, plazas" },
          paths: {
            type: "array",
            description: "winding roads, rivers, stone avenues along polyline points",
            items: {
              type: "object",
              properties: {
                points: { type: "array", items: { type: "object", properties: { x: { type: "integer" }, y: { type: "integer" } }, required: ["x", "y"] } },
                width: { type: "integer", description: "path width in cells (2–4)" },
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
      description: "optional rectangular walled compounds (mud | palace | fort) with optional south gate",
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
    bridges: { type: "array", items: STAMP_ITEM, description: "bridges stamped over water (align E-W road with deck rows)" },
    buildings: { type: "array", items: STAMP_ITEM, description: "buildings & gates stamped on dry land" },
    stamps: { type: "array", items: STAMP_ITEM, description: "trees, bushes, stalls, rocks, caves, wells, docks, boats, props" },
  },
  required: ["width", "height", "surfaces", "buildings"],
} as const;

const fillRegionTool = CONSTRUCTION_TOOLS_V3.find((t) => t.name === "fill_region")!;

/** 같은 칩셋의 structureKit 을 맵의 lower/upper 타일에 직접 찍는다(-1 칸은 기존 땅을 보존). 다리·동굴·선착장처럼 물·바위 위 배치도 막히지 않고 수 밀리초 안에 끝난다. */
function stampKitDirect(map: GameMap, kit: StructureKitDef, x: number, y: number): void {
  const W = map.width;
  const H = map.height;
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
      if (lo >= 0) map.lowerTiles[idx] = lo;
      if (up >= 0) map.upperTiles[idx] = up;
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
  for (const ag of ts.autotileGroups ?? []) {
    if (/water|pool|bog/i.test(ag.id) && ag.memberTileIds.includes(tile)) return true;
  }
  return false;
}

function isRoadOrYardTile(ts: TilesetDef, tile: number): boolean {
  if (tile < 0) return false;
  for (const ag of ts.autotileGroups ?? []) {
    if (/road|yard|slab|palace_court|trail/i.test(ag.id) && ag.memberTileIds.includes(tile)) return true;
  }
  return ts.id === "joseon_baram" && tile >= 4 && tile <= 7;
}

function isBaseGrassTile(ts: TilesetDef, tile: number): boolean {
  if (tile < 0) return false;
  if (ts.id === "joseon_baram") return tile >= 0 && tile <= 3;
  const meta = ts.tileMeta?.[tile];
  return !!meta?.tags?.some((t: string) => t === "grass" || t === "meadow");
}

function kitsOfTileset(ts: TilesetDef): Map<string, StructureKitDef> {
  return new Map((ts.structureKits ?? []).map((k) => [k.id, k]));
}

function entrancePartOf(k: StructureKitDef) {
  const parts = (k as unknown as { parts?: { id?: string; kind: string; dx: number; dy: number; w?: number; h?: number }[] }).parts ?? [];
  return parts.find((p) => p.kind === "entrance" && p.id === "door") ?? parts.find((p) => p.kind === "entrance");
}

/** 칩셋의 야외 재료·오토타일·키트 카탈로그(영어 안내 + 정확한 id·크기·문 좌표). 조선은 359종 야외 키트를 주제별로 압축 정리해 전부 해금한다. */
export function villageCanvasCatalog(ts: TilesetDef): string {
  if (ts.id === "joseon_baram") return joseonCanvasCatalog(ts);
  const lines: string[] = [
    `# Village Canvas Catalog (chipset ${ts.id}, 16px flat cells) — use exact ids`,
    "## Materials (surfaces[].material)",
    ...(ts.autotileGroups ?? []).slice(0, 20).map((g) => `- ${g.name} (${g.id})`),
    "",
    "## Structure Kits (kitId | WxH | door front | name)",
  ];
  for (const k of (ts.structureKits ?? []).slice(0, 120)) {
    const ent = entrancePartOf(k);
    lines.push(`- ${k.id} | ${k.width}x${k.height} | ${ent ? `front(x+${ent.dx},y+${k.height})` : "-"} | ${k.name}`);
  }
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
    `- Walls & Fences (or use wallRings): ${fmt(["jb-wall_h", "jb-wall_v", "jb-palace_wall_h", "jb-palace_wall_v", "jb-fort_wall_h", "jb-fence_h", "jb-toldam", "jb-dolmadam", "jb-sarip"])}`,
    "",
    "## 4. Layout Rules (validated automatically)",
    "- Use `paths` (curved roads/rivers) and `ellipses` (ponds/forest clearings/hills) alongside `rects` so the village feels organic, not boxy.",
    "- Never overlap buildings with each other or with water. Every building's door front `(x+dx, y+H)` must be reachable on foot from a map-edge road.",
    `- JSON shape: ${VILLAGE_CANVAS_FORMAT}`,
  ].join("\n");
}

function stampWallRing(
  map: GameMap,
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

export function layVillageCanvasInDraft(
  draft: Project,
  layout: VillageCanvasLayout,
  options: {
    readonly tilesetId?: string;
    readonly prepare: (W: number, H: number, tilesetId: string) => { map: GameMap };
  },
): ToolExecResult {
  const tilesetId = layout.tilesetId?.trim() || options.tilesetId || "joseon_baram";
  const ts = draft.tilesets[tilesetId];
  if (!ts) throw new ToolError(`tileset "${tilesetId}" is not in this project.`, { code: "tileset-missing" });

  const W = Math.max(16, Math.min(80, Math.floor(Number(layout.width) || 48)));
  const H = Math.max(16, Math.min(80, Math.floor(Number(layout.height) || 40)));
  const { map } = options.prepare(W, H, tilesetId);
  const mapId = map.id;
  const kits = kitsOfTileset(ts);
  const errors: string[] = [];
  const warnings: string[] = [];

  // 0. Optional base material (e.g. dark forest leaf floor instead of bright grass)
  if (layout.baseMaterial?.trim()) {
    try {
      fillRegionTool.run(draft, { mapId, rect: { x: 0, y: 0, w: W, h: H }, material: layout.baseMaterial.trim(), shape: "rect" });
    } catch (err) {
      warnings.push(`baseMaterial "${layout.baseMaterial}": ${err instanceof Error ? err.message : String(err)}`);
    }
  }

  // 1. Surfaces (rects, ellipses, curved paths) — single-draft in-place autotile reconciliation
  for (const s of layout.surfaces ?? []) {
    const mat = String(s.material ?? "").trim();
    if (!mat) continue;
    for (const r of s.rects ?? []) {
      try {
        fillRegionTool.run(draft, { mapId, rect: { x: r.x, y: r.y, w: r.w, h: r.h }, material: mat, shape: "rect" });
      } catch (err) {
        errors.push(`surface ${mat} rect(${r.x},${r.y},${r.w}x${r.h}): ${err instanceof Error ? err.message : String(err)}`);
      }
    }
    for (const e of s.ellipses ?? []) {
      try {
        fillRegionTool.run(draft, { mapId, rect: { x: e.x, y: e.y, w: e.w, h: e.h }, material: mat, shape: "ellipse" });
      } catch (err) {
        errors.push(`surface ${mat} ellipse(${e.x},${e.y},${e.w}x${e.h}): ${err instanceof Error ? err.message : String(err)}`);
      }
    }
    for (const p of s.paths ?? []) {
      if (!p.points?.length) continue;
      try {
        fillRegionTool.run(draft, { mapId, path: p.points, width: Math.max(1, Math.min(8, Math.floor(p.width ?? 2))), material: mat });
      } catch (err) {
        errors.push(`surface ${mat} path(${p.points.length}pts): ${err instanceof Error ? err.message : String(err)}`);
      }
    }
  }

  const placedBuildings: { kitId: string; kit: StructureKitDef; x: number; y: number; label?: string }[] = [];
  let stampedProps = 0;

  // 2. Wall rings
  for (const wr of layout.wallRings ?? []) {
    stampedProps += stampWallRing(map, tilesetId, kits, wr, errors, placedBuildings);
  }

  // 3. Bridges
  for (const br of layout.bridges ?? []) {
    const kid = normKitId(tilesetId, br.kitId);
    const kit = kits.get(kid);
    if (!kit) {
      errors.push(`unknown bridge kitId "${br.kitId}"`);
      continue;
    }
    stampKitDirect(map, kit, br.x, br.y);
    stampedProps += 1;
  }

  // 4. Buildings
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
    stampKitDirect(map, kit, b.x, b.y);
    placedBuildings.push({ kitId: kid, kit, x: b.x, y: b.y, label: b.label });
  }

  // 5. Stamps (trees, stalls, props, rocks, caves, docks, boats)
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
    stampKitDirect(map, kit, st.x, st.y);
    stampedProps += 1;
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
      if (isBaseGrassTile(ts, lo) && up < 0) grassOnly++;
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
        buildingOverlaps++;
        errors.push(`buildings overlap: ${ba.kitId}@(${ba.x},${ba.y}) & ${bb.kitId}@(${bb.x},${bb.y})`);
      }
    }
    const ent = entrancePartOf(ba.kit);
    if (ent) {
      const stepX = ba.x + ent.dx;
      const stepY = ba.y + ent.dy;
      const frontX = ba.x + ent.dx;
      const frontY = ba.y + ba.kit.height;
      // Door tile = first blocked tile above stepping-stone (matching joseonInteriorLink resolveDoor)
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
      const reach = inB && (visited[frontY * W + frontX] === 1 || (stepY < H && visited[stepY * W + stepX] === 1));
      if (reach) doorsReachable++;
      else unreachableDoors.push(`${ba.kitId}@(${ba.x},${ba.y}) front=(${frontX},${frontY})`);
      if (inB && isRoadOrYardTile(ts, map.lowerTiles[frontY * W + frontX] ?? -1)) doorsOnRoad++;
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
    summary: `${map.name}: ${tilesetId} canvas (${W}×${H}, ${placedBuildings.length} buildings, ${stampedProps} props/walls/bridges, doors ${doorsReachable}/${doorsTotal} reachable, bare grass ${stats.bareGrassPct}%)`,
    warnings,
    data: { mapId, tilesetId, entrance, doors, stats, errors },
  };
}
