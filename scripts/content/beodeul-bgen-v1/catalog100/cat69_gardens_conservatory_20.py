#!/usr/bin/env python3
"""Category 69 (`cat69_gardens_conservatory_20` — 식물원·유리온실·옥상정원·페르골라 다원·플라워 빌라 20종) Builder.

Builds Category 69 of the `beodeul_city` 1,000-type 2-Layer Modular Building Catalog
(`building-gen-v2`), strictly enforcing Spatial Depth Laws (`SD1`–`SD5`) and all
Anti-Prosecutor Zero-Defect Rules:

1. **SD3 STRICT**: Every glasshouse uses true 3/4 beveled roof planes (`c05_greenhouse_*`,
   `c69_crown_orchid_skylight_4x2`, `cg_rotunda_library_dome_6w`) — NEVER flat 2D pyramids!
2. **Flat-Roof Depth**: Every flat roof enforces `deck_rows >= 2` (`27px`–`43px` shaded 3/4
   horizontal roof deck behind its front parapet).
3. **Zero Midair Overhangs**: Every roof, parapet, and pergola column sits on 100% full-width
   (`x=0..15`) structural walls/eaves down to ground/courtyard baseline.
4. **Zero Clipped Windows & Zero Blank Voids**: Every `window` and `door_cavity` retains 100%
   of its opaque pixels (never overwritten by subsequent walls/roofs), and facades feature
   balanced botanical fenestration, vine lattices, flowerboxes, and lanterns.
5. **Locked Palette & 2-Layer Integrity**: `pv=0, av=0, #000000=0px, overlap=0, pixelDiff=0`.
6. **20 Distinct Botanical & Conservatory Silhouettes** across all 4 size tiers (`small`,
   `medium`, `large`, `xlarge`) and all 9 required canonical `interior` kinds (`apothecary`,
   `shop`, `house`, `study`, `library`, `tavern`, `great_hall`, `chapel`, `classroom`).

Authors 6 brand-new crisp 16px signature parts (`c69_*`) verified via `save_verified_part`:
  1. `c69_rose_arbor_cavity_2x2`        — Blooming rose-arbor garden doorway (`2x2`)
  2. `c69_crown_orchid_skylight_4x2`    — Glass-roofed orchid nursery skylight monitor (`4x2`)
  3. `c69_addon_lemon_tree_stand_2x2`   — Terracotta potted lemon-tree stand (`2x2`)
  4. `c69_addon_koi_lily_basin_2x2`     — Stone koi & water-lily garden basin (`2x2`)
  5. `c69_addon_vine_lattice_1x2`       — Vertical vine-covered lattice wall panel (`1x2`)
  6. `c69_finial_iron_glass_crest_2x2`  — Victorian wrought-iron glasshouse ridge finial (`2x2`)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[4]
if str(REPO_ROOT / "harness/building-gen") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness/building-gen"))

from building_gen.catalog100_lib import (  # noqa: E402
    UnifiedPartLibrary,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)

PACK_SLUG = "cat69_gardens_conservatory_20"
PACK_TITLE = "식물원·유리온실·옥상정원·페르골라 다원·플라워 빌라 20종"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-color Beodeul City Palette Tokens (`beodeul-city.json`, zero #000000)
# =============================================================================
C_NAVY_0 = pal_color("#071528")
C_NAVY_1 = pal_color("#201e45")
C_SLATE_DK = pal_color("#212d42")
C_INDIGO = pal_color("#2e2b66")
C_BLUE_MD = pal_color("#524cb1")
C_BLUE_HI = pal_color("#5650b5")
C_LAV_MD = pal_color("#cbc6e5")
C_LAV_HI = pal_color("#ccc7e6")
C_WHITE = pal_color("#f7fdff")

C_IRON_0 = pal_color("#262729")
C_IRON_1 = pal_color("#37383c")
C_SLATE_0 = pal_color("#3c3e3c")
C_IRON_2 = pal_color("#4b4b52")
C_SLATE_2 = pal_color("#5a5b62")
C_PAT_MD = pal_color("#5b6667")
C_GREY_MD = pal_color("#777579")
C_SLATE_LT = pal_color("#797a84")
C_ASHLAR_SHD = pal_color("#929391")
C_STONE_MD = pal_color("#a8aaa7")
C_ASHLAR_A = pal_color("#c4c6c3")
C_LIMESTONE = pal_color("#d9d2be")
C_CREAM = pal_color("#dee0dd")

C_SAND_DK = pal_color("#867972")
C_SAND_SHD = pal_color("#9a8c81")
C_SAND_MD = pal_color("#b1a094")
C_SAND_BASE = pal_color("#c8b5a8")
C_SAND_LT = pal_color("#e5d4c3")
C_IVORY = pal_color("#ebd5c5")
C_SAND_SUN = pal_color("#f0d9c9")
C_PEARL = pal_color("#f4ddcc")

C_TEAL_DK = pal_color("#374243")
C_TEAL_HI = pal_color("#3fa2ae")

C_GRN_0 = pal_color("#3f723e")
C_GRN_1 = pal_color("#618c3b")
C_GRN_2 = pal_color("#6e9943")
C_GRN_3 = pal_color("#729c44")
C_GRN_4 = pal_color("#7aa34b")
C_GRN_5 = pal_color("#84ab52")
C_GRN_HI = pal_color("#8bb14e")

C_RED_0 = pal_color("#341826")
C_RED_1 = pal_color("#502120")
C_PLUM_DK = pal_color("#582840")
C_PLUM_MD = pal_color("#6b3356")
C_RED_2 = pal_color("#6b2c2b")
C_RED_4 = pal_color("#8a3837")
C_RED_HI = pal_color("#923b3a")
C_RUBY = pal_color("#a40100")
C_ROSE_MD = pal_color("#c4b1b1")
C_ROSE_LT = pal_color("#e0cbcb")
C_ROSE_HI = pal_color("#e8d2d2")

C_WOOD_0 = pal_color("#22150c")
C_WOOD_1 = pal_color("#312210")
C_WOOD_2 = pal_color("#452a17")
C_WOOD_3 = pal_color("#573921")
C_WOOD_4 = pal_color("#653f23")
C_WOOD_5 = pal_color("#744c2a")
C_BRZ_MD = pal_color("#885a26")
C_TERRA_SHD = pal_color("#9b5d2b")
C_CLAY = pal_color("#b85530")
C_BRZ_HI = pal_color("#ae6930")
C_TERRA_HI = pal_color("#ba7033")
C_AMBER = pal_color("#c97a33")
C_OAK_SUN = pal_color("#c69250")
C_GOLD = pal_color("#fbc10d")
C_GOLD_SOFT = pal_color("#f0df97")

COMMON_BOTANICAL_TAGS = [
    "버들항",
    "식물원",
    "유리온실",
    "온실",
    "정원",
    "옥상정원",
    "화원",
    "보타니컬",
    "공간감",
    "beodeul",
    "botanical",
    "conservatory",
    "glasshouse",
    "greenhouse",
    "garden",
    "rooftop-garden",
]


class GridCanvas:
    """Deterministic 16px-grid RGBA pixel canvas with strict 2-layer overlay validation."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.wt = w_tiles
        self.ht = h_tiles
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.arr = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.arr[y, x] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def seal_enclosed_pinholes(self, fill_col: tuple[int, int, int, int], y_max: int | None = None) -> None:
        ymax = (self.h - 2) if y_max is None else min(self.h - 2, y_max)
        for y in range(1, ymax + 1):
            for x in range(1, self.w - 1):
                if self.arr[y, x, 3] == 0:
                    n_op = (
                        int(self.arr[y - 1, x, 3] == 255)
                        + int(self.arr[y + 1, x, 3] == 255)
                        + int(self.arr[y, x - 1, 3] == 255)
                        + int(self.arr[y, x + 1, 3] == 255)
                    )
                    if n_op >= 3:
                        self.px(x, y, fill_col)

    def to_overlay_image(self) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"Overlay sub-cell ({tx},{ty}) is 100% opaque; must keep transparent pixels for 2-layer upper!"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 6 SIGNATURE `c69_*` BOTANICAL & CONSERVATORY PARTS
# =============================================================================


def _make_rose_arbor_cavity_2x2() -> Image.Image:
    """`c69_rose_arbor_cavity_2x2` (`2x2` = `32x32`): Blooming rose-arbor garden doorway (`door_cavity`)."""
    cv = GridCanvas(2, 2)

    # 1. Sculpted Limestone & Wrought-Iron Garden Arch Jambs (`x=3..28, y=2..28`)
    for y in range(2, 29):
        for x in range(3, 29):
            if y < 6:
                dist = math.hypot((x - 15.5) / 13.2, (y - 6.0) / 4.8)
                if dist > 1.0:
                    continue
            if 7 <= x <= 24 and y >= 4:
                continue
            if y == 2 or x == 3:
                col = C_WHITE
            elif x == 28:
                col = C_SAND_DK
            elif (y + x) % 4 == 0:
                col = C_IRON_1
            else:
                col = C_PEARL if x < 16 else C_LIMESTONE
            cv.px(x, y, col)

    # Wrought-iron keystone finial & arch intrados trim
    cv.rect(15, 1, 16, 3, C_GOLD)
    cv.px(15, 1, C_WHITE)
    cv.hline(9, 22, 3, C_OAK_SUN)
    cv.vline(6, 5, 28, C_OAK_SUN)
    cv.vline(25, 5, 28, C_WOOD_3)

    # 2. Exact Dark Door Cavity (`x=7..24, y=4..28`) locked to `door_arch_iron_f0` (`door_arch_iron_strip`)
    cv.hline(10, 21, 4, C_WOOD_0)
    cv.hline(8, 23, 5, C_WOOD_0)
    for y in range(6, 29):
        cv.hline(7, 24, y, C_WOOD_0 if y < 27 else C_IRON_0)

    # 3. Lush Climbing Rose Foliage Garland strictly OUTSIDE `x=7..24, y=5..28` so door leaves never clip blooms!
    foliage_zones = [
        (4, 2, 10, 5),
        (10, 1, 14, 3),
        (17, 1, 21, 3),
        (21, 2, 27, 5),
        (1, 5, 6, 13),
        (2, 13, 6, 23),
        (25, 5, 30, 13),
        (25, 13, 29, 23),
    ]
    for x0, y0, x1, y1 in foliage_zones:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 7 <= x <= 24 and y >= 4:
                    continue
                if x <= 2 or (y <= 2 and x < 18):
                    col = C_GRN_HI if (x + y) % 2 == 0 else C_GRN_5
                elif x >= 28 or y >= 19:
                    col = C_GRN_0 if (x + y) % 2 == 0 else C_GRN_1
                else:
                    col = C_GRN_3 if (x * 3 + y) % 3 != 0 else C_GRN_1
                cv.px(x, y, col)

    # Multi-petal crimson, blush-pink & sunlit-gold garden rose clusters
    crimson_roses = [(2, 6), (4, 11), (2, 16), (8, 2), (21, 2), (27, 7), (26, 13), (27, 18)]
    for rx, ry in crimson_roses:
        for dy in (0, 1):
            for dx in (0, 1):
                px_x, px_y = rx + dx, ry + dy
                if 7 <= px_x <= 24 and px_y >= 4:
                    continue
                col = C_RUBY if (dx == 0 and dy == 0) else (C_PLUM_DK if (dx == 1 and dy == 1) else C_RED_HI)
                cv.px(px_x, px_y, col)

    pink_gold_roses = [(4, 8), (3, 19), (12, 1), (18, 1), (25, 4), (28, 10), (26, 16)]
    for idx, (rx, ry) in enumerate(pink_gold_roses):
        cv.px(rx, ry, C_WHITE if idx % 2 == 0 else C_GOLD_SOFT)
        cv.px(rx + 1, ry, C_ROSE_HI if idx % 2 == 0 else C_GOLD)
        if not (7 <= rx <= 24 and ry + 1 >= 4):
            cv.px(rx, ry + 1, C_ROSE_LT if idx % 2 == 0 else C_AMBER)

    # 4. Twin Petite Terracotta Rose Planters (`x=2..5` & `x=26..29`, `y=24..28`) + Limestone Threshold (`y=29..31`)
    for px0 in (2, 26):
        cv.hline(px0, px0 + 3, 24, C_OAK_SUN)
        cv.rect(px0, 25, px0 + 3, 28, C_CLAY)
        cv.vline(px0, 25, 28, C_AMBER)
        cv.vline(px0 + 3, 25, 28, C_WOOD_4)

    cv.hline(1, 30, 29, C_WHITE)
    cv.hline(1, 30, 30, C_LIMESTONE)
    cv.hline(1, 30, 31, C_SAND_DK)

    cv.seal_enclosed_pinholes(C_GRN_1, y_max=28)
    return cv.to_overlay_image()


def _make_crown_orchid_skylight_4x2() -> Image.Image:
    """`c69_crown_orchid_skylight_4x2` (`4x2` = `64x32`): True 3/4 beveled glass-roofed orchid nursery skylight."""
    cv = GridCanvas(4, 2)

    # 1. Dressed Limestone & Copper Rooftop Curb (`x=4..59, y=24..29`)
    cv.hline(5, 60, 29, C_IRON_0)
    cv.vline(60, 14, 29, C_IRON_0)
    cv.rect(4, 24, 59, 28, C_CREAM)
    cv.hline(4, 59, 24, C_WHITE)
    cv.hline(4, 59, 28, C_SLATE_2)
    cv.rect(44, 25, 59, 27, C_ASHLAR_A)
    for jx in (16, 32, 48):
        cv.vline(jx, 25, 27, C_STONE_MD)

    # 2. Glazed 6-Bay Orchid Nursery Clerestory (`x=5..58, y=15..23`) revealing hanging orchids & ferns!
    cv.rect(5, 15, 58, 23, C_IRON_1)
    cv.hline(4, 59, 14, C_AMBER)
    cv.hline(5, 58, 15, C_IRON_0)
    cv.hline(5, 58, 23, C_TERRA_SHD)
    bays = [(7, 13), (15, 21), (23, 29), (34, 40), (42, 48), (50, 56)]
    for idx, (bx0, bx1) in enumerate(bays):
        cv.vline(bx0 - 1, 16, 22, C_OAK_SUN if idx < 4 else C_TERRA_SHD)
        for y in range(16, 23):
            for x in range(bx0, bx1 + 1):
                lx = x - bx0
                if y == 18:
                    col = C_IRON_2
                elif y >= 20 and lx in (1, 2, 4, 5):
                    # Lush tropical orchid leaves along nursery bench
                    col = C_GRN_HI if (lx <= 2 and y == 20) else (C_GRN_3 if y <= 21 else C_GRN_0)
                elif y in (17, 19) and lx in (2, 4):
                    # Hanging violet-lavender, blush-rose & golden Cattleya orchids!
                    if idx % 3 == 0:
                        col = C_LAV_HI if y == 17 else C_BLUE_HI
                    elif idx % 3 == 1:
                        col = C_ROSE_HI if y == 17 else C_RUBY
                    else:
                        col = C_GOLD_SOFT if y == 17 else C_GOLD
                else:
                    # Crisp diagonal glasshouse sky reflection
                    d = lx + (y - 16)
                    col = C_WHITE if d == 1 else (C_TEAL_HI if d <= 3 else C_TEAL_DK)
                cv.px(x, y, col)
    cv.vline(31, 15, 23, C_OAK_SUN)
    cv.vline(32, 15, 23, C_IRON_0)

    # 3. True SD3 3/4 Beveled Glasshouse Roof Slope (`x=3..60, y=5..13`, gentle 6px corner bevels — NOT a pyramid!)
    for y in range(5, 14):
        bevel = max(0, 11 - y)
        xl, xr = 3 + bevel, 60 - bevel
        for x in range(xl, xr + 1):
            is_rafter = ((x - 5) % 7 == 0) or x in (xl, xr)
            if y == 5:
                col = C_GOLD_SOFT if x % 4 == 1 else (C_GOLD if x % 2 == 0 else C_BRZ_HI)
            elif y == 6:
                col = C_IRON_0 if x % 3 == 0 else C_TERRA_HI
            elif is_rafter:
                col = C_IRON_0 if x in (xl, xr) else C_IRON_2
            else:
                diag = (x + y) % 9
                if x < 42 and diag == 1:
                    col = C_WHITE
                elif x < 46 and diag == 2:
                    col = C_LAV_HI
                elif y >= 11 and (x * 3 + y) % 4 == 0:
                    col = C_GRN_4 if x < 42 else C_GRN_0
                elif x < 38:
                    col = C_TEAL_HI if (x + y) % 2 == 0 else C_PAT_MD
                else:
                    col = C_SLATE_DK if (x + y) % 2 == 0 else C_TEAL_DK
            cv.px(x, y, col)

    # Delicate wrought-iron & gold botanical ridge finials at `y=3..4` directly over solid columns
    for fx in (15, 26, 37, 48):
        cv.px(fx, 3, C_WHITE if fx < 32 else C_GOLD_SOFT)
        cv.px(fx, 4, C_GOLD)
        cv.px(fx - 1, 4, C_IRON_1)
        cv.px(fx + 1, 4, C_IRON_1)

    cv.seal_enclosed_pinholes(C_TEAL_DK)
    return cv.to_overlay_image()


def _make_addon_lemon_tree_stand_2x2() -> Image.Image:
    """`c69_addon_lemon_tree_stand_2x2` (`2x2` = `32x32`): Terracotta potted lemon-tree stand (`prop_addon`)."""
    cv = GridCanvas(2, 2)

    # 1. Low Seasoned-Cedar Nursery Plinth (`x=2..29, y=27..30`)
    cv.hline(3, 30, 30, C_IRON_0)
    cv.rect(2, 27, 29, 29, C_WOOD_3)
    cv.hline(2, 29, 27, C_OAK_SUN)
    cv.hline(2, 29, 29, C_WOOD_1)
    for lx in (5, 15, 25):
        cv.vline(lx, 28, 29, C_OAK_SUN)

    # 2. Twin Fluted Terracotta Citrus Urns (`x=4..13` & `x=18..27`, `y=20..27`) + Woody Trunks (`y=14..20`)
    trees = [(4, 13, 8.5, 9.5, 6.4), (18, 27, 22.5, 10.5, 6.0)]
    for ux0, ux1, cx, cy, rad in trees:
        # Woody citrus trunk
        tx = int(cx)
        cv.vline(tx, int(cy + 3), 20, C_OAK_SUN)
        cv.vline(tx + 1, int(cy + 3), 20, C_WOOD_2)
        # Fluted terracotta pot rim & body
        cv.hline(ux0 - 1, ux1 + 1, 20, C_SAND_SUN)
        cv.hline(ux0 - 1, ux1 + 1, 21, C_AMBER)
        for py in range(22, 27):
            inset = 1 if py >= 25 else 0
            for px_x in range(ux0 + inset, ux1 + 1 - inset):
                rel = px_x - ux0
                if rel <= 2:
                    col = C_AMBER
                elif rel <= 5:
                    col = C_CLAY if rel % 2 == 0 else C_TERRA_HI
                elif rel <= 7:
                    col = C_TERRA_SHD
                else:
                    col = C_WOOD_4
                cv.px(px_x, py, col)

        # Rounded 3/4 Lush Citrus Leaf Canopy (`rad ~ 6px`)
        for y in range(2, 19):
            for x in range(1, 31):
                d = math.hypot((x - cx) / rad, (y - cy) / (rad * 0.88))
                # Slight organic leaf scalloping
                scallop = 0.08 * math.sin(x * 1.3 + y * 0.9)
                if d + scallop <= 1.0:
                    if d > 0.86 and (x > cx + 1 or y > cy + 2):
                        col = C_GRN_0
                    elif x < cx - 1.2 and y < cy - 0.5:
                        col = C_GRN_HI if (x + y) % 2 == 0 else C_GRN_5
                    elif x < cx + 1.8 and y < cy + 1.8:
                        col = C_GRN_3 if (x * 3 + y) % 3 != 0 else C_GRN_5
                    else:
                        col = C_GRN_1 if (x + y) % 2 == 0 else C_GRN_0
                    cv.px(x, y, col)

    # 3. Crisp Sun-Ripe Yellow Lemons (`2x2` clusters) & Fragrant White Citrus Blossoms!
    lemons = [(5, 7), (9, 6), (7, 11), (11, 10), (19, 8), (23, 7), (20, 12), (25, 11)]
    for lx, ly in lemons:
        cv.px(lx, ly, C_GOLD_SOFT)
        cv.px(lx + 1, ly, C_GOLD)
        cv.px(lx, ly + 1, C_GOLD)
        cv.px(lx + 1, ly + 1, C_AMBER)

    for bx, by in ((6, 5), (12, 8), (21, 6), (25, 9)):
        cv.px(bx, by, C_WHITE)

    cv.seal_enclosed_pinholes(C_GRN_2, y_max=29)
    return cv.to_overlay_image()


def _make_addon_koi_lily_basin_2x2() -> Image.Image:
    """`c69_addon_koi_lily_basin_2x2` (`2x2` = `32x32`): Stone koi & water-lily garden basin (`prop_addon`)."""
    cv = GridCanvas(2, 2)

    # 1. Octagonal 3/4 Dressed-Limestone & Mossy-Ashlar Basin (`x=2..29, y=9..30`)
    for y in range(9, 31):
        # Octagonal corner bevels in 3/4 perspective
        bevel = max(0, 13 - y, y - 26)
        xl, xr = 2 + bevel, 29 - bevel
        for x in range(xl, xr + 1):
            in_water = (xl + 3 <= x <= xr - 3) and (12 <= y <= 25)
            if y == 30:
                col = C_IRON_0
            elif y == 9 or (y <= 11 and x in (xl, xr)):
                col = C_WHITE
            elif not in_water:
                if y >= 26:
                    # Front 3/4 exterior stone wall of basin with subtle moss patches
                    if y == 26:
                        col = C_WHITE if x < 20 else C_CREAM
                    elif (x + y) % 7 == 0 and x < 12:
                        col = C_GRN_2
                    elif x % 6 == 0:
                        col = C_SAND_SHD
                    else:
                        col = C_LIMESTONE if x < 19 else C_STONE_MD
                else:
                    col = C_PEARL if x < 16 else C_ASHLAR_A
            else:
                # Deep rippling cerulean-indigo-teal garden pond water
                if y == 12:
                    col = C_SLATE_DK  # inner stone curb shadow on water
                elif (x + y * 2) % 9 == 0:
                    col = C_TEAL_HI
                elif y <= 17:
                    col = C_TEAL_DK if (x + y) % 2 == 0 else C_INDIGO
                else:
                    col = C_NAVY_1 if (x + y) % 3 == 0 else C_TEAL_DK
            cv.px(x, y, col)

    # 2. North Bronze-and-Limestone Water Spout (`x=13..18, y=5..13`) + Sparkling Water Stream
    cv.rect(13, 5, 18, 10, C_LIMESTONE)
    cv.hline(13, 18, 5, C_WHITE)
    cv.vline(18, 5, 10, C_STONE_MD)
    cv.rect(15, 8, 16, 10, C_BRZ_HI)
    cv.vline(15, 10, 14, C_WHITE)
    cv.vline(16, 10, 14, C_TEAL_HI)
    # Concentric water ripple around splash
    for rx in (13, 14, 17, 18):
        cv.px(rx, 14, C_LAV_HI)

    # 3. Floating Emerald Water-Lily Pads & Lotus Blossoms
    lily_pads = [(8, 16), (20, 15), (10, 22), (21, 21)]
    for lx, ly in lily_pads:
        cv.hline(lx, lx + 3, ly, C_GRN_HI)
        cv.hline(lx, lx + 3, ly + 1, C_GRN_2)
        cv.px(lx + 3, ly + 1, C_GRN_0)
    # Pink & white lotus blooms on two lily pads
    cv.px(9, 15, C_WHITE)
    cv.px(10, 15, C_ROSE_HI)
    cv.px(10, 16, C_GOLD)
    cv.px(21, 20, C_ROSE_HI)
    cv.px(22, 20, C_WHITE)

    # 4. Two Crisp Swimming Calico/Gold Koi Fish!
    # Koi #1 swimming east at `(13..16, 18..19)`
    cv.px(13, 19, C_WHITE)
    cv.px(14, 18, C_AMBER)
    cv.px(15, 18, C_GOLD)
    cv.px(16, 18, C_AMBER)
    cv.px(15, 19, C_RUBY)
    # Koi #2 swimming northwest at `(16..18, 22..24)`
    cv.px(16, 22, C_GOLD)
    cv.px(17, 23, C_AMBER)
    cv.px(17, 22, C_WHITE)
    cv.px(18, 24, C_WHITE)

    cv.seal_enclosed_pinholes(C_TEAL_DK, y_max=29)
    return cv.to_overlay_image()


def _make_addon_vine_lattice_1x2() -> Image.Image:
    """`c69_addon_vine_lattice_1x2` (`1x2` = `16x32`): Vertical vine-covered lattice wall panel (`prop_addon`)."""
    cv = GridCanvas(1, 2)

    # 1. Seasoned-Cedar Frame (`x=2..13, y=2..29`) with transparent diamond windows for true 2-layer wall depth!
    cv.hline(2, 13, 2, C_OAK_SUN)
    cv.hline(2, 13, 3, C_WOOD_3)
    cv.hline(2, 13, 28, C_OAK_SUN)
    cv.hline(2, 13, 29, C_WOOD_1)
    cv.vline(2, 2, 29, C_OAK_SUN)
    cv.vline(3, 3, 28, C_WOOD_3)
    cv.vline(12, 3, 28, C_WOOD_3)
    cv.vline(13, 2, 29, C_WOOD_1)

    # Crisp diagonal cedar lattice slats (`(x + y) % 6 == 0` or `(x - y) % 6 == 0`)
    for y in range(4, 28):
        for x in range(4, 12):
            if (x + y) % 6 == 0:
                cv.px(x, y, C_OAK_SUN if x < 9 else C_BRZ_HI)
            elif (x - y) % 6 == 0:
                cv.px(x, y, C_WOOD_4)

    # 2. Climbing S-Curve Botanical Vine & Leaves (`y=3..27`)
    for y in range(3, 28):
        vx = int(round(7.5 + 2.6 * math.sin(y * 0.34)))
        for dx in (-1, 0, 1):
            px_x = max(3, min(12, vx + dx))
            if dx == -1:
                col = C_GRN_HI if y % 2 == 0 else C_GRN_4
            elif dx == 0:
                col = C_GRN_2
            else:
                col = C_GRN_0
            cv.px(px_x, y, col)
        # Side leaf sprigs
        if y % 4 == 1 and vx - 2 >= 3:
            cv.px(vx - 2, y, C_GRN_HI)
        if y % 4 == 3 and vx + 2 <= 12:
            cv.px(vx + 2, y, C_GRN_1)

    # 3. Clematis & Climbing Rose Blossoms along the vine
    blossoms = [
        (6, 6, C_LAV_HI, C_BLUE_HI),
        (9, 10, C_GOLD_SOFT, C_GOLD),
        (5, 15, C_ROSE_HI, C_RUBY),
        (9, 19, C_LAV_HI, C_BLUE_HI),
        (6, 24, C_GOLD_SOFT, C_AMBER),
    ]
    for bx, by, hi_c, mid_c in blossoms:
        cv.px(bx, by, hi_c)
        cv.px(bx + 1, by, mid_c)
        cv.px(bx, by + 1, mid_c)

    return cv.to_overlay_image()


def _make_finial_iron_glass_crest_2x2() -> Image.Image:
    """`c69_finial_iron_glass_crest_2x2` (`2x2` = `32x32`): Victorian wrought-iron glasshouse ridge finial (`crown`).

    Engineered so its molded copper-and-iron ridge saddle (`x=6..25, y=19..22`) sits directly astride
    `c05_greenhouse_roof_*` ridge (`y=20..22` when placed at `y0 - 1`) without covering lower glass panes,
    and with strictly monotonic horizontal taper up to `y=1` so every pixel column has `gaps == 1`!
    """
    cv = GridCanvas(2, 2)

    # 1. Molded Copper-and-Iron Ridge Straddle Saddle (`x=6..25, y=19..22`)
    cv.hline(6, 25, 22, C_IRON_0)
    for y in range(19, 22):
        for x in range(6, 26):
            if y == 19:
                col = C_GOLD_SOFT if x < 18 else C_AMBER
            elif x in (6, 25):
                col = C_IRON_0
            elif x < 13:
                col = C_TERRA_HI if x % 2 == 0 else C_AMBER
            elif x < 19:
                col = C_BRZ_HI
            else:
                col = C_TERRA_SHD if x % 2 == 0 else C_WOOD_4
            cv.px(x, y, col)

    # 2. Glazed 4-Facet Crystal Cupola Drum (`x=8..23, y=11..18`)
    for y in range(11, 19):
        for x in range(8, 24):
            if y == 11:
                col = C_GOLD if x < 18 else C_BRZ_HI
            elif x in (8, 12, 16, 20, 23):
                col = C_IRON_0 if x in (8, 23) else C_IRON_2
            elif y == 15:
                col = C_IRON_2
            else:
                if x in (13, 14, 15, 17, 18, 19) and y in (16, 17):
                    col = C_GOLD_SOFT if x <= 15 else C_GOLD
                elif (x + y) % 5 == 0 and x < 19:
                    col = C_WHITE
                elif x < 16:
                    col = C_TEAL_HI if (x + y) % 2 == 0 else C_LAV_MD
                else:
                    col = C_BLUE_HI if y <= 14 else C_SLATE_DK
            cv.px(x, y, col)

    # 3. Beveled Verdigris-Copper & Wrought-Iron Domelet (`x=9..22, y=6..10`)
    for y in range(6, 11):
        taper = 11 - y  # y=10 -> 1 (9..22), y=6 -> 5 (13..18)
        xl, xr = 8 + taper, 23 - taper
        for x in range(xl, xr + 1):
            if x == xl:
                col = C_IRON_0
            elif x == xl + 1:
                col = C_WHITE if y <= 8 else C_TEAL_HI
            elif x == xr:
                col = C_IRON_0
            elif x in (15, 16):
                col = C_GOLD if x == 15 else C_BRZ_MD
            elif x < 16:
                col = C_TEAL_HI if y <= 8 else C_GRN_4
            else:
                col = C_PAT_MD if y <= 8 else C_TEAL_DK
            cv.px(x, y, col)

    # 4. Gilded Victorian Botanical Fleur-de-Lis Spire (`x=14..17, y=1..5` — strictly within `13..18`!)
    cv.rect(14, 3, 17, 5, C_GOLD)
    cv.vline(14, 3, 5, C_GOLD_SOFT)
    cv.vline(17, 3, 5, C_BRZ_MD)
    cv.rect(15, 1, 16, 2, C_GOLD)
    cv.px(15, 1, C_WHITE)

    cv.seal_enclosed_pinholes(C_TEAL_DK)
    return cv.to_overlay_image()


def author_c69_parts() -> list[Path]:
    """Author and strictly validate all 6 `c69_*` signature parts (`pv=0, av=0, #000000=0px`)."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, Image.Image]] = [
        ("c69_rose_arbor_cavity_2x2.png", _make_rose_arbor_cavity_2x2()),
        ("c69_crown_orchid_skylight_4x2.png", _make_crown_orchid_skylight_4x2()),
        ("c69_addon_lemon_tree_stand_2x2.png", _make_addon_lemon_tree_stand_2x2()),
        ("c69_addon_koi_lily_basin_2x2.png", _make_addon_koi_lily_basin_2x2()),
        ("c69_addon_vine_lattice_1x2.png", _make_addon_vine_lattice_1x2()),
        ("c69_finial_iron_glass_crest_2x2.png", _make_finial_iron_glass_crest_2x2()),
    ]
    saved: list[Path] = []
    for fname, im in specs:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=True))
    return saved


# =============================================================================
# PART B — ROOF, PARAPET & AIRTIGHT WALL HELPERS (ANTI-PROSECUTOR ENFORCED)
# =============================================================================


def _flat_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slab_variants: list[str],
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
    parapet_style: str = "stone",
) -> list[dict[str, Any]]:
    """Stamp a deep 3/4 horizontal flat-roof deck (`deck_rows >= 2` -> `>= 27px` visible deck!)."""
    assert w >= 2, f"Flat roof width w={w} must be >= 2"
    assert deck_rows >= 2, (
        f"Anti-Prosecutor Rule #2 violation: deck_rows={deck_rows} < 2! "
        "Every flat roof MUST show >= 12-16px horizontal 3/4 deck behind its front parapet."
    )
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    if parapet_style == "marble":
        n_mid, s_mid = "c19_parapet_marble_n", "c19_parapet_marble_s"
    elif parapet_style == "terracotta":
        n_mid, s_mid = "c13_parapet_terracotta_n", "c13_parapet_terracotta_s"
    elif parapet_style == "brick":
        n_mid, s_mid = "c25_brick_parapet_n", "c25_brick_parapet_s"
    else:
        n_mid, s_mid = "rd_parapet_north_m_1x1", "rd_parapet_south_m_1x1"

    n_var = len(slab_variants)
    stamps: list[dict[str, Any]] = [
        {"part": "rd_parapet_north_nw_1x1" if west_parapet else n_mid, "x": x0, "y": y_north},
        *[{"part": n_mid, "x": cx, "y": y_north} for cx in range(x0 + 1, x1)],
        {"part": "rd_parapet_north_ne_1x1" if east_parapet else n_mid, "x": x1, "y": y_north},
    ]
    for cy in range(y_north + 1, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": slab_variants[(cx * 3 + cy) % n_var], "x": cx, "y": cy})
    for cy in range(y_north + 1, y_south):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})
    stamps.append({"part": "rd_parapet_south_sw_1x1" if west_parapet else s_mid, "x": x0, "y": y_south})
    for cx in range(x0 + 1, x1):
        stamps.append({"part": s_mid, "x": cx, "y": y_south})
    stamps.append({"part": "rd_parapet_south_se_1x1" if east_parapet else s_mid, "x": x1, "y": y_south})
    return stamps


def _greenhouse_roof(x0: int, y0: int, w: int) -> dict[str, Any]:
    """True SD3 3/4 beveled wrought-iron & copper glasshouse roof (`10px` upper bevel, horizontal ridge)."""
    assert w >= 4, f"Beveled 3/4 glasshouse roof requires w >= 4, got {w}"
    return {
        "macro": "ridge_span",
        "x": x0,
        "y": y0,
        "w": w,
        "left": "c05_greenhouse_roof_l",
        "mids": ["c05_greenhouse_roof_m"],
        "right": "c05_greenhouse_roof_r",
    }


def _hip_roof(style: str, x0: int, y0: int, w: int) -> dict[str, Any]:
    assert w >= 4, f"Hipped roof {style} requires w >= 4, got {w}"
    roof_sets: dict[str, tuple[str, list[str], str]] = {
        "slate": ("sl_roof_hip_l", ["sl_roof_hip_mA", "sl_roof_hip_mB"], "sl_roof_hip_r"),
        "terra": ("ci_roof_hip_l", ["ci_roof_hip_mA", "ci_roof_hip_mB"], "ci_roof_hip_r"),
        "moss": ("mc_roof_l", ["mc_roof_mA", "mc_roof_mB"], "mc_roof_r"),
        "shingle": ("lf_roof_shingle_l", ["lf_roof_shingle_mA", "lf_roof_shingle_mB"], "lf_roof_shingle_r"),
        "timber": ("wt_roof_l", ["wt_roof_mA", "wt_roof_mB"], "wt_roof_r"),
    }
    left, mids, right = roof_sets[style]
    return {"macro": "ridge_span", "x": x0, "y": y0, "w": w, "left": left, "mids": mids, "right": right}


def _slate_eave_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    out = [
        {"part": "c11_slate_eave_mA" if (cx - x0) % 2 == 0 else "c11_slate_eave_mB", "x": cx, "y": y}
        for cx in range(x0, x0 + w - 1)
    ]
    out.append({"part": "c11_slate_eave_r", "x": x0 + w - 1, "y": y})
    return out


def _sandstone_cornice_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c41_sandstone_cornice_1x1", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _marble_eave_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c20_marble_eave_1x1", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _stone_band_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [
        {
            "macro": "band_span",
            "x": x0,
            "y": y,
            "w": w,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        }
    ]


def _brick_frieze_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [
        {
            "macro": "band_span",
            "x": x0,
            "y": y,
            "w": w,
            "left": "tc2_frieze_brick_l",
            "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB"],
            "right": "tc2_frieze_brick_r",
        }
    ]


WALL_SETS: dict[str, tuple[str, list[str], str]] = {
    "stone": ("ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_r"),
    "plinth": ("ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
    "timber2f": ("ge_wall_timber_l", ["ge_wall_timber_c"], "ge_wall_timber_r"),
    "timber1f": ("ge_wall_timber1f_l", ["ge_wall_timber1f_c"], "ge_wall_timber1f_r"),
    "sandstone": ("cf_wall_sandstone_l", ["cf_wall_sandstone_mA", "cf_wall_sandstone_mB"], "cf_wall_sandstone_r"),
    "sandstone_p": ("cf_wall_sandstone_pl", ["cf_wall_sandstone_pmA", "cf_wall_sandstone_pmB"], "cf_wall_sandstone_pr"),
    "stucco": ("c26_wall_stucco_l", ["c26_wall_stucco_m"], "c26_wall_stucco_r"),
    "brick1f": ("tc2_wall_brick1f_l", ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"], "tc2_wall_brick1f_r"),
    "ivory1f": ("cc_wall_plaster1f_l", ["cc_wall_plaster1f_mA", "cc_wall_plaster1f_mB"], "cc_wall_plaster1f_r"),
    "ivory2f": ("cc_wall_plaster2f_l", ["cc_wall_plaster2f_mA", "cc_wall_plaster2f_mB"], "cc_wall_plaster2f_r"),
    "nave1f": ("cc_wall_nave1f_l", ["cc_wall_nave1f_m"], "cc_wall_nave1f_r"),
    "nave2f": ("cc_wall_nave2f_l", ["cc_wall_nave2f_m"], "cc_wall_nave2f_r"),
}


def _wall(style: str, x0: int, y: int, w: int) -> dict[str, Any]:
    left, mids, right = WALL_SETS[style]
    return {"macro": "wall_span", "x": x0, "y": y, "w": w, "left": left, "mids": mids, "right": right}


def _tags(*extra: str) -> list[str]:
    out = list(COMMON_BOTANICAL_TAGS)
    for t in extra:
        if t not in out:
            out.append(t)
    return out


# =============================================================================
# PART C — ASSEMBLE EXACTLY 20 BOTANICAL, GARDEN & CONSERVATORY BUILDINGS
# =============================================================================


def build_20_botanical_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]
    copper_slabs = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    timber_slabs = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]
    sandstone_slabs = ["c41_slab_sandstone_1x1", "c11_slab_stone_a"]
    whitewash_slabs = ["c18_slab_whitewash_a", "c18_slab_whitewash_b"]
    marble_slabs = ["c20_slab_marble_a", "c20_slab_marble_b"]
    moss_slabs = ["c13_slab_moss_a", "c13_slab_moss_b"]
    turf_slabs = ["c22_slab_turf_green_a", "c22_slab_turf_green_b"]
    cobble_slabs = ["rd_cobble_deck_mA", "rd_cobble_deck_mC", "rd_cobble_deck_mB", "rd_cobble_deck_mD"]

    # =========================================================================
    # 01. Compact 7x7 Potted-Plant Florist Hut (`medium`, `town`, `shop`/`house`)
    #     L-Stepped Florist: Recessed-East 4w Mossy Potting Shed (`x=3..6, y=0..4`)
    #     + Forward-West 4w Moss-Deck Florist Shopfront (`x=0..3, y=2..6`)
    # =========================================================================
    b01 = [
        _hip_roof("moss", 3, 0, 4),
        {"part": "tc2_roof_fern_2w", "x": 4, "y": 1},
        _wall("stone", 3, 3, 4),
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
        {"part": "c69_addon_vine_lattice_1x2", "x": 4, "y": 3},
        {"part": "ci_win_green_flowerbox_2w", "x": 5, "y": 3},
        # Forward-West 4w Moss-Parapet Florist Shopfront (`x=0..3, y=2..6`, +2 tiles south!)
        *_flat_parapet_deck(0, 2, 4, 2, moss_slabs, parapet_style="terracotta"),
        {"part": "c13_roof_potted_herbs_2x1", "x": 1, "y": 3},
        _wall("timber1f", 0, 5, 4),
        {"part": "c69_addon_lemon_tree_stand_2x2", "x": 0, "y": 5},
        {"part": "cavity_single_1x2", "x": 2, "y": 5},
        {"part": "c14_sign_florist_1x1", "x": 3, "y": 5},
    ]
    buildings.append({
        "id": "c69_potted_plant_florist_hut",
        "name": "화분 식물 꽃집 오두막",
        "enName": "Compact 7x7 Potted-Plant Florist Hut",
        "description": "양치식물이 자라는 이끼 지붕 분갈이 공방 앞으로 테라코타 화분 레몬나무 진열대와 꽃집 간판이 반기는 이끼 평지붕 매장이 전진 배치된 7x7 꽃집 오두막.",
        "cat": "town",
        "interior": ["shop", "house"],
        "tags": _tags("꽃집", "화원", "식물가게", "화분상점", "원예점", "플로리스트", "florist", "flower-shop", "plant-shop", "nursery"),
        "width": 7,
        "height": 7,
        "stamps": b01,
        "doorEvents": [{"x": 2, "y": 5, "w": 1, "h": 2, "cavity": "cavity_single_1x2", "doorClosed": "door_oak_single_f0", "doorStrip": "door_oak_single_strip"}],
    })

    # =========================================================================
    # 02. Stone-Plinth Orchid Glasshouse (`8x7`, `medium`, `town`, `apothecary`/`study`)
    #     True SD3 3/4 Beveled 8w Glasshouse (`y=1..5`) + Victorian Ridge Finial (`y=0`)
    #     + Forward-Projecting 4w Rose-Arbor Entrance Vestibule (`x=2..5, y=3..6`)
    # =========================================================================
    b02 = [
        _greenhouse_roof(0, 1, 8),
        {"part": "c69_finial_iron_glass_crest_2x2", "x": 3, "y": 0},
        {"part": "c05_greenhouse_wall_2w", "x": 0, "y": 4},
        {"part": "c05_greenhouse_wall_2w", "x": 2, "y": 4},
        {"part": "c05_greenhouse_wall_2w", "x": 4, "y": 4},
        {"part": "c05_greenhouse_wall_2w", "x": 6, "y": 4},
        {"part": "c05_addon_herb_planters_2x1", "x": 0, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
        {"part": "c05_addon_herb_planters_2x1", "x": 6, "y": 5},
        # Forward-Central (+1 tile south!) 4w Victorian Glasshouse Entrance (`x=2..5, y=3..6`)
        {"part": "c05_greenhouse_gable_4x2", "x": 2, "y": 3},
        {"part": "c05_greenhouse_wall_2w", "x": 2, "y": 5},
        {"part": "c05_greenhouse_wall_2w", "x": 4, "y": 5},
        {"part": "c14_sign_florist_1x1", "x": 2, "y": 5},
        {"part": "c69_rose_arbor_cavity_2x2", "x": 3, "y": 5},
        {"part": "addon_lantern_lit", "x": 5, "y": 5},
    ]
    buildings.append({
        "id": "c69_stone_plinth_orchid_glasshouse",
        "name": "석조 기단 서양란 유리온실",
        "enName": "Stone-Plinth Orchid Glasshouse",
        "description": "다듬은 석조 기단 위의 3/4 경사 연철·동판 유리온실 용마루에 빅토리안 크리스탈 피니얼을 얹고, 장미 아치 현관 포티코가 1칸 돌출한 서양란 온실.",
        "cat": "town",
        "interior": ["apothecary", "study"],
        "tags": _tags("서양란온실", "난초온실", "유리온실", "약초원", "원예연구실", "orchid-glasshouse", "orchidarium", "glasshouse", "conservatory"),
        "width": 8,
        "height": 7,
        "stamps": b02,
        "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 2, "cavity": "c69_rose_arbor_cavity_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"}],
    })

    # =========================================================================
    # 03. Rooftop-Garden Herbalist Studio (`8x8`, `medium`, `town`, `apothecary`/`study`/`house`)
    #     026-Stepped Herbalist: Forward-West 5w 2F Orchid-Skylight Studio (`x=0..4, y=0..7`)
    #     + Recessed-East 3w 1F Herb-Drying Rooftop Terrace (`x=5..7, y=2..6`)
    # =========================================================================
    b03 = [
        *_flat_parapet_deck(5, 2, 3, 2, moss_slabs, parapet_style="terracotta"),
        {"part": "c17_roof_herb_drying_2x1", "x": 5, "y": 3},
        _wall("plinth", 5, 5, 3),
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        {"part": "c43_addon_herb_drying_rack_2x2", "x": 6, "y": 5},
        # Forward-West 5w 2F Orchid-Monitor Herbalist Studio (`x=0..4, y=0..7`, +1 tile south!)
        *_flat_parapet_deck(0, 0, 5, 2, copper_slabs),
        {"part": "c69_crown_orchid_skylight_4x2", "x": 0, "y": 0},
        {"part": "c50_finial_slate_parapet_urn_1x2", "x": 4, "y": 0},
        *_slate_eave_span(0, 3, 5),
        _wall("ivory2f", 0, 4, 5),
        {"part": "c69_addon_vine_lattice_1x2", "x": 0, "y": 4},
        {"part": "ci_win_green_flowerbox_2w", "x": 1, "y": 4},
        {"part": "c05_sign_potion_1x1", "x": 3, "y": 4},
        _wall("plinth", 0, 6, 5),
        {"part": "ci_win_green_shutter_2w", "x": 0, "y": 6},
        {"part": "cavity_single_1x2", "x": 2, "y": 6},
        {"part": "c69_addon_lemon_tree_stand_2x2", "x": 3, "y": 6},
    ]
    buildings.append({
        "id": "c69_rooftop_garden_herbalist_studio",
        "name": "옥상정원 약초학자 스튜디오",
        "enName": "Rooftop-Garden Herbalist Studio",
        "description": "난초 육묘 유리 천창 모니터를 얹은 2층 약초 작업실 본채 옆으로 약초 건조대를 갖춘 이끼 옥상정원 별채가 한 칸 물러나 맞물린 약초학자의 스튜디오.",
        "cat": "town",
        "interior": ["apothecary", "study", "house"],
        "tags": _tags("약초학자", "약초공방", "약방", "옥상정원", "허브아틀리에", "herbalist-studio", "apothecary", "herb-garden", "studio"),
        "width": 8,
        "height": 8,
        "stamps": b03,
        "doorEvents": [{"x": 2, "y": 6, "w": 1, "h": 2, "cavity": "cavity_single_1x2", "doorClosed": "door_oak_single_f0", "doorStrip": "door_oak_single_strip"}],
    })

    # =========================================================================
    # 04. Sunlit Pergola Tea Pavilion (`6x6`, `small` [36], `town`, `tavern`/`shop`)
    #     Compact Stepped Tea Pavilion: Recessed-West 3w Tea Kitchen (`x=0..2, y=0..4`)
    #     + Forward-East 3w Vine-Pergola Tea Deck (`x=3..5, y=1..5`)
    # =========================================================================
    b04 = [
        *_flat_parapet_deck(0, 0, 3, 2, sandstone_slabs, parapet_style="terracotta"),
        {"part": "c13_roof_potted_herbs_2x1", "x": 0, "y": 1},
        _wall("stucco", 0, 3, 3),
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 2},
        {"part": "c26_win_blue_shutter_2w", "x": 0, "y": 3},
        # Forward-East 3w Sunlit Vine-Pergola Tea Pavilion (`x=3..5, y=1..5`, +1 tile south!)
        *_flat_parapet_deck(3, 1, 3, 2, timber_slabs, parapet_style="terracotta"),
        {"part": "c41_roof_pergola_vines_3x2", "x": 3, "y": 1},
        _wall("stucco", 3, 4, 3),
        {"part": "c15_sign_teacup_1x1", "x": 3, "y": 4},
        {"part": "cavity_single_1x2", "x": 4, "y": 4},
        {"part": "c69_addon_vine_lattice_1x2", "x": 5, "y": 4},
    ]
    buildings.append({
        "id": "c69_sunlit_pergola_tea_pavilion",
        "name": "햇살 페르골라 정원 다원",
        "enName": "Sunlit Pergola Tea Pavilion",
        "description": "푸른 덩굴이 드리워진 원목 페르골라 다원 정자와 찻잔 간판 앞으로 꽃향기가 번지는 아담한 6x6 햇살 정원 찻집.",
        "cat": "town",
        "interior": ["tavern", "shop"],
        "tags": _tags("다원", "찻집", "페르골라", "정원카페", "티파빌리온", "tea-pavilion", "pergola-teahouse", "garden-cafe", "teahouse"),
        "width": 6,
        "height": 6,
        "stamps": b04,
        "doorEvents": [{"x": 4, "y": 4, "w": 1, "h": 2, "cavity": "cavity_single_1x2", "doorClosed": "door_oak_single_f0", "doorStrip": "door_oak_single_strip"}],
    })

    # =========================================================================
    # 05. Rose-Arbor Courtyard Cottage (`9x8`, `large` [72], `town`, `house`)
    #     Unified Terracotta Roofs (SD2): Recessed-West 5w Terracotta-Hip Cottage (`x=0..4, y=0..6`)
    #     + Forward-East 4w Terracotta-Gable Citrus Wing (`x=5..8, y=0..7`)
    # =========================================================================
    b05 = [
        _hip_roof("terra", 0, 0, 5),
        {"part": "ci_dormer_terracotta_2x2", "x": 1, "y": 1},
        _wall("ivory2f", 0, 3, 5),
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 3},
        {"part": "c69_addon_vine_lattice_1x2", "x": 0, "y": 3},
        {"part": "ci_win_green_flowerbox_2w", "x": 1, "y": 3},
        _wall("plinth", 0, 5, 5),
        {"part": "c69_addon_vine_lattice_1x2", "x": 0, "y": 5},
        {"part": "c69_rose_arbor_cavity_2x2", "x": 1, "y": 5},
        {"part": "addon_lantern_lit", "x": 3, "y": 5},
        # Forward-East 4w Coherent Terracotta-Gable Wing (`x=5..8, y=0..7`, +1 tile south!)
        {"part": "nr_gable_cap_terra_4w", "x": 5, "y": 0},
        {"part": "nr_gable_slope_terra_4w", "x": 5, "y": 2},
        {"part": "nr_gable_front_terra_4w", "x": 5, "y": 3},
        _wall("plinth", 5, 6, 4),
        {"part": "lf_win_hood_flower_2w", "x": 5, "y": 6},
        {"part": "c69_addon_lemon_tree_stand_2x2", "x": 7, "y": 6},
    ]
    buildings.append({
        "id": "c69_rose_arbor_courtyard_cottage",
        "name": "장미 아치 안마당 코티지",
        "enName": "Rose-Arbor Courtyard Cottage",
        "description": "활짝 핀 붉은 장미 덩굴 아치 문과 테라코타 지붕 도머 본채 옆으로 화분창·레몬나무 박공 날개가 한 칸 전진해 포근한 꽃마당을 감싸는 전원 코티지.",
        "cat": "town",
        "interior": ["house"],
        "tags": _tags("장미코티지", "꽃집주택", "전원주택", "민가", "장미아치", "rose-cottage", "flower-cottage", "rose-arbor", "house"),
        "width": 9,
        "height": 8,
        "stamps": b05,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 2, "cavity": "c69_rose_arbor_cavity_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"}],
    })

    # =========================================================================
    # 06. Seed & Bulb Merchant's Conservatory (`9x8`, `large` [72], `town`, `shop`/`apothecary`)
    #     Forward-West 4w 2F Brick Tulip & Seed Shop (`x=0..3, y=0..7`)
    #     + Recessed-East 5w Beveled 3/4 Bulb-Forcing Glasshouse (`x=4..8, y=1..6`)
    # =========================================================================
    b06 = [
        _greenhouse_roof(4, 1, 5),
        {"part": "c69_finial_iron_glass_crest_2x2", "x": 6, "y": 0},
        _wall("plinth", 4, 5, 5),
        _wall("brick1f", 4, 4, 5),
        {"part": "c05_greenhouse_wall_2w", "x": 4, "y": 4},
        {"part": "c05_greenhouse_wall_2w", "x": 6, "y": 4},
        {"part": "c69_addon_vine_lattice_1x2", "x": 8, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
        {"part": "c05_addon_herb_planters_2x1", "x": 5, "y": 6},
        {"part": "c05_addon_herb_planters_2x1", "x": 7, "y": 6},
        # Forward-West 4w 2F Dutch-Brick Seed & Bulb Emporium (`x=0..3, y=0..7`, +1 tile south!)
        *_flat_parapet_deck(0, 0, 4, 2, cobble_slabs, parapet_style="brick"),
        {"part": "c14_roof_green_skylight_2x2", "x": 1, "y": 0},
        *_brick_frieze_span(0, 3, 4),
        _wall("brick1f", 0, 4, 4),
        {"part": "c25_win_dutch_cross_2w", "x": 0, "y": 4},
        {"part": "c25_sign_tulip_guild_1x1", "x": 2, "y": 4},
        {"part": "c52_hoist_pulley_sack_1x2", "x": 3, "y": 4},
        _wall("plinth", 0, 6, 4),
        {"part": "tc_win_shop_awning_2w", "x": 0, "y": 6},
        {"part": "cavity_single_1x2", "x": 2, "y": 6},
        {"part": "c14_sign_florist_1x1", "x": 3, "y": 6},
    ]
    buildings.append({
        "id": "c69_seed_bulb_merchant_conservatory",
        "name": "종자·구근 상인의 육묘 온실상회",
        "enName": "Seed & Bulb Merchant's Conservatory",
        "description": "튤립 길드 문장과 구근 자루 도르래가 달린 적벽돌 종자 상회 옆으로 희귀 구근을 키우는 3/4 유리온실 육묘동이 맞물린 원예 상인 건물.",
        "cat": "town",
        "interior": ["shop", "apothecary"],
        "tags": _tags("종자상점", "구근상회", "튤립상점", "모종가게", "육묘온실", "seed-merchant", "bulb-shop", "tulip-conservatory", "shop"),
        "width": 9,
        "height": 8,
        "stamps": b06,
        "doorEvents": [{"x": 2, "y": 6, "w": 1, "h": 2, "cavity": "cavity_single_1x2", "doorClosed": "door_oak_single_f0", "doorStrip": "door_oak_single_strip"}],
    })

    # =========================================================================
    # 07. Terraced Lavender & Perfume Atelier (`9x9`, `large` [81], `town`, `shop`/`apothecary`/`study`)
    #     Recessed-West 4w Lavender Drying Terrace (`x=0..3, y=1..7`)
    #     + Forward-East 5w 2F Perfume Boutique & Herb Pergola (`x=4..8, y=0..8`)
    # =========================================================================
    b07 = [
        *_flat_parapet_deck(0, 1, 4, 2, sandstone_slabs, parapet_style="terracotta"),
        {"part": "c17_roof_herb_drying_2x1", "x": 1, "y": 2},
        _wall("stucco", 0, 4, 4),
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
        {"part": "c26_win_blue_shutter_2w", "x": 1, "y": 4},
        _wall("sandstone_p", 0, 6, 4),
        {"part": "c53_addon_whitewash_stairs_2x2", "x": 0, "y": 6},
        {"part": "c69_addon_lemon_tree_stand_2x2", "x": 2, "y": 6},
        # Forward-East 5w 2F Perfume Boutique & Herb Pergola (`x=4..8, y=0..8`, +1 tile south!)
        *_flat_parapet_deck(4, 0, 5, 2, whitewash_slabs, parapet_style="marble"),
        {"part": "c50_roof_herb_pergola_trellis_3x2", "x": 5, "y": 0},
        *_marble_eave_span(4, 3, 5),
        _wall("ivory2f", 4, 4, 5),
        {"part": "rm_win_juliette_lit_2w", "x": 5, "y": 4},
        {"part": "c69_addon_vine_lattice_1x2", "x": 8, "y": 4},
        *_sandstone_cornice_span(4, 6, 5),
        {"part": "c53_addon_terracotta_pergola_3x1", "x": 4, "y": 6},
        _wall("ivory1f", 4, 7, 5),
        {"part": "c45_win_perfume_display_2w", "x": 4, "y": 7},
        {"part": "c69_rose_arbor_cavity_2x2", "x": 6, "y": 7},
        {"part": "addon_lantern_lit", "x": 8, "y": 7},
    ]
    buildings.append({
        "id": "c69_terraced_lavender_perfume_atelier",
        "name": "테라스 라벤더 향수 공방",
        "enName": "Terraced Lavender & Perfume Atelier",
        "description": "백회 외부 계단과 레몬나무·라벤더 건조 테라스를 갖춘 서측 증류동 옆으로 향수병 진열창과 장미 아치 문이 우아한 2층 향수 부티크가 전진한 조향 아틀리에.",
        "cat": "town",
        "interior": ["shop", "apothecary", "study"],
        "tags": _tags("향수공방", "조향실", "라벤더", "향수상점", "아로마공방", "perfume-atelier", "perfumery", "lavender-terrace", "apothecary"),
        "width": 9,
        "height": 9,
        "stamps": b07,
        "doorEvents": [{"x": 6, "y": 7, "w": 2, "h": 2, "cavity": "c69_rose_arbor_cavity_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"}],
    })

    # =========================================================================
    # 08. U-Courtyard Fountain Garden Villa (`11x9`, `large` [99], `town`, `house`/`great_hall`)
    #     050-Benchmark U-Villa: Central Orchid-Skylight Hall (`x=3..7, y=0..6`, door `dy=6`)
    #     + Fountain Courtyard (`y=7..8`) + Twin Projecting Flower Wings (`x=0..2` & `x=8..10`, `y=2..8`)
    # =========================================================================
    b08 = [
        *_flat_parapet_deck(3, 0, 5, 2, marble_slabs, parapet_style="marble"),
        {"part": "c69_crown_orchid_skylight_4x2", "x": 3, "y": 0},
        {"part": "c50_finial_slate_parapet_urn_1x2", "x": 7, "y": 0},
        _wall("ivory2f", 3, 3, 5),
        {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 3},
        {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 3},
        {"part": "rm_win_rose_oculus_2w", "x": 4, "y": 3},
        {"part": "c69_addon_vine_lattice_1x2", "x": 6, "y": 3},
        _wall("ivory1f", 3, 5, 5),
        {"part": "addon_lantern_lit", "x": 3, "y": 5},
        {"part": "c69_rose_arbor_cavity_2x2", "x": 4, "y": 5},
        {"part": "addon_lantern_lit", "x": 6, "y": 5},
        # Walkable Paved Fountain Courtyard (`x=3..7, y=7..8`, entrance lane `x=4..5` open!)
        *[
            {"part": "c15_slab_marble_1x1" if (cx + cy) % 2 == 0 else "c41_slab_sandstone_1x1", "x": cx, "y": cy}
            for cy in (7, 8)
            for cx in range(3, 8)
        ],
        {"part": "c08_addon_topiary_urn_1x2", "x": 3, "y": 7},
        {"part": "c41_addon_courtyard_fountain_2x2", "x": 6, "y": 7},
        # Forward-West 3w Flower Wing (`x=0..2, y=2..8`, +2 tiles south!)
        *_flat_parapet_deck(0, 2, 3, 2, sandstone_slabs, parapet_style="terracotta"),
        {"part": "c20_roof_cypress_urn_1x2", "x": 0, "y": 2},
        _wall("sandstone", 0, 5, 3),
        {"part": "c44_win_iron_bay_planter_2w", "x": 0, "y": 5},
        _wall("sandstone_p", 0, 7, 3),
        {"part": "ci_win_green_flowerbox_2w", "x": 0, "y": 7},
        {"part": "c69_addon_vine_lattice_1x2", "x": 2, "y": 7},
        # Forward-East 3w Flower Wing (`x=8..10, y=2..8`, +2 tiles south!)
        *_flat_parapet_deck(8, 2, 3, 2, sandstone_slabs, parapet_style="terracotta"),
        {"part": "c20_roof_cypress_urn_1x2", "x": 10, "y": 2},
        _wall("sandstone", 8, 5, 3),
        {"part": "c44_win_iron_bay_planter_2w", "x": 9, "y": 5},
        _wall("sandstone_p", 8, 7, 3),
        {"part": "c69_addon_vine_lattice_1x2", "x": 8, "y": 7},
        {"part": "ci_win_green_flowerbox_2w", "x": 9, "y": 7},
    ]
    buildings.append({
        "id": "c69_u_courtyard_fountain_garden_villa",
        "name": "U자 분수 중정 플라워 빌라",
        "enName": "U-Courtyard Fountain Garden Villa",
        "description": "사이프러스 화분과 꽃창을 단 좌우 대칭 익랑이 2칸 전진해 분수 포석 중정과 장미 아치 본관, 서양란 유리 천창을 포근히 감싸는 플라워 빌라.",
        "cat": "town",
        "interior": ["house", "great_hall"],
        "tags": _tags("플라워빌라", "중정저택", "분수정원", "저택", "민가", "빌라", "garden-villa", "courtyard-villa", "fountain-courtyard", "house"),
        "width": 11,
        "height": 9,
        "stamps": b08,
        "doorEvents": [{"x": 4, "y": 5, "w": 2, "h": 2, "cavity": "c69_rose_arbor_cavity_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"}],
    })

    # =========================================================================
    # 09. Apothecary Medicinal Herb Glasshouse (`10x8`, `large` [80], `town`, `apothecary`/`study`)
    #     Forward-West 4w 2F Slate Alembic Dispensary (`x=0..3, y=0..7`)
    #     + Recessed-East 6w Beveled 3/4 Glass Medicinal Wing (`x=4..9, y=1..6`)
    # =========================================================================
    b09 = [
        _greenhouse_roof(4, 1, 6),
        {"part": "c69_finial_iron_glass_crest_2x2", "x": 6, "y": 0},
        _wall("plinth", 4, 5, 6),
        {"part": "c05_greenhouse_wall_2w", "x": 4, "y": 4},
        {"part": "c05_greenhouse_wall_2w", "x": 6, "y": 4},
        {"part": "c05_greenhouse_wall_2w", "x": 8, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
        {"part": "c05_addon_herb_planters_2x1", "x": 5, "y": 6},
        {"part": "c05_addon_herb_planters_2x1", "x": 8, "y": 6},
        # Forward-West 4w 2F Stone Alembic Dispensary (`x=0..3, y=0..7`, +1 tile south!)
        _hip_roof("slate", 0, 0, 4),
        {"part": "cg_chimney_alchemist_flue", "x": 1, "y": 0},
        _wall("stone", 0, 3, 4),
        {"part": "c57_win_alchemical_retort_2w", "x": 1, "y": 3},
        *_stone_band_span(0, 5, 4),
        _wall("plinth", 0, 6, 4),
        {"part": "c05_sign_potion_1x1", "x": 0, "y": 6},
        {"part": "cavity_arch_2x2", "x": 1, "y": 6},
        {"part": "addon_lantern_lit", "x": 3, "y": 6},
    ]
    buildings.append({
        "id": "c69_apothecary_medicinal_glasshouse",
        "name": "약방 약용식물 유리온실",
        "enName": "Apothecary Medicinal Herb Glasshouse",
        "description": "레토르트 유리창과 동테 증류 굴뚝이 솟은 석조 조제 약방 본동 옆으로 희귀 약용식물을 재배하는 6칸 폭 3/4 유리온실이 연결된 약초 온실.",
        "cat": "town",
        "interior": ["apothecary", "study"],
        "tags": _tags("약초온실", "약방", "약용식물원", "연금약방", "포션원료", "medicinal-glasshouse", "apothecary", "herbarium", "greenhouse"),
        "width": 10,
        "height": 8,
        "stamps": b09,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 2, "cavity": "cavity_arch_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"}],
    })

    # =========================================================================
    # 10. Vineyard & Citrus Orangery Hall (`11x8`, `large` [88], `town`, `great_hall`/`tavern`/`shop`)
    #     Recessed-West 7w Classical Sandstone Orangery (`x=0..6, y=0..6`)
    #     + Forward-East 4w Vine-Arbor Citrus Loggia (`x=7..10, y=1..7`)
    # =========================================================================
    b10 = [
        *_flat_parapet_deck(0, 0, 7, 2, sandstone_slabs, parapet_style="marble"),
        {"part": "c69_crown_orchid_skylight_4x2", "x": 1, "y": 0},
        {"part": "c50_finial_slate_parapet_urn_1x2", "x": 6, "y": 0},
        _wall("sandstone", 0, 3, 7),
        {"part": "c12_ao_seam_left_1x3", "x": 6, "y": 3},
        {"part": "tc2_win_guild_arch_2w", "x": 1, "y": 3},
        {"part": "tc2_win_guild_arch_2w", "x": 4, "y": 3},
        _wall("sandstone_p", 0, 5, 7),
        {"part": "c69_addon_lemon_tree_stand_2x2", "x": 0, "y": 5},
        {"part": "c26_sign_olive_wine_1x1", "x": 2, "y": 5},
        {"part": "c69_rose_arbor_cavity_2x2", "x": 3, "y": 5},
        {"part": "c26_addon_amphora_citrus_2x1", "x": 5, "y": 6},
        # Forward-East 4w Vine-Arbor Citrus Loggia Wing (`x=7..10, y=1..7`, +1 tile south!)
        *_flat_parapet_deck(7, 1, 4, 2, sandstone_slabs, parapet_style="terracotta"),
        {"part": "c20_roof_vine_arbor_3x1", "x": 7, "y": 2},
        _wall("stucco", 7, 4, 4),
        {"part": "c26_win_blue_shutter_2w", "x": 8, "y": 4},
        _wall("sandstone_p", 7, 6, 4),
        {"part": "c26_loggia_arch_2x2", "x": 7, "y": 6},
        {"part": "c69_addon_lemon_tree_stand_2x2", "x": 9, "y": 6},
    ]
    buildings.append({
        "id": "c69_vineyard_citrus_orangery_hall",
        "name": "포도원·시트러스 오랑주리 홀",
        "enName": "Vineyard & Citrus Orangery Hall",
        "description": "유리 천창과 높은 아치창 아래 테라코타 레몬나무·암포라가 늘어선 고전 사암 오랑주리 홀과 포도 덩굴 아케이드 로지아 동익이 어우러진 연회관.",
        "cat": "town",
        "interior": ["great_hall", "tavern", "shop"],
        "tags": _tags("오랑주리", "감귤온실", "레몬온실", "포도원회관", "와이너리", "orangery", "citrus-hall", "vineyard", "great-hall"),
        "width": 11,
        "height": 8,
        "stamps": b10,
        "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 2, "cavity": "c69_rose_arbor_cavity_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"}],
    })

    # =========================================================================
    # 11. Ivy-Lattice Botanical Illustrator House (`8x9`, `large` [72], `town`, `study`/`house`)
    #     Recessed-West 4w 2F Northlight Glass-Lantern Atelier (`x=0..3, y=0..7`)
    #     + Forward-East 4w Slate-Gable Illustrator Cottage (`x=4..7, y=1..8`)
    # =========================================================================
    b11 = [
        *_flat_parapet_deck(0, 0, 4, 2, slate_slabs),
        {"part": "c17_roof_glass_lantern_3x2", "x": 0, "y": 0},
        *_slate_eave_span(0, 3, 4),
        _wall("stone", 0, 4, 4),
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
        {"part": "c69_addon_vine_lattice_1x2", "x": 0, "y": 4},
        {"part": "mc_win_ivy_lit_2w", "x": 1, "y": 4},
        _wall("plinth", 0, 6, 4),
        {"part": "lf_win_bay_flower_3w", "x": 0, "y": 6},
        {"part": "c69_addon_vine_lattice_1x2", "x": 3, "y": 6},
        # Forward-East 4w Unified Slate-Gable Residence (`x=4..7, y=1..8`, +1 tile south!)
        {"part": "nr_gable_cap_slate_4w", "x": 4, "y": 1},
        {"part": "nr_gable_slope_slate_4w", "x": 4, "y": 3},
        {"part": "nr_gable_front_slate_4w", "x": 4, "y": 4},
        _wall("plinth", 4, 7, 4),
        {"part": "c27_sign_palette_brush_1x1", "x": 4, "y": 7},
        {"part": "cavity_single_1x2", "x": 5, "y": 7},
        {"part": "c69_addon_vine_lattice_1x2", "x": 6, "y": 7},
        {"part": "addon_lantern_lit", "x": 7, "y": 7},
    ]
    buildings.append({
        "id": "c69_ivy_lattice_illustrator_house",
        "name": "담쟁이 격자 식물 세밀화가의 집",
        "enName": "Ivy-Lattice Botanical Illustrator House",
        "description": "유리 채광창과 3칸 꽃 퇴창이 설치된 서측 세밀화 화실 앞으로 팔레트 간판과 덩굴 격자 패널이 장식된 청석 박공 살림채가 한 칸 돌출한 예술가 가옥.",
        "cat": "town",
        "interior": ["study", "house"],
        "tags": _tags("세밀화가", "식물화가", "화실", "담쟁이집", "서재", "민가", "illustrator-house", "botanical-atelier", "ivy-house", "study"),
        "width": 8,
        "height": 9,
        "stamps": b11,
        "doorEvents": [{"x": 5, "y": 7, "w": 1, "h": 2, "cavity": "cavity_single_1x2", "doorClosed": "door_oak_single_f0", "doorStrip": "door_oak_single_strip"}],
    })

    # =========================================================================
    # 12. Rooftop-Meadow Eco Flat-Roof Home (`9x8`, `large` [72], `town`, `house`)
    #     Recessed-East 4w 2F Moss-Slab Skylight Loft (`x=5..8, y=0..6`)
    #     + Forward-West 5w Living-Turf & Herb-Pergola Eco Home (`x=0..4, y=1..7`)
    # =========================================================================
    b12 = [
        *_flat_parapet_deck(5, 0, 4, 2, moss_slabs),
        {"part": "c14_roof_green_skylight_2x2", "x": 6, "y": 0},
        _wall("stone", 5, 3, 4),
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
        {"part": "ci_win_green_shutter_2w", "x": 6, "y": 3},
        _wall("plinth", 5, 5, 4),
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        {"part": "c69_addon_lemon_tree_stand_2x2", "x": 6, "y": 5},
        {"part": "c69_addon_vine_lattice_1x2", "x": 8, "y": 5},
        # Forward-West 5w Living-Turf & Herb-Pergola Eco Residence (`x=0..4, y=1..7`, +1 tile south!)
        *_flat_parapet_deck(0, 1, 5, 2, turf_slabs),
        {"part": "c50_roof_herb_pergola_trellis_3x2", "x": 1, "y": 1},
        _wall("timber2f", 0, 4, 5),
        {"part": "ci_win_green_flowerbox_2w", "x": 1, "y": 4},
        {"part": "c69_addon_vine_lattice_1x2", "x": 3, "y": 4},
        _wall("plinth", 0, 6, 5),
        {"part": "c69_addon_vine_lattice_1x2", "x": 0, "y": 6},
        {"part": "c69_rose_arbor_cavity_2x2", "x": 1, "y": 6},
        {"part": "c01_addon_water_barrel_1x2", "x": 3, "y": 6},
        {"part": "c01_sign_home_wreath_1x1", "x": 4, "y": 6},
    ]
    buildings.append({
        "id": "c69_rooftop_meadow_eco_home",
        "name": "옥상 초지 에코 평지붕 주택",
        "enName": "Rooftop-Meadow Eco Flat-Roof Home",
        "description": "푸른 잔디 초지 슬래브와 허브 페르골라·빗물통·장미 아치 현관을 갖춘 본채 뒤로 온실 천창을 얹은 이끼 지붕 다락동이 단차를 이루는 친환경 주택.",
        "cat": "town",
        "interior": ["house"],
        "tags": _tags("옥상초지", "친환경주택", "잔디지붕", "정원주택", "민가", "rooftop-meadow", "eco-home", "green-roof", "house"),
        "width": 9,
        "height": 8,
        "stamps": b12,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 2, "cavity": "c69_rose_arbor_cavity_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"}],
    })

    # =========================================================================
    # 13. Glass-Atrium Garden Bistro Cafe (`10x8`, `large` [80], `town`, `tavern`/`shop`)
    #     Forward-West 6w Beveled 3/4 Glasshouse Atrium Cafe (`x=0..5, y=1..7`)
    #     + Recessed-East 4w 2F Rooftop-Umbrella Bistro Kitchen (`x=6..9, y=0..6`)
    # =========================================================================
    b13 = [
        *_flat_parapet_deck(6, 0, 4, 2, cobble_slabs),
        {"part": "c46_addon_bistro_umbrella_2x2", "x": 7, "y": 0},
        _wall("ivory2f", 6, 3, 4),
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
        {"part": "tc_win_flowerbox_lit_2w", "x": 7, "y": 3},
        _wall("brick1f", 6, 5, 4),
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
        {"part": "c46_addon_lantern_arch_2x2", "x": 7, "y": 5},
        # Forward-West 6w Beveled 3/4 Glasshouse Atrium Bistro (`x=0..5, y=1..7`, +1 tile south!)
        _greenhouse_roof(0, 1, 6),
        {"part": "c69_finial_iron_glass_crest_2x2", "x": 2, "y": 0},
        _wall("plinth", 0, 6, 6),
        {"part": "c05_greenhouse_wall_2w", "x": 0, "y": 4},
        {"part": "c05_greenhouse_wall_2w", "x": 2, "y": 4},
        {"part": "c05_greenhouse_wall_2w", "x": 4, "y": 4},
        {"part": "c14_addon_striped_awning_3x1", "x": 0, "y": 5},
        {"part": "c50_addon_recessed_cafe_bench_3x2", "x": 0, "y": 6},
        {"part": "cavity_double_2x2", "x": 3, "y": 6},
        {"part": "c14_sign_coffee_1x1", "x": 5, "y": 6},
        {"part": "c03_addon_menu_board_1x1", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c69_glass_atrium_garden_bistro",
        "name": "유리 아트리움 가든 비스트로 카페",
        "enName": "Glass-Atrium Garden Bistro Cafe",
        "description": "햇살이 쏟아지는 3/4 경사 유리 아트리움 온실 홀과 원목 테라스 벤치 옆으로 옥상 파라솔·랜턴 아치가 있는 2층 주방동이 연결된 가든 비스트로 카페.",
        "cat": "town",
        "interior": ["tavern", "shop"],
        "tags": _tags("온실카페", "가든비스트로", "보타니컬카페", "브런치카페", "주점", "glass-atrium", "garden-bistro", "greenhouse-cafe", "cafe"),
        "width": 10,
        "height": 8,
        "stamps": b13,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 2, "cavity": "cavity_double_2x2", "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"}],
    })

    # =========================================================================
    # 14. Lily-Pond Meditation Sanctuary (`10x10`, `large` [100], `town`, `chapel`/`study`)
    #     L-Cloister + Koi & Water-Lily Pond Forecourt: Recessed-West 6w Sanctuary (`x=0..5, y=0..7`, door `dy=7`)
    #     + Twin Koi-Lily Basins Forecourt (`y=8..9`) + Forward-East 4w Cloister Gazebo Wing (`x=6..9, y=3..9`)
    # =========================================================================
    b14 = [
        _hip_roof("slate", 0, 1, 6),
        {"part": "rs_addon_arcane_spirelet", "x": 2, "y": 0},
        _wall("nave2f", 0, 4, 6),
        {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 4},
        {"part": "c69_addon_vine_lattice_1x2", "x": 0, "y": 4},
        {"part": "cc_win_rose_chapel_2w", "x": 2, "y": 4},
        {"part": "c69_addon_vine_lattice_1x2", "x": 4, "y": 4},
        _wall("nave1f", 0, 6, 6),
        {"part": "c55_addon_incense_tripod_1x2", "x": 1, "y": 6},
        {"part": "rm_cavity_marble_2x2", "x": 2, "y": 6},
        {"part": "addon_lantern_lit", "x": 4, "y": 6},
        # Walkable Koi & Water-Lily Pond Forecourt (`x=0..5, y=8..9`, central lane `x=2..3` clear!)
        *[
            {"part": "c15_slab_marble_1x1" if (cx + cy) % 2 == 0 else "c13_slab_moss_a", "x": cx, "y": cy}
            for cy in (8, 9)
            for cx in range(0, 6)
        ],
        {"part": "c69_addon_koi_lily_basin_2x2", "x": 0, "y": 8},
        {"part": "c69_addon_koi_lily_basin_2x2", "x": 4, "y": 8},
        # Forward-East 4w Marble Gazebo Cloister Wing (`x=6..9, y=3..9`, +2 tiles south!)
        *_flat_parapet_deck(6, 3, 4, 2, marble_slabs, parapet_style="marble"),
        {"part": "c20_roof_marble_gazebo_3x2", "x": 6, "y": 3},
        _wall("nave2f", 6, 6, 4),
        {"part": "sl_win_lancet_stained", "x": 7, "y": 6},
        _wall("nave1f", 6, 8, 4),
        {"part": "c69_addon_vine_lattice_1x2", "x": 6, "y": 8},
        {"part": "c55_arcade_cloister_bay_2x2", "x": 7, "y": 8},
    ]
    buildings.append({
        "id": "c69_lily_pond_meditation_sanctuary",
        "name": "수련 연못 명상 성소",
        "enName": "Lily-Pond Meditation Sanctuary",
        "description": "비단잉어와 수련이 떠 있는 두 쌍의 팔각 석조 수조 마당 너머로 장미창 본당과 대리석 가제보 명상 회랑이 고요히 감싸는 정원 성소.",
        "cat": "town",
        "interior": ["chapel", "study"],
        "tags": _tags("수련연못", "명상성소", "정원예배당", "잉어연못", "성소", "lily-pond", "meditation-sanctuary", "garden-chapel", "koi-pond"),
        "width": 10,
        "height": 10,
        "stamps": b14,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 2, "cavity": "rm_cavity_marble_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"}],
    })

    # =========================================================================
    # 15. Twin-Wing Arboretum Study Center (`12x9`, `large` [108], `town`, `classroom`/`library`/`study`)
    #     027-Symmetric Arboretum: Central Orchid-Monitor Lecture Hall (`x=4..7, y=0..7`, door `dy=7`)
    #     + Twin Forward 4w Beveled 3/4 Glass Arboretum Wings (`x=0..3` & `x=8..11`, `y=2..8`)
    # =========================================================================
    b15 = [
        *_flat_parapet_deck(4, 0, 4, 2, copper_slabs),
        {"part": "c69_crown_orchid_skylight_4x2", "x": 4, "y": 0},
        *_slate_eave_span(4, 3, 4),
        _wall("stone", 4, 4, 4),
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 4},
        {"part": "cg_win_civic_council_2w", "x": 5, "y": 4},
        _wall("plinth", 4, 6, 4),
        {"part": "c17_sign_owl_book_1x1", "x": 4, "y": 6},
        {"part": "cavity_arch_2x2", "x": 5, "y": 6},
        {"part": "c30_sign_school_slate_1x1", "x": 7, "y": 6},
        # Walkable Forecourt Terrace (`x=4..7, y=8`)
        *[{"part": "c41_slab_sandstone_1x1", "x": cx, "y": 8} for cx in range(4, 8)],
        # Forward-West 4w Beveled 3/4 Glass Arboretum Wing (`x=0..3, y=2..8`, +1 tile south!)
        _greenhouse_roof(0, 2, 4),
        _wall("plinth", 0, 7, 4),
        {"part": "c05_greenhouse_wall_2w", "x": 0, "y": 5},
        {"part": "c05_greenhouse_wall_2w", "x": 2, "y": 5},
        {"part": "c69_addon_lemon_tree_stand_2x2", "x": 0, "y": 7},
        {"part": "c05_addon_herb_planters_2x1", "x": 2, "y": 8},
        # Forward-East 4w Beveled 3/4 Glass Arboretum Wing (`x=8..11, y=2..8`, +1 tile south!)
        _greenhouse_roof(8, 2, 4),
        _wall("plinth", 8, 7, 4),
        {"part": "c05_greenhouse_wall_2w", "x": 8, "y": 5},
        {"part": "c05_greenhouse_wall_2w", "x": 10, "y": 5},
        {"part": "c05_addon_herb_planters_2x1", "x": 8, "y": 8},
        {"part": "c69_addon_lemon_tree_stand_2x2", "x": 10, "y": 7},
    ]
    buildings.append({
        "id": "c69_twin_wing_arboretum_study_center",
        "name": "쌍익 수목원 학술 연구관",
        "enName": "Twin-Wing Arboretum Study Center",
        "description": "유리 천창을 올린 중앙 식물 도서·강의동 양옆으로 대칭 전진한 두 동의 3/4 유리온실 수목 전시관이 앞마당을 감싸는 수목원 학술 연구관.",
        "cat": "town",
        "interior": ["classroom", "library", "study"],
        "tags": _tags("수목원", "식물학술원", "원예학교", "도서관", "강의동", "arboretum", "botanical-study", "classroom", "library"),
        "width": 12,
        "height": 9,
        "stamps": b15,
        "doorEvents": [{"x": 5, "y": 6, "w": 2, "h": 2, "cavity": "cavity_arch_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"}],
    })

    # =========================================================================
    # 16. Beekeeper's Wildflower Nursery (`6x6`, `small` [36], `town`, `apothecary`/`shop`/`house`)
    #     Compact Rustic Nursery: Recessed-East 3w Turf-Roof Apiary Shed (`x=3..5, y=0..4`)
    #     + Forward-West 4w Shingle-Hip Wildflower Cottage (`x=0..3, y=1..5`)
    # =========================================================================
    b16 = [
        *_flat_parapet_deck(3, 0, 3, 2, turf_slabs, parapet_style="terracotta"),
        {"part": "c13_roof_potted_herbs_2x1", "x": 4, "y": 1},
        _wall("plinth", 3, 3, 3),
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
        {"part": "c29_addon_beehives_2x1", "x": 4, "y": 4},
        # Forward-West 4w Shingle-Hip Wildflower Cottage (`x=0..3, y=1..5`, +1 tile south!)
        _hip_roof("shingle", 0, 1, 4),
        {"part": "tc2_roof_fern_2w", "x": 1, "y": 1},
        _wall("timber1f", 0, 4, 4),
        {"part": "ci_win_green_flowerbox_2w", "x": 0, "y": 4},
        {"part": "cavity_single_1x2", "x": 2, "y": 4},
        {"part": "c29_sign_honey_bee_1x1", "x": 3, "y": 4},
    ]
    buildings.append({
        "id": "c69_beekeeper_wildflower_nursery",
        "name": "양봉가의 야생화 육묘장",
        "enName": "Beekeeper's Wildflower Nursery",
        "description": "꿀벌 간판과 양치식물 너와지붕 야생화 오두막 옆으로 잔디 지붕 아래 원목 벌통이 놓인 양봉 별채가 아담하게 맞물린 6x6 야생화 육묘장.",
        "cat": "town",
        "interior": ["apothecary", "shop", "house"],
        "tags": _tags("양봉장", "야생화농원", "꿀가게", "밀원식물", "육묘장", "beekeeper-nursery", "apiary", "wildflower", "honey-shop"),
        "width": 6,
        "height": 6,
        "stamps": b16,
        "doorEvents": [{"x": 2, "y": 4, "w": 1, "h": 2, "cavity": "cavity_single_1x2", "doorClosed": "door_oak_single_f0", "doorStrip": "door_oak_single_strip"}],
    })

    # =========================================================================
    # 17. Noble Estate Palm-House Wing (`12x9`, `large` [108], `town`, `great_hall`/`house`)
    #     Forward-West 5w 2F Neoclassical Marble Palm-Salon (`x=0..4, y=0..8`)
    #     + Recessed-East 7w Grand Beveled 3/4 Palm-House Conservatory (`x=5..11, y=0..7`)
    # =========================================================================
    b17 = [
        _greenhouse_roof(5, 1, 7),
        {"part": "c69_finial_iron_glass_crest_2x2", "x": 7, "y": 0},
        _wall("plinth", 5, 6, 7),
        _wall("ivory1f", 5, 4, 7),
        {"part": "c05_greenhouse_wall_2w", "x": 5, "y": 4},
        {"part": "c05_greenhouse_wall_2w", "x": 7, "y": 4},
        {"part": "c05_greenhouse_wall_2w", "x": 9, "y": 4},
        {"part": "c69_addon_vine_lattice_1x2", "x": 11, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 6},
        {"part": "c58_addon_rose_balustrade_2x1", "x": 5, "y": 7},
        {"part": "c69_addon_koi_lily_basin_2x2", "x": 7, "y": 6},
        {"part": "c69_addon_lemon_tree_stand_2x2", "x": 9, "y": 6},
        {"part": "c08_addon_topiary_urn_1x2", "x": 11, "y": 6},
        # Forward-West 5w 2F Neoclassical Marble Palm-Salon (`x=0..4, y=0..8`, +1 tile south!)
        *_flat_parapet_deck(0, 0, 5, 2, marble_slabs, parapet_style="marble"),
        {"part": "c58_cupola_marble_gazebo_3x2", "x": 1, "y": 0},
        *_marble_eave_span(0, 3, 5),
        _wall("stone", 0, 4, 5),
        {"part": "c58_win_gilded_ballroom_2w", "x": 1, "y": 4},
        {"part": "c20_banner_royal_1x2", "x": 3, "y": 4},
        *_marble_eave_span(0, 6, 5),
        _wall("plinth", 0, 7, 5),
        {"part": "c08_addon_topiary_urn_1x2", "x": 0, "y": 7},
        {"part": "c69_rose_arbor_cavity_2x2", "x": 1, "y": 7},
        {"part": "c08_addon_topiary_urn_1x2", "x": 3, "y": 7},
        {"part": "addon_lantern_lit", "x": 4, "y": 7},
    ]
    buildings.append({
        "id": "c69_noble_estate_palm_house_wing",
        "name": "귀족 영지 야자수 대온실 별관",
        "enName": "Noble Estate Palm-House Wing",
        "description": "대리석 가제보 큐폴라와 황금 연회장 창을 갖춘 귀족 살롱 본관 옆으로 잉어 수련 연못·레몬나무·장미 난간이 어우러진 7칸 폭 야자수 유리온실이 펼쳐진 대저택 별관.",
        "cat": "town",
        "interior": ["great_hall", "house"],
        "tags": _tags("야자수온실", "귀족온실", "영지별관", "대연회장", "플라워저택", "palm-house", "noble-conservatory", "estate-wing", "great-hall"),
        "width": 12,
        "height": 9,
        "stamps": b17,
        "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 2, "cavity": "c69_rose_arbor_cavity_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"}],
    })

    # =========================================================================
    # 18. Municipal Park Gardener's Lodge (`9x8`, `large` [72], `town`, `house`/`study`/`shop`)
    #     Recessed-West 5w 2F Weathered-Timber Lodge (`x=0..4, y=0..6`)
    #     + Forward-East 4w Beveled 3/4 Glass Seedling Cold-Frame Wing (`x=5..8, y=2..7`)
    # =========================================================================
    b18 = [
        _hip_roof("timber", 0, 0, 5),
        {"part": "wt_chimney_stone_2x2", "x": 1, "y": 0},
        _wall("timber2f", 0, 3, 5),
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 3},
        {"part": "tc_win_flowerbox_lit_2w", "x": 1, "y": 3},
        {"part": "c69_addon_vine_lattice_1x2", "x": 3, "y": 3},
        _wall("plinth", 0, 5, 5),
        {"part": "c07_addon_notice_board_2x1", "x": 0, "y": 5},
        {"part": "c01_addon_flowerbed_2x1", "x": 0, "y": 6},
        {"part": "cavity_single_1x2", "x": 2, "y": 5},
        {"part": "c31_sign_pine_ranger_1x1", "x": 3, "y": 5},
        {"part": "addon_lantern_lit", "x": 4, "y": 5},
        # Forward-East 4w Beveled 3/4 Glass Seedling House (`x=5..8, y=2..7`, +1 tile south!)
        _greenhouse_roof(5, 2, 4),
        _wall("plinth", 5, 6, 4),
        {"part": "c05_greenhouse_wall_2w", "x": 5, "y": 5},
        {"part": "c05_greenhouse_wall_2w", "x": 7, "y": 5},
        {"part": "c38_addon_orchard_stand_2x1", "x": 5, "y": 7},
        {"part": "c05_addon_herb_planters_2x1", "x": 7, "y": 7},
    ]
    buildings.append({
        "id": "c69_municipal_park_gardeners_lodge",
        "name": "시립 공원 정원사 관리소",
        "enName": "Municipal Park Gardener's Lodge",
        "description": "공원 안내판과 솔방울 문장이 걸린 반목조 정원사 관리 숙소 옆으로 계절 꽃모종을 기르는 3/4 유리 육묘 온실이 한 칸 돌출된 시립 공원 관리소.",
        "cat": "town",
        "interior": ["house", "study", "shop"],
        "tags": _tags("정원사숙소", "공원관리소", "시립공원", "육묘실", "원예관리소", "gardeners-lodge", "park-keeper", "seedling-house", "lodge"),
        "width": 9,
        "height": 8,
        "stamps": b18,
        "doorEvents": [{"x": 2, "y": 5, "w": 1, "h": 2, "cavity": "cavity_single_1x2", "doorClosed": "door_oak_single_f0", "doorStrip": "door_oak_single_strip"}],
    })

    # =========================================================================
    # 19. University Botanical Research Glasshouse (`13x10`, `large` [130], `town`, `classroom`/`study`/`library`/`apothecary`)
    #     3-Mass Academic Complex: West 4w Herbarium Archive (`x=0..3, y=1..8`)
    #     + Forward Central 5w Orchid-Monitor Lecture Pavilion (`x=4..8, y=0..9`)
    #     + East 4w Beveled 3/4 Tropical Research Glasshouse (`x=9..12, y=1..8`)
    # =========================================================================
    b19 = [
        *_flat_parapet_deck(0, 1, 4, 2, slate_slabs),
        {"part": "c50_addon_brass_sundial_vane_2x2", "x": 1, "y": 1},
        *_slate_eave_span(0, 4, 4),
        _wall("stone", 0, 5, 4),
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
        {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 5},
        _wall("plinth", 0, 7, 4),
        {"part": "c69_addon_vine_lattice_1x2", "x": 0, "y": 7},
        {"part": "c02_win_book_display_2w", "x": 1, "y": 7},
        # Recessed-East 4w Beveled 3/4 Tropical Research Glasshouse (`x=9..12, y=1..8`)
        _greenhouse_roof(9, 2, 4),
        {"part": "c69_finial_iron_glass_crest_2x2", "x": 10, "y": 1},
        _wall("plinth", 9, 7, 4),
        {"part": "c05_greenhouse_wall_2w", "x": 9, "y": 5},
        {"part": "c05_greenhouse_wall_2w", "x": 11, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 7},
        {"part": "c69_addon_lemon_tree_stand_2x2", "x": 9, "y": 7},
        {"part": "c05_addon_herb_planters_2x1", "x": 11, "y": 8},
        # Forward-Central (+1 tile south!) 5w Deep-Deck Botanical Lecture Hall (`x=4..8, y=0..9`)
        *_flat_parapet_deck(4, 0, 5, 3, copper_slabs),
        {"part": "c69_crown_orchid_skylight_4x2", "x": 4, "y": 0},
        {"part": "c50_finial_slate_parapet_urn_1x2", "x": 8, "y": 0},
        *_sandstone_cornice_span(4, 4, 5),
        _wall("stone", 4, 5, 5),
        {"part": "c05_win_arcane_stained_2w", "x": 5, "y": 5},
        {"part": "c69_addon_vine_lattice_1x2", "x": 7, "y": 5},
        *_stone_band_span(4, 7, 5),
        {"part": "c41_addon_stained_transom_2x1", "x": 5, "y": 7},
        _wall("plinth", 4, 8, 5),
        {"part": "c17_sign_owl_book_1x1", "x": 4, "y": 8},
        {"part": "cavity_double_2x2", "x": 5, "y": 8},
        {"part": "c30_sign_school_slate_1x1", "x": 7, "y": 8},
        {"part": "addon_lantern_lit", "x": 8, "y": 8},
    ]
    buildings.append({
        "id": "c69_university_botanical_glasshouse",
        "name": "대학 식물학 연구 온실관",
        "enName": "University Botanical Research Glasshouse",
        "description": "황동 해시계를 얹은 서측 식물 표본 서고와 빅토리안 피니얼 열대 실험 유리온실 동익 사이로 동판 천창 본관이 1칸 전진한 13x10 대학 식물학 연구관.",
        "cat": "town",
        "interior": ["classroom", "study", "library", "apothecary"],
        "tags": _tags("대학식물원", "식물학연구실", "표본관", "연구온실", "학술원", "university-glasshouse", "botanical-research", "herbarium", "classroom"),
        "width": 13,
        "height": 10,
        "stamps": b19,
        "doorEvents": [{"x": 5, "y": 8, "w": 2, "h": 2, "cavity": "cavity_double_2x2", "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"}],
    })

    # =========================================================================
    # 20. Grand Crystal-Dome Royal Conservatory (`15x11`, `xlarge` [165], `town`) — Featured GIF!
    #     Monumental 3-Tier Stepped Royal Conservatory:
    #       - West 4w Beveled 3/4 Glasshouse (`x=0..3, y=2..8`) + Royal Koi-Lily Plaza (`y=9..10`)
    #       - Central Projecting 6w Crystal-Dome Rotunda (`x=4..9, y=0..10`, baseline `y=10`)
    #       - East 5w Beveled 3/4 Palm & Citrus Glasshouse (`x=10..14, y=3..9`, baseline `y=9`)
    # =========================================================================
    b20 = [
        # West 4w Beveled 3/4 Glasshouse Wing (`x=0..3, y=2..8`, baseline `y=8`)
        _greenhouse_roof(0, 2, 4),
        _wall("plinth", 0, 7, 4),
        {"part": "c05_greenhouse_wall_2w", "x": 0, "y": 5},
        {"part": "c05_greenhouse_wall_2w", "x": 2, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 6},
        {"part": "c58_addon_rose_balustrade_2x1", "x": 0, "y": 8},
        {"part": "c58_addon_rose_balustrade_2x1", "x": 2, "y": 8},
        # Walkable West Royal Koi-Lily Forecourt (`x=0..3, y=9..10`)
        *[
            {"part": "c15_slab_marble_1x1" if (cx + cy) % 2 == 0 else "c41_slab_sandstone_1x1", "x": cx, "y": cy}
            for cy in (9, 10)
            for cx in range(0, 4)
        ],
        {"part": "c20_roof_cypress_urn_1x2", "x": 0, "y": 9},
        {"part": "c69_addon_koi_lily_basin_2x2", "x": 1, "y": 9},
        # East 5w Beveled 3/4 Palm & Citrus Glasshouse Wing (`x=10..14, y=3..9`, baseline `y=9`)
        _greenhouse_roof(10, 3, 5),
        {"part": "c69_finial_iron_glass_crest_2x2", "x": 11, "y": 2},
        _wall("plinth", 10, 8, 5),
        _wall("ivory1f", 10, 6, 5),
        {"part": "c05_greenhouse_wall_2w", "x": 10, "y": 6},
        {"part": "c05_greenhouse_wall_2w", "x": 12, "y": 6},
        {"part": "c69_addon_vine_lattice_1x2", "x": 14, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 8},
        {"part": "c69_addon_lemon_tree_stand_2x2", "x": 11, "y": 8},
        {"part": "c05_addon_herb_planters_2x1", "x": 13, "y": 9},
        # Central Projecting 6w Grand Crystal-Dome Royal Rotunda (`x=4..9, y=0..10`, baseline `y=10`!)
        *_flat_parapet_deck(4, 1, 6, 3, copper_slabs),
        {"part": "cg_rotunda_library_dome_6w", "x": 4, "y": 0},
        {"part": "c08_addon_marble_balustrade_2x1", "x": 4, "y": 4},
        {"part": "c08_addon_marble_balustrade_2x1", "x": 8, "y": 4},
        *_marble_eave_span(4, 5, 6),
        _wall("ivory2f", 4, 6, 6),
        {"part": "c05_greenhouse_wall_2w", "x": 4, "y": 6},
        {"part": "c05_greenhouse_wall_2w", "x": 6, "y": 6},
        {"part": "c05_greenhouse_wall_2w", "x": 8, "y": 6},
        {"part": "c05_greenhouse_gable_4x2", "x": 5, "y": 6},
        {"part": "c20_banner_royal_1x2", "x": 4, "y": 6},
        {"part": "c20_banner_royal_1x2", "x": 9, "y": 6},
        *_marble_eave_span(4, 8, 6),
        _wall("plinth", 4, 9, 6),
        {"part": "c08_addon_topiary_urn_1x2", "x": 4, "y": 9},
        {"part": "ge_portico_col_1x2", "x": 5, "y": 9},
        {"part": "c69_rose_arbor_cavity_2x2", "x": 6, "y": 9},
        {"part": "ge_portico_col_1x2", "x": 8, "y": 9},
        {"part": "addon_lantern_lit", "x": 9, "y": 9},
    ]
    buildings.append({
        "id": "c69_grand_crystal_dome_conservatory",
        "name": "그랜드 크리스탈 돔 왕립 대식물원",
        "enName": "Grand Crystal-Dome Royal Conservatory",
        "description": "장엄한 6칸 크리스탈 리브 로툰다 돔과 장미 아치 열주 현관이 전방 돌출한 본관 좌우로 비단잉어 연못 서익 온실과 시트러스 동익 온실이 펼쳐진 15x11 왕립 대식물원.",
        "cat": "town",
        "interior": ["great_hall", "study", "library", "apothecary"],
        "tags": _tags("왕립식물원", "대식물원", "크리스탈돔", "유리궁전", "보타니컬가든", "royal-conservatory", "crystal-dome", "grand-glasshouse", "botanical-palace"),
        "width": 15,
        "height": 11,
        "stamps": b20,
        "doorEvents": [{"x": 6, "y": 9, "w": 2, "h": 2, "cavity": "c69_rose_arbor_cavity_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"}],
    })

    return buildings


def _verify_anti_prosecutor_invariants(buildings: list[dict[str, Any]], lib: UnifiedPartLibrary) -> None:
    """Enforce zero midair overhangs, zero clipped windows/doors, stepped massing, and full role/tier coverage."""
    from building_gen.assemble import _expand_macro
    from building_gen.combinator import LayeredTileAtlas
    from building_gen.catalog100_lib import compute_kit_tier

    assert len(buildings) == 20, f"Expected 20 buildings, got {len(buildings)}"
    seen_ids: set[str] = set()
    all_interiors: set[str] = set()
    seen_tiers: set[str] = set()
    allowed_interiors = {
        "apothecary",
        "shop",
        "house",
        "study",
        "library",
        "tavern",
        "great_hall",
        "chapel",
        "classroom",
    }

    atlas = LayeredTileAtlas()
    for b in buildings:
        bid = b["id"]
        assert bid.startswith("c69_") and bid not in seen_ids, f"Duplicate/bad id {bid}"
        seen_ids.add(bid)
        assert b["cat"] == "town", f"{bid}: expected cat='town', got {b['cat']}"
        b_ints = set(b["interior"])
        assert b_ints and b_ints.issubset(allowed_interiors), f"{bid}: invalid interior kinds {b_ints - allowed_interiors}"
        all_interiors.update(b_ints)
        seen_tiers.add(compute_kit_tier(int(b["width"]), int(b["height"]), len(b.get("doorEvents") or [])))

        # Verify all stamps fit strictly within footprint AND no window/door_cavity is clipped by later structural stamps
        tw, th = int(b["width"]), int(b["height"])
        expanded: list[dict[str, Any]] = []
        for op in b["stamps"]:
            expanded.extend(_expand_macro(op))

        protected_masks: list[tuple[str, np.ndarray]] = []
        for st in expanded:
            pid = str(st["part"])
            sx, sy = int(st["x"]), int(st["y"])
            pim = lib.part_images[pid]
            pw, ph = pim.width // 16, pim.height // 16
            assert 0 <= sx and sx + pw <= tw and 0 <= sy and sy + ph <= th, (
                f"{bid}: stamp {pid} at ({sx},{sy}) size {pw}x{ph} overflows {tw}x{th}"
            )
            parr = np.asarray(pim)[:, :, 3] == 255
            role = lib.part_roles[pid]
            if role == "structural":
                full_mask = np.zeros((th * 16, tw * 16), dtype=bool)
                full_mask[sy * 16 : (sy + ph) * 16, sx * 16 : (sx + pw) * 16] = parr
                for prot_name, pmask in protected_masks:
                    clipped = int((pmask & full_mask).sum())
                    assert clipped == 0, f"{bid}: structural part {pid} at ({sx},{sy}) clipped {clipped}px of {prot_name}!"
            if role in ("window", "door_cavity"):
                pmask = np.zeros((th * 16, tw * 16), dtype=bool)
                pmask[sy * 16 : (sy + ph) * 16, sx * 16 : (sx + pw) * 16] = parr
                protected_masks.append((f"{pid}@({sx},{sy})", pmask))

        res = lib.compile_building(b, atlas, render_images=True)
        arr = np.asarray(res["closedImage"])
        h_px, w_px, _ = arr.shape
        col_bot_ys: list[int] = []
        for x in range(w_px):
            ys = np.where(arr[:, x, 3] == 255)[0]
            assert len(ys) > 0, f"{bid}: completely empty pixel column x={x}"
            gaps = np.diff(ys)
            if len(gaps) > 0:
                for gi, gp in enumerate(gaps):
                    if gp > 1:
                        y_gap_start = int(ys[gi])
                        assert gp <= 4 and y_gap_start < h_px // 2, (
                            f"{bid}: midair overhang / vertical void at px x={x} (tile x={x // 16}), "
                            f"y={y_gap_start}..{y_gap_start + int(gp)} (gap={int(gp)}px)!"
                        )
            col_bot_ys.append(int(ys.max()))

        tile_bots = {col_bot_ys[tx * 16 + 8] // 16 for tx in range(tw)}
        has_courtyard = any(
            int(d["y"]) + int(d["h"]) - 1 < th - 1 for d in (b.get("doorEvents") or [])
        ) or any("fountain" in st.get("part", "") or "koi_lily" in st.get("part", "") for st in expanded)
        assert len(tile_bots) >= 2 or has_courtyard, f"{bid}: flat non-stepped baseline {tile_bots}"

    assert all_interiors == allowed_interiors, f"Missing canonical interior kinds: {allowed_interiors - all_interiors}"
    assert seen_tiers == {"small", "medium", "large", "xlarge"}, f"Missing size tiers: {seen_tiers}"


def main() -> None:
    new_parts = author_c69_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_20_botanical_buildings()
    _verify_anti_prosecutor_invariants(buildings, lib)
    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=19,
    )
    tiers = [f"{b['id']}={b['tier']}({b['width']}x{b['height']},{b['cat']})" for b in pack_doc["buildings"]]
    print(
        f"[{PACK_SLUG}] OK: new_parts={len(new_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}\n  "
        + "\n  ".join(tiers)
    )


if __name__ == "__main__":
    main()
