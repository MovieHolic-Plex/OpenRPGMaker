// project/wastelandComposer.ts
// 폐허·황무지(wasteland_ruins) 고밀도 포스트아포칼립스 맵 구성기 (Floor-180 Carbon Medium 183 키트 + 4 오토타일 + 이중 레이어 스탬핑)
//
// 종류(마을 종류 표 post-apoc-kit 의 세 종류와 1:1 대응 + 볼트 지하 벙커 실내 구성기):
//   settlement  볼트 방폭문 전초기지·생존자 요새 정착지: 6차선 타르막 십자 대로 · 북쪽 콘크리트 슬래브 성채(볼트 기어 방폭문·수경재배 온실·응급 의무소·레트로 다이너·단파 통신소·태양광 변전소·풍력 타워) ·
//               남서 개방형 볼트 방공호 지휘/크라이오 구획(0 mod 4 강철 내벽) · 남동 고철 크레인 장터 및 47-blob 방사능 폐수 격리 구역 · 개방형 게이트하우스와 끊김 없는 골함석 방벽.
//   ruined-city 스크랩 하이웨이·폐허 시가·고가 교각 도시: 바둑판 타르막 고속도로와 슬래브 보도 · 레트로 다이너 & 고철 살룬 트럭스톱 · 끊어진 고가 교각·대형 광고판 ·
//               개방형 게이트하우스 고철 크레인/압축기 기지 · 볼트 입구·태양광 발전 구획 · 47-blob 방사능 슬러지 분화구 · 차선 정렬 전투 트랙터·스쿨버스·탱크로리.
//   shanty      황무지 함석 요새 판자촌: 황토 먼지 사막 + 47-blob 자갈/철판 데크 · 남쪽 6차선 타르막 국도와 진입로 · 골함석 방벽·개방형 게이트하우스·전봇대 저격 초소로 두른 판자촌 요새
//               (고철 살룬·응급 의무소·단파 통신소·2층 컨테이너 거처·태양광 변전소·무기고·풍력 타워·갠트리 크레인·바비큐 모닥불 장터) · 외곽 대형 광고판과 47-blob 방사능 웅덩이.
//   bunker      지하 볼트 방공호 멀티룸 실내(composeWastelandBunkerInterior): 지하 리놀륨 타일(wl-f18-ter-bunker-tile) + 철판 그레이팅 데크 + 100% 4배수 폭(0 mod 4) 리벳 강철/콘크리트 내벽 +
//               크라이오 냉동수면·메인프레임실, 응급 수술·제염·화학실, 식당·침상·식량고, 핵융합 코어 발전·수경재배·무기고 4개 구획.
//
// 핵심 불변식:
//   1. 모든 구조물 스탬핑은 rows[ry].tiles[rx](1층 lower)와 rows[ry].upperTiles[rx](3층 upper, 평면 데칼은 2층)를 모두 기록하며,
//      엄격한 2D 바운딩 박스 점유(occupied) 검사로 기물 간 겹침을 원천 차단한다.
//   2. 바닥은 4×4 심리스 지형(wl-f18-ter-wasteland-dust, wl-w12-ter-cracked-tarmac, wl-w12-ter-bunker-slab, wl-f18-ter-bunker-tile, wl-f18-ter-rusted-grating)과
//      황무지 먼지땅 위 47-blob 오토타일(wl-at-rad-sludge, wl-at-rubble-gravel, wl-at-rusted-grating)로 마감하며, 챔퍼 흙 구멍 없는 직사각형 paintRect 만 사용한다.
//   3. 골함석 가로·세로 방벽은 모듈 세그먼트 반복으로 모서리와 개방형 게이트하우스 타워에 빈틈없이 직결되며,
//      볼트 강철/콘크리트 내벽(wl-f18-in-vault-steel-wall, wl-f18-in-cracked-bunker-wall, 4×3)은 오직 4배수 폭(0 mod 4) 온전한 단위로만 스탬프해 반쪽 베이 잘림을 0으로 유지한다.
//   4. 기물을 놓을 때마다 출발 칸(spawn)에서 모든 건물 출입구 앞 접근칸과 맵 출구(must)까지 걸어 닿는지 BFS 로 검증하고 막히면 즉시 롤백한다.

import { setLayerTileAt, layerTileAt } from "@/project/mapLayers";
import { addMapLocation, COMPOSED_LAYOUT_TAG } from "@/project/mapNamedLocations";
import type { AutotileGroup, GameMap, StructureKitDef, TilesetDef } from "@/project/types";

export type WastelandKind = "settlement" | "ruined-city" | "shanty";
export const WASTELAND_KINDS: readonly WastelandKind[] = ["settlement", "ruined-city", "shanty"];
export const WASTELAND_MIN_SIZE: Readonly<Record<WastelandKind, { w: number; h: number }>> = {
  settlement: { w: 40, h: 30 },
  "ruined-city": { w: 40, h: 30 },
  shanty: { w: 36, h: 28 },
};
export const WASTELAND_DEFAULT_SIZE: Readonly<Record<WastelandKind, { w: number; h: number }>> = {
  settlement: { w: 50, h: 38 },
  "ruined-city": { w: 52, h: 38 },
  shanty: { w: 48, h: 36 },
};
export const WASTELAND_KIND_KO: Readonly<Record<WastelandKind, string>> = {
  settlement: "포스트아포칼립스 생존자 정착지",
  "ruined-city": "좀비 폐허 도시",
  shanty: "황무지 판잣집 정착촌",
};

export interface WlPlaced { readonly id: string; readonly x: number; readonly y: number }
export interface WlArea {
  readonly name: string;
  readonly x: number;
  readonly y: number;
  readonly w: number;
  readonly h: number;
  readonly tag: string;
  readonly door?: { x: number; y: number };
}
export interface WlComposeResult {
  readonly kind: WastelandKind;
  readonly seed: number;
  readonly placed: readonly WlPlaced[];
  readonly areas: readonly WlArea[];
  readonly spawn: { x: number; y: number };
  readonly skipped: number;
  readonly summary: string;
}

type Pt = { x: number; y: number };
type GroundMat = "dust" | "tarmac" | "slab" | "sludge" | "gravel" | "grating" | "bunker" | "gratingDeck";
type CellRole = "empty" | "building" | "wall" | "prop" | "hazard" | "void";

const TERRAIN_KIT_ID: Readonly<Record<GroundMat, string>> = {
  dust: "wl-f18-ter-wasteland-dust",
  tarmac: "wl-w12-ter-cracked-tarmac",
  slab: "wl-w12-ter-bunker-slab",
  sludge: "wl-f18-ter-rad-sludge",
  gravel: "wl-f18-ter-rubble-gravel",
  grating: "wl-f18-ter-rusted-grating",
  bunker: "wl-f18-ter-bunker-tile",
  gratingDeck: "wl-f18-ter-rusted-grating",
};

const TERRAIN_FALLBACK_KIT_ID: Partial<Record<GroundMat, string>> = {
  dust: "wl-w12-ter-rust-dust",
  sludge: "wl-w12-ter-toxic-sludge",
  gravel: "wl-w12-ter-rust-dust",
  grating: "wl-w12-ter-bunker-slab",
  bunker: "wl-w12-ter-bunker-slab",
  gratingDeck: "wl-w12-ter-bunker-slab",
};

const AUTOTILE_GROUP_BY_MAT: Partial<Record<GroundMat, string>> = {
  sludge: "wl-at-rad-sludge",
  gravel: "wl-at-rubble-gravel",
  grating: "wl-at-rusted-grating",
};

const BUILDING_KO: Readonly<Record<string, string>> = {
  // Floor-180 Carbon buildings
  "wl-f18-bld-vault-blast-entry": "볼트 기어 방폭문 입구",
  "wl-f18-bld-rust-diner": "폐허 레트로 다이너 식당",
  "wl-f18-bld-scrap-clinic": "생존자 응급 의무소",
  "wl-f18-bld-radio-shack": "황무지 단파 통신소",
  "wl-f18-bld-scavenger-saloon": "고철 주점 살룬",
  "wl-f18-bld-hydro-dome": "폐수 정화 수경재배 온실",
  "wl-f18-bld-solar-power-shed": "태양광 축전지 변전소",
  "wl-f18-bld-armory-container": "중무장 컨테이너 무기고",
  // Wave 12 & OGV2 buildings
  "wl-w12-vault-blast-gate": "볼트 방폭 게이트",
  "wl-w12-container-shanty-2f": "2층 컨테이너 거처",
  "wl-w12-scrap-saloon-bar": "스크랩 살룬 바",
  "wl-w12-water-purifier-tower": "정수 급수탑",
  "wl-w12-wind-solar-station": "풍력·태양광 발전소",
  "wl-w12-scrap-gatehouse": "고철 검문 게이트하우스",
  "wl-ogv2-bld-vault-blastdoor": "보조 볼트 벙커문",
  "wl-ogv2-bld-hydro-dome": "수경재배 바이오 돔",
  "wl-ogv2-bld-rust-gas-diner": "폐허 주유소 다이너",
  "wl-ogv2-bld-scrap-clinic": "생존자 의무실",
  "wl-ogv2-bld-watchtower-sniper": "중장갑 저격 감시탑",
  "wl-ogv2-bld-water-purifier": "정수 펌프장",
  "wl-shack-2f": "2층 함석 판잣집",
  "wl-container-home": "컨테이너 하우스",
  "wl-shack-a": "고철 판잣집",
  "wl-shack-b": "생존자 판잣집",
  "wl-shack-c": "함석 오두막",
  "wl-hut-stove": "난로 판잣집",
  "wl-hut-sheet": "천막 판잣집",
  "wl-lean-to": "기댄 차양막",
  "wl-tent-tarp": "방수포 천막",
  "wl-husk-h": "붕괴된 상가 빌딩",
  "wl-husk-g": "철골 폐허 타워",
  "wl-husk-tall": "고층 폐허 골조",
  "wl-husk-a": "무너진 콘크리트 건물",
  "wl-husk-b": "폐허 연립 외벽",
  "wl-husk-e": "반파된 창고 건물",
};

const TREE_CANOPY_KITS = new Set<string>([
  "wl-f18-prop-dead-joshua-tree",
  "wl-w12-dead-joshua-cactus",
  "wl-dead-tree",
  "wl-dead-tree-b",
]);

/** 연속 배치가 허용되는 방벽·바리케이드 모듈 (소품/상자 반복 격자 원천 금지). */
const REPEAT_ADJACENT_OK = new Set<string>([
  "wl-w12-corrugated-wall-h",
  "wl-w12-corrugated-wall-v",
  "wl-f18-in-vault-steel-wall",
  "wl-f18-in-cracked-bunker-wall",
  "wl-w12-in-bunker-wall",
  "wl-w12-in-shanty-wall",
  "wl-ogv2-tire-spike-wall",
  "wl-f18-str-jersey-barrier-h",
  "wl-f18-str-jersey-barrier-v",
  "wl-f18-str-sandbag-mg-nest",
  "wl-w12-sandbag-mg-nest",
  "wl-barricade-h",
  "wl-jersey-barrier",
]);

/** 맵 하나당 최대 스탬프 상한(랜드마크·실내 소품·상자 도장 반복 원천 방지). */
const KIT_CAPS: Readonly<Record<string, number>> = {
  // Floor-180 buildings
  "wl-f18-bld-vault-blast-entry": 1,
  "wl-f18-bld-rust-diner": 2,
  "wl-f18-bld-scrap-clinic": 2,
  "wl-f18-bld-radio-shack": 2,
  "wl-f18-bld-scavenger-saloon": 2,
  "wl-f18-bld-hydro-dome": 2,
  "wl-f18-bld-solar-power-shed": 2,
  "wl-f18-bld-armory-container": 2,
  // Floor-180 structures, vehicles & props
  "wl-f18-str-overpass-ruin": 1,
  "wl-f18-str-ruined-billboard": 2,
  "wl-f18-str-rad-checkpoint-gate": 1,
  "wl-f18-str-sandbag-mg-nest": 2,
  "wl-f18-str-jersey-barrier-h": 4,
  "wl-f18-str-jersey-barrier-v": 4,
  "wl-f18-str-wind-turbine-scrap": 2,
  "wl-f18-veh-war-rig-tractor": 2,
  "wl-f18-veh-schoolbus-shelter": 2,
  "wl-f18-veh-scrap-chopper": 2,
  "wl-f18-veh-water-tanker-trailer": 2,
  "wl-f18-veh-burned-sedan-hulk": 3,
  "wl-f18-prop-radstag-spit-fire": 2,
  "wl-f18-prop-salvage-gantry-crane": 2,
  "wl-f18-prop-emp-coil-pylon": 3,
  "wl-f18-prop-scrap-baler-press": 2,
  "wl-f18-prop-toxic-drum-spill": 3,
  "wl-f18-prop-cart-barricade": 3,
  "wl-f18-prop-hydro-planter-trough": 3,
  "wl-f18-prop-solar-water-still": 3,
  "wl-f18-prop-crow-nest-lookout": 3,
  "wl-f18-prop-raider-skull-totem": 3,
  "wl-f18-prop-geiger-siren-post": 3,
  "wl-f18-prop-jerrycan-fuel-pallet": 3,
  "wl-f18-prop-dead-joshua-tree": 4,
  // Floor-180 interiors
  "wl-f18-in-cryo-stasis-pod": 4,
  "wl-f18-in-decon-rad-shower": 2,
  "wl-f18-in-chem-lab-bench": 2,
  "wl-f18-in-armory-cage-locker": 2,
  "wl-f18-in-medkit-wall-cabinet": 3,
  "wl-f18-in-crt-mainframe-bank": 2,
  "wl-f18-in-mess-galley-table": 2,
  "wl-f18-in-rust-bunk-bed": 3,
  "wl-f18-in-hydro-grow-shelf": 2,
  "wl-f18-in-fusion-core-generator": 2,
  "wl-f18-in-ham-radio-desk": 2,
  "wl-f18-in-field-surgery-table": 2,
  "wl-f18-in-water-purifier-vat": 2,
  "wl-f18-in-ration-tin-rack": 2,
  "wl-f18-in-wall-vault-sign": 4,
  "wl-f18-in-wall-exhaust-fan": 4,
  // Wave 12 & OGV2
  "wl-w12-vault-blast-gate": 1,
  "wl-ogv2-bld-vault-blastdoor": 1,
  "wl-ogv2-bld-rust-gas-diner": 2,
  "wl-ogv2-bld-hydro-dome": 2,
  "wl-ogv2-bld-scrap-clinic": 2,
  "wl-w12-scrap-saloon-bar": 2,
  "wl-w12-container-shanty-2f": 2,
  "wl-w12-water-purifier-tower": 2,
  "wl-ogv2-bld-water-purifier": 2,
  "wl-w12-wind-solar-station": 2,
  "wl-w12-scrap-gatehouse": 2,
  "wl-ogv2-bld-watchtower-sniper": 2,
  "wl-w12-sniper-watchtower": 4,
  "wl-w12-siren-radio-mast": 2,
  "wl-ogv2-radio-beacon-mast": 2,
  "wl-w12-armored-rig-truck": 2,
  "wl-w12-rusted-bus-shelter": 2,
  "wl-ogv2-rusted-bus-shelter": 1,
  "wl-ogv2-mutant-specimen-vat": 1,
  "wl-ogv2-caravan-water-trough": 1,
  "wl-ogv2-hydro-planter-trough": 1,
  "wl-ogv2-drum-stove-camp": 1,
  "wl-w12-in-ammo-crate-stack": 1,
  "wl-drums": 3,
  "wl-tyres": 3,
  "wl-crates": 2,
  "wl-w12-wrecked-sedan": 3,
  "wl-ogv2-armored-buggy": 2,
  "wl-car-rust-h": 2,
  "wl-car-rust-v": 2,
  "wl-van-rust": 2,
  "wl-husk-h": 1,
  "wl-husk-g": 1,
  "wl-husk-tall": 2,
  "wl-husk-a": 2,
  "wl-husk-b": 2,
  "wl-husk-e": 2,
};

function rngOf(seed: number): () => number {
  let a = (seed * 2654435761 + 0x9e3779b9) >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function hash2(x: number, y: number, s: number): number {
  let h = (Math.imul(x | 0, 0x9e3779b1) ^ Math.imul(y | 0, 0x85ebca77) ^ Math.imul(s | 0, 0xc2b2ae3d)) >>> 0;
  h ^= h >>> 16;
  h = Math.imul(h, 0x85ebca6b);
  h ^= h >>> 13;
  h = Math.imul(h, 0xc2b2ae35);
  h ^= h >>> 16;
  return (h >>> 0) / 4294967296;
}

function rotatePool<T>(xs: readonly T[], shift: number): T[] {
  if (!xs.length) return [];
  const k = ((shift % xs.length) + xs.length) % xs.length;
  return [...xs.slice(k), ...xs.slice(0, k)];
}

function phase4x4(x: number, y: number): number {
  return (((y % 4) + 4) % 4) * 4 + (((x % 4) + 4) % 4);
}

interface StampOptions {
  readonly role?: CellRole;
  readonly padX?: number;
  readonly padY?: number;
  readonly allowEdge?: boolean;
  readonly minSameGap?: number;
}

interface CellSnapshot {
  readonly idx: number;
  readonly l1: number;
  readonly l2: number;
  readonly l3: number;
  readonly occ: boolean;
  readonly fix: boolean;
  readonly role: CellRole;
}

class Board {
  readonly w: number;
  readonly h: number;
  private readonly kits = new Map<string, StructureKitDef>();
  private readonly terrain4x4 = new Map<GroundMat, readonly number[]>();
  private readonly autotiles = new Map<string, AutotileGroup>();
  readonly groundMat: GroundMat[];
  /** 엄격한 2D 바운딩 박스 점유 배열 — 어떤 두 구조물의 사각형 영역도 서로 겹칠 수 없다. */
  readonly occupied: boolean[];
  /** 구조물이 1층(lowerTiles)에 직접 찍은 불투명 셀 — 지형 칠하기가 절대 덮어쓰지 않는다. */
  readonly fixedLower: boolean[];
  /** 보행 통로·도로 중앙선·문 앞 접근칸 예약. */
  readonly keep: boolean[];
  readonly cellRole: CellRole[];
  readonly placed: WlPlaced[] = [];
  readonly counts = new Map<string, number>();
  skipped = 0;
  readonly rng: () => number;

  constructor(readonly map: GameMap, readonly ts: TilesetDef, readonly seed: number) {
    this.w = map.width;
    this.h = map.height;
    for (const k of ts.structureKits ?? []) {
      this.kits.set(k.id, k);
    }
    for (const ag of ts.autotileGroups ?? []) {
      this.autotiles.set(ag.id, ag);
    }
    const allMats: readonly GroundMat[] = [
      "dust",
      "tarmac",
      "slab",
      "sludge",
      "gravel",
      "grating",
      "bunker",
      "gratingDeck",
    ];
    for (const mat of allMats) {
      const candidates = [TERRAIN_KIT_ID[mat], TERRAIN_FALLBACK_KIT_ID[mat]].filter(
        (v): v is string => Boolean(v),
      );
      for (const kid of candidates) {
        const grp = (ts.tileGroups ?? []).find((g) => g.id === `wl:${kid}` || g.id.endsWith(kid));
        if (grp && grp.tileIds.length >= 16) {
          this.terrain4x4.set(mat, grp.tileIds.slice(0, 16));
          break;
        }
        const k = this.kits.get(kid);
        if (k && k.width === 4 && k.height === 4) {
          const ids: number[] = [];
          for (let ry = 0; ry < 4; ry++) {
            for (let rx = 0; rx < 4; rx++) ids.push(k.rows[ry]?.tiles[rx] ?? 0);
          }
          this.terrain4x4.set(mat, ids);
          break;
        }
      }
    }
    const n = this.w * this.h;
    this.groundMat = new Array<GroundMat>(n).fill("dust");
    this.occupied = new Array<boolean>(n).fill(false);
    this.fixedLower = new Array<boolean>(n).fill(false);
    this.keep = new Array<boolean>(n).fill(false);
    this.cellRole = new Array<CellRole>(n).fill("empty");
    this.rng = rngOf(seed);
  }

  canonId(id: string): string {
    return id.startsWith("wl-") ? id : `wl-${id}`;
  }

  kit(id: string): StructureKitDef | undefined {
    return this.kits.get(this.canonId(id));
  }

  kitSize(id: string): { w: number; h: number } | undefined {
    const k = this.kit(id);
    return k ? { w: k.width, h: k.height } : undefined;
  }

  idx(x: number, y: number): number {
    return y * this.w + x;
  }

  inb(x: number, y: number): boolean {
    return x >= 0 && y >= 0 && x < this.w && y < this.h;
  }

  int(lo: number, hi: number): number {
    if (hi <= lo) return lo;
    return lo + Math.floor(this.rng() * (hi - lo + 1));
  }

  /** 4×4 심리스 지형 위상 타일: (y % 4) * 4 + (x % 4). */
  terrainTileAt(mat: GroundMat, x: number, y: number): number {
    const grid = this.terrain4x4.get(mat);
    if (grid && grid.length === 16) {
      return grid[phase4x4(x, y)]!;
    }
    const fallbackKit = this.kit(mat === "slab" || mat === "bunker" ? "slab-a" : "dirt-b");
    if (fallbackKit) {
      return fallbackKit.rows[y % fallbackKit.height]?.tiles[x % fallbackKit.width] ?? 2;
    }
    return 2;
  }

  paintCell(x: number, y: number, mat: GroundMat): void {
    if (!this.inb(x, y)) return;
    const i = this.idx(x, y);
    this.groundMat[i] = mat;
    if (!this.fixedLower[i]) {
      setLayerTileAt(this.map, 1, i, this.terrainTileAt(mat, x, y));
    }
  }

  paintRect(x0: number, y0: number, w: number, h: number, mat: GroundMat): void {
    for (let y = y0; y < y0 + h; y++) {
      for (let x = x0; x < x0 + w; x++) {
        this.paintCell(x, y, mat);
      }
    }
  }

  fillAllGround(mat: GroundMat): void {
    this.paintRect(0, 0, this.w, this.h, mat);
  }

  /** 실내 외곽 아스팔트·강철 실 마감(투명 tile 0 및 밸브 반복 금지 — 100% 불투명 타일). */
  carveVoidRect(x0: number, y0: number, w: number, h: number, solidSill = false): void {
    const steelWall = this.kits.get("wl-f18-in-vault-steel-wall");
    for (let y = y0; y < y0 + h; y++) {
      for (let x = x0; x < x0 + w; x++) {
        if (!this.inb(x, y)) continue;
        const i = this.idx(x, y);
        // rx=0,1 (4227, 4228)은 밸브 없는 순수 강철·네이비 방폭 데크(solid, 불투명)
        const sillTile = steelWall?.rows[0]?.tiles[((x % 2) + 2) % 2];
        const tid =
          solidSill && sillTile !== undefined && sillTile >= 0
            ? sillTile
            : this.terrainTileAt("tarmac", x, y);
        setLayerTileAt(this.map, 1, i, tid);
        setLayerTileAt(this.map, 2, i, -1);
        setLayerTileAt(this.map, 3, i, -1);
        this.occupied[i] = true;
        this.fixedLower[i] = true;
        this.cellRole[i] = "void";
      }
    }
  }

  /** 실내 통로 바닥 복원 (컷어웨이 격벽 사이 문간 개방). */
  openFloorRect(x0: number, y0: number, w: number, h: number, mat: GroundMat): void {
    for (let y = y0; y < y0 + h; y++) {
      for (let x = x0; x < x0 + w; x++) {
        if (!this.inb(x, y)) continue;
        const i = this.idx(x, y);
        setLayerTileAt(this.map, 2, i, -1);
        setLayerTileAt(this.map, 3, i, -1);
        this.occupied[i] = false;
        this.fixedLower[i] = false;
        this.cellRole[i] = "empty";
        this.paintCell(x, y, mat);
      }
    }
  }

  /**
   * 황무지 먼지땅(dust) 위에서만 유기적 47-blob 패치(sludge, gravel, grating)를 칠한다.
   * 인접 8방향이 모두 dust 또는 동일 오토타일일 때만 칠해 슬래브·타르막과의 경계 이질감을 원천 차단한다.
   */
  paintDustAutotilePatch(
    x0: number,
    y0: number,
    w: number,
    h: number,
    mat: "sludge" | "gravel" | "grating",
    cutCorners = true,
  ): void {
    for (let dy = 0; dy < h; dy++) {
      for (let dx = 0; dx < w; dx++) {
        const xx = x0 + dx;
        const yy = y0 + dy;
        if (!this.inb(xx, yy)) continue;
        if (cutCorners && w >= 4 && h >= 4) {
          const edgeDist = Math.min(dx, w - 1 - dx) + Math.min(dy, h - 1 - dy);
          if (edgeDist === 0) continue;
        }
        const idx = this.idx(xx, yy);
        if (this.fixedLower[idx]) continue;
        if (mat === "sludge" && (this.keep[idx] || this.occupied[idx])) continue;
        let surroundedByDust = true;
        for (let ny = yy - 1; ny <= yy + 1 && surroundedByDust; ny++) {
          for (let nx = xx - 1; nx <= xx + 1; nx++) {
            if (!this.inb(nx, ny)) continue;
            const nMat = this.groundMat[this.idx(nx, ny)];
            if (nMat !== "dust" && nMat !== mat) {
              surroundedByDust = false;
              break;
            }
          }
        }
        if (surroundedByDust) {
          this.groundMat[idx] = mat;
        }
      }
    }
    this.resolveAutotilesInRect(x0 - 1, y0 - 1, w + 2, h + 2);
  }

  /** 8-bit 47-blob 오토타일 마스크(N=1, NE=2, E=4, SE=8, S=16, SW=32, W=64, NW=128)를 계산해 1층에 반영한다. */
  resolveAutotilesInRect(x0 = 0, y0 = 0, w = this.w, h = this.h): void {
    const xEnd = Math.min(this.w, x0 + w);
    const yEnd = Math.min(this.h, y0 + h);
    for (let y = Math.max(0, y0); y < yEnd; y++) {
      for (let x = Math.max(0, x0); x < xEnd; x++) {
        const i = this.idx(x, y);
        if (this.fixedLower[i]) continue;
        const mat = this.groundMat[i]!;
        const agId = AUTOTILE_GROUP_BY_MAT[mat];
        if (!agId) continue;
        const ag = this.autotiles.get(agId);
        if (!ag) {
          setLayerTileAt(this.map, 1, i, this.terrainTileAt(mat, x, y));
          continue;
        }
        const same = (nx: number, ny: number): boolean => {
          const cx = nx < 0 ? 0 : nx >= this.w ? this.w - 1 : nx;
          const cy = ny < 0 ? 0 : ny >= this.h ? this.h - 1 : ny;
          return this.groundMat[this.idx(cx, cy)] === mat;
        };
        const n = same(x, y - 1);
        const e = same(x + 1, y);
        const s = same(x, y + 1);
        const wDir = same(x - 1, y);
        let mask = (n ? 1 : 0) | (e ? 4 : 0) | (s ? 16 : 0) | (wDir ? 64 : 0);
        if (n && e && same(x + 1, y - 1)) mask |= 2;
        if (s && e && same(x + 1, y + 1)) mask |= 8;
        if (s && wDir && same(x - 1, y + 1)) mask |= 32;
        if (n && wDir && same(x - 1, y - 1)) mask |= 128;

        const bodies16 = ag.interiorVariants?.[0];
        const tileId =
          mask === 255 && bodies16 && bodies16.length === 16
            ? bodies16[phase4x4(x, y)]!
            : (ag.variantMap[String(mask)] ?? this.terrainTileAt(mat, x, y));
        setLayerTileAt(this.map, 1, i, tileId);
      }
    }
  }

  markKeep(x0: number, y0: number, w = 1, h = 1): void {
    for (let dy = 0; dy < h; dy++) {
      for (let dx = 0; dx < w; dx++) {
        if (this.inb(x0 + dx, y0 + dy)) {
          this.keep[this.idx(x0 + dx, y0 + dy)] = true;
        }
      }
    }
  }

  private isFlat(t: number): boolean {
    const m = this.ts.tileMeta?.[t];
    return this.ts.priority[t] === "lower" && !!m?.locked && m.defaultLayer === "upper";
  }

  passableTile(t: number): boolean {
    return t < 0 || this.ts.passability[t]?.up !== false;
  }

  walkable(x: number, y: number): boolean {
    if (!this.inb(x, y)) return false;
    const i = this.idx(x, y);
    const lo = this.map.lowerTiles[i] ?? -1;
    if (lo < 0 || !this.passableTile(lo)) return false;
    return this.passableTile(layerTileAt(this.map, 2, i)) && this.passableTile(layerTileAt(this.map, 3, i));
  }

  reach(start: Pt): Uint8Array {
    const seen = new Uint8Array(this.w * this.h);
    if (!this.walkable(start.x, start.y)) return seen;
    const sIdx = this.idx(start.x, start.y);
    const stack = [sIdx];
    seen[sIdx] = 1;
    while (stack.length) {
      const i = stack.pop()!;
      const x = i % this.w;
      const y = (i - x) / this.w;
      for (const [nx, ny] of [[x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]] as const) {
        if (!this.inb(nx, ny)) continue;
        const j = this.idx(nx, ny);
        if (!seen[j] && this.walkable(nx, ny)) {
          seen[j] = 1;
          stack.push(j);
        }
      }
    }
    return seen;
  }

  reachesAll(start: Pt, must: readonly Pt[]): boolean {
    const seen = this.reach(start);
    return must.every((p) => this.inb(p.x, p.y) && seen[this.idx(p.x, p.y)] === 1);
  }

  private snapshotCell(x: number, y: number): CellSnapshot {
    const i = this.idx(x, y);
    return {
      idx: i,
      l1: layerTileAt(this.map, 1, i),
      l2: layerTileAt(this.map, 2, i),
      l3: layerTileAt(this.map, 3, i),
      occ: this.occupied[i]!,
      fix: this.fixedLower[i]!,
      role: this.cellRole[i]!,
    };
  }

  private writeKitCell(x: number, y: number, lo: number, up: number, role: CellRole): void {
    const i = this.idx(x, y);
    if (lo >= 0) {
      setLayerTileAt(this.map, 1, i, lo);
      this.fixedLower[i] = true;
    }
    if (up >= 0) {
      if (this.isFlat(up)) setLayerTileAt(this.map, 2, i, up);
      else setLayerTileAt(this.map, 3, i, up);
    }
    this.occupied[i] = true;
    this.cellRole[i] = role;
  }

  private rollback(snaps: readonly CellSnapshot[]): void {
    for (let j = snaps.length - 1; j >= 0; j--) {
      const s = snaps[j]!;
      setLayerTileAt(this.map, 1, s.idx, s.l1);
      setLayerTileAt(this.map, 2, s.idx, s.l2);
      setLayerTileAt(this.map, 3, s.idx, s.l3);
      this.occupied[s.idx] = s.occ;
      this.fixedLower[s.idx] = s.fix;
      this.cellRole[s.idx] = s.role;
    }
  }

  canStamp(id: string, x: number, y: number, opts: StampOptions = {}): boolean {
    const cid = this.canonId(id);
    const k = this.kits.get(cid);
    if (!k) return false;
    const cap = KIT_CAPS[cid];
    if (cap !== undefined && (this.counts.get(cid) ?? 0) >= cap) return false;

    const marginEdge = opts.allowEdge ? 0 : 1;
    if (x < marginEdge || y < marginEdge || x + k.width > this.w - marginEdge || y + k.height > this.h - marginEdge) {
      return false;
    }

    if (!REPEAT_ADJACENT_OK.has(cid)) {
      const defaultGap = k.width * k.height >= 20 ? 9 : k.width * k.height >= 9 ? 5 : 3;
      const minGap = opts.minSameGap ?? defaultGap;
      for (const p of this.placed) {
        if (p.id !== cid) continue;
        if (
          x < p.x + k.width + minGap &&
          p.x < x + k.width + minGap &&
          y < p.y + k.height + minGap &&
          p.y < y + k.height + minGap
        ) {
          return false;
        }
      }
    }

    const isTree = TREE_CANOPY_KITS.has(cid);
    const padX = Math.max(opts.padX ?? 0, isTree ? 1 : 0);
    const padY = Math.max(opts.padY ?? 0, isTree ? 1 : 0);
    for (let yy = y - padY; yy < y + k.height + padY; yy++) {
      for (let xx = x - padX; xx < x + k.width + padX; xx++) {
        if (!this.inb(xx, yy)) continue;
        const i = this.idx(xx, yy);
        const inside = xx >= x && xx < x + k.width && yy >= y && yy < y + k.height;
        if (inside) {
          if (this.occupied[i] || this.keep[i] || this.fixedLower[i]) return false;
          if (this.groundMat[i] === "sludge") return false;
          if (layerTileAt(this.map, 3, i) >= 0) return false;
        } else {
          if (isTree && (this.occupied[i] || layerTileAt(this.map, 3, i) >= 0)) return false;
          if (this.occupied[i] && this.cellRole[i] !== "wall" && this.cellRole[i] !== "void") return false;
        }
      }
    }
    return true;
  }

  private applyKit(k: StructureKitDef, x: number, y: number, role: CellRole): CellSnapshot[] {
    const snaps: CellSnapshot[] = [];
    for (let ry = 0; ry < k.height; ry++) {
      const row = k.rows[ry];
      for (let rx = 0; rx < k.width; rx++) {
        const X = x + rx;
        const Y = y + ry;
        snaps.push(this.snapshotCell(X, Y));
        const lo = row?.tiles[rx] ?? -1;
        const up = row?.upperTiles?.[rx] ?? -1;
        this.writeKitCell(X, Y, lo, up, role);
      }
    }
    return snaps;
  }

  stampSafe(id: string, x: number, y: number, spawn: Pt, must: readonly Pt[], opts: StampOptions = {}): boolean {
    const cid = this.canonId(id);
    const k = this.kits.get(cid);
    if (!k) {
      this.skipped++;
      return false;
    }
    if (!this.canStamp(cid, x, y, opts)) return false;

    const snaps = this.applyKit(k, x, y, opts.role ?? "prop");
    if (!this.reachesAll(spawn, must)) {
      this.rollback(snaps);
      return false;
    }
    this.placed.push({ id: cid, x, y });
    this.counts.set(cid, (this.counts.get(cid) ?? 0) + 1);
    return true;
  }

  /**
   * 볼트 강철/콘크리트 내벽(4×3) 전용 무절단 스탬퍼:
   * 오직 온전한 4×3 키트 정수 배수(bayCount >= 1, 총 폭 = 4 * bayCount = 0 mod 4)만 연속 스탬프하며,
   * 단 1열도 잘라내지 않는다(반쪽 베이 슬라이싱 원천 0!).
   */
  stampIntact4x3WallRun(
    wallId: "wl-f18-in-vault-steel-wall" | "wl-f18-in-cracked-bunker-wall" | "wl-w12-in-bunker-wall",
    x0: number,
    y0: number,
    bayCount: number,
    spawn: Pt,
    must: readonly Pt[],
  ): number {
    const k = this.kits.get(wallId);
    if (!k || k.width !== 4 || k.height !== 3 || bayCount <= 0) return 0;
    let stamped = 0;
    for (let b = 0; b < bayCount; b++) {
      const wx = x0 + b * 4;
      if (this.stampSafe(wallId, wx, y0, spawn, must, { role: "wall", allowEdge: true })) {
        stamped++;
      }
    }
    return stamped;
  }

  /**
   * 4×3 내벽 정면(cellRole === "wall") 위에 벽걸이 소품(표지판·구급함·환기팬)을 부착한다.
   * 모든 대상 셀이 실제 벽면이고 2·3층이 비어 있을 때만 기록해 허공 부유나 겹침이 절대 발생하지 않는다.
   */
  mountOnWall(id: string, x: number, y: number): boolean {
    const cid = this.canonId(id);
    const k = this.kits.get(cid);
    if (!k) return false;
    const cap = KIT_CAPS[cid];
    if (cap !== undefined && (this.counts.get(cid) ?? 0) >= cap) return false;
    for (let ry = 0; ry < k.height; ry++) {
      const row = k.rows[ry];
      for (let rx = 0; rx < k.width; rx++) {
        if ((row?.tiles[rx] ?? -1) >= 0) return false;
        const X = x + rx;
        const Y = y + ry;
        if (!this.inb(X, Y)) return false;
        const i = this.idx(X, Y);
        if (this.cellRole[i] !== "wall") return false;
        if (layerTileAt(this.map, 2, i) >= 0 || layerTileAt(this.map, 3, i) >= 0) return false;
      }
    }
    for (let ry = 0; ry < k.height; ry++) {
      const row = k.rows[ry];
      for (let rx = 0; rx < k.width; rx++) {
        const up = row?.upperTiles?.[rx] ?? -1;
        if (up >= 0) {
          setLayerTileAt(this.map, 3, this.idx(x + rx, y + ry), up);
        }
      }
    }
    this.placed.push({ id: cid, x, y });
    this.counts.set(cid, (this.counts.get(cid) ?? 0) + 1);
    return true;
  }

  /**
   * 개방형 고철 게이트하우스(wl-w12-scrap-gatehouse, 6×4):
   * 가운데 2칸(dx=2..3) 실제 차도/보행 통로는 100% 열린 채로 비워 두고,
   * 양옆 무장 초소 기둥(dx=0..1 및 dx=4..5)만 도로 양쪽에 정확히 걸터앉혀 스탬프한다!
   */
  stampOpenScrapGatehouse(
    gateRoadX: number,
    footY: number,
    spawn: Pt,
    must: readonly Pt[],
    areas: WlArea[],
    label = "검문 게이트하우스",
  ): boolean {
    const cid = "wl-w12-scrap-gatehouse";
    const k = this.kits.get(cid);
    if (!k || k.width !== 6 || k.height !== 4) return false;
    const x = gateRoadX - 2;
    const y = footY - 3;
    if (x < 1 || y < 1 || x + 6 > this.w - 1 || y + 4 > this.h - 1) return false;

    const towerCols = [0, 1, 4, 5] as const;
    for (let ry = 0; ry < 4; ry++) {
      for (const rx of towerCols) {
        const X = x + rx;
        const Y = y + ry;
        const i = this.idx(X, Y);
        if (this.occupied[i] || this.keep[i] || this.fixedLower[i] || this.groundMat[i] === "sludge") {
          return false;
        }
        if (layerTileAt(this.map, 3, i) >= 0) return false;
      }
    }

    const snaps: CellSnapshot[] = [];
    for (let ry = 0; ry < 4; ry++) {
      const row = k.rows[ry];
      for (const rx of towerCols) {
        const X = x + rx;
        const Y = y + ry;
        snaps.push(this.snapshotCell(X, Y));
        const lo = row?.tiles[rx] ?? -1;
        const up = row?.upperTiles?.[rx] ?? -1;
        this.writeKitCell(X, Y, lo, up, "wall");
      }
    }

    if (!this.reachesAll(spawn, must)) {
      this.rollback(snaps);
      return false;
    }

    this.markKeep(gateRoadX, y, 2, 4);
    this.placed.push({ id: cid, x, y });
    this.counts.set(cid, (this.counts.get(cid) ?? 0) + 1);
    areas.push({ name: label, x, y, w: 6, h: 4, tag: cid, door: { x: gateRoadX, y: footY } });
    return true;
  }

  stampFirst(
    ids: readonly string[],
    spots: readonly Pt[],
    spawn: Pt,
    must: readonly Pt[],
    opts: StampOptions = {},
  ): WlPlaced | undefined {
    for (const id of ids) {
      for (const pt of spots) {
        if (this.stampSafe(id, pt.x, pt.y, spawn, must, opts)) {
          return this.placed[this.placed.length - 1];
        }
      }
    }
    return undefined;
  }

  entranceOf(id: string): { dx: number; dy: number; w: number } | undefined {
    const k = this.kit(id);
    if (!k) return undefined;
    const ent = (k.parts ?? []).find((p) => p.kind === "entrance");
    if (ent) return { dx: ent.dx, dy: ent.dy, w: ent.w ?? 1 };
    if (BUILDING_KO[k.id]) {
      return { dx: Math.floor(k.width / 2), dy: k.height - 1, w: 1 };
    }
    return undefined;
  }

  placeBuildingAtFoot(
    id: string,
    x: number,
    footY: number,
    spawn: Pt,
    must: Pt[],
    areas: WlArea[],
    apronMat?: GroundMat,
    customLabel?: string,
  ): WlArea | undefined {
    const cid = this.canonId(id);
    const k = this.kit(cid);
    if (!k) return undefined;
    const y = footY - k.height + 1;
    if (y < 1 || footY + 1 >= this.h - 1) return undefined;

    const ent = this.entranceOf(cid);
    if (ent) {
      for (let dw = 0; dw < ent.w; dw++) {
        const ax = x + ent.dx + dw;
        const ay = y + ent.dy + 1;
        if (!this.inb(ax, ay) || this.occupied[this.idx(ax, ay)] || this.groundMat[this.idx(ax, ay)] === "sludge") {
          return undefined;
        }
      }
    }

    if (!this.stampSafe(cid, x, y, spawn, must, { role: "building" })) return undefined;

    let doorPt: Pt | undefined;
    if (ent) {
      doorPt = { x: x + ent.dx, y: y + ent.dy };
      for (let dw = 0; dw < ent.w; dw++) {
        const ax = x + ent.dx + dw;
        const ay = y + ent.dy + 1;
        if (!this.inb(ax, ay)) continue;
        // 타르막·오토타일 칸은 덮어쓰지 않고 순수 dust 일 때만 앞마당(slab)을 깐다.
        if (apronMat && apronMat !== "dust" && this.groundMat[this.idx(ax, ay)] === "dust") {
          this.paintCell(ax, ay, apronMat);
        }
        this.markKeep(ax, ay, 1, 1);
      }
      const front = { x: doorPt.x, y: doorPt.y + 1 };
      if (this.walkable(front.x, front.y) && this.reachesAll(spawn, [...must, front])) {
        must.push(front);
      }
    }

    const area: WlArea = {
      name: customLabel ?? BUILDING_KO[cid] ?? k.name ?? cid,
      x,
      y,
      w: k.width,
      h: k.height,
      tag: cid,
      ...(doorPt ? { door: doorPt } : {}),
    };
    areas.push(area);
    return area;
  }

  packBuildingRow(
    candidates: readonly string[],
    x0: number,
    x1: number,
    footY: number,
    spawn: Pt,
    must: Pt[],
    areas: WlArea[],
    gapRange: readonly [number, number] = [1, 2],
    apronMat?: GroundMat,
  ): WlArea[] {
    const out: WlArea[] = [];
    let curX = x0;
    const pool = [...candidates];
    let cursor = 0;
    while (curX + 3 <= x1 && cursor < pool.length * 2) {
      let placedOne: WlArea | undefined;
      for (let i = 0; i < pool.length; i++) {
        const id = pool[(cursor + i) % pool.length]!;
        const sz = this.kitSize(id);
        if (!sz || curX + sz.w - 1 > x1) continue;
        for (let dx = 0; dx <= 2 && curX + dx + sz.w - 1 <= x1; dx++) {
          const area = this.placeBuildingAtFoot(id, curX + dx, footY, spawn, must, areas, apronMat);
          if (area) {
            placedOne = area;
            out.push(area);
            curX = area.x + area.w + this.int(gapRange[0], gapRange[1]);
            cursor = cursor + i + 1;
            break;
          }
        }
        if (placedOne) break;
      }
      if (!placedOne) curX += 2;
    }
    return out;
  }

  /**
   * 끊김 없는 골함석 가로 방벽(wl-w12-corrugated-wall-h, 4×2):
   * 드럼·타이어 땜질 없이 4칸 단위로 채우고, 끝의 1~3칸 잔여 폭도 골함석 기둥+패널 열([0], [0,3], [0,1,3])로 빈틈없이 마감한다.
   */
  buildHorizontalWall(
    x0: number,
    x1: number,
    footY: number,
    gaps: readonly { x0: number; x1: number }[],
    spawn: Pt,
    must: readonly Pt[],
    allowSpikeMix = true,
  ): void {
    const wallKit = this.kits.get("wl-w12-corrugated-wall-h");
    if (!wallKit || footY < 1 || footY >= this.h) return;
    const topY = footY - 1;

    const isBlockedCol = (xx: number): boolean => {
      if (!this.inb(xx, topY) || !this.inb(xx, footY)) return true;
      if (gaps.some((g) => xx >= g.x0 && xx <= g.x1)) return true;
      for (const yy of [topY, footY]) {
        const i = this.idx(xx, yy);
        if (this.occupied[i] || this.keep[i] || this.fixedLower[i] || this.groundMat[i] === "sludge") return true;
        if (layerTileAt(this.map, 3, i) >= 0) return true;
      }
      return false;
    };

    let x = x0;
    let segIdx = 0;
    while (x <= x1) {
      if (isBlockedCol(x)) {
        x++;
        continue;
      }
      let segEnd = x;
      while (segEnd + 1 <= x1 && !isBlockedCol(segEnd + 1)) segEnd++;

      let cur = x;
      while (cur <= segEnd) {
        const rem = segEnd - cur + 1;
        if (rem >= 4) {
          const useSpike = allowSpikeMix && rem >= 8 && segIdx % 4 === 2 && this.kits.has("wl-ogv2-tire-spike-wall");
          const kid = useSpike ? "wl-ogv2-tire-spike-wall" : "wl-w12-corrugated-wall-h";
          if (this.stampSafe(kid, cur, topY, spawn, must, { role: "wall", allowEdge: true })) {
            cur += 4;
            segIdx++;
            continue;
          }
        }
        const cols = rem === 3 ? [0, 1, 3] : rem === 2 ? [0, 3] : [0];
        const snaps: CellSnapshot[] = [];
        for (let dx = 0; dx < cols.length; dx++) {
          const srcCol = cols[dx]!;
          for (let ry = 0; ry < 2; ry++) {
            const X = cur + dx;
            const Y = topY + ry;
            snaps.push(this.snapshotCell(X, Y));
            const row = wallKit.rows[ry];
            this.writeKitCell(X, Y, row?.tiles[srcCol] ?? -1, row?.upperTiles?.[srcCol] ?? -1, "wall");
          }
        }
        if (!this.reachesAll(spawn, must)) {
          this.rollback(snaps);
        } else {
          this.placed.push({ id: "wl-w12-corrugated-wall-h", x: cur, y: topY });
          this.counts.set("wl-w12-corrugated-wall-h", (this.counts.get("wl-w12-corrugated-wall-h") ?? 0) + 1);
        }
        cur += cols.length;
      }

      x = segEnd + 1;
    }
  }

  /**
   * 끊김 없는 골함석 세로 방벽(wl-w12-corrugated-wall-v, 1×4):
   * 상단 캡(dy=0) + 중간 몸통 반복(dy=1,2) + 하단 베이스(dy=3)로 어떤 세로 길이든 빈틈없이 모서리 가로벽과 직결한다.
   */
  buildVerticalWall(
    x: number,
    y0: number,
    y1: number,
    gaps: readonly { y0: number; y1: number }[],
    spawn: Pt,
    must: readonly Pt[],
  ): void {
    const wallKit = this.kits.get("wl-w12-corrugated-wall-v");
    if (!wallKit || x < 0 || x >= this.w) return;

    const isBlockedRow = (yy: number): boolean => {
      if (!this.inb(x, yy)) return true;
      if (gaps.some((g) => yy >= g.y0 && yy <= g.y1)) return true;
      const i = this.idx(x, yy);
      if (this.occupied[i] || this.keep[i] || this.fixedLower[i] || this.groundMat[i] === "sludge") return true;
      if (layerTileAt(this.map, 3, i) >= 0) return true;
      return false;
    };

    let y = y0;
    while (y <= y1) {
      if (isBlockedRow(y)) {
        y++;
        continue;
      }
      let segEnd = y;
      while (segEnd + 1 <= y1 && !isBlockedRow(segEnd + 1)) segEnd++;

      const span = segEnd - y + 1;
      const hasWallBelow = this.inb(x, segEnd + 1) && this.cellRole[this.idx(x, segEnd + 1)] === "wall";
      const snaps: CellSnapshot[] = [];
      for (let dy = 0; dy < span; dy++) {
        const Y = y + dy;
        // srcRow=0(tid 3400)은 passability=true 이므로 항상 불투명 solid 기둥 몸통(srcRow=1,2)과 베이스(srcRow=3)만 사용해 보행 누수를 원천 차단!
        const srcRow = dy === span - 1 && !hasWallBelow ? 3 : 1 + (dy % 2);
        snaps.push(this.snapshotCell(x, Y));
        const row = wallKit.rows[srcRow];
        this.writeKitCell(x, Y, row?.tiles[0] ?? -1, row?.upperTiles?.[0] ?? -1, "wall");
      }
      // 남쪽 가로벽 상단(ry=0, passable)과 만나는 모서리 셀에도 불투명 수직 기둥(srcRow=1, solid)을 직결해 1칸 모서리 틈과 보행 누수를 완전 차단!
      if (hasWallBelow && this.walkable(x, segEnd + 1)) {
        const cy = segEnd + 1;
        snaps.push(this.snapshotCell(x, cy));
        const bodyRow = wallKit.rows[1];
        this.writeKitCell(x, cy, bodyRow?.tiles[0] ?? -1, bodyRow?.upperTiles?.[0] ?? -1, "wall");
      }

      if (!this.reachesAll(spawn, must)) {
        this.rollback(snaps);
      } else {
        this.placed.push({ id: "wl-w12-corrugated-wall-v", x, y });
        this.counts.set("wl-w12-corrugated-wall-v", (this.counts.get("wl-w12-corrugated-wall-v") ?? 0) + 1);
      }

      y = segEnd + 1;
    }
  }

  scatterPropsInBox(
    ids: readonly string[],
    count: number,
    x0: number,
    y0: number,
    x1: number,
    y1: number,
    spawn: Pt,
    must: readonly Pt[],
    pad = 1,
  ): number {
    if (x1 < x0 || y1 < y0 || !ids.length) return 0;
    let n = 0;
    const rotated = rotatePool(ids, this.seed + x0 + y0);
    for (let tries = 0; n < count && tries < count * 42; tries++) {
      const id = rotated[(tries + n) % rotated.length]!;
      const sz = this.kitSize(id);
      if (!sz || x1 - x0 + 1 < sz.w || y1 - y0 + 1 < sz.h) continue;
      const px = this.int(x0, x1 - sz.w + 1);
      const py = this.int(y0, y1 - sz.h + 1);
      if (this.stampSafe(id, px, py, spawn, must, { role: "prop", padX: pad, padY: pad })) {
        n++;
      }
    }
    return n;
  }

  /**
   * 47-blob 방사능 형광 폐수 웅덩이(wl-at-rad-sludge) + 유출 드럼통·경보 사이렌·변이체 알 군락 조성.
   */
  buildToxicHazardZone(
    x0: number,
    y0: number,
    w: number,
    h: number,
    spawn: Pt,
    must: readonly Pt[],
    areas: WlArea[],
    label = "방사능 슬러지 오염지대",
  ): void {
    const pw = Math.max(4, Math.min(w - 2, 6));
    const ph = Math.max(3, Math.min(h - 2, 5));
    const px = x0 + Math.floor((w - pw) / 2);
    const py = y0 + Math.floor((h - ph) / 2);

    this.paintDustAutotilePatch(px, py, pw, ph, "sludge", true);
    if (!this.reachesAll(spawn, must)) {
      this.paintRect(px, py, pw, ph, "dust");
      this.resolveAutotilesInRect(px - 1, py - 1, pw + 2, ph + 2);
    }

    const rimSpots: Pt[] = [
      { x: px - 3, y: py - 1 },
      { x: px + pw, y: py - 1 },
      { x: px - 3, y: py + ph - 2 },
      { x: px + pw, y: py + ph - 2 },
      { x: px, y: py - 3 },
      { x: px + Math.max(0, pw - 3), y: py + ph },
    ];
    this.stampFirst(["wl-f18-prop-toxic-drum-spill", "wl-w12-rad-hazard-drums"], rimSpots, spawn, must, {
      role: "hazard",
    });
    this.stampFirst(["wl-w12-mutant-egg-cluster"], rimSpots.slice().reverse(), spawn, must, { role: "hazard" });
    this.stampFirst(
      ["wl-f18-prop-geiger-siren-post", "wl-ogv2-mutant-specimen-vat", "wl-f18-prop-dead-joshua-tree"],
      [
        { x: px - 2, y: py - 2 },
        { x: px + pw, y: py - 2 },
        ...rimSpots,
      ],
      spawn,
      must,
      { role: "hazard" },
    );

    areas.push({ name: label, x: x0, y: y0, w, h, tag: "toxic-hazard" });
  }
}

function sprinkleSubtleRoadCracks(b: Board): void {
  const crackTiles: number[] = [];
  for (const id of ["road-crack-a", "road-crack-b", "road-crack-c"]) {
    const k = b.kit(id);
    const t = k?.rows[0]?.upperTiles?.[0] ?? k?.rows[0]?.tiles[0] ?? -1;
    if (t >= 0) crackTiles.push(t);
  }
  if (!crackTiles.length) return;
  const used: Pt[] = [];
  for (let y = 2; y < b.h - 2; y++) {
    for (let x = 2; x < b.w - 2; x++) {
      const i = b.idx(x, y);
      if (b.occupied[i] || b.fixedLower[i] || b.groundMat[i] !== "tarmac") continue;
      if (layerTileAt(b.map, 2, i) >= 0 || layerTileAt(b.map, 3, i) >= 0) continue;
      if (hash2(x * 7 + 3, y * 13 + 5, b.seed + 701) > 0.016) continue;
      if (used.some((p) => Math.abs(p.x - x) + Math.abs(p.y - y) < 8)) continue;
      const t = crackTiles[Math.floor(hash2(y, x, b.seed + 709) * crackTiles.length)]!;
      setLayerTileAt(b.map, 2, i, t);
      used.push({ x, y });
    }
  }
}

function fillRemainingPockets(b: Board, kind: WastelandKind, spawn: Pt, must: readonly Pt[]): void {
  const anchorsByKind: Readonly<Record<WastelandKind, readonly string[]>> = {
    shanty: [
      "wl-f18-prop-hydro-planter-trough",
      "wl-f18-prop-solar-water-still",
      "wl-f18-prop-jerrycan-fuel-pallet",
      "wl-f18-prop-dead-joshua-tree",
      "wl-w12-burn-barrel-camp",
      "wl-ogv2-scrap-generator",
    ],
    settlement: [
      "wl-f18-prop-hydro-planter-trough",
      "wl-f18-prop-solar-water-still",
      "wl-f18-prop-jerrycan-fuel-pallet",
      "wl-f18-prop-dead-joshua-tree",
      "wl-ogv2-weapon-armor-bench",
      "wl-w12-burn-barrel-camp",
    ],
    "ruined-city": [
      "wl-f18-prop-cart-barricade",
      "wl-f18-prop-toxic-drum-spill",
      "wl-f18-prop-raider-skull-totem",
      "wl-f18-prop-dead-joshua-tree",
      "wl-w12-burn-barrel-camp",
      "wl-ogv2-oldworld-vending-relic",
    ],
  };

  const isEmptyWindow = (x0: number, y0: number, w: number, h: number): boolean => {
    for (let y = y0; y < y0 + h; y++) {
      for (let x = x0; x < x0 + w; x++) {
        if (!b.inb(x, y)) return false;
        const i = b.idx(x, y);
        if (b.occupied[i] || b.keep[i] || b.groundMat[i] === "sludge" || b.groundMat[i] === "tarmac") {
          return false;
        }
      }
    }
    return true;
  };

  let filled = 0;
  for (let y = 2; y + 4 < b.h - 1 && filled < 10; y += 3) {
    for (let x = 2; x + 5 < b.w - 1 && filled < 10; x += 4) {
      if (!isEmptyWindow(x, y, 5, 4)) continue;
      const pool = rotatePool(anchorsByKind[kind], b.seed + x * 3 + y * 5);
      const placed = b.stampFirst(pool, [{ x: x + 1, y: y + 1 }, { x, y }], spawn, must, {
        role: "prop",
        padX: 1,
        padY: 1,
      });
      if (placed) filled++;
    }
  }
}

// ─────────────────────────────────────────────────────────────────────────────
// 1. shanty — 황무지 함석 요새 판자촌 (f18-shanty)
// ─────────────────────────────────────────────────────────────────────────────
function composeShanty(b: Board): { areas: WlArea[]; spawn: Pt; must: Pt[] } {
  const { w: Wd, h: Hd } = b;
  const areas: WlArea[] = [];
  b.fillAllGround("dust");

  const flipX = (b.seed & 2) !== 0;
  // 남쪽 6차선 타르막 국도(y = roadY..roadY+5 -> 북 차선 2줄 + 보행 중앙선 1줄 + 남 차선 3줄: 6×3 대형 스쿨버스/트랙터가 100% 타르막 안착!)
  const roadY = Hd - 7;
  b.paintRect(0, roadY, Wd, 6, "tarmac");

  const spawn: Pt = { x: 2, y: roadY + 2 };
  const must: Pt[] = [{ x: Wd - 3, y: roadY + 2 }];
  b.markKeep(1, roadY + 2, Wd - 2, 1);

  if (Wd >= 46) {
    const compoundTrim = 10;
    const outerX = flipX ? 1 : Wd - compoundTrim;
    const innerFx0 = flipX ? compoundTrim + 1 : 2;
    const innerFx1 = flipX ? Wd - 3 : Wd - compoundTrim - 2;
    const fy0 = 2;
    const fy1 = roadY - 2;

    const gateCenter = Math.floor((innerFx0 + innerFx1) / 2);
    const gateRoadX = gateCenter - 1; // 2칸 폭 정문 차도 (gateRoadX .. gateRoadX + 1)

    const plazaW = Math.min(16, Math.max(12, Math.floor((innerFx1 - innerFx0) * 0.42)));
    const plazaH = Math.min(6, Math.max(5, Math.floor((fy1 - fy0) * 0.24)));
    const plazaX = Math.max(innerFx0 + 4, Math.min(innerFx1 - plazaW - 3, gateCenter - Math.floor(plazaW / 2)));
    const upperWalkY = fy0 + 9; // y = 11 (북벽 y=2..3 아래 7칸 높이 확보: 6칸 건물도 여유 안착!)
    const plazaY = upperWalkY + 2;

    // 47-blob 산업 철판 데크(좌하단 크레인·발전 마당) & 자갈 파편 마당(우하단 방어 마당)
    b.paintDustAutotilePatch(innerFx0 + 2, plazaY + plazaH, Math.max(6, gateRoadX - innerFx0 - 4), fy1 - (plazaY + plazaH) - 1, "grating", true);
    b.paintDustAutotilePatch(gateRoadX + 4, plazaY + plazaH, Math.max(6, innerFx1 - gateRoadX - 6), fy1 - (plazaY + plazaH) - 1, "gravel", true);

    // 챔퍼 없는 직사각형 슬래브 광장·상단 가로 보도·정문 2칸 진입로 직결
    b.paintRect(plazaX, plazaY, plazaW, plazaH, "slab");
    b.paintRect(innerFx0 + 2, upperWalkY, innerFx1 - innerFx0 - 3, 2, "slab");
    b.paintRect(gateRoadX, plazaY + plazaH, 2, roadY - (plazaY + plazaH), "slab");

    b.markKeep(innerFx0 + 2, upperWalkY, innerFx1 - innerFx0 - 3, 1);
    b.markKeep(gateRoadX, upperWalkY, 2, roadY - upperWalkY + 2);

    // ── 요새 4면 끊김 없는 골함석 외벽 + 정문 개방형 게이트하우스(실제 2칸 도로 양옆 초소 직결!)
    b.stampOpenScrapGatehouse(gateRoadX, fy1, spawn, must, areas, "정문 검문 게이트하우스");
    b.buildHorizontalWall(innerFx0, innerFx1, fy1, [{ x0: gateRoadX - 2, x1: gateRoadX + 3 }], spawn, must);
    b.buildHorizontalWall(innerFx0, innerFx1, fy0 + 1, [], spawn, must);
    b.buildVerticalWall(innerFx0, fy0 + 2, fy1 - 2, [], spawn, must);
    b.buildVerticalWall(innerFx1, fy0 + 2, fy1 - 2, [], spawn, must);

    // 요새 모서리 전봇대 저격 초소 & 망루
    b.stampFirst(
      ["wl-f18-prop-crow-nest-lookout", "wl-w12-sniper-watchtower"],
      [{ x: innerFx1 - 3, y: fy1 - 6 }, { x: innerFx1 - 4, y: fy0 + 2 }],
      spawn,
      must,
      { role: "building" },
    );
    b.stampSafe("wl-w12-sniper-watchtower", innerFx0 + 1, fy1 - 6, spawn, must, { role: "building" });

    // ── 외곽 황무지 구역: 대형 도로 광고판 + 47-blob 방사능 슬러지 웅덩이 + 해골 토템·고목
    b.stampFirst(
      ["wl-f18-str-ruined-billboard"],
      [{ x: outerX + 2, y: roadY - 5 }, { x: outerX + 1, y: roadY - 5 }],
      spawn,
      must,
      { role: "prop" },
    );
    b.buildToxicHazardZone(outerX + 1, Math.max(10, roadY - 16), compoundTrim - 2, 9, spawn, must, areas, "외곽 방사능 폐수 웅덩이");
    b.stampFirst(
      ["wl-f18-prop-dead-joshua-tree", "wl-w12-dead-joshua-cactus"],
      [{ x: outerX + 1, y: 3 }, { x: outerX + 2, y: 4 }],
      spawn,
      must,
      { role: "prop" },
    );
    b.stampFirst(
      ["wl-f18-prop-raider-skull-totem"],
      [{ x: outerX + 6, y: 4 }, { x: outerX + 5, y: 5 }],
      spawn,
      must,
      { role: "prop" },
    );
    b.stampFirst(
      ["wl-w12-siren-radio-mast", "wl-f18-prop-geiger-siren-post"],
      [{ x: outerX + 6, y: 8 }, { x: outerX + 2, y: 8 }],
      spawn,
      must,
      { role: "prop" },
    );

    // ── 상단 주력 F18 랜드마크 건물 줄 (고철 살룬 · 응급 의무소 · 단파 통신소 · 2층 컨테이너 · 레트로 다이너)
    const topHeroPool = rotatePool(
      [
        "wl-f18-bld-scavenger-saloon",
        "wl-f18-bld-scrap-clinic",
        "wl-f18-bld-radio-shack",
        "wl-w12-container-shanty-2f",
        "wl-f18-bld-rust-diner",
      ],
      b.seed - 1,
    );
    b.packBuildingRow(topHeroPool, innerFx0 + 2, innerFx1 - 2, upperWalkY - 1, spawn, must, areas, [1, 1], "slab");

    // ── 중단 좌·우 발전소·무기고·풍력 타워 지구
    const midFootY = plazaY + plazaH - 1;
    b.packBuildingRow(
      ["wl-f18-bld-solar-power-shed", "wl-w12-wind-solar-station", "wl-shack-a"],
      innerFx0 + 2,
      plazaX - 2,
      midFootY,
      spawn,
      must,
      areas,
      [1, 1],
      "dust",
    );
    b.stampFirst(
      ["wl-f18-str-wind-turbine-scrap"],
      [
        { x: plazaX - 4, y: midFootY - 4 },
        { x: innerFx1 - 8, y: fy1 - 6 },
        { x: outerX + 5, y: 4 },
      ],
      spawn,
      must,
      { role: "prop" },
    );

    b.packBuildingRow(
      ["wl-f18-bld-armory-container", "wl-shack-2f", "wl-hut-stove"],
      plazaX + plazaW + 1,
      innerFx1 - 2,
      midFootY,
      spawn,
      must,
      areas,
      [1, 1],
      "dust",
    );

    // ── 중앙 벙커 슬래브 고물 장터 & 바비큐 모닥불 광장
    b.stampFirst(["wl-w12-salvage-market-stall"], [{ x: plazaX + 1, y: plazaY }], spawn, must, { role: "prop" });
    b.stampFirst(["wl-ogv2-scrap-barter-stall"], [{ x: plazaX + plazaW - 5, y: plazaY }], spawn, must, { role: "prop" });
    b.stampFirst(["wl-f18-prop-radstag-spit-fire"], [{ x: plazaX + 1, y: plazaY + plazaH - 2 }], spawn, must, {
      role: "prop",
    });
    b.stampFirst(
      ["wl-f18-veh-scrap-chopper", "wl-ogv2-weapon-armor-bench"],
      [{ x: plazaX + plazaW - 4, y: plazaY + plazaH - 2 }],
      spawn,
      must,
      { role: "prop" },
    );
    areas.push({ name: "고물 거래 장터 광장", x: plazaX, y: plazaY, w: plazaW, h: plazaH, tag: "market-plaza" });

    // ── 하단 성벽 안쪽 인양 크레인·압축기 공방 & 정문 기관총 방어 마당
    const southYardY0 = midFootY + 1;
    if (fy1 - 2 >= southYardY0 + 3) {
      b.stampFirst(
        ["wl-f18-prop-salvage-gantry-crane"],
        [{ x: innerFx0 + 5, y: southYardY0 }, { x: innerFx0 + 6, y: southYardY0 }],
        spawn,
        must,
        { role: "prop" },
      );
      b.stampFirst(
        ["wl-f18-prop-scrap-baler-press"],
        [{ x: innerFx0 + 11, y: southYardY0 + 1 }, { x: innerFx0 + 10, y: southYardY0 + 1 }],
        spawn,
        must,
        { role: "prop" },
      );
      b.stampFirst(
        ["wl-f18-str-sandbag-mg-nest"],
        [{ x: gateRoadX + 3, y: fy1 - 4 }, { x: gateRoadX - 6, y: fy1 - 4 }],
        spawn,
        must,
        { role: "wall" },
      );
      b.scatterPropsInBox(
        [
          "wl-f18-prop-hydro-planter-trough",
          "wl-f18-prop-solar-water-still",
          "wl-f18-prop-jerrycan-fuel-pallet",
          "wl-f18-prop-cart-barricade",
          "wl-ogv2-scrap-generator",
        ],
        4,
        innerFx0 + 4,
        southYardY0,
        innerFx1 - 4,
        fy1 - 2,
        spawn,
        must,
        1,
      );
    }

    areas.push({
      name: "함석 요새 판자촌",
      x: innerFx0,
      y: fy0,
      w: innerFx1 - innerFx0 + 1,
      h: fy1 - fy0 + 1,
      tag: "shanty-fortress",
      door: { x: gateRoadX, y: fy1 },
    });
  } else {
    // 최소 크기(36×28 ~ 45×35) 대응 컴팩트 요새
    const fx0 = 2;
    const fx1 = Wd - 3;
    const fy0 = 2;
    const fy1 = roadY - 2;
    const gateRoadX = Math.floor(Wd / 2) - 1;
    const upperWalkY = fy0 + 8;
    const plazaX = gateRoadX - 5;
    const plazaY = upperWalkY + 2;
    const plazaW = 12;
    const plazaH = Math.max(4, fy1 - plazaY - 2);

    b.paintRect(plazaX, plazaY, plazaW, plazaH, "slab");
    b.paintRect(fx0 + 2, upperWalkY, fx1 - fx0 - 3, 2, "slab");
    b.paintRect(gateRoadX, plazaY + plazaH, 2, roadY - (plazaY + plazaH), "slab");
    b.markKeep(fx0 + 2, upperWalkY, fx1 - fx0 - 3, 1);
    b.markKeep(gateRoadX, upperWalkY, 2, roadY - upperWalkY + 2);

    b.stampOpenScrapGatehouse(gateRoadX, fy1, spawn, must, areas, "정문 검문 게이트하우스");
    b.buildHorizontalWall(fx0, fx1, fy1, [{ x0: gateRoadX - 2, x1: gateRoadX + 3 }], spawn, must);
    b.buildHorizontalWall(fx0, fx1, fy0 + 1, [], spawn, must);
    b.buildVerticalWall(fx0, fy0 + 2, fy1 - 2, [], spawn, must);
    b.buildVerticalWall(fx1, fy0 + 2, fy1 - 2, [], spawn, must);
    b.packBuildingRow(
      ["wl-f18-bld-scavenger-saloon", "wl-f18-bld-scrap-clinic", "wl-f18-bld-solar-power-shed", "wl-f18-bld-armory-container"],
      fx0 + 2,
      fx1 - 2,
      upperWalkY - 1,
      spawn,
      must,
      areas,
      [1, 1],
      "slab",
    );
    b.stampFirst(["wl-w12-salvage-market-stall"], [{ x: plazaX + 1, y: plazaY }], spawn, must, { role: "prop" });
    b.stampFirst(["wl-f18-prop-radstag-spit-fire"], [{ x: plazaX + plazaW - 4, y: plazaY + 1 }], spawn, must, {
      role: "prop",
    });
  }

  // ── 남쪽 6차선 타르막 국도 호송 차량 (북 차선 y=roadY-1..roadY+1, 남 차선 y=roadY+3..roadY+5 — 바퀴 100% 타르막 안착!)
  b.stampFirst(["wl-f18-veh-war-rig-tractor", "wl-w12-armored-rig-truck"], [{ x: 4, y: roadY - 1 }, { x: 4, y: roadY }], spawn, must, {
    role: "prop",
  });
  b.stampFirst(["wl-f18-veh-water-tanker-trailer"], [{ x: 11, y: roadY - 1 }, { x: Wd - 14, y: roadY - 1 }], spawn, must, {
    role: "prop",
  });
  b.stampFirst(["wl-f18-veh-burned-sedan-hulk", "wl-w12-wrecked-sedan"], [{ x: Wd - 9, y: roadY }, { x: 12, y: roadY + 3 }], spawn, must, {
    role: "prop",
  });
  b.stampFirst(
    ["wl-f18-veh-schoolbus-shelter", "wl-w12-rusted-bus-shelter"],
    [{ x: Wd - 18, y: roadY + 3 }, { x: 18, y: roadY + 3 }],
    spawn,
    must,
    { role: "prop" },
  );
  b.stampFirst(["wl-f18-str-jersey-barrier-h"], [{ x: 21, y: roadY + 3 }, { x: 6, y: roadY + 3 }], spawn, must, {
    role: "wall",
  });

  b.resolveAutotilesInRect();
  return { areas, spawn, must };
}

// ─────────────────────────────────────────────────────────────────────────────
// 2. settlement — 볼트 방폭문 전초기지 & 생존자 요새 (f18-vault-settlement)
// ─────────────────────────────────────────────────────────────────────────────
function composeSettlement(b: Board): { areas: WlArea[]; spawn: Pt; must: Pt[] } {
  const { w: Wd, h: Hd } = b;
  const areas: WlArea[] = [];
  b.fillAllGround("dust");

  const flipX = (b.seed & 2) !== 0;
  // 동서 6차선 타르막 대로(roadY..roadY+5) + 양옆 1줄 슬래브 보도턱 + 중앙 4차선 남북 진입 대로
  const roadY = Math.max(18, Math.floor(Hd * 0.55));
  const aveX = Math.floor(Wd / 2) - 2;
  const gateRoadX = aveX + 1;

  b.paintRect(0, roadY, Wd, 6, "tarmac");
  b.paintRect(aveX, roadY, 4, Hd - roadY, "tarmac");
  b.paintRect(1, roadY - 1, Wd - 2, 1, "slab");
  for (let x = 1; x < Wd - 1; x++) {
    if (x < aveX || x >= aveX + 4) b.paintCell(x, roadY + 6, "slab");
  }

  const spawn: Pt = { x: 2, y: roadY + 2 };
  const must: Pt[] = [
    { x: Wd - 3, y: roadY + 2 },
    { x: gateRoadX, y: Hd - 2 },
  ];
  b.markKeep(1, roadY + 2, Wd - 2, 1);
  b.markKeep(gateRoadX, 8, 2, Hd - 9);

  // ── 북쪽 볼트 기어 방폭문 성채 플랫폼 (챔퍼 흙 구멍 없는 직사각형 슬래브!)
  const citX0 = 3;
  const citX1 = Wd - 4;
  const citY0 = 2;
  const citY1 = roadY - 2;
  b.paintRect(citX0, citY0, citX1 - citX0 + 1, citY1 - citY0 + 1, "slab");

  const citWalkY = citY0 + 8;
  b.markKeep(citX0 + 2, citWalkY, citX1 - citX0 - 3, 1);

  // 1) 북쪽 중앙 랜드마크: 볼트 기어 방폭문 입구(wl-f18-bld-vault-blast-entry, 8×6 — 북벽 중앙 매립!)
  const vaultX = gateRoadX - 3;
  const vaultKitId = b.kit("wl-f18-bld-vault-blast-entry") ? "wl-f18-bld-vault-blast-entry" : "wl-w12-vault-blast-gate";
  const vaultSz = b.kitSize(vaultKitId) ?? { w: 8, h: 6 };
  b.placeBuildingAtFoot(
    vaultKitId,
    vaultX,
    citY0 + vaultSz.h - 1,
    spawn,
    must,
    areas,
    "slab",
    "볼트 기어 방폭문 입구",
  );

  // 2) 성채 4면 골함석 방벽 + 정문 개방형 게이트하우스(실제 중앙 진입로 gateRoadX..gateRoadX+1 직결!)
  b.stampOpenScrapGatehouse(gateRoadX, citY1, spawn, must, areas, "성채 정문 게이트하우스");
  b.buildHorizontalWall(citX0, citX1, citY0 + 1, [{ x0: vaultX, x1: vaultX + vaultSz.w - 1 }], spawn, must, false);
  b.buildHorizontalWall(citX0, citX1, citY1, [{ x0: gateRoadX - 2, x1: gateRoadX + 3 }], spawn, must);
  b.buildVerticalWall(citX0, citY0 + 2, citY1 - 2, [], spawn, must);
  b.buildVerticalWall(citX1, citY0 + 2, citY1 - 2, [], spawn, must);

  // 성채 내부 모서리 저격 초소 & EMP 방어 코일탑
  b.stampFirst(
    ["wl-f18-prop-crow-nest-lookout", "wl-w12-sniper-watchtower"],
    [{ x: citX0 + 1, y: citY1 - 6 }],
    spawn,
    must,
    { role: "building" },
  );
  b.stampSafe("wl-w12-sniper-watchtower", citX1 - 3, citY1 - 6, spawn, must, { role: "building" });

  // 3) 북쪽 상단 날개 건물 줄 (수경재배 온실 · 응급 의무소 · 레트로 다이너 · 단파 통신소)
  const topWingFootY = citY0 + 7;
  const leftWingPool = flipX
    ? ["wl-f18-bld-rust-diner", "wl-f18-bld-scrap-clinic", "wl-f18-bld-solar-power-shed"]
    : ["wl-f18-bld-hydro-dome", "wl-f18-bld-scrap-clinic", "wl-ogv2-bld-water-purifier"];
  const rightWingPool = flipX
    ? ["wl-f18-bld-hydro-dome", "wl-f18-bld-radio-shack", "wl-f18-bld-armory-container"]
    : ["wl-f18-bld-rust-diner", "wl-f18-bld-radio-shack", "wl-f18-bld-solar-power-shed"];

  b.packBuildingRow(leftWingPool, citX0 + 2, vaultX - 2, topWingFootY, spawn, must, areas, [1, 2], "slab");
  b.packBuildingRow(rightWingPool, vaultX + vaultSz.w + 1, citX1 - 2, topWingFootY, spawn, must, areas, [1, 2], "slab");

  // 4) 성채 중단 좌·우 구획 (태양광 변전소 · 풍력 타워 · 고철 살룬 · 무기고 컨테이너 · EMP 코일탑)
  const midFootY = citY1 - 3;
  if (midFootY - citWalkY >= 5) {
    b.stampFirst(
      ["wl-f18-prop-emp-coil-pylon"],
      [{ x: gateRoadX - 4, y: citWalkY + 1 }, { x: gateRoadX - 3, y: citWalkY + 1 }],
      spawn,
      must,
      { role: "prop" },
    );
    b.stampFirst(
      ["wl-f18-prop-emp-coil-pylon", "wl-ogv2-rad-decon-arch"],
      [{ x: gateRoadX + 4, y: citWalkY + 1 }, { x: gateRoadX + 3, y: citWalkY + 1 }],
      spawn,
      must,
      { role: "prop" },
    );

    b.packBuildingRow(
      ["wl-f18-bld-solar-power-shed", "wl-w12-water-purifier-tower"],
      citX0 + 5,
      gateRoadX - 5,
      midFootY,
      spawn,
      must,
      areas,
      [1, 2],
      "slab",
    );
    b.stampFirst(
      ["wl-f18-str-wind-turbine-scrap"],
      [{ x: gateRoadX - 8, y: midFootY - 4 }, { x: citX0 + 5, y: midFootY - 4 }],
      spawn,
      must,
      { role: "prop" },
    );

    b.packBuildingRow(
      ["wl-f18-bld-scavenger-saloon", "wl-f18-bld-armory-container", "wl-w12-container-shanty-2f"],
      gateRoadX + 6,
      citX1 - 5,
      midFootY,
      spawn,
      must,
      areas,
      [1, 1],
      "slab",
    );

    b.scatterPropsInBox(
      [
        "wl-f18-prop-hydro-planter-trough",
        "wl-f18-prop-solar-water-still",
        "wl-f18-prop-jerrycan-fuel-pallet",
        "wl-w12-salvage-market-stall",
      ],
      4,
      citX0 + 4,
      citWalkY + 1,
      citX1 - 4,
      citY1 - 2,
      spawn,
      must,
      1,
    );
  }

  areas.push({
    name: "볼트 방폭문 요새 성채",
    x: citX0,
    y: citY0,
    w: citX1 - citX0 + 1,
    h: citY1 - citY0 + 1,
    tag: "vault-citadel",
    door: { x: gateRoadX, y: citY1 },
  });

  // ── 남서/남동 두 하단 사분면: (A) 개방형 볼트 지휘·크라이오 구획(0 mod 4 강철 내벽!) + (B) 크레인 정비소 & 방사능 격리 구역
  const southY0 = roadY + 7;
  const southY1 = Hd - 2;
  const southH = southY1 - southY0 + 1;

  const bunkerLeft = !flipX;
  const bkx0 = bunkerLeft ? 2 : aveX + 5;
  const bkx1 = bunkerLeft ? aveX - 2 : Wd - 3;
  const hzx0 = bunkerLeft ? aveX + 5 : 2;
  const hzx1 = bunkerLeft ? Wd - 3 : aveX - 2;

  if (southH >= 8 && bkx1 - bkx0 + 1 >= 16) {
    // 20칸 폭이면 좌/우 세로벽(1+1) + 좌측 8칸(4×3 벽 2개) + 중앙 2칸 출입문 + 우측 8칸(4×3 벽 2개) = 100% 0 mod 4 무절단!
    // 폭이 16~19칸이면 좌/우 세로벽(1+1) + 좌측 4칸(4×3 벽 1개) + 중앙 2칸 출입문 + 우측 8칸(4×3 벽 2개) = 16칸 역시 100% 0 mod 4!
    const useWide20 = bkx1 - bkx0 + 1 >= 20;
    const leftBays = useWide20 ? 2 : 1;
    const rightBays = 2;
    const bw = 1 + leftBays * 4 + 2 + rightBays * 4 + 1;
    const bx = bkx0;
    const by = southY0;
    const bh = southH;
    const southWallFootY = by + bh - 1;
    const bDoorX = bx + 1 + leftBays * 4;

    // 실내 리놀륨(bunker)은 사방 벽 안쪽(x=bx+1..bx+bw-2, y=by+3..southWallFootY-1, 즉 3..20, 30..35)에만 정확히 칠해
    // 좌·우 펜스(x=2,21) 번짐과 남벽 하단(y=36..37) 사막 노출을 모두 원천 차단!
    const innerFloorH = Math.max(1, southWallFootY - (by + 3));
    b.paintRect(bx + 1, by + 3, bw - 2, innerFloorH, "bunker");
    b.paintRect(bDoorX, roadY + 6, 2, 4, "gratingDeck");
    b.paintRect(bDoorX, southWallFootY - 1, 2, 2, "gratingDeck");
    if (southWallFootY + 1 < Hd) {
      b.paintRect(bDoorX, southWallFootY + 1, 2, 1, "slab");
    }

    // 내벽(4×3) 스탬프 전에는 2칸 출입 통로(bDoorX..bDoorX+1)만 keep 으로 잡고, 스탬프 직후 4칸 앞마당(forecourt)을 확장 예약!
    b.markKeep(bDoorX, roadY + 5, 2, bh + 2);

    const bunkerInnerTarget: Pt = { x: bDoorX, y: by + 3 };
    if (b.walkable(bunkerInnerTarget.x, bunkerInnerTarget.y) && b.reachesAll(spawn, [...must, bunkerInnerTarget])) {
      must.push(bunkerInnerTarget);
    }

    b.stampIntact4x3WallRun("wl-f18-in-vault-steel-wall", bx + 1, by, leftBays, spawn, must);
    b.stampIntact4x3WallRun("wl-f18-in-vault-steel-wall", bDoorX + 2, by, rightBays, spawn, must);
    b.buildHorizontalWall(bx, bx + bw - 1, southWallFootY, [{ x0: bDoorX, x1: bDoorX + 1 }], spawn, must, false);
    b.buildVerticalWall(bx, by, southWallFootY - 2, [], spawn, must);
    b.buildVerticalWall(bx + bw - 1, by, southWallFootY - 2, [], spawn, must);

    // 북·남 출입문 앞마당(forecourt, 4칸 폭) 추가 예약 — 광고판·야외 기물이 출입구를 절대 가로막지 못한다!
    b.markKeep(bDoorX - 1, roadY + 5, 4, 2);
    if (southWallFootY + 1 < Hd) {
      b.markKeep(bDoorX - 1, southWallFootY + 1, 4, Hd - (southWallFootY + 1));
    }

    b.mountOnWall("wl-f18-in-wall-vault-sign", bx + 2, by + 1);
    b.mountOnWall("wl-f18-in-medkit-wall-cabinet", bDoorX + 3, by + 1);

    const innerY = by + 3;
    const innerBotY = southWallFootY - 2;
    if (innerBotY - innerY + 1 >= 5) {
      b.stampFirst(["wl-f18-in-crt-mainframe-bank"], [{ x: bx + 2, y: innerY }], spawn, must, { role: "prop" });
      if (useWide20) {
        b.stampFirst(["wl-f18-in-cryo-stasis-pod"], [{ x: bx + 7, y: innerY }], spawn, must, { role: "prop" });
      }
      b.stampFirst(["wl-f18-in-fusion-core-generator"], [{ x: bx + bw - 5, y: innerY }], spawn, must, { role: "prop" });
      b.stampFirst(["wl-f18-in-field-surgery-table"], [{ x: bDoorX + 2, y: innerBotY - 2 }], spawn, must, { role: "prop" });
      b.stampFirst(["wl-f18-in-ham-radio-desk"], [{ x: bx + 2, y: innerBotY - 1 }], spawn, must, { role: "prop" });
    }
    areas.push({
      name: "개방형 볼트 지휘·크라이오 구획",
      x: bx,
      y: by,
      w: bw,
      h: bh,
      tag: "vault-bunker-bay",
      door: { x: bDoorX, y: by },
    });
  }

  if (southH >= 6 && hzx1 - hzx0 >= 10) {
    const hw = Math.min(11, hzx1 - hzx0);
    const hx = hzx1 - hw + 1;
    b.buildToxicHazardZone(hx, southY0, hw, Math.min(8, southH), spawn, must, areas, "방사능 폐기물 격리 구역");
    if (hx - hzx0 >= 7) {
      b.paintDustAutotilePatch(hzx0 + 1, southY0 + 1, hx - hzx0 - 2, Math.max(4, southH - 2), "grating", true);
      b.stampFirst(["wl-f18-prop-salvage-gantry-crane"], [{ x: hzx0 + 2, y: southY0 + 1 }], spawn, must, {
        role: "prop",
      });
      b.stampFirst(["wl-f18-prop-radstag-spit-fire"], [{ x: hzx0 + 2, y: southY1 - 2 }], spawn, must, {
        role: "prop",
      });
      b.stampFirst(["wl-f18-str-sandbag-mg-nest"], [{ x: hzx0 + 6, y: southY0 + 1 }], spawn, must, {
        role: "wall",
      });
    }
  }

  // ── 6차선 타르막 대로 위 수송 호송대 (바퀴 100% 타르막 안착!)
  b.stampFirst(["wl-f18-veh-war-rig-tractor", "wl-w12-armored-rig-truck"], [{ x: 4, y: roadY - 1 }, { x: 4, y: roadY }], spawn, must, {
    role: "prop",
  });
  b.stampFirst(["wl-f18-veh-water-tanker-trailer"], [{ x: 11, y: roadY - 1 }, { x: aveX + 6, y: roadY - 1 }], spawn, must, {
    role: "prop",
  });
  b.stampFirst(["wl-f18-veh-scrap-chopper"], [{ x: aveX + 6, y: roadY }, { x: Wd - 8, y: roadY }], spawn, must, {
    role: "prop",
  });
  b.stampFirst(
    ["wl-f18-veh-schoolbus-shelter", "wl-w12-rusted-bus-shelter"],
    [{ x: Wd - 15, y: roadY + 3 }, { x: 12, y: roadY + 3 }],
    spawn,
    must,
    { role: "prop" },
  );
  b.stampFirst(
    ["wl-f18-veh-burned-sedan-hulk", "wl-w12-wrecked-sedan"],
    [{ x: Math.max(4, aveX - 8), y: roadY + 3 }, { x: aveX + 6, y: roadY + 3 }],
    spawn,
    must,
    { role: "prop" },
  );

  b.resolveAutotilesInRect();
  return { areas, spawn, must };
}

// ─────────────────────────────────────────────────────────────────────────────
// 3. ruined-city — 스크랩 하이웨이·고가 교각·레트로 다이너 폐허 도시
// ─────────────────────────────────────────────────────────────────────────────
function composeRuinedCity(b: Board): { areas: WlArea[]; spawn: Pt; must: Pt[] } {
  const { w: Wd, h: Hd } = b;
  const areas: WlArea[] = [];
  b.fillAllGround("dust");

  const hy = Math.floor(Hd * 0.42);
  const vx0 = Math.max(13, Math.floor(Wd * 0.27));
  const vx1 = Math.min(Wd - 16, Math.floor(Wd * 0.65));

  b.paintRect(0, hy, Wd, 6, "tarmac");
  b.paintRect(vx0, 0, 3, Hd, "tarmac");
  b.paintRect(vx1, 0, 3, Hd, "tarmac");

  for (let y = 0; y < Hd; y++) {
    for (let x = 0; x < Wd; x++) {
      if (b.groundMat[b.idx(x, y)] === "tarmac") continue;
      const nearRoad = [[1, 0], [-1, 0], [0, 1], [0, -1]].some(
        ([dx, dy]) => b.inb(x + dx!, y + dy!) && b.groundMat[b.idx(x + dx!, y + dy!)] === "tarmac",
      );
      if (nearRoad) b.paintCell(x, y, "slab");
    }
  }

  const spawn: Pt = { x: 2, y: hy + 2 };
  const must: Pt[] = [
    { x: Wd - 3, y: hy + 2 },
    { x: vx0 + 2, y: 2 },
    { x: vx1 + 2, y: Hd - 3 },
  ];
  b.markKeep(1, hy + 2, Wd - 2, 1);
  b.markKeep(vx0 + 2, 1, 1, Hd - 2);
  b.markKeep(vx1 + 2, 1, 1, Hd - 2);

  const topFootY = hy - 2;
  const botTopY = hy + 7;
  const botFootY = Hd - 2;

  // ── [상단 서쪽 블록 U1] 붕괴된 고층 시가 & 응급 의무소 (챔퍼 구멍 없는 직사각형 슬래브!)
  b.paintRect(2, 2, vx0 - 3, topFootY - 1, "slab");
  b.packBuildingRow(["wl-husk-h", "wl-husk-tall", "wl-husk-a"], 2, vx0 - 2, topFootY, spawn, must, areas, [1, 1], "slab");
  if (topFootY - 8 >= 5) {
    b.packBuildingRow(["wl-f18-bld-scrap-clinic", "wl-husk-e"], 2, vx0 - 2, 6, spawn, must, areas, [1, 1], "slab");
  }
  b.scatterPropsInBox(
    ["wl-f18-prop-cart-barricade", "wl-rubble-pile", "wl-w12-burn-barrel-camp"],
    3,
    2,
    2,
    vx0 - 2,
    Math.max(4, topFootY - 7),
    spawn,
    must,
    1,
  );
  areas.push({ name: "붕괴된 고층 시가 블록", x: 2, y: 2, w: vx0 - 3, h: topFootY - 1, tag: "ruined-downtown" });

  // ── [상단 중앙 블록 U2] 하이웨이 레트로 다이너 & 고철 살룬 트럭스톱
  const u2x0 = vx0 + 4;
  const u2x1 = vx1 - 2;
  b.paintRect(u2x0, 2, u2x1 - u2x0 + 1, topFootY - 1, "slab");
  const pumpRowFootY = Math.max(7, topFootY - 4);
  b.markKeep(u2x0, pumpRowFootY + 1, u2x1 - u2x0 + 1, 1);
  b.packBuildingRow(
    ["wl-f18-bld-rust-diner", "wl-f18-bld-scavenger-saloon", "wl-f18-bld-radio-shack"],
    u2x0,
    u2x1,
    pumpRowFootY,
    spawn,
    must,
    areas,
    [1, 1],
    "slab",
  );
  b.stampFirst(["wl-w12-fuel-tank-skid"], [{ x: u2x0 + 1, y: topFootY - 2 }], spawn, must, { role: "prop" });
  b.stampFirst(["wl-f18-veh-scrap-chopper"], [{ x: u2x0 + 6, y: topFootY - 1 }], spawn, must, { role: "prop" });
  b.stampFirst(["wl-f18-prop-jerrycan-fuel-pallet"], [{ x: u2x1 - 3, y: topFootY - 1 }], spawn, must, { role: "prop" });
  areas.push({ name: "하이웨이 다이너·살룬 트럭스톱", x: u2x0, y: 2, w: u2x1 - u2x0 + 1, h: topFootY - 1, tag: "gas-truckstop" });

  // ── [상단 동쪽 블록 U3] 끊어진 고속도로 고가 교각 & 대형 광고판 폐허 교차점
  const u3x0 = vx1 + 4;
  const u3x1 = Wd - 2;
  b.paintDustAutotilePatch(u3x0 + 1, 2, Math.max(4, u3x1 - u3x0 - 1), Math.max(4, topFootY - 2), "gravel", true);
  b.stampFirst(["wl-f18-str-overpass-ruin"], [{ x: u3x0 + 1, y: topFootY - 4 }, { x: u3x0, y: topFootY - 4 }], spawn, must, {
    role: "building",
  });
  b.stampFirst(["wl-f18-str-ruined-billboard"], [{ x: u3x0 + 1, y: 2 }, { x: u3x1 - 6, y: 2 }], spawn, must, {
    role: "prop",
  });
  b.stampFirst(["wl-f18-prop-crow-nest-lookout"], [{ x: u3x1 - 3, y: topFootY - 5 }, { x: u3x1 - 3, y: 3 }], spawn, must, {
    role: "building",
  });
  areas.push({ name: "붕괴된 고가도로 교각 구역", x: u3x0, y: 2, w: u3x1 - u3x0 + 1, h: topFootY - 1, tag: "overpass-ruin" });

  // ── [하단 서쪽 블록 L1] 개방형 게이트하우스 고철 크레인·압축기 기지 (4면 마감 직결 슬래브!)
  const l1x0 = 2;
  const l1x1 = vx0 - 2;
  if (botFootY - botTopY >= 8 && l1x1 - l1x0 >= 9) {
    const gateRoadX = l1x0 + Math.floor((l1x1 - l1x0) / 2);
    const wallFootY = botTopY + 3;
    b.paintRect(l1x0 + 1, botTopY, l1x1 - l1x0 - 1, botFootY - botTopY, "slab");
    b.paintRect(gateRoadX, botTopY, 2, botFootY - botTopY + 1, "slab");
    b.markKeep(gateRoadX, hy + 5, 2, 7);
    b.markKeep(gateRoadX, botFootY - 2, 2, 4);

    b.stampOpenScrapGatehouse(gateRoadX, wallFootY, spawn, must, areas, "고철 기지 정문 게이트하우스");
    b.buildHorizontalWall(l1x0, l1x1, wallFootY, [{ x0: gateRoadX - 2, x1: gateRoadX + 3 }], spawn, must, false);
    b.buildHorizontalWall(l1x0, l1x1, botFootY, [{ x0: gateRoadX, x1: gateRoadX + 1 }], spawn, must, false);
    b.buildVerticalWall(l1x0, wallFootY + 1, botFootY - 2, [], spawn, must);
    b.buildVerticalWall(l1x1, wallFootY + 1, botFootY - 2, [], spawn, must);

    b.stampFirst(["wl-f18-prop-salvage-gantry-crane"], [{ x: l1x0 + 1, y: botFootY - 6 }], spawn, must, { role: "prop" });
    b.stampFirst(["wl-f18-prop-scrap-baler-press"], [{ x: l1x1 - 3, y: botFootY - 5 }], spawn, must, { role: "prop" });
    b.stampFirst(["wl-w12-salvage-market-stall"], [{ x: l1x0 + 1, y: wallFootY + 1 }], spawn, must, { role: "prop" });
    areas.push({
      name: "갠트리 크레인 고철 기지",
      x: l1x0,
      y: botTopY,
      w: l1x1 - l1x0 + 1,
      h: botFootY - botTopY + 1,
      tag: "salvage-yard",
      door: { x: gateRoadX, y: wallFootY },
    });
  }

  // ── [하단 중앙 블록 L2] 볼트 방폭 입구 · 태양광 변전소 · 검문 게이트 구획 (직결 슬래브!)
  const l2x0 = vx0 + 4;
  const l2x1 = vx1 - 2;
  if (botFootY - botTopY >= 7 && l2x1 - l2x0 >= 10) {
    b.paintRect(l2x0, botTopY, l2x1 - l2x0 + 1, botFootY - botTopY + 1, "slab");
    b.packBuildingRow(
      ["wl-f18-bld-vault-blast-entry", "wl-f18-bld-solar-power-shed", "wl-f18-bld-armory-container"],
      l2x0,
      l2x1,
      botFootY - 1,
      spawn,
      must,
      areas,
      [1, 1],
      "slab",
    );
    b.stampFirst(["wl-f18-str-rad-checkpoint-gate"], [{ x: l2x0 + 1, y: botTopY + 1 }], spawn, must, { role: "prop" });
    b.stampFirst(["wl-f18-prop-emp-coil-pylon"], [{ x: l2x1 - 2, y: botTopY + 1 }], spawn, must, { role: "prop" });
    areas.push({ name: "하이웨이 볼트·변전 구획", x: l2x0, y: botTopY, w: l2x1 - l2x0 + 1, h: botFootY - botTopY + 1, tag: "bunker-power" });
  }

  // ── [하단 동쪽 블록 L3] 47-blob 방사능 슬러지 분화구 & 변이체 군락
  const l3x0 = vx1 + 4;
  const l3x1 = Wd - 2;
  if (botFootY - botTopY >= 7 && l3x1 - l3x0 >= 8) {
    b.buildToxicHazardZone(
      l3x0 + 1,
      botTopY + 1,
      l3x1 - l3x0 - 1,
      Math.min(10, botFootY - botTopY - 1),
      spawn,
      must,
      areas,
      "독성 슬러지 분화구·변이 군락",
    );
    b.stampFirst(["wl-f18-prop-raider-skull-totem"], [{ x: l3x0 + 1, y: botTopY + 1 }], spawn, must, { role: "prop" });
    b.stampFirst(["wl-f18-prop-dead-joshua-tree"], [{ x: l3x1 - 3, y: botFootY - 3 }], spawn, must, { role: "prop" });
  }

  // ── 스크랩 하이웨이 차선 위 차량(모든 바퀴 100% 타르막 차선 안착!)
  b.stampFirst(["wl-f18-veh-war-rig-tractor", "wl-w12-armored-rig-truck"], [{ x: 4, y: hy - 1 }, { x: 4, y: hy }], spawn, must, {
    role: "prop",
  });
  b.stampFirst(["wl-f18-veh-burned-sedan-hulk"], [{ x: vx1 - 6, y: hy }, { x: Wd - 7, y: hy }], spawn, must, {
    role: "prop",
  });
  b.stampFirst(["wl-f18-veh-schoolbus-shelter"], [{ x: u2x0 + 4, y: hy + 3 }], spawn, must, { role: "prop" });
  b.stampFirst(["wl-f18-veh-water-tanker-trailer"], [{ x: vx1 + 5, y: hy + 3 }], spawn, must, { role: "prop" });
  b.stampFirst(["wl-f18-str-sandbag-mg-nest"], [{ x: vx0 - 5, y: hy + 3 }], spawn, must, { role: "wall" });
  b.stampFirst(["wl-f18-str-jersey-barrier-h"], [{ x: Wd - 7, y: hy + 3 }], spawn, must, { role: "wall" });
  b.stampFirst(["wl-f18-str-jersey-barrier-v", "wl-car-rust-v"], [{ x: vx1, y: botTopY + 3 }, { x: vx0, y: 5 }], spawn, must, {
    role: "prop",
  });

  b.resolveAutotilesInRect();
  areas.push({ name: "스크랩 하이웨이 폐허 구역", x: 0, y: 0, w: Wd, h: Hd, tag: "ruined-city" });
  return { areas, spawn, must };
}

// ─────────────────────────────────────────────────────────────────────────────
// 4. bunker — 지하 볼트 방공호 멀티룸 실내 (composeWastelandBunkerInterior, 28×22+)
//    100% 0 mod 4 무절단 wl-f18-in-vault-steel-wall / wl-f18-in-cracked-bunker-wall +
//    크라이오/메인프레임실 · 수술/제염/화학실 · 식당/침상/식량고 · 핵융합 코어/수경재배/무기고
// ─────────────────────────────────────────────────────────────────────────────
export function composeWastelandBunkerInterior(
  map: GameMap,
  tileset: TilesetDef,
  seed = 1,
): WlComposeResult {
  const b = new Board(map, tileset, seed + 24709);
  const total = map.width * map.height;
  for (let i = 0; i < total; i++) {
    setLayerTileAt(map, 1, i, -1);
    setLayerTileAt(map, 2, i, -1);
    setLayerTileAt(map, 3, i, -1);
    setLayerTileAt(map, 4, i, -1);
  }

  const { w: Wd, h: Hd } = b;
  const areas: WlArea[] = [];

  // 좌·우 날개 폭을 정확히 4의 배수(0 mod 4: 기본 28칸 맵에서 각 12칸 = 4×3 벽 3개!)로 고정한다.
  const wingBays = Math.max(2, Math.floor((Wd - 4) / 8));
  const wingW = wingBays * 4;
  const spineW = 2;
  const usedW = 1 + wingW + spineW + wingW + 1;
  const leftMargin = Math.max(1, Math.floor((Wd - usedW) / 2) + 1);

  const lx0 = leftMargin;
  const lx1 = lx0 + wingW - 1;
  const sx0 = lx1 + 1; // 2칸 폭 중앙 격벽/에어록 코어 (sx0 .. sx0+1)
  const rx0 = sx0 + spineW;
  const rx1 = rx0 + wingW - 1;

  const topWallY = 1; // y = 1..3 (3칸 높이 북쪽 내벽)
  const upperFloorY0 = topWallY + 3; // y = 4
  const midWallY = Math.max(upperFloorY0 + 6, Math.floor(Hd * 0.5)); // 28×22 에서 y = 11..13
  const upperFloorY1 = midWallY - 1; // y = 10
  const lowerFloorY0 = midWallY + 3; // y = 14
  const lowerFloorY1 = Hd - 2; // y = 20

  // 전체 리놀륨 바닥 칠한 뒤 외곽 상단 테두리는 불투명 tarmac, 좌/우/중앙/하단 격벽은 세로 강철 격벽 + 무밸브 방폭 실로 마감
  b.fillAllGround("bunker");
  b.paintRect(0, 0, lx0, Hd, "tarmac");
  b.paintRect(rx1 + 1, 0, Wd - (rx1 + 1), Hd, "tarmac");
  b.paintRect(sx0, 0, spineW, Hd, "tarmac");
  b.carveVoidRect(0, 0, Wd, 1, false);
  b.carveVoidRect(0, Hd - 1, Wd, 1, true);

  // 남쪽 중앙 에어록 진입구 개방 + 상·하단 좌우 방 연결 통로 개방 + 철판 그레이팅 데크
  const upperCrossY = Math.max(upperFloorY0 + 3, upperFloorY1 - 2); // y = 8..9 (2칸 높이)
  const lowerCrossY = Math.max(lowerFloorY0 + 3, lowerFloorY1 - 2); // y = 18..19 (2칸 높이)
  b.openFloorRect(sx0, upperCrossY, spineW, 2, "gratingDeck");
  b.openFloorRect(sx0, lowerCrossY, spineW, Hd - lowerCrossY, "gratingDeck");

  // 중단 가로 격벽(y = midWallY..midWallY+2):
  // 각 날개에서 바깥쪽 (wingBays - 1)개 베이는 온전한 4×3 내벽(0 mod 4)으로 채우고,
  // 안쪽 4칸 전체((9..12, 11..13) 및 (15..18, 11..13))를 그레이팅 통로로 개방해 보행 바닥 위의 무벽 허공 돌출을 원천 제거!
  const midWallBays = Math.max(1, wingBays - 1);
  const leftDoorX = lx0 + midWallBays * 4; // 4칸 폭 통로 (leftDoorX .. leftDoorX+3 = 9..12)
  const rightDoorX = rx0; // 4칸 폭 통로 (rightDoorX .. rightDoorX+3 = 15..18)
  b.paintRect(leftDoorX, midWallY, 4, 3, "gratingDeck");
  b.paintRect(rightDoorX, midWallY, 4, 3, "gratingDeck");

  // 제염 샤워 및 핵융합 코어 구획 철판 그레이팅 데크 인셋
  b.paintRect(rx1 - 3, upperFloorY0, 4, 3, "gratingDeck");
  b.paintRect(rx0 + 4, lowerFloorY0, Math.max(4, wingW - 4), lowerFloorY1 - lowerFloorY0 + 1, "gratingDeck");

  const spawn: Pt = { x: sx0, y: lowerFloorY1 };
  const must: Pt[] = [
    { x: lx0 + 4, y: upperCrossY },
    { x: rx0 + 4, y: upperCrossY },
    { x: lx0 + 4, y: lowerCrossY - 1 },
    { x: rx0 + 2, y: lowerCrossY - 1 },
  ];
  b.markKeep(sx0, lowerCrossY, spineW, Hd - lowerCrossY);
  b.markKeep(lx0 + 4, upperCrossY, rx0 - lx0 + 2, 2);
  b.markKeep(leftDoorX, midWallY - 1, 4, 5);
  b.markKeep(rightDoorX, midWallY - 1, 4, 5);
  b.markKeep(lx1 - 1, lowerCrossY, spineW + 4, 2);
  b.markKeep(lx0 + 1, lowerFloorY0 + 3, wingW - 1, 1);
  b.markKeep(rx0 + 1, lowerFloorY0 + 3, wingW - 1, 1);

  // ── 100% 0 mod 4 무절단 4×3 내벽 스탬핑 (우하단 격벽은 강철 내벽 + 균열 콘크리트 내벽 이종 조합!)
  b.stampIntact4x3WallRun("wl-f18-in-vault-steel-wall", lx0, topWallY, wingBays, spawn, must);
  b.stampIntact4x3WallRun("wl-f18-in-vault-steel-wall", rx0, topWallY, wingBays, spawn, must);
  b.stampIntact4x3WallRun("wl-f18-in-vault-steel-wall", lx0, midWallY, midWallBays, spawn, must);
  if (midWallBays >= 2) {
    b.stampIntact4x3WallRun("wl-f18-in-vault-steel-wall", rightDoorX + 4, midWallY, midWallBays - 1, spawn, must);
    b.stampIntact4x3WallRun("wl-f18-in-cracked-bunker-wall", rightDoorX + 4 + (midWallBays - 1) * 4, midWallY, 1, spawn, must);
  } else {
    b.stampIntact4x3WallRun("wl-f18-in-cracked-bunker-wall", rightDoorX + 4, midWallY, midWallBays, spawn, must);
  }

  // 좌·우 외벽 및 중앙 척추 수직 강철 격벽 스탬프 (불투명 tarmac 바탕 위 solid 수직 격벽!)
  b.buildVerticalWall(lx0 - 1, 1, Hd - 2, [], spawn, must);
  b.buildVerticalWall(rx1 + 1, 1, Hd - 2, [], spawn, must);
  b.buildVerticalWall(sx0, 1, lowerCrossY - 1, [{ y0: upperCrossY, y1: upperCrossY + 1 }], spawn, must);
  b.buildVerticalWall(sx0 + 1, 1, lowerCrossY - 1, [{ y0: upperCrossY, y1: upperCrossY + 1 }], spawn, must);

  // 벽걸이 표지판·환기팬·구급함 부착 (환기팬은 dy=0..1 상단 벽면에 장착해 하단 걸레받이 침범 0!)
  b.mountOnWall("wl-f18-in-wall-exhaust-fan", lx0 + 1, topWallY);
  b.mountOnWall("wl-f18-in-wall-vault-sign", lx0 + 5, topWallY + 1);
  b.mountOnWall("wl-f18-in-medkit-wall-cabinet", rx0 + 5, topWallY + 1);
  b.mountOnWall("wl-f18-in-wall-vault-sign", lx0 + 1, midWallY + 1);
  b.mountOnWall("wl-f18-in-wall-exhaust-fan", rightDoorX + 5, midWallY);

  // ── [좌상단 방 NW] 크라이오 냉동수면 & 메인프레임 지휘실
  b.stampFirst(["wl-f18-in-cryo-stasis-pod"], [{ x: lx0 + 1, y: upperFloorY0 }], spawn, must, {
    role: "prop",
    minSameGap: 1,
  });
  b.stampFirst(["wl-f18-in-cryo-stasis-pod"], [{ x: lx0 + 4, y: upperFloorY0 }], spawn, must, {
    role: "prop",
    minSameGap: 1,
  });
  b.stampFirst(["wl-f18-in-crt-mainframe-bank"], [{ x: lx1 - 4, y: upperFloorY0 }], spawn, must, { role: "prop" });
  b.stampFirst(["wl-f18-in-ham-radio-desk"], [{ x: lx0 + 1, y: upperFloorY1 - 2 }], spawn, must, { role: "prop" });
  areas.push({
    name: "크라이오 냉동수면·메인프레임실",
    x: lx0,
    y: upperFloorY0,
    w: wingW,
    h: upperFloorY1 - upperFloorY0 + 1,
    tag: "bunker-cryo-command",
    door: { x: leftDoorX, y: midWallY },
  });

  // ── [우상단 방 NE] 응급 외과 의무실 · 화학 실험실 · 방사능 제염 부스
  b.stampFirst(["wl-f18-in-chem-lab-bench"], [{ x: rx0 + 1, y: upperFloorY0 }], spawn, must, { role: "prop" });
  b.stampFirst(["wl-f18-in-decon-rad-shower"], [{ x: rx1 - 3, y: upperFloorY0 }], spawn, must, { role: "prop" });
  b.stampFirst(["wl-f18-in-field-surgery-table"], [{ x: rx1 - 4, y: upperFloorY1 - 3 }], spawn, must, { role: "prop" });
  areas.push({
    name: "응급 의무·제염·화학실",
    x: rx0,
    y: upperFloorY0,
    w: wingW,
    h: upperFloorY1 - upperFloorY0 + 1,
    tag: "bunker-medbay-lab",
    door: { x: rightDoorX, y: midWallY },
  });

  // ── [좌하단 방 SW] 방공호 식당 · 2층 침상 숙소 · 비상식량/정수실
  b.stampFirst(["wl-f18-in-rust-bunk-bed"], [{ x: lx0 + 1, y: lowerFloorY0 }], spawn, must, { role: "prop" });
  b.stampFirst(["wl-f18-in-ration-tin-rack"], [{ x: lx0 + 5, y: lowerFloorY0 }], spawn, must, { role: "prop" });
  b.stampFirst(["wl-f18-in-mess-galley-table"], [{ x: lx0 + 1, y: lowerFloorY1 - 2 }], spawn, must, { role: "prop" });
  b.stampFirst(["wl-f18-in-water-purifier-vat"], [{ x: lx0 + 6, y: lowerFloorY1 - 2 }], spawn, must, { role: "prop" });
  areas.push({
    name: "방공호 식당·침상 생활관",
    x: lx0,
    y: lowerFloorY0,
    w: wingW,
    h: lowerFloorY1 - lowerFloorY0 + 1,
    tag: "bunker-mess-quarters",
    door: { x: sx0, y: lowerCrossY },
  });

  // ── [우하단 방 SE] 핵융합 코어 발전실 · 인공조명 수경재배 · 철망 무기고
  b.stampFirst(["wl-f18-in-fusion-core-generator"], [{ x: rx1 - 4, y: lowerFloorY0 }], spawn, must, { role: "prop" });
  b.stampFirst(["wl-f18-in-hydro-grow-shelf"], [{ x: rx0 + 4, y: lowerFloorY1 - 2 }], spawn, must, { role: "prop" });
  b.stampFirst(["wl-f18-in-armory-cage-locker"], [{ x: rx1 - 3, y: lowerFloorY1 - 2 }], spawn, must, { role: "prop" });
  areas.push({
    name: "핵융합 코어 발전·수경·무기고",
    x: rx0,
    y: lowerFloorY0,
    w: wingW,
    h: lowerFloorY1 - lowerFloorY0 + 1,
    tag: "bunker-reactor-armory",
    door: { x: sx0 + 1, y: lowerCrossY },
  });

  const counts = new Map<string, number>();
  for (const p of b.placed) {
    const short = p.id.replace(/^wl-/, "");
    counts.set(short, (counts.get(short) ?? 0) + 1);
  }
  const top = [...counts.entries()]
    .sort((a, c) => c[1] - a[1])
    .slice(0, 8)
    .map(([id, n]) => `${id}×${n}`)
    .join(", ");

  return {
    kind: "settlement",
    seed,
    placed: b.placed,
    areas,
    spawn,
    skipped: b.skipped,
    summary: `볼트 지하 방공호 실내 ${map.width}×${map.height} (seed ${seed}) — 구역 ${areas.length}곳 · 기물 ${b.placed.length}개(${top})`,
  };
}

/** 맵 한 장을 짠다. 땅·2층·3층·4층을 덮어쓴다(이벤트는 건드리지 않는다). tileset 은 번들 wasteland_ruins 사본. */
export function composeWastelandMap(map: GameMap, tileset: TilesetDef, kind: WastelandKind, seed: number): WlComposeResult {
  const b = new Board(map, tileset, seed + (kind === "settlement" ? 0 : kind === "ruined-city" ? 7919 : 15887));
  const total = map.width * map.height;
  for (let i = 0; i < total; i++) {
    setLayerTileAt(map, 1, i, -1);
    setLayerTileAt(map, 2, i, -1);
    setLayerTileAt(map, 3, i, -1);
    setLayerTileAt(map, 4, i, -1);
  }

  const out =
    kind === "settlement"
      ? composeSettlement(b)
      : kind === "ruined-city"
        ? composeRuinedCity(b)
        : composeShanty(b);

  fillRemainingPockets(b, kind, out.spawn, out.must);
  sprinkleSubtleRoadCracks(b);

  const counts = new Map<string, number>();
  for (const p of b.placed) {
    const short = p.id.replace(/^wl-/, "");
    counts.set(short, (counts.get(short) ?? 0) + 1);
  }
  const top = [...counts.entries()]
    .sort((a, c) => c[1] - a[1])
    .slice(0, 8)
    .map(([id, n]) => `${id}×${n}`)
    .join(", ");

  return {
    kind,
    seed,
    placed: b.placed,
    areas: out.areas,
    spawn: out.spawn,
    skipped: b.skipped,
    summary: `${WASTELAND_KIND_KO[kind]} ${map.width}×${map.height} (seed ${seed}) — 구역 ${out.areas.length}곳 · 기물 ${b.placed.length}개(${top})`,
  };
}

/** 구역·건물을 맵 이름표로 남긴다(옛 wl-area 이름표는 지운다). */
export function labelWastelandAreas(map: GameMap, areas: readonly WlArea[]): string[] {
  map.locations = (map.locations ?? []).filter((l) => !(l.tags ?? []).includes("wl-area"));
  const lines: string[] = [];
  const seen = new Map<string, number>();
  for (const a of areas) {
    const n = (seen.get(a.name) ?? 0) + 1;
    seen.set(a.name, n);
    const name = n > 1 ? `${a.name} ${n}` : a.name;
    const note = a.door ? `문 (${a.door.x},${a.door.y}) · 문 앞 접근칸 (${a.door.x},${a.door.y + 1})` : "구역";
    const added = addMapLocation(map, {
      name,
      x: a.x,
      y: a.y,
      w: a.w,
      h: a.h,
      note,
      tags: ["wl-area", COMPOSED_LAYOUT_TAG, a.tag],
    });
    if (added.ok) lines.push(a.door ? `${name} 문 (${a.door.x},${a.door.y})` : name);
  }
  return lines;
}

/** 요청 글 → 종류 추정. */
export function wastelandKindFromText(text: string): WastelandKind {
  if (/좀비|폐허\s*(?:도시|거리|고속도로)|버려진\s*도시|하이웨이|ruined\s*city|highway|zombie/iu.test(text)) return "ruined-city";
  if (/황무지|판잣집|고철\s*마을|함석\s*요새|wasteland|shanty/iu.test(text)) return "shanty";
  return "settlement";
}
