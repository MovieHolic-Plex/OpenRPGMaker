"""High-Craft 3/4 Top-Down Regional Streetscape Pixel-Art Generator for all 10 Modern City Regions.

Generates locked-palette (`fable-city.json`: pv=0, av=0, #000000=0px) 16px pixel-art ground tiles
(road, center lines, crosswalks, stop lines, curbs, sidewalks, plaza, 8-tile biome verge) and
streetscape props (2 iconic 3x4 trees, 2x2 shrub, 2x1 hedge, 1x3 road lamp, 1x2 park lamp,
4x4 park centerpiece/fountain, 2x1 bench, 2x 1x1 sidewalk accents, 2x2 kiosk, 2x2 terrace)
for each of the 10 global modern regions:
  jp, kr, cn, us, eu, sea, kp, af, latam, global.

All sprites use top-left directional sunlight, material-colored contours (never pure #000000),
binary alpha (0 or 255), and seamless 16x16 tiling on all road/sidewalk/curb/verge edges.
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from PIL import Image

from .modern2000_lib import GLOBAL2000_ROOT, REGIONS, TRANSPARENT, ramp, rc

STREETSCAPE_ROOT = GLOBAL2000_ROOT / "streetscape"


# ---------------------------------------------------------------------------
# Low-level pixel helpers (all strictly locked to fable-city.json RGBA tuples)
# ---------------------------------------------------------------------------

def _hash2d(x: int, y: int, seed: int = 0) -> int:
    """Non-periodic 2D integer hash (0..255) — completely eliminates diagonal/vertical tiling stripes."""
    h = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFF)


def _px_set(im: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = im.size
    if 0 <= x < w and 0 <= y < h:
        im.putpixel((x, y), col)


def _fill(im: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    px = im.load()
    w, h = im.size
    for y in range(max(0, y0), min(h, y1)):
        for x in range(max(0, x0), min(w, x1)):
            px[x, y] = col


def _ellipse(
    im: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    col: tuple[int, int, int, int],
) -> None:
    px = im.load()
    w, h = im.size
    if rx <= 0 or ry <= 0:
        return
    for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
            dx = (x + 0.5 - cx) / rx
            dy = (y + 0.5 - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                px[x, y] = col


def _shaded_blob(
    im: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    col_out: tuple[int, int, int, int],
    col_sh: tuple[int, int, int, int],
    col_mid: tuple[int, int, int, int],
    col_hi: tuple[int, int, int, int],
    col_spec: tuple[int, int, int, int] | None = None,
    seed: int = 0,
) -> None:
    """Draw a rich 3/4 top-left-lit foliage/cloud/cushion cluster with crisp material outline."""
    px = im.load()
    w, h = im.size
    if rx <= 0 or ry <= 0:
        return
    for y in range(max(0, int(cy - ry - 2)), min(h, int(cy + ry + 3))):
        for x in range(max(0, int(cx - rx - 2)), min(w, int(cx + rx + 3))):
            dx = (x + 0.5 - cx) / rx
            dy = (y + 0.5 - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 > 1.08:
                continue
            # Slight organic dither on silhouette
            jit = ((x * 13 + y * 29 + seed * 7) % 11 - 5) * 0.015
            if d2 + jit > 1.0:
                continue
            if d2 + jit > 0.80:
                px[x, y] = col_out
            else:
                # Top-left directional lighting scalar
                light = -0.58 * dx - 0.72 * dy + (((x * 7 + y * 17 + seed) % 7) - 3) * 0.04
                if col_spec and light > 0.42:
                    px[x, y] = col_spec
                elif light > 0.14:
                    px[x, y] = col_hi
                elif light > -0.25:
                    px[x, y] = col_mid
                else:
                    px[x, y] = col_sh


def _outline_sprite(
    im: Image.Image,
    outline_col: tuple[int, int, int, int],
    *,
    skip_rows: set[int] | None = None,
) -> None:
    """Add 1px 4-connected material contour around transparent pixels bordering opaque pixels."""
    w, h = im.size
    src = im.copy().load()
    dst = im.load()
    skip = skip_rows or set()
    for y in range(h):
        if y in skip:
            continue
        for x in range(w):
            if src[x, y][3] != 0:
                continue
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] == 255:
                    dst[x, y] = outline_col
                    break


# ---------------------------------------------------------------------------
# Region Streetscape Theme Definitions (10 completely distinct regions)
# ---------------------------------------------------------------------------

REGION_THEMES: dict[str, dict[str, Any]] = {
    "jp": {
        "ko": "일본",
        "en": "Japan",
        "road_style": "asphalt_clean",
        "road_ramp": "tarmac",
        "lane_style": "white_dash",
        "lane_ramp": "white",
        "crosswalk_ramp": "white",
        "sidewalk_style": "jp_grid",
        "sidewalk_ramp": "coolwhite",
        "sidewalk_accent": "pavement",
        "curb_style": "clean_concrete",
        "curb_ramp": "coolwhite",
        "plaza_style": "warm_brick",
        "plaza_ramp": "aka",
        "verge_style": "jp_sakura_lawn",
        "verge_ramp": "lawn",
        "verge_accent": "pink",
        "tree_a": "sakura",
        "tree_b": "ginkgo",
        "shrub": "azalea_pink",
        "hedge": "box_green",
        "lamp": "jp_cobra",
        "fountain": "jp_pond",
        "bench": "cedar_slat",
        "small_a": "jp_postbox",
        "small_b": "white_bollard",
        "kiosk": "jp_noren",
        "terrace_umbrella": "navy",
    },
    "kr": {
        "ko": "한국",
        "en": "Korea",
        "road_style": "asphalt_seoul",
        "road_ramp": "asphalt",
        "lane_style": "yellow_double",
        "lane_ramp": "yellow",
        "crosswalk_ramp": "white",
        "sidewalk_style": "kr_granite",
        "sidewalk_ramp": "pavement",
        "sidewalk_accent": "concrete",
        "curb_style": "granite_curb",
        "curb_ramp": "concrete",
        "plaza_style": "kr_interlock",
        "plaza_ramp": "concrete",
        "verge_style": "kr_park_lawn",
        "verge_ramp": "lawn",
        "verge_accent": "yellow",
        "tree_a": "zelkova",
        "tree_b": "ginkgo",
        "shrub": "hydrangea",
        "hedge": "stone_hedge",
        "lamp": "kr_modern_arc",
        "fountain": "kr_granite_tier",
        "bench": "kr_steel_wood",
        "small_a": "steel_bollard",
        "small_b": "granite_planter",
        "kiosk": "kr_snack",
        "terrace_umbrella": "teal",
    },
    "cn": {
        "ko": "중국",
        "en": "China",
        "road_style": "asphalt_warm_grey",
        "road_ramp": "ibushi",
        "lane_style": "yellow_double",
        "lane_ramp": "yellow",
        "crosswalk_ramp": "white",
        "sidewalk_style": "cn_rose_granite",
        "sidewalk_ramp": "kinari",
        "sidewalk_accent": "stone",
        "curb_style": "rose_stone",
        "curb_ramp": "kinari",
        "plaza_style": "cn_courtyard",
        "plaza_ramp": "kinari",
        "verge_style": "cn_jade_garden",
        "verge_ramp": "midori",
        "verge_accent": "red",
        "tree_a": "willow",
        "tree_b": "bamboo",
        "shrub": "peony_bed",
        "hedge": "cn_red_rail",
        "lamp": "cn_red_lantern",
        "fountain": "cn_lotus_pond",
        "bench": "cn_lacquer",
        "small_a": "cn_porcelain_pot",
        "small_b": "cn_stone_pillar",
        "kiosk": "cn_tea_stall",
        "terrace_umbrella": "red",
    },
    "us": {
        "ko": "미국",
        "en": "USA",
        "road_style": "asphalt_weathered",
        "road_ramp": "asphalt",
        "lane_style": "yellow_double",
        "lane_ramp": "yellow",
        "crosswalk_ramp": "yellow",
        "sidewalk_style": "us_concrete_slab",
        "sidewalk_ramp": "concrete",
        "sidewalk_accent": "coolwhite",
        "curb_style": "us_yellow_curb",
        "curb_ramp": "concrete",
        "plaza_style": "us_brick_herring",
        "plaza_ramp": "brick",
        "verge_style": "us_autumn_park",
        "verge_ramp": "lawn",
        "verge_accent": "maple",
        "tree_a": "red_maple",
        "tree_b": "london_plane",
        "shrub": "autumn_bush",
        "hedge": "iron_rail_hedge",
        "lamp": "us_cast_iron",
        "fountain": "us_brick_fountain",
        "bench": "us_green_park",
        "small_a": "us_hydrant",
        "small_b": "iron_bollard",
        "kiosk": "us_newsstand",
        "terrace_umbrella": "blue",
    },
    "eu": {
        "ko": "유럽",
        "en": "Europe",
        "road_style": "eu_cobble",
        "road_ramp": "flagstone",
        "lane_style": "stone_dash",
        "lane_ramp": "cream",
        "crosswalk_ramp": "cream",
        "sidewalk_style": "eu_limestone",
        "sidewalk_ramp": "cream",
        "sidewalk_accent": "flagstone",
        "curb_style": "eu_granite_kerb",
        "curb_ramp": "cream",
        "plaza_style": "eu_piazza",
        "plaza_ramp": "cream",
        "verge_style": "eu_parterre",
        "verge_ramp": "foliage",
        "verge_accent": "white",
        "tree_a": "linden",
        "tree_b": "cypress",
        "shrub": "rose_parterre",
        "hedge": "clipped_boxwood",
        "lamp": "eu_double_globe",
        "fountain": "eu_classical",
        "bench": "eu_paris_bench",
        "small_a": "eu_urn_planter",
        "small_b": "eu_iron_bollard",
        "kiosk": "eu_morris_kiosk",
        "terrace_umbrella": "aka",
    },
    "sea": {
        "ko": "동남아",
        "en": "Southeast Asia",
        "road_style": "asphalt_sunwarm",
        "road_ramp": "pavement",
        "lane_style": "white_yellow_dash",
        "lane_ramp": "yellow",
        "crosswalk_ramp": "white",
        "sidewalk_style": "sea_peranakan",
        "sidewalk_ramp": "aka",
        "sidewalk_accent": "cream",
        "curb_style": "sea_terracotta",
        "curb_ramp": "aka",
        "plaza_style": "sea_teal_tile",
        "plaza_ramp": "aka",
        "verge_style": "sea_tropical",
        "verge_ramp": "green",
        "verge_accent": "pink",
        "tree_a": "coconut_palm",
        "tree_b": "banyan",
        "shrub": "bougainvillea",
        "hedge": "tropical_hibiscus",
        "lamp": "sea_teal_lantern",
        "fountain": "sea_lotus_bowl",
        "bench": "teak_bamboo",
        "small_a": "sea_palm_pot",
        "small_b": "teal_bollard",
        "kiosk": "sea_hawker",
        "terrace_umbrella": "orange",
    },
    "kp": {
        "ko": "북한",
        "en": "North Korea",
        "road_style": "kp_concrete_blvd",
        "road_ramp": "lane",
        "lane_style": "white_double",
        "lane_ramp": "white",
        "crosswalk_ramp": "white",
        "sidewalk_style": "kp_monumental",
        "sidewalk_ramp": "coolwhite",
        "sidewalk_accent": "white",
        "curb_style": "kp_zebra_curb",
        "curb_ramp": "white",
        "plaza_style": "kp_marble_plaza",
        "plaza_ramp": "coolwhite",
        "verge_style": "kp_formal_turf",
        "verge_ramp": "midori",
        "verge_accent": "red",
        "tree_a": "kp_pine",
        "tree_b": "kp_poplar",
        "shrub": "kp_red_tulips",
        "hedge": "formal_trimmed",
        "lamp": "kp_twin_globe",
        "fountain": "kp_marble_step",
        "bench": "kp_white_stone",
        "small_a": "kp_marble_urn",
        "small_b": "kp_white_bollard",
        "kiosk": "kp_state_kiosk",
        "terrace_umbrella": "blue",
    },
    "af": {
        "ko": "아프리카",
        "en": "Africa",
        "road_style": "af_ochre_road",
        "road_ramp": "earth",
        "lane_style": "faded_cream_dash",
        "lane_ramp": "cream",
        "crosswalk_ramp": "cream",
        "sidewalk_style": "af_sandstone",
        "sidewalk_ramp": "cedar",
        "sidewalk_accent": "earth",
        "curb_style": "af_terracotta_kerb",
        "curb_ramp": "cedar",
        "plaza_style": "af_zellige",
        "plaza_ramp": "aka",
        "verge_style": "af_savanna",
        "verge_ramp": "earth",
        "verge_accent": "moss",
        "tree_a": "acacia",
        "tree_b": "date_palm",
        "shrub": "desert_agave",
        "hedge": "af_mudbrick_wall",
        "lamp": "af_bronze_lantern",
        "fountain": "af_zellige_fountain",
        "bench": "af_terracotta_wood",
        "small_a": "af_amphora",
        "small_b": "sandstone_bollard",
        "kiosk": "af_market_stall",
        "terrace_umbrella": "orange",
    },
    "latam": {
        "ko": "중남미",
        "en": "Latin America",
        "road_style": "latam_stone_asphalt",
        "road_ramp": "stone",
        "lane_style": "yellow_dash",
        "lane_ramp": "yellow",
        "crosswalk_ramp": "white",
        "sidewalk_style": "latam_copacabana",
        "sidewalk_ramp": "white",
        "sidewalk_accent": "kuro",
        "curb_style": "latam_colonial",
        "curb_ramp": "cream",
        "plaza_style": "latam_terracotta",
        "plaza_ramp": "rooftile",
        "verge_style": "latam_jacaranda",
        "verge_ramp": "lawn",
        "verge_accent": "pink",
        "tree_a": "jacaranda",
        "tree_b": "royal_palm",
        "shrub": "tropical_bird",
        "hedge": "latam_stucco_planter",
        "lamp": "latam_colonial_scroll",
        "fountain": "latam_colonial_fountain",
        "bench": "latam_tiled_bench",
        "small_a": "latam_cactus_pot",
        "small_b": "iron_bollard",
        "kiosk": "latam_fiesta_stall",
        "terrace_umbrella": "red",
    },
    "global": {
        "ko": "중동·글로벌",
        "en": "MENA & Global",
        "road_style": "global_desert_blvd",
        "road_ramp": "tarmac",
        "lane_style": "white_gold_dash",
        "lane_ramp": "white",
        "crosswalk_ramp": "white",
        "sidewalk_style": "global_travertine",
        "sidewalk_ramp": "cream",
        "sidewalk_accent": "white",
        "curb_style": "global_travertine_kerb",
        "curb_ramp": "cream",
        "plaza_style": "global_islamic_star",
        "plaza_ramp": "cream",
        "verge_style": "global_desert_sand",
        "verge_ramp": "straw",
        "verge_accent": "midori",
        "tree_a": "date_palm_gold",
        "tree_b": "olive_tree",
        "shrub": "oasis_planter",
        "hedge": "global_marble_wall",
        "lamp": "global_white_gold",
        "fountain": "global_star_marble",
        "bench": "global_marble_teak",
        "small_a": "global_marble_planter",
        "small_b": "global_gold_bollard",
        "kiosk": "global_souq_kiosk",
        "terrace_umbrella": "teal",
    },
}


# ---------------------------------------------------------------------------
# 1. Ground Tiles: Road, Sidewalk, Plaza, Curbs, Crosswalks, Stop Lines, Verge
# ---------------------------------------------------------------------------

def make_road_plain(theme: dict[str, Any]) -> Image.Image:
    style = theme["road_style"]
    r = ramp(theme["road_ramp"])
    im = Image.new("RGBA", (16, 16), r[2])
    px = im.load()

    if style == "eu_cobble":
        # Classic European warm granite/limestone cobblestones (seamless 16x16 running fan/course setts)
        c_grt, c_sh, c_mid, c_hi, c_sp = r[1], r[2], r[3], r[4], r[-1]
        for y in range(16):
            row_band = y // 4
            off = 2 if row_band % 2 == 1 else 0
            for x in range(16):
                lx = (x + off) % 4
                ly = y % 4
                if ly == 0 or lx == 0:
                    px[x, y] = c_grt
                elif ly == 1 and lx in (1, 2):
                    px[x, y] = c_hi if (x + y) % 3 != 0 else c_sp
                elif ly == 3 or lx == 3:
                    px[x, y] = c_sh
                else:
                    px[x, y] = c_mid
        return im

    if style == "kp_concrete_blvd":
        # Bright wide concrete slabs with clean expansion joints (seamless organic grain)
        c_sh, c_mid, c_hi, c_sp = r[1], r[3], r[4], r[5]
        for y in range(16):
            for x in range(16):
                h = _hash2d(x, y, 11)
                if y == 0 or x == 0:
                    px[x, y] = c_sh
                elif y == 1 or x == 1:
                    px[x, y] = c_sp
                elif h < 18:
                    px[x, y] = r[2]
                elif h > 235:
                    px[x, y] = c_hi
                else:
                    px[x, y] = c_mid
        return im

    if style == "af_ochre_road":
        # Sun-baked terracotta-ochre roadway with organic warm mineral grain
        r_soil = ramp("soil")
        c_lo, c_mid, c_hi, c_sp = r[1], r[2], r[3], r[4]
        for y in range(16):
            for x in range(16):
                h = _hash2d(x, y, 23)
                if h < 22:
                    px[x, y] = c_lo
                elif h < 34:
                    px[x, y] = r_soil[3]
                elif h > 228:
                    px[x, y] = c_hi
                elif h > 218:
                    px[x, y] = c_sp
                else:
                    px[x, y] = c_mid
        return im

    if style == "latam_stone_asphalt":
        # Warm stone-aggregate street with subtle cobble courses
        c_sh, c_mid, c_hi = r[1], r[2], r[3]
        for y in range(16):
            off = 4 if (y // 4) % 2 else 0
            for x in range(16):
                h = _hash2d(x, y, 31)
                if y % 4 == 0 and (x + off) % 2 == 0:
                    px[x, y] = c_sh
                elif (x + off) % 8 == 0 and y % 4 != 0:
                    px[x, y] = c_sh
                elif h > 225:
                    px[x, y] = c_hi
                elif h < 22:
                    px[x, y] = c_sh
                else:
                    px[x, y] = c_mid
        return im

    if style == "global_desert_blvd":
        # Sleek clean dark boulevard asphalt with very subtle organic fine aggregate
        c_lo, c_mid, c_hi = r[1], r[2], r[3]
        for y in range(16):
            for x in range(16):
                h = _hash2d(x, y, 47)
                if h < 24:
                    px[x, y] = c_lo
                elif h > 232:
                    px[x, y] = c_hi
                else:
                    px[x, y] = c_mid
        return im

    # Asphalt styles (jp, kr, cn, us, sea) — organic non-periodic aggregate, zero diagonal stripes
    base_idx = 2 if len(r) >= 6 else 1
    if style == "asphalt_weathered":
        base_idx = 1
    c_lo = r[max(0, base_idx - 1)]
    c_mid = r[base_idx]
    c_hi = r[min(len(r) - 1, base_idx + 1)]
    seed_map = {"asphalt_clean": 3, "asphalt_seoul": 7, "asphalt_warm_grey": 13, "asphalt_weathered": 19, "asphalt_sunwarm": 29}
    sd = seed_map.get(style, 5)
    for y in range(16):
        for x in range(16):
            h = _hash2d(x, y, sd)
            if style == "asphalt_weathered":
                if h < 34:
                    px[x, y] = c_lo
                elif h > 220:
                    px[x, y] = c_hi
                else:
                    px[x, y] = c_mid
            else:
                if h < 24:
                    px[x, y] = c_lo
                elif h > 232:
                    px[x, y] = c_hi
                else:
                    px[x, y] = c_mid
    return im


def make_road_center_tiles(theme: dict[str, Any], base_road: Image.Image) -> dict[str, Image.Image]:
    """Return 4 center-line tiles: ew_top (row 5), ew_bot (row 6), ns_left (col 5), ns_right (col 6)."""
    style = theme["lane_style"]
    lr = ramp(theme["lane_ramp"])
    c_main = lr[-2]
    c_hi = lr[-1]
    c_edge = lr[max(0, len(lr) - 3)]
    c_gold = rc("yellow", 4)

    ew_top = base_road.copy()
    ew_bot = base_road.copy()
    ns_left = base_road.copy()
    ns_right = base_road.copy()

    if style in ("yellow_double", "white_double"):
        # Continuous double center line straddling row 5 bottom & row 6 top
        _fill(ew_top, 0, 13, 16, 15, c_main)
        _fill(ew_top, 0, 13, 16, 14, c_hi)
        _fill(ew_bot, 0, 1, 16, 3, c_main)
        _fill(ew_bot, 0, 1, 16, 2, c_hi)

        _fill(ns_left, 13, 0, 15, 16, c_main)
        _fill(ns_left, 13, 0, 14, 16, c_hi)
        _fill(ns_right, 1, 0, 3, 16, c_main)
        _fill(ns_right, 1, 0, 2, 16, c_hi)
    elif style == "white_gold_dash":
        # Crisp white line + warm gold center accent (MENA & Global)
        _fill(ew_top, 1, 13, 13, 15, c_hi)
        _fill(ew_bot, 1, 1, 13, 3, c_gold)
        _fill(ns_left, 13, 1, 15, 13, c_hi)
        _fill(ns_right, 1, 1, 3, 13, c_gold)
    elif style == "white_yellow_dash":
        # Bold yellow-and-white dashed divider (SEA)
        _fill(ew_top, 2, 14, 14, 16, c_main)
        _fill(ew_bot, 2, 0, 14, 2, rc("white", 5))
        _fill(ns_left, 14, 2, 16, 14, c_main)
        _fill(ns_right, 0, 2, 2, 14, rc("white", 5))
    elif style == "stone_dash":
        # Subtle pale limestone blocks along cobble centerline (EU)
        for x in range(2, 14):
            if x % 6 != 0:
                _px_set(ew_top, x, 14, c_edge)
                _px_set(ew_top, x, 15, c_hi)
                _px_set(ew_bot, x, 0, c_main)
        for y in range(2, 14):
            if y % 6 != 0:
                _px_set(ns_left, 14, y, c_edge)
                _px_set(ns_left, 15, y, c_hi)
                _px_set(ns_right, 0, y, c_main)
    elif style == "faded_cream_dash":
        # Sun-faded cream dashed markings (AF)
        for x in range(2, 12):
            if (x * 7) % 5 != 0:
                _px_set(ew_top, x, 15, c_main)
                _px_set(ew_bot, x, 0, c_edge)
        for y in range(2, 12):
            if (y * 7) % 5 != 0:
                _px_set(ns_left, 15, y, c_main)
                _px_set(ns_right, 0, y, c_edge)
    else:
        # Clean dashed center line (jp white_dash, latam yellow_dash)
        _fill(ew_top, 2, 14, 13, 16, c_hi)
        _fill(ew_bot, 2, 0, 13, 2, c_main)
        _fill(ns_left, 14, 2, 16, 13, c_hi)
        _fill(ns_right, 0, 2, 2, 13, c_main)

    return {
        "road_ew_top": ew_top,
        "road_ew_bot": ew_bot,
        "road_ns_left": ns_left,
        "road_ns_right": ns_right,
    }


def make_crosswalk_and_stop_tiles(theme: dict[str, Any], base_road: Image.Image) -> dict[str, Image.Image]:
    cr = ramp(theme["crosswalk_ramp"])
    c_bar = cr[-1]
    c_edge = cr[-2]
    faded = theme["lane_style"] == "faded_cream_dash"

    # Crosswalk EW (pedestrians cross NS road -> vertical stripes along X, placed at rows 1 & 10)
    # Wait: check mc-intersection-12x12:
    # row 1 & row 10 cols 3..8 = crosswalk tile 6 (stripes run vertically, crossing the NS road!)
    # col 1 & col 10 rows 3..8 = crosswalk tile 5 (stripes run horizontally, crossing the EW road!)
    cw_ns = base_road.copy()  # stripes run vertically (y=2..14) for crossing NS road at r1 & r10
    for bx in (2, 7, 12):
        for y in range(2, 14):
            for dx in range(3):
                if faded and (bx + y + dx) % 7 == 0:
                    continue
                _px_set(cw_ns, bx + dx, y, c_bar if dx < 2 else c_edge)

    cw_ew = base_road.copy()  # stripes run horizontally (x=2..14) for crossing EW road at c1 & c10
    for by in (2, 7, 12):
        for x in range(2, 14):
            for dy in range(3):
                if faded and (by + x + dy) % 7 == 0:
                    continue
                _px_set(cw_ew, x, by + dy, c_bar if dy < 2 else c_edge)

    # Stop lines (at outer edges of crosswalks)
    stop_w = base_road.copy()  # vertical bar on right edge (c0, r3..5)
    _fill(stop_w, 12, 0, 15, 16, c_bar)
    _fill(stop_w, 11, 0, 12, 16, c_edge)

    stop_e = base_road.copy()  # vertical bar on left edge (c11, r6..8)
    _fill(stop_e, 1, 0, 4, 16, c_bar)
    _fill(stop_e, 4, 0, 5, 16, c_edge)

    stop_n = base_road.copy()  # horizontal bar on bottom edge (r0, c6..8)
    _fill(stop_n, 0, 12, 16, 15, c_bar)
    _fill(stop_n, 0, 11, 16, 12, c_edge)

    stop_s = base_road.copy()  # horizontal bar on top edge (r11, c3..5)
    _fill(stop_s, 0, 1, 16, 4, c_bar)
    _fill(stop_s, 0, 4, 16, 5, c_edge)

    return {
        "crosswalk_ew": cw_ew,
        "crosswalk_ns": cw_ns,
        "stop_w": stop_w,
        "stop_e": stop_e,
        "stop_n": stop_n,
        "stop_s": stop_s,
    }


def make_sidewalk_tiles(theme: dict[str, Any]) -> tuple[Image.Image, Image.Image]:
    style = theme["sidewalk_style"]
    sr = ramp(theme["sidewalk_ramp"])
    ar = ramp(theme["sidewalk_accent"])

    def build_one(var: int) -> Image.Image:
        im = Image.new("RGBA", (16, 16), sr[-2])
        px = im.load()

        if style == "latam_copacabana":
            # Iconic Rio / Portuguese calçadão wave mosaic — refined stone tones so characters read clearly!
            c_w, c_wh = rc("cream", 5), rc("white", 6)
            c_k, c_kl = rc("stone", 2), rc("stone", 3)
            for y in range(16):
                for x in range(16):
                    wave = int(round(2.5 * math.sin(2.0 * math.pi * x / 16.0)))
                    band = (y + wave) % 8
                    h = _hash2d(x, y, 71 + var)
                    if band in (0, 1, 2):
                        px[x, y] = c_kl if h > 170 else c_k
                    else:
                        px[x, y] = c_wh if h > 180 else c_w
            return im

        if style == "sea_peranakan":
            # Warm sunlit terracotta & cream Peranakan five-foot-way tiles (harmonious mid-value contrast)
            c_grt = rc("cedar", 3)
            c_t_mid, c_t_hi = rc("cedar", 5), rc("cedar", 6)
            c_c_mid, c_c_hi = rc("cream", 4), rc("cream", 5)
            for y in range(16):
                for x in range(16):
                    if x % 8 == 0 or y % 8 == 0:
                        px[x, y] = c_grt
                    elif ((x // 8) + (y // 8)) % 2 == 0:
                        px[x, y] = c_c_hi if (x % 8 == 1 or y % 8 == 1) else c_c_mid
                    else:
                        px[x, y] = c_t_hi if (x % 8 == 1 or y % 8 == 1) else c_t_mid
            if var == 1:
                _px_set(im, 4, 4, rc("teal", 3))
                _px_set(im, 12, 12, rc("aka", 4))
            return im

        if style == "eu_limestone":
            # Warm cream limestone ashlar flagstones with mossy-stone seams
            c_grt, c_sh, c_mid, c_hi = ar[2], sr[3], sr[4], sr[5]
            for y in range(16):
                off = 4 if (y // 8) % 2 else 0
                for x in range(16):
                    lx = (x + off) % 8
                    ly = y % 8
                    if lx == 0 or ly == 0:
                        px[x, y] = c_grt
                    elif lx == 1 or ly == 1:
                        px[x, y] = c_hi
                    elif (x * 7 + y * 13 + var * 5) % 17 == 0:
                        px[x, y] = c_sh
                    else:
                        px[x, y] = c_mid
            return im

        if style == "af_sandstone":
            # Warm sandstone & terracotta pavers with golden ochre joints
            c_grt, c_sh, c_mid, c_hi = ar[1], sr[3], sr[4], sr[5]
            for y in range(16):
                off = 4 if (y // 4) % 2 else 0
                for x in range(16):
                    lx = (x + off) % 8
                    ly = y % 4
                    if lx == 0 or ly == 0:
                        px[x, y] = c_grt
                    elif ly == 1:
                        px[x, y] = c_hi
                    elif (x * 11 + y * 5 + var * 3) % 13 == 0:
                        px[x, y] = c_sh
                    else:
                        px[x, y] = c_mid
            return im

        if style == "global_travertine":
            # Sleek cream travertine marble pavers with subtle warm-gold seam inlay
            c_grt, c_mid, c_hi, c_sp = rc("straw", 3), sr[4], sr[5], ar[-1]
            for y in range(16):
                for x in range(16):
                    if x == 0 or y == 0:
                        px[x, y] = c_grt
                    elif x == 1 or y == 1:
                        px[x, y] = c_sp
                    elif x == 8 or y == 8:
                        px[x, y] = sr[3]
                    elif (x * 13 + y * 7 + var) % 19 == 0:
                        px[x, y] = c_hi
                    else:
                        px[x, y] = c_mid
            return im

        if style == "cn_rose_granite":
            # Warm rose-beige granite slabs with crisp running bond
            c_grt, c_sh, c_mid, c_hi = ar[2], sr[2], sr[3], sr[4]
            for y in range(16):
                off = 8 if y >= 8 else 0
                for x in range(16):
                    lx = (x + off) % 16
                    ly = y % 8
                    if ly == 0 or lx == 0:
                        px[x, y] = c_grt
                    elif ly == 1 or lx == 1:
                        px[x, y] = c_hi
                    elif (x * 5 + y * 11 + var * 7) % 17 == 0:
                        px[x, y] = c_sh
                    else:
                        px[x, y] = c_mid
            return im

        if style == "kp_monumental":
            # Formal crisp pale Pyongyang stone slabs with neat inner border
            c_grt, c_mid, c_hi, c_sp = sr[1], sr[3], sr[4], ar[-1]
            for y in range(16):
                for x in range(16):
                    if x == 0 or y == 0:
                        px[x, y] = c_grt
                    elif x == 1 or y == 1:
                        px[x, y] = c_sp
                    elif (x == 8 and y % 2 == 0) or (y == 8 and x % 2 == 0):
                        px[x, y] = sr[2]
                    elif (x * 9 + y * 13 + var * 3) % 23 == 0:
                        px[x, y] = c_hi
                    else:
                        px[x, y] = c_mid
            return im

        if style == "us_concrete_slab":
            # Large New York scored concrete square with crisp expansion joints
            c_grt, c_sh, c_mid, c_hi = sr[2], sr[3], sr[4], sr[5]
            for y in range(16):
                for x in range(16):
                    if x == 0 or y == 0:
                        px[x, y] = c_grt
                    elif x == 1 or y == 1:
                        px[x, y] = c_hi
                    elif (x * 13 + y * 29 + var * 11) % 19 == 0:
                        px[x, y] = c_sh
                    elif (x * 7 + y * 11 + var * 5) % 23 == 0:
                        px[x, y] = ar[4]
                    else:
                        px[x, y] = c_mid
            return im

        if style == "kr_granite":
            # Seoul modular grey-beige granite block paving (4x8 staggered)
            c_grt, c_sh, c_mid, c_hi = sr[2], sr[3], sr[4], sr[5]
            for y in range(16):
                off = 4 if (y // 4) % 2 else 0
                for x in range(16):
                    lx = (x + off) % 8
                    ly = y % 4
                    if lx == 0 or ly == 0:
                        px[x, y] = c_grt
                    elif ly == 1:
                        px[x, y] = c_hi
                    elif (x * 11 + y * 7 + var * 5) % 17 == 0:
                        px[x, y] = c_sh
                    else:
                        px[x, y] = c_mid
            return im

        # jp_grid: Crisp Japanese 8x8 cool-grey modular concrete sidewalk tiles
        c_grt, c_sh, c_mid, c_hi = ar[2], sr[2], sr[3], sr[4]
        for y in range(16):
            for x in range(16):
                if x % 8 == 0 or y % 8 == 0:
                    px[x, y] = c_grt
                elif x % 8 == 1 or y % 8 == 1:
                    px[x, y] = c_hi
                elif (x * 7 + y * 13 + var * 3) % 19 == 0:
                    px[x, y] = c_sh
                else:
                    px[x, y] = c_mid
        return im

    return build_one(0), build_one(1)


def make_plaza_tiles(theme: dict[str, Any]) -> tuple[Image.Image, Image.Image]:
    style = theme["plaza_style"]
    pr = ramp(theme["plaza_ramp"])

    def build_one(var: int) -> Image.Image:
        im = Image.new("RGBA", (16, 16), pr[4] if len(pr) > 4 else pr[-2])
        px = im.load()

        if style == "af_zellige":
            # Moroccan geometric terracotta, cream & teal star mosaic
            c_t, c_c, c_b, c_g = rc("aka", 4), rc("cream", 5), rc("teal", 3), rc("earth", 1)
            for y in range(16):
                for x in range(16):
                    d = abs((x % 8) - 3.5) + abs((y % 8) - 3.5)
                    if x % 8 == 0 or y % 8 == 0:
                        px[x, y] = c_g
                    elif d <= 1.5:
                        px[x, y] = c_b if var == 0 else rc("blue", 3)
                    elif d <= 3.0:
                        px[x, y] = c_c
                    else:
                        px[x, y] = c_t
            return im

        if style == "global_islamic_star":
            # Cream travertine with gold & teal octagonal star inlay
            c_bg, c_hi, c_gold, c_teal, c_grt = rc("cream", 4), rc("white", 6), rc("yellow", 4), rc("teal", 3), rc("straw", 2)
            for y in range(16):
                for x in range(16):
                    d = abs(x - 7.5) + abs(y - 7.5)
                    if x == 0 or y == 0:
                        px[x, y] = c_grt
                    elif d <= 2.0:
                        px[x, y] = c_teal if var == 0 else c_gold
                    elif d <= 3.5:
                        px[x, y] = c_gold
                    elif d <= 5.5:
                        px[x, y] = c_hi
                    else:
                        px[x, y] = c_bg
            return im

        if style == "sea_teal_tile":
            # Terracotta + cream + teal tropical courtyard tile
            c_t, c_c, c_tl, c_g = rc("aka", 4), rc("cream", 5), rc("teal", 4), rc("aka", 2)
            for y in range(16):
                for x in range(16):
                    if x % 8 == 0 or y % 8 == 0:
                        px[x, y] = c_g
                    elif (x % 8 in (3, 4)) and (y % 8 in (3, 4)):
                        px[x, y] = c_tl
                    elif ((x // 8) + (y // 8)) % 2 == var:
                        px[x, y] = c_t
                    else:
                        px[x, y] = c_c
            return im

        if style in ("us_brick_herring", "warm_brick", "latam_terracotta"):
            c_g = pr[2]
            c_sh = pr[3]
            c_mid = pr[min(len(pr) - 1, 4)]
            c_hi = pr[min(len(pr) - 1, 5)]
            for y in range(16):
                off = 4 if (y // 4) % 2 else 0
                for x in range(16):
                    lx = (x + off) % 8
                    ly = y % 4
                    if lx == 0 or ly == 0:
                        px[x, y] = c_g
                    elif ly == 1:
                        px[x, y] = c_hi
                    elif (x + y + var) % 5 == 0:
                        px[x, y] = c_sh
                    else:
                        px[x, y] = c_mid
            return im

        # Stone / granite / marble plaza patterns (kr, cn, eu, kp)
        c_g = pr[1]
        c_sh = pr[2]
        c_mid = pr[min(len(pr) - 1, 3)]
        c_hi = pr[min(len(pr) - 1, 4)]
        c_sp = pr[-1]
        for y in range(16):
            for x in range(16):
                if x % 8 == 0 or y % 8 == 0:
                    px[x, y] = c_g
                elif x % 8 == 1 or y % 8 == 1:
                    px[x, y] = c_sp
                elif style == "cn_courtyard" and x % 8 in (3, 4) and y % 8 in (3, 4):
                    px[x, y] = rc("brick", 4)
                elif ((x // 8) + (y // 8) + var) % 2 == 0:
                    px[x, y] = c_hi
                else:
                    px[x, y] = c_mid if (x + y) % 4 else c_sh
        return im

    return build_one(0), build_one(1)


def make_verge_tiles(theme: dict[str, Any]) -> list[Image.Image]:
    """Build 8 biome verge tiles (0..3 base ground, 4..5 tufts/pebbles, 6..7 flowers/accents)."""
    style = theme["verge_style"]
    vr = ramp(theme["verge_ramp"])
    ar = ramp(theme["verge_accent"])
    out: list[Image.Image] = []

    for idx in range(8):
        if style == "af_savanna":
            # Dry savanna golden-ochre earth & warm sand with sparse dry olive grass
            c0, c1, c2, c3 = vr[1], vr[2], vr[3], vr[4]
            im = Image.new("RGBA", (16, 16), c2)
            px = im.load()
            for y in range(16):
                for x in range(16):
                    h = _hash2d(x, y, 101 + idx)
                    if h < 28:
                        px[x, y] = c1
                    elif h > 224:
                        px[x, y] = c3
                    elif h > 210:
                        px[x, y] = rc("straw", 4)
                    else:
                        px[x, y] = c2
            if idx in (4, 5):
                # Dry savanna grass tufts
                for tx, ty in ((4, 6), (11, 12)) if idx == 4 else ((9, 5), (3, 11)):
                    _px_set(im, tx, ty, ar[1])
                    _px_set(im, tx - 1, ty - 1, ar[2])
                    _px_set(im, tx, ty - 1, ar[3])
                    _px_set(im, tx + 1, ty - 1, ar[2])
                    _px_set(im, tx, ty - 2, ar[4])
            elif idx in (6, 7):
                # Warm sandstone pebbles + sparse desert bloom
                for tx, ty in ((5, 5), (11, 10)) if idx == 6 else ((4, 11), (10, 4)):
                    _fill(im, tx, ty, tx + 2, ty + 2, rc("cedar", 5))
                    _px_set(im, tx + 1, ty + 1, c0)
                _px_set(im, 8, 8, rc("orange", 4))
                _px_set(im, 8, 9, ar[2])
            out.append(im)
            continue

        if style == "global_desert_sand":
            # Golden desert sand ripples + pale stone pebbles & oasis grass
            c1, c2, c3, c4 = vr[2], vr[3], vr[4], vr[5]
            im = Image.new("RGBA", (16, 16), c3)
            px = im.load()
            for y in range(16):
                for x in range(16):
                    h = _hash2d(x, y, 131 + idx)
                    wave = int(round(1.2 * math.sin(2.0 * math.pi * x / 16.0)))
                    band = (y + wave) % 8
                    if band == 0 and h < 170:
                        px[x, y] = c2
                    elif band == 1 and h > 90:
                        px[x, y] = c4
                    elif h < 16:
                        px[x, y] = c1
                    else:
                        px[x, y] = c3
            if idx in (4, 5):
                for tx, ty in ((5, 7), (12, 11)) if idx == 4 else ((10, 5), (4, 12)):
                    _px_set(im, tx, ty, ar[2])
                    _px_set(im, tx - 1, ty - 1, ar[4])
                    _px_set(im, tx, ty - 1, ar[5])
                    _px_set(im, tx + 1, ty - 1, ar[4])
            elif idx in (6, 7):
                for tx, ty in ((4, 4), (11, 11)):
                    _fill(im, tx, ty, tx + 2, ty + 1, rc("cream", 5))
                    _px_set(im, tx, ty + 1, c1)
                _px_set(im, 8, 7, rc("teal", 4))
                _px_set(im, 7, 8, ar[3])
            out.append(im)
            continue

        # Lush / formal / autumn / tropical grass biomes (organic non-periodic blades)
        c0 = vr[max(0, len(vr) - 5)]
        c1 = vr[max(0, len(vr) - 4)]
        c2 = vr[max(0, len(vr) - 3)]
        c3 = vr[max(0, len(vr) - 2)]
        c4 = vr[-1]
        im = Image.new("RGBA", (16, 16), c2)
        px = im.load()
        for y in range(16):
            for x in range(16):
                h = _hash2d(x, y, 157 + idx * 7)
                if h < 30:
                    px[x, y] = c1
                elif h > 220:
                    px[x, y] = c3
                elif h > 208:
                    px[x, y] = c4
                else:
                    px[x, y] = c2
        if idx in (4, 5):
            # Crisp 3px grass blade tufts
            pts = ((3, 6), (11, 11), (8, 4)) if idx == 4 else ((5, 11), (12, 5), (2, 13))
            for tx, ty in pts:
                _px_set(im, tx, ty, c0)
                _px_set(im, tx - 1, ty - 1, c3)
                _px_set(im, tx, ty - 1, c4)
                _px_set(im, tx + 1, ty - 1, c3)
        elif idx in (6, 7):
            # Regional flower / fallen-petal / autumn-leaf clusters!
            f_hi = ar[-1]
            f_mid = ar[-2]
            f_lo = ar[max(0, len(ar) - 3)]
            pts = ((4, 5), (11, 10), (7, 13)) if idx == 6 else ((10, 4), (4, 11), (13, 8))
            for tx, ty in pts:
                _px_set(im, tx, ty, f_hi)
                _px_set(im, tx + 1, ty, f_mid)
                _px_set(im, tx, ty + 1, f_lo)
                _px_set(im, tx - 1, ty + 1, c0)
        out.append(im)

    return out


def make_curb_tiles(
    theme: dict[str, Any],
    sidewalk: Image.Image,
    road: Image.Image,
) -> dict[str, Image.Image]:
    """Generate 8 seamless curb transition tiles (n, s, w, e, nw, ne, sw, se).

    Row 2 (curb_n): sidewalk on top (y=0..8), curb face (y=9..12), road gutter (y=13..15)
    Row 9 (curb_s): road gutter (y=0..2), curb top (y=3..6), sidewalk on bottom (y=7..15)
    Col 2 (curb_w): sidewalk on left (x=0..8), curb edge (x=9..12), road gutter (x=13..15)
    Col 9 (curb_e): road gutter (x=0..2), curb edge (x=3..6), sidewalk on right (x=7..15)
    """
    cr = ramp(theme["curb_ramp"])
    style = theme["curb_style"]
    c_hi = cr[-1]
    c_mid = cr[-2]
    c_sh = cr[max(0, len(cr) - 4)]
    c_gut = ramp(theme["road_ramp"])[0]
    kp_blk = rc("kuro", 1)
    us_yel = rc("yellow", 4)
    us_yel_hi = rc("yellow", 5)

    def curb_color(pos: int, face: str) -> tuple[int, int, int, int]:
        if style == "kp_zebra_curb":
            blk = (pos // 4) % 2 == 1
            if face == "hi":
                return rc("kuro", 3) if blk else rc("white", 6)
            if face == "mid":
                return kp_blk if blk else rc("white", 5)
            return rc("kuro", 0) if blk else rc("coolwhite", 2)
        if style == "us_yellow_curb":
            if face == "hi":
                return us_yel_hi
            if face == "mid":
                return us_yel
            return rc("yellow", 2)
        if face == "hi":
            return c_hi
        if face == "mid":
            return c_mid
        return c_sh

    sw_px = sidewalk.load()
    rd_px = road.load()

    def build_straight(kind: str) -> Image.Image:
        im = Image.new("RGBA", (16, 16))
        px = im.load()
        for y in range(16):
            for x in range(16):
                if kind == "curb_n":
                    if y < 9:
                        px[x, y] = sw_px[x, y]
                    elif y == 9:
                        px[x, y] = curb_color(x, "hi")
                    elif y == 10:
                        px[x, y] = curb_color(x, "mid")
                    elif y in (11, 12):
                        px[x, y] = curb_color(x, "sh") if x % 8 != 0 else c_gut
                    elif y == 13:
                        px[x, y] = c_gut
                    else:
                        px[x, y] = rd_px[x, y]
                elif kind == "curb_s":
                    if y < 2:
                        px[x, y] = rd_px[x, y]
                    elif y == 2:
                        px[x, y] = c_gut
                    elif y == 3:
                        px[x, y] = curb_color(x, "hi")
                    elif y in (4, 5):
                        px[x, y] = curb_color(x, "mid") if x % 8 != 0 else c_sh
                    elif y == 6:
                        px[x, y] = curb_color(x, "sh")
                    else:
                        px[x, y] = sw_px[x, y]
                elif kind == "curb_w":
                    if x < 9:
                        px[x, y] = sw_px[x, y]
                    elif x == 9:
                        px[x, y] = curb_color(y, "hi")
                    elif x in (10, 11):
                        px[x, y] = curb_color(y, "mid") if y % 8 != 0 else c_sh
                    elif x == 12:
                        px[x, y] = curb_color(y, "sh")
                    elif x == 13:
                        px[x, y] = c_gut
                    else:
                        px[x, y] = rd_px[x, y]
                else:  # curb_e
                    if x < 2:
                        px[x, y] = rd_px[x, y]
                    elif x == 2:
                        px[x, y] = c_gut
                    elif x == 3:
                        px[x, y] = curb_color(y, "hi")
                    elif x in (4, 5):
                        px[x, y] = curb_color(y, "mid") if y % 8 != 0 else c_sh
                    elif x == 6:
                        px[x, y] = curb_color(y, "sh")
                    else:
                        px[x, y] = sw_px[x, y]
        return im

    def build_corner(kind: str) -> Image.Image:
        # Rounded intersection corner transitioning sidewalk corner -> road
        im = Image.new("RGBA", (16, 16))
        px = im.load()
        # Circle center sits on the sidewalk side so the arc matches straight curbs at edges
        # curb_nw (r2, c2): sidewalk top-left (x<9, y<9), road bottom-right
        # curb_ne (r2, c9): sidewalk top-right (x>=7, y<9), road bottom-left
        # curb_sw (r9, c2): sidewalk bottom-left (x<9, y>=7), road top-right
        # curb_se (r9, c9): sidewalk bottom-right (x>=7, y>=7), road top-left
        cx = 0.0 if kind in ("curb_nw", "curb_sw") else 15.0
        cy = 0.0 if kind in ("curb_nw", "curb_ne") else 15.0
        for y in range(16):
            for x in range(16):
                dist = math.hypot(x - cx, y - cy)
                arc_pos = int(abs(math.atan2(y - cy, x - cx)) * 10.0)
                if dist < 9.0:
                    px[x, y] = sw_px[x, y]
                elif dist < 10.2:
                    px[x, y] = curb_color(arc_pos, "hi")
                elif dist < 11.6:
                    px[x, y] = curb_color(arc_pos, "mid")
                elif dist < 12.8:
                    px[x, y] = curb_color(arc_pos, "sh")
                elif dist < 13.8:
                    px[x, y] = c_gut
                else:
                    px[x, y] = rd_px[x, y]
        return im

    return {
        "curb_n": build_straight("curb_n"),
        "curb_s": build_straight("curb_s"),
        "curb_w": build_straight("curb_w"),
        "curb_e": build_straight("curb_e"),
        "curb_nw": build_corner("curb_nw"),
        "curb_ne": build_corner("curb_ne"),
        "curb_sw": build_corner("curb_sw"),
        "curb_se": build_corner("curb_se"),
    }


# ---------------------------------------------------------------------------
# 2. Regional Trees (3x4 = 48x64px, trunk centered at x=24, base row y=48..63)
# ---------------------------------------------------------------------------

def _draw_trunk_and_shadow(
    im: Image.Image,
    *,
    trunk_ramp: str = "wood",
    top_y: int = 34,
    bot_y: int = 59,
    half_w: int = 3,
    curve_dx: int = 0,
    shadow_col: tuple[int, int, int, int] | None = None,
) -> None:
    tr = ramp(trunk_ramp)
    c_out, c_sh, c_mid, c_hi = tr[0], tr[1], tr[2], tr[min(len(tr) - 1, 4)]
    sh = shadow_col or rc("asphalt", 1)
    # Soft grounded shadow oval on bottom row (y=56..62)
    _ellipse(im, 24, 59, 13, 3.5, sh)
    # Trunk with flared roots at base
    for y in range(top_y, bot_y + 1):
        t = (y - top_y) / max(1, bot_y - top_y)
        cx = 24 + int(round(curve_dx * math.sin(t * math.pi)))
        hw = half_w + (2 if y >= bot_y - 2 else (1 if y >= bot_y - 5 else 0))
        for x in range(cx - hw, cx + hw + 1):
            if x == cx - hw or x == cx + hw:
                _px_set(im, x, y, c_out)
            elif x < cx:
                _px_set(im, x, y, c_hi if (x + y) % 3 else c_mid)
            elif x == cx:
                _px_set(im, x, y, c_mid)
            else:
                _px_set(im, x, y, c_sh)


def _draw_palm_tree(
    im: Image.Image,
    *,
    trunk_ramp: str,
    frond_ramp: str,
    accent_col: tuple[int, int, int, int],
    tall_royal: bool = False,
    curve_dx: int = 3,
) -> None:
    tr = ramp(trunk_ramp)
    fr = ramp(frond_ramp)
    _ellipse(im, 24, 59, 12, 3.2, rc("asphalt", 1))
    # Ringed palm trunk
    top_y = 20 if tall_royal else 22
    bot_y = 59
    for y in range(top_y, bot_y + 1):
        t = (y - top_y) / max(1, bot_y - top_y)
        cx = 24 + int(round(curve_dx * math.sin(t * math.pi)))
        hw = 2 if not tall_royal else (2 if y < 44 else 3)
        if y >= bot_y - 2:
            hw += 1
        ring = (y % 4 == 0)
        for x in range(cx - hw, cx + hw + 1):
            if x == cx - hw or x == cx + hw:
                _px_set(im, x, y, tr[0])
            elif ring:
                _px_set(im, x, y, tr[1])
            elif x < cx:
                _px_set(im, x, y, tr[-2] if tall_royal else tr[min(len(tr) - 1, 4)])
            else:
                _px_set(im, x, y, tr[2])

    # Crownshaft for royal palm
    if tall_royal:
        _fill(im, 21, 16, 27, 23, fr[2])
        _fill(im, 22, 16, 25, 23, fr[4])

    # Fruit / coconut / date clusters under fronds
    hx, hy = 24, top_y
    for dx, dy in ((-3, 2), (2, 2), (0, 4), (-2, 4), (3, 4)):
        _fill(im, hx + dx - 1, hy + dy, hx + dx + 1, hy + dy + 2, accent_col)

    # 8 arching palm fronds radiating from crown (hx, hy)
    fronds = [
        (-18, -6, -10, -14),
        (-20, 4, -12, -5),
        (-14, 14, -10, 4),
        (18, -6, 10, -14),
        (20, 4, 12, -5),
        (14, 14, 10, 4),
        (-8, -15, -4, -12),
        (8, -15, 4, -12),
    ]
    c_out, c_sh, c_mid, c_hi, c_sp = fr[0], fr[1], fr[2], fr[min(len(fr) - 1, 4)], fr[-1]
    for ex, ey, mx, my in fronds:
        steps = 22
        for i in range(steps + 1):
            t = i / steps
            # Quadratic bezier from (hx, hy) -> (hx+mx, hy+my) -> (hx+ex, hy+ey)
            bx = (1 - t) ** 2 * hx + 2 * (1 - t) * t * (hx + mx) + t ** 2 * (hx + ex)
            by = (1 - t) ** 2 * hy + 2 * (1 - t) * t * (hy + my) + t ** 2 * (hy + ey)
            ix, iy = int(round(bx)), int(round(by))
            # Leaflets hanging down from spine
            leaf_len = int(round(4.5 * math.sin(t * math.pi) + 1))
            for k in range(leaf_len):
                col = c_sp if (k == 0 and t < 0.6) else (c_hi if k <= 1 else (c_mid if k <= 2 else c_sh))
                _px_set(im, ix, iy + k, col)
                if k == leaf_len - 1:
                    _px_set(im, ix, iy + k + 1, c_out)
            _px_set(im, ix, iy - 1, c_hi if by < hy else c_mid)


def make_tree(kind: str) -> Image.Image:
    im = Image.new("RGBA", (48, 64), TRANSPARENT)

    if kind == "coconut_palm":
        _draw_palm_tree(im, trunk_ramp="cedar", frond_ramp="green", accent_col=rc("cedar", 2), curve_dx=3)
        return im

    if kind == "date_palm":
        _draw_palm_tree(im, trunk_ramp="wood", frond_ramp="midori", accent_col=rc("orange", 4), curve_dx=-2)
        return im

    if kind == "date_palm_gold":
        _draw_palm_tree(im, trunk_ramp="cedar", frond_ramp="midori", accent_col=rc("yellow", 4), curve_dx=2)
        return im

    if kind == "royal_palm":
        _draw_palm_tree(im, trunk_ramp="coolwhite", frond_ramp="green", accent_col=rc("green", 2), tall_royal=True, curve_dx=1)
        return im

    if kind == "acacia":
        # Iconic flat-topped African savanna umbrella acacia!
        tr = ramp("wood")
        mr = ramp("moss")
        _ellipse(im, 24, 59, 14, 3.2, rc("earth", 0))
        # Forked trunk + wide angled branches
        _draw_trunk_and_shadow(im, trunk_ramp="wood", top_y=33, bot_y=59, half_w=2, shadow_col=rc("earth", 0))
        for bx in range(-12, 13):
            by = 34 - abs(bx) // 2
            _fill(im, 24 + bx - 1, by, 24 + bx + 1, by + 2, tr[1])
            _px_set(im, 24 + bx, by, tr[3])
        # Wide flat layered savanna canopy
        for cx, cy, rx, ry, sd in (
            (13, 25, 11, 5.5, 1),
            (35, 25, 11, 5.5, 2),
            (24, 21, 16, 6.0, 3),
            (18, 17, 10, 4.5, 4),
            (30, 17, 10, 4.5, 5),
        ):
            _shaded_blob(im, cx, cy, rx, ry, mr[0], mr[1], mr[2], mr[3], mr[4], seed=sd)
        return im

    if kind == "willow":
        # Graceful Chinese weeping willow with hanging green frond curtains
        _draw_trunk_and_shadow(im, trunk_ramp="wood", top_y=30, bot_y=59, half_w=3)
        fr = ramp("foliage")
        lr = ramp("lawn")
        for cx, cy, rx, ry, sd in (
            (24, 18, 15, 10, 1),
            (13, 24, 10, 9, 2),
            (35, 24, 10, 9, 3),
            (24, 12, 11, 7, 4),
        ):
            _shaded_blob(im, cx, cy, rx, ry, fr[0], fr[2], fr[3], fr[4], fr[5], seed=sd)
        # Hanging willow curtains down to y=47..52
        for x in range(7, 42, 2):
            drop = 45 + ((x * 7) % 8) - (abs(x - 24) // 5)
            start_y = 22 + (abs(x - 24) // 3)
            for y in range(start_y, min(53, drop)):
                col = fr[5] if x < 22 and y < 34 else (lr[4] if (x + y) % 3 else fr[3])
                if y >= drop - 2:
                    col = fr[1]
                _px_set(im, x, y, col)
                if (x + y) % 4 == 0:
                    _px_set(im, x + 1, y, fr[2])
        return im

    if kind == "bamboo":
        # Tall Chinese jade bamboo grove clump
        _ellipse(im, 24, 59, 12, 3.2, rc("asphalt", 1))
        gr = ramp("green")
        fr = ramp("foliage")
        stalks = [(16, 14), (21, 9), (25, 12), (30, 10), (34, 16)]
        for sx, top_y in stalks:
            for y in range(top_y, 59):
                seg = (y % 6 == 0)
                _px_set(im, sx - 1, y, gr[0])
                _px_set(im, sx, y, rc("straw", 4) if seg else gr[4])
                _px_set(im, sx + 1, y, gr[2] if not seg else gr[1])
                _px_set(im, sx + 2, y, gr[0])
        # Feathery bamboo leaf sprays
        for cx, cy, rx, ry, sd in (
            (14, 22, 8, 5, 1),
            (24, 14, 11, 6, 2),
            (34, 20, 9, 5, 3),
            (19, 32, 8, 4.5, 4),
            (30, 30, 8, 4.5, 5),
            (24, 24, 10, 5, 6),
        ):
            _shaded_blob(im, cx, cy, rx, ry, fr[0], fr[2], fr[3], fr[4], fr[5], seed=sd)
        return im

    if kind == "cypress":
        # Mediterranean twin tall columnar European cypresses
        mr = ramp("midori")
        gr = ramp("green")
        _ellipse(im, 24, 59, 12, 3.2, rc("asphalt", 1))
        for cx, top_y, rx_max, sd in ((18, 9, 6.5, 1), (31, 14, 6.0, 2)):
            # Short trunk
            _fill(im, cx - 1, 52, cx + 2, 59, rc("wood", 2))
            _fill(im, cx - 2, 54, cx - 1, 59, rc("wood", 0))
            _fill(im, cx + 2, 54, cx + 3, 59, rc("wood", 0))
            for y in range(top_y, 54):
                t = (y - top_y) / max(1, 54 - top_y)
                rx = max(1.2, rx_max * math.sin(math.pow(t, 0.72) * math.pi * 0.92))
                for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                    dx = (x - cx) / max(0.5, rx)
                    if abs(dx) > 1.0:
                        continue
                    if abs(dx) > 0.78 or y == top_y:
                        _px_set(im, x, y, mr[0])
                    elif dx < -0.15:
                        _px_set(im, x, y, gr[3] if (x + y + sd) % 3 else mr[4])
                    elif dx < 0.3:
                        _px_set(im, x, y, mr[2])
                    else:
                        _px_set(im, x, y, mr[1])
        return im

    if kind == "kp_pine":
        # Formal tiered Korean pine tree
        _draw_trunk_and_shadow(im, trunk_ramp="darkwood", top_y=30, bot_y=59, half_w=3)
        mr = ramp("midori")
        gr = ramp("green")
        for cx, cy, rx, ry, sd in (
            (24, 41, 15, 5.5, 1),
            (24, 32, 13, 5.5, 2),
            (24, 23, 11, 5.5, 3),
            (24, 14, 8, 5.0, 4),
            (24, 8, 4.5, 4.0, 5),
        ):
            _shaded_blob(im, cx, cy, rx, ry, mr[0], mr[1], mr[2], gr[3], mr[5], seed=sd)
        return im

    if kind == "kp_poplar":
        # Tall crisp formal avenue poplar
        _draw_trunk_and_shadow(im, trunk_ramp="stone", top_y=36, bot_y=59, half_w=2)
        fr = ramp("foliage")
        for cx, cy, rx, ry, sd in (
            (24, 34, 11, 10, 1),
            (24, 22, 10, 11, 2),
            (24, 12, 7.5, 8, 3),
        ):
            _shaded_blob(im, cx, cy, rx, ry, fr[0], fr[1], fr[3], fr[4], fr[5], seed=sd)
        return im

    if kind == "banyan":
        # Wide sprawling tropical banyan with hanging aerial roots
        _draw_trunk_and_shadow(im, trunk_ramp="wood", top_y=32, bot_y=59, half_w=4)
        # Hanging aerial roots flanking trunk
        for rx in (14, 18, 30, 34):
            _fill(im, rx, 34, rx + 1, 56, rc("wood", 2))
            _px_set(im, rx, 56, rc("wood", 0))
        gr = ramp("green")
        fr = ramp("foliage")
        for cx, cy, rx, ry, sd in (
            (13, 28, 11, 8, 1),
            (35, 28, 11, 8, 2),
            (24, 23, 16, 11, 3),
            (18, 15, 11, 7.5, 4),
            (31, 16, 10, 7.5, 5),
        ):
            _shaded_blob(im, cx, cy, rx, ry, gr[0], gr[1], gr[2], fr[4], fr[5], seed=sd)
        return im

    # Rich broadleaf / flowering canopies (sakura, ginkgo, zelkova, red_maple, london_plane, linden, jacaranda, olive_tree)
    _draw_trunk_and_shadow(
        im,
        trunk_ramp="stone" if kind == "olive_tree" else "wood",
        top_y=32,
        bot_y=59,
        half_w=3,
    )
    pal_map = {
        "sakura": (rc("pink", 0), rc("pink", 2), rc("pink", 3), rc("pink", 4), rc("pink", 5)),
        "ginkgo": (rc("orange", 0), rc("yellow", 1), rc("yellow", 3), rc("yellow", 4), rc("yellow", 5)),
        "zelkova": (rc("foliage", 0), rc("foliage", 2), rc("foliage", 3), rc("foliage", 4), rc("foliage", 5)),
        "red_maple": (rc("maple", 0), rc("maple", 2), rc("red", 3), rc("orange", 3), rc("orange", 4)),
        "london_plane": (rc("midori", 0), rc("midori", 2), rc("foliage", 3), rc("foliage", 4), rc("lawn", 5)),
        "linden": (rc("midori", 0), rc("midori", 2), rc("midori", 3), rc("midori", 4), rc("midori", 5)),
        "jacaranda": (rc("navy", 1), rc("navy", 3), rc("pink", 2), rc("pink", 4), rc("pink", 5)),
        "olive_tree": (rc("midori", 0), rc("moss", 2), rc("midori", 4), rc("midori", 5), rc("midori", 6)),
    }
    c_out, c_sh, c_mid, c_hi, c_sp = pal_map[kind]
    blobs = (
        [(24, 24, 15, 13, 1), (13, 27, 9, 8, 2), (35, 27, 9, 8, 3), (24, 14, 11, 8, 4)]
        if kind == "linden"
        else [(14, 28, 10, 8.5, 1), (34, 28, 10, 8.5, 2), (24, 22, 15, 11, 3), (17, 15, 10, 7.5, 4), (31, 16, 10, 7.5, 5), (24, 11, 8, 5.5, 6)]
    )
    for cx, cy, rx, ry, sd in blobs:
        _shaded_blob(im, cx, cy, rx, ry, c_out, c_sh, c_mid, c_hi, c_sp, seed=sd)

    # Extra blossom sparkle / leaf detail for sakura & jacaranda
    if kind in ("sakura", "jacaranda"):
        spark = rc("white", 6) if kind == "sakura" else rc("blue", 4)
        for bx, by in ((14, 17), (22, 12), (30, 18), (18, 26), (27, 23), (35, 25)):
            _px_set(im, bx, by, spark)
    return im


# ---------------------------------------------------------------------------
# 3. Regional Streetlamps (1x3 = 16x48px) & Park Lamps (1x2 = 16x32px)
# ---------------------------------------------------------------------------

def make_street_lamp(kind: str, *, park: bool = False) -> Image.Image:
    h = 32 if park else 48
    im = Image.new("RGBA", (16, h), TRANSPARENT)
    base_y = h - 4

    # Ground shadow
    _ellipse(im, 8, base_y + 1, 5, 2, rc("asphalt", 1))

    if kind == "cn_red_lantern":
        # Dark iron post + glowing red Chinese silk lantern with gold tassel!
        pole_hi, pole_lo = rc("kuro", 4), rc("kuro", 1)
        _fill(im, 7, 10, 9, base_y, pole_lo)
        _fill(im, 7, 10, 8, base_y, pole_hi)
        _fill(im, 5, base_y - 3, 11, base_y + 1, pole_lo)
        _fill(im, 6, base_y - 2, 10, base_y, rc("red", 2))
        # Curved ornate red-gold bracket
        _fill(im, 4, 8, 13, 10, rc("yellow", 3))
        _px_set(im, 3, 9, rc("yellow", 4))
        _px_set(im, 13, 9, rc("yellow", 4))
        # Glowing red lantern body
        ly = 10 if park else 11
        _ellipse(im, 8, ly + 4, 4.5, 4.5, rc("red", 3))
        _ellipse(im, 7.5, ly + 3.5, 3.0, 3.0, rc("red", 4))
        _ellipse(im, 7.5, ly + 3.0, 1.5, 1.5, rc("yellow", 5))
        _fill(im, 6, ly, 10, ly + 1, rc("yellow", 4))
        _fill(im, 6, ly + 8, 10, ly + 9, rc("yellow", 4))
        # Hanging red-gold tassel
        _fill(im, 7, ly + 9, 9, ly + 12, rc("orange", 4))
        _outline_sprite(im, rc("kuro", 0), skip_rows={base_y + 1, base_y + 2})
        return im

    if kind == "eu_double_globe":
        # Ornate dark-green/iron Parisian Haussmann double-globe lamp
        p_out, p_mid, p_hi = rc("midori", 0), rc("midori", 1), rc("midori", 3)
        _fill(im, 7, 11, 9, base_y, p_mid)
        _fill(im, 7, 11, 8, base_y, p_hi)
        _fill(im, 5, base_y - 4, 11, base_y + 1, p_mid)
        _fill(im, 6, base_y - 3, 9, base_y, p_hi)
        # Twin crossbar arms
        _fill(im, 3, 11, 13, 13, p_mid)
        _fill(im, 4, 11, 12, 12, p_hi)
        # Twin warm globes
        for gx in (4, 12):
            _ellipse(im, gx, 8, 2.8, 3.0, rc("cream", 4))
            _ellipse(im, gx - 0.5, 7.5, 1.8, 1.8, rc("yellow", 5))
            _fill(im, gx - 2, 5, gx + 2, 6, p_out)
        _outline_sprite(im, p_out, skip_rows={base_y + 1, base_y + 2})
        return im

    if kind == "kp_twin_globe":
        # Monumental Pyongyang white-and-silver twin-globe boulevard lamp
        _fill(im, 7, 10, 9, base_y, rc("coolwhite", 2))
        _fill(im, 7, 10, 8, base_y, rc("white", 6))
        _fill(im, 5, base_y - 4, 11, base_y + 1, rc("coolwhite", 3))
        _fill(im, 6, base_y - 3, 10, base_y, rc("white", 6))
        _fill(im, 3, 10, 13, 12, rc("white", 5))
        for gx in (4, 12):
            _ellipse(im, gx, 7, 2.8, 2.8, rc("white", 6))
            _ellipse(im, gx, 7, 1.5, 1.5, rc("yellow", 5))
        _outline_sprite(im, rc("coolwhite", 0), skip_rows={base_y + 1, base_y + 2})
        return im

    if kind == "global_white_gold":
        # Sleek white-and-gold modern architectural arch streetlamp
        _fill(im, 7, 9, 9, base_y, rc("cream", 4))
        _fill(im, 7, 9, 8, base_y, rc("white", 6))
        _fill(im, 5, base_y - 3, 11, base_y + 1, rc("cream", 5))
        _fill(im, 5, base_y - 4, 11, base_y - 3, rc("yellow", 4))
        # Sweeping white & gold wing luminaire
        _fill(im, 3, 6, 14, 9, rc("white", 6))
        _fill(im, 3, 5, 14, 6, rc("yellow", 4))
        _fill(im, 4, 9, 13, 10, rc("yellow", 5))
        _outline_sprite(im, rc("cream", 0), skip_rows={base_y + 1, base_y + 2})
        return im

    if kind == "sea_teal_lantern":
        # Colonial teal wrought-iron lantern lamp
        _fill(im, 7, 11, 9, base_y, rc("teal", 1))
        _fill(im, 7, 11, 8, base_y, rc("teal", 3))
        _fill(im, 5, base_y - 4, 11, base_y + 1, rc("teal", 1))
        _fill(im, 6, base_y - 3, 9, base_y, rc("teal", 3))
        # Hexagonal warm lantern head
        _fill(im, 5, 6, 11, 11, rc("yellow", 4))
        _fill(im, 6, 7, 10, 10, rc("yellow", 5))
        _fill(im, 4, 5, 12, 6, rc("teal", 2))
        _fill(im, 6, 3, 10, 5, rc("teal", 3))
        _outline_sprite(im, rc("teal", 0), skip_rows={base_y + 1, base_y + 2})
        return im

    if kind == "af_bronze_lantern":
        # Warm bronze/copper Moroccan pierced lantern streetlamp
        _fill(im, 7, 11, 9, base_y, rc("cha", 2))
        _fill(im, 7, 11, 8, base_y, rc("cha", 4))
        _fill(im, 5, base_y - 3, 11, base_y + 1, rc("cha", 2))
        _fill(im, 6, base_y - 2, 10, base_y, rc("orange", 3))
        # Dome-capped lantern
        _fill(im, 5, 7, 11, 12, rc("orange", 4))
        _fill(im, 6, 8, 10, 11, rc("yellow", 5))
        _ellipse(im, 8, 6, 3.5, 2.2, rc("cha", 4))
        _px_set(im, 8, 3, rc("yellow", 4))
        _outline_sprite(im, rc("cha", 0), skip_rows={base_y + 1, base_y + 2})
        return im

    if kind == "latam_colonial_scroll":
        # Ornate black colonial wrought-iron scroll streetlamp
        _fill(im, 7, 10, 9, base_y, rc("kuro", 1))
        _fill(im, 7, 10, 8, base_y, rc("kuro", 3))
        _fill(im, 5, base_y - 4, 11, base_y + 1, rc("kuro", 1))
        # Decorative iron scroll + warm colonial amber lantern
        _fill(im, 4, 12, 12, 13, rc("kuro", 2))
        _px_set(im, 4, 11, rc("kuro", 3))
        _px_set(im, 12, 11, rc("kuro", 3))
        _fill(im, 5, 5, 11, 10, rc("orange", 4))
        _fill(im, 6, 6, 10, 9, rc("yellow", 5))
        _fill(im, 4, 4, 12, 5, rc("kuro", 2))
        _px_set(im, 8, 3, rc("kuro", 3))
        _outline_sprite(im, rc("kuro", 0), skip_rows={base_y + 1, base_y + 2})
        return im

    if kind == "us_cast_iron":
        # Classic NYC fluted cast-iron gooseneck lamp
        _fill(im, 7, 8, 9, base_y, rc("kuro", 2))
        _fill(im, 7, 8, 8, base_y, rc("steel", 4))
        _fill(im, 5, base_y - 4, 11, base_y + 1, rc("kuro", 1))
        _fill(im, 6, base_y - 3, 9, base_y, rc("steel", 3))
        # Gooseneck crook to right
        _fill(im, 7, 6, 12, 8, rc("steel", 4))
        _fill(im, 10, 8, 14, 10, rc("kuro", 2))
        _fill(im, 11, 10, 14, 12, rc("yellow", 5))
        _outline_sprite(im, rc("kuro", 0), skip_rows={base_y + 1, base_y + 2})
        return im

    if kind == "kr_modern_arc":
        # Modern Seoul silver-grey curved-arm LED streetlamp
        _fill(im, 7, 9, 9, base_y, rc("steel", 3))
        _fill(im, 7, 9, 8, base_y, rc("steel", 5))
        _fill(im, 6, base_y - 3, 10, base_y + 1, rc("steel", 2))
        _fill(im, 4, 6, 13, 8, rc("steel", 5))
        _fill(im, 4, 8, 12, 9, rc("coolwhite", 5))
        _outline_sprite(im, rc("steel", 0), skip_rows={base_y + 1, base_y + 2})
        return im

    # jp_cobra: Slim grey Japanese steel cobra-head streetlamp
    _fill(im, 7, 8, 9, base_y, rc("steel", 3))
    _fill(im, 7, 8, 8, base_y, rc("coolwhite", 4))
    _fill(im, 6, base_y - 2, 10, base_y + 1, rc("steel", 2))
    _fill(im, 7, 6, 14, 8, rc("coolwhite", 4))
    _fill(im, 10, 8, 14, 9, rc("yellow", 5))
    _outline_sprite(im, rc("steel", 0), skip_rows={base_y + 1, base_y + 2})
    return im


# ---------------------------------------------------------------------------
# 4. Regional Park Centerpiece / Fountain (4x4 = 64x64px, top corners empty)
# ---------------------------------------------------------------------------

def make_fountain(kind: str) -> Image.Image:
    im = Image.new("RGBA", (64, 64), TRANSPARENT)
    w_deep, w_mid, w_hi, w_sp = rc("glass", 2), rc("glass", 4), rc("glass", 5), rc("white", 6)

    # Color presets for basin/rim/pedestal
    presets = {
        "jp_pond": ("stone", "midori", "aka"),
        "kr_granite_tier": ("concrete", "coolwhite", "steel"),
        "cn_lotus_pond": ("brick", "red", "yellow"),
        "us_brick_fountain": ("brick", "stone", "yellow"),
        "eu_classical": ("cream", "stone", "white"),
        "sea_lotus_bowl": ("aka", "teal", "pink"),
        "kp_marble_step": ("coolwhite", "white", "blue"),
        "af_zellige_fountain": ("teal", "aka", "cream"),
        "latam_colonial_fountain": ("rooftile", "cream", "kuro"),
        "global_star_marble": ("cream", "yellow", "teal"),
    }
    r_main, r_trim, r_acc = presets[kind]
    bm = ramp(r_main)
    bt = ramp(r_trim)
    ba = ramp(r_acc)

    cx, cy = 32, 36
    # Ground shadow
    _ellipse(im, cx, cy + 16, 26, 10, rc("asphalt", 1))

    # Outer 3/4 rim (note top-left/right 16x16 corners stay empty to match mc-prop-fountain-a!)
    if kind in ("cn_lotus_pond", "af_zellige_fountain", "global_star_marble"):
        # Octagonal / geometric stone basin
        for y in range(18, 59):
            for x in range(6, 58):
                dx, dy = abs(x - cx), abs(y - cy) * 1.15
                d = max(dx, dy, (dx + dy) * 0.72)
                if d <= 24:
                    if y > cy + 6 and d > 19.5:
                        _px_set(im, x, y, bm[1] if x > cx else bm[2])
                    elif d > 22.2:
                        _px_set(im, x, y, bm[0])
                    elif d > 19.5:
                        _px_set(im, x, y, bt[-2] if (x + y) % 4 == 0 else bm[-2])
                    elif d > 18.0:
                        _px_set(im, x, y, bm[1])
                    else:
                        # Water pool with ripples
                        rip = (abs(int(math.hypot(x - cx, (y - cy) * 1.3))) % 5 == 0)
                        _px_set(im, x, y, w_hi if rip else (w_mid if y < cy + 4 else w_deep))
    elif kind == "jp_pond":
        # Naturalistic Japanese stone-ringed garden pond with stepping stones & bamboo spout
        _ellipse(im, cx, cy + 2, 25, 19, bm[1])
        _ellipse(im, cx, cy, 24, 18, bm[4])
        _ellipse(im, cx, cy + 1, 20, 14, w_deep)
        _ellipse(im, cx, cy, 18, 12, w_mid)
        # Boulders around rim
        for bx, by, brx, bry in ((14, 24, 5, 4), (50, 26, 5, 4), (11, 43, 5, 4), (52, 44, 5, 4), (24, 52, 6, 4), (41, 51, 5, 4)):
            _shaded_blob(im, bx, by, brx, bry, bm[0], bm[2], bm[4], bm[5], bm[6])
        # Koi + lily pads
        for lx, ly in ((22, 38), (42, 34), (37, 44)):
            _ellipse(im, lx, ly, 3.5, 2.5, rc("foliage", 4))
            _px_set(im, lx + 1, ly, rc("pink", 4))
        _fill(im, 26, 42, 29, 43, rc("orange", 4))
        _fill(im, 40, 39, 43, 40, rc("red", 4))
    else:
        # Classic round 3/4 tiered basin (kr, us, eu, sea, kp, latam)
        _ellipse(im, cx, cy + 5, 25, 18, bm[0])
        _ellipse(im, cx, cy + 4, 24, 17, bm[2])
        _ellipse(im, cx, cy, 24, 16, bm[-2])
        _ellipse(im, cx, cy - 1, 23, 15, bm[-1])
        _ellipse(im, cx, cy + 1, 19, 12, bm[1])
        _ellipse(im, cx, cy + 2, 18, 11, w_mid)
        _ellipse(im, cx, cy + 4, 16, 9, w_deep)
        # Concentric water ripples
        for r_ring in (7, 12):
            for ang in range(0, 360, 12):
                rx = int(round(cx + r_ring * math.cos(math.radians(ang))))
                ry = int(round(cy + 2 + r_ring * 0.55 * math.sin(math.radians(ang))))
                _px_set(im, rx, ry, w_hi)

    # Central pedestal / stone lantern / multi-tier water jet
    if kind == "jp_pond":
        # Stone Toro lantern in pond center
        _fill(im, 28, 22, 36, 36, bm[3])
        _fill(im, 29, 22, 33, 36, bm[5])
        _fill(im, 29, 16, 35, 22, rc("yellow", 4))
        _fill(im, 30, 17, 34, 21, rc("yellow", 5))
        _fill(im, 26, 13, 38, 16, bm[4])
        _fill(im, 28, 10, 36, 13, bm[5])
        _px_set(im, 32, 9, bm[6])
    else:
        # Sculpted tiered center pedestal
        _fill(im, 28, 22, 36, 38, bm[3])
        _fill(im, 29, 22, 32, 38, bm[-1])
        _ellipse(im, cx, 24, 10, 4.5, bt[-2])
        _ellipse(im, cx, 23, 9, 3.5, bt[-1])
        _ellipse(im, cx, 23, 7, 2.5, w_mid)
        _fill(im, 30, 12, 34, 23, bm[4])
        _fill(im, 30, 12, 32, 23, bm[-1])
        _ellipse(im, cx, 13, 5, 2.5, ba[-2])
        # Water spray arcs + sparkling plume!
        for dy in range(4, 13):
            _px_set(im, cx, dy, w_sp if dy % 2 == 0 else w_hi)
        for sx in (-6, -3, 3, 6):
            for step in range(8):
                px_x = cx + int(round(sx * (step / 4.0)))
                px_y = 9 + int(round(step * step * 0.35))
                if 6 <= px_y <= 34:
                    _px_set(im, px_x, px_y, w_sp if step < 4 else w_hi)
        # Extra regional flourish
        if kind == "cn_lotus_pond":
            for lx, ly in ((20, 38), (44, 38), (24, 44), (40, 44)):
                _ellipse(im, lx, ly, 3.0, 2.0, rc("green", 3))
                _px_set(im, lx, ly - 1, rc("pink", 4))
        elif kind == "sea_lotus_bowl":
            for lx, ly in ((20, 36), (44, 36)):
                _ellipse(im, lx, ly, 3.0, 2.0, rc("green", 4))
                _px_set(im, lx, ly - 1, rc("pink", 5))
        elif kind == "global_star_marble":
            _fill(im, 31, 9, 33, 12, rc("yellow", 5))

    # Guarantee top-left and top-right 16x16 corners remain completely transparent (matching mc-prop-fountain-a)
    _fill(im, 0, 0, 16, 16, TRANSPARENT)
    _fill(im, 48, 0, 64, 16, TRANSPARENT)
    return im


# ---------------------------------------------------------------------------
# 5. Shrubs (2x2), Hedges (2x1), Benches (2x1), Sidewalk Accents (1x1), Kiosks (2x2), Terrace (2x2)
# ---------------------------------------------------------------------------

def make_shrub(kind: str) -> Image.Image:
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    _ellipse(im, 16, 28, 12, 3, rc("asphalt", 1))

    if kind == "desert_agave":
        # Spiky desert agave + terracotta planter cluster
        tr = ramp("teal")
        mr = ramp("moss")
        # Central rosette spikes
        for dx, dy in ((-10, -8), (-7, -13), (-2, -16), (3, -15), (8, -12), (10, -7)):
            for i in range(12):
                t = i / 11.0
                px_x = int(round(16 + dx * t))
                px_y = int(round(26 + dy * t))
                _px_set(im, px_x, px_y, tr[4] if t > 0.5 else tr[2])
                _px_set(im, px_x + 1, px_y, mr[3] if t < 0.7 else tr[5])
        _shaded_blob(im, 16, 25, 7, 4, mr[0], mr[1], mr[2], mr[4], seed=1)
        _outline_sprite(im, mr[0], skip_rows={28, 29, 30})
        return im

    if kind == "oasis_planter":
        # Cream travertine planter box with trimmed olive bush
        _fill(im, 5, 20, 27, 29, rc("cream", 3))
        _fill(im, 6, 20, 26, 23, rc("cream", 5))
        _fill(im, 5, 19, 27, 20, rc("yellow", 4))
        _shaded_blob(im, 16, 15, 10, 7, rc("midori", 0), rc("midori", 2), rc("midori", 4), rc("midori", 5), rc("midori", 6), seed=2)
        _outline_sprite(im, rc("cream", 0), skip_rows={28, 29, 30})
        return im

    # Flowering / ornamental shrubs
    leaf_r = {
        "azalea_pink": ("foliage", "pink"),
        "hydrangea": ("foliage", "blue"),
        "peony_bed": ("midori", "red"),
        "autumn_bush": ("moss", "orange"),
        "rose_parterre": ("midori", "pink"),
        "bougainvillea": ("green", "pink"),
        "kp_red_tulips": ("foliage", "red"),
        "tropical_bird": ("green", "orange"),
    }[kind]
    lr = ramp(leaf_r[0])
    fr = ramp(leaf_r[1])
    for cx, cy, rx, ry, sd in ((11, 21, 8, 6.5, 1), (21, 21, 8, 6.5, 2), (16, 15, 9, 7, 3)):
        _shaded_blob(im, cx, cy, rx, ry, lr[0], lr[1], lr[2], lr[4], lr[5], seed=sd)
    # Flower clusters
    for fx, fy in ((10, 17), (16, 12), (22, 18), (13, 22), (19, 21), (15, 16)):
        _fill(im, fx, fy, fx + 2, fy + 2, fr[-2])
        _px_set(im, fx, fy, fr[-1])
    return im


def make_hedge(kind: str) -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    if kind == "af_mudbrick_wall":
        er = ramp("earth")
        _fill(im, 0, 4, 32, 14, er[2])
        _fill(im, 0, 3, 32, 6, er[4])
        _fill(im, 0, 13, 32, 15, er[0])
        for x in range(4, 30, 8):
            _fill(im, x, 6, x + 1, 13, er[1])
        return im
    if kind == "global_marble_wall":
        cr = ramp("cream")
        _fill(im, 0, 4, 32, 14, cr[3])
        _fill(im, 0, 3, 32, 6, cr[5])
        _fill(im, 0, 6, 32, 7, rc("yellow", 4))
        _fill(im, 0, 13, 32, 15, cr[1])
        return im
    if kind == "cn_red_rail":
        rr = ramp("red")
        _fill(im, 0, 4, 32, 13, rc("midori", 2))
        _fill(im, 0, 3, 32, 5, rr[3])
        _fill(im, 0, 11, 32, 13, rr[2])
        for x in (2, 10, 18, 26):
            _fill(im, x, 2, x + 2, 14, rr[4])
        return im
    if kind == "latam_stucco_planter":
        ar = ramp("aka")
        _fill(im, 0, 6, 32, 14, ar[4])
        _fill(im, 0, 5, 32, 7, rc("cream", 5))
        _fill(im, 0, 13, 32, 15, ar[1])
        for cx in (6, 16, 26):
            _shaded_blob(im, cx, 5, 5, 3, rc("green", 0), rc("green", 2), rc("green", 3), rc("green", 4), seed=cx)
        return im

    # Trimmed foliage hedges (jp, kr, us, eu, sea, kp)
    lr = ramp("green" if kind == "tropical_hibiscus" else ("midori" if kind in ("clipped_boxwood", "formal_trimmed") else "foliage"))
    _fill(im, 0, 3, 32, 14, lr[2])
    _fill(im, 0, 2, 32, 6, lr[4])
    _fill(im, 0, 13, 32, 15, lr[0])
    for x in range(1, 31, 3):
        _px_set(im, x, 4, lr[5])
        _px_set(im, x + 1, 9, lr[1])
    if kind == "tropical_hibiscus":
        for fx in (5, 13, 21, 27):
            _fill(im, fx, 5, fx + 2, 7, rc("pink", 4))
    elif kind == "stone_hedge":
        _fill(im, 0, 11, 32, 14, rc("concrete", 4))
        _fill(im, 0, 14, 32, 15, rc("concrete", 1))
    return im


def make_bench(kind: str) -> Image.Image:
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    _fill(im, 3, 13, 29, 15, rc("asphalt", 1))

    pal = {
        "cedar_slat": (ramp("cedar"), rc("kuro", 2)),
        "kr_steel_wood": (ramp("cedar"), rc("steel", 4)),
        "cn_lacquer": (ramp("red"), rc("yellow", 3)),
        "us_green_park": (ramp("midori"), rc("kuro", 1)),
        "eu_paris_bench": (ramp("cream"), rc("midori", 1)),
        "teak_bamboo": (ramp("floorwood"), rc("wood", 1)),
        "kp_white_stone": (ramp("coolwhite"), rc("coolwhite", 1)),
        "af_terracotta_wood": (ramp("aka"), rc("earth", 1)),
        "latam_tiled_bench": (ramp("rooftile"), rc("teal", 3)),
        "global_marble_teak": (ramp("cream"), rc("yellow", 4)),
    }[kind]
    sr, leg = pal
    # Backrest
    _fill(im, 3, 3, 29, 7, sr[min(len(sr) - 1, 4)])
    _fill(im, 3, 3, 29, 4, sr[-1])
    _fill(im, 3, 5, 29, 6, sr[2])
    # Seat
    _fill(im, 3, 8, 29, 11, sr[min(len(sr) - 1, 3)])
    _fill(im, 3, 8, 29, 9, sr[-1])
    # Legs / armrests
    for lx in (3, 15, 27):
        _fill(im, lx, 3, lx + 2, 14, leg)
    _outline_sprite(im, sr[0], skip_rows={14, 15})
    return im


def make_small_prop(kind: str) -> Image.Image:
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    _ellipse(im, 8, 13, 5, 2, rc("asphalt", 1))

    if kind == "jp_postbox":
        _fill(im, 5, 3, 11, 13, rc("red", 3))
        _fill(im, 5, 3, 8, 13, rc("red", 4))
        _fill(im, 4, 2, 12, 4, rc("red", 5))
        _fill(im, 6, 5, 10, 6, rc("kuro", 1))
        _fill(im, 6, 8, 10, 9, rc("white", 6))
        _outline_sprite(im, rc("red", 0), skip_rows={13, 14})
        return im

    if kind == "us_hydrant":
        _fill(im, 6, 4, 10, 13, rc("red", 3))
        _fill(im, 6, 4, 8, 13, rc("red", 4))
        _fill(im, 4, 6, 12, 8, rc("red", 4))
        _fill(im, 5, 3, 11, 4, rc("red", 5))
        _px_set(im, 8, 2, rc("yellow", 4))
        _outline_sprite(im, rc("red", 0), skip_rows={13, 14})
        return im

    if kind in ("cn_porcelain_pot", "eu_urn_planter", "sea_palm_pot", "kp_marble_urn", "af_amphora", "latam_cactus_pot", "global_marble_planter", "granite_planter"):
        pot_col = {
            "cn_porcelain_pot": ("blue", "white", "foliage"),
            "eu_urn_planter": ("cream", "stone", "pink"),
            "sea_palm_pot": ("aka", "teal", "green"),
            "kp_marble_urn": ("white", "coolwhite", "red"),
            "af_amphora": ("aka", "cedar", "moss"),
            "latam_cactus_pot": ("aka", "teal", "green"),
            "global_marble_planter": ("cream", "yellow", "midori"),
            "granite_planter": ("concrete", "coolwhite", "foliage"),
        }[kind]
        pr, tr, fr = ramp(pot_col[0]), ramp(pot_col[1]), ramp(pot_col[2])
        _fill(im, 4, 7, 12, 13, pr[min(len(pr) - 1, 3)])
        _fill(im, 5, 7, 8, 13, pr[-2])
        _fill(im, 3, 6, 13, 8, tr[-2])
        _shaded_blob(im, 8, 4, 4.5, 3.0, fr[0], fr[1], fr[min(len(fr) - 1, 3)], fr[-2], fr[-1], seed=3)
        _outline_sprite(im, pr[0], skip_rows={13, 14})
        return im

    # Bollards & pillars
    b_map = {
        "white_bollard": ("white", "coolwhite"),
        "steel_bollard": ("steel", "coolwhite"),
        "cn_stone_pillar": ("kinari", "red"),
        "iron_bollard": ("kuro", "steel"),
        "eu_iron_bollard": ("midori", "yellow"),
        "teal_bollard": ("teal", "yellow"),
        "kp_white_bollard": ("white", "blue"),
        "sandstone_bollard": ("cedar", "cream"),
        "global_gold_bollard": ("white", "yellow"),
    }[kind]
    br, tr = ramp(b_map[0]), ramp(b_map[1])
    _fill(im, 6, 4, 10, 13, br[min(len(br) - 1, 3)])
    _fill(im, 6, 4, 8, 13, br[-1])
    _fill(im, 6, 5, 10, 6, tr[-2])
    _outline_sprite(im, br[0], skip_rows={13, 14})
    return im


def make_kiosk(kind: str) -> Image.Image:
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    _fill(im, 2, 28, 30, 31, rc("asphalt", 1))

    presets = {
        "jp_noren": ("wood", "navy", "white"),
        "kr_snack": ("steel", "red", "yellow"),
        "cn_tea_stall": ("wood", "red", "yellow"),
        "us_newsstand": ("steel", "blue", "yellow"),
        "eu_morris_kiosk": ("midori", "aka", "cream"),
        "sea_hawker": ("wood", "orange", "teal"),
        "kp_state_kiosk": ("coolwhite", "blue", "white"),
        "af_market_stall": ("cedar", "aka", "orange"),
        "latam_fiesta_stall": ("wood", "red", "yellow"),
        "global_souq_kiosk": ("cream", "teal", "yellow"),
    }
    r_body, r_awn, r_stripe = presets[kind]
    br, ar, sr = ramp(r_body), ramp(r_awn), ramp(r_stripe)

    # Lower counter / stall booth (y=16..29)
    _fill(im, 3, 15, 29, 29, br[min(len(br) - 1, 3)])
    _fill(im, 4, 16, 28, 22, rc("glass", 1))
    _fill(im, 5, 17, 27, 21, rc("glass", 3))
    # Goods / display on counter
    for gx, col in ((7, sr[-2]), (12, ar[-2]), (17, rc("orange", 4)), (22, sr[-1])):
        _fill(im, gx, 19, gx + 3, 21, col)
    _fill(im, 3, 21, 29, 23, br[-1])
    # Striped 3/4 sloped awning roof (y=4..15)
    for y in range(4, 15):
        for x in range(2, 30):
            stripe = ((x - 2) // 4) % 2 == 0
            r_use = ar if stripe else sr
            col = r_use[-1] if y < 7 else (r_use[-2] if y < 12 else r_use[max(0, len(r_use) - 3)])
            _px_set(im, x, y, col)
    # Scalloped awning valance
    for x in range(2, 30):
        if x % 4 in (1, 2):
            _px_set(im, x, 15, ar[2] if ((x - 2) // 4) % 2 == 0 else sr[2])
    _outline_sprite(im, br[0], skip_rows={29, 30, 31})
    return im


def make_terrace(umbrella_ramp: str) -> Image.Image:
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    ur = ramp(umbrella_ramp)
    _ellipse(im, 16, 24, 12, 6, rc("asphalt", 1))
    # Side chairs
    for cx in (4, 24):
        _fill(im, cx, 18, cx + 4, 25, rc("cedar", 3))
        _fill(im, cx, 17, cx + 4, 19, rc("cedar", 5))
    # Table base
    _fill(im, 15, 19, 17, 27, rc("steel", 2))
    _fill(im, 12, 26, 20, 28, rc("steel", 3))
    # Octagonal striped parasol canopy (3/4 top view)
    cx, cy = 16, 13
    for y in range(2, 24):
        for x in range(3, 29):
            dx, dy = (x - cx) / 12.5, (y - cy) / 9.5
            d2 = dx * dx + dy * dy
            if d2 > 1.0:
                continue
            ang = math.atan2(dy, dx)
            wedge = int((ang + math.pi) / (math.pi / 4.0)) % 2
            if d2 > 0.85:
                col = ur[0]
            elif wedge == 0:
                col = ur[-1] if dy < 0 else ur[-2]
            else:
                col = rc("white", 6) if dy < 0 else rc("cream", 4)
            _px_set(im, x, y, col)
    _fill(im, 15, 11, 17, 13, rc("yellow", 4))
    return im


# ---------------------------------------------------------------------------
# Build & Write Complete Region Streetscape Folder
# ---------------------------------------------------------------------------

def build_region_streetscape(region: str, out_root: Path | None = None) -> dict[str, Path]:
    if region not in REGION_THEMES:
        raise KeyError(f"Unknown region '{region}'")
    theme = REGION_THEMES[region]
    rdir = (out_root or STREETSCAPE_ROOT) / region
    rdir.mkdir(parents=True, exist_ok=True)

    sprites: dict[str, Image.Image] = {}

    road_plain = make_road_plain(theme)
    sprites["road_plain"] = road_plain
    sprites.update(make_road_center_tiles(theme, road_plain))
    sprites.update(make_crosswalk_and_stop_tiles(theme, road_plain))

    sw_a, sw_b = make_sidewalk_tiles(theme)
    sprites["sidewalk_a"] = sw_a
    sprites["sidewalk_b"] = sw_b

    pl_a, pl_b = make_plaza_tiles(theme)
    sprites["plaza_a"] = pl_a
    sprites["plaza_b"] = pl_b

    for idx, vim in enumerate(make_verge_tiles(theme)):
        sprites[f"verge_{idx}"] = vim

    sprites.update(make_curb_tiles(theme, sw_a, road_plain))

    # Props
    sprites["tree_a"] = make_tree(theme["tree_a"])
    sprites["tree_b"] = make_tree(theme["tree_b"])
    sprites["shrub"] = make_shrub(theme["shrub"])
    sprites["hedge"] = make_hedge(theme["hedge"])
    sprites["lamp"] = make_street_lamp(theme["lamp"], park=False)
    sprites["parklamp"] = make_street_lamp(theme["lamp"], park=True)
    sprites["fountain"] = make_fountain(theme["fountain"])
    sprites["bench"] = make_bench(theme["bench"])
    sprites["small_a"] = make_small_prop(theme["small_a"])
    sprites["small_b"] = make_small_prop(theme["small_b"])
    sprites["kiosk"] = make_kiosk(theme["kiosk"])
    sprites["terrace"] = make_terrace(theme["terrace_umbrella"])

    written: dict[str, Path] = {}
    for name, im in sprites.items():
        p = rdir / f"{name}.png"
        im.save(p)
        written[name] = p
    return written


def render_region_vqa_sheet(region: str, out_png: Path, src_root: Path | None = None) -> Path:
    """Render a 3x-zoom visual VQA contact sheet showing live tiled road+intersection+park+props."""
    rdir = (src_root or STREETSCAPE_ROOT) / region
    im_map = {p.stem: Image.open(p).convert("RGBA") for p in rdir.glob("*.png")}

    # Compose a crisp 26x18 tile miniature regional street + intersection + park + terrace diorama!
    W, H = 26, 18
    canvas = Image.new("RGBA", (W * 16, H * 16), (0, 0, 0, 255))

    def put_lo(tx: int, ty: int, name: str) -> None:
        if 0 <= tx < W and 0 <= ty < H:
            canvas.paste(im_map[name], (tx * 16, ty * 16))

    def put_up(tx: int, ty: int, name: str) -> None:
        sp = im_map[name]
        canvas.alpha_composite(sp, (tx * 16, ty * 16))

    # Fill background with verge (top-left park) + sidewalk
    for y in range(H):
        for x in range(W):
            if y < 6 and x < 10:
                put_lo(x, y, f"verge_{(x * 3 + y * 5) % 8}")
            else:
                put_lo(x, y, "sidewalk_a" if (x + y) % 2 == 0 else "sidewalk_b")

    # Park plaza + fountain on top-left (x=3..8, y=1..5)
    for y in range(1, 6):
        for x in range(3, 9):
            put_lo(x, y, "plaza_a" if (x + y) % 2 == 0 else "plaza_b")
    # Plaza terrace on top-right beyond NS road (x=20..25, y=0..5)
    for y in range(0, 6):
        for x in range(20, 26):
            put_lo(x, y, "plaza_a" if (x + y) % 2 == 0 else "plaza_b")

    # EW road at rows 6..17 (full 12-tile cross-section)
    ew_rows = [
        "sidewalk_a", "sidewalk_b", "curb_n",
        "road_plain", "road_plain", "road_ew_top", "road_ew_bot", "road_plain", "road_plain",
        "curb_s", "sidewalk_a", "sidewalk_b",
    ]
    for x in range(W):
        for ry, name in enumerate(ew_rows):
            put_lo(x, 6 + ry, name)

    # NS road at cols 8..19 for y=0..5
    ns_cols = [
        "sidewalk_a", "sidewalk_b", "curb_w",
        "road_plain", "road_plain", "road_ns_left", "road_ns_right", "road_plain", "road_plain",
        "curb_e", "sidewalk_a", "sidewalk_b",
    ]
    for y in range(6):
        for cx_i, name in enumerate(ns_cols):
            put_lo(8 + cx_i, y, name)

    # 12x12 Intersection at (8, 6)
    inter = build_intersection_tile_names()
    for ry in range(12):
        for cx_i in range(12):
            put_lo(8 + cx_i, 6 + ry, inter[ry][cx_i])

    # Stamp all props onto diorama (none on road!)
    put_up(4, 1, "fountain")
    put_up(1, 0, "tree_a")
    put_up(0, 4, "shrub")
    put_up(2, 5, "hedge")
    put_up(8, 3, "parklamp")
    put_up(9, 4, "bench")
    put_up(21, 1, "kiosk")
    put_up(23, 3, "terrace")
    put_up(1, 7, "small_a")
    put_up(4, 7, "small_b")
    put_up(0, 14, "tree_b")
    put_up(5, 15, "lamp")
    put_up(6, 17, "bench")

    # Upscale 3x nearest-neighbor for razor-sharp VQA inspection
    out_png.parent.mkdir(parents=True, exist_ok=True)
    zoom = canvas.resize((canvas.width * 3, canvas.height * 3), Image.NEAREST)
    zoom.save(out_png)
    return out_png


def build_intersection_tile_names() -> list[list[str]]:
    """Exact 12x12 tile-name layout matching mc-intersection-12x12."""
    grid = [["road_plain" for _ in range(12)] for _ in range(12)]
    # Corners: sidewalks
    for r in (0, 1):
        for c in (0, 1, 10, 11):
            grid[r][c] = "sidewalk_a"
    for r in (10, 11):
        for c in (0, 1, 10, 11):
            grid[r][c] = "sidewalk_a"
    # Vertical curbs (col 2 & col 9)
    for r in (0, 1, 10, 11):
        grid[r][2] = "curb_w"
        grid[r][9] = "curb_e"
    # Horizontal curbs (row 2 & row 9)
    for c in (0, 1, 10, 11):
        grid[2][c] = "curb_n"
        grid[9][c] = "curb_s"
    # Rounded curb corners
    grid[2][2] = "curb_nw"
    grid[2][9] = "curb_ne"
    grid[9][2] = "curb_sw"
    grid[9][9] = "curb_se"
    # Crosswalks
    for c in range(3, 9):
        grid[1][c] = "crosswalk_ns"
        grid[10][c] = "crosswalk_ns"
    for r in range(3, 9):
        grid[r][1] = "crosswalk_ew"
        grid[r][10] = "crosswalk_ew"
    # Stop lines (right-hand & standard approach bars)
    for r in (3, 4, 5):
        grid[r][0] = "stop_w"
    for r in (6, 7, 8):
        grid[r][11] = "stop_e"
    for c in (6, 7, 8):
        grid[0][c] = "stop_n"
    for c in (3, 4, 5):
        grid[11][c] = "stop_s"
    return grid


def build_all_regions(vqa_dir: Path | None = None) -> dict[str, Any]:
    from .palette import load_palette, verify_part_image
    from .modern2000_lib import PAL_PATH

    pal = load_palette(PAL_PATH)
    summary: dict[str, Any] = {}
    errors: list[str] = []

    for rid in REGIONS:
        written = build_region_streetscape(rid)
        bad = []
        for name, p in written.items():
            rep = verify_part_image(p, pal, max_interior_dark0_ratio=0.45)
            if not rep.ok:
                bad.append((name, rep.errors))
                errors.append(f"{rid}/{name}: {rep.errors}")
        if vqa_dir is not None:
            render_region_vqa_sheet(rid, vqa_dir / f"{rid}_sheet.png")
        summary[rid] = {"sprites": len(written), "errors": len(bad)}

    if errors:
        raise RuntimeError("Streetscape verification failed:\n" + "\n".join(errors[:20]))
    return summary
