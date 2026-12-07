#!/usr/bin/env python3
"""Category 13 (`cat13_flatroof_compact_homes` — 소형·협소 평지붕 민가 & 골목 주택 10종) Builder.

Built strictly to the `building-gen-v2` 2-Layer Modular Architecture & Spatial Depth Laws (SD1~SD5):
- Maximum Residential Silhouette Diversity (`5×9`, `6×6`, `7×9`, `8×6`, `8×7`, `8×8`, `9×7`, `9×8`,
  `9×9`, `10×8` — zero `12×9` clones!): pure 1F huts, narrow 5w urban alley townhouses, reversed
  right-forward plaster cottages, mossy cobble L-cottages, weathered coastal timber bungalows,
  2-tier laundry-terrace tenements, brick corner stepped homes, center-forward twin-skylight artist
  lofts, forward-porch country cottages, and 2-door split-level duplexes!
- Authors 9 verified compact flat-roof modular parts (`c13_*`) locked to the 91-color
  `beodeul-city.json` palette (`pv=0`, `av=0`, `#000000=0px`).
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO_ROOT / "harness/building-gen"))

from building_gen.catalog100_lib import (  # noqa: E402
    UnifiedPartLibrary,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)

OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100/cat13_flatroof_compact_homes"
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-color Beodeul City Palette Tokens (`beodeul-city.json`, 0x000000=0)
# =============================================================================

# Deep Iron / Slate / Stone neutrals
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#595b58")
I4 = pal_color("#777579")
I5 = pal_color("#797a84")
S_TAUPE = pal_color("#8d8c84")
S_ROSE_SHD = pal_color("#928484")
S_MORTAR = pal_color("#929391")
S_MD = pal_color("#a8aaa7")
S_LT = pal_color("#c4c6c3")
S_LIMESTONE = pal_color("#d9d2be")
S_CREAM = pal_color("#dee0dd")
S_WHITE = pal_color("#f7fdff")

# Sunlit Plaster / Mediterranean Cream / Sandstone ramp
P_DK0 = pal_color("#867972")
P_DK1 = pal_color("#9a8c81")
P_WARM = pal_color("#aa8a7e")
P_MD0 = pal_color("#ad9d94")
P_MD1 = pal_color("#b1a094")
P_SHD = pal_color("#bcaaa0")
P_BASE = pal_color("#c8b5a8")
P_LT0 = pal_color("#e5d4c3")
P_LT1 = pal_color("#ebd5c5")
P_LT2 = pal_color("#f0d9c9")
P_SUN = pal_color("#f4ddcc")

# Terracotta / Red-Brick / Clay Pot ramp
R_SHADOW = pal_color("#582840")
R_DK = pal_color("#6b2c2b")
R_BRICK0 = pal_color("#793130")
R_BRICK1 = pal_color("#8a3837")
R_CRIMSON = pal_color("#a40100")
T_DK = pal_color("#653f23")
T_MD0 = pal_color("#9b5d2b")
T_MD1 = pal_color("#9a5d39")
T_CLAY = pal_color("#b85530")
T_OCHRE = pal_color("#ae6930")
T_HI0 = pal_color("#ba7033")
T_HI1 = pal_color("#c87937")
T_SUN = pal_color("#c69250")

# Seasoned Timber / Oak / Barrel ramp
W0 = pal_color("#22150c")
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#744c2a")
W5 = pal_color("#885a26")
G_GOLD = pal_color("#fbc10d")
G_SOFT = pal_color("#f0df97")

# Moss / Wild Grass / Herb Foliage greens
M0 = pal_color("#3f723e")
M1 = pal_color("#618c3b")
M2 = pal_color("#6e9943")
M3 = pal_color("#729c44")
M4 = pal_color("#84ab52")
M_HI = pal_color("#8bb14e")

# Water / Linen / Lavender accents
B_DEEP = pal_color("#201e45")
B_INDIGO = pal_color("#2e2b66")
B_WATER = pal_color("#524cb1")
B_PERI = pal_color("#5650b5")
B_MIST = pal_color("#cbc6e5")


class GridCanvas:
    """Deterministic 16px-grid RGBA pixel canvas with opacity/overlay assertions."""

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

    def to_opaque_image(self) -> Image.Image:
        assert bool((self.arr[:, :, 3] == 255).all()), "Slab part must be 100% opaque"
        return Image.fromarray(self.arr, mode="RGBA")

    def to_overlay_image(self) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"Overlay sub-cell ({tx},{ty}) is 100% opaque; must keep transparent pixels"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 9 NEW COMPACT FLAT-ROOF PARTS (`c13_*`)
# =============================================================================


def _make_slab_plaster(variant: str) -> Image.Image:
    """`1x1` (`16x16`) Warm sunlit Mediterranean limewashed sandstone/cream flat roof slab."""
    cv = GridCanvas(1, 1)
    if variant == "a":
        # Two calm 8px limewashed sandstone courses with soft warm bevels
        cv.rect(0, 0, 15, 7, P_LT1)
        cv.rect(0, 8, 15, 15, P_LT0)
        # Warm sun-baked trowel sheen patches
        cv.rect(1, 1, 8, 5, P_SUN)
        cv.rect(11, 1, 15, 6, P_LT2)
        cv.rect(2, 9, 13, 13, P_LT2)
        cv.hline(2, 12, 9, P_SUN)
        # Subtle sandstone expansion joints & mortar highlights
        cv.hline(0, 15, 0, P_SUN)
        cv.hline(0, 15, 7, P_SHD)
        cv.hline(0, 15, 8, P_SUN)
        cv.hline(0, 15, 15, P_SHD)
        cv.vline(9, 0, 7, P_SHD)
        cv.vline(10, 1, 6, P_SUN)
        cv.vline(1, 8, 15, P_SHD)
        cv.vline(2, 9, 14, P_SUN)
        # Subtle warm limewash grain dots (calm, zero harsh noise)
        cv.px(4, 4, P_BASE)
        cv.px(13, 5, P_BASE)
        cv.px(7, 13, P_BASE)
        cv.px(9, 7, P_MD0)
        cv.px(1, 15, P_MD0)
    else:
        cv.rect(0, 0, 15, 7, P_LT2)
        cv.rect(0, 8, 15, 15, P_LT1)
        cv.rect(0, 1, 11, 6, P_LT1)
        cv.rect(1, 1, 9, 4, P_SUN)
        cv.rect(13, 1, 15, 6, P_LT0)
        cv.rect(0, 9, 4, 14, P_LT2)
        cv.rect(6, 9, 15, 14, P_SUN)
        cv.hline(6, 15, 13, P_LT0)
        # Staggered sandstone terrace seams
        cv.hline(0, 15, 0, P_SUN)
        cv.hline(0, 15, 7, P_SHD)
        cv.hline(0, 15, 8, P_SUN)
        cv.hline(0, 15, 15, P_SHD)
        cv.vline(12, 0, 7, P_SHD)
        cv.vline(13, 1, 6, P_SUN)
        cv.vline(5, 8, 15, P_SHD)
        cv.vline(6, 9, 14, P_SUN)
        cv.px(3, 5, P_BASE)
        cv.px(10, 12, P_BASE)
        cv.px(12, 7, P_MD0)
        cv.px(5, 15, P_MD0)
    return cv.to_opaque_image()


def _make_slab_moss(variant: str) -> Image.Image:
    """`1x1` (`16x16`) Weathered mossy stone flat roof slab with small wild grass tufts."""
    cv = GridCanvas(1, 1)
    if variant == "a":
        # Weathered taupe-grey stone slabs
        cv.rect(0, 0, 15, 7, S_MD)
        cv.rect(0, 8, 15, 15, S_TAUPE)
        cv.rect(1, 1, 6, 6, S_LIMESTONE)
        cv.rect(9, 1, 14, 6, S_MD)
        cv.rect(2, 9, 13, 14, S_MD)
        cv.hline(2, 12, 9, S_LT)
        # Deep weathered mortar joints
        cv.hline(0, 15, 0, S_LT)
        cv.hline(0, 15, 7, I3)
        cv.hline(0, 15, 8, S_LT)
        cv.hline(0, 15, 15, I3)
        cv.vline(7, 0, 7, I3)
        cv.vline(8, 1, 6, S_LT)
        cv.vline(1, 8, 15, I3)
        cv.vline(2, 9, 14, S_LT)
        # Organic moss pocket & tiny wild grass tuft along upper-mid mortar seam (x=5..10, y=5..8)
        for mx, my, mc in (
            (5, 7, M0), (6, 6, M2), (6, 7, M1), (7, 5, M_HI), (7, 6, M3), (7, 7, M0),
            (8, 6, M4), (8, 7, M1), (9, 7, M2), (6, 8, M1), (7, 8, M2),
            # Second small corner moss cushion (x=12..14, y=13..15)
            (12, 14, M1), (13, 13, M_HI), (13, 14, M3), (14, 14, M0), (12, 15, M0), (13, 15, M1),
        ):
            cv.px(mx, my, mc)
    else:
        cv.rect(0, 0, 15, 7, S_TAUPE)
        cv.rect(0, 8, 15, 15, S_MD)
        cv.rect(1, 1, 10, 6, S_MD)
        cv.hline(1, 9, 1, S_LT)
        cv.rect(12, 1, 15, 6, S_TAUPE)
        cv.rect(0, 9, 4, 14, S_TAUPE)
        cv.rect(6, 9, 14, 14, S_LIMESTONE)
        # Weathered mortar lines
        cv.hline(0, 15, 0, S_LT)
        cv.hline(0, 15, 7, I3)
        cv.hline(0, 15, 8, S_LT)
        cv.hline(0, 15, 15, I3)
        cv.vline(11, 0, 7, I3)
        cv.vline(12, 1, 6, S_LT)
        cv.vline(5, 8, 15, I3)
        cv.vline(6, 9, 14, S_LT)
        # Wild grass blades & moss along lower-left joint (x=3..7, y=11..15) + top-right moss speck
        for mx, my, mc in (
            (3, 14, M0), (4, 13, M2), (4, 14, M1), (5, 11, M_HI), (5, 12, M4),
            (5, 13, M3), (5, 14, M0), (6, 13, M_HI), (6, 14, M2), (4, 15, M0), (5, 15, M1),
            (10, 6, M1), (11, 5, M3), (11, 6, M0), (12, 6, M2),
        ):
            cv.px(mx, my, mc)
    return cv.to_opaque_image()


def _make_parapet_terracotta_n() -> Image.Image:
    """`1x1` (`16x16`) Warm red-brick/terracotta capped north parapet rail (`y=0..5` transparent)."""
    cv = GridCanvas(1, 1)
    # Matches exact row geometry of `rd_parapet_north_m_1x1` (`y=6..15` opaque)
    # y=6..9: Sunlit rose-terracotta pan-tile coping harmonizing with stone corner quoins
    cv.hline(0, 15, 6, R_DK)
    cv.hline(0, 15, 7, P_LT2)
    cv.hline(0, 15, 8, T_HI0)
    cv.hline(0, 15, 9, R_BRICK1)
    for jx in (3, 7, 11, 15):
        cv.px(jx, 6, R_SHADOW)
        cv.px(jx, 7, T_HI1)
        cv.px(jx, 8, R_BRICK0)
        if jx > 0:
            cv.px(jx - 1, 7, P_SUN)

    # y=10..15: Warm limewashed plaster inner parapet wall + soft shadow cast onto slab
    cv.hline(0, 15, 10, P_LT1)
    cv.hline(0, 15, 11, P_BASE)
    cv.hline(0, 15, 12, S_ROSE_SHD)
    cv.hline(0, 15, 13, P_DK0)
    cv.hline(0, 15, 14, P_MD0)
    cv.hline(0, 15, 15, P_WARM)
    for sx in (1, 5, 9, 13):
        cv.px(sx, 15, P_LT1)
    cv.vline(15, 10, 15, P_DK0)
    return cv.to_overlay_image()


def _make_parapet_terracotta_s() -> Image.Image:
    """`1x1` (`16x16`) Warm red-brick/terracotta capped south parapet rail (`y=0..7` transparent)."""
    cv = GridCanvas(1, 1)
    # Matches exact row geometry of `rd_parapet_south_m_1x1` (`y=8..15` opaque)
    # y=8..11: Terracotta coping cap seen from 3/4 south front
    cv.hline(0, 15, 8, R_DK)
    cv.hline(0, 15, 9, P_LT2)
    cv.hline(0, 15, 10, T_HI0)
    cv.hline(0, 15, 11, R_BRICK1)
    for jx in (3, 7, 11, 15):
        cv.px(jx, 8, R_SHADOW)
        cv.px(jx, 9, T_HI1)
        cv.px(jx, 10, R_BRICK0)
        if jx > 0:
            cv.px(jx - 1, 9, P_SUN)

    # y=12..14: Molded warm sandstone/plaster exterior parapet frieze
    cv.hline(0, 15, 12, P_LT2)
    cv.hline(0, 15, 13, P_BASE)
    cv.hline(0, 15, 14, S_ROSE_SHD)
    cv.vline(7, 12, 14, P_MD0)
    cv.vline(15, 12, 14, P_DK0)

    # y=15: Crisp dark burgundy-terracotta drip shadow (matching `rd_parapet_south_m_1x1` #582840/#452a17)
    for x in range(16):
        cv.px(x, 15, W2 if x in (1, 8, 15) else R_SHADOW)
    return cv.to_overlay_image()


def _make_roof_laundry_2x1() -> Image.Image:
    """`2x1` (`32x16`) Charming rooftop wooden laundry drying line overlay (transparent edges)."""
    cv = GridCanvas(2, 1)

    # 1. Left & Right timber T-posts on stone ballast shoes (`x=2..4` and `x=27..29`, `y=2..13`)
    for px0 in (3, 27):
        # Stone ballast block (`y=12..13`) + rooftop shadow (`y=14`)
        cv.rect(px0 - 1, 12, px0 + 1, 13, S_MD)
        cv.px(px0 - 1, 12, S_CREAM)
        cv.hline(px0 - 1, px0 + 2, 14, I0)
        # Vertical seasoned oak post (`y=2..11`) + crossbar (`y=2..3`)
        cv.vline(px0, 2, 11, T_SUN)
        cv.vline(px0 + 1, 2, 11, W2)
        cv.hline(px0 - 1, px0 + 2, 2, G_SOFT)
        cv.hline(px0 - 1, px0 + 2, 3, W3)

    # 2. Gently sagging sunlit hemp clothesline (`x=5..26, y=3..4`)
    for x in range(5, 27):
        ry = 3 if (x < 9 or x > 22) else 4
        cv.px(x, ry, P_LT2)
        cv.px(x, ry + 1, W2)

    # 3. Three crisp sunlit garments fluttering in the breeze (clean silhouettes, transparent roof visible!)
    # Garment A (`x=6..11, y=4..12`): Crisp white/ivory linen shirt with sleeves
    cv.rect(7, 5, 10, 11, S_CREAM)
    cv.vline(6, 5, 8, S_WHITE)   # left sunlit sleeve
    cv.vline(11, 5, 8, P_SHD)    # right shaded sleeve
    cv.hline(7, 10, 5, S_WHITE)
    cv.vline(7, 6, 11, S_WHITE)
    cv.vline(10, 6, 11, P_BASE)
    cv.hline(7, 10, 11, P_MD0)
    cv.px(8, 5, W2)              # collar notch
    cv.px(7, 3, T_SUN)           # clothespin L
    cv.px(10, 3, T_SUN)          # clothespin R
    cv.hline(7, 10, 14, I1)      # soft cast shadow on roof slab

    # Garment B (`x=13..18, y=5..12`): Warm terracotta-coral woven bath towel with golden stripe
    cv.rect(13, 5, 18, 12, T_HI1)
    cv.vline(13, 5, 12, T_SUN)
    cv.vline(18, 5, 12, R_BRICK1)
    cv.hline(13, 18, 10, G_SOFT)
    cv.hline(13, 18, 11, R_BRICK0)
    cv.hline(13, 18, 12, R_DK)
    cv.px(14, 4, T_SUN)
    cv.px(17, 4, T_SUN)
    cv.hline(14, 18, 14, I1)

    # Garment C (`x=20..25, y=4..11`): Periwinkle-indigo apron/linen cloth
    cv.rect(20, 5, 25, 11, B_MIST)
    cv.rect(21, 6, 24, 9, B_PERI)
    cv.vline(20, 5, 10, S_WHITE)
    cv.vline(25, 5, 11, B_INDIGO)
    cv.hline(20, 25, 10, B_WATER)
    cv.hline(20, 25, 11, B_INDIGO)
    cv.px(21, 3, T_SUN)
    cv.px(24, 3, T_SUN)
    cv.hline(21, 25, 14, I1)

    return cv.to_overlay_image()


def _make_roof_potted_herbs_2x1() -> Image.Image:
    """`2x1` (`32x16`) Subtle terracotta rooftop flowerpots & herb planter along parapet."""
    cv = GridCanvas(2, 1)

    # 1. Left round terracotta pot with golden marigold herbs (`x=3..9, y=5..14`)
    cv.hline(4, 10, 14, I0)
    # Flared terracotta rim (`y=9..10`) + tapered pot body (`y=11..13`)
    cv.hline(3, 9, 9, T_SUN)
    cv.hline(3, 9, 10, T_MD0)
    cv.px(9, 9, R_BRICK1)
    cv.rect(4, 11, 8, 13, T_HI0)
    cv.vline(4, 11, 13, T_SUN)
    cv.vline(8, 11, 13, R_DK)
    cv.hline(4, 8, 13, R_DK)
    # Lush herb foliage & marigold buds (`y=5..8`)
    for hx, hy, hc in (
        (4, 8, M0), (5, 7, M3), (5, 8, M1), (6, 5, M_HI), (6, 6, G_GOLD),
        (6, 7, M2), (6, 8, W1), (7, 6, M4), (7, 7, M1), (7, 8, M0),
        (8, 7, G_SOFT), (8, 8, M0), (4, 6, G_GOLD),
    ):
        cv.px(hx, hy, hc)

    # 2. Center rectangular terracotta herb trough (`x=11..20, y=5..14`)
    cv.hline(12, 21, 14, I0)
    cv.hline(11, 20, 9, T_SUN)
    cv.hline(11, 20, 10, T_CLAY)
    cv.px(20, 9, R_BRICK1)
    cv.rect(12, 11, 19, 13, T_HI1)
    cv.vline(12, 11, 13, T_SUN)
    cv.vline(19, 11, 13, R_DK)
    cv.hline(12, 19, 13, R_BRICK0)
    # Rosemary & lavender sprigs (`y=4..8`)
    for x in range(12, 20):
        cv.px(x, 8, W1 if x % 3 == 0 else M0)
        cv.px(x, 7, M3 if x % 2 == 0 else M1)
        if x in (13, 15, 17, 18):
            cv.px(x, 6, M_HI if x in (13, 17) else M2)
    cv.px(13, 5, B_MIST)
    cv.px(14, 6, B_PERI)
    cv.px(17, 5, B_MIST)
    cv.px(18, 6, R_CRIMSON)

    # 3. Right terracotta pot with trailing culinary sage (`x=22..28, y=6..14`)
    cv.hline(23, 29, 14, I0)
    cv.hline(22, 28, 9, T_SUN)
    cv.hline(22, 28, 10, T_MD0)
    cv.px(28, 9, R_DK)
    cv.rect(23, 11, 27, 13, T_HI0)
    cv.vline(23, 11, 13, T_SUN)
    cv.vline(27, 11, 13, R_DK)
    cv.hline(23, 27, 13, R_DK)
    for hx, hy, hc in (
        (23, 8, M1), (24, 6, M_HI), (24, 7, M3), (24, 8, M0),
        (25, 5, M_HI), (25, 6, M4), (25, 7, R_CRIMSON), (25, 8, W1),
        (26, 6, M2), (26, 7, M1), (26, 8, M0), (27, 8, M1), (28, 9, M2),
    ):
        cv.px(hx, hy, hc)

    return cv.to_overlay_image()


def _make_roof_water_tank_1x2() -> Image.Image:
    """`1x2` (`16x32`) Rustic coopered wooden rainwater cistern barrel on timber stand."""
    cv = GridCanvas(1, 2)

    # 1. Top 3/4 open-rimmed coopered oak cistern (`x=3..12, y=2..19`)
    # Elliptical wooden chime rim + glistening dark-indigo rainwater (`y=2..6`)
    cv.hline(5, 10, 2, G_SOFT)
    cv.hline(4, 11, 3, T_SUN)
    cv.rect(4, 4, 11, 5, B_DEEP)
    # Shimmering sky reflection across rainwater surface
    cv.hline(5, 9, 4, B_WATER)
    cv.px(5, 4, S_WHITE)
    cv.px(6, 4, B_MIST)
    cv.px(7, 5, B_PERI)
    cv.px(4, 4, W3)
    cv.px(11, 4, W1)
    cv.px(4, 5, T_SUN)
    cv.px(11, 5, W1)
    cv.hline(3, 12, 6, G_SOFT)
    cv.px(12, 6, W2)

    # Vertical coopered oak staves (`x=3..12, y=7..19`) with cylindrical 3/4 shading
    stave_cols = [W3, T_SUN, G_SOFT, T_OCHRE, W5, T_MD0, W4, T_DK, W2, W0]
    for idx, sx in enumerate(range(3, 13)):
        cv.vline(sx, 7, 19, stave_cols[idx])
    # Vertical stave seams
    for sx in (5, 8, 10):
        for sy in range(7, 20):
            if sy not in (8, 9, 14, 15):
                cv.px(sx, sy, W2 if sx < 9 else W1)

    # Twin forged iron barrel hoops (`y=8..9` and `y=14..15`) with silver rivets
    for hy in (8, 14):
        cv.hline(3, 12, hy, I4)
        cv.hline(3, 12, hy + 1, I1)
        cv.px(4, hy, S_LT)
        cv.px(5, hy, S_WHITE)
        cv.px(9, hy, I2)
        cv.px(12, hy, I0)

    # Bottom barrel chime & brass draw-off spigot tap (`y=17..20`)
    cv.hline(4, 11, 20, W1)
    cv.px(7, 17, G_GOLD)
    cv.px(7, 18, T_HI0)
    cv.px(8, 18, W0)

    # 2. Sturdy cross-braced timber trestle stand (`x=2..13, y=21..29`)
    # Heavy horizontal cradle beam (`y=21..22`)
    cv.hline(2, 13, 21, T_SUN)
    cv.hline(2, 13, 22, W2)
    cv.px(13, 21, W3)
    # Left & Right trestle legs (`x=3..4` and `x=11..12`, `y=23..27`)
    for lx in (3, 11):
        cv.vline(lx, 23, 27, T_OCHRE if lx == 3 else W4)
        cv.vline(lx + 1, 23, 27, W1)
    # Diagonal X cross-brace (`x=5..10, y=23..27`)
    for d in range(5):
        cv.px(5 + d, 23 + d, T_SUN)
        cv.px(5 + d, 27 - d, W3)
    # Stone footpads & crisp 3/4 rooftop cast shadow (`y=28..29`)
    cv.rect(2, 28, 5, 28, S_MD)
    cv.rect(10, 28, 13, 28, S_MD)
    cv.px(2, 28, S_CREAM)
    cv.px(10, 28, S_CREAM)
    cv.hline(3, 14, 29, I0)

    return cv.to_overlay_image()


def author_c13_parts() -> list[Path]:
    """Generate and strictly verify all 9 `c13_*` compact flat-roof modular parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    authored: list[tuple[str, Image.Image, bool]] = [
        ("c13_slab_plaster_a.png", _make_slab_plaster("a"), True),
        ("c13_slab_plaster_b.png", _make_slab_plaster("b"), True),
        ("c13_slab_moss_a.png", _make_slab_moss("a"), True),
        ("c13_slab_moss_b.png", _make_slab_moss("b"), True),
        ("c13_parapet_terracotta_n.png", _make_parapet_terracotta_n(), False),
        ("c13_parapet_terracotta_s.png", _make_parapet_terracotta_s(), False),
        ("c13_roof_laundry_2x1.png", _make_roof_laundry_2x1(), False),
        ("c13_roof_potted_herbs_2x1.png", _make_roof_potted_herbs_2x1(), False),
        ("c13_roof_water_tank_1x2.png", _make_roof_water_tank_1x2(), False),
    ]
    saved: list[Path] = []
    for fname, im, chk_dark in authored:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=chk_dark))
    return saved


# =============================================================================
# PART B — ASSEMBLE 10 DIVERSE SMALL/MEDIUM FLAT-ROOF RESIDENTIAL HOMES
# =============================================================================

COMMON_HOME_TAGS = [
    "버들항",
    "평지붕",
    "단차",
    "민가",
    "주택",
    "살림집",
    "파라펫",
    "flatroof",
    "flat-roof",
    "house",
    "home",
    "residential",
    "stepped-roof",
]


def _single_oak_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 1,
        "h": 2,
        "cavity": "cavity_single_1x2",
        "doorClosed": "door_oak_single_f0",
        "doorStrip": "door_oak_single_strip",
    }


def _arch_iron_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 2,
        "h": 2,
        "cavity": "cavity_arch_2x2",
        "doorClosed": "door_arch_iron_f0",
        "doorStrip": "door_arch_iron_strip",
    }


def _double_oak_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 2,
        "h": 2,
        "cavity": "cavity_double_2x2",
        "doorClosed": "door_tavern_double_f0",
        "doorStrip": "door_tavern_double_strip",
    }


def _flat_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slab_pair: tuple[str, str],
    *,
    terracotta_parapet: bool = False,
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a crisp `w × (deck_rows+1)` flat-roof parapet volume (`y_north .. y_north+deck_rows`)."""
    assert w >= 3 and deck_rows >= 1
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    n_mid = "c13_parapet_terracotta_n" if terracotta_parapet else "rd_parapet_north_m_1x1"
    s_mid = "c13_parapet_terracotta_s" if terracotta_parapet else "rd_parapet_south_m_1x1"

    stamps: list[dict[str, Any]] = [
        # North parapet row (top 6px transparent sky)
        {"part": "rd_parapet_north_nw_1x1" if west_parapet else n_mid, "x": x0, "y": y_north},
        *[{"part": n_mid, "x": cx, "y": y_north} for cx in range(x0 + 1, x1)],
        {"part": "rd_parapet_north_ne_1x1" if east_parapet else n_mid, "x": x1, "y": y_north},
        # Intact 100%-opaque lower roof slabs across `y_north+1 .. y_south`
        *[
            {"part": slab_pair[(cx + cy) % 2], "x": cx, "y": cy}
            for cy in range(y_north + 1, y_south + 1)
            for cx in range(x0, x1 + 1)
        ],
    ]
    # West & East stone side parapets
    for cy in range(y_north + 1, y_south):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})
    # South parapet row (`y=0..7` transparent over slab, `y=8..15` south coping + cornice)
    stamps.append({"part": "rd_parapet_south_sw_1x1" if west_parapet else s_mid, "x": x0, "y": y_south})
    for cx in range(x0 + 1, x1):
        stamps.append({"part": s_mid, "x": cx, "y": y_south})
    stamps.append({"part": "rd_parapet_south_se_1x1" if east_parapet else s_mid, "x": x1, "y": y_south})
    return stamps


def _slate_eave_span(x0: int, y: int, w: int, *, right_cap: bool = True) -> list[dict[str, Any]]:
    end_mid = x0 + w - 1 if right_cap else x0 + w
    out = [
        {"part": "c11_slate_eave_mA" if (cx - x0) % 2 == 0 else "c11_slate_eave_mB", "x": cx, "y": y}
        for cx in range(x0, end_mid)
    ]
    if right_cap:
        out.append({"part": "c11_slate_eave_r", "x": x0 + w - 1, "y": y})
    return out


def _terra_eave_span(x0: int, y: int, w: int, *, right_cap: bool = True) -> list[dict[str, Any]]:
    end_mid = x0 + w - 1 if right_cap else x0 + w
    out = [
        {"part": "rd_skirt_eave_mA" if (cx - x0) % 2 == 0 else "rd_skirt_eave_mB", "x": cx, "y": y}
        for cx in range(x0, end_mid)
    ]
    if right_cap:
        out.append({"part": "rd_skirt_eave_r", "x": x0 + w - 1, "y": y})
    return out


def build_10_compact_flatroof_homes() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    stone_slabs = ("c11_slab_stone_a", "c11_slab_stone_b")
    slate_slabs = ("c11_slab_slate_a", "c11_slab_slate_b")
    plaster_slabs = ("c13_slab_plaster_a", "c13_slab_plaster_b")
    moss_slabs = ("c13_slab_moss_a", "c13_slab_moss_b")
    timber_slabs = ("c12_roof_timber_flat_a", "c12_roof_timber_flat_b")
    copper_slabs = ("c12_roof_copper_flat_a", "c12_roof_copper_flat_b")

    # =========================================================================
    # 01. `c13_flat_stone_hut_1f` — 소형 평지붕 석조 오두막 (6x6, small, pure 1F)
    # Compact pure 1-story dressed-stone village cottage with clean stone-slab
    # flat roof, stone chimney, roof hatch, lace-curtain window & wildflower bed!
    # =========================================================================
    buildings.append({
        "id": "c13_flat_stone_hut_1f",
        "name": "소형 평지붕 석조 오두막",
        "enName": "Compact Flat-Roof Stone Hut",
        "description": "정갈한 다듬돌 평지붕 슬래브와 돌 굴뚝, 야생화 화단을 갖춘 아담한 1층 석조 오두막. 좁은 마을 골목이나 성벽 아래 서민 주거지에 자연스럽게 어울린다.",
        "cat": "town",
        "interior": ["house", "living"],
        "tags": [
            *COMMON_HOME_TAGS,
            "소형민가", "오두막", "석조오두막", "1층집", "돌집", "화단",
            "hut", "cottage", "small-house", "stone-hut", "1f",
        ],
        "width": 6,
        "height": 6,
        "stamps": [
            *_flat_parapet_deck(0, 0, 6, 2, stone_slabs),
            {"part": "c11_roof_chimney_flat_1x2", "x": 4, "y": 0},
            {"part": "c11_roof_hatch_1x1", "x": 1, "y": 1},
            *_slate_eave_span(0, 3, 6, right_cap=True),
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 6,
                "left": "ge_wall_plinth_l",
                "mids": ["ge_wall_plinth_m"],
                "right": "ge_wall_plinth_r",
            },
            {"part": "addon_lantern_lit", "x": 0, "y": 4},
            {"part": "cavity_single_1x2", "x": 1, "y": 4},
            {"part": "c01_win_curtain_cottage_2w", "x": 3, "y": 4},
            {"part": "c01_addon_flowerbed_2x1", "x": 3, "y": 5},
        ],
        "doorEvents": [_single_oak_door(1, 4)],
    })

    # =========================================================================
    # 02. `c13_narrow_slate_alley_home` — 협소 2층 청석 평지붕 주택 (5x9, medium)
    # Slender 5-tile-wide 2-story urban brick & dark-slate alley townhouse
    # crowned with a standing-seam slate flat roof & wrought-iron glass skylight!
    # =========================================================================
    buildings.append({
        "id": "c13_narrow_slate_alley_home",
        "name": "협소 2층 청석 평지붕 주택",
        "enName": "Narrow 2F Slate Flat-Roof Alley Townhouse",
        "description": "비좁은 도심 골목 필지에 수직으로 솟은 5타일 폭 2층 적벽돌·청석 연립주택. 거멀접기 청석 평지붕 위에 철제 유리 천창과 굴뚝을 얹었다.",
        "cat": "town",
        "interior": ["house", "living"],
        "tags": [
            *COMMON_HOME_TAGS,
            "협소주택", "골목집", "좁은집", "2층집", "청석지붕", "천창",
            "narrow-house", "alley-home", "townhouse", "slate-roof", "skylight",
        ],
        "width": 5,
        "height": 9,
        "stamps": [
            *_flat_parapet_deck(0, 0, 5, 2, slate_slabs),
            {"part": "c11_roof_skylight_2x1", "x": 1, "y": 1},
            {"part": "c01_chimney_brick_cottage_1x2", "x": 3, "y": 0},
            *_slate_eave_span(0, 3, 5, right_cap=True),
            # 2F Urban Brick Living Floor (`x=0..4, y=4..5`)
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 5,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "bg_win_merchant_1w", "x": 1, "y": 4},
            {"part": "bg_win_arch_lit_2w", "x": 2, "y": 4},
            # Molded Stone Belt Course (`y=6`)
            {
                "macro": "band_span",
                "x": 0, "y": 6, "w": 5,
                "left": "bg_band_l",
                "mids": ["bg_band_m"],
                "right": "bg_band_r",
            },
            # 1F Dressed Dark-Slate Ground Base (`x=0..4, y=7..8`)
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 5,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "c01_sign_home_wreath_1x1", "x": 0, "y": 7},
            {"part": "cavity_single_1x2", "x": 1, "y": 7},
            {"part": "bg_win_arch_lit_2w", "x": 2, "y": 7},
        ],
        "doorEvents": [_single_oak_door(1, 7)],
    })

    # =========================================================================
    # 03. `c13_right_step_plaster_cottage` — 우측 전진 백회 평지붕 민가 (9x7, medium)
    # Featured GIF index = 2! REVERSED STEPPING:
    # - LEFT 4w wing (`x=0..3`, baseline `y=5`, recessed 1 tile north!) with warm
    #   terracotta gable & flowerbox window.
    # - RIGHT 5w wing (`x=4..8`, baseline `y=6`, forward +1 tile south!) with sunlit
    #   cream-plaster flat roof (`c13_slab_plaster_*`) & terracotta parapet!
    # =========================================================================
    buildings.append({
        "id": "c13_right_step_plaster_cottage",
        "name": "우측 전진 백회 평지붕 민가",
        "enName": "Right-Stepped Sunlit Plaster Flat-Roof Cottage",
        "description": "햇살 머금은 크림색 회반죽 평지붕과 테라코타 난간을 얹은 우측 본채가 한 칸 앞으로 전진하고, 좌측 뒤로 주황 기와 박공 방이 맞물린 남향 민가.",
        "cat": "town",
        "interior": ["house", "living"],
        "tags": [
            *COMMON_HOME_TAGS,
            "백회민가", "회반죽집", "우측전진", "테라코타난간", "남향집",
            "plaster-cottage", "terracotta-parapet", "right-stepped", "sunlit-home",
        ],
        "width": 9,
        "height": 7,
        "stamps": [
            # Dark backing at `x=4, y=4..5` behind forward right wing's 2px left inset
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 4},
            # Recessed Left 4w Terracotta-Gable Wing (`x=0..3, y=0..5`, baseline `y=5`)
            {"part": "rd_gable_cap_4x2", "x": 0, "y": 0},
            {"part": "tc_gable_front_4w", "x": 0, "y": 2},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 4,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_mA",
            },
            {"part": "ci_win_green_flowerbox_2w", "x": 1, "y": 4},
            # Crisp vertical AO shadow seam along `x=3` cast by forward right wing
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 3},

            # Forward Right 5w Cream-Plaster Flat-Roof Wing (`x=4..8, y=1..6`, baseline `y=6`)
            *_flat_parapet_deck(4, 1, 5, 2, plaster_slabs, terracotta_parapet=True),
            {"part": "c13_roof_potted_herbs_2x1", "x": 5, "y": 2},
            *_terra_eave_span(4, 4, 5, right_cap=True),
            {
                "macro": "wall_span",
                "x": 4, "y": 5, "w": 5,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "addon_lantern_lit", "x": 4, "y": 5},
            {"part": "cavity_arch_2x2", "x": 5, "y": 5},
            {"part": "ci_win_green_1w", "x": 7, "y": 5},
        ],
        "doorEvents": [_arch_iron_door(5, 5)],
    })

    # =========================================================================
    # 04. `c13_moss_parapet_stone_home` — 이끼 난간 평지붕 돌집 (8x7, medium)
    # Stepped L-cottage in mossy fieldstone: Forward Left 5w wing (`x=0..4`,
    # baseline `y=6`) + Recessed Right 3w scullery (`x=5..7`, baseline `y=5`),
    # both capped with `c13_slab_moss_*` mossy stone flat roofs + climbing ivy!
    # =========================================================================
    buildings.append({
        "id": "c13_moss_parapet_stone_home",
        "name": "이끼 난간 평지붕 돌집",
        "enName": "Mossy Parapet Flat-Roof Stone Cottage",
        "description": "세월의 흔적이 내려앉은 이끼 낀 판석 평지붕과 담쟁이덩굴, 돌 굴뚝이 어우러진 단차형 자연석 돌집. 오래된 성곽 마을이나 숲가 골목에 깊은 정취를 더한다.",
        "cat": "town",
        "interior": ["house", "living"],
        "tags": [
            *COMMON_HOME_TAGS,
            "이끼돌집", "돌집", "담쟁이집", "자연석민가", "오래된집",
            "mossy-stone", "cobble-cottage", "ivy-house", "weathered-home",
        ],
        "width": 8,
        "height": 7,
        "stamps": [
            # Dark shadow backing at `x=4, y=4..5` behind forward wing's 2px right inset
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 4},
            # Recessed Right 3w Mossy Flat-Roof Scullery (`x=5..7, y=0..5`, baseline `y=5`)
            *_flat_parapet_deck(5, 0, 3, 2, moss_slabs, west_parapet=False, east_parapet=True),
            {
                "macro": "band_span",
                "x": 5, "y": 3, "w": 3,
                "left": "mc_band_m",
                "mids": ["mc_band_m"],
                "right": "mc_band_r",
            },
            {
                "macro": "wall_span",
                "x": 5, "y": 4, "w": 3,
                "left": "mc_wall_field1f_mA",
                "mids": ["mc_wall_field1f_mB"],
                "right": "mc_wall_field1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 2},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
            {"part": "mc_win_arch_chapel_1w", "x": 6, "y": 4},

            # Forward Left 5w Mossy Flat-Roof Stone Cottage (`x=0..4, y=1..6`, baseline `y=6`)
            *_flat_parapet_deck(0, 1, 5, 2, moss_slabs),
            {"part": "mc_chimney_1x2", "x": 1, "y": 0},
            {
                "macro": "band_span",
                "x": 0, "y": 4, "w": 5,
                "left": "mc_band_l",
                "mids": ["mc_band_m"],
                "right": "mc_band_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 5,
                "left": "mc_wall_field1f_l",
                "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
                "right": "mc_wall_field1f_r",
            },
            {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 5},
            {"part": "mc_win_ivy_lit_2w", "x": 1, "y": 5},
            {"part": "cavity_single_1x2", "x": 3, "y": 5},
            {"part": "tc2_vine_climb_1x2", "x": 4, "y": 5},
        ],
        "doorEvents": [_single_oak_door(3, 5)],
    })

    # =========================================================================
    # 05. `c13_timber_deck_bungalow` — 목조 평지붕 해안 방갈로 (8x6, medium)
    # Low-slung stepped coastal weathered-timber 1F bungalow:
    # - Recessed Left 3w cobble & plank bunk bay (`x=0..2, y=0..4`, baseline `y=4`)
    # - Forward Right 5w planked flat-deck bungalow (`x=3..7, y=1..5`, baseline `y=5`)
    #   stepping +1 tile south at BOTH roofline & wall, with `c13_roof_water_tank_1x2`!
    # =========================================================================
    buildings.append({
        "id": "c13_timber_deck_bungalow",
        "name": "목조 평지붕 해안 방갈로",
        "enName": "Timber-Deck Flat-Roof Coastal Bungalow",
        "description": "역청 칠한 참나무 널빤지 평지붕 위에 나무 빗물 저장통을 올린 단층 해안 방갈로. 좌측 뒤로 한 단 물러난 돌기단 침실 칸과 그물 덧창이 바닷가 살림집 분위기를 살린다.",
        "cat": "town",
        "interior": ["house", "living"],
        "tags": [
            *COMMON_HOME_TAGS,
            "목조민가", "방갈로", "해안주택", "빗물통", "판자집", "어촌민가",
            "timber-bungalow", "coastal-home", "wood-deck", "water-tank",
        ],
        "width": 8,
        "height": 6,
        "stamps": [
            # Dark backing at `x=3, y=3..4` behind forward right wing's 2px left inset
            {"part": "bg_wall_slate1f_mA", "x": 3, "y": 3},
            # Recessed Left 3w Timber-Deck Bunk Nook (`x=0..2, y=0..4`, baseline `y=4`)
            *_flat_parapet_deck(0, 0, 3, 2, timber_slabs, west_parapet=True, east_parapet=True),
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 3,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA"],
                "right": "wt_wall_cobble1f_mB",
            },
            {"part": "wt_win_porthole_1w", "x": 1, "y": 3},
            {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 2},

            # Forward Right 5w Planked Flat-Roof Bungalow (`x=3..7, y=1..5`, baseline `y=5`)
            *_flat_parapet_deck(3, 1, 5, 2, timber_slabs),
            {"part": "c13_roof_water_tank_1x2", "x": 6, "y": 1},
            {
                "macro": "wall_span",
                "x": 3, "y": 4, "w": 5,
                "left": "wt_wall_clap2f_l",
                "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
                "right": "wt_wall_clap2f_r",
            },
            {"part": "addon_lantern_lit", "x": 3, "y": 4},
            {"part": "cavity_single_1x2", "x": 4, "y": 4},
            {"part": "wt_win_net_shutter_2w", "x": 5, "y": 4},
        ],
        "doorEvents": [_single_oak_door(4, 4)],
    })

    # =========================================================================
    # 06. `c13_laundry_terrace_home` — 빨래줄 평지붕 서민 연립가 (9x8, town)
    # Warm half-timber & sunlit plaster 2-tier stepped flat-roof family home:
    # - Left 4w 2-story half-timber main block (`x=0..3, y=0..6`, baseline `y=6`, recessed!)
    # - Right 5w 1-story sunny roof-terrace wing (`x=4..8, y=1..7`, baseline `y=7`, +1 tile
    #   forward!) with spacious lower terrace holding `c13_roof_laundry_2x1` & `c13_roof_potted_herbs_2x1`!
    # =========================================================================
    buildings.append({
        "id": "c13_laundry_terrace_home",
        "name": "빨래줄 평지붕 서민 연립가",
        "enName": "Rooftop-Laundry Stepped Terrace Home",
        "description": "좌측 2층 목골조 본채와 한 칸 앞으로 나온 우측 1층 회반죽 평지붕 생활관이 단차를 이루며, 낮은 옥상 테라스에 빨랫줄과 허브 화분이 놓인 정겨운 서민 주택.",
        "cat": "town",
        "interior": ["house", "living"],
        "tags": [
            *COMMON_HOME_TAGS,
            "빨랫줄", "옥상테라스", "서민주택", "연립가", "목골조", "화분",
            "laundry-roof", "terrace-home", "half-timber", "tenement", "clothesline",
        ],
        "width": 9,
        "height": 8,
        "stamps": [
            # Dark shadow backing at `x=4, y=5..6` behind forward right wing's 2px left inset
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},
            # Recessed Left 4w 2-Story Half-Timber & Plaster Block (`x=0..3, y=0..6`, baseline `y=6`)
            *_flat_parapet_deck(0, 0, 4, 2, plaster_slabs, terracotta_parapet=True),
            {"part": "c01_chimney_brick_cottage_1x2", "x": 1, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 4,
                "left": "tc_wall_timber2f_l",
                "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
                "right": "tc_wall_timber2f_r",
            },
            {"part": "tc_win_ajar_laundry_2w", "x": 1, "y": 3},
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 4,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_mA",
            },
            {"part": "tc_win_flowerbox_lit_2w", "x": 1, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},

            # Forward Right 5w 1-Story Rooftop-Laundry Terrace Wing (`x=4..8, y=1..7`, baseline `y=7`)
            *_flat_parapet_deck(4, 1, 5, 3, plaster_slabs, terracotta_parapet=True),
            {"part": "c13_roof_laundry_2x1", "x": 5, "y": 2},
            {"part": "c13_roof_potted_herbs_2x1", "x": 6, "y": 3},
            *_terra_eave_span(4, 5, 5, right_cap=True),
            {
                "macro": "wall_span",
                "x": 4, "y": 6, "w": 5,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "addon_lantern_lit", "x": 4, "y": 6},
            {"part": "cavity_arch_2x2", "x": 5, "y": 6},
            {"part": "ci_win_green_1w", "x": 7, "y": 6},
        ],
        "doorEvents": [_arch_iron_door(5, 6)],
    })

    # =========================================================================
    # 07. `c13_brick_corner_stepped_home` — 적벽돌 코너 단차 평지붕 집 (9x9, large)
    # `brick_guild` stepped 2-tier PURE flat roof:
    # - Left 5w 2-story brick block RECESSED (`x=0..4`, baseline `y=7`)
    # - Right 4w 1-story brick corner vestibule FORWARD +1 tile (`x=5..8`, baseline `y=8`)
    # =========================================================================
    buildings.append({
        "id": "c13_brick_corner_stepped_home",
        "name": "적벽돌 코너 단차 평지붕 집",
        "enName": "Stepped-Corner Brick Flat-Roof Townhome",
        "description": "한 칸 뒤로 물러선 좌측 2층 적벽돌 주거동과 남쪽으로 전진한 우측 1층 현관 홀이 순수 2단 평지붕 볼륨을 이루는 도심 코너 벽돌 주택.",
        "cat": "town",
        "interior": ["house", "living"],
        "tags": [
            *COMMON_HOME_TAGS,
            "적벽돌집", "코너주택", "2단평지붕", "길드벽돌", "도심주택",
            "brick-home", "corner-house", "two-tier-flat", "stepped-brick",
        ],
        "width": 9,
        "height": 9,
        "stamps": [
            # Dark slate backing at `x=5, y=6..7` behind forward right vestibule's 2px left inset
            {"part": "bg_wall_slate1f_mA", "x": 5, "y": 6},
            # Recessed Left 5w 2F Brick-Guild Block (`x=0..4, y=0..7`, baseline `y=7`)
            *_flat_parapet_deck(0, 0, 5, 2, copper_slabs),
            {"part": "bg_chimney_2x2", "x": 1, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 5,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "bg_win_balcony_2w", "x": 1, "y": 3},
            {"part": "bg_win_merchant_1w", "x": 3, "y": 3},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 5,
                "left": "bg_band_l",
                "mids": ["bg_band_m"],
                "right": "bg_band_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 5,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_mA",
            },
            {"part": "bg_win_arch_lit_2w", "x": 1, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 5},

            # Forward Right 4w 1F Brick Corner Vestibule (`x=5..8, y=3..8`, baseline `y=8`)
            *_flat_parapet_deck(5, 3, 4, 2, copper_slabs),
            {"part": "c11_roof_hatch_1x1", "x": 6, "y": 4},
            *_slate_eave_span(5, 6, 4, right_cap=True),
            {
                "macro": "wall_span",
                "x": 5, "y": 7, "w": 4,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "addon_lantern_lit", "x": 5, "y": 7},
            {"part": "cavity_arch_2x2", "x": 6, "y": 7},
        ],
        "doorEvents": [_arch_iron_door(6, 7)],
    })

    # =========================================================================
    # 08. `c13_skylight_artist_loft` — 천창 평지붕 화가 다락집 (7x9, medium)
    # Tall sunlit plaster/timber studio loft (`x=0..6, y=0..7`, baseline `y=7`)
    # crowned with TWIN glass skylights side-by-side on a dark-slate flat roof +
    # CENTER-LEFT forward studio entrance bay (`x=1..4, y=5..8`, baseline `y=8`)!
    # =========================================================================
    buildings.append({
        "id": "c13_skylight_artist_loft",
        "name": "천창 평지붕 화가 다락집",
        "enName": "Twin-Skylight Artist Studio Loft",
        "description": "어두운 청석 평지붕 위에 나란히 얹은 한 쌍의 대형 유리 천창과 2층 3연창으로 북향 채광을 극대화한 화가 다락집. 전방으로 한 칸 돌출된 현관 포치가 입체감을 살린다.",
        "cat": "town",
        "interior": ["house", "living"],
        "tags": [
            *COMMON_HOME_TAGS,
            "화가다락집", "아틀리에주택", "쌍천창", "천창집", "스튜디오", "다락집",
            "artist-loft", "twin-skylight", "studio-home", "loft-house",
        ],
        "width": 7,
        "height": 9,
        "stamps": [
            # Main 7w 2F Studio Loft (`x=0..6, y=0..7`, baseline `y=7`)
            *_flat_parapet_deck(0, 0, 7, 2, slate_slabs),
            # Twin side-by-side glass skylights (`x=1..2` and `x=4..5`, `y=1`)!
            {"part": "c11_roof_skylight_2x1", "x": 1, "y": 1},
            {"part": "c11_roof_skylight_2x1", "x": 4, "y": 1},
            # 2F Bright Plaster Studio Floor (`y=3..4`) with wide 4w studio mullion window
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 7,
                "left": "tg_wall_plaster2f_l",
                "mids": ["tg_wall_plaster2f_mA", "tg_wall_plaster2f_mB"],
                "right": "tg_wall_plaster2f_r",
            },
            {"part": "tg_win_mullion_triple_4w", "x": 1, "y": 3},
            {"part": "tc_win_casement_lit_1w", "x": 5, "y": 3},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 7,
                "left": "tc_band_oak_l",
                "mids": ["tc_band_oak_m"],
                "right": "tc_band_oak_r",
            },
            # Main 1F Flanking Wall (`x=0..6, y=6..7`, baseline `y=7`) + dark inset backing
            {"part": "bg_wall_slate1f_mA", "x": 1, "y": 6},
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 6},
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 7,
                "left": "tc_wall_stone1f_l",
                "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
                "right": "tc_wall_stone1f_r",
            },
            {"part": "c12_ao_seam_left_1x3", "x": 0, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 6},
            {"part": "tc_win_casement_lit_1w", "x": 5, "y": 6},

            # Center-Left +1 Tile Forward Studio Vestibule (`x=1..4, y=5..8`, baseline `y=8`)
            *_flat_parapet_deck(1, 5, 4, 1, slate_slabs),
            {
                "macro": "wall_span",
                "x": 1, "y": 7, "w": 4,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "addon_lantern_lit", "x": 1, "y": 7},
            {"part": "cavity_double_2x2", "x": 2, "y": 7},
        ],
        "doorEvents": [_double_oak_door(2, 7)],
    })

    # =========================================================================
    # 09. `c13_porch_flat_cottage` — 돌출 포치 평지붕 전원가 (8x8, medium)
    # Clean stone-slab flat-roof main cottage (`x=0..7, y=0..6`, baseline `y=6`) +
    # CENTER `+1` tile forward-projecting timber entrance porch (`x=2..5, y=4..7`,
    # baseline `y=7`) & terracotta potted herbs!
    # =========================================================================
    buildings.append({
        "id": "c13_porch_flat_cottage",
        "name": "돌출 포치 평지붕 전원가",
        "enName": "Projecting-Porch Flat-Roof Country Cottage",
        "description": "정갈한 다듬돌 평지붕 본채 앞으로 참나무 기둥 현관 포치가 한 칸 돌출되어 맞이하는 전원 주택. 옥상 난간과 현관 옆에 놓인 테라코타 허브 화분이 싱그럽다.",
        "cat": "town",
        "interior": ["house", "living"],
        "tags": [
            *COMMON_HOME_TAGS,
            "전원주택", "돌출포치", "현관포치", "석조전원가", "허브화분",
            "porch-cottage", "country-home", "stone-cottage", "potted-herbs",
        ],
        "width": 8,
        "height": 8,
        "stamps": [
            # Main 8w Clean Stone Flat-Roof Cottage (`x=0..7, y=0..6`, baseline `y=6`)
            *_flat_parapet_deck(0, 0, 8, 3, stone_slabs),
            {"part": "c11_roof_chimney_flat_1x2", "x": 1, "y": 0},
            {"part": "c13_roof_potted_herbs_2x1", "x": 5, "y": 2},
            {
                "macro": "band_span",
                "x": 0, "y": 4, "w": 8,
                "left": "ge_band_stone_l",
                "mids": ["ge_band_stone_m"],
                "right": "ge_band_stone_r",
            },
            {"part": "bg_wall_slate1f_mA", "x": 2, "y": 5},
            {"part": "bg_wall_slate1f_mA", "x": 5, "y": 5},
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 8,
                "left": "tc_wall_stone1f_l",
                "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
                "right": "tc_wall_stone1f_r",
            },
            # Flanking windows & AO shadow seams where center porch steps +1 tile south
            {"part": "tc_win_casement_lit_1w", "x": 1, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
            {"part": "tc_win_casement_lit_1w", "x": 6, "y": 5},
            {"part": "c13_roof_potted_herbs_2x1", "x": 6, "y": 6},

            # Center +1 Tile Forward Timber Entrance Porch (`x=2..5, y=4..7`, baseline `y=7`)
            *_flat_parapet_deck(2, 4, 4, 1, timber_slabs),
            {
                "macro": "wall_span",
                "x": 2, "y": 6, "w": 4,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "cavity_double_2x2", "x": 3, "y": 6},
            {"part": "wt_porch_roof_4w", "x": 2, "y": 6},
        ],
        "doorEvents": [_double_oak_door(3, 6)],
    })

    # =========================================================================
    # 10. `c13_split_level_duplex` — 스플릿 레벨 평지붕 듀플렉스 (10x8, 2 doors!)
    # 2-door split-level townhome duplex with TWO stepped flat-roof heights &
    # TWO independent entrances:
    # - Left 5w 2-story warm plaster unit (`x=0..4, y=0..7`, forward `baseline y=7`, Door #1)
    # - Right 5w mid-level dressed-stone unit (`x=5..9, y=1..6`, recessed `baseline y=6`, Door #2)
    # =========================================================================
    buildings.append({
        "id": "c13_split_level_duplex",
        "name": "스플릿 레벨 평지붕 듀플렉스",
        "enName": "Split-Level Flat-Roof Town Duplex",
        "description": "높이와 전후 바닥선이 서로 어긋난 좌측 2층 백회 세대와 우측 중층 다듬돌 세대가 맞물린 2가구 평지붕 듀플렉스. 두 개의 독립 현관문을 갖추어 다세대 타운하우스 거리에 제격이다.",
        "cat": "town",
        "interior": ["house", "living"],
        "tags": [
            *COMMON_HOME_TAGS,
            "듀플렉스", "스플릿레벨", "2가구주택", "땅콩주택", "연립주택", "투도어",
            "duplex", "split-level", "two-family", "townhome", "two-door",
        ],
        "width": 10,
        "height": 8,
        "stamps": [
            # Recessed Right 5w Mid-Level Ashlar Unit (`x=5..9, y=1..6`, baseline `y=6`, 1 tile north!)
            *_flat_parapet_deck(5, 1, 5, 2, stone_slabs, west_parapet=False, east_parapet=True),
            {"part": "c11_roof_skylight_2x1", "x": 6, "y": 2},
            *_slate_eave_span(5, 4, 5, right_cap=True),
            {
                "macro": "wall_span",
                "x": 4, "y": 5, "w": 6,
                "left": "ge_wall_plinth_m",
                "mids": ["ge_wall_plinth_m"],
                "right": "ge_wall_plinth_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
            {"part": "tc_win_casement_lit_1w", "x": 6, "y": 5},
            {"part": "cavity_arch_2x2", "x": 7, "y": 5},

            # Forward Left 5w 2-Story Cream-Plaster Unit (`x=0..4, y=0..7`, baseline `y=7`, +1 tile south!)
            *_flat_parapet_deck(0, 0, 5, 2, plaster_slabs, terracotta_parapet=True),
            {"part": "c01_chimney_brick_cottage_1x2", "x": 1, "y": 0},
            {"part": "c13_roof_laundry_2x1", "x": 2, "y": 1},
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 5,
                "left": "ci_wall_plaster2f_l",
                "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
                "right": "ci_wall_plaster2f_r",
            },
            {"part": "ci_win_green_shutter_2w", "x": 1, "y": 3},
            {"part": "ci_win_green_1w", "x": 3, "y": 3},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 5,
                "left": "nr_band_oak_l",
                "mids": ["nr_band_oak_m"],
                "right": "nr_band_oak_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 5,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "addon_lantern_lit", "x": 0, "y": 6},
            {"part": "cavity_single_1x2", "x": 1, "y": 6},
            {"part": "ci_win_green_flowerbox_2w", "x": 2, "y": 6},
        ],
        "doorEvents": [
            _single_oak_door(1, 6),
            _arch_iron_door(7, 5),
        ],
    })

    return buildings


def main() -> None:
    saved_parts = author_c13_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_compact_flatroof_homes()
    doc = emit_pack_outputs(
        "cat13_flatroof_compact_homes",
        "소형·협소 평지붕 민가·골목주택 10종",
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=2,
    )
    print(
        f"[cat13_flatroof_compact_homes] Authored {len(saved_parts)} parts, "
        f"compiled {doc['typesCount']} buildings -> {doc['unique2LayerTiles']} unique 2-layer tiles "
        f"(pv={doc['pvErrors']}, overlap={doc['overlapErrors']})."
    )


if __name__ == "__main__":
    main()
