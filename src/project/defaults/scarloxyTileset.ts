// Scarloxy 10-Chipset Official Tileset Builder & Symbolic Landmark Stamping Bridge.
//
// Builds complete, ready-to-use OpenRPGMaker `TilesetDef` records for all 10
// Scarloxy GBA-Pokemon chipsets (480x256 = 30x16 = 480 tiles of 16x16) directly
// from `scarloxyPackManifest.json`, with accurate:
//   - 4-way passability (solid trunks/walls/cliffs/water/fences vs walkable paths/bridges/archways)
//   - Overhead priority (`"upper"`) for tree canopies, gate crossbars, and tall building roof tops
//   - Terrain tags (tall grass, water, mud, waterfall, lava, hotspring, sand, snow, ash)
//   - One-way jump ledges (`ledgeDirections` for `route-ledge-waterfall` south/west/east ledges)
//   - Gym directional spinner slide tiles (`slideTiles` for `gym-court-floor`)
//   - Rich `tileMeta` tags for water/waterfall/mud/biome tall-grass runtime polish
//   - Symbolic block stamping helpers (`stampScarloxyBlock`, `scarloxyBlockTileId`)

import {
  SCARLOXY_CHIPSET_ASSETS,
  SCARLOXY_PACK_MANIFEST,
} from "@/assets/scarloxyPack";
import { blockedFlag, passableFlag } from "@/project/tilesetPassage";
import type {
  GameMap,
  PassFlag,
  SlideRule,
  TileAiMetadata,
  TileGroupLayer,
  TilesetDef,
} from "@/project/types";

export const SCARLOXY_TILESET_FAMILY = "scarloxy-gba";
export const SCARLOXY_SHEET_TILE_SIZE = 16;
export const SCARLOXY_SHEET_COLUMNS = 30;
export const SCARLOXY_SHEET_ROWS = 16;
export const SCARLOXY_SHEET_TILE_COUNT = SCARLOXY_SHEET_COLUMNS * SCARLOXY_SHEET_ROWS;

export const SCARLOXY_CHIPSET_PACK_IDS = [
  "grassland",
  "wilds",
  "indoor",
  "city",
  "harbor",
  "volcano",
  "traditional",
  "interior-props",
  "dungeon-gym",
  "marsh-factory",
] as const;

export type ScarloxyPackId = (typeof SCARLOXY_CHIPSET_PACK_IDS)[number];

/** Canonical terrain tag constants shared across all 10 Scarloxy GBA chipsets. */
export const SCARLOXY_TERRAIN_TAGS = {
  NORMAL: 0,
  TALL_GRASS: 1,
  WATER: 2,
  MUD: 3,
  WATERFALL: 4,
  LAVA: 5,
  HOTSPRING: 6,
  SAND: 7,
  SNOW: 8,
  ASH: 9,
} as const;

export type ScarloxyManifestBlock =
  (typeof SCARLOXY_PACK_MANIFEST.chipsets)[number]["blocks"][number];

type PackRegistryEntry = {
  readonly packId: ScarloxyPackId;
  readonly tilesetId: string;
  readonly textureKey: string;
  readonly file: string;
  readonly name: string;
  readonly biomeTag: string;
};

const PACK_REGISTRY: readonly PackRegistryEntry[] = [
  {
    packId: "grassland",
    tilesetId: "scarloxy_grassland",
    textureKey: "tex_scarloxy_chipset_grassland",
    file: "scarloxy-chipset-grassland.png",
    name: "Scarloxy 초원 마을 ChipSet",
    biomeTag: "grass",
  },
  {
    packId: "wilds",
    tilesetId: "scarloxy_wilds",
    textureKey: "tex_scarloxy_chipset_wilds",
    file: "scarloxy-chipset-wilds.png",
    name: "Scarloxy 사막/설원 ChipSet",
    biomeTag: "wilds",
  },
  {
    packId: "indoor",
    tilesetId: "scarloxy_indoor",
    textureKey: "tex_scarloxy_chipset_indoor",
    file: "scarloxy-chipset-indoor.png",
    name: "Scarloxy 실내 가구 ChipSet",
    biomeTag: "indoor",
  },
  {
    packId: "city",
    tilesetId: "scarloxy_city",
    textureKey: "tex_scarloxy_chipset_city",
    file: "scarloxy-chipset-city.png",
    name: "Scarloxy 대도시 ChipSet (GBA 포켓몬)",
    biomeTag: "city",
  },
  {
    packId: "harbor",
    tilesetId: "scarloxy_harbor",
    textureKey: "tex_scarloxy_chipset_harbor",
    file: "scarloxy-chipset-harbor.png",
    name: "Scarloxy 항구·해변·연구소·도로 ChipSet (GBA 포켓몬)",
    biomeTag: "harbor",
  },
  {
    packId: "volcano",
    tilesetId: "scarloxy_volcano",
    textureKey: "tex_scarloxy_chipset_volcano",
    file: "scarloxy-chipset-volcano.png",
    name: "Scarloxy 화산·온천·협곡 ChipSet (GBA 포켓몬)",
    biomeTag: "ash",
  },
  {
    packId: "traditional",
    tilesetId: "scarloxy_traditional",
    textureKey: "tex_scarloxy_chipset_traditional",
    file: "scarloxy-chipset-traditional.png",
    name: "Scarloxy 전통·단풍·신사·발광숲 ChipSet (GBA 포켓몬)",
    biomeTag: "autumn",
  },
  {
    packId: "interior-props",
    tilesetId: "scarloxy_interior_props",
    textureKey: "tex_scarloxy_chipset_interior_props",
    file: "scarloxy-chipset-interior-props.png",
    name: "Scarloxy 실내 전문 기물 ChipSet (센터·연구소·마트·민가)",
    biomeTag: "indoor",
  },
  {
    packId: "dungeon-gym",
    tilesetId: "scarloxy_dungeon_gym",
    textureKey: "tex_scarloxy_chipset_dungeon_gym",
    file: "scarloxy-chipset-dungeon-gym.png",
    name: "Scarloxy 동굴·유적·온실체육관 ChipSet (GBA 포켓몬)",
    biomeTag: "dungeon",
  },
  {
    packId: "marsh-factory",
    tilesetId: "scarloxy_marsh_factory",
    textureKey: "tex_scarloxy_chipset_marsh_factory",
    file: "scarloxy-chipset-marsh-factory.png",
    name: "Scarloxy 대습초원·사파리·발전소 ChipSet (GBA 포켓몬)",
    biomeTag: "swamp",
  },
];

export const SCARLOXY_TILESET_IDS: Readonly<Record<ScarloxyPackId, string>> = Object.fromEntries(
  PACK_REGISTRY.map((entry) => [entry.packId, entry.tilesetId]),
) as Record<ScarloxyPackId, string>;

const ENTRY_BY_LOOKUP = new Map<string, PackRegistryEntry>();
for (const entry of PACK_REGISTRY) {
  const underscorePack = entry.packId.replace(/-/g, "_");
  ENTRY_BY_LOOKUP.set(entry.packId, entry);
  ENTRY_BY_LOOKUP.set(underscorePack, entry);
  ENTRY_BY_LOOKUP.set(entry.tilesetId, entry);
  ENTRY_BY_LOOKUP.set(entry.tilesetId.replace(/_/g, "-"), entry);
  ENTRY_BY_LOOKUP.set(entry.textureKey, entry);
  ENTRY_BY_LOOKUP.set(entry.file, entry);
  ENTRY_BY_LOOKUP.set(entry.file.replace(/\.png$/i, ""), entry);
}

function resolvePackEntry(packId: string): PackRegistryEntry | undefined {
  const normalized = packId.trim().toLowerCase();
  return ENTRY_BY_LOOKUP.get(normalized);
}

/** Resolve canonical TilesetId (e.g. `"scarloxy_harbor"`) from any packId / alias. */
export function scarloxyTilesetId(packId: ScarloxyPackId | string): string {
  const entry = resolvePackEntry(packId);
  if (!entry) {
    throw new Error(`Unknown Scarloxy chipset packId "${packId}". Expected one of: ${SCARLOXY_CHIPSET_PACK_IDS.join(", ")}`);
  }
  return entry.tilesetId;
}

function tileIndexAt(col: number, row: number): number {
  return row * SCARLOXY_SHEET_COLUMNS + col;
}

function makeMeta(
  label: string,
  description: string,
  opts: {
    readonly role?: string;
    readonly tags?: readonly string[];
    readonly defaultLayer?: TileGroupLayer;
    readonly passage?: "passable" | "solid" | "star";
    readonly terrainTag?: number;
    readonly repeatability?: "auto" | "center" | "fixed" | "repeat";
  } = {},
): TileAiMetadata {
  return {
    label,
    description,
    ...(opts.tags && opts.tags.length > 0 ? { tags: [...opts.tags] } : {}),
    ...(opts.role ? { role: opts.role } : {}),
    ...(opts.defaultLayer ? { defaultLayer: opts.defaultLayer } : {}),
    ...(opts.passage ? { passage: opts.passage } : {}),
    ...(opts.terrainTag !== undefined ? { terrainTag: opts.terrainTag } : {}),
    ...(opts.repeatability ? { repeatability: opts.repeatability } : {}),
    source: "bundled-default",
  };
}

/** Archway blocks where the top row is overhead (`upper` + passable) and bottom center opens cleanly. */
const ARCHWAY_BLOCKS = new Set<string>([
  "trad-torii-gate",
  "canyon-arch",
  "safari-gate-arch",
  "ruin-gate",
  "cave-entrance-arch",
  "gym-glass-arch",
]);

/** Walkable bridge blocks placed as structures that the player can cross. */
const WALKABLE_BRIDGE_BLOCKS = new Set<string>([
  "wooden-bridge",
  "cave-bridge",
]);

interface TileBuildState {
  readonly passability: PassFlag[];
  readonly priority: ("lower" | "upper")[];
  readonly terrain: number[];
  readonly tileMeta: TileAiMetadata[];
  readonly ledgeDirections: Record<string, "up" | "down" | "left" | "right">;
  readonly slideTiles: Record<string, SlideRule>;
}

function setTile(
  state: TileBuildState,
  col: number,
  row: number,
  spec: {
    readonly passable: boolean;
    readonly priority: "lower" | "upper";
    readonly terrain?: number;
    readonly label: string;
    readonly description: string;
    readonly role?: string;
    readonly tags?: readonly string[];
    readonly defaultLayer?: TileGroupLayer;
    readonly repeatability?: "auto" | "center" | "fixed" | "repeat";
  },
): void {
  if (col < 0 || col >= SCARLOXY_SHEET_COLUMNS || row < 0 || row >= SCARLOXY_SHEET_ROWS) return;
  const idx = tileIndexAt(col, row);
  state.passability[idx] = spec.passable ? passableFlag() : blockedFlag();
  state.priority[idx] = spec.priority;
  if (spec.terrain !== undefined) state.terrain[idx] = spec.terrain;
  const passage: "passable" | "solid" | "star" = !spec.passable
    ? "solid"
    : spec.priority === "upper"
      ? "star"
      : "passable";
  state.tileMeta[idx] = makeMeta(spec.label, spec.description, {
    role: spec.role,
    tags: spec.tags,
    defaultLayer: spec.defaultLayer,
    passage,
    terrainTag: spec.terrain ?? state.terrain[idx],
    repeatability: spec.repeatability,
  });
}

/** Apply pixel-verified semantic overrides for specialized Scarloxy terrain & prop kits. */
function applySpecializedBlockRules(
  packId: ScarloxyPackId,
  block: ScarloxyManifestBlock,
  state: TileBuildState,
): void {
  const { col: bx, row: by, w, h, name } = block;

  // 1. Harbor: route-ledge-waterfall (col 12..17, row 0..3)
  if (packId === "harbor" && name === "route-ledge-waterfall") {
    // South jump ledges (row 0, cols 12..14) + centered south ledge (row 1, col 13)
    const southLedges: readonly [number, number][] = [
      [bx + 0, by + 0],
      [bx + 1, by + 0],
      [bx + 2, by + 0],
      [bx + 1, by + 1],
    ];
    for (const [c, r] of southLedges) {
      setTile(state, c, r, {
        passable: true,
        priority: "lower",
        terrain: SCARLOXY_TERRAIN_TAGS.NORMAL,
        label: "남쪽 점프 턱 (Ledge South)",
        description: "아래쪽으로 뛰어내릴 수 있는 포켓몬 일방통행 점프 턱입니다.",
        role: "terrain",
        tags: ["ledge", "ledge-down", "route", "grass"],
        defaultLayer: "lower",
      });
      state.ledgeDirections[String(tileIndexAt(c, r))] = "down";
    }
    // West jump ledge (row 1, col 12)
    setTile(state, bx + 0, by + 1, {
      passable: true,
      priority: "lower",
      terrain: SCARLOXY_TERRAIN_TAGS.NORMAL,
      label: "서쪽 점프 턱 (Ledge West)",
      description: "왼쪽으로 뛰어내릴 수 있는 포켓몬 일방통행 점프 턱입니다.",
      role: "terrain",
      tags: ["ledge", "ledge-left", "route", "grass"],
      defaultLayer: "lower",
    });
    state.ledgeDirections[String(tileIndexAt(bx + 0, by + 1))] = "left";
    // East jump ledge (row 1, col 14)
    setTile(state, bx + 2, by + 1, {
      passable: true,
      priority: "lower",
      terrain: SCARLOXY_TERRAIN_TAGS.NORMAL,
      label: "동쪽 점프 턱 (Ledge East)",
      description: "오른쪽으로 뛰어내릴 수 있는 포켓몬 일방통행 점프 턱입니다.",
      role: "terrain",
      tags: ["ledge", "ledge-right", "route", "grass"],
      defaultLayer: "lower",
    });
    state.ledgeDirections[String(tileIndexAt(bx + 2, by + 1))] = "right";

    // White & wooden route fences (cols 12..14, rows 2..3) -> solid
    for (let dy = 2; dy <= 3; dy += 1) {
      for (let dx = 0; dx <= 2; dx += 1) {
        setTile(state, bx + dx, by + dy, {
          passable: false,
          priority: "lower",
          terrain: SCARLOXY_TERRAIN_TAGS.NORMAL,
          label: dy === 2 ? "흰 도로 울타리" : "나무 도로 울타리",
          description: "도로 경계 울타리입니다. 통행 불가.",
          role: "fence",
          tags: ["fence", "route", "solid"],
          defaultLayer: "upper",
        });
      }
    }

    // 3x3 Waterfall (cols 15..17, rows 0..2) -> solid water with waterfall tags for playSceneWaterFx
    for (let dy = 0; dy <= 2; dy += 1) {
      for (let dx = 3; dx <= 5; dx += 1) {
        setTile(state, bx + dx, by + dy, {
          passable: false,
          priority: "lower",
          terrain: SCARLOXY_TERRAIN_TAGS.WATERFALL,
          label: dy === 2 ? "폭포 물보라" : "폭포 낙수",
          description: "수직으로 쏟아지는 폭포 타일입니다. 수면 폭포 연출이 자동 적용됩니다.",
          role: "water",
          tags: ["water", "waterfall", "폭포", "cascade"],
          defaultLayer: "lower",
        });
      }
    }

    // Stepping stones over shallow stream (cols 15..17, row 3) -> passable
    for (let dx = 3; dx <= 5; dx += 1) {
      setTile(state, bx + dx, by + 3, {
        passable: true,
        priority: "lower",
        terrain: SCARLOXY_TERRAIN_TAGS.NORMAL,
        label: "징검다리",
        description: "물 위를 건너는 징검다리 타일입니다. 통행 가능.",
        role: "terrain",
        tags: ["stepping-stone", "route", "passable"],
        defaultLayer: "lower",
      });
    }
    return;
  }

  // 2. Harbor: harbor-pier-kit (col 0..5, row 0..3)
  if (packId === "harbor" && name === "harbor-pier-kit") {
    // Row 2 cols 0..5 is harbor water below pier/quay; col 5 row 3 is buoy on water
    for (let dx = 0; dx < w; dx += 1) {
      setTile(state, bx + dx, by + 2, {
        passable: false,
        priority: "lower",
        terrain: SCARLOXY_TERRAIN_TAGS.WATER,
        label: "항구 해수면",
        description: "항구 부두 아래 물 타일입니다. 서핑으로 이동 가능.",
        role: "water",
        tags: ["water", "harbor", "surf"],
        defaultLayer: "lower",
      });
    }
    setTile(state, bx + 5, by + 3, {
      passable: false,
      priority: "lower",
      terrain: SCARLOXY_TERRAIN_TAGS.WATER,
      label: "항구 부표",
      description: "항구 수면 위 부표입니다. 통행 불가.",
      role: "water",
      tags: ["water", "buoy", "harbor"],
      defaultLayer: "lower",
    });
    return;
  }

  // 3. Harbor: harbor-beach-kit (col 6..11, row 0..3)
  if (packId === "harbor" && name === "harbor-beach-kit") {
    for (let dy = 0; dy < h; dy += 1) {
      for (let dx = 0; dx < w; dx += 1) {
        const isBeachStrip = dy === 3;
        const isSandCenter = dx === 1 && dy === 1;
        const isCoralIslandCenter = dx === 4 && dy === 1;
        const isWaterCell = !isBeachStrip && !isSandCenter && !isCoralIslandCenter && (dx >= 3 || dy === 0 || dy === 2);
        if (isWaterCell) {
          setTile(state, bx + dx, by + dy, {
            passable: false,
            priority: "lower",
            terrain: SCARLOXY_TERRAIN_TAGS.WATER,
            label: "해변 산호초 파도",
            description: "열대 해변의 파도·산호초 수면입니다. 서핑으로 이동 가능.",
            role: "water",
            tags: ["water", "beach", "waves", "surf"],
            defaultLayer: "lower",
          });
        } else {
          setTile(state, bx + dx, by + dy, {
            passable: true,
            priority: "lower",
            terrain: SCARLOXY_TERRAIN_TAGS.SAND,
            label: "백사장 해변",
            description: "걸을 수 있는 백사장 타일입니다.",
            role: "terrain",
            tags: ["sand", "beach", "harbor"],
            defaultLayer: "lower",
          });
        }
      }
    }
    return;
  }

  // 4. Volcano: volcano-ash-kit (col 0..7, row 0..3)
  if (packId === "volcano" && name === "volcano-ash-kit") {
    for (let dy = 0; dy < h; dy += 1) {
      for (let dx = 0; dx < w; dx += 1) {
        const isAshGrass = dx >= 6 && dy === 2;
        if (isAshGrass) {
          setTile(state, bx + dx, by + dy, {
            passable: true,
            priority: "lower",
            terrain: SCARLOXY_TERRAIN_TAGS.TALL_GRASS,
            label: "화산재 풀숲",
            description: "화산재가 쌓인 조우 풀숲입니다.",
            role: "terrain",
            tags: ["tall-grass", "ash", "volcano", "encounter"],
            defaultLayer: "lower",
          });
        } else {
          setTile(state, bx + dx, by + dy, {
            passable: true,
            priority: "lower",
            terrain: SCARLOXY_TERRAIN_TAGS.ASH,
            label: "화산재 협곡 지형",
            description: "화산재·붉은 협곡 지형 타일입니다.",
            role: "terrain",
            tags: ["ash", "volcano", "canyon"],
            defaultLayer: "lower",
          });
        }
      }
    }
    return;
  }

  // 5. Volcano: volcano-lava-pool & onsen-hotspring-kit
  if (packId === "volcano" && name === "volcano-lava-pool") {
    for (let dy = 0; dy < h; dy += 1) {
      for (let dx = 0; dx < w; dx += 1) {
        const isIslandCenter = dx === 4 && dy === 1;
        setTile(state, bx + dx, by + dy, {
          passable: isIslandCenter,
          priority: "lower",
          terrain: isIslandCenter ? SCARLOXY_TERRAIN_TAGS.ASH : SCARLOXY_TERRAIN_TAGS.LAVA,
          label: isIslandCenter ? "용암 암반 섬" : "용암 마그마",
          description: isIslandCenter ? "용암 가운데 딛고 설 수 있는 암반입니다." : "부글거리는 화산 용암입니다. 통행 불가.",
          role: isIslandCenter ? "terrain" : "water",
          tags: isIslandCenter ? ["ash", "volcano"] : ["lava", "용암", "magma", "volcano"],
          defaultLayer: "lower",
        });
      }
    }
    return;
  }

  if (packId === "volcano" && name === "onsen-hotspring-kit") {
    for (let dy = 0; dy < h; dy += 1) {
      for (let dx = 0; dx < w; dx += 1) {
        const isHotSpringPool = dx < 3;
        const isBambooFence = dx >= 3 && dy === 0;
        if (isHotSpringPool) {
          setTile(state, bx + dx, by + dy, {
            passable: false,
            priority: "lower",
            terrain: SCARLOXY_TERRAIN_TAGS.HOTSPRING,
            label: "노천 온천수",
            description: "김이 모락모락 오르는 노천 온천수입니다.",
            role: "water",
            tags: ["water", "hotspring", "온천", "onsen"],
            defaultLayer: "lower",
          });
        } else {
          setTile(state, bx + dx, by + dy, {
            passable: !isBambooFence,
            priority: "lower",
            terrain: SCARLOXY_TERRAIN_TAGS.NORMAL,
            label: isBambooFence ? "온천 대나무 울타리" : "온천 목조 데크",
            description: isBambooFence ? "온천 울타리입니다. 통행 불가." : "온천 목조 바닥입니다. 통행 가능.",
            role: isBambooFence ? "fence" : "terrain",
            tags: isBambooFence ? ["fence", "onsen"] : ["wood", "deck", "onsen"],
            defaultLayer: "lower",
          });
        }
      }
    }
    return;
  }

  // 6. Traditional: trad-bamboo-pond-kit (col 6..11, row 0..3)
  if (packId === "traditional" && name === "trad-bamboo-pond-kit") {
    for (let dy = 0; dy < h; dy += 1) {
      for (let dx = 0; dx < w; dx += 1) {
        const isKoiPond = dx < 3 && dy < 3;
        const isGlowingTallGrass = dx >= 3 && dy < 3;
        const isBridge = dx >= 3 && dy === 3;
        if (isKoiPond) {
          setTile(state, bx + dx, by + dy, {
            passable: false,
            priority: "lower",
            terrain: SCARLOXY_TERRAIN_TAGS.WATER,
            label: "잉어 연꽃 연못",
            description: "잉어와 연꽃이 떠 있는 전통 연못입니다.",
            role: "water",
            tags: ["water", "pond", "traditional", "surf"],
            defaultLayer: "lower",
          });
        } else if (isGlowingTallGrass) {
          setTile(state, bx + dx, by + dy, {
            passable: true,
            priority: "lower",
            terrain: SCARLOXY_TERRAIN_TAGS.TALL_GRASS,
            label: "대나무 발광 풀숲",
            description: "반딧불이 맴도는 대나무숲 조우 풀밭입니다.",
            role: "terrain",
            tags: ["tall-grass", "grass", "bamboo", "traditional", "encounter"],
            defaultLayer: "lower",
          });
        } else if (isBridge) {
          setTile(state, bx + dx, by + dy, {
            passable: true,
            priority: "lower",
            terrain: SCARLOXY_TERRAIN_TAGS.NORMAL,
            label: "주홍 아치 다리",
            description: "연못을 건너는 주홍 아치 다리입니다.",
            role: "terrain",
            tags: ["bridge", "traditional"],
            defaultLayer: "lower",
          });
        } else {
          // Bamboo fence row 3, cols 6..8
          setTile(state, bx + dx, by + dy, {
            passable: false,
            priority: "lower",
            terrain: SCARLOXY_TERRAIN_TAGS.NORMAL,
            label: "대나무 울타리",
            description: "전통 대나무 울타리입니다. 통행 불가.",
            role: "fence",
            tags: ["fence", "bamboo", "traditional"],
            defaultLayer: "upper",
          });
        }
      }
    }
    return;
  }

  // 7. Marsh & Factory: marsh-boardwalk-kit (col 0..7, row 0..3)
  if (packId === "marsh-factory" && name === "marsh-boardwalk-kit") {
    for (let dy = 0; dy < h; dy += 1) {
      for (let dx = 0; dx < w; dx += 1) {
        if (dx < 3 && dy < 3) {
          setTile(state, bx + dx, by + dy, {
            passable: false,
            priority: "lower",
            terrain: SCARLOXY_TERRAIN_TAGS.WATER,
            label: "늪지 연못",
            description: "연꽃이 피어 있는 대습초원 연못입니다. 서핑으로 이동 가능.",
            role: "water",
            tags: ["water", "marsh", "swamp", "surf"],
            defaultLayer: "lower",
          });
        } else if (dx >= 3 && dx <= 5 && dy < 3) {
          setTile(state, bx + dx, by + dy, {
            passable: true,
            priority: "lower",
            terrain: SCARLOXY_TERRAIN_TAGS.NORMAL,
            label: "목조 산책로 데크",
            description: "대습초원 위를 건너는 목조 데크입니다.",
            role: "terrain",
            tags: ["boardwalk", "deck", "marsh"],
            defaultLayer: "lower",
          });
        } else if (dx >= 6 && dy < 2) {
          setTile(state, bx + dx, by + dy, {
            passable: true,
            priority: "lower",
            terrain: SCARLOXY_TERRAIN_TAGS.MUD,
            label: "늪지 진흙 바닥",
            description: "발이 빠지는 진흙 바닥입니다. 이동 속도가 0.75배로 느려지고 진흙 물방울이 튑니다.",
            role: "terrain",
            tags: ["mud", "진흙", "marsh", "swamp"],
            defaultLayer: "lower",
          });
        } else if (dx >= 6 && dy >= 2) {
          setTile(state, bx + dx, by + dy, {
            passable: true,
            priority: "lower",
            terrain: SCARLOXY_TERRAIN_TAGS.TALL_GRASS,
            label: "사파리 습지 풀숲",
            description: "사파리 대습초원의 깊은 조우 풀숲입니다.",
            role: "terrain",
            tags: ["tall-grass", "swamp", "marsh", "safari", "encounter"],
            defaultLayer: "lower",
          });
        } else {
          // Row 3 cols 0..5: fence/stairs/sign/binoculars
          const isStairs = dx === 1 || dx === 2;
          setTile(state, bx + dx, by + dy, {
            passable: isStairs,
            priority: "lower",
            terrain: SCARLOXY_TERRAIN_TAGS.NORMAL,
            label: isStairs ? "목조 계단" : "사파리 난간/안내판",
            description: isStairs ? "데크로 오르는 나무 계단입니다." : "사파리 습지 난간/안내 소품입니다.",
            role: isStairs ? "terrain" : "prop",
            tags: isStairs ? ["stairs", "marsh"] : ["fence", "sign", "marsh"],
            defaultLayer: isStairs ? "lower" : "upper",
          });
        }
      }
    }
    return;
  }

  // 8. Dungeon & Gym: gym-court-floor (col 0..5, row 4..7) -> directional spinner slide tiles!
  if (packId === "dungeon-gym" && name === "gym-court-floor") {
    const arrowDirs: readonly ("up" | "down" | "left" | "right")[] = ["up", "down", "left", "right"];
    for (let dx = 0; dx < arrowDirs.length; dx += 1) {
      const dir = arrowDirs[dx]!;
      const c = bx + dx;
      const r = by + 3;
      setTile(state, c, r, {
        passable: true,
        priority: "lower",
        terrain: SCARLOXY_TERRAIN_TAGS.NORMAL,
        label: `체육관 화살표 발판 (${dir})`,
        description: `밟으면 ${dir} 방향으로 미끄러지는 체육관 기믹 타일입니다.`,
        role: "terrain",
        tags: ["gym", "slide", `slide-${dir}`],
        defaultLayer: "lower",
      });
      state.slideTiles[String(tileIndexAt(c, r))] = dir;
    }
    return;
  }

  // 9. Dungeon & Gym: cave-hm-rocks-ladder (col 17..19, row 0..1)
  if (packId === "dungeon-gym" && name === "cave-hm-rocks-ladder") {
    // col 17 row 0: cracked rock (Rock Smash), col 18 row 0: boulder (Strength), col 19 row 0: boulder pit
    // col 17 row 1: ladder (passable), col 18 row 1: minecart (solid), col 19 row 1: brazier (solid)
    setTile(state, bx + 0, by + 0, {
      passable: false,
      priority: "lower",
      terrain: SCARLOXY_TERRAIN_TAGS.NORMAL,
      label: "바위깨기 균열 바위",
      description: "바위깨기(Rock Smash)로 부술 수 있는 금 간 바위입니다.",
      role: "prop",
      tags: ["hm-rock-smash", "rock", "cave"],
      defaultLayer: "upper",
    });
    setTile(state, bx + 1, by + 0, {
      passable: false,
      priority: "lower",
      terrain: SCARLOXY_TERRAIN_TAGS.NORMAL,
      label: "괴력 둥근 바위",
      description: "괴력(Strength)으로 밀 수 있는 무거운 바위입니다.",
      role: "prop",
      tags: ["hm-strength", "boulder", "cave"],
      defaultLayer: "upper",
    });
    setTile(state, bx + 2, by + 0, {
      passable: true,
      priority: "lower",
      terrain: SCARLOXY_TERRAIN_TAGS.NORMAL,
      label: "괴력 바위 구멍",
      description: "바위를 밀어 넣는 함정 구멍/스위치 슬롯입니다.",
      role: "terrain",
      tags: ["hm-strength-pit", "pit", "cave"],
      defaultLayer: "lower",
    });
    setTile(state, bx + 0, by + 1, {
      passable: true,
      priority: "lower",
      terrain: SCARLOXY_TERRAIN_TAGS.NORMAL,
      label: "동굴 사다리",
      description: "동굴 층간 이동 사다리입니다.",
      role: "terrain",
      tags: ["ladder", "cave"],
      defaultLayer: "upper",
    });
    return;
  }

  // 10. Wilds: sand-terrain & ice-terrain
  if (packId === "wilds" && (name === "sand-terrain" || name === "ice-terrain")) {
    const isIce = name === "ice-terrain";
    const tag = isIce ? SCARLOXY_TERRAIN_TAGS.SNOW : SCARLOXY_TERRAIN_TAGS.SAND;
    const biomeTags = isIce ? ["snow", "ice", "wilds"] : ["sand", "desert", "wilds"];
    for (let dy = 0; dy < h; dy += 1) {
      for (let dx = 0; dx < w; dx += 1) {
        setTile(state, bx + dx, by + dy, {
          passable: true,
          priority: "lower",
          terrain: tag,
          label: isIce ? "설원 지형" : "사막 지형",
          description: isIce ? "설원 눈밭 지형 타일입니다." : "사막 모래 지형 타일입니다.",
          role: "terrain",
          tags: biomeTags,
          defaultLayer: "lower",
          repeatability: "repeat",
        });
      }
    }
    return;
  }

  // 11. Grassland & Wilds tall grass tufts
  if (name === "grass-tuft" || name === "grass-ice-tuft") {
    const isSnow = name === "grass-ice-tuft";
    setTile(state, bx, by, {
      passable: true,
      priority: "lower",
      terrain: SCARLOXY_TERRAIN_TAGS.TALL_GRASS,
      label: isSnow ? "설원 풀숲" : "초원 키큰 풀숲",
      description: "야생 몬스터가 숨어 있는 조우 풀숲입니다.",
      role: "terrain",
      tags: isSnow ? ["tall-grass", "snow", "ice", "encounter"] : ["tall-grass", "grass", "encounter"],
      defaultLayer: "upper",
    });
  }
}

/**
 * Create a complete, game-ready `TilesetDef` for one of the 10 Scarloxy GBA chipsets.
 * Accepts canonical packId (`"harbor"`, `"dungeon-gym"`, ...) or tilesetId/textureKey aliases.
 */
export function createScarloxyTileset(packId: ScarloxyPackId | string): TilesetDef {
  const entry = resolvePackEntry(packId);
  if (!entry) {
    throw new Error(`Unknown Scarloxy chipset packId "${packId}". Expected one of: ${SCARLOXY_CHIPSET_PACK_IDS.join(", ")}`);
  }

  const asset = SCARLOXY_CHIPSET_ASSETS.find((item) => item.textureKey === entry.textureKey);
  const manifestChipset = SCARLOXY_PACK_MANIFEST.chipsets.find((item) => item.file === entry.file);

  const state: TileBuildState = {
    passability: Array.from({ length: SCARLOXY_SHEET_TILE_COUNT }, () => blockedFlag()),
    priority: Array.from({ length: SCARLOXY_SHEET_TILE_COUNT }, () => "lower"),
    terrain: Array.from({ length: SCARLOXY_SHEET_TILE_COUNT }, () => SCARLOXY_TERRAIN_TAGS.NORMAL),
    tileMeta: Array.from({ length: SCARLOXY_SHEET_TILE_COUNT }, (_, idx) =>
      makeMeta(`빈 칸 ${idx}`, "비어 있는 타일 슬롯입니다.", { passage: "solid", defaultLayer: "lower" }),
    ),
    ledgeDirections: {},
    slideTiles: {},
  };

  for (const block of manifestChipset?.blocks ?? []) {
    const { col: bx, row: by, w, h, kind, name } = block;

    switch (kind) {
      case "terrain":
      case "indoor": {
        for (let dy = 0; dy < h; dy += 1) {
          for (let dx = 0; dx < w; dx += 1) {
            setTile(state, bx + dx, by + dy, {
              passable: true,
              priority: "lower",
              terrain: SCARLOXY_TERRAIN_TAGS.NORMAL,
              label: name,
              description: `${name} 지형 타일`,
              role: "terrain",
              tags: [name, entry.biomeTag, "terrain"],
              defaultLayer: "lower",
              repeatability: "repeat",
            });
          }
        }
        break;
      }
      case "water": {
        for (let dy = 0; dy < h; dy += 1) {
          for (let dx = 0; dx < w; dx += 1) {
            setTile(state, bx + dx, by + dy, {
              passable: false,
              priority: "lower",
              terrain: SCARLOXY_TERRAIN_TAGS.WATER,
              label: `${name} 수면`,
              description: `${name} 물/해안 타일입니다. 서핑으로 이동 가능.`,
              role: "water",
              tags: ["water", "surf", name, entry.biomeTag],
              defaultLayer: "lower",
              repeatability: "repeat",
            });
          }
        }
        break;
      }
      case "tree": {
        for (let dy = 0; dy < h; dy += 1) {
          const isCanopy = dy < h - 1;
          for (let dx = 0; dx < w; dx += 1) {
            setTile(state, bx + dx, by + dy, {
              passable: isCanopy,
              priority: isCanopy ? "upper" : "lower",
              terrain: SCARLOXY_TERRAIN_TAGS.NORMAL,
              label: isCanopy ? `${name} 수관` : `${name} 밑동`,
              description: isCanopy
                ? "나무 윗부분(수관)입니다. 캐릭터 머리 위로 그려집니다."
                : "나무 밑동입니다. 통행을 막습니다.",
              role: "prop",
              tags: isCanopy ? ["tree", "canopy", "overhead", name, entry.biomeTag] : ["tree", "trunk", name, entry.biomeTag],
              defaultLayer: "upper",
              repeatability: "fixed",
            });
          }
        }
        break;
      }
      case "overhead": {
        for (let dy = 0; dy < h; dy += 1) {
          for (let dx = 0; dx < w; dx += 1) {
            setTile(state, bx + dx, by + dy, {
              passable: true,
              priority: "upper",
              terrain: SCARLOXY_TERRAIN_TAGS.NORMAL,
              label: `${name} 오버헤드`,
              description: "캐릭터 머리 위로 그려지는 상부 구조물입니다.",
              role: "prop",
              tags: ["overhead", name, entry.biomeTag],
              defaultLayer: "upper",
              repeatability: "fixed",
            });
          }
        }
        break;
      }
      case "deco": {
        for (let dy = 0; dy < h; dy += 1) {
          for (let dx = 0; dx < w; dx += 1) {
            setTile(state, bx + dx, by + dy, {
              passable: true,
              priority: "lower",
              terrain: SCARLOXY_TERRAIN_TAGS.NORMAL,
              label: `${name} 장식`,
              description: "지면 위 통행 가능한 자연·소품 장식입니다.",
              role: "prop",
              tags: ["deco", name, entry.biomeTag],
              defaultLayer: "upper",
              repeatability: "fixed",
            });
          }
        }
        break;
      }
      case "rock":
      case "furniture": {
        for (let dy = 0; dy < h; dy += 1) {
          for (let dx = 0; dx < w; dx += 1) {
            setTile(state, bx + dx, by + dy, {
              passable: false,
              priority: "lower",
              terrain: SCARLOXY_TERRAIN_TAGS.NORMAL,
              label: name,
              description: kind === "rock" ? "바위 오브젝트입니다. 통행 불가." : "실내 가구/기물입니다. 통행 불가.",
              role: "prop",
              tags: [kind, name, entry.biomeTag],
              defaultLayer: "upper",
              repeatability: "fixed",
            });
          }
        }
        break;
      }
      case "structure": {
        const isArch = ARCHWAY_BLOCKS.has(name);
        const isWalkableBridge = WALKABLE_BRIDGE_BLOCKS.has(name);
        const hasRoofOverhang = !isArch && !isWalkableBridge && h >= 4;
        for (let dy = 0; dy < h; dy += 1) {
          for (let dx = 0; dx < w; dx += 1) {
            if (isWalkableBridge) {
              setTile(state, bx + dx, by + dy, {
                passable: true,
                priority: "lower",
                terrain: SCARLOXY_TERRAIN_TAGS.NORMAL,
                label: `${name} 다리`,
                description: "물을 건너는 통행 가능한 다리입니다.",
                role: "building",
                tags: ["bridge", name, entry.biomeTag],
                defaultLayer: "upper",
                repeatability: "fixed",
              });
              continue;
            }
            if (isArch) {
              const isTopBeam = dy === 0;
              const isCenterOpening = dy > 0 && dx > 0 && dx < w - 1;
              const passable = isTopBeam || isCenterOpening;
              setTile(state, bx + dx, by + dy, {
                passable,
                priority: isTopBeam ? "upper" : "lower",
                terrain: SCARLOXY_TERRAIN_TAGS.NORMAL,
                label: isTopBeam ? `${name} 상부` : isCenterOpening ? `${name} 통로` : `${name} 기둥`,
                description: isTopBeam
                  ? "아치/관문 상부입니다. 캐릭터 머리 위로 그려집니다."
                  : isCenterOpening
                    ? "아치 중앙 통로입니다. 걸어서 통과할 수 있습니다."
                    : "아치 기둥입니다. 통행 불가.",
                role: "building",
                tags: isTopBeam ? ["arch", "overhead", name] : isCenterOpening ? ["arch", "passage", name] : ["arch", "pillar", name],
                defaultLayer: "upper",
                repeatability: "fixed",
              });
              continue;
            }
            const isRoofTopRow = hasRoofOverhang && dy === 0;
            setTile(state, bx + dx, by + dy, {
              passable: isRoofTopRow,
              priority: isRoofTopRow ? "upper" : "lower",
              terrain: SCARLOXY_TERRAIN_TAGS.NORMAL,
              label: isRoofTopRow ? `${name} 지붕 처마` : `${name} 구조물`,
              description: isRoofTopRow
                ? "건물 최상단 지붕입니다. 캐릭터가 뒤로 지나갈 수 있습니다."
                : "건물/랜드마크 본체입니다. 통행 불가.",
              role: isRoofTopRow ? "roof" : "building",
              tags: isRoofTopRow ? ["roof", "overhead", name, entry.biomeTag] : ["building", "structure", name, entry.biomeTag],
              defaultLayer: "upper",
              repeatability: "fixed",
            });
          }
        }
        break;
      }
    }

    applySpecializedBlockRules(entry.packId, block, state);
  }

  return {
    id: entry.tilesetId,
    name: asset?.name ?? entry.name,
    image: { type: "bundled", id: entry.textureKey },
    kind: "custom",
    family: SCARLOXY_TILESET_FAMILY,
    tileSize: SCARLOXY_SHEET_TILE_SIZE,
    tilesPerRow: SCARLOXY_SHEET_COLUMNS,
    count: SCARLOXY_SHEET_TILE_COUNT,
    passability: state.passability,
    priority: state.priority,
    terrain: state.terrain,
    tileMeta: state.tileMeta,
    ...(Object.keys(state.ledgeDirections).length > 0 ? { ledgeDirections: state.ledgeDirections } : {}),
    ...(Object.keys(state.slideTiles).length > 0 ? { slideTiles: state.slideTiles } : {}),
  };
}

/**
 * Create all 10 Scarloxy GBA-Pokemon `TilesetDef` instances, keyed by tileset ID
 * (`scarloxy_grassland`, `scarloxy_harbor`, `scarloxy_city`, ...).
 * Can be spread directly into `project.tilesets`.
 */
export function createAllScarloxyTilesets(): Record<string, TilesetDef> {
  const result: Record<string, TilesetDef> = {};
  for (const packId of SCARLOXY_CHIPSET_PACK_IDS) {
    const tileset = createScarloxyTileset(packId);
    result[tileset.id] = tileset;
  }
  return result;
}

export interface ScarloxyBlockLookup {
  readonly packId: ScarloxyPackId;
  readonly tilesetId: string;
  readonly file: string;
  readonly block: ScarloxyManifestBlock;
}

/**
 * Look up a Scarloxy manifest block by symbolic ID (e.g. `"harbor-lighthouse"`,
 * `"harbor-prof-lab"`, `"city-dept-store"`, `"trad-torii-gate"`, `"gym-leader-dais"`).
 * Pass `preferredPackOrTilesetId` to disambiguate blocks shared across chipsets (e.g. `"water-terrain"`).
 */
export function getScarloxyBlock(
  blockId: string,
  preferredPackOrTilesetId?: string,
): ScarloxyBlockLookup | null {
  const preferredEntry = preferredPackOrTilesetId ? resolvePackEntry(preferredPackOrTilesetId) : undefined;
  if (preferredEntry) {
    const chipset = SCARLOXY_PACK_MANIFEST.chipsets.find((c) => c.file === preferredEntry.file);
    const hit = chipset?.blocks.find((b) => b.name === blockId);
    if (hit) {
      return {
        packId: preferredEntry.packId,
        tilesetId: preferredEntry.tilesetId,
        file: preferredEntry.file,
        block: hit,
      };
    }
  }
  for (const entry of PACK_REGISTRY) {
    const chipset = SCARLOXY_PACK_MANIFEST.chipsets.find((c) => c.file === entry.file);
    const hit = chipset?.blocks.find((b) => b.name === blockId);
    if (hit) {
      return {
        packId: entry.packId,
        tilesetId: entry.tilesetId,
        file: entry.file,
        block: hit,
      };
    }
  }
  return null;
}

/** List all symbolic Scarloxy block IDs, optionally filtered to a single pack/tileset. */
export function listScarloxyBlocks(packId?: ScarloxyPackId | string): readonly ScarloxyBlockLookup[] {
  const entries = packId ? [resolvePackEntry(packId)].filter((e): e is PackRegistryEntry => Boolean(e)) : PACK_REGISTRY;
  const results: ScarloxyBlockLookup[] = [];
  for (const entry of entries) {
    const chipset = SCARLOXY_PACK_MANIFEST.chipsets.find((c) => c.file === entry.file);
    for (const block of chipset?.blocks ?? []) {
      results.push({
        packId: entry.packId,
        tilesetId: entry.tilesetId,
        file: entry.file,
        block,
      });
    }
  }
  return results;
}

/**
 * Resolve a single tile ID inside a named Scarloxy block without magic numbers.
 * Example: `scarloxyBlockTileId("route-ledge-waterfall", 1, 0)` -> south jump ledge mid tile.
 */
export function scarloxyBlockTileId(
  blockId: string,
  localCol = 0,
  localRow = 0,
  packId?: ScarloxyPackId | string,
): number {
  const found = getScarloxyBlock(blockId, packId);
  if (!found) {
    throw new Error(`Unknown Scarloxy block "${blockId}"`);
  }
  const clampedCol = Math.max(0, Math.min(found.block.w - 1, Math.trunc(localCol)));
  const clampedRow = Math.max(0, Math.min(found.block.h - 1, Math.trunc(localRow)));
  return tileIndexAt(found.block.col + clampedCol, found.block.row + clampedRow);
}

export interface StampScarloxyBlockResult {
  readonly blockId: string;
  readonly packId: ScarloxyPackId;
  readonly tilesetId: string;
  readonly x: number;
  readonly y: number;
  readonly width: number;
  readonly height: number;
  readonly layer: "lower" | "upper";
  readonly stampedCount: number;
}

function defaultLayerForBlockKind(kind: ScarloxyManifestBlock["kind"]): "lower" | "upper" {
  switch (kind) {
    case "terrain":
    case "water":
    case "indoor":
      return "lower";
    default:
      return "upper";
  }
}

/**
 * Stamp a Scarloxy landmark/prop/terrain block onto a `GameMap` by symbolic `blockId`
 * (e.g. `"harbor-lighthouse"`, `"harbor-prof-lab"`, `"city-dept-store"`, `"city-radio-tower"`,
 * `"trad-torii-gate"`, `"gym-leader-dais"`, `"volcano-cable-station"`, `"ruin-altar"`).
 *
 * When `layer` is omitted or `"auto"`, terrain/water blocks stamp onto `lowerTiles`
 * and buildings/trees/props/overhead blocks stamp onto `upperTiles` (preserving ground underneath).
 */
export function stampScarloxyBlock(
  map: GameMap,
  blockId: string,
  tx: number,
  ty: number,
  layer: "lower" | "upper" | "auto" = "auto",
): StampScarloxyBlockResult | null {
  const found = getScarloxyBlock(blockId, map.tilesetId);
  if (!found) return null;

  const resolvedLayer: "lower" | "upper" =
    layer === "auto" ? defaultLayerForBlockKind(found.block.kind) : layer;
  const target = resolvedLayer === "lower" ? map.lowerTiles : map.upperTiles;
  const startX = Math.trunc(tx);
  const startY = Math.trunc(ty);

  let stampedCount = 0;
  for (let dy = 0; dy < found.block.h; dy += 1) {
    const my = startY + dy;
    if (my < 0 || my >= map.height) continue;
    for (let dx = 0; dx < found.block.w; dx += 1) {
      const mx = startX + dx;
      if (mx < 0 || mx >= map.width) continue;
      const tileId = tileIndexAt(found.block.col + dx, found.block.row + dy);
      target[my * map.width + mx] = tileId;
      stampedCount += 1;
    }
  }

  return {
    blockId: found.block.name,
    packId: found.packId,
    tilesetId: found.tilesetId,
    x: startX,
    y: startY,
    width: found.block.w,
    height: found.block.h,
    layer: resolvedLayer,
    stampedCount,
  };
}
