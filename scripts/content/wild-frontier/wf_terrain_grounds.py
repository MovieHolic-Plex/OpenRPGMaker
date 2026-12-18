#!/usr/bin/env python3
"""Wild-Frontier 16-Region BoTW/TotK Ground Autotiles (60 Terrains) — Wave 4-5 Gold-Standard Pixel Craft.

Overhauls ALL 52 planned terrains + adds 8 iconic BoTW/TotK regional terrains (= 60 new 47-blob autotiles,
bringing `wild_frontier` to 94 total autotiles!) using genuine Wave 4-5 artisanal pixel algorithms:
  - ZERO diagonal zebra stripes on sand dunes (uses horizontal undulating Gerudo wind ripples!)
  - ZERO polka-dot grids on snow (uses horizontal pillowy Rito/Hebra wind-drift troughs & sunlit crests!)
  - ZERO stick-figure T's on rock/basalt/earth (uses periodic Voronoi polygonal stones & cellular cracks!)
  - Multi-hue cross-ramp painterly palettes locked 100% to `fable-city.json` (pv=0, av=0, #000000=0px)
  - Strict `verify_shared_seam_64` pass (exact 2px periodic collar, 16/16 distinct subcells, calm Oklab dL)

Added 8 iconic BoTW/TotK Regional Grounds:
  53. `faron-jungle-floor`  (피로네 열대 우림 바닥)
  54. `zonai-ruin-plaza`    (조나이 고대 밀림 석판)
  55. `sky-golden-grass`    (하늘섬 황금 초원 — TotK!)
  56. `sky-zonai-marble`    (하늘섬 백금 대리석 — TotK!)
  57. `satori-blossom-turf` (사토리 산 벚꽃 정령초원)
  58. `lanayru-wetland-mud` (라넬 습지대 진흙·갈대밭)
  59. `gerudo-alkali-salt`  (겔드 염전·백토 사막)
  60. `depths-gloom-floor`  (지저 심연 포자·독기 바닥 — TotK!)
"""
from __future__ import annotations

import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parents[2]
sys.path.insert(0, str(WORKSPACE / "harness" / "object-gen-v2"))

from objectgen_v2.palette import _rgb_to_oklab_l100, load_palette, verify_sprite  # noqa: E402
from objectgen_v2.terrain import (  # noqa: E402
    CANON_47,
    BasinRimSpec,
    Color,
    CurbRimSpec,
    canon_mask,
    synthesize_basin_47,
    synthesize_curb_47,
    synthesize_natural_ground_47,
    verify_shared_seam_64,
)

PALETTE_PATH = WORKSPACE / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
TILEDATA_WF = WORKSPACE / "tiledata" / "wild-frontier"
MASTERS_DIR = TILEDATA_WF / "masters64"
TERRAIN_DIR = TILEDATA_WF / "terrain"
QA_OUT_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "7b69465e48d4761c0bbd4dbbfd826f767c34d7e9bb339dcb181b7e18d3191651/"
    "antigravity-acp/brain/2bed9b9f-101f-4ec2-b9e7-b1d1e23752d4/scratch/wf_terrain_qa"
)
T = 16


def _load_ramps() -> dict[str, list[Color]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), 255) for c in cols]
        for name, cols in raw.items()
    }


R = _load_ramps()


def rc(name: str, idx: int) -> Color:
    ramp = R[name]
    return ramp[max(0, min(len(ramp) - 1, idx))]


def h2(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


def spx(arr: np.ndarray, x: int, y: int, col: Color) -> None:
    if 0 <= x < T and 0 <= y < T:
        arr[y, x] = col


@dataclass(frozen=True)
class TerrainSpec:
    slug: str
    at_id: str
    ko: str
    wave: str
    pattern: str
    edge: str  # "natural" | "curb" | "basin_nat" | "basin_ashlar"
    is_liquid: bool
    # 7 rich cross-ramp tones: dark_seam, mid_dark, base_a, base_b, mid_lit, hi, acc1, acc2
    c_dark: Color
    c_md: Color
    c_base: Color
    c_alt: Color
    c_ml: Color
    c_hi: Color
    c_acc1: Color
    c_acc2: Color
    rim_light: Color
    rim_mid: Color
    rim_dark: Color
    rim_extra: Color
    seed: int


SPECS: tuple[TerrainSpec, ...] = (
    # ======================== WAVE T1 (18 Core) ========================
    TerrainSpec(
        "tall-wild-grass", "wf-at-tall-grass", "키큰 야생초원", "T1", "meadow_painterly", "natural", False,
        rc("lawn", 1), rc("lawn", 2), rc("lawn", 3), rc("foliage", 4), rc("lawn", 4), rc("lawn", 5),
        rc("moss", 3), rc("foliage", 5),
        rc("lawn", 4), rc("lawn", 3), rc("lawn", 1), rc("lawn", 2), 201,
    ),
    TerrainSpec(
        "flower-meadow", "wf-at-flower-meadow", "꽃밭 초원", "T1", "flower_painterly", "natural", False,
        rc("lawn", 2), rc("lawn", 3), rc("lawn", 4), rc("foliage", 4), rc("lawn", 5), rc("foliage", 5),
        rc("yellow", 4), rc("pink", 4),
        rc("lawn", 5), rc("lawn", 3), rc("lawn", 2), rc("lawn", 2), 202,
    ),
    TerrainSpec(
        "golden-savanna", "wf-at-golden-savanna", "황금 사바나", "T1", "meadow_painterly", "natural", False,
        rc("straw", 1), rc("straw", 2), rc("straw", 3), rc("earth", 4), rc("straw", 4), rc("straw", 5),
        rc("yellow", 3), rc("moss", 3),
        rc("straw", 4), rc("straw", 3), rc("straw", 1), rc("straw", 2), 203,
    ),
    TerrainSpec(
        "deep-forest-floor", "wf-at-deep-forest", "짙은 숲바닥", "T1", "forest_painterly", "natural", False,
        rc("foliage", 1), rc("foliage", 2), rc("foliage", 3), rc("moss", 2), rc("foliage", 4), rc("moss", 3),
        rc("soil", 2), rc("midori", 3),
        rc("moss", 2), rc("foliage", 2), rc("foliage", 1), rc("foliage", 1), 204,
    ),
    TerrainSpec(
        "shallow-ford-water", "wf-at-shallow-ford", "얕은 여울물 (도하 가능)", "T1", "water_pebbles", "natural", True,
        rc("glass", 3), rc("glass", 4), rc("glass", 5), rc("teal", 4), rc("teal", 5), rc("glass", 6),
        rc("stone", 4), rc("cream", 3),
        rc("earth", 4), rc("earth", 3), rc("earth", 1), rc("glass", 3), 205,
    ),
    TerrainSpec(
        "deep-teal-lake", "wf-at-deep-lake", "심연 청록호수", "T1", "water_artisan", "basin_nat", True,
        rc("glass", 1), rc("glass", 2), rc("glass", 3), rc("tile", 3), rc("glass", 4), rc("glass", 5),
        rc("teal", 3), rc("glass", 6),
        rc("stone", 4), rc("stone", 3), rc("stone", 1), rc("glass", 1), 206,
    ),
    TerrainSpec(
        "frozen-lake-ice", "wf-at-frozen-lake", "얼음 빙판호수 (도하 가능)", "T1", "ice_artisan", "natural", False,
        rc("tile", 4), rc("tile", 5), rc("glass", 5), rc("tile", 6), rc("glass", 6), rc("coolwhite", 5),
        rc("coolwhite", 4), rc("white", 6),
        rc("coolwhite", 5), rc("tile", 5), rc("tile", 3), rc("tile", 4), 207,
    ),
    TerrainSpec(
        "limestone-gravel", "wf-at-limestone-gravel", "석회 자갈밭", "T1", "cobble_artisan", "natural", False,
        rc("stone", 3), rc("stone", 4), rc("stone", 5), rc("concrete", 5), rc("stone", 6), rc("cream", 4),
        rc("kinari", 3), rc("cream", 3),
        rc("stone", 6), rc("stone", 4), rc("stone", 2), rc("stone", 3), 208,
    ),
    TerrainSpec(
        "exposed-bedrock", "wf-at-exposed-bedrock", "노출 암반", "T1", "poly_stone", "natural", False,
        rc("pavement", 2), rc("pavement", 3), rc("pavement", 4), rc("concrete", 3), rc("pavement", 5), rc("stone", 5),
        rc("stone", 4), rc("concrete", 4),
        rc("pavement", 5), rc("pavement", 3), rc("pavement", 1), rc("pavement", 2), 209,
    ),
    TerrainSpec(
        "mountain-pebble-path", "wf-at-mountain-path", "산길 자갈길", "T1", "dirt_pebble_artisan", "natural", False,
        rc("earth", 1), rc("earth", 2), rc("earth", 3), rc("cha", 4), rc("earth", 4), rc("earth", 5),
        rc("stone", 4), rc("stone", 5),
        rc("earth", 4), rc("earth", 3), rc("earth", 1), rc("earth", 2), 210,
    ),
    TerrainSpec(
        "wagon-dirt-road", "wf-at-wagon-road", "마차바퀴 흙길", "T1", "wagon_artisan", "natural", False,
        rc("soil", 2), rc("earth", 1), rc("earth", 2), rc("earth", 3), rc("earth", 4), rc("earth", 5),
        rc("cedar", 4), rc("stone", 4),
        rc("earth", 4), rc("earth", 2), rc("soil", 2), rc("earth", 1), 211,
    ),
    TerrainSpec(
        "cracked-ancient-slabs", "wf-at-ancient-slabs", "부서진 고대석판", "T1", "ashlar_mossy", "curb", False,
        rc("flagstone", 2), rc("flagstone", 3), rc("flagstone", 4), rc("stone", 4), rc("flagstone", 5), rc("stone", 5),
        rc("moss", 3), rc("moss", 2),
        rc("flagstone", 5), rc("flagstone", 3), rc("flagstone", 1), rc("flagstone", 2), 212,
    ),
    TerrainSpec(
        "royal-paved-road", "wf-at-royal-road", "왕실 포장도로", "T1", "ashlar_artisan", "curb", False,
        rc("concrete", 3), rc("concrete", 4), rc("concrete", 5), rc("stone", 6), rc("concrete", 6), rc("cream", 5),
        rc("tile", 6), rc("cream", 4),
        rc("concrete", 6), rc("concrete", 4), rc("concrete", 2), rc("concrete", 3), 213,
    ),
    TerrainSpec(
        "red-maple-leaves", "wf-at-red-maple", "붉은 단풍낙엽", "T1", "leaf_painterly", "natural", False,
        rc("maple", 2), rc("red", 2), rc("red", 3), rc("aka", 4), rc("red", 4), rc("orange", 4),
        rc("maple", 4), rc("cha", 4),
        rc("red", 4), rc("red", 3), rc("maple", 2), rc("maple", 2), 214,
    ),
    TerrainSpec(
        "gold-maple-leaves", "wf-at-gold-maple", "황금 단풍낙엽", "T1", "leaf_painterly", "natural", False,
        rc("orange", 2), rc("orange", 3), rc("rooftile", 5), rc("orange", 4), rc("yellow", 3), rc("yellow", 4),
        rc("red", 4), rc("straw", 4),
        rc("yellow", 4), rc("orange", 3), rc("orange", 2), rc("orange", 2), 215,
    ),
    TerrainSpec(
        "pine-needle-floor", "wf-at-pine-needles", "침엽수 솔잎땅", "T1", "forest_painterly", "natural", False,
        rc("cha", 2), rc("cha", 3), rc("soil", 3), rc("earth", 2), rc("earth", 3), rc("cha", 5),
        rc("moss", 2), rc("earth", 4),
        rc("earth", 3), rc("soil", 3), rc("cha", 2), rc("cha", 2), 216,
    ),
    TerrainSpec(
        "sakura-petal-path", "wf-at-sakura-path", "벚꽃잎 흙길", "T1", "leaf_painterly", "natural", False,
        rc("earth", 2), rc("earth", 3), rc("earth", 4), rc("kinari", 2), rc("kinari", 3), rc("pink", 4),
        rc("pink", 5), rc("pink", 3),
        rc("pink", 4), rc("earth", 4), rc("earth", 2), rc("earth", 2), 217,
    ),
    TerrainSpec(
        "bamboo-moss-ground", "wf-at-bamboo-moss", "대나무 이끼땅", "T1", "forest_painterly", "natural", False,
        rc("midori", 2), rc("midori", 3), rc("midori", 4), rc("moss", 2), rc("moss", 3), rc("moss", 4),
        rc("straw", 3), rc("midori", 5),
        rc("moss", 4), rc("midori", 3), rc("midori", 2), rc("midori", 2), 218,
    ),

    # ======================== WAVE T2 (18 Extreme Biomes) ========================
    TerrainSpec(
        "wind-sand-dunes", "wf-at-sand-dunes", "물결 모래능선", "T2", "sand_ripples_artisan", "natural", False,
        rc("cha", 6), rc("cedar", 5), rc("cha", 7), rc("cedar", 6), rc("orange", 5), rc("rooftile", 6),
        rc("brick", 6), rc("aka", 6),
        rc("cedar", 6), rc("cedar", 4), rc("cha", 5), rc("cedar", 4), 219,
    ),
    TerrainSpec(
        "cracked-dry-earth", "wf-at-cracked-earth", "갈라진 건토", "T2", "cracked_voronoi", "natural", False,
        rc("cha", 2), rc("cha", 3), rc("cha", 4), rc("earth", 2), rc("cha", 5), rc("cedar", 4),
        rc("earth", 3), rc("cha", 2),
        rc("cha", 5), rc("cha", 4), rc("cha", 2), rc("cha", 2), 220,
    ),
    TerrainSpec(
        "red-canyon-gravel", "wf-at-canyon-gravel", "붉은 협곡자갈", "T2", "dirt_pebble_artisan", "natural", False,
        rc("aka", 2), rc("aka", 3), rc("aka", 4), rc("brick", 4), rc("aka", 5), rc("aka", 6),
        rc("cedar", 4), rc("brick", 5),
        rc("aka", 6), rc("aka", 4), rc("aka", 2), rc("aka", 3), 221,
    ),
    TerrainSpec(
        "oasis-lush-grass", "wf-at-oasis-grass", "오아시스 풀", "T2", "meadow_painterly", "natural", False,
        rc("green", 2), rc("foliage", 3), rc("green", 3), rc("lawn", 4), rc("green", 4), rc("foliage", 5),
        rc("teal", 4), rc("lawn", 5),
        rc("green", 4), rc("green", 3), rc("green", 2), rc("green", 2), 222,
    ),
    TerrainSpec(
        "cooled-basalt-crust", "wf-at-cooled-basalt", "식은 현무암", "T2", "poly_stone", "natural", False,
        rc("kuro", 1), rc("asphalt", 1), rc("asphalt", 2), rc("kuro", 2), rc("asphalt", 3), rc("asphalt", 4),
        rc("steel", 3), rc("tarmac", 3),
        rc("asphalt", 4), rc("asphalt", 2), rc("kuro", 1), rc("kuro", 1), 223,
    ),
    TerrainSpec(
        "ember-volcanic-ash", "wf-at-ember-ash", "불씨 화산재", "T2", "cracked_glow", "natural", False,
        rc("kuro", 1), rc("asphalt", 1), rc("asphalt", 2), rc("kuro", 2), rc("asphalt", 3), rc("asphalt", 4),
        rc("red", 3), rc("orange", 3),
        rc("asphalt", 4), rc("asphalt", 2), rc("kuro", 1), rc("kuro", 1), 224,
    ),
    TerrainSpec(
        "sulfur-rock-crust", "wf-at-sulfur-rock", "유황 암반", "T2", "poly_stone", "natural", False,
        rc("straw", 1), rc("straw", 2), rc("straw", 3), rc("flagstone", 3), rc("yellow", 3), rc("straw", 4),
        rc("yellow", 4), rc("moss", 3),
        rc("straw", 4), rc("straw", 3), rc("straw", 1), rc("straw", 2), 225,
    ),
    TerrainSpec(
        "malice-tainted-soil", "wf-at-malice-soil", "원념 오염토", "T2", "cracked_glow", "natural", False,
        rc("ink", 0), rc("ink", 1), rc("ink", 2), rc("brick", 1), rc("soil", 1), rc("pink", 1),
        rc("pink", 2), rc("red", 2),
        rc("pink", 2), rc("brick", 1), rc("ink", 1), rc("ink", 0), 226,
    ),
    TerrainSpec(
        "deep-snow-drift", "wf-at-deep-snow", "깊은 눈밭", "T2", "snow_drift_artisan", "natural", False,
        rc("tile", 6), rc("coolwhite", 3), rc("coolwhite", 4), rc("white", 4), rc("coolwhite", 5), rc("white", 6),
        rc("white", 3), rc("glass", 6),
        rc("white", 6), rc("coolwhite", 4), rc("coolwhite", 2), rc("coolwhite", 3), 227,
    ),
    TerrainSpec(
        "snow-footpath", "wf-at-snow-path", "발자국 눈길", "T2", "snow_path_artisan", "natural", False,
        rc("tile", 5), rc("coolwhite", 2), rc("coolwhite", 3), rc("white", 3), rc("coolwhite", 4), rc("coolwhite", 5),
        rc("stone", 4), rc("tile", 6),
        rc("coolwhite", 5), rc("coolwhite", 3), rc("tile", 4), rc("coolwhite", 2), 228,
    ),
    TerrainSpec(
        "snowy-rock-ridge", "wf-at-snowy-rock", "눈덮인 암반", "T2", "poly_stone", "natural", False,
        rc("kawara", 4), rc("kawara", 5), rc("kawara", 6), rc("tile", 5), rc("coolwhite", 3), rc("coolwhite", 4),
        rc("coolwhite", 5), rc("tile", 6),
        rc("coolwhite", 4), rc("kawara", 5), rc("kawara", 3), rc("kawara", 4), 229,
    ),
    TerrainSpec(
        "glacier-blue-ice", "wf-at-glacier-ice", "빙하 청빙", "T2", "ice_artisan", "natural", False,
        rc("glass", 3), rc("glass", 4), rc("glass", 5), rc("blue", 5), rc("glass", 6), rc("coolwhite", 5),
        rc("tile", 6), rc("white", 6),
        rc("glass", 6), rc("glass", 5), rc("glass", 3), rc("glass", 4), 230,
    ),
    TerrainSpec(
        "tundra-lichen-moss", "wf-at-tundra-moss", "툰드라 이끼", "T2", "forest_painterly", "natural", False,
        rc("midori", 3), rc("midori", 4), rc("midori", 5), rc("flagstone", 4), rc("midori", 6), rc("ibushi", 6),
        rc("coolwhite", 3), rc("moss", 4),
        rc("midori", 6), rc("midori", 4), rc("midori", 3), rc("midori", 3), 231,
    ),
    TerrainSpec(
        "coral-reef-sea", "wf-at-coral-sea", "산호초 바다", "T2", "water_coral", "basin_nat", True,
        rc("teal", 2), rc("teal", 3), rc("teal", 4), rc("glass", 4), rc("teal", 5), rc("glass", 6),
        rc("pink", 4), rc("orange", 4),
        rc("straw", 4), rc("straw", 3), rc("earth", 2), rc("teal", 2), 232,
    ),
    TerrainSpec(
        "surf-foam-shore", "wf-at-surf-shore", "파도거품 해변", "T2", "water_surf", "basin_nat", True,
        rc("glass", 3), rc("glass", 4), rc("glass", 5), rc("teal", 4), rc("glass", 6), rc("white", 6),
        rc("teal", 5), rc("coolwhite", 5),
        rc("straw", 5), rc("straw", 4), rc("cedar", 4), rc("glass", 3), 233,
    ),
    TerrainSpec(
        "coastal-sand-path", "wf-at-coastal-path", "해안 모래길", "T2", "sand_ripples_artisan", "natural", False,
        rc("straw", 3), rc("straw", 4), rc("cream", 4), rc("straw", 5), rc("cream", 5), rc("cream", 6),
        rc("earth", 4), rc("cream", 3),
        rc("cream", 5), rc("straw", 4), rc("straw", 3), rc("straw", 3), 234,
    ),
    TerrainSpec(
        "dirt-grass-scrub", "wf-at-scrub-heath", "흙+풀 황야", "T2", "dirt_pebble_artisan", "natural", False,
        rc("earth", 2), rc("earth", 3), rc("earth", 4), rc("moss", 3), rc("straw", 3), rc("moss", 4),
        rc("lawn", 3), rc("straw", 4),
        rc("earth", 4), rc("earth", 3), rc("earth", 2), rc("earth", 2), 235,
    ),
    TerrainSpec(
        "alpine-meadow-grass", "wf-at-alpine-grass", "고산 풀밭", "T2", "meadow_painterly", "natural", False,
        rc("midori", 3), rc("midori", 4), rc("midori", 5), rc("lawn", 4), rc("midori", 6), rc("moss", 4),
        rc("coolwhite", 4), rc("midori", 7),
        rc("midori", 6), rc("midori", 4), rc("midori", 3), rc("midori", 3), 236,
    ),

    # ======================== WAVE T3 (16 Living / Water / Ruins / Civic) ========================
    TerrainSpec(
        "marsh-moss-grass", "wf-at-marsh-grass", "습지 이끼풀", "T3", "forest_painterly", "natural", False,
        rc("moss", 1), rc("moss", 2), rc("moss", 3), rc("midori", 3), rc("midori", 4), rc("moss", 4),
        rc("teal", 2), rc("foliage", 3),
        rc("moss", 4), rc("moss", 2), rc("moss", 1), rc("moss", 1), 237,
    ),
    TerrainSpec(
        "plowed-farmland", "wf-at-farmland", "밭고랑 경작지", "T3", "farmland_artisan", "natural", False,
        rc("soil", 1), rc("soil", 2), rc("soil", 3), rc("earth", 1), rc("earth", 2), rc("earth", 3),
        rc("wood", 3), rc("moss", 2),
        rc("earth", 3), rc("soil", 3), rc("soil", 1), rc("soil", 2), 238,
    ),
    TerrainSpec(
        "golden-wheat-field", "wf-at-wheat-field", "황금 밀밭", "T3", "wheat_artisan", "natural", False,
        rc("straw", 2), rc("yellow", 2), rc("yellow", 3), rc("straw", 3), rc("yellow", 4), rc("yellow", 5),
        rc("orange", 4), rc("straw", 4),
        rc("yellow", 4), rc("yellow", 3), rc("yellow", 2), rc("straw", 2), 239,
    ),
    TerrainSpec(
        "stable-hay-yard", "wf-at-hay-yard", "마구간 건초마당", "T3", "meadow_painterly", "natural", False,
        rc("earth", 2), rc("straw", 2), rc("straw", 3), rc("earth", 4), rc("straw", 4), rc("straw", 5),
        rc("yellow", 4), rc("earth", 3),
        rc("straw", 5), rc("straw", 3), rc("earth", 2), rc("straw", 2), 240,
    ),
    TerrainSpec(
        "emerald-hot-spring", "wf-at-hot-spring", "에메랄드 온천", "T3", "water_artisan", "basin_nat", True,
        rc("teal", 2), rc("teal", 3), rc("teal", 4), rc("green", 4), rc("teal", 5), rc("glass", 6),
        rc("white", 5), rc("green", 5),
        rc("stone", 4), rc("stone", 3), rc("stone", 1), rc("teal", 2), 241,
    ),
    TerrainSpec(
        "murky-swamp-water", "wf-at-swamp-water", "탁한 늪지물", "T3", "water_swamp", "basin_nat", True,
        rc("moss", 0), rc("moss", 1), rc("midori", 2), rc("foliage", 2), rc("moss", 2), rc("midori", 3),
        rc("moss", 3), rc("soil", 2),
        rc("soil", 3), rc("soil", 2), rc("soil", 0), rc("moss", 0), 242,
    ),
    TerrainSpec(
        "zora-glow-canal", "wf-at-zora-canal", "조라 발광수로", "T3", "water_glow", "basin_ashlar", True,
        rc("blue", 3), rc("glass", 4), rc("glass", 5), rc("blue", 5), rc("glass", 6), rc("white", 6),
        rc("teal", 5), rc("coolwhite", 5),
        rc("coolwhite", 5), rc("tile", 5), rc("tile", 3), rc("blue", 3), 243,
    ),
    TerrainSpec(
        "sheikah-blue-walkway", "wf-at-sheikah-walk", "시커 청석보도", "T3", "ashlar_inlay", "curb", False,
        rc("tile", 1), rc("tile", 2), rc("tile", 3), rc("kawara", 3), rc("tile", 4), rc("tile", 5),
        rc("glass", 5), rc("orange", 4),
        rc("tile", 5), rc("tile", 3), rc("tile", 1), rc("tile", 2), 244,
    ),
    TerrainSpec(
        "wooden-boardwalk", "wf-at-boardwalk", "나무 판자길", "T3", "wood_artisan", "curb", False,
        rc("wood", 3), rc("wood", 4), rc("cedar", 3), rc("wood", 5), rc("cedar", 4), rc("cedar", 5),
        rc("wood", 2), rc("floorwood", 3),
        rc("cedar", 5), rc("wood", 5), rc("wood", 2), rc("wood", 3), 245,
    ),
    TerrainSpec(
        "castle-brick-plaza", "wf-at-brick-plaza", "성하 벽돌광장", "T3", "brick_artisan", "curb", False,
        rc("stone", 3), rc("kinari", 2), rc("stone", 4), rc("kinari", 3), rc("stone", 5), rc("cream", 3),
        rc("stone", 6), rc("concrete", 5),
        rc("kinari", 3), rc("stone", 4), rc("stone", 2), rc("kinari", 1), 246,
    ),
    TerrainSpec(
        "fern-mushroom-shade", "wf-at-fern-shade", "고사리·버섯 음지", "T3", "forest_painterly", "natural", False,
        rc("foliage", 1), rc("foliage", 2), rc("moss", 2), rc("foliage", 3), rc("moss", 3), rc("midori", 4),
        rc("orange", 3), rc("teal", 4),
        rc("moss", 3), rc("foliage", 2), rc("foliage", 1), rc("foliage", 1), 247,
    ),
    TerrainSpec(
        "mossy-temple-marble", "wf-at-temple-marble", "이끼 신전대리석", "T3", "ashlar_mossy", "curb", False,
        rc("stone", 4), rc("concrete", 4), rc("stone", 5), rc("concrete", 5), rc("stone", 6), rc("concrete", 6),
        rc("moss", 3), rc("moss", 4),
        rc("stone", 6), rc("stone", 5), rc("stone", 3), rc("concrete", 4), 248,
    ),
    TerrainSpec(
        "golden-mosaic-floor", "wf-at-gold-mosaic", "황금 모자이크", "T3", "mosaic_artisan", "curb", False,
        rc("cream", 2), rc("cream", 3), rc("cream", 4), rc("straw", 4), rc("yellow", 4), rc("cream", 5),
        rc("yellow", 3), rc("stone", 6),
        rc("cream", 5), rc("cream", 3), rc("cream", 2), rc("cream", 2), 249,
    ),
    TerrainSpec(
        "ancient-altar-stone", "wf-at-altar-stone", "고대 제단석", "T3", "ashlar_inlay", "curb", False,
        rc("kawara", 4), rc("kawara", 5), rc("kawara", 6), rc("ibushi", 6), rc("ibushi", 7), rc("coolwhite", 4),
        rc("blue", 5), rc("cream", 4),
        rc("ibushi", 7), rc("kawara", 6), rc("kawara", 4), rc("kawara", 4), 250,
    ),
    TerrainSpec(
        "market-flagstone", "wf-at-market-stone", "시장 판석", "T3", "ashlar_artisan", "curb", False,
        rc("stone", 3), rc("stone", 4), rc("earth", 4), rc("kinari", 2), rc("stone", 5), rc("cream", 3),
        rc("kinari", 3), rc("earth", 3),
        rc("cream", 3), rc("stone", 4), rc("stone", 3), rc("stone", 3), 251,
    ),
    TerrainSpec(
        "timber-dock-deck", "wf-at-dock-deck", "목조 부두갑판", "T3", "wood_artisan", "curb", False,
        rc("floorwood", 2), rc("wood", 4), rc("cedar", 3), rc("floorwood", 3), rc("cedar", 4), rc("cedar", 5),
        rc("wood", 2), rc("earth", 3),
        rc("cedar", 5), rc("cedar", 3), rc("wood", 2), rc("floorwood", 2), 252,
    ),

    # ======================== NEW 8 ICONIC BoTW/TotK REGIONAL GROUNDS ========================
    TerrainSpec(
        "faron-jungle-floor", "wf-at-faron-jungle", "피로네 열대 우림 바닥", "T3", "forest_painterly", "natural", False,
        rc("green", 1), rc("foliage", 2), rc("green", 2), rc("foliage", 3), rc("green", 3), rc("foliage", 4),
        rc("teal", 3), rc("moss", 3),
        rc("green", 3), rc("foliage", 2), rc("green", 1), rc("foliage", 1), 253,
    ),
    TerrainSpec(
        "zonai-ruin-plaza", "wf-at-zonai-plaza", "조나이 고대 밀림 석판", "T3", "ashlar_inlay", "curb", False,
        rc("midori", 1), rc("midori", 2), rc("flagstone", 2), rc("midori", 3), rc("flagstone", 3), rc("midori", 4),
        rc("teal", 4), rc("moss", 3),
        rc("midori", 4), rc("flagstone", 2), rc("midori", 1), rc("midori", 1), 254,
    ),
    TerrainSpec(
        "sky-golden-grass", "wf-at-sky-grass", "하늘섬 황금 초원", "T3", "meadow_painterly", "natural", False,
        rc("orange", 2), rc("rooftile", 4), rc("yellow", 3), rc("orange", 4), rc("yellow", 4), rc("yellow", 5),
        rc("straw", 5), rc("orange", 5),
        rc("yellow", 4), rc("orange", 4), rc("orange", 2), rc("rooftile", 4), 255,
    ),
    TerrainSpec(
        "sky-zonai-marble", "wf-at-sky-marble", "하늘섬 백금 대리석", "T3", "ashlar_inlay", "curb", False,
        rc("stone", 5), rc("concrete", 5), rc("concrete", 6), rc("cream", 4), rc("white", 5), rc("cream", 5),
        rc("yellow", 4), rc("white", 6),
        rc("white", 6), rc("concrete", 5), rc("stone", 4), rc("concrete", 5), 256,
    ),
    TerrainSpec(
        "satori-blossom-turf", "wf-at-satori-turf", "사토리 산 벚꽃 정령초원", "T3", "flower_painterly", "natural", False,
        rc("midori", 3), rc("midori", 4), rc("green", 4), rc("midori", 5), rc("teal", 5), rc("green", 5),
        rc("pink", 4), rc("pink", 5),
        rc("midori", 5), rc("green", 4), rc("midori", 3), rc("midori", 3), 257,
    ),
    TerrainSpec(
        "lanayru-wetland-mud", "wf-at-lanayru-mud", "라넬 습지대 진흙·갈대밭", "T3", "dirt_pebble_artisan", "natural", False,
        rc("soil", 1), rc("soil", 2), rc("soil", 3), rc("earth", 1), rc("moss", 2), rc("earth", 2),
        rc("glass", 3), rc("moss", 3),
        rc("earth", 2), rc("soil", 2), rc("soil", 1), rc("soil", 1), 258,
    ),
    TerrainSpec(
        "gerudo-alkali-salt", "wf-at-alkali-salt", "겔드 염전·백토 사막", "T3", "cracked_voronoi", "natural", False,
        rc("stone", 5), rc("kinari", 3), rc("cream", 4), rc("kinari", 4), rc("concrete", 6), rc("cream", 5),
        rc("white", 5), rc("straw", 4),
        rc("cream", 5), rc("kinari", 4), rc("stone", 4), rc("kinari", 3), 259,
    ),
    TerrainSpec(
        "depths-gloom-floor", "wf-at-depths-gloom", "지저 심연 포자·독기 바닥", "T3", "cracked_glow", "natural", False,
        rc("ink", 0), rc("navy", 0), rc("navy", 1), rc("kawara", 1), rc("navy", 2), rc("kawara", 2),
        rc("pink", 2), rc("teal", 3),
        rc("kawara", 2), rc("navy", 1), rc("ink", 0), rc("navy", 0), 260,
    ),
)

assert len(SPECS) == 60, f"Expected 60 terrains, got {len(SPECS)}"


# ---------------------------------------------------------------------------
# Wave 4-5 Gold-Standard Artisanal Pattern Synthesizers
# ---------------------------------------------------------------------------

# Periodic 16x16 Voronoi stone/crack site generator (exact torus distance -> 0px seam discontinuity!)
def _torus_voronoi_map(seed: int, n_sites: int = 6) -> tuple[np.ndarray, np.ndarray]:
    sites = [
        ((i * 5 + (h2(i, 1, seed) % 4)) % 16, (i * 7 + (h2(1, i, seed) % 4)) % 16)
        for i in range(n_sites)
    ]
    owner = np.zeros((16, 16), dtype=np.int32)
    edge = np.zeros((16, 16), dtype=np.float32)
    for y in range(16):
        for x in range(16):
            d1, d2, best = 999.0, 999.0, 0
            for idx, (sx, sy) in enumerate(sites):
                dx = min(abs(x - sx), 16 - abs(x - sx))
                dy = min(abs(y - sy), 16 - abs(y - sy))
                dist = math.hypot(dx, dy)
                if dist < d1:
                    d2 = d1
                    d1 = dist
                    best = idx
                elif dist < d2:
                    d2 = dist
            owner[y, x] = best
            edge[y, x] = d2 - d1
    return owner, edge


# Layout variations shared across Wave 4-5 style horizontal ripple/drift/slab builders
RIPPLE_LAYOUTS = (
    (0, 0, 7, 10, (5, 7)), (1, 0, 6, 9, (10, 7)), (0, -1, 8, 5, (4, 6)), (-1, 0, 9, 7, (9, 8)),
    (0, 1, 5, 10, (10, 6)), (1, -1, 7, 6, (5, 8)), (-1, 1, 6, 8, (9, 7)), (0, 0, 9, 5, (4, 7)),
    (1, 0, 8, 10, (11, 7)), (0, -1, 5, 7, (6, 6)), (-1, 0, 7, 9, (10, 8)), (0, 1, 8, 6, (4, 8)),
    (1, 1, 6, 9, (8, 7)), (-1, -1, 9, 6, (5, 6)), (0, 0, 5, 8, (9, 6)), (1, -1, 10, 7, (4, 9)),
)

SLAB_CONFIGS = (
    (4, 12, 8, None, (8, 8), 0), (5, 12, 9, None, (6, 8), 1), (4, 11, 7, None, (10, 7), 2), (4, 12, 6, 11, (8, 8), 0),
    (3, 12, 9, None, (6, 7), 1), (4, 13, 8, None, (10, 9), 2), (5, 11, 10, None, (7, 8), 0), (4, 12, 5, 10, (8, 7), 1),
    (4, 12, 10, None, (6, 8), 2), (5, 12, 7, None, (10, 8), 0), (4, 11, 9, None, (6, 7), 1), (3, 12, 6, 11, (8, 8), 2),
    (4, 13, 9, None, (6, 9), 0), (5, 12, 8, None, (11, 8), 1), (4, 11, 10, None, (7, 7), 2), (4, 12, 7, 11, (9, 8), 0),
)


def paint_subcell(spec: TerrainSpec, j: int) -> np.ndarray:
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    s = spec.seed + j * 131
    pat = spec.pattern

    # 1. Soft painterly 4x2 horizontal base wash (zero flat cardboard!)
    for y in range(T):
        for x in range(T):
            is_c = x in (0, 1, 14, 15) or y in (0, 1, 14, 15)
            kx = 0 if is_c else (x // 4)
            ky = (y // 2) % 7 if is_c else (y // 2)
            hv = h2(kx, ky, spec.seed * 7 + (0 if is_c else j * 29))
            if hv < 68:
                arr[y, x] = spec.c_alt
            elif hv > 224 and not is_c:
                arr[y, x] = spec.c_md
            else:
                arr[y, x] = spec.c_base

    if pat == "sand_ripples_artisan":
        # Exact Wave 4 `gerudo-desert-sand` horizontal breeze-ripple craft (ZERO diagonal stripes!)
        dy1, dy2, gx1, gx2, (dx_p, dy_p) = RIPPLE_LAYOUTS[j]
        for x in range(T):
            in_mid = 4 <= x <= 11
            yr1 = 4 + (dy1 if in_mid else 0)
            yr2 = 11 + (dy2 if in_mid else 0)
            if not (gx1 <= x <= gx1 + 1):
                spx(arr, x, yr1 - 1, spec.c_acc1 if x in (3, 9) else (spec.c_dark if x % 3 == 0 else spec.c_md))
                spx(arr, x, yr1, spec.c_alt if x % 2 == 0 else spec.c_base)
                spx(arr, x, yr1 + 1, spec.c_hi if x == 5 else (spec.c_ml if x % 2 == 0 else spec.c_base))
            if not (gx2 <= x <= gx2 + 1):
                spx(arr, x, yr2 - 1, spec.c_acc2 if x in (4, 11) else (spec.c_md if x % 2 == 0 else spec.c_alt))
                spx(arr, x, yr2, spec.c_alt if x % 2 == 1 else spec.c_base)
                spx(arr, x, yr2 + 1, spec.c_ml if x % 2 == 1 else spec.c_hi)
        if 3 <= dx_p <= 11 and 5 <= dy_p <= 9:
            arr[dy_p, dx_p] = spec.c_md
            arr[dy_p, dx_p + 1] = spec.c_acc1
            arr[dy_p + 1, dx_p] = spec.c_ml

    elif pat in ("snow_drift_artisan", "snow_path_artisan"):
        # Exact Wave 4 `rito-alpine-snow` pillowy horizontal drifts (ZERO polka-dots!)
        dy1, dy2, gx1, gx2, (dx_p, dy_p) = RIPPLE_LAYOUTS[j]
        for x in range(T):
            in_mid = 4 <= x <= 11
            yr1 = 4 + (dy1 if in_mid else 0)
            yr2 = 11 + (dy2 if in_mid else 0)
            if not (gx1 <= x <= gx1 + 1):
                spx(arr, x, yr1 - 1, spec.c_dark if x in (3, 10) else spec.c_md)
                spx(arr, x, yr1, spec.c_alt if x % 2 == 0 else spec.c_base)
                spx(arr, x, yr1 + 1, spec.c_hi if x in (5, 11) else spec.c_ml)
            if not (gx2 <= x <= gx2 + 1):
                spx(arr, x, yr2 - 1, spec.c_acc1 if x % 3 == 0 else spec.c_md)
                spx(arr, x, yr2, spec.c_base)
                spx(arr, x, yr2 + 1, spec.c_ml if x % 2 == 0 else spec.c_hi)
        if pat == "snow_path_artisan":
            # Soft compressed boot-track troughs along snowy trail
            for px, py in ((4 + (j % 2), 6), (9 + ((j // 2) % 2), 9)):
                spx(arr, px, py, spec.c_dark)
                spx(arr, px + 1, py, spec.c_md)
                spx(arr, px, py + 1, spec.c_md)
        else:
            spx(arr, dx_p, dy_p, spec.c_acc2)
            spx(arr, min(13, dx_p + 1), dy_p, spec.c_hi)

    elif pat in ("meadow_painterly", "flower_painterly", "forest_painterly", "leaf_painterly"):
        # Layered organic horizontal turf/leaf brushstrokes + shaded root tuck (matches hyrule-steppe & korok-moss!)
        for k in range(6):
            cx = 2 + (h2(k, j, s) % 10)
            cy = 2 + (h2(j, k, s + 7) % 11)
            # 3px curved grass/moss/leaf cluster
            arr[cy, cx] = spec.c_ml if k % 2 == 0 else spec.c_md
            arr[cy, min(13, cx + 1)] = spec.c_hi if k % 3 == 0 else spec.c_ml
            if cx + 2 < 14 and k % 2 == 0:
                arr[cy, cx + 2] = spec.c_base
            if cy + 1 < 14 and k % 3 == 0:
                arr[cy + 1, cx] = spec.c_dark  # soft ground contact tuck under tuft
        if pat == "flower_painterly":
            for fi in range(2):
                fx = 3 + (h2(fi, j, s + 41) % 9)
                fy = 3 + (h2(j, fi, s + 53) % 9)
                fl = spec.c_acc1 if (j + fi) % 2 == 0 else spec.c_acc2
                arr[fy, fx] = fl
                arr[fy, min(13, fx + 1)] = spec.c_hi if fi == 0 else fl
                arr[min(13, fy + 1), fx] = spec.c_dark
        elif pat == "forest_painterly":
            # Dappled mossy cushion + tiny forest twig / mushroom / needle fleck
            fx = 3 + (h2(j, 13, s) % 9)
            fy = 3 + (h2(13, j, s) % 9)
            arr[fy, fx] = spec.c_acc1
            arr[fy, min(13, fx + 1)] = spec.c_acc2
        elif pat == "leaf_painterly":
            # Drifting overlapping maple/sakura leaf clusters
            for li in range(3):
                lx = 3 + (h2(li, j, s + 23) % 9)
                ly = 3 + (h2(j, li, s + 29) % 9)
                lc = spec.c_acc1 if (li + j) % 2 == 0 else spec.c_hi
                arr[ly, lx] = lc
                arr[ly, min(13, lx + 1)] = spec.c_acc2 if li == 0 else spec.c_ml
                if ly + 1 < 14:
                    arr[ly + 1, lx] = spec.c_md

    elif pat in ("poly_stone", "cracked_voronoi", "cracked_glow"):
        # Periodic 16x16 Voronoi interlocking polygonal rock/basalt/dry-earth/alkali plates!
        # Modeled directly on Wave 2 `volcanic-cave-floor` & `lava-flow` — ZERO stick-figure T's!
        owner, edge = _torus_voronoi_map(spec.seed, n_sites=4)
        for y in range(T):
            for x in range(T):
                is_c = x in (0, 1, 14, 15) or y in (0, 1, 14, 15)
                e = edge[y, x]
                cid = int(owner[y, x])
                if e < 0.65:
                    if pat == "cracked_glow" and (not is_c) and ((cid + j) % 2 == 0) and (e < 0.38):
                        arr[y, x] = spec.c_acc2 if (x + y + j) % 3 == 0 else spec.c_acc1
                    else:
                        arr[y, x] = spec.c_dark if e < 0.28 else spec.c_md
                elif e < 1.25:
                    # Gentle top-left sunlit stone plate bevel vs soft bottom-right cushion
                    n_same = owner[(y - 1) % 16, x] == cid
                    w_same = owner[y, (x - 1) % 16] == cid
                    if (not n_same) or (not w_same):
                        arr[y, x] = spec.c_ml
                    else:
                        arr[y, x] = spec.c_alt
                else:
                    # Interior of polygonal stone plate (varied tone per stone)
                    arr[y, x] = spec.c_alt if (cid % 3 == 0) else (spec.c_ml if (cid % 3 == 1 and not is_c and j % 3 == 0) else spec.c_base)

    elif pat == "cobble_artisan":
        # Rounded individual cobblestones with top-left catchlight & soft mortar (matches village-cobble-road!)
        for row_i in range(4):
            y0 = row_i * 4
            off = 4 if row_i % 2 else 0
            for col_i in range(2):
                x0 = (col_i * 8 + off) % 16
                tone = (row_i + col_i + (j if 2 <= y0 <= 10 else 0)) % 3
                body = spec.c_base if tone == 0 else (spec.c_alt if tone == 1 else spec.c_ml)
                for dy in range(4):
                    for dx in range(8):
                        xx = (x0 + dx) % 16
                        yy = y0 + dy
                        if dy == 0 or dx == 0 or (dy == 3 and dx in (1, 7)):
                            arr[yy, xx] = spec.c_md
                        elif dy == 1 and dx in (2, 3, 4):
                            arr[yy, xx] = spec.c_hi if tone == 2 else spec.c_ml
                        elif dy == 3:
                            arr[yy, xx] = spec.c_dark if dx in (3, 4, 5) else spec.c_md
                        else:
                            arr[yy, xx] = body

    elif pat == "dirt_pebble_artisan":
        # Wave 4 `goron-ash-road` / `hyrule-trail` compacted ruts + sculpted 2x2 rounded pebbles!
        dy1, dy2, gx1, gx2, (dx_p, dy_p) = RIPPLE_LAYOUTS[j]
        for x in range(T):
            in_mid = 4 <= x <= 11
            yr1 = 4 + (dy1 if in_mid else 0)
            yr2 = 11 + (dy2 if in_mid else 0)
            if not (gx1 <= x <= gx1 + 1):
                spx(arr, x, yr1 - 1, spec.c_dark if x % 3 == 1 else spec.c_md)
                spx(arr, x, yr1, spec.c_alt if x % 2 == 0 else spec.c_base)
                spx(arr, x, yr1 + 1, spec.c_ml if x % 3 == 0 else spec.c_base)
            if not (gx2 <= x <= gx2 + 1):
                spx(arr, x, yr2 - 1, spec.c_md)
                spx(arr, x, yr2, spec.c_base)
                spx(arr, x, yr2 + 1, spec.c_ml if x % 2 == 0 else spec.c_alt)
        # Sculpted 2x2 rounded pebbles strictly inside 3..11
        for k in range(2):
            px = 3 + (h2(k, j, s) % 9)
            py = 3 + (h2(j, k, s + 9) % 9)
            arr[py, px] = spec.c_acc2 if k == 0 else spec.c_hi
            arr[py, px + 1] = spec.c_acc1
            arr[py + 1, px] = spec.c_md
            arr[py + 1, px + 1] = spec.c_dark

    elif pat == "wagon_artisan":
        # Worn country road with authentic twin horizontal wheel ruts + kicked gravel
        for y in range(T):
            for x in range(T):
                if y in (4, 11):
                    arr[y, x] = spec.c_dark if (x % 4 != 0) else spec.c_md
                elif y in (5, 12):
                    arr[y, x] = spec.c_md if (x + j) % 3 != 0 else spec.c_base
                elif y in (3, 10):
                    arr[y, x] = spec.c_ml if (x + j) % 3 == 0 else spec.c_alt
        for k in range(2):
            px = 3 + (h2(k, j, s + 5) % 9)
            py = 6 + (h2(j, k, s + 11) % 4)
            arr[py, px] = spec.c_hi
            arr[py, px + 1] = spec.c_acc2

    elif pat in ("ashlar_artisan", "ashlar_mossy", "ashlar_inlay"):
        # Exact Wave 4-5 `castle-royal-plaza` / `zora-silver-stone` dressed multi-tone slabs!
        yt_m, yb_m, jx_m, split2, (cx_g, cy_g), tmode = SLAB_CONFIGS[j]
        y_top = [4 if (x <= 2 or x >= 13) else yt_m for x in range(T)]
        y_bot = [12 if (x <= 2 or x >= 13) else yb_m for x in range(T)]
        if yt_m != 4:
            y_top[3] = y_top[12] = 4
        if yb_m != 12:
            y_bot[3] = y_bot[12] = 12
        for y in range(T):
            for x in range(T):
                if y < y_top[x] or y >= y_bot[x]:
                    base = spec.c_alt if (5 < x <= 11) else spec.c_base
                else:
                    if split2 is not None:
                        lo_x, hi_x = min(jx_m, split2), max(jx_m, split2)
                        base = (spec.c_alt if tmode != 1 else spec.c_ml) if (lo_x < x <= hi_x) else spec.c_base
                    else:
                        if 3 <= x <= jx_m and tmode == 1:
                            base = spec.c_alt
                        elif jx_m < x <= 12 and tmode == 0:
                            base = spec.c_ml
                        else:
                            base = spec.c_base
                arr[y, x] = base
        # Horizontal & vertical dressed mortar joints + top-left bevel catchlight
        for x in range(T):
            yt, yb = y_top[x], y_bot[x]
            arr[yt, x] = spec.c_dark if (x % 3 != 0) else spec.c_md
            if yt + 1 < T and 2 <= x <= 13:
                arr[yt + 1, x] = spec.c_hi if x == 6 else spec.c_ml
            arr[yb, x] = spec.c_dark if (x % 3 != 1) else spec.c_md
            if yb + 1 < T and 2 <= x <= 13:
                arr[yb + 1, x] = spec.c_hi if x == 9 else spec.c_ml
        for y in range(0, y_top[5] + 1):
            arr[y, 5] = spec.c_md
        for y in range(y_bot[11], T):
            arr[y, 11] = spec.c_md
        for y in range(y_top[jx_m] + 1, y_bot[jx_m]):
            arr[y, jx_m] = spec.c_md
        if pat == "ashlar_mossy":
            # Creeping moss pockets along ancient slab mortar
            mx = 3 + (j % 9)
            arr[y_top[mx], mx] = spec.c_acc1
            arr[y_top[mx], min(13, mx + 1)] = spec.c_acc2
            arr[min(13, y_top[mx] + 1), mx] = spec.c_acc1
        elif pat == "ashlar_inlay":
            # Delicate inlaid Sheikah / Zonai / Sky-Gold / Altar geometric node!
            arr[cy_g, cx_g] = spec.c_acc1
            arr[cy_g, min(13, cx_g + 1)] = spec.c_acc2 if j % 2 == 0 else spec.c_acc1
            arr[max(2, cy_g - 1), cx_g] = spec.c_hi

    elif pat == "brick_artisan":
        # Warm town square dressed running-bond paving bricks (gentle multi-hue variety)
        for y in range(T):
            ri = y // 4
            ly = y % 4
            off = 4 if ri % 2 else 0
            for x in range(T):
                bi = (x + off) // 8
                vj = (x + off) % 8 == 0
                tone = (ri * 3 + bi + (j if 2 <= x <= 13 and 2 <= y <= 13 else 0)) % 3
                if ly == 0 or vj:
                    arr[y, x] = spec.c_md
                elif ly == 1:
                    arr[y, x] = spec.c_ml if tone != 0 else spec.c_hi
                else:
                    arr[y, x] = spec.c_base if tone == 0 else (spec.c_alt if tone == 1 else spec.c_ml)

    elif pat == "mosaic_artisan":
        # Ornate royal palace diamond-and-border mosaic (calm, golden, high-craft)
        for y in range(T):
            for x in range(T):
                lx, ly = x % 8, y % 8
                if lx == 0 or ly == 0:
                    arr[y, x] = spec.c_md
                elif (lx in (3, 4) and ly in (3, 4)):
                    arr[y, x] = spec.c_hi if (lx == 3 and ly == 3) else spec.c_ml
                elif abs(lx - 3.5) + abs(ly - 3.5) <= 2.6:
                    arr[y, x] = spec.c_acc1 if (lx + ly) % 2 == 0 else spec.c_alt
                else:
                    arr[y, x] = spec.c_base

    elif pat == "wood_artisan":
        # Rich wide 8px timber boardwalk / dock planks with warm grain & subtle recessed joints
        for y in range(T):
            pi = y // 8
            ly = y % 8
            sx = 5 if pi == 0 else 11
            for x in range(T):
                if ly == 0:
                    arr[y, x] = spec.c_dark if x % 3 != 0 else spec.c_md
                elif x == sx and 1 <= ly <= 7:
                    arr[y, x] = spec.c_md
                elif ly == 1:
                    arr[y, x] = spec.c_ml if (x + j) % 4 != 0 else spec.c_hi
                elif ly == 4 and (x + pi * 3 + j) % 5 in (0, 1):
                    arr[y, x] = spec.c_alt  # wood grain fiber
                elif ly in (3, 5) and (x == sx - 1 or x == sx + 1) and 2 <= x <= 13:
                    arr[y, x] = spec.c_dark  # iron plank nail
                else:
                    arr[y, x] = spec.c_base if pi == 0 else spec.c_alt

    elif pat == "farmland_artisan":
        # Sculpted 3D rounded tilled earth ridges with soft furrows & scattered soil clods
        for y in range(T):
            ly = y % 4
            for x in range(T):
                if ly == 0:
                    arr[y, x] = spec.c_dark if (x % 3 != 0) else spec.c_md
                elif ly == 1:
                    arr[y, x] = spec.c_ml if ((x + j) % 3 != 0) else spec.c_hi
                elif ly == 2:
                    arr[y, x] = spec.c_base if ((x + j) % 4 != 0) else spec.c_alt
                else:
                    arr[y, x] = spec.c_md

    elif pat == "wheat_artisan":
        # Lush swaying golden wheat stalks with sunlit golden heads & warm shadow pockets
        for y in range(T):
            for x in range(T):
                ly = y % 4
                if ly == 0:
                    arr[y, x] = spec.c_alt if (x + j) % 3 != 0 else spec.c_base
                elif ly == 1:
                    arr[y, x] = spec.c_ml if (x + j) % 3 != 0 else spec.c_base
                elif ly == 2:
                    arr[y, x] = spec.c_base if (x + j) % 4 != 0 else spec.c_alt
                else:
                    arr[y, x] = spec.c_base
        for k in range(5):
            wx = 3 + (h2(k, j, s) % 10)
            wy = 3 + (h2(j, k, s + 5) % 10)
            arr[wy, wx] = spec.c_hi
            arr[wy, min(13, wx + 1)] = spec.c_ml

    elif pat == "ice_artisan":
        # Exact Wave 2 `ice-cavern-floor` glassy diagonal sheen bands + organic branching crystal fractures!
        for y in range(T):
            for x in range(T):
                d = (x + y) % 16
                if d in (2, 3, 4):
                    arr[y, x] = spec.c_hi if (d == 3 and (x + j) % 4 == 0) else spec.c_ml
                elif d in (10, 11):
                    arr[y, x] = spec.c_alt
                elif d == 7:
                    arr[y, x] = spec.c_md
                else:
                    arr[y, x] = spec.c_base
        # Branching crystal fracture line strictly inside interior 3..12
        fx = 4 + (j % 5)
        fy = 4 + ((j // 4) % 4)
        for step in range(4):
            spx(arr, min(12, fx + step), min(12, fy + (step // 2)), spec.c_hi if step % 2 == 0 else spec.c_md)

    elif pat in ("water_artisan", "water_pebbles", "water_coral", "water_surf", "water_swamp", "water_glow"):
        # Exact Wave 1 `crystal-brook` horizontal dappled water ripple strokes!
        for y in range(T):
            for x in range(T):
                arr[y, x] = spec.c_base if ((y // 2) % 2 == 0) else spec.c_alt
        # Periodic 4-5px horizontal shimmer & shadow ripple strokes
        for ry in (1, 4, 7, 10, 13):
            sx = (ry * 5 + (0 if ry in (1, 13) else (j % 4) * 2)) % 16
            for dx in range(4):
                xx = (sx + dx) % 16
                arr[ry, xx] = spec.c_hi if dx in (1, 2) else spec.c_ml
                if ry + 1 < T:
                    arr[ry + 1, (xx + 3) % 16] = spec.c_md
        if pat == "water_pebbles":
            # Rounded smooth river stones visible beneath clear shallow ford!
            for k in range(3):
                px = 3 + (h2(k, j, s + 71) % 9)
                py = 3 + (h2(j, k, s + 79) % 9)
                arr[py, px] = spec.c_acc2
                arr[py, px + 1] = spec.c_acc1
                arr[py + 1, px] = spec.c_md
        elif pat == "water_coral":
            cx = 4 + (h2(j, 3, s) % 7)
            cy = 4 + (h2(3, j, s) % 7)
            arr[cy, cx] = spec.c_acc1 if j % 2 == 0 else spec.c_acc2
            arr[cy, cx + 1] = spec.c_acc1 if j % 2 == 0 else spec.c_acc2
            arr[cy + 1, cx] = spec.c_ml
        elif pat == "water_surf":
            sy = 4 + (j % 3) * 3
            sx0 = 3 + (h2(j, 11, s) % 5)
            for dx in range(5):
                spx(arr, min(13, sx0 + dx), sy, spec.c_hi if 1 <= dx <= 3 else spec.c_ml)
        elif pat == "water_swamp":
            cx = 3 + (h2(j, 5, s) % 9)
            cy = 3 + (h2(5, j, s) % 9)
            arr[cy, cx] = spec.c_acc1
            arr[cy, cx + 1] = spec.c_acc1
            arr[cy + 1, cx] = spec.c_dark
        elif pat == "water_glow":
            cx = 4 + (j % 4) * 2
            cy = 4 + ((j // 4) % 4) * 2
            spx(arr, min(12, cx), min(12, cy), spec.c_hi)
            spx(arr, min(13, cx + 1), min(12, cy), spec.c_acc1)

    return arr


def _clamp_col_to_window(
    col: Color, lo_l: float, hi_l: float, all_pal: list[tuple[Color, float]], avoid: Color | None = None
) -> Color:
    cl = _rgb_to_oklab_l100(col[0], col[1], col[2])
    if lo_l <= cl <= hi_l and (avoid is None or col != avoid):
        return col
    target_l = lo_l if cl < lo_l else hi_l
    best = col
    best_score = 1e18
    for pc, pl in all_pal:
        if not (lo_l <= pl <= hi_l):
            continue
        if avoid is not None and pc == avoid:
            continue
        dr, dg, db = pc[0] - col[0], pc[1] - col[1], pc[2] - col[2]
        score = dr * dr + dg * dg + db * db + ((pl - target_l) * 3.0) ** 2
        if score < best_score:
            best_score = score
            best = pc
    return best


def calm_spec_colors(spec: TerrainSpec, all_pal: list[tuple[Color, float]]) -> TerrainSpec:
    if spec.is_liquid:
        return spec
    bl = _rgb_to_oklab_l100(spec.c_base[0], spec.c_base[1], spec.c_base[2])
    tight = spec.pattern in (
        "wood_artisan", "farmland_artisan", "wheat_artisan", "mosaic_artisan",
        "ashlar_artisan", "ashlar_mossy", "ashlar_inlay", "brick_artisan", "cobble_artisan",
        "poly_stone", "cracked_voronoi", "cracked_glow", "ice_artisan",
    )
    lo_l = max(12.0, bl - (8.8 if tight else 10.2))
    hi_l = min(96.0, bl + (8.8 if tight else 10.2))
    cl = lambda c, av=None: _clamp_col_to_window(c, lo_l, hi_l, all_pal, avoid=av)
    return TerrainSpec(
        spec.slug, spec.at_id, spec.ko, spec.wave, spec.pattern, spec.edge, spec.is_liquid,
        cl(spec.c_dark, spec.c_base), cl(spec.c_md, spec.c_base), spec.c_base,
        cl(spec.c_alt), cl(spec.c_ml, spec.c_base), cl(spec.c_hi, spec.c_base),
        cl(spec.c_acc1), cl(spec.c_acc2),
        spec.rim_light, spec.rim_mid, spec.rim_dark, spec.rim_extra, spec.seed,
    )


def build_master_64(spec: TerrainSpec, all_pal: list[tuple[Color, float]]) -> Image.Image:
    eff = calm_spec_colors(spec, all_pal)
    subcells = [paint_subcell(eff, j) for j in range(16)]
    master = np.zeros((64, 64, 4), dtype=np.uint8)
    b00 = subcells[0]
    for j in range(16):
        cell = subcells[j].copy()
        gx = 3 + (j % 4) * 2 + (eff.seed % 2)
        gy = 3 + (j // 4) * 2 + ((eff.seed // 2) % 2)
        cell[gy, gx] = eff.c_ml if tuple(cell[gy, gx]) != eff.c_ml else eff.c_md
        gx2 = 12 - ((j + 1) % 4) * 2
        gy2 = 11 - ((j // 4 + 2) % 4) * 2
        cell[gy2, gx2] = eff.c_md if tuple(cell[gy2, gx2]) != eff.c_md else eff.c_ml
        if j == 0:
            b00 = cell
        else:
            cell[0:2, :] = b00[0:2, :]
            cell[14:16, :] = b00[14:16, :]
            cell[:, 0:2] = b00[:, 0:2]
            cell[:, 14:16] = b00[:, 14:16]
        tx, ty = j % 4, j // 4
        master[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16] = cell
    return Image.fromarray(master, "RGBA")


def synthesize_47(spec: TerrainSpec, master: Image.Image) -> dict[int, Image.Image]:
    if spec.edge == "natural":
        rim = CurbRimSpec(spec.rim_light, spec.rim_mid, spec.rim_dark, spec.rim_extra)
        return synthesize_natural_ground_47(master, rim, seed=spec.seed)[0]
    if spec.edge == "curb":
        rim = CurbRimSpec(spec.rim_light, spec.rim_mid, spec.rim_dark, spec.rim_extra)
        return synthesize_curb_47(master, rim, seed=spec.seed)[0]
    brim = BasinRimSpec(
        spec.rim_light, spec.rim_mid, spec.rim_dark,
        spec.rim_mid, spec.rim_dark, spec.c_dark,
        spec.rim_extra, spec.c_hi, joint_period=8,
    )
    if spec.edge == "basin_ashlar":
        return synthesize_basin_47(master, brim, seed=spec.seed, style="ashlar", recessed_collar=True, foam_Animated=False)[0]
    return synthesize_basin_47(master, brim, seed=spec.seed, style="natural", organic_pit_rim=True, foam_Animated=False)[0]


def render_patch_4x3(master: Image.Image, cells: dict[int, Image.Image]) -> Image.Image:
    im = Image.new("RGBA", (4 * T, 3 * T), (34, 40, 38, 255))
    grid_masks = [[38, 110, 110, 76], [55, 255, 255, 205], [19, 155, 155, 137]]
    for y in range(3):
        for x in range(4):
            m = canon_mask(grid_masks[y][x])
            if m == 255:
                sub = master.crop(((x % 4) * T, (y % 4) * T, ((x % 4) + 1) * T, ((y % 4) + 1) * T))
                im.paste(sub, (x * T, y * T))
            else:
                im.paste(cells[m], (x * T, y * T))
    return im


def main() -> None:
    allowed = load_palette(PALETTE_PATH)
    all_pal = [((r, g, b, 255), _rgb_to_oklab_l100(r, g, b)) for (r, g, b) in sorted(allowed)]
    MASTERS_DIR.mkdir(parents=True, exist_ok=True)
    TERRAIN_DIR.mkdir(parents=True, exist_ok=True)
    QA_OUT_DIR.mkdir(parents=True, exist_ok=True)

    patches: list[tuple[TerrainSpec, Image.Image]] = []
    for i, spec in enumerate(SPECS, 1):
        master = build_master_64(spec, all_pal)
        mpath = MASTERS_DIR / f"{spec.slug}_master64.png"
        master.save(mpath, optimize=True)
        rep = verify_shared_seam_64(
            mpath, allowed, is_liquid=spec.is_liquid,
            max_oklab_dl=23.5, max_adj_dl=4.4, max_seam_ratio=1.65,
            max_b00_l_diff=3.2, min_distinct_subcells=16,
        )
        assert rep.ok, f"verify_shared_seam_64 failed for {spec.slug}: {rep.errors}"

        cells = synthesize_47(spec, master)
        tdir = TERRAIN_DIR / spec.slug
        tdir.mkdir(parents=True, exist_ok=True)
        for cm in CANON_47:
            cp = tdir / f"m_{cm:03d}.png"
            cells[cm].save(cp, optimize=True)
            srep = verify_sprite(cp, allowed, forbid_pure_black=True)
            assert srep.ok, f"verify_sprite failed for {spec.slug}/m_{cm:03d}: {srep.errors}"

        patches.append((spec, render_patch_4x3(master, cells)))
        if i % 15 == 0 or i == len(SPECS):
            print(f"[grounds-v2] {i}/{len(SPECS)} verified (last: {spec.slug}, dL={rep.oklab_dl_span:.1f}, adj={rep.adj_oklab_dl:.2f}, distinct={rep.distinct_subcells}/16)")

    scale = 2
    cw, ch = 4 * T * scale, 3 * T * scale
    pad, hdr, cols_n = 12, 18, 8
    rows_n = math.ceil(len(patches) / cols_n)
    sheet = Image.new("RGBA", (pad + cols_n * (cw + pad), pad + rows_n * (ch + hdr + pad)), (24, 26, 34, 255))
    draw = ImageDraw.Draw(sheet)
    for idx, (spec, pim) in enumerate(patches):
        ox = pad + (idx % cols_n) * (cw + pad)
        oy = pad + (idx // cols_n) * (ch + hdr + pad)
        draw.text((ox, oy), f"{idx+1:02d}:{spec.slug[:15]}", fill=(235, 238, 245, 255))
        sheet.paste(pim.resize((cw, ch), Image.Resampling.NEAREST), (ox, oy + hdr))
    qa = QA_OUT_DIR / "wf_grounds_60_botw_2x.png"
    sheet.save(qa, optimize=True)
    print(f"[grounds-v2] ALL 60 BoTW/TotK terrains DONE! QA: {qa}")


if __name__ == "__main__":
    main()
