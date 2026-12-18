#!/usr/bin/env python3
"""Category 50 (`cat50_flatroof_modern026_20` — 026-계보 모던 평지붕·단차 플래그십 20종) Builder.

Flagship 20-building category for the `beodeul_city` 1,000-type 2-Layer Modular Building
Catalog (`building-gen-v2`), strictly enforcing Spatial Depth Laws (`SD1`–`SD5`) and all
Anti-Prosecutor Zero-Defect Rules:

- Every single flat roof across all 20 buildings enforces `deck_rows >= 2` (`27px`–`43px`
  shaded 3/4 horizontal roof deck behind its front parapet; NEVER a thin 1–2px rim).
- Zero overhanging parapets sticking into empty air (`100%` opaque `x=0..15` wall/eave
  support beneath every parapet column).
- Zero centered flush cardboard stacking (`SD1` `±1..2` tile depth offsets + vertical AO
  contact seams `rd_ao_seam_right_1x2` / `c12_ao_seam_left_1x3`).
- Zero clipped windows, zero blank voids, `pv=0`, `av=0`, `#000000=0px`, `overlap=0`,
  `pixelDiff=0`.

Authors 6 brand-new crisp 16px signature parts (`c50_*`) via `save_verified_part`:
  1. `c50_crown_copper_clerestory_4x2`     — Copper-ribbed glass clerestory monitor (`4x2`)
  2. `c50_win_sandstone_corner_balcony_2w` — Sandstone cantilevered corner balcony (`2x2`)
  3. `c50_roof_herb_pergola_trellis_3x2`   — Rooftop herb-planter pergola trellis (`3x2`)
  4. `c50_addon_brass_sundial_vane_2x2`    — Brass architectural sundial & weather-vane (`2x2`)
  5. `c50_finial_slate_parapet_urn_1x2`    — Slate parapet corner urn finial (`1x2`)
  6. `c50_addon_recessed_cafe_bench_3x2`   — Recessed wooden café terrace bench (`3x2`)

Assembles 20 distinct flagship `026`-style flat-roof & stepped-mass buildings covering
`town`, `harbour`, `castle`, all 4 size tiers (`small`, `medium`, `large`, `xlarge`), and
all 12 canonical `interior` kinds (`house`, `shop`, `inn`, `tavern`, `library`, `study`,
`bakery`, `apothecary`, `workshop`, `great_hall`, `chapel`, `guard_room`).
"""
from __future__ import annotations

import math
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

OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100/cat50_flatroof_modern026_20"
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
C_GLASS_LT = pal_color("#cbc6e5")
C_MIST_LT = pal_color("#ccc7e6")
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
C_MORTAR = pal_color("#929491")
C_STONE_MD = pal_color("#a8aaa7")
C_ASHLAR_A = pal_color("#c4c6c3")
C_ASHLAR_B = pal_color("#c5c7c4")
C_LIMESTONE = pal_color("#d9d2be")
C_CREAM = pal_color("#dee0dd")

C_SAND_DK = pal_color("#867972")
C_SAND_SHD = pal_color("#9a8c81")
C_SAND_MD = pal_color("#b1a094")
C_PLASTER_SHD = pal_color("#bcaaa0")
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
C_RED_2 = pal_color("#6b2c2b")
C_RED_3 = pal_color("#793130")
C_RED_4 = pal_color("#8a3837")
C_RED_HI = pal_color("#923b3a")
C_RUBY = pal_color("#a40100")

C_WOOD_0 = pal_color("#22150c")
C_WOOD_1 = pal_color("#312210")
C_WOOD_2 = pal_color("#452a17")
C_WOOD_3 = pal_color("#573921")
C_WOOD_4 = pal_color("#653f23")
C_WOOD_5 = pal_color("#744c2a")
C_BRZ_MD = pal_color("#885a26")
C_BRZ_HI = pal_color("#ae6930")
C_TERRA_HI = pal_color("#ba7033")
C_AMBER = pal_color("#c97a33")
C_OAK_SUN = pal_color("#c69250")
C_GOLD = pal_color("#fbc10d")
C_GOLD_SOFT = pal_color("#f0df97")

COMMON_026_TAGS = [
    "버들항",
    "평지붕",
    "단차",
    "모던026",
    "플래그십",
    "파라펫",
    "옥상데크",
    "공간감",
    "beodeul",
    "flatroof",
    "flat-roof",
    "stepped-mass",
    "modern-026",
    "flagship",
]


class GridCanvas:
    """Deterministic 16px-grid RGBA pixel canvas."""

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
                    f"Overlay cell ({tx},{ty}) is 100% opaque; must keep transparent pixels for 2-layer upper"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 6 SIGNATURE `c50_*` PARTS (`pv=0, av=0, #000000=0px`)
# =============================================================================


def _make_crown_copper_clerestory_4x2() -> Image.Image:
    """`c50_crown_copper_clerestory_4x2`: Copper-ribbed glass clerestory monitor (`4x2`, overlay)."""
    cv = GridCanvas(4, 2)  # 64x32

    # 1. Dressed limestone rooftop curb & contact shadow (`x=4..59, y=24..29`)
    cv.hline(5, 60, 29, C_IRON_0)
    cv.vline(60, 15, 29, C_IRON_0)
    cv.rect(4, 24, 59, 28, C_CREAM)
    cv.hline(4, 59, 24, C_WHITE)
    cv.hline(4, 59, 28, C_SLATE_2)
    cv.rect(42, 25, 59, 27, C_ASHLAR_A)
    for jx in (16, 32, 48):
        cv.vline(jx, 25, 27, C_STONE_MD)

    # 2. Glazed 6-Bay Clerestory Monitor Wall (`x=6..57, y=15..23`) with bronze mullions
    cv.rect(6, 15, 57, 23, C_IRON_1)
    cv.hline(5, 58, 15, C_GOLD_SOFT)
    cv.hline(6, 57, 23, C_BRZ_MD)
    bays = [(8, 14), (16, 22), (24, 30), (33, 39), (41, 47), (49, 55)]
    for idx, (bx0, bx1) in enumerate(bays):
        cv.vline(bx0 - 1, 16, 22, C_GOLD if idx < 4 else C_BRZ_MD)
        for y in range(16, 23):
            for x in range(bx0, bx1 + 1):
                if y == 19:
                    col = C_BRZ_MD
                elif idx in (2, 3) and y >= 20:
                    # Warm golden studio drafting glow in center bays
                    col = C_WHITE if (x == bx0 and y == 20) else (C_GOLD_SOFT if y == 20 else C_GOLD)
                else:
                    # Crisp 3/4 sky-glass reflection
                    d = (x - bx0) + (y - 16)
                    col = (
                        C_WHITE
                        if d <= 1
                        else (C_GLASS_LT if d <= 3 else (C_BLUE_HI if y <= 18 else C_INDIGO))
                    )
                cv.px(x, y, col)
    cv.vline(31, 16, 22, C_OAK_SUN)
    cv.vline(32, 16, 22, C_WOOD_2)

    # 3. True 3/4 Horizontal Standing-Seam Verdigris-Copper Monitor Deck (`x=3..60, y=5..14`)
    #    Gentle ~6px upper corner bevels (`x=9..54` ridge) so it reads as a broad flat 3/4 monitor roof!
    for y in range(5, 15):
        bevel = max(0, (11 - y))
        xl, xr = 3 + bevel, 60 - bevel
        for x in range(xl, xr + 1):
            is_seam = ((x - 5) % 7 == 0) or x in (xl, xr)
            u = (x - xl) / max(1.0, float(xr - xl))
            if y == 5:
                col = C_GOLD_SOFT if u < 0.65 else C_GOLD
            elif y == 14:
                col = C_IRON_1 if x % 2 == 0 else C_TEAL_DK
            elif y == 13:
                col = C_GOLD_SOFT if u < 0.45 else (C_GOLD if u < 0.78 else C_BRZ_MD)
            elif is_seam:
                col = C_WHITE if (u < 0.35 and y <= 8) else (C_TEAL_HI if u < 0.72 else C_TEAL_DK)
            else:
                if y <= 8 and u < 0.48:
                    col = C_TEAL_HI if (x + y) % 3 != 0 else C_GRN_4
                elif u < 0.72:
                    col = C_PAT_MD if (x + y) % 2 == 0 else C_GRN_1
                else:
                    col = C_TEAL_DK if (x + y) % 2 == 0 else C_SLATE_DK
            cv.px(x, y, col)

    # Twin petite brass ridge vents at `(19..21, 3..4)` and `(42..44, 3..4)`
    for vx in (19, 42):
        cv.rect(vx, 3, vx + 2, 4, C_GOLD)
        cv.px(vx, 3, C_WHITE)
        cv.px(vx + 2, 4, C_BRZ_MD)

    cv.seal_enclosed_pinholes(C_PAT_MD)
    return cv.to_overlay_image()


def _make_win_sandstone_corner_balcony_2w() -> Image.Image:
    """`c50_win_sandstone_corner_balcony_2w`: Sandstone cantilevered corner balcony (`2x2`, overlay)."""
    cv = GridCanvas(2, 2)  # 32x32

    # 1. Crisp Sandstone Lintel Cornice (`x=3..28, y=2..5`)
    cv.hline(3, 28, 2, C_WHITE)
    cv.hline(3, 28, 3, C_PEARL)
    cv.hline(3, 28, 4, C_SAND_LT)
    cv.hline(4, 27, 5, C_SAND_DK)
    cv.vline(29, 3, 26, C_IRON_1)

    # 2. Twin Warm-Lit Modern-Classic Casement Doors (`x=5..26, y=6..19`)
    cv.rect(5, 6, 26, 19, C_WOOD_2)
    cv.vline(5, 6, 19, C_SAND_SUN)
    cv.vline(26, 6, 19, C_SAND_SHD)
    for lx0, lx1 in ((7, 14), (17, 24)):
        for y in range(7, 19):
            for x in range(lx0, lx1 + 1):
                if y in (11, 15) or x == lx0 + 4:
                    col = C_WOOD_3
                elif y <= 10:
                    col = C_WHITE if (x == lx0 and y == 7) else (C_GOLD_SOFT if (x + y) % 2 == 0 else C_GOLD)
                else:
                    col = C_GOLD if y <= 14 else C_AMBER
                cv.px(x, y, col)
    cv.vline(15, 6, 19, C_OAK_SUN)
    cv.vline(16, 6, 19, C_WOOD_1)

    # 3. Sleek Horizontal Wrought-Iron & Brass Railing + Potted Olive/Herb Planter (`x=1..29, y=16..21`)
    cv.hline(1, 29, 16, C_GOLD_SOFT)
    cv.hline(1, 29, 17, C_BRZ_HI)
    cv.hline(2, 28, 19, C_IRON_1)
    for px0 in (2, 8, 15, 22, 28):
        cv.vline(px0, 18, 21, C_IRON_1)
        cv.px(px0, 17, C_GOLD)
    # Sunlit terracotta planter box on left corner (`x=3..10, y=18..21`) + olive foliage
    cv.rect(3, 20, 10, 21, C_TERRA_HI)
    cv.hline(3, 10, 19, C_GRN_HI)
    cv.px(4, 18, C_GRN_4)
    cv.px(6, 18, C_GOLD)
    cv.px(8, 18, C_GRN_HI)
    cv.px(9, 19, C_GRN_1)

    # 4. Cantilevered Honey-Sandstone Deck Slab (`x=1..29, y=22..25`) + Stepped Corbels (`y=26..29`)
    cv.hline(1, 29, 22, C_WHITE)
    cv.hline(1, 29, 23, C_SAND_SUN)
    cv.hline(1, 29, 24, C_SAND_LT)
    cv.hline(2, 29, 25, C_SAND_DK)
    cv.hline(3, 28, 26, C_WOOD_2)
    for cx0 in (4, 14, 24):
        cv.rect(cx0, 26, cx0 + 3, 28, C_SAND_LT)
        cv.vline(cx0, 26, 28, C_WHITE)
        cv.vline(cx0 + 3, 26, 28, C_SAND_SHD)
        cv.hline(cx0 + 1, cx0 + 2, 29, C_SAND_DK)

    return cv.to_overlay_image()


def _make_roof_herb_pergola_trellis_3x2() -> Image.Image:
    """`c50_roof_herb_pergola_trellis_3x2`: Rooftop herb-planter pergola trellis (`3x2`, overlay)."""
    cv = GridCanvas(3, 2)  # 48x32

    # 1. Slatted Cedar Walk & Twin Dressed-Limestone Raised Herb Planters (`x=3..44, y=18..29`)
    cv.hline(4, 45, 29, C_IRON_1)
    for y in range(20, 29):
        col = C_OAK_SUN if y % 2 == 0 else C_WOOD_5
        cv.hline(4, 43, y, col)
    cv.hline(4, 43, 20, C_GOLD_SOFT)
    cv.hline(4, 43, 28, C_WOOD_2)

    # Left & Right raised stone herb planter troughs (`x=6..20` & `x=27..41`, `y=18..26`)
    for px0, px1 in ((6, 20), (27, 41)):
        cv.rect(px0, 22, px1, 26, C_LIMESTONE)
        cv.hline(px0, px1, 22, C_WHITE)
        cv.hline(px0, px1, 26, C_STONE_MD)
        cv.vline(px1, 22, 26, C_ASHLAR_SHD)
        # Lush rosemary, sage & lavender/gold blossoms (`y=17..21`)
        for y in range(18, 22):
            for x in range(px0 + 1, px1):
                tone = (x * 3 + y) % 4
                col = C_GRN_HI if (y <= 19 and tone in (0, 1)) else (C_GRN_4 if tone == 2 else C_GRN_1)
                cv.px(x, y, col)
        for bx in range(px0 + 2, px1 - 1, 4):
            cv.px(bx, 17, C_BLUE_HI if bx % 8 == 2 else C_GOLD)
            cv.px(bx + 1, 18, C_WHITE if bx % 8 == 2 else C_GOLD_SOFT)

    # 2. Architectural Cedar-and-Iron Open Pergola Posts (`y=6..27`)
    for rx0 in (6, 23, 40):
        cv.vline(rx0, 5, 19, C_BRZ_MD)
        cv.vline(rx0 + 1, 5, 19, C_WOOD_2)
    for fx0 in (4, 22, 41):
        cv.vline(fx0, 9, 27, C_OAK_SUN)
        cv.vline(fx0 + 1, 9, 27, C_WOOD_3)
        cv.rect(fx0, 26, fx0 + 1, 27, C_IRON_1)

    # 3. Clean 3/4 Rafter Trellis Canopy (`x=2..45, y=3..10`) — crisp slatted geometry!
    cv.hline(3, 44, 4, C_OAK_SUN)
    cv.hline(3, 44, 5, C_WOOD_3)
    for rx in range(4, 44, 4):
        cv.px(rx + 1, 3, C_GOLD_SOFT)
        cv.vline(rx + 1, 4, 6, C_OAK_SUN)
        cv.vline(rx, 7, 9, C_OAK_SUN)
        cv.vline(rx + 1, 7, 9, C_WOOD_3)
    cv.hline(2, 45, 8, C_GOLD_SOFT)
    cv.hline(2, 45, 9, C_BRZ_HI)
    cv.hline(3, 44, 10, C_WOOD_2)
    # Subtle trailing herb sprigs along rafters
    for vx in (9, 13, 17, 29, 33, 37):
        cv.px(vx, 6, C_GRN_HI)
        cv.px(vx + 1, 7, C_GRN_2)
        cv.px(vx, 10, C_GRN_4)

    cv.seal_enclosed_pinholes(C_GRN_1, y_max=26)
    return cv.to_overlay_image()


def _make_addon_brass_sundial_vane_2x2() -> Image.Image:
    """`c50_addon_brass_sundial_vane_2x2`: Brass architectural sundial & weather-vane (`2x2`, overlay)."""
    cv = GridCanvas(2, 2)  # 32x32

    # 1. Stepped Slate-and-Limestone Octagon Roof Plinth (`x=6..25, y=19..29`)
    cv.hline(7, 26, 29, C_IRON_1)
    cv.rect(6, 25, 25, 28, C_SLATE_2)
    cv.hline(6, 25, 25, C_SLATE_LT)
    cv.hline(6, 25, 28, C_SLATE_DK)
    cv.rect(9, 19, 22, 24, C_CREAM)
    cv.hline(8, 23, 19, C_WHITE)
    cv.rect(17, 20, 22, 24, C_ASHLAR_A)
    cv.rect(13, 21, 18, 23, C_GOLD)
    cv.hline(13, 18, 23, C_BRZ_MD)

    # 2. Horizontal Brass Compass Rose Dial (`x=7..24, y=14..18`)
    for y in range(14, 19):
        for x in range(7, 25):
            d = math.hypot((x - 15.5) / 8.5, (y - 16.0) / 2.5)
            if d <= 1.04:
                col = C_GOLD_SOFT if (d >= 0.78 and y <= 16) else (
                    C_BRZ_MD if d >= 0.78 else (C_PEARL if (x + y) % 2 == 0 else C_LIMESTONE)
                )
                cv.px(x, y, col)

    # 3. Vertical Brass Mast, Angled Solar Gnomon & Cardinal Weather-Vane Arrow (`y=2..16`)
    cv.vline(15, 3, 16, C_GOLD_SOFT)
    cv.vline(16, 3, 16, C_BRZ_MD)
    # Angled solar gnomon triangle (`x=11..15, y=9..15`)
    for i in range(6):
        cv.hline(15 - i, 15, 10 + i, C_GOLD if i % 2 == 0 else C_BRZ_HI)
    # Cardinal E-W crossbar (`y=8`) & gleaming weather-vane arrow (`y=4..5`, `x=8..23`)
    cv.hline(11, 20, 8, C_STONE_MD)
    cv.px(10, 8, C_WHITE)
    cv.px(21, 8, C_SLATE_LT)
    cv.hline(8, 23, 5, C_GOLD)
    cv.hline(9, 22, 4, C_GOLD_SOFT)
    # Arrowhead pointing east (`x=22..24, y=3..6`) + tail feather (`x=7..9, y=3..6`)
    cv.px(22, 3, C_WHITE)
    cv.px(24, 5, C_WHITE)
    cv.px(22, 6, C_BRZ_MD)
    cv.rect(7, 3, 9, 6, C_GOLD)
    cv.px(7, 3, C_WHITE)
    cv.px(15, 2, C_WHITE)
    cv.px(16, 2, C_GOLD)

    return cv.to_overlay_image()


def _make_finial_slate_parapet_urn_1x2() -> Image.Image:
    """`c50_finial_slate_parapet_urn_1x2`: Slate parapet corner urn finial (`1x2`, overlay)."""
    cv = GridCanvas(1, 2)  # 16x32

    # Sits cleanly on parapet corner (`y=10..29`, bottom plinth rests on coping)
    cv.hline(4, 12, 29, C_IRON_1)
    # Square carved blue-slate plinth (`x=3..12, y=24..28`)
    cv.rect(3, 24, 12, 28, C_SLATE_2)
    cv.hline(3, 12, 24, C_WHITE)
    cv.hline(3, 12, 25, C_ASHLAR_B)
    cv.vline(3, 25, 28, C_SLATE_LT)
    cv.vline(12, 25, 28, C_SLATE_DK)
    cv.hline(3, 12, 28, C_SLATE_DK)

    # Stem & Fluted Limestone/Slate Classical Urn Body (`x=3..12, y=16..23`)
    cv.rect(6, 22, 9, 23, C_STONE_MD)
    cv.px(6, 22, C_CREAM)
    cv.rect(4, 17, 11, 21, C_CREAM)
    cv.hline(3, 12, 17, C_WHITE)
    cv.hline(3, 12, 18, C_GOLD)  # Gilded bronze classical belly band
    cv.vline(4, 19, 21, C_WHITE)
    cv.rect(9, 19, 11, 21, C_STONE_MD)
    cv.hline(5, 10, 21, C_SLATE_LT)

    # Sculpted Evergreen Boxwood Cone Finial (`x=4..11, y=9..16`)
    rows = [
        (9, 7, 8),
        (10, 6, 9),
        (11, 5, 10),
        (12, 5, 10),
        (13, 4, 11),
        (14, 4, 11),
        (15, 4, 11),
        (16, 5, 10),
    ]
    for y, x0, x1 in rows:
        for x in range(x0, x1 + 1):
            col = (
                C_GRN_HI
                if x <= x0 + 2 and y <= 13
                else (C_GRN_4 if x <= (x0 + x1) // 2 else (C_GRN_1 if x < x1 else C_GRN_0))
            )
            cv.px(x, y, col)
    cv.px(7, 8, C_GOLD)
    cv.px(8, 8, C_GOLD_SOFT)

    return cv.to_overlay_image()


def _make_addon_recessed_cafe_bench_3x2() -> Image.Image:
    """`c50_addon_recessed_cafe_bench_3x2`: Recessed wooden café terrace bench (`3x2`, overlay)."""
    cv = GridCanvas(3, 2)  # 48x32

    # 1. Recessed Architectural Stone Niche Frame (`x=2..45, y=3..30`)
    cv.hline(2, 45, 3, C_WHITE)
    cv.hline(2, 45, 4, C_LIMESTONE)
    cv.hline(3, 44, 5, C_IRON_1)
    # Dark warm timber-paneled alcove back (`x=4..43, y=6..21`)
    for y in range(6, 22):
        for x in range(4, 44):
            plank = (x % 4 == 0)
            col = C_WOOD_1 if y <= 7 else (C_WOOD_2 if plank else (C_WOOD_4 if y >= 14 else C_WOOD_3))
            cv.px(x, y, col)
    # Left & Right stone niche piers (`x=2..4` & `x=43..45`)
    cv.rect(2, 4, 4, 29, C_CREAM)
    cv.vline(4, 5, 29, C_STONE_MD)
    cv.rect(43, 4, 45, 29, C_ASHLAR_A)
    cv.vline(45, 4, 29, C_SLATE_2)

    # 2. Warm Brass Wall Lantern Sconce & Framed Cafe Menu Board inside Alcove (`y=8..15`)
    # Sconce at `x=11..13, y=8..13`
    cv.rect(11, 9, 13, 12, C_GOLD)
    cv.px(12, 10, C_WHITE)
    cv.px(12, 8, C_BRZ_MD)
    cv.px(12, 13, C_BRZ_MD)
    # Chalkboard menu at `x=20..27, y=8..14`
    cv.rect(20, 8, 27, 14, C_OAK_SUN)
    cv.rect(21, 9, 26, 13, C_SLATE_DK)
    cv.hline(22, 25, 10, C_GOLD_SOFT)
    cv.hline(22, 24, 12, C_WHITE)
    # Second sconce at `x=34..36, y=8..13`
    cv.rect(34, 9, 36, 12, C_GOLD)
    cv.px(35, 10, C_WHITE)
    cv.px(35, 8, C_BRZ_MD)

    # 3. Built-in Seasoned-Oak Café Bench (`x=5..35, y=17..28`) + Herb Planter End (`x=36..42`)
    # Cushioned backrest (`y=17..20`) + slatted oak seat (`y=21..24`) + legs (`y=25..29`)
    cv.rect(6, 17, 34, 20, C_RED_HI)
    cv.hline(6, 34, 17, C_PEARL)
    cv.hline(6, 34, 20, C_RED_2)
    cv.hline(5, 35, 21, C_GOLD_SOFT)
    cv.rect(5, 22, 35, 24, C_OAK_SUN)
    cv.hline(5, 35, 24, C_BRZ_MD)
    cv.hline(5, 43, 29, C_IRON_1)
    cv.rect(5, 25, 35, 28, C_WOOD_2)
    for lx in (7, 19, 32):
        cv.rect(lx, 25, lx + 1, 28, C_OAK_SUN)

    # Petite Round Marble Bistro Table (`x=15..26, y=22..29`) + Two Espresso Cups
    cv.hline(16, 25, 22, C_WHITE)
    cv.rect(15, 23, 26, 24, C_PEARL)
    cv.hline(16, 25, 25, C_STONE_MD)
    cv.rect(20, 26, 21, 29, C_IRON_1)
    cv.hline(18, 23, 29, C_IRON_0)
    cv.px(17, 23, C_WHITE)
    cv.px(18, 23, C_GOLD)
    cv.px(23, 23, C_WHITE)
    cv.px(24, 23, C_TEAL_HI)

    # Built-in Sandstone Herb Planter Box on right end (`x=36..42, y=19..28`)
    cv.rect(36, 22, 42, 28, C_SAND_LT)
    cv.hline(36, 42, 22, C_WHITE)
    cv.hline(36, 42, 28, C_SAND_SHD)
    for y in range(18, 22):
        for x in range(37, 42):
            cv.px(x, y, C_GRN_HI if (x + y) % 2 == 0 else C_GRN_1)
    cv.px(38, 17, C_GOLD)
    cv.px(40, 17, C_RUBY)

    return cv.to_overlay_image()


def author_c50_parts() -> list[Path]:
    """Author and strictly validate all 6 `c50_*` signature parts (`pv=0, av=0, #000000=0px`)."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, Image.Image]] = [
        ("c50_crown_copper_clerestory_4x2.png", _make_crown_copper_clerestory_4x2()),
        ("c50_win_sandstone_corner_balcony_2w.png", _make_win_sandstone_corner_balcony_2w()),
        ("c50_roof_herb_pergola_trellis_3x2.png", _make_roof_herb_pergola_trellis_3x2()),
        ("c50_addon_brass_sundial_vane_2x2.png", _make_addon_brass_sundial_vane_2x2()),
        ("c50_finial_slate_parapet_urn_1x2.png", _make_finial_slate_parapet_urn_1x2()),
        ("c50_addon_recessed_cafe_bench_3x2.png", _make_addon_recessed_cafe_bench_3x2()),
    ]
    saved: list[Path] = []
    for fname, im in specs:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=True))
    return saved


# =============================================================================
# PART B — FLAT-ROOF & FULL-OPAQUE WALL HELPERS (ANTI-PROSECUTOR ENFORCED)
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
        f"Anti-Prosecutor Rule #1 violation: deck_rows={deck_rows} < 2! "
        "Every flat roof MUST show >= 14-16px horizontal deck behind its front parapet."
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

    # Fill north row interior under y=6..15 parapet so deck transitions seamlessly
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


def _slate_eave_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    out = [
        {"part": "c11_slate_eave_mA" if (cx - x0) % 2 == 0 else "c11_slate_eave_mB", "x": cx, "y": y}
        for cx in range(x0, x0 + w - 1)
    ]
    out.append({"part": "c11_slate_eave_r", "x": x0 + w - 1, "y": y})
    return out


def _terra_eave_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    out = [
        {"part": "rd_skirt_eave_mA" if (cx - x0) % 2 == 0 else "rd_skirt_eave_mB", "x": cx, "y": y}
        for cx in range(x0, x0 + w - 1)
    ]
    out.append({"part": "rd_skirt_eave_r", "x": x0 + w - 1, "y": y})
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


# All wall helpers below use 100% full-width (`x=0..15`, `op=1.00`) verified wall tiles
# so parapets NEVER overhang wall edges by even 1px and wing joints NEVER leave grass slits!
WALL_SETS: dict[str, tuple[str, list[str], str]] = {
    "stone": ("ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_r"),
    "plinth": ("ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
    "timber2f": ("ge_wall_timber_l", ["ge_wall_timber_c"], "ge_wall_timber_r"),
    "timber1f": ("ge_wall_timber1f_l", ["ge_wall_timber1f_c"], "ge_wall_timber1f_r"),
    "sandstone": ("cf_wall_sandstone_l", ["cf_wall_sandstone_mA", "cf_wall_sandstone_mB"], "cf_wall_sandstone_r"),
    "sandstone_p": ("cf_wall_sandstone_pl", ["cf_wall_sandstone_pmA", "cf_wall_sandstone_pmB"], "cf_wall_sandstone_pr"),
    "granite": ("cf_wall_granite_l", ["cf_wall_granite_mA", "cf_wall_granite_mB"], "cf_wall_granite_r"),
    "granite_p": ("cf_wall_granite_pl", ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "cf_wall_granite_pr"),
    "basalt": ("cf_wall_basalt_l", ["cf_wall_basalt_mA", "cf_wall_basalt_mB"], "cf_wall_basalt_r"),
    "basalt_p": ("cf_wall_basalt_pl", ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "cf_wall_basalt_pr"),
    "crimson": ("cf_wall_crimson_l", ["cf_wall_crimson_mA", "cf_wall_crimson_mB"], "cf_wall_crimson_r"),
    "crimson_p": ("cf_wall_crimson_pl", ["cf_wall_crimson_pmA", "cf_wall_crimson_pmB"], "cf_wall_crimson_pr"),
    "stucco": ("c26_wall_stucco_l", ["c26_wall_stucco_m"], "c26_wall_stucco_r"),
    "plaster2f": ("tc2_wall_plaster2f_l", ["tc2_wall_plaster2f_mA", "tc2_wall_plaster2f_mB"], "tc2_wall_plaster2f_r"),
    "brick1f": ("tc2_wall_brick1f_l", ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"], "tc2_wall_brick1f_r"),
    "ivory1f": ("cc_wall_plaster1f_l", ["cc_wall_plaster1f_mA", "cc_wall_plaster1f_mB"], "cc_wall_plaster1f_r"),
    "ivory2f": ("cc_wall_plaster2f_l", ["cc_wall_plaster2f_mA", "cc_wall_plaster2f_mB"], "cc_wall_plaster2f_r"),
    "nave1f": ("cc_wall_nave1f_l", ["cc_wall_nave1f_m"], "cc_wall_nave1f_r"),
    "nave2f": ("cc_wall_nave2f_l", ["cc_wall_nave2f_m"], "cc_wall_nave2f_r"),
    "clerestory": ("rd_clerestory_wall_l", ["rd_clerestory_wall_mA", "rd_clerestory_wall_mB"], "rd_clerestory_wall_r"),
}


def _wall(style: str, x0: int, y: int, w: int) -> dict[str, Any]:
    left, mids, right = WALL_SETS[style]
    return {"macro": "wall_span", "x": x0, "y": y, "w": w, "left": left, "mids": mids, "right": right}


def _tags(*extra: str) -> list[str]:
    out = list(COMMON_026_TAGS)
    for t in extra:
        if t not in out:
            out.append(t)
    return out


# =============================================================================
# PART C — ASSEMBLE EXACTLY 20 FLAGSHIP `026`-STYLE FLAT-ROOF BUILDINGS
# =============================================================================


def build_20_flagship_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    stone_slabs = ["c11_slab_stone_a", "c11_slab_stone_b"]
    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]
    copper_slabs = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    timber_slabs = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]
    sandstone_slabs = ["c41_slab_sandstone_1x1", "c11_slab_stone_a"]
    whitewash_slabs = ["c18_slab_whitewash_a", "c18_slab_whitewash_b"]
    marble_slabs = ["c20_slab_marble_a", "c20_slab_marble_b"]
    basalt_slabs = ["c21_slab_basalt_flat_a", "c21_slab_basalt_flat_b"]
    cobble_slabs = ["rd_cobble_deck_mA", "rd_cobble_deck_mC", "rd_cobble_deck_mB", "rd_cobble_deck_mD"]

    # =========================================================================
    # 01. Compact 5x7 Slate-Parapet Studio (`small`, `town`, `study`/`house`)
    #     Asymmetric L-step: Recessed 5w Slate Studio (`y=0..5`) + Forward-West 3w Entry (`x=0..2, y=2..6`)
    # =========================================================================
    b01 = [
        *_flat_parapet_deck(0, 0, 5, 2, slate_slabs),
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 1},
        {"part": "c50_finial_slate_parapet_urn_1x2", "x": 4, "y": 0},
        *_slate_eave_span(0, 3, 5),
        _wall("stone", 0, 4, 5),
        {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 4},
        {"part": "tc_win_casement_lit_1w", "x": 3, "y": 4},
        # Forward-West 3w Stone Entry (`x=0..2, y=2..6`, +1 tile south; `y=1` skylight 100% unclipped!)
        *_flat_parapet_deck(0, 2, 3, 2, stone_slabs),
        {"part": "c11_roof_hatch_1x1", "x": 1, "y": 3},
        _wall("plinth", 0, 5, 3),
        {"part": "tc_win_amber_lit", "x": 0, "y": 5},
        {"part": "cavity_single_1x2", "x": 1, "y": 5},
        {"part": "c17_sign_compass_map_1x1", "x": 2, "y": 5},
    ]
    buildings.append({
        "id": "c50_compact_slate_parapet_studio",
        "name": "슬레이트 파라펫 소형 스튜디오",
        "enName": "Compact 5x7 Slate-Parapet Studio",
        "description": "청석 스탠딩심 평지붕과 유리 천창·항아리 피니얼을 얹은 제도실 본채 앞으로 좌측 참나무 띠 현관 매스가 한 칸 전진한 5x7 소형 스튜디오.",
        "cat": "town",
        "interior": ["study", "house"],
        "tags": _tags("소형주택", "스튜디오", "서재", "민가", "슬레이트평지붕", "compact-studio", "study", "small-house"),
        "width": 5,
        "height": 7,
        "stamps": b01,
        "doorEvents": [{"x": 1, "y": 5, "w": 1, "h": 2, "cavity": "cavity_single_1x2", "doorClosed": "door_oak_single_f0", "doorStrip": "door_oak_single_strip"}],
    })

    # =========================================================================
    # 02. 6x7 Minimalist Sandstone Home (`medium`, `town`, `house`)
    #     Reverse L-step: Recessed 6w Sandstone Rear (`y=0..5`) + Forward-East 4w Living (`x=2..5, y=1..6`)
    # =========================================================================
    b02 = [
        *_flat_parapet_deck(0, 0, 6, 2, sandstone_slabs, parapet_style="terracotta"),
        {"part": "c13_roof_potted_herbs_2x1", "x": 0, "y": 1},
        *_sandstone_cornice_span(0, 3, 6),
        _wall("sandstone_p", 0, 4, 6),
        {"part": "cf_win_sandstone_2w", "x": 0, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 3},
        # Forward-East 4w Minimalist Sandstone Wing (`x=2..5, y=1..6`, +1 tile south!)
        *_flat_parapet_deck(2, 1, 4, 2, sandstone_slabs, parapet_style="terracotta"),
        {"part": "c50_finial_slate_parapet_urn_1x2", "x": 5, "y": 1},
        *_sandstone_cornice_span(2, 4, 4),
        _wall("sandstone", 2, 5, 4),
        {"part": "c01_sign_home_wreath_1x1", "x": 2, "y": 4},
        {"part": "addon_lantern_lit", "x": 2, "y": 5},
        {"part": "cavity_single_1x2", "x": 3, "y": 5},
        {"part": "cf_win_sandstone_2w", "x": 4, "y": 5},
    ]
    buildings.append({
        "id": "c50_minimalist_sandstone_home",
        "name": "미니멀 사암 단차 주택",
        "enName": "6x7 Minimalist Sandstone Home",
        "description": "따뜻한 꿀빛 사암 슬래브와 치장 코니스로 정돈된 서측 침실 매스 앞으로 동측 거실·현관 매스가 한 칸 전진해 정갈한 음영을 드리우는 미니멀 사암 주택.",
        "cat": "town",
        "interior": ["house"],
        "tags": _tags("민가", "주택", "사암주택", "미니멀주택", "단차주택", "sandstone-home", "minimalist-house", "house"),
        "width": 6,
        "height": 7,
        "stamps": b02,
        "doorEvents": [{"x": 3, "y": 5, "w": 1, "h": 2, "cavity": "cavity_single_1x2", "doorClosed": "door_oak_single_f0", "doorStrip": "door_oak_single_strip"}],
    })

    # =========================================================================
    # 03. 7x8 Dual-Level Flat-Roof Bakery (`medium`, `town`, `bakery`/`shop`)
    #     Forward-West 4w 1F Bakery Shopfront (`x=0..3, y=2..7`) + Recessed-East 3w 2F Oven Loft (`x=4..6, y=0..6`)
    # =========================================================================
    b03 = [
        # Recessed-East 3w 2F Brick Oven Loft (`x=4..6, y=0..6`, baseline `y=6`)
        *_flat_parapet_deck(4, 0, 3, 2, cobble_slabs, parapet_style="brick"),
        {"part": "tc2_chimney_stone_2x2", "x": 5, "y": 0},
        _wall("plaster2f", 4, 3, 3),
        {"part": "tc_win_casement_lit_1w", "x": 5, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
        _wall("brick1f", 4, 5, 3),
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
        {"part": "c04_addon_pottery_kiln_2x2", "x": 5, "y": 5},
        # Forward-West 4w Sunlit Bakery Showcase (`x=0..3, y=2..7`, baseline `y=7`!)
        *_flat_parapet_deck(0, 2, 4, 2, sandstone_slabs, parapet_style="terracotta"),
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 3},
        *_terra_eave_span(0, 5, 4),
        {"part": "c15_addon_bistro_awning_2x1", "x": 0, "y": 5},
        {"part": "c29_sign_pretzel_1x1", "x": 2, "y": 5},
        {"part": "c02_sign_bakery_1x1", "x": 3, "y": 5},
        _wall("stone", 0, 6, 4),
        {"part": "c02_win_bakery_display_2w", "x": 0, "y": 6},
        {"part": "cavity_double_2x2", "x": 2, "y": 6},
    ]
    buildings.append({
        "id": "c50_dual_level_flatroof_bakery",
        "name": "이단 평지붕 화덕 베이커리",
        "enName": "7x8 Dual-Level Flat-Roof Bakery",
        "description": "줄무늬 차양과 빵 진열창이 반기는 전면 석조 베이커리 매장 뒤로, 벽돌 화덕 가마와 석조 굴뚝이 솟은 2층 제빵 다락동이 한 칸 물러나 맞물린 이단 평지붕 빵집.",
        "cat": "town",
        "interior": ["bakery", "shop"],
        "tags": _tags("빵집", "베이커리", "제과점", "화덕빵집", "상점", "bakery", "bread-shop", "patisserie", "shop"),
        "width": 7,
        "height": 8,
        "stamps": b03,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 2, "cavity": "cavity_double_2x2", "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"}],
    })

    # =========================================================================
    # 04. 8x8 Rooftop-Garden Tea Shop (`medium`, `town`, `tavern`/`shop`)
    #     Forward-West 5w 2F Herb-Pergola Tea House (`x=0..4, y=0..7`) + Recessed-East 3w 1F Bench Terrace (`x=5..7, y=1..6`)
    # =========================================================================
    b04 = [
        # Recessed-East 3w 1F Tea Bench Alcove (`x=5..7, y=1..6`, baseline `y=6`)
        *_flat_parapet_deck(5, 1, 3, 2, stone_slabs),
        {"part": "c50_finial_slate_parapet_urn_1x2", "x": 7, "y": 1},
        *_sandstone_cornice_span(5, 4, 3),
        _wall("ivory1f", 5, 5, 3),
        {"part": "c50_addon_recessed_cafe_bench_3x2", "x": 5, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        # Forward-West 5w 2F Rooftop-Garden Tea Pavilion (`x=0..4, y=0..7`, baseline `y=7`!)
        *_flat_parapet_deck(0, 0, 5, 2, sandstone_slabs, parapet_style="terracotta"),
        {"part": "c50_roof_herb_pergola_trellis_3x2", "x": 1, "y": 0},
        *_sandstone_cornice_span(0, 3, 5),
        _wall("ivory2f", 0, 4, 5),
        {"part": "c14_sign_tea_spice_1x1", "x": 0, "y": 4},
        {"part": "ci_win_green_flowerbox_2w", "x": 2, "y": 4},
        {"part": "c39_addon_awning_emerald_2x1", "x": 0, "y": 5},
        _wall("plinth", 0, 6, 5),
        {"part": "ci_win_green_shutter_2w", "x": 0, "y": 6},
        {"part": "cavity_single_1x2", "x": 2, "y": 6},
        {"part": "c15_sign_teacup_1x1", "x": 3, "y": 6},
        {"part": "c05_addon_herb_planters_2x1", "x": 3, "y": 7},
    ]
    buildings.append({
        "id": "c50_rooftop_garden_tea_shop",
        "name": "옥상정원 허브 찻집",
        "enName": "8x8 Rooftop-Garden Tea Shop",
        "description": "향긋한 로즈마리·라벤더 화단 페르골라 트렐리스를 얹은 2층 다원 본채 옆으로 매립형 원목 테라스 벤치 별채가 한 칸 물러나 아늑한 쉼터를 이루는 옥상정원 허브 찻집.",
        "cat": "town",
        "interior": ["tavern", "shop"],
        "tags": _tags("찻집", "다원", "티샵", "옥상정원", "허브찻집", "카페", "tea-shop", "teahouse", "rooftop-garden", "herb-tea"),
        "width": 8,
        "height": 8,
        "stamps": b04,
        "doorEvents": [{"x": 2, "y": 6, "w": 1, "h": 2, "cavity": "cavity_single_1x2", "doorClosed": "door_oak_single_f0", "doorStrip": "door_oak_single_strip"}],
    })

    # =========================================================================
    # 05. 8x9 Copper-Skylight Architect House (`large`, `town`, `house`/`study`)
    #     Recessed-West 5w 2F Copper-Clerestory Studio (`x=0..4, y=0..7`) + Forward-East 3w Corner-Balcony Entry (`x=5..7, y=1..8`)
    # =========================================================================
    b05 = [
        # Recessed-West 5w 2F Copper-Monitor Drafting Residence (`x=0..4, y=0..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 0, 5, 2, copper_slabs),
        {"part": "c50_crown_copper_clerestory_4x2", "x": 0, "y": 0},
        *_slate_eave_span(0, 3, 5),
        _wall("stone", 0, 4, 5),
        {"part": "tc_win_twin_post_lit_2w", "x": 1, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 4},
        _wall("plinth", 0, 6, 5),
        {"part": "tc_win_casement_lit_2w", "x": 1, "y": 6},
        {"part": "c01_addon_flowerbed_2x1", "x": 3, "y": 7},
        # Forward-East 3w Cantilevered Sandstone Balcony Tower (`x=5..7, y=1..8`, baseline `y=8`!)
        *_flat_parapet_deck(5, 1, 3, 2, sandstone_slabs),
        {"part": "c50_finial_slate_parapet_urn_1x2", "x": 7, "y": 1},
        *_sandstone_cornice_span(5, 4, 3),
        _wall("sandstone", 5, 5, 3),
        {"part": "c50_win_sandstone_corner_balcony_2w", "x": 5, "y": 5},
        _wall("sandstone_p", 5, 7, 3),
        {"part": "c39_sign_brass_plaque_1x1", "x": 5, "y": 7},
        {"part": "cavity_single_1x2", "x": 6, "y": 7},
        {"part": "addon_lantern_lit", "x": 7, "y": 7},
    ]
    buildings.append({
        "id": "c50_copper_skylight_architect_house",
        "name": "동판 천창 건축가의 집",
        "enName": "8x9 Copper-Skylight Architect House",
        "description": "청록 동판 리브 고측창 모니터가 빛을 쏟아내는 서측 2층 제도 서재와 캔틸레버 사암 코너 발코니가 돌출한 동측 현관 타워가 비대칭으로 맞물린 건축가의 저택.",
        "cat": "town",
        "interior": ["house", "study"],
        "tags": _tags("건축가의집", "민가", "주택", "서재", "동판천창", "발코니주택", "architect-house", "skylight-home", "house", "study"),
        "width": 8,
        "height": 9,
        "stamps": b05,
        "doorEvents": [{"x": 6, "y": 7, "w": 1, "h": 2, "cavity": "cavity_single_1x2", "doorClosed": "door_oak_single_f0", "doorStrip": "door_oak_single_strip"}],
    })

    # =========================================================================
    # 06. 9x8 Stepped Timber & Stone Cafe (`large`, `town`, `tavern`/`bakery`/`shop`)
    #     Forward-West 6w 1F Umbrella & Bench Terrace Cafe (`x=0..5, y=2..7`) + Recessed-East 3w 2F Timber Roastery (`x=6..8, y=0..6`)
    # =========================================================================
    b06 = [
        # Recessed-East 3w 2F Half-Timber Roastery Loft (`x=6..8, y=0..6`, baseline `y=6`)
        *_flat_parapet_deck(6, 0, 3, 2, slate_slabs),
        {"part": "c11_roof_chimney_flat_1x2", "x": 7, "y": 0},
        _wall("timber2f", 6, 3, 3),
        {"part": "tc_win_flowerbox_lit_2w", "x": 6, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
        _wall("plinth", 6, 5, 3),
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
        {"part": "tc_win_casement_lit_1w", "x": 7, "y": 5},
        # Forward-West 6w Sunlit Umbrella & Recessed-Bench Cafe (`x=0..5, y=2..7`, baseline `y=7`!)
        *_flat_parapet_deck(0, 2, 6, 2, cobble_slabs),
        {"part": "c41_roof_cafe_umbrellas_3x2", "x": 1, "y": 2},
        *_stone_band_span(0, 5, 6),
        {"part": "c14_addon_striped_awning_3x1", "x": 0, "y": 5},
        {"part": "c14_sign_coffee_1x1", "x": 5, "y": 5},
        _wall("stone", 0, 6, 6),
        {"part": "c50_addon_recessed_cafe_bench_3x2", "x": 0, "y": 6},
        {"part": "cavity_double_2x2", "x": 3, "y": 6},
        {"part": "c03_addon_lantern_post_1x2", "x": 5, "y": 6},
    ]
    buildings.append({
        "id": "c50_stepped_timber_stone_cafe",
        "name": "단차 반목조·석조 로스터리 카페",
        "enName": "9x8 Stepped Timber & Stone Cafe",
        "description": "매립형 원목 테라스 벤치와 옥상 카페 파라솔이 어우러진 1층 석조 브런치 카페 뒤로 2층 반목조 원두 로스터리 다락이 한 칸 물러나 서 있는 단차 카페.",
        "cat": "town",
        "interior": ["tavern", "bakery", "shop"],
        "tags": _tags("카페", "로스터리카페", "커피숍", "테라스카페", "주점", "베이커리", "cafe", "coffee-house", "bistro", "terrace-cafe"),
        "width": 9,
        "height": 8,
        "stamps": b06,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 2, "cavity": "cavity_double_2x2", "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"}],
    })

    # =========================================================================
    # 07. 9x9 Urban Flat-Roof Apothecary (`large`, `town`, `apothecary`/`shop`/`study`)
    #     Recessed-West 4w 2F Copper-Skylight Herbarium (`x=0..3, y=1..7`) + Forward-East 5w 2F Apothecary (`x=4..8, y=0..8`)
    # =========================================================================
    b07 = [
        # Recessed-West 4w 2F Copper-Roof Herbarium (`x=0..3, y=1..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 1, 4, 2, copper_slabs),
        {"part": "c14_roof_green_skylight_2x2", "x": 1, "y": 1},
        _wall("ivory2f", 0, 4, 4),
        {"part": "ci_win_green_shutter_2w", "x": 1, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
        _wall("plinth", 0, 6, 4),
        {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 6},
        {"part": "ci_win_green_flowerbox_2w", "x": 1, "y": 6},
        # Forward-East 5w 2F Urban Herb-Trellis Apothecary (`x=4..8, y=0..8`, baseline `y=8`!)
        *_flat_parapet_deck(4, 0, 5, 2, stone_slabs),
        {"part": "c50_roof_herb_pergola_trellis_3x2", "x": 5, "y": 0},
        *_sandstone_cornice_span(4, 3, 5),
        _wall("stone", 4, 4, 5),
        {"part": "c05_win_arcane_stained_2w", "x": 5, "y": 4},
        {"part": "c05_sign_potion_1x1", "x": 7, "y": 4},
        *_stone_band_span(4, 6, 5),
        {"part": "c39_addon_awning_emerald_2x1", "x": 5, "y": 6},
        _wall("plinth", 4, 7, 5),
        {"part": "addon_lantern_lit", "x": 4, "y": 7},
        {"part": "cavity_arch_2x2", "x": 5, "y": 7},
        {"part": "ci_win_green_1w", "x": 7, "y": 7},
        {"part": "c05_addon_herb_planters_2x1", "x": 7, "y": 8},
    ]
    buildings.append({
        "id": "c50_urban_flatroof_apothecary",
        "name": "도심 평지붕 약초·연금 약방",
        "enName": "9x9 Urban Flat-Roof Apothecary",
        "description": "에메랄드 온실 천창을 올린 서측 동판 표본동과 약초 화단 페르골라·포션 간판이 걸린 동측 석조 조제 본채가 단차를 이루는 도심 평지붕 약초·연금 약방.",
        "cat": "town",
        "interior": ["apothecary", "shop", "study"],
        "tags": _tags("약방", "약초원", "연금술상점", "포션상점", "약국", "apothecary", "herbalist", "potion-shop", "alchemy"),
        "width": 9,
        "height": 9,
        "stamps": b07,
        "doorEvents": [{"x": 5, "y": 7, "w": 2, "h": 2, "cavity": "cavity_arch_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"}],
    })

    # =========================================================================
    # 08. 10x8 Twin-Terrace Courtyard Residence (`large`, `town`, `house`)
    #     Compact U-Courtyard: Central Hall (`x=3..6, y=0..5`, door `dy=5`) + Twin Forward Balcony Wings (`x=0..2` & `x=7..9`, `y=2..7`)
    # =========================================================================
    b08 = [
        # Recessed Central 4w Hall (`x=3..6, y=0..5` — strictly `x=3..6`, zero midair overhang!)
        *_flat_parapet_deck(3, 0, 4, 2, sandstone_slabs, parapet_style="marble"),
        {"part": "c11_roof_skylight_2x1", "x": 4, "y": 1},
        *_marble_eave_span(3, 3, 4),
        _wall("ivory1f", 3, 4, 4),
        {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 6, "y": 3},
        {"part": "addon_lantern_lit", "x": 3, "y": 4},
        {"part": "cavity_arch_2x2", "x": 4, "y": 4},
        {"part": "addon_lantern_lit", "x": 6, "y": 4},
        # Walkable Paved Courtyard (`x=3..6, y=6..7`, central path `x=4..5` clear!)
        *[
            {"part": "c41_slab_sandstone_1x1" if (cx + cy) % 2 == 0 else "c15_slab_marble_1x1", "x": cx, "y": cy}
            for cy in (6, 7)
            for cx in range(3, 7)
        ],
        {"part": "c08_addon_topiary_urn_1x2", "x": 3, "y": 6},
        {"part": "c08_addon_topiary_urn_1x2", "x": 6, "y": 6},
        # Forward-West 3w Terrace Wing (`x=0..2, y=2..7`, +2 tiles south!)
        *_flat_parapet_deck(0, 2, 3, 2, sandstone_slabs, parapet_style="terracotta"),
        {"part": "c50_finial_slate_parapet_urn_1x2", "x": 0, "y": 2},
        *_sandstone_cornice_span(0, 5, 3),
        _wall("sandstone_p", 0, 6, 3),
        {"part": "c50_win_sandstone_corner_balcony_2w", "x": 0, "y": 6},
        # Forward-East 3w Terrace Wing (`x=7..9, y=2..7`, +2 tiles south!)
        *_flat_parapet_deck(7, 2, 3, 2, sandstone_slabs, parapet_style="terracotta"),
        {"part": "c50_finial_slate_parapet_urn_1x2", "x": 9, "y": 2},
        *_sandstone_cornice_span(7, 5, 3),
        _wall("sandstone_p", 7, 6, 3),
        {"part": "c50_win_sandstone_corner_balcony_2w", "x": 7, "y": 6},
    ]
    buildings.append({
        "id": "c50_twin_terrace_courtyard_residence",
        "name": "트윈 테라스 중정 저택",
        "enName": "10x8 Twin-Terrace Courtyard Residence",
        "description": "사암 코너 발코니와 청석 항아리 피니얼을 갖춘 좌우 쌍둥이 테라스 익랑이 2칸 전진해 햇살이 내려앉는 아담한 포석 중정과 아치 현관을 감싸는 저택.",
        "cat": "town",
        "interior": ["house"],
        "tags": _tags("중정저택", "저택", "민가", "주택", "트윈테라스", "발코니저택", "courtyard-residence", "twin-terrace", "villa", "house"),
        "width": 10,
        "height": 8,
        "stamps": b08,
        "doorEvents": [{"x": 4, "y": 4, "w": 2, "h": 2, "cavity": "cavity_arch_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"}],
    })

    # =========================================================================
    # 09. 10x9 Stepped Slate Bookshop & Reading Loft (`large`, `town`, `library`/`study`/`shop`)
    #     Forward-West 6w 2F Slate & Brick Bookshop (`x=0..5, y=1..8`) + Recessed-East 4w 2F Clerestory Loft (`x=6..9, y=0..7`)
    # =========================================================================
    b09 = [
        # Recessed-East 4w 2F Clerestory Reading Loft (`x=6..9, y=0..7`, baseline `y=7`)
        *_flat_parapet_deck(6, 0, 4, 2, slate_slabs),
        {"part": "c50_addon_brass_sundial_vane_2x2", "x": 7, "y": 0},
        *_slate_eave_span(6, 3, 4),
        _wall("clerestory", 6, 4, 4),
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
        {"part": "rd_win_clerestory_lantern_2w", "x": 7, "y": 4},
        _wall("basalt_p", 6, 6, 4),
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        {"part": "cf_win_basalt_2w", "x": 7, "y": 6},
        # Forward-West 6w 2F Slate & Brick Bookshop (`x=0..5, y=1..8`, baseline `y=8`!)
        *_flat_parapet_deck(0, 1, 6, 2, slate_slabs),
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 2},
        {"part": "c11_roof_chimney_flat_1x2", "x": 4, "y": 1},
        _wall("brick1f", 0, 4, 6),
        {"part": "tc_win_oriel_bay_2w", "x": 1, "y": 4},
        {"part": "tc_win_twin_post_lit_2w", "x": 3, "y": 4},
        *_slate_eave_span(0, 6, 6),
        {"part": "c39_addon_awning_cobalt_3x1", "x": 1, "y": 6},
        _wall("basalt_p", 0, 7, 6),
        {"part": "c17_sign_owl_book_1x1", "x": 0, "y": 7},
        {"part": "c02_win_book_display_2w", "x": 1, "y": 7},
        {"part": "cavity_single_1x2", "x": 3, "y": 7},
        {"part": "c02_sign_bookshop_1x1", "x": 4, "y": 7},
        {"part": "addon_lantern_lit", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c50_stepped_slate_bookshop_loft",
        "name": "단차 청석 서점·독서 다락",
        "enName": "10x9 Stepped Slate Bookshop & Reading Loft",
        "description": "코발트 차양과 고서 진열창·돌출 퇴창이 멋스러운 청석·적벽돌 서점 본채 옆으로 황동 해시계 풍향계가 솟은 고측창 독서 다락동이 한 칸 물러난 서점 겸 도서실.",
        "cat": "town",
        "interior": ["library", "study", "shop"],
        "tags": _tags("서점", "책방", "고서점", "도서관", "독서실", "서재", "bookshop", "library", "reading-loft", "study"),
        "width": 10,
        "height": 9,
        "stamps": b09,
        "doorEvents": [{"x": 3, "y": 7, "w": 1, "h": 2, "cavity": "cavity_single_1x2", "doorClosed": "door_oak_single_f0", "doorStrip": "door_oak_single_strip"}],
    })

    # =========================================================================
    # 10. 10x9 Rooftop-Pergola Craft Beer Bar (`large`, `town`, `tavern`)
    #     Recessed-West 4w 2F Copper Brewhouse (`x=0..3, y=0..7`) + Forward-East 6w 2F Pergola Beer Bar (`x=4..9, y=1..8`)
    # =========================================================================
    b10 = [
        # Recessed-West 4w 2F Copper-Kettle Brewhouse (`x=0..3, y=0..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 0, 4, 2, copper_slabs, parapet_style="brick"),
        {"part": "c04_chimney_smokestack_2x2", "x": 1, "y": 0},
        *_brick_frieze_span(0, 3, 4),
        _wall("brick1f", 0, 4, 4),
        {"part": "tc_win_leaded_tavern_2w", "x": 1, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
        _wall("plinth", 0, 6, 4),
        {"part": "c04_sign_brewery_1x1", "x": 1, "y": 6},
        {"part": "c03_addon_keg_rack_2x1", "x": 1, "y": 7},
        # Forward-East 6w 2F 026-Flagship Pergola Beer Deck & Tavern (`x=4..9, y=1..8`, baseline `y=8`!)
        *_flat_parapet_deck(4, 1, 6, 2, timber_slabs),
        {"part": "c41_roof_pergola_vines_3x2", "x": 4, "y": 1},
        {"part": "c13_roof_potted_herbs_2x1", "x": 7, "y": 2},
        *_slate_eave_span(4, 4, 6),
        _wall("timber2f", 4, 5, 6),
        {"part": "c03_win_warm_hearth_2w", "x": 4, "y": 5},
        {"part": "c15_addon_lantern_string_2x1", "x": 6, "y": 5},
        {"part": "c03_win_warm_hearth_2w", "x": 8, "y": 5},
        _wall("stone", 4, 7, 6),
        {"part": "tc_win_leaded_tavern_2w", "x": 4, "y": 7},
        {"part": "cavity_double_2x2", "x": 6, "y": 7},
        {"part": "c03_sign_mug_1x1", "x": 8, "y": 7},
        {"part": "c03_addon_lantern_post_1x2", "x": 9, "y": 7},
    ]
    buildings.append({
        "id": "c50_rooftop_pergola_craft_beer_bar",
        "name": "루프탑 페르골라 수제맥주 펍",
        "enName": "10x9 Rooftop-Pergola Craft Beer Bar",
        "description": "026 골드 벤치마크 계보를 잇는 널판 루프탑 덩굴 페르골라와 줄전구 반목조 주점 본관 옆으로, 동판 평지붕과 양조 굴뚝·오크통 선반을 갖춘 양조동이 맞물린 수제맥주 펍.",
        "cat": "town",
        "interior": ["tavern"],
        "tags": _tags("주점", "맥주집", "비어가든", "루프탑펍", "양조장", "026", "tavern", "craft-beer", "beer-garden", "pub"),
        "width": 10,
        "height": 9,
        "stamps": b10,
        "doorEvents": [{"x": 6, "y": 7, "w": 2, "h": 2, "cavity": "cavity_double_2x2", "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"}],
    })

    # =========================================================================
    # 11. 11x8 Harbourfront Flat-Roof Oyster Bistro (`large`, `harbour`, `tavern`/`shop`)
    #     3-Mass Harbour Silhouette: Forward-West 6w Umbrella Bistro (`x=0..5, y=2..7`)
    #     + Mid 3w 2F Sea-Salon (`x=6..8, y=0..6`) + East 2w Cold-Store Hoist (`x=9..10, y=1..6`)
    # =========================================================================
    b11 = [
        # Mid 3w 2F Whitewashed Sea-View Salon (`x=6..8, y=0..6`, baseline `y=6`)
        *_flat_parapet_deck(6, 0, 3, 2, whitewash_slabs, parapet_style="marble"),
        {"part": "c18_roof_sail_skylight_3x1", "x": 6, "y": 1},
        _wall("stucco", 6, 3, 3),
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
        {"part": "c18_win_blue_shutter_2w", "x": 6, "y": 3},
        _wall("granite_p", 6, 5, 3),
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
        {"part": "c06_win_porthole_1w", "x": 7, "y": 5},
        # East 2w Harbour Ice-House & Hoist Annex (`x=9..10, y=1..6`, baseline `y=6`)
        *_flat_parapet_deck(9, 1, 2, 2, stone_slabs),
        {"part": "c12_roof_cargo_hoist_2x2", "x": 9, "y": 1},
        *_slate_eave_span(9, 4, 2),
        _wall("granite_p", 9, 5, 2),
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 5},
        {"part": "c06_addon_fish_crates_2x1", "x": 9, "y": 6},
        # Forward-West 6w Coastal Oyster Bistro (`x=0..5, y=2..7`, baseline `y=7`!)
        *_flat_parapet_deck(0, 2, 6, 2, whitewash_slabs, parapet_style="marble"),
        {"part": "c41_roof_cafe_umbrellas_3x2", "x": 1, "y": 2},
        *_marble_eave_span(0, 5, 6),
        {"part": "c06_addon_market_awning_4x1", "x": 1, "y": 5},
        _wall("stucco", 0, 6, 6),
        {"part": "c18_addon_buoy_ropes_1x2", "x": 0, "y": 6},
        {"part": "c18_win_blue_shutter_2w", "x": 1, "y": 6},
        {"part": "cavity_double_2x2", "x": 3, "y": 6},
        {"part": "c06_sign_fish_1x1", "x": 5, "y": 6},
    ]
    buildings.append({
        "id": "c50_harbourfront_oyster_bistro",
        "name": "항구 평지붕 굴·해산물 비스트로",
        "enName": "11x8 Harbourfront Flat-Roof Oyster Bistro",
        "description": "해안 백회 벽체와 청색 덧문·루프탑 파라솔이 빛나는 전면 굴 비스트로 옆으로 2층 바다 전망 홀과 화물 도르래 어창 별채가 3단 비대칭 실루엣을 그리는 항구 식당.",
        "cat": "harbour",
        "interior": ["tavern", "shop"],
        "tags": _tags("항구식당", "굴비스트로", "해산물주점", "항구", "부두식당", "harbour-bistro", "oyster-bar", "seafood", "harbour"),
        "width": 11,
        "height": 8,
        "stamps": b11,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 2, "cavity": "cavity_double_2x2", "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"}],
    })

    # =========================================================================
    # 12. 11x9 Clerestory Textile Atelier (`large`, `town`, `workshop`/`shop`)
    #     Forward-West 5w 2F Dye-Terrace Boutique (`x=0..4, y=1..8`) + Recessed-East 6w 2F Clerestory Loom Hall (`x=5..10, y=0..7`)
    # =========================================================================
    b12 = [
        # Recessed-East 6w 2F Copper-Clerestory Weaving Hall (`x=5..10, y=0..7`, baseline `y=7`)
        *_flat_parapet_deck(5, 0, 6, 2, slate_slabs),
        {"part": "c50_crown_copper_clerestory_4x2", "x": 6, "y": 0},
        *_slate_eave_span(5, 3, 6),
        _wall("clerestory", 5, 4, 6),
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
        {"part": "rd_win_clerestory_lantern_2w", "x": 6, "y": 4},
        {"part": "tc_win_casement_day_1w", "x": 9, "y": 4},
        _wall("stone", 5, 6, 6),
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 6},
        {"part": "tc_win_twin_post_day_2w", "x": 6, "y": 6},
        {"part": "c16_addon_dye_vats_2x1", "x": 8, "y": 7},
        # Forward-West 5w 2F Tailor Boutique & Dye-Rack Roof (`x=0..4, y=1..8`, baseline `y=8`!)
        *_flat_parapet_deck(0, 1, 5, 2, sandstone_slabs, parapet_style="terracotta"),
        {"part": "c16_roof_dye_racks_2x2", "x": 1, "y": 1},
        *_sandstone_cornice_span(0, 4, 5),
        _wall("plaster2f", 0, 5, 5),
        {"part": "c50_win_sandstone_corner_balcony_2w", "x": 0, "y": 5},
        {"part": "tc_win_ajar_laundry_2w", "x": 3, "y": 5},
        _wall("plinth", 0, 7, 5),
        {"part": "c02_win_tailor_display_2w", "x": 0, "y": 7},
        {"part": "c02_sign_tailor_1x1", "x": 2, "y": 7},
        {"part": "cavity_single_1x2", "x": 3, "y": 7},
        {"part": "addon_lantern_lit", "x": 4, "y": 7},
    ]
    buildings.append({
        "id": "c50_clerestory_textile_atelier",
        "name": "고측창 직물·염색 아틀리에",
        "enName": "11x9 Clerestory Textile Atelier",
        "description": "옥상 염색 건조대와 양장 쇼윈도를 갖춘 전면 의상 부티크 뒤로, 동판 고측창 모니터에서 고른 북향 자연광이 쏟아지는 직조 공방동이 맞물린 직물·염색 아틀리에.",
        "cat": "town",
        "interior": ["workshop", "shop"],
        "tags": _tags("의상실", "양장점", "직물공방", "염색공방", "공방", "아틀리에", "textile-atelier", "tailor", "workshop", "weaver"),
        "width": 11,
        "height": 9,
        "stamps": b12,
        "doorEvents": [{"x": 3, "y": 7, "w": 1, "h": 2, "cavity": "cavity_single_1x2", "doorClosed": "door_oak_single_f0", "doorStrip": "door_oak_single_strip"}],
    })

    # =========================================================================
    # 13. 11x9 Dual-Door Stepped Townhouse Pair (2 doors! `medium` [49.5], `town`, `house`/`study`)
    #     Left Forward 6w Sandstone Townhouse (`x=0..5, y=1..8`, Door 1) + Right Recessed 5w Slate/Granite Townhouse (`x=6..10, y=0..7`, Door 2)
    # =========================================================================
    b13 = [
        # Right Recessed 5w Slate & Granite Townhouse B (`x=6..10, y=0..7`, baseline `y=7`, Door 2 at `(8,6)`)
        *_flat_parapet_deck(6, 0, 5, 2, slate_slabs),
        {"part": "c11_roof_skylight_2x1", "x": 7, "y": 1},
        {"part": "c11_roof_chimney_flat_1x2", "x": 9, "y": 0},
        {"part": "c50_finial_slate_parapet_urn_1x2", "x": 10, "y": 0},
        *_slate_eave_span(6, 3, 5),
        _wall("granite", 6, 4, 5),
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
        {"part": "cf_win_granite_2w", "x": 7, "y": 4},
        {"part": "tc_win_casement_day_1w", "x": 9, "y": 4},
        _wall("granite_p", 6, 6, 5),
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        {"part": "tc_win_casement_lit_1w", "x": 7, "y": 6},
        {"part": "cavity_single_1x2", "x": 8, "y": 6},
        {"part": "addon_lantern_lit", "x": 9, "y": 6},
        # Left Forward 6w Warm Sandstone Townhouse A (`x=0..5, y=1..8`, baseline `y=8`, Door 1 at `(3,7)`)
        *_flat_parapet_deck(0, 1, 6, 2, sandstone_slabs, parapet_style="terracotta"),
        {"part": "c50_roof_herb_pergola_trellis_3x2", "x": 1, "y": 1},
        *_sandstone_cornice_span(0, 4, 6),
        _wall("sandstone", 0, 5, 6),
        {"part": "c50_win_sandstone_corner_balcony_2w", "x": 1, "y": 5},
        {"part": "cf_win_sandstone_2w", "x": 4, "y": 5},
        _wall("sandstone_p", 0, 7, 6),
        {"part": "cf_win_sandstone_2w", "x": 1, "y": 7},
        {"part": "cavity_single_1x2", "x": 3, "y": 7},
        {"part": "c01_sign_home_wreath_1x1", "x": 4, "y": 7},
        {"part": "c01_addon_mailbox_bench_1x2", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c50_dual_door_stepped_townhouse_pair",
        "name": "복식 출입구 단차 타운하우스 쌍",
        "enName": "11x9 Dual-Door Stepped Townhouse Pair",
        "description": "사암 발코니·허브 페르골라를 갖춘 좌측 전면 타운하우스와 청석 천창·화강암 벽체로 한 칸 물러나 솟은 우측 타운하우스가 각자의 현관문을 가진 단차 연립 주택 쌍.",
        "cat": "town",
        "interior": ["house", "study"],
        "tags": _tags("타운하우스", "연립주택", "쌍둥이주택", "민가", "복식출입구", "townhouse", "duplex", "rowhouse", "dual-door", "house"),
        "width": 11,
        "height": 9,
        "stamps": b13,
        "doorEvents": [
            {"x": 3, "y": 7, "w": 1, "h": 2, "cavity": "cavity_single_1x2", "doorClosed": "door_oak_single_f0", "doorStrip": "door_oak_single_strip"},
            {"x": 8, "y": 6, "w": 1, "h": 2, "cavity": "cavity_single_1x2", "doorClosed": "door_oak_single_f0", "doorStrip": "door_oak_single_strip"},
        ],
    })

    # =========================================================================
    # 14. 12x9 Sunlit U-Courtyard Sandstone Villa (`large`, `town`, `house`/`great_hall`)
    #     Zero-overhang U-Villa: Central 6w Hall (`x=3..8, y=0..6`, door `dy=6`) + Asymmetric Wings (`x=0..2, y=3..8` & `x=9..11, y=2..8`)
    # =========================================================================
    b14 = [
        # Recessed Central 6w Copper-Clerestory Sandstone Hall (`x=3..8, y=0..6` — strictly `x=3..8`!)
        *_flat_parapet_deck(3, 0, 6, 2, sandstone_slabs, parapet_style="terracotta"),
        {"part": "c50_crown_copper_clerestory_4x2", "x": 4, "y": 0},
        _wall("sandstone", 3, 3, 6),
        {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 3},
        {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 3},
        {"part": "c08_win_french_balcony_2w", "x": 5, "y": 3},
        _wall("sandstone_p", 3, 5, 6),
        {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 5},
        {"part": "addon_lantern_lit", "x": 4, "y": 5},
        {"part": "cavity_arch_2x2", "x": 5, "y": 5},
        {"part": "addon_lantern_lit", "x": 7, "y": 5},
        # Walkable Sunlit Sandstone U-Courtyard (`x=3..8, y=7..8`, central lane `x=5..6` clear!)
        *[
            {"part": "c41_slab_sandstone_1x1" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mA", "x": cx, "y": cy}
            for cy in (7, 8)
            for cx in range(3, 9)
        ],
        {"part": "c41_addon_courtyard_fountain_2x2", "x": 3, "y": 7},
        {"part": "c20_roof_cypress_urn_1x2", "x": 8, "y": 7},
        # Forward-West 3w Balcony Wing (`x=0..2, y=3..8`, +2 tiles south!)
        *_flat_parapet_deck(0, 3, 3, 2, sandstone_slabs, parapet_style="terracotta"),
        {"part": "c20_roof_cypress_urn_1x2", "x": 1, "y": 3},
        *_sandstone_cornice_span(0, 6, 3),
        _wall("sandstone_p", 0, 7, 3),
        {"part": "c50_win_sandstone_corner_balcony_2w", "x": 0, "y": 7},
        # Forward-East 3w Stepped Sundial Wing (`x=9..11, y=2..8`, 1 tile taller + 43px deep deck!)
        *_flat_parapet_deck(9, 2, 3, 3, sandstone_slabs, parapet_style="terracotta"),
        {"part": "c50_addon_brass_sundial_vane_2x2", "x": 9, "y": 2},
        *_sandstone_cornice_span(9, 6, 3),
        _wall("sandstone_p", 9, 7, 3),
        {"part": "cf_win_sandstone_2w", "x": 10, "y": 7},
    ]
    buildings.append({
        "id": "c50_sunlit_u_courtyard_sandstone_villa",
        "name": "햇살 U자 중정 사암 대저택",
        "enName": "12x9 Sunlit U-Courtyard Sandstone Villa",
        "description": "동판 고측창 모니터를 인 사암 본관 앞으로 코너 발코니 서익과 해시계 전망 동익이 비대칭으로 2칸 전진해 분수 U자 중정을 품은 사암 대저택.",
        "cat": "town",
        "interior": ["house", "great_hall"],
        "tags": _tags("사암별장", "대저택", "중정저택", "분수중정", "귀족저택", "sandstone-villa", "u-courtyard", "mansion", "villa"),
        "width": 12,
        "height": 9,
        "stamps": b14,
        "doorEvents": [{"x": 5, "y": 5, "w": 2, "h": 2, "cavity": "cavity_arch_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"}],
    })

    # =========================================================================
    # 15. 12x9 Stepped Civic Registry Office (`large`, `castle`, `guard_room`/`library`/`study`)
    #     Asymmetric Civic Wings: West 4w Guard Vault (`x=0..3, y=2..7`) + Forward 4w Clock Portico (`x=4..7, y=1..8`)
    #     + Tall East 4w Archive Wing (`x=8..11, y=0..7`)
    # =========================================================================
    b15 = [
        # Recessed-West 4w Basalt Guard & Seal Vault (`x=0..3, y=2..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 2, 4, 2, basalt_slabs),
        {"part": "c21_roof_flagpole_1x2", "x": 1, "y": 2},
        *_slate_eave_span(0, 5, 4),
        _wall("granite_p", 0, 6, 4),
        {"part": "c09_sign_guard_crest_1x1", "x": 0, "y": 6},
        {"part": "cf_win_granite_2w", "x": 1, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
        # Recessed-East 4w 2F Tall Granite Archive Wing (`x=8..11, y=0..7`, baseline `y=7`)
        *_flat_parapet_deck(8, 0, 4, 2, slate_slabs),
        {"part": "c11_roof_skylight_2x1", "x": 9, "y": 1},
        {"part": "c50_finial_slate_parapet_urn_1x2", "x": 11, "y": 0},
        *_slate_eave_span(8, 3, 4),
        _wall("granite", 8, 4, 4),
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
        {"part": "cg_win_civic_council_2w", "x": 9, "y": 4},
        _wall("granite_p", 8, 6, 4),
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
        {"part": "cf_win_granite_2w", "x": 9, "y": 6},
        # Forward-Projecting (+1 tile south!) 4w Civic Registry Clock Portico (`x=4..7, y=1..8`, baseline `y=8`)
        *_flat_parapet_deck(4, 1, 4, 2, stone_slabs, parapet_style="marble"),
        {"part": "c19_roof_civic_clock_2x2", "x": 5, "y": 1},
        *_marble_eave_span(4, 4, 4),
        _wall("stone", 4, 5, 4),
        {"part": "c09_banner_shield_1x2", "x": 4, "y": 5},
        {"part": "cg_win_civic_council_2w", "x": 5, "y": 5},
        {"part": "c09_banner_shield_1x2", "x": 7, "y": 5},
        _wall("plinth", 4, 7, 4),
        {"part": "c19_sign_scales_law_1x1", "x": 4, "y": 7},
        {"part": "cavity_double_2x2", "x": 5, "y": 7},
        {"part": "addon_lantern_lit", "x": 7, "y": 7},
    ]
    buildings.append({
        "id": "c50_stepped_civic_registry_office",
        "name": "단차 시정 등기·문서관",
        "enName": "12x9 Stepped Civic Registry Office",
        "description": "시정 시계탑과 정의의 저울 문장을 단 전진 현관동 좌우로 낮은 현무암 금고·경비동과 높은 화강암 등기 문서고동이 비대칭 단차를 이루는 시정 등기관.",
        "cat": "castle",
        "interior": ["guard_room", "library", "study"],
        "tags": _tags("등기소", "문서관", "시청", "관청", "경비실", "기록보관소", "civic-registry", "archive", "guard-room", "town-office"),
        "width": 12,
        "height": 9,
        "stamps": b15,
        "doorEvents": [{"x": 5, "y": 7, "w": 2, "h": 2, "cavity": "cavity_double_2x2", "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"}],
    })

    # =========================================================================
    # 16. 12x10 Quiet Flat-Roof Cloister Sanctuary (`large`, `castle`, `chapel`/`study`)
    #     L-Cloister + Forecourt Plaza: Recessed-West 7w Marble Nave (`x=0..6, y=0..7`, door `dy=7`)
    #     + Marble Forecourt (`x=0..6, y=8..9`) + Forward-East 5w Cloister Wing (`x=7..11, y=2..9`)
    # =========================================================================
    b16 = [
        # Recessed-West 7w 2F Marble Sanctuary Nave (`x=0..6, y=0..7`, baseline `y=7`, door at `(3,6)`)
        *_flat_parapet_deck(0, 0, 7, 2, marble_slabs, parapet_style="marble"),
        {"part": "c50_finial_slate_parapet_urn_1x2", "x": 0, "y": 0},
        {"part": "c19_roof_bell_arch_2x2", "x": 3, "y": 0},
        {"part": "c19_roof_temple_brazier_1x2", "x": 6, "y": 0},
        *_marble_eave_span(0, 3, 7),
        _wall("nave2f", 0, 4, 7),
        {"part": "sl_win_lancet_stained", "x": 1, "y": 4},
        {"part": "cc_win_rose_chapel_2w", "x": 3, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 6, "y": 4},
        _wall("nave1f", 0, 6, 7),
        {"part": "cc_win_abbey_arch_2w", "x": 1, "y": 6},
        {"part": "rm_cavity_marble_2x2", "x": 3, "y": 6},
        {"part": "c19_sign_hearth_cross_1x1", "x": 5, "y": 6},
        {"part": "addon_lantern_lit", "x": 6, "y": 6},
        # Walkable Marble Sanctuary Forecourt (`x=0..6, y=8..9`, `x=3..4` entrance lane open!)
        *[
            {"part": "c15_slab_marble_1x1" if (cx + cy) % 2 == 0 else "c19_slab_marble_coffer_1x1", "x": cx, "y": cy}
            for cy in (8, 9)
            for cx in range(0, 7)
        ],
        {"part": "c41_addon_courtyard_fountain_2x2", "x": 0, "y": 8},
        {"part": "c07_addon_marble_urns_1x2", "x": 5, "y": 8},
        {"part": "c20_roof_cypress_urn_1x2", "x": 6, "y": 8},
        # Forward-East 5w 2F Herb-Cloister Scriptorium Wing (`x=7..11, y=2..9`, +2 tiles south!)
        *_flat_parapet_deck(7, 2, 5, 2, marble_slabs, parapet_style="marble"),
        {"part": "c50_roof_herb_pergola_trellis_3x2", "x": 8, "y": 2},
        *_marble_eave_span(7, 5, 5),
        _wall("nave2f", 7, 6, 5),
        {"part": "cc_win_abbey_twin_2w", "x": 8, "y": 6},
        {"part": "sl_win_balustrade_1w", "x": 10, "y": 6},
        _wall("nave1f", 7, 8, 5),
        {"part": "sl_win_lancet_stained", "x": 8, "y": 8},
        {"part": "c17_addon_marble_statue_1x2", "x": 10, "y": 8},
    ]
    buildings.append({
        "id": "c50_quiet_flatroof_cloister_sanctuary",
        "name": "고요한 평지붕 회랑 성소",
        "enName": "12x10 Quiet Flat-Roof Cloister Sanctuary",
        "description": "평지붕 종탑과 장미창이 경건한 서측 대리석 본당 앞에 분수 전정을 두고, 동측으로 약초 페르골라 필사 회랑동이 2칸 전진한 L자 수도 성소.",
        "cat": "castle",
        "interior": ["chapel", "study"],
        "tags": _tags("성소", "예배당", "수도원", "회랑", "성당", "명상원", "cloister", "sanctuary", "chapel", "abbey"),
        "width": 12,
        "height": 10,
        "stamps": b16,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 2, "cavity": "rm_cavity_marble_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"}],
    })

    # =========================================================================
    # 17. 13x9 Terrace-Deck Merchant Exchange (`large`, `harbour`, `great_hall`/`shop`)
    #     3-Height Harbour Exchange: West 4w Ledger Wing (`x=0..3, y=1..7`) + Forward 5w Copper-Clerestory Hall (`x=4..8, y=0..8`)
    #     + East 4w Cargo Terrace Wing (`x=9..12, y=2..7`)
    # =========================================================================
    b17 = [
        # Recessed-West 4w 2F Maritime Ledger Wing (`x=0..3, y=1..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 1, 4, 2, copper_slabs),
        {"part": "c50_finial_slate_parapet_urn_1x2", "x": 0, "y": 1},
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 2},
        _wall("stone", 0, 4, 4),
        {"part": "tc2_win_guild_arch_2w", "x": 1, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
        _wall("granite_p", 0, 6, 4),
        {"part": "tc2_win_guild_arch_2w", "x": 1, "y": 6},
        # Recessed-East 4w 1F Harbour Cargo-Hoist Deck Wing (`x=9..12, y=2..7`, baseline `y=7`)
        *_flat_parapet_deck(9, 2, 4, 2, timber_slabs),
        {"part": "c12_roof_cargo_hoist_2x2", "x": 10, "y": 2},
        *_slate_eave_span(9, 5, 4),
        _wall("granite_p", 9, 6, 4),
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},
        {"part": "c06_win_porthole_1w", "x": 9, "y": 6},
        {"part": "c23_sign_toll_scale_1x1", "x": 12, "y": 6},
        {"part": "c06_addon_anchor_ropes_2x1", "x": 10, "y": 7},
        # Forward-Central (+1 tile south!) 5w Copper-Monitor Exchange Hall (`x=4..8, y=0..8`, baseline `y=8`)
        *_flat_parapet_deck(4, 0, 5, 2, copper_slabs),
        {"part": "c50_crown_copper_clerestory_4x2", "x": 4, "y": 0},
        *_sandstone_cornice_span(4, 3, 5),
        _wall("stone", 4, 4, 5),
        {"part": "tc2_banner_guild_1x2", "x": 4, "y": 4},
        {"part": "cg_win_civic_council_2w", "x": 5, "y": 4},
        {"part": "tc2_banner_guild_1x2", "x": 8, "y": 4},
        *_stone_band_span(4, 6, 5),
        {"part": "c41_addon_stained_transom_2x1", "x": 5, "y": 6},
        {"part": "c07_sign_bank_coins_1x1", "x": 8, "y": 6},
        _wall("granite_p", 4, 7, 5),
        {"part": "ge_portico_col_1x2", "x": 4, "y": 7},
        {"part": "cavity_double_2x2", "x": 5, "y": 7},
        {"part": "ge_portico_col_1x2", "x": 7, "y": 7},
        {"part": "addon_lantern_lit", "x": 8, "y": 7},
    ]
    buildings.append({
        "id": "c50_terrace_deck_merchant_exchange",
        "name": "테라스 데크 해상 상인 거래소",
        "enName": "13x9 Terrace-Deck Merchant Exchange",
        "description": "동판 고측창 모니터와 스테인드글라스 팬라이트를 인 전진 거래 본관 양옆으로 2층 원장실 서익과 널판 데크 화물 도르래 동익이 3단 고저차를 이루는 해상 상인 거래소.",
        "cat": "harbour",
        "interior": ["great_hall", "shop"],
        "tags": _tags("거래소", "상인회관", "해상교역소", "항구길드", "환전소", "merchant-exchange", "harbour-trade", "guildhall", "exchange"),
        "width": 13,
        "height": 9,
        "stamps": b17,
        "doorEvents": [{"x": 5, "y": 7, "w": 2, "h": 2, "cavity": "cavity_double_2x2", "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"}],
    })

    # =========================================================================
    # 18. 13x10 Asymmetric 3-Tier Scholars' Observatory (`large`, `town`, `library`/`study`)
    #     Diagonal 3-Step Stair: Tier 1 West (`x=0..4, y=3..9`) -> Tier 2 Mid (`x=5..8, y=1..8`) -> Tier 3 East (`x=9..12, y=0..7`)
    # =========================================================================
    b18 = [
        # Tier 3 East 4w Tall Brass-Telescope Observatory (`x=9..12, y=0..7`, baseline `y=7`)
        *_flat_parapet_deck(9, 0, 4, 2, copper_slabs),
        {"part": "c17_roof_brass_telescope_2x2", "x": 10, "y": 0},
        *_slate_eave_span(9, 3, 4),
        _wall("clerestory", 9, 4, 4),
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 4},
        {"part": "c36_win_crescent_diviner_2w", "x": 10, "y": 4},
        _wall("plinth", 9, 6, 4),
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},
        {"part": "sl_win_ashlar_lit_2w", "x": 10, "y": 6},
        # Tier 2 Mid-Center 4w 2F Star-Chart Library (`x=5..8, y=1..8`, baseline `y=8`)
        *_flat_parapet_deck(5, 1, 4, 2, sandstone_slabs, parapet_style="marble"),
        {"part": "c11_roof_skylight_2x1", "x": 6, "y": 2},
        _wall("stone", 5, 4, 4),
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
        {"part": "c36_win_starchart_stained_2w", "x": 6, "y": 4},
        *_sandstone_cornice_span(5, 6, 4),
        _wall("plinth", 5, 7, 4),
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 7},
        {"part": "tc_win_twin_post_lit_2w", "x": 6, "y": 7},
        # Tier 1 Forward-West 5w Sundial Deck & Lecture Hall (`x=0..4, y=3..9`, baseline `y=9`, 43px deck!)
        *_flat_parapet_deck(0, 3, 5, 3, slate_slabs),
        {"part": "c50_addon_brass_sundial_vane_2x2", "x": 1, "y": 3},
        {"part": "c17_roof_orrery_globe_2x2", "x": 3, "y": 4},
        *_sandstone_cornice_span(0, 7, 5),
        _wall("stone", 0, 8, 5),
        {"part": "c02_win_book_display_2w", "x": 0, "y": 8},
        {"part": "cavity_arch_2x2", "x": 2, "y": 8},
        {"part": "c17_sign_owl_book_1x1", "x": 4, "y": 8},
    ]
    buildings.append({
        "id": "c50_asymmetric_scholars_observatory",
        "name": "비대칭 3단 학자 천문관",
        "enName": "13x10 Asymmetric 3-Tier Scholars' Observatory",
        "description": "황동 해시계·혼천의 데크 강당에서 성도(星圖) 서고를 거쳐 황동 망원경 관측탑까지 지붕과 기단선이 3단 계단형으로 상승하는 비대칭 학자 천문관.",
        "cat": "town",
        "interior": ["library", "study"],
        "tags": _tags("천문대", "천문관", "학술원", "도서관", "관측소", "3단건축", "observatory", "astronomy", "scholars-hall", "library"),
        "width": 13,
        "height": 10,
        "stamps": b18,
        "doorEvents": [{"x": 2, "y": 8, "w": 2, "h": 2, "cavity": "cavity_arch_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"}],
    })

    # =========================================================================
    # 19. 14x10 Grand Flagship Rooftop-Umbrella Inn (`large`, `harbour`, `inn`/`tavern`) — Featured GIF!
    #     3-Mass Flagship 026-Inn: Forward-West 8w Umbrella & Pergola Terrace Wing (`x=0..7, y=2..9`)
    #     + Mid 3w 2F Suites (`x=8..10, y=1..8`) + East 3w 3F Harbour Penthouse (`x=11..13, y=0..8`)
    # =========================================================================
    b19 = [
        # East 3w 3F Harbour Penthouse Watch-Suite (`x=11..13, y=0..8`, baseline `y=8`)
        *_flat_parapet_deck(11, 0, 3, 2, copper_slabs),
        {"part": "c50_finial_slate_parapet_urn_1x2", "x": 13, "y": 0},
        _wall("clerestory", 11, 3, 3),
        {"part": "tc_win_casement_lit_1w", "x": 12, "y": 3},
        _wall("stone", 11, 5, 3),
        {"part": "c18_win_blue_shutter_2w", "x": 11, "y": 5},
        _wall("plinth", 11, 7, 3),
        {"part": "c03_win_warm_hearth_2w", "x": 11, "y": 7},
        # Mid 3w 2F Slate-Roof Harbour Suites (`x=8..10, y=1..8`, baseline `y=8`)
        *_flat_parapet_deck(8, 1, 3, 2, slate_slabs),
        {"part": "c11_roof_chimney_flat_1x2", "x": 9, "y": 1},
        *_slate_eave_span(8, 4, 3),
        _wall("stone", 8, 5, 3),
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 10, "y": 4},
        {"part": "tc_win_casement_lit_2w", "x": 9, "y": 5},
        _wall("plinth", 8, 7, 3),
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 7},
        {"part": "tc_win_leaded_tavern_2w", "x": 9, "y": 7},
        # Forward-West 8w Grand Umbrella & Herb-Pergola Flagship Inn (`x=0..7, y=2..9`, baseline `y=9`!)
        *_flat_parapet_deck(0, 2, 8, 2, cobble_slabs),
        {"part": "c41_roof_cafe_umbrellas_3x2", "x": 1, "y": 2},
        {"part": "c50_roof_herb_pergola_trellis_3x2", "x": 4, "y": 2},
        *_sandstone_cornice_span(0, 5, 8),
        _wall("timber2f", 0, 6, 8),
        {"part": "c50_win_sandstone_corner_balcony_2w", "x": 1, "y": 6},
        {"part": "c15_addon_lantern_string_2x1", "x": 3, "y": 6},
        {"part": "tc_win_flowerbox_lit_2w", "x": 5, "y": 6},
        {"part": "c03_sign_inn_bed_1x1", "x": 7, "y": 6},
        _wall("plinth", 0, 8, 8),
        {"part": "c50_addon_recessed_cafe_bench_3x2", "x": 0, "y": 8},
        {"part": "cavity_double_2x2", "x": 3, "y": 8},
        {"part": "c03_win_warm_hearth_2w", "x": 5, "y": 8},
        {"part": "c03_addon_lantern_post_1x2", "x": 7, "y": 8},
    ]
    buildings.append({
        "id": "c50_grand_rooftop_umbrella_inn",
        "name": "그랜드 플래그십 루프탑 파라솔 대여관",
        "enName": "14x10 Grand Flagship Rooftop-Umbrella Inn",
        "description": "줄무늬 루프탑 파라솔과 허브 화단 페르골라·매립형 원목 벤치를 갖춘 본관 옆으로 2층 객실동과 3층 동판 펜트하우스 전망동이 3단 파노라마를 펼치는 항구 대여관.",
        "cat": "harbour",
        "interior": ["inn", "tavern"],
        "tags": _tags("대여관", "여관", "루프탑여관", "파라솔테라스", "항구여관", "주점", "grand-inn", "rooftop-inn", "umbrella-terrace", "inn"),
        "width": 14,
        "height": 10,
        "stamps": b19,
        "doorEvents": [{"x": 3, "y": 8, "w": 2, "h": 2, "cavity": "cavity_double_2x2", "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"}],
    })

    # =========================================================================
    # 20. 15x10 Beodeul Modern-Classic Civic Plaza Hall (`xlarge` [150], `town`, `great_hall`/`library`/`guard_room`)
    #     Monumental Asymmetric Civic Plaza: West 3w Balcony Annex (`x=0..2, y=2..8`)
    #     + Projecting 6w Copper-Clerestory Civic Hall (`x=3..8, y=0..9`, 43px marble deck!)
    #     + Recessed East 6w Sundial Library Wing (`x=9..14, y=1..7`) + Paved Fountain Plaza (`x=9..14, y=8..9`)
    # =========================================================================
    b20 = [
        # Recessed-West 3w 2F Council Balcony Annex (`x=0..2, y=2..8`, baseline `y=8`)
        *_flat_parapet_deck(0, 2, 3, 2, slate_slabs),
        {"part": "c21_roof_flagpole_1x2", "x": 1, "y": 2},
        _wall("stone", 0, 5, 3),
        {"part": "c50_win_sandstone_corner_balcony_2w", "x": 0, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},
        _wall("plinth", 0, 7, 3),
        {"part": "sl_win_ashlar_lit_2w", "x": 0, "y": 7},
        # Recessed-East 6w 2F Sundial Civic Library Wing (`x=9..14, y=1..7`, baseline `y=7`)
        *_flat_parapet_deck(9, 1, 6, 2, sandstone_slabs, parapet_style="marble"),
        {"part": "c50_addon_brass_sundial_vane_2x2", "x": 10, "y": 1},
        {"part": "c11_roof_skylight_2x1", "x": 12, "y": 2},
        _wall("stone", 9, 4, 6),
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 4},
        {"part": "cg_win_civic_council_2w", "x": 10, "y": 4},
        {"part": "sl_win_balustrade_1w", "x": 13, "y": 4},
        _wall("plinth", 9, 6, 6),
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},
        {"part": "tc2_win_guild_arch_2w", "x": 10, "y": 6},
        {"part": "tc2_win_guild_arch_2w", "x": 13, "y": 6},
        # Sunlit Paved Civic Fountain Plaza in front of East Wing (`x=9..14, y=8..9`)
        *[
            {"part": "c15_slab_marble_1x1" if (cx + cy) % 2 == 0 else "c41_slab_sandstone_1x1", "x": cx, "y": cy}
            for cy in (8, 9)
            for cx in range(9, 15)
        ],
        {"part": "c41_addon_courtyard_fountain_2x2", "x": 10, "y": 8},
        {"part": "c07_addon_notice_board_2x1", "x": 12, "y": 8},
        {"part": "c03_addon_lantern_post_1x2", "x": 14, "y": 8},
        # Projecting Central-West 6w Grand Civic Colonnade Hall (`x=3..8, y=0..9`, baseline `y=9`!)
        *_flat_parapet_deck(3, 0, 6, 3, marble_slabs, parapet_style="marble"),
        {"part": "c50_finial_slate_parapet_urn_1x2", "x": 3, "y": 0},
        {"part": "c50_crown_copper_clerestory_4x2", "x": 4, "y": 0},
        {"part": "c50_finial_slate_parapet_urn_1x2", "x": 8, "y": 0},
        *_marble_eave_span(3, 4, 6),
        _wall("stone", 3, 5, 6),
        {"part": "c20_banner_royal_1x2", "x": 3, "y": 5},
        {"part": "cg_win_civic_council_2w", "x": 5, "y": 5},
        {"part": "c20_banner_royal_1x2", "x": 8, "y": 5},
        *_sandstone_cornice_span(3, 7, 6),
        {"part": "c41_addon_stained_transom_2x1", "x": 5, "y": 7},
        _wall("plinth", 3, 8, 6),
        {"part": "c07_sign_guild_crest_1x1", "x": 3, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 4, "y": 8},
        {"part": "rm_cavity_marble_2x2", "x": 5, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 7, "y": 8},
        {"part": "addon_lantern_lit", "x": 8, "y": 8},
    ]
    buildings.append({
        "id": "c50_beodeul_modern_classic_civic_hall",
        "name": "버들 모던클래식 시민 광장 회관",
        "enName": "15x10 Beodeul Modern-Classic Civic Plaza Hall",
        "description": "깊은 대리석 평지붕과 동판 고측창 모니터·열주 포티코가 전방으로 당당히 돌출한 본관 좌우로 코너 발코니 서익과 해시계 시민 도서관·분수 광장 동익이 어우러진 15x10 시민 회관.",
        "cat": "town",
        "interior": ["great_hall", "library", "guard_room"],
        "tags": _tags("시민회관", "시청", "광장회관", "대연회장", "의회당", "도서관", "civic-hall", "city-hall", "plaza-hall", "great-hall"),
        "width": 15,
        "height": 10,
        "stamps": b20,
        "doorEvents": [{"x": 5, "y": 8, "w": 2, "h": 2, "cavity": "rm_cavity_marble_2x2", "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"}],
    })

    return buildings


def _verify_anti_prosecutor_invariants(buildings: list[dict[str, Any]], lib: UnifiedPartLibrary) -> None:
    """Enforce zero overhanging parapets, non-flat baselines, and full role/cat/tier coverage."""
    from building_gen.combinator import LayeredTileAtlas

    assert len(buildings) == 20, f"Expected 20 buildings, got {len(buildings)}"
    seen_ids: set[str] = set()
    all_interiors: set[str] = set()
    all_cats: set[str] = set()

    atlas = LayeredTileAtlas()
    for b in buildings:
        bid = b["id"]
        assert bid.startswith("c50_") and bid not in seen_ids, f"Duplicate/bad id {bid}"
        seen_ids.add(bid)
        all_cats.add(b["cat"])
        all_interiors.update(b["interior"])

        res = lib.compile_building(b, atlas, render_images=True)
        arr = np.asarray(res["closedImage"])
        h_px, w_px, _ = arr.shape
        # Check every pixel column: once opaque structural pixels begin at top_y, there must be NO
        # floating midair parapet island detached above empty grass (`alpha == 0` at bottom of mass)!
        col_bot_ys: list[int] = []
        for x in range(w_px):
            ys = np.where(arr[:, x, 3] == 255)[0]
            assert len(ys) > 0, f"{bid}: completely empty pixel column x={x}"
            # Verify zero overhanging parapets over empty air (any midair void >4px, or ANY void >1px in lower body)
            gaps = np.diff(ys)
            if len(gaps) > 0:
                for gi, gp in enumerate(gaps):
                    if gp > 1:
                        y_gap_start = int(ys[gi])
                        # Only small <=4px open-air gaps under rooftop flag/pergola/chimney rims near top coping allowed
                        assert gp <= 4 and y_gap_start < h_px // 2, (
                            f"{bid}: midair overhang / vertical void at px x={x} (tile x={x//16}), "
                            f"y={y_gap_start}..{y_gap_start+int(gp)} (gap={int(gp)}px)!"
                        )
            col_bot_ys.append(int(ys.max()))

        # Verify SD1 stepped baseline OR stepped U-courtyard / plaza massing
        tile_bots = {col_bot_ys[tx * 16 + 8] // 16 for tx in range(b["width"])}
        has_courtyard = any(
            int(d["y"]) + int(d["h"]) - 1 < int(b["height"]) - 1 for d in (b.get("doorEvents") or [])
        ) or ("fountain" in " ".join(st.get("part", "") for st in b["stamps"]))
        assert len(tile_bots) >= 2 or has_courtyard, f"{bid}: flat non-stepped baseline {tile_bots}"

    required_interiors = {
        "house", "shop", "inn", "tavern", "library", "study",
        "bakery", "apothecary", "workshop", "great_hall", "chapel", "guard_room",
    }
    missing_int = required_interiors - all_interiors
    assert not missing_int, f"Missing canonical interior kinds: {missing_int}"
    assert all_cats == {"town", "harbour", "castle"}, f"Missing categories: {all_cats}"


def main() -> None:
    new_parts = author_c50_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_20_flagship_buildings()
    _verify_anti_prosecutor_invariants(buildings, lib)
    pack_doc = emit_pack_outputs(
        "cat50_flatroof_modern026_20",
        "026-계보 모던 평지붕·단차 플래그십 20종",
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=18,
    )
    tiers = [f"{b['id']}={b['tier']}({b['width']}x{b['height']},{b['cat']})" for b in pack_doc["buildings"]]
    print(
        f"[cat50_flatroof_modern026_20] OK: new_parts={len(new_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}\n  "
        + "\n  ".join(tiers)
    )


if __name__ == "__main__":
    main()
