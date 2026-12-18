#!/usr/bin/env python3
"""Category 22 (`cat22_flatroof_rural_ruins` — 평지붕 농촌·초원지붕·폐가·유적 10종) Builder.

Built strictly to the `building-gen-v2` 2-Layer Modular Architecture & Spatial Depth Laws (`SD1`–`SD5`):
- Part A: Authors 9 new rural, turf-sod, grain-drying, riverside & ruin flat-roof parts (`c22_*`)
  locked to the 91-color `beodeul-city.json` palette (`pv=0`, `av=0`, `#000000=0px`).
- Part B: Assembles 10 dramatically diverse rural, green-roof, adobe, riverside, ruined & crypt
  stepped flat-roof buildings (`cat: "town"`), each with mandatory `±1` tile depth offsets (`SD1`),
  vertical AO step seams, unified roof/material cohesion (`SD2`), 3/4 volume (`SD3`–`SD4`), and
  zero opening overlaps (`SD5`).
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

OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100/cat22_flatroof_rural_ruins"
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-Color Beodeul City Palette Tokens (`beodeul-city.json`, zero #000000)
# =============================================================================
# Deep shadows & weathered iron/charcoal
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#595b58")
I4 = pal_color("#777579")
I5 = pal_color("#797a84")
I6 = pal_color("#929391")
I7 = pal_color("#a8aaa7")
I8 = pal_color("#c4c6c3")

# Dressed Limestone / Ashlar / Plaster ramp
S_EARTH = pal_color("#867972")
S_WARM0 = pal_color("#9a8c81")
S_WARM1 = pal_color("#b1a094")
S_PLAST = pal_color("#c8b5a8")
S_LIME = pal_color("#d9d2be")
S_CREAM = pal_color("#dee0dd")
S_IVORY = pal_color("#ebd5c5")
S_WHT = pal_color("#f7fdff")

#Lush Nordic Turf / Meadow Sod / Moss ramp
G0 = pal_color("#3f723e")
G1 = pal_color("#618c3b")
G2 = pal_color("#6e9943")
G3 = pal_color("#729c44")
G4 = pal_color("#7aa34b")
G5 = pal_color("#84ab52")
G6 = pal_color("#8bb14e")
TEAL_SHD = pal_color("#374243")

# Wildflower accents (buttercup gold, daisy white, clover blush, bluebell)
FL_GOLD = pal_color("#fbc10d")
FL_PALE = pal_color("#f0df97")
FL_ROSE = pal_color("#e8d2d2")
FL_BLUSH = pal_color("#c4b1b1")
FL_BLUE = pal_color("#cbc6e5")

# Oak / Timber / Straw / Harvested Grain ramp
W0 = pal_color("#22150c")
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#653f23")
W5 = pal_color("#744c2a")
W6 = pal_color("#885a26")
W7 = pal_color("#ae6930")
W8 = pal_color("#c69250")
HAY_OLIVE = pal_color("#694b05")

# Terracotta / Brick / Rope-Wrap accents
R_DK = pal_color("#6b2c2b")
R_MD = pal_color("#8a3837")
R_RUST = pal_color("#9b5d2b")
R_TERR = pal_color("#ba7033")

COMMON_FLATROOF_TAGS = [
    "버들항",
    "평지붕",
    "단차",
    "파라펫",
    "공간감",
    "beodeul",
    "flatroof",
    "flat-roof",
    "stepped-roof",
]


class GridCanvas:
    """Deterministic 16px-grid RGBA pixel canvas with opaque/overlay guards."""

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
        assert bool((self.arr[:, :, 3] == 255).all()), "Base slab/eave tile must be 100% opaque"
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
# PART A — AUTHOR 9 NEW RURAL / GREEN-ROOF / RUIN FLAT-ROOF PARTS (`c22_*`)
# =============================================================================


def _make_slab_turf_green(*, variant_b: bool) -> Image.Image:
    """`1x1` (`16x16`) Lush Nordic/storybook meadow grass & wildflower sod flat-roof slab."""
    cv = GridCanvas(1, 1)
    # Organic layered grass-sod base with subtle turf-clump waves (never noisy TV static!)
    for y in range(16):
        for x in range(16):
            sx = (x + (5 if variant_b else 0)) % 16
            sy = (y + (3 if variant_b else 0)) % 16
            wave = (sx * 3 + sy * 5 + (sx // 4) * 2) % 9
            if wave in (0, 1):
                col = G2
            elif wave in (2, 3):
                col = G3
            elif wave in (4, 5):
                col = G4
            elif wave == 6:
                col = G5
            elif wave == 7:
                col = G1
            else:
                col = G0
            cv.px(x, y, col)

    # Paint crisp 2-3px grass blade tufts & sunlit clover clusters for readable pixel texture
    tufts_a = [(2, 3), (9, 2), (13, 6), (5, 9), (11, 12), (3, 14)]
    tufts_b = [(4, 2), (12, 3), (2, 8), (8, 7), (14, 11), (6, 13)]
    for tx, ty in (tufts_b if variant_b else tufts_a):
        cv.px(tx, ty, G0)
        cv.px(tx, max(0, ty - 1), G5)
        cv.px(min(15, tx + 1), ty, G6)
        cv.px(max(0, tx - 1), ty, G4)
        if ty + 1 < 16:
            cv.px(tx + 1 if tx < 15 else tx, ty + 1, G1)

    # Subtle peat/sod root shadow seam so it reads as cut turf blocks laid on a roof
    if not variant_b:
        cv.hline(1, 6, 7, G0)
        cv.px(4, 7, W3)
        # Crisp storybook wildflowers: golden buttercup cluster + white meadow daisy
        cv.px(10, 4, FL_GOLD)
        cv.px(11, 4, FL_PALE)
        cv.px(10, 5, G0)
        cv.px(4, 12, S_WHT)
        cv.px(5, 12, FL_GOLD)
        cv.px(4, 11, S_WHT)
        cv.px(13, 13, FL_PALE)
    else:
        cv.hline(8, 13, 10, G0)
        cv.px(10, 10, W3)
        # Crisp storybook wildflowers: blush clover blossom + pale bluebell + buttercup
        cv.px(3, 5, FL_ROSE)
        cv.px(4, 5, S_WHT)
        cv.px(3, 6, FL_BLUSH)
        cv.px(12, 8, FL_BLUE)
        cv.px(13, 8, S_WHT)
        cv.px(8, 14, FL_GOLD)
        cv.px(9, 14, FL_PALE)

    return cv.to_opaque_image()


def _make_turf_eave_log_m() -> Image.Image:
    """`1x1` (`16x16`) Rustic moss-draped birch-bark & notched oak log retaining eave skirt."""
    cv = GridCanvas(1, 1)
    # y=0..2: overhanging green turf fringe & dark moss shadow beneath parapet/sod
    for x in range(16):
        fringe = (x * 3) % 5
        cv.px(x, 0, G0)
        cv.px(x, 1, G2 if fringe in (0, 2) else G1)
        cv.px(x, 2, G4 if fringe == 0 else (G1 if fringe in (1, 3) else W2))
    cv.px(3, 3, G2)
    cv.px(11, 3, G3)

    # y=3..7: heavy horizontal seasoned oak turf-retaining beam with warm wood grain
    for x in range(16):
        if x not in (3, 11):
            cv.px(x, 3, W2)
        cv.px(x, 4, W8 if x % 5 != 0 else W7)
        cv.px(x, 5, W6 if (x + 1) % 4 != 0 else W7)
        cv.px(x, 6, W4 if x % 3 != 0 else W5)
        cv.px(x, 7, W1)

    # Iron spike / wooden peg dowels at x=4, x=12
    for px0 in (4, 12):
        cv.px(px0, 5, I2)
        cv.px(px0, 6, W1)

    # y=8..11: pale golden birch-bark waterproof flashing layer + second timber fascia course
    cv.hline(0, 15, 8, S_PLAST)
    for x in range(0, 16, 4):
        cv.px(x, 8, W6)
    cv.hline(0, 15, 9, W6)
    cv.hline(0, 15, 10, W4)
    cv.hline(0, 15, 11, W1)

    # y=12..15: projecting carved wooden rafter tails (`x=1..3`, `5..7`, `9..11`, `13..15`) + deep eave soffit
    cv.rect(0, 12, 15, 15, W1)
    cv.hline(0, 15, 15, W0)
    for rx in (1, 5, 9, 13):
        cv.hline(rx, rx + 1, 12, W8)
        cv.hline(rx, rx + 1, 13, W6)
        cv.hline(rx, rx + 1, 14, W3)
        cv.px(rx + 2, 12, W3)
        cv.px(rx + 2, 13, W2)

    return cv.to_opaque_image()


def _make_slab_cracked_ruin(*, variant_b: bool) -> Image.Image:
    """`1x1` (`16x16`) Cracked, spalled & moss-split weathered stone flat-roof ruin slab."""
    cv = GridCanvas(1, 1)
    if not variant_b:
        # Two weathered limestone courses (y=0..7, y=8..15) with diagonal fracture & moss seam
        cv.rect(0, 0, 15, 7, S_LIME)
        cv.rect(0, 8, 15, 15, I8)
        cv.rect(1, 1, 8, 6, S_CREAM)
        cv.rect(10, 1, 15, 6, S_WARM1)
        cv.rect(1, 9, 13, 14, S_LIME)
        # Weathered mortar courses
        cv.hline(0, 15, 0, S_CREAM)
        cv.hline(0, 15, 7, I4)
        cv.hline(0, 15, 8, S_LIME)
        cv.hline(0, 15, 15, I4)
        cv.vline(9, 0, 7, I4)
        cv.vline(2, 8, 15, I4)
        # Jagged diagonal fracture crack across slab + sprouting moss tufts!
        crack_pts = [(4, 2), (5, 3), (5, 4), (6, 5), (7, 6), (7, 7), (8, 8), (8, 9), (9, 10), (10, 11), (11, 12)]
        for cx, cy in crack_pts:
            cv.px(cx, cy, I1)
            if cx + 1 < 16:
                cv.px(cx + 1, cy, S_WHT if cy % 2 == 0 else S_CREAM)
        # Moss & lichen creeping along mortar & crack
        for mx, my, mc in [(6, 6, G1), (7, 6, G4), (8, 7, G2), (9, 7, G0), (9, 8, G3), (2, 14, G1), (3, 14, G2)]:
            cv.px(mx, my, mc)
    else:
        # Variant B: Sunken spalled corner pocket exposing rubble mortar + lichen patch
        cv.rect(0, 0, 15, 7, I8)
        cv.rect(0, 8, 15, 15, S_WARM1)
        cv.rect(1, 1, 11, 6, S_LIME)
        cv.rect(5, 9, 14, 14, S_PLAST)
        cv.hline(0, 15, 0, S_LIME)
        cv.hline(0, 15, 7, I3)
        cv.hline(0, 15, 8, S_CREAM)
        cv.hline(0, 15, 15, I4)
        cv.vline(12, 0, 7, I4)
        cv.vline(4, 8, 15, I4)
        # Spalled missing slab corner at x=9..14, y=3..7 revealing dark gravel/earth bed
        cv.rect(10, 4, 14, 7, S_EARTH)
        cv.hline(10, 14, 4, I1)
        cv.px(11, 5, W3)
        cv.px(13, 6, I2)
        cv.px(9, 5, I1)
        cv.px(10, 8, I2)
        # Hairline crack on lower-left + moss tuft in spalled pocket
        for cx, cy in [(2, 10), (3, 11), (4, 11), (5, 12), (6, 13)]:
            cv.px(cx, cy, I2)
        for mx, my, mc in [(10, 6, G0), (11, 6, G2), (12, 5, G4), (12, 7, G1), (4, 7, G1), (5, 7, G3)]:
            cv.px(mx, my, mc)

    return cv.to_opaque_image()


def _make_roof_parapet_gap_2x1() -> Image.Image:
    """`2x1` (`32x16`) Crumbled broken stone parapet section exposing weeds & rubble.

    Matches `rd_parapet_south_m_1x1` (`y=8..15` stone coping) at `x=0..4` and `x=27..31`,
    collapsing inward across `x=5..26` into jagged masonry teeth, spilled stones & weeds.
    """
    cv = GridCanvas(2, 1)

    # Intact parapet ends (`x=0..5` and `x=26..31`, `y=8..15`) matching `rd_parapet_south_m_1x1`
    for x in list(range(0, 6)) + list(range(26, 32)):
        cv.px(x, 8, S_EARTH)
        cv.px(x, 9, S_IVORY if x % 4 != 0 else I7)
        cv.px(x, 10, S_PLAST if x % 4 != 0 else I6)
        cv.px(x, 11, I7)
        cv.px(x, 12, I5)
        cv.px(x, 13, I4)
        cv.px(x, 14, S_EARTH)
        cv.px(x, 15, W2)

    # Stepped jagged broken stone parapet teeth stepping down toward central breach (`x=6..25`)
    broken_top = {
        6: 9, 7: 10, 8: 10, 9: 11, 10: 12, 11: 12,
        12: 13, 13: 14, 14: 14, 15: 13, 16: 14, 17: 14, 18: 13, 19: 13,
        20: 12, 21: 11, 22: 11, 23: 10, 24: 10, 25: 9,
    }
    for x, yt in broken_top.items():
        for y in range(yt, 16):
            if y == yt:
                col = S_LIME if x % 2 == 0 else I7
            elif y == 15:
                col = W1 if 11 <= x <= 19 else W2
            elif y == yt + 1:
                col = I6 if x % 3 != 0 else S_WARM0
            else:
                col = I3 if (x + y) % 2 == 0 else I4
            cv.px(x, y, col)

    # Tumbled masonry rubble blocks spilled into the breach (`x=8..23, y=7..14`)
    # Block A (`x=9..13, y=9..12`)
    cv.rect(9, 10, 13, 12, I4)
    cv.hline(9, 12, 9, S_CREAM)
    cv.hline(9, 13, 12, I1)
    # Block B (`x=16..20, y=10..13`)
    cv.rect(16, 11, 20, 13, I3)
    cv.hline(16, 19, 10, S_LIME)
    cv.hline(16, 20, 13, I1)

    # Wild weeds & moss sprouting through the broken parapet (`y=5..13`)
    weeds = [
        (6, 7, G1), (7, 6, G4), (7, 7, G2), (7, 8, G0), (8, 8, G3),
        (13, 8, G2), (14, 6, G6), (14, 7, G4), (14, 8, G1), (14, 9, G0),
        (15, 7, G5), (15, 8, G2), (15, 9, G1), (15, 11, G0),
        (21, 8, G4), (21, 9, G2), (22, 7, G5), (22, 8, G2), (22, 9, G0),
        (25, 8, G1), (26, 8, G2),
    ]
    for wx, wy, wc in weeds:
        cv.px(wx, wy, wc)
    cv.px(14, 5, FL_PALE)  # tiny dandelion/seed head on tall weed

    return cv.to_overlay_image()


def _make_roof_grain_drying_2x1() -> Image.Image:
    """`2x1` (`32x16`) Woven straw harvest mats with golden wheat/grain drying & wooden rake."""
    cv = GridCanvas(2, 1)

    # Two side-by-side woven reed drying mats (`x=2..15, y=2..13` and `x=17..29, y=3..14`)
    mats = [(2, 2, 15, 13), (17, 3, 29, 14)]
    for x0, y0, x1, y1 in mats:
        # 1px crisp drop shadow on timber/stone roof deck
        cv.hline(x0 + 1, x1 + 1, y1 + 1, W0)
        cv.vline(x1 + 1, y0 + 1, y1 + 1, W0)
        # Bound reed mat border
        cv.rect(x0, y0, x1, y1, W3)
        cv.hline(x0, x1, y0, S_LIME)
        cv.vline(x0, y0, y1, S_PLAST)
        cv.hline(x0 + 1, x1 - 1, y1, W4)
        cv.vline(x1, y0 + 1, y1, W4)
        # Woven tatami/straw interior (`x0+1..x1-1, y0+1..y1-1`)
        for y in range(y0 + 1, y1):
            for x in range(x0 + 1, x1):
                weave = (x + y) % 2
                cv.px(x, y, S_PLAST if weave == 0 else W8)
        # Sunlit golden harvested wheat/barley grain mounded across center of mat!
        for y in range(y0 + 2, y1 - 1):
            inset = 2 if y in (y0 + 2, y1 - 2) else 1
            for x in range(x0 + 1 + inset, x1 - inset):
                grain_tex = (x * 3 + y * 5) % 7
                if y <= y0 + 4:
                    col = FL_PALE if grain_tex in (0, 2, 5) else FL_GOLD
                elif y == y1 - 2:
                    col = W6 if grain_tex % 2 == 0 else W7
                else:
                    col = FL_GOLD if grain_tex in (0, 1, 3, 4) else (FL_PALE if grain_tex == 2 else W8)
                cv.px(x, y, col)
        # Furrow raked ridges across golden grain
        for fy in range(y0 + 4, y1 - 2, 2):
            for fx in range(x0 + 3, x1 - 2, 2):
                cv.px(fx, fy, W7)

    # Wooden grain-turning rake resting diagonally across right mat (`x=14..26, y=1..12`)
    for step in range(9):
        rx = 15 + step
        ry = 3 + step
        cv.px(rx, ry, S_IVORY if step < 4 else W8)
        cv.px(rx, ry + 1, W2)
    # Rake crossbar & tines (`x=23..27, y=9..13`)
    cv.vline(24, 9, 13, W8)
    cv.vline(25, 9, 13, W2)
    for ty in (9, 11, 13):
        cv.px(23, ty, FL_PALE)

    return cv.to_overlay_image()


def _make_roof_crypt_obelisk_2x2() -> Image.Image:
    """`2x2` (`32x32`) Weathered moss-draped ancient stone obelisk finial & funerary urn."""
    cv = GridCanvas(2, 2)

    # Rooftop contact shadow (`x=5..28, y=29`)
    cv.hline(5, 28, 29, I0)
    cv.vline(28, 22, 29, I0)

    # 1. Stepped Carved Stone Monument Pedestal (`x=5..21, y=21..28`)
    # Lower plinth (`x=5..21, y=25..28`)
    cv.rect(5, 25, 21, 28, I3)
    cv.hline(5, 20, 25, S_CREAM)
    cv.hline(5, 17, 26, I8)
    cv.rect(18, 26, 20, 27, I2)  # shaded east side of 3/4 plinth
    cv.hline(5, 21, 28, I1)
    # Upper molded die (`x=7..19, y=20..24`)
    cv.rect(7, 20, 19, 24, I4)
    cv.hline(7, 18, 20, S_WHT)
    cv.rect(8, 21, 15, 23, I7)
    cv.rect(16, 21, 18, 24, I2)
    # Carved recessed tablet on die front (`x=10..13, y=22..23`)
    cv.rect(10, 22, 13, 23, I2)
    cv.px(11, 22, S_CREAM)

    # 2. Tapered 3/4 Ancient Stone Obelisk Shaft & Pyramidion Tip (`y=2..19`)
    for y in range(2, 20):
        if y <= 5:
            # Pyramidion apex (`y=2..5`)
            half = y - 2  # 0, 1, 2, 3
            xl, xr = 12 - half, 13 + half
        elif y <= 12:
            xl, xr = 9, 17
        else:
            xl, xr = 8, 18
        split_x = (xl + xr) // 2 + 2  # sunlit front-left vs shaded east side
        for x in range(xl, xr + 1):
            if x == xl:
                col = S_WHT if y < 10 else S_CREAM
            elif x == xr:
                col = I0
            elif x >= split_x:
                col = I2 if y % 4 != 0 else I1
            else:
                col = I8 if (x + y) % 5 != 0 else S_LIME
            cv.px(x, y, col)
        # Horizontal ashlar joints at y=9, 14, 18
        if y in (9, 14, 18):
            cv.hline(xl + 1, split_x - 1, y, I5)

    # Ancient carved vertical rune/relief channel down obelisk front (`x=11..12, y=7..16`)
    for ry in (7, 8, 10, 11, 12, 15, 16):
        cv.px(11, ry, I2)
        cv.px(12, ry, S_WHT)

    # 3. Companion Carved Stone Funerary Urn on Right (`x=22..27, y=18..28`)
    cv.rect(22, 25, 27, 28, I3)
    cv.hline(22, 26, 25, S_LIME)
    cv.hline(22, 27, 28, I1)
    # Urn foot & stem (`y=23..24`)
    cv.hline(23, 26, 24, I5)
    cv.hline(24, 25, 23, I3)
    # Fluted stone urn bowl (`x=22..27, y=19..22`) + conical lid (`y=17..18`)
    cv.rect(22, 19, 27, 22, I6)
    cv.vline(22, 19, 22, S_CREAM)
    cv.vline(23, 19, 22, I8)
    cv.vline(26, 19, 22, I3)
    cv.vline(27, 19, 22, I1)
    cv.hline(22, 27, 19, S_WHT)
    cv.hline(23, 26, 18, I7)
    cv.hline(24, 25, 17, S_CREAM)

    # 4. Atmospheric Creeping Moss Draping Obelisk & Plinth (`G0..G5`)
    moss_pts = [
        (9, 12, G2), (10, 12, G4), (9, 13, G1), (10, 13, G2), (9, 14, G0),
        (14, 16, G3), (15, 17, G2), (15, 18, G1), (16, 18, G0),
        (7, 20, G4), (8, 20, G5), (7, 21, G2), (8, 21, G1), (7, 22, G0),
        (18, 24, G2), (19, 25, G3), (20, 25, G1), (20, 26, G0),
        (22, 25, G2), (23, 26, G1),
    ]
    for mx, my, mc in moss_pts:
        cv.px(mx, my, mc)

    return cv.to_overlay_image()


def _make_addon_ferry_oars_2x1() -> Image.Image:
    """`2x1` (`32x16`) Leaning wooden ferry oars, timber mooring bollard & coiled rope."""
    cv = GridCanvas(2, 1)

    # Base ground contact shadow (`y=15`, keeping edges transparent)
    cv.hline(2, 29, 15, W0)

    # 1. Twin Long Ash/Oak Ferry Oars Leaning Against Cabin Wall (`x=3..16, y=1..14`)
    # Oar 1 (left, paddles down at bottom `x=3..6, y=9..14`, shaft leaning right up to `x=9, y=1`)
    for y in range(1, 10):
        sx = 8 - (y // 2)
        cv.px(sx, y, FL_PALE if y < 5 else W8)
        cv.px(sx + 1, y, W3)
    # Oar 1 wide wooden paddle blade (`x=3..6, y=9..14`) with painted red river-ferry stripe!
    cv.rect(3, 9, 6, 14, W7)
    cv.vline(3, 9, 14, FL_PALE)
    cv.vline(6, 9, 14, W2)
    cv.hline(3, 6, 11, R_MD)
    cv.hline(3, 5, 12, R_TERR)
    cv.hline(3, 6, 14, W1)

    # Oar 2 (right, slightly angled `x=9..15, y=2..14`)
    for y in range(2, 10):
        sx = 13 - (y // 3)
        cv.px(sx, y, W8)
        cv.px(sx + 1, y, W2)
    cv.rect(9, 9, 12, 14, W6)
    cv.vline(9, 9, 14, W8)
    cv.vline(12, 9, 14, W1)
    cv.hline(9, 12, 12, R_DK)
    cv.hline(9, 12, 14, W1)

    # 2. Heavy Seasoned Oak Mooring Bollard Post (`x=18..22, y=5..14`) with Iron Cap & Ring
    cv.rect(18, 6, 22, 14, W3)
    cv.vline(18, 6, 14, W7)
    cv.vline(19, 6, 14, W5)
    cv.vline(22, 6, 14, W1)
    # Domed iron bollard cap (`x=18..22, y=4..6`)
    cv.hline(19, 21, 4, I7)
    cv.hline(18, 22, 5, I5)
    cv.hline(18, 22, 6, I1)
    # Hemp mooring rope wrapped twice around post (`y=8..9`) + iron mooring ring (`x=22..23, y=9..10`)
    cv.hline(17, 22, 8, FL_PALE)
    cv.hline(17, 22, 9, W6)
    cv.px(23, 9, I7)
    cv.px(23, 10, I2)

    # 3. Neat Coiled Hemp Ferry Rope on Ground (`x=22..29, y=11..14`)
    cv.rect(22, 11, 29, 14, W2)
    cv.hline(23, 28, 11, FL_PALE)
    cv.hline(22, 29, 12, W8)
    cv.hline(23, 28, 13, W6)
    cv.px(25, 12, W2)  # dark center eye of rope coil
    cv.px(26, 12, W2)

    return cv.to_overlay_image()


def author_c22_parts() -> list[Path]:
    """Author and strictly verify all 9 `c22_*` modular parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    saved = [
        save_verified_part(_make_slab_turf_green(variant_b=False), PARTS_DIR / "c22_slab_turf_green_a.png", check_dark0=True),
        save_verified_part(_make_slab_turf_green(variant_b=True), PARTS_DIR / "c22_slab_turf_green_b.png", check_dark0=True),
        save_verified_part(_make_slab_cracked_ruin(variant_b=False), PARTS_DIR / "c22_slab_cracked_ruin_a.png", check_dark0=True),
        save_verified_part(_make_slab_cracked_ruin(variant_b=True), PARTS_DIR / "c22_slab_cracked_ruin_b.png", check_dark0=True),
        save_verified_part(_make_turf_eave_log_m(), PARTS_DIR / "c22_turf_eave_log_m.png", check_dark0=True),
        save_verified_part(_make_roof_parapet_gap_2x1(), PARTS_DIR / "c22_roof_parapet_gap_2x1.png"),
        save_verified_part(_make_roof_grain_drying_2x1(), PARTS_DIR / "c22_roof_grain_drying_2x1.png"),
        save_verified_part(_make_roof_crypt_obelisk_2x2(), PARTS_DIR / "c22_roof_crypt_obelisk_2x2.png"),
        save_verified_part(_make_addon_ferry_oars_2x1(), PARTS_DIR / "c22_addon_ferry_oars_2x1.png"),
    ]
    return saved


# =============================================================================
# PART B — ASSEMBLE 10 DIVERSE RURAL, GREEN-ROOF, ADOBE & RUIN FLAT-ROOF BUILDINGS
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
    south_parapet: bool = True,
    skip_south_cols: set[int] | None = None,
) -> list[dict[str, Any]]:
    """Stamp a stone-parapet flat-roof volume (`x0 .. x0+w-1`, `y_north .. y_north+deck_rows`)."""
    stamps: list[dict[str, Any]] = []
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    skip_s = skip_south_cols or set()

    # North stone parapet (top 6px transparent sky, bottom 10px stone parapet)
    stamps.append({"part": "rd_parapet_north_nw_1x1" if west_parapet else "rd_parapet_north_m_1x1", "x": x0, "y": y_north})
    for cx in range(x0 + 1, x1):
        stamps.append({"part": "rd_parapet_north_m_1x1", "x": cx, "y": y_north})
    stamps.append({"part": "rd_parapet_north_ne_1x1" if east_parapet else "rd_parapet_north_m_1x1", "x": x1, "y": y_north})

    # Intact opaque lower slab deck across `y_north+1 .. y_south`
    n_var = len(slab_variants)
    for cy in range(y_north + 1, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": slab_variants[(cx + cy) % n_var], "x": cx, "y": cy})

    # West & East stone parapets
    for cy in range(y_north + 1, y_south):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})

    # South stone parapet (allowing `c22_roof_parapet_gap_2x1` replacement on `skip_south_cols`)
    if south_parapet:
        for cx in range(x0, x1 + 1):
            if cx in skip_s:
                continue
            if cx == x0 and west_parapet:
                sp = "rd_parapet_south_sw_1x1"
            elif cx == x1 and east_parapet:
                sp = "rd_parapet_south_se_1x1"
            else:
                sp = "rd_parapet_south_m_1x1"
            stamps.append({"part": sp, "x": cx, "y": y_south})

    return stamps


def _log_eave_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    """Stamp rustic moss-and-oak-log retaining eave (`c22_turf_eave_log_m`) across `w` tiles."""
    return [{"part": "c22_turf_eave_log_m", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _slate_eave_span(x0: int, y: int, w: int, *, right_cap: bool = True) -> list[dict[str, Any]]:
    """Stamp 1-tile blue-slate eave skirt across `x0 .. x0+w-1`."""
    end_mid = x0 + w - 1 if right_cap else x0 + w
    out = [
        {"part": "c11_slate_eave_mA" if (cx - x0) % 2 == 0 else "c11_slate_eave_mB", "x": cx, "y": y}
        for cx in range(x0, end_mid)
    ]
    if right_cap:
        out.append({"part": "c11_slate_eave_r", "x": x0 + w - 1, "y": y})
    return out


def build_10_flatroof_rural_ruin_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []
    turf_slabs = ["c22_slab_turf_green_a", "c22_slab_turf_green_b"]
    ruin_slabs = ["c22_slab_cracked_ruin_a", "c22_slab_cracked_ruin_b"]
    stone_slabs = ["c11_slab_stone_a", "c11_slab_stone_b"]
    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]
    timber_slabs = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]

    # =========================================================================
    # 1. `c22_green_turf_roof_cottage` — 초원 잔디 평지붕 돌 오두막 (8x7, medium)
    #    Forward Left 5w Wildflower Sod-Roof Stone Cottage (`x=0..4`, baseline `y=6`)
    #    + Recessed Right 3w Sod-Roof Hearth Annex (`x=5..7`, baseline `y=5`, 1 tile north!)
    #    + Stacked firewood on sunny south forecourt (`x=5..6, y=6`).
    # =========================================================================
    b1_stamps: list[dict[str, Any]] = [
        # Recessed Right 3w Turf-Roof Hearth Annex (`x=5..7, y=1..5`, tucked at `x=4` for 0px seam!)
        *_flat_parapet_deck(5, 1, 3, 1, turf_slabs, west_parapet=False, east_parapet=True),
        *_log_eave_span(5, 3, 3),
        {
            "macro": "wall_span",
            "x": 4, "y": 4, "w": 4,
            "left": "mc_wall_field1f_mA",
            "mids": ["mc_wall_field1f_mB", "mc_wall_field1f_mA"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 2},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
        {"part": "ci_win_green_1w", "x": 6, "y": 4},
        # Sunny south cobble & firewood forecourt in front of recessed wing (`x=5..7, y=6`)
        {"part": "c01_addon_firewood_2x1", "x": 5, "y": 6},

        # Forward Left 5w Wildflower Sod-Roof Main Stone Cottage (`x=0..4, y=0..6`, baseline `y=6`)
        *_flat_parapet_deck(0, 1, 5, 2, turf_slabs),
        {"part": "ci_chimney_hearth_2x2", "x": 1, "y": 0},
        *_log_eave_span(0, 4, 5),
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 5,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 5},
        {"part": "ci_win_green_flowerbox_2w", "x": 1, "y": 5},
        {"part": "cavity_single_1x2", "x": 3, "y": 5},
        {"part": "addon_lantern_lit", "x": 4, "y": 5},
    ]
    buildings.append({
        "id": "c22_green_turf_roof_cottage",
        "name": "초원 잔디 평지붕 돌 오두막",
        "enName": "Wildflower Turf Flat-Roof Stone Cottage",
        "description": "들꽃과 클로버가 피어난 초원 뗏장 평지붕과 통나무 처마보, 연기 피어오르는 화덕 굴뚝을 얹은 이끼 자연석 본채 옆에 한 칸 뒤로 물러선 장작 별채가 정겹게 맞물린 농촌 오두막.",
        "cat": "town",
        "interior": ["house", "living"],
        "tags": [
            *COMMON_FLATROOF_TAGS,
            "농가", "초원지붕", "잔디지붕", "오두막", "시골집", "돌집", "옥상녹화",
            "turf-roof", "green-roof", "sod-roof", "cottage", "rural-home",
        ],
        "width": 8,
        "height": 7,
        "stamps": b1_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 5, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 2. `c22_grain_drying_flat_barn` — 곡물 건조 평지붕 농장 헛간 (11x8, large)
    #    Reverse-L Stepped Agricultural Layout:
    #    Recessed Left 4w Timber Hayloft Wing (`x=0..3`, baseline `y=6`, 1 tile north!)
    #    + Forward Right 7w Wide Plank Grain-Drying Flat Barn (`x=4..10`, baseline `y=7`)
    #    holding two `c22_roof_grain_drying_2x1` harvest mats + hay bales!
    # =========================================================================
    b2_stamps: list[dict[str, Any]] = [
        # Dark backing at `x=4, y=5..6` behind `wt_wall_cobble1f_l` 2px left inset
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},

        # Recessed Left 4w Timber Hayloft Annex (`x=0..3, y=0..6`, baseline `y=6`)
        {"part": "nr_gable_cap_wood_4w", "x": 0, "y": 0},
        {"part": "nr_gable_front_wood_4w", "x": 0, "y": 2},
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 4,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_mB",
        },
        {"part": "c10_win_hayloft_door_2w", "x": 1, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
        # Stacked golden hay bales in front of recessed hayloft (`x=1..2, y=7`)
        {"part": "c10_addon_hay_bales_2x1", "x": 1, "y": 7},

        # Forward Right 7w Wide Plank Flat-Roof Threshing & Grain Barn (`x=4..10, y=1..7`, baseline `y=7`)
        *_flat_parapet_deck(4, 1, 7, 3, timber_slabs),
        # Woven straw grain-drying mats with golden wheat + roof access hatch!
        {"part": "c22_roof_grain_drying_2x1", "x": 5, "y": 2},
        {"part": "c22_roof_grain_drying_2x1", "x": 8, "y": 2},
        {"part": "c11_roof_hatch_1x1", "x": 5, "y": 3},
        *_log_eave_span(4, 5, 7),
        {
            "macro": "wall_span",
            "x": 4, "y": 6, "w": 7,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "wt_win_net_shutter_2w", "x": 5, "y": 6},
        {"part": "cavity_double_2x2", "x": 7, "y": 6},
        {"part": "addon_lantern_lit", "x": 9, "y": 6},
        {"part": "c04_addon_grain_sacks_2x1", "x": 9, "y": 7},
    ]
    buildings.append({
        "id": "c22_grain_drying_flat_barn",
        "name": "곡물 건조 평지붕 농장 헛간",
        "enName": "Flat-Roof Grain-Drying Farm Barn",
        "description": "넓은 참나무 널빤지 평지붕 위에 추수한 황금빛 밀과 보리를 멍석에 펼쳐 말리는 타작 헛간 본채와 좌측 뒤로 한 칸 물러선 건초 다락 별채·건초더미가 어우러진 농장 헛간.",
        "cat": "town",
        "interior": ["storeroom", "stable"],
        "tags": [
            *COMMON_FLATROOF_TAGS,
            "농가", "헛간", "곡물창고", "타작마당", "건조장", "농장", "마구간",
            "barn", "granary", "grain-drying", "farmstead", "threshing",
        ],
        "width": 11,
        "height": 8,
        "stamps": b2_stamps,
        "doorEvents": [
            {
                "x": 7, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 3. `c22_sunlit_adobe_farmhouse` — 햇살 흙벽 평지붕 단차 농가 (10x8, large)
    #    Sun-baked 2-Tier Stepped Plaster/Adobe Farmhouse:
    #    Forward Left 6w 2-Story Sunlit Adobe House (`x=0..5`, baseline `y=7`)
    #    + Recessed Right 4w 1-Story Herb Courtyard Wing (`x=6..9`, baseline `y=6`, 1 tile north!)
    #    with grounded exterior wooden roof-access ladder (`ci_addon_roof_ladder_1x4`).
    # =========================================================================
    b3_stamps: list[dict[str, Any]] = [
        # Recessed Right 4w 1-Story Offset Courtyard Adobe Wing (`x=6..9, y=1..6`, baseline `y=6`)
        *_flat_parapet_deck(6, 1, 4, 2, stone_slabs, west_parapet=False, east_parapet=True),
        {"part": "c12_roof_planter_trim_2x1", "x": 6, "y": 2},
        {
            "macro": "band_span",
            "x": 6, "y": 4, "w": 4,
            "left": "tc2_frieze_plaster_mA",
            "mids": ["tc2_frieze_plaster_mB"],
            "right": "tc2_frieze_plaster_r",
        },
        {
            "macro": "wall_span",
            "x": 6, "y": 5, "w": 4,
            "left": "eu_mudejar_wall_mA",
            "mids": ["eu_mudejar_wall_mB"],
            "right": "eu_mudejar_wall_r",
        },
        {"part": "lf_ao_wing_seam_1x3", "x": 6, "y": 2},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
        {"part": "ci_win_green_flowerbox_2w", "x": 6, "y": 5},
        # Grounded wooden roof-access ladder (`y=3..6` from patio ground right up onto flat roof!)
        {"part": "ci_addon_roof_ladder_1x4", "x": 8, "y": 3},
        # Sunny south flagstone herb patio (`x=6..9, y=7`)
        {"part": "tc2_courtyard_floor_mA", "x": 6, "y": 7},
        {"part": "tc2_courtyard_floor_mB", "x": 7, "y": 7},
        {"part": "tc2_courtyard_floor_mA", "x": 8, "y": 7},
        {"part": "tc2_courtyard_floor_mB", "x": 9, "y": 7},
        {"part": "c05_addon_herb_planters_2x1", "x": 6, "y": 7},

        # Forward Left 6w 2-Story Cohesive Sunlit Cream-Adobe Farmhouse (`x=0..5, y=0..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 0, 6, 2, stone_slabs),
        {"part": "c11_roof_hatch_1x1", "x": 4, "y": 1},
        # 2F Smooth Sunlit Cream-Adobe Wall (`x=0..5, y=3..4`)
        {
            "macro": "wall_span",
            "x": 0, "y": 3, "w": 6,
            "left": "eu_mudejar_wall_l",
            "mids": ["eu_mudejar_wall_mB", "eu_mudejar_wall_mA"],
            "right": "eu_mudejar_wall_r",
        },
        # Molded Warm Terracotta-Plaster Floor Frieze (`x=0..5, y=5`)
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 6,
            "left": "tc2_frieze_plaster_l",
            "mids": ["tc2_frieze_plaster_mA", "tc2_frieze_plaster_mB"],
            "right": "tc2_frieze_plaster_r",
        },
        # 1F Smooth Sunlit Cream-Adobe Wall (`x=0..5, y=6..7`)
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 6,
            "left": "eu_mudejar_wall_l",
            "mids": ["eu_mudejar_wall_mA", "eu_mudejar_wall_mB"],
            "right": "eu_mudejar_wall_r",
        },
        {"part": "ci_win_green_shutter_2w", "x": 1, "y": 3},
        {"part": "ci_win_green_1w", "x": 4, "y": 3},
        {"part": "c05_addon_herb_planters_2x1", "x": 0, "y": 7},
        {"part": "cavity_arch_2x2", "x": 2, "y": 6},
        {"part": "addon_lantern_lit", "x": 4, "y": 6},
        {"part": "ci_win_green_1w", "x": 5, "y": 6},
    ]
    buildings.append({
        "id": "c22_sunlit_adobe_farmhouse",
        "name": "햇살 흙벽 평지붕 단차 농가",
        "enName": "Sunlit Stepped Adobe Flat-Roof Farmhouse",
        "description": "따스한 햇살을 머금은 크림빛 회반죽·흙벽 2층 본채 옆으로 옥상 사다리와 허브 화분이 놓인 1층 안마당 날개가 한 칸 뒤로 맞물린 2단 평지붕 농가.",
        "cat": "town",
        "interior": ["house", "living"],
        "tags": [
            *COMMON_FLATROOF_TAGS,
            "농가", "흙벽집", "어도비", "단차농가", "옥상사다리", "시골민가",
            "adobe", "farmhouse", "plaster-house", "stepped-house", "ladder",
        ],
        "width": 10,
        "height": 8,
        "stamps": b3_stamps,
        "doorEvents": [
            {
                "x": 2, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_weathered_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 4. `c22_riverside_ferry_house` — 강변 목조 평지붕 나루터 집 (9x7, medium)
    #    Forward Left 6w Weathered Timber Flat-Deck Ferryman House (`x=0..5`, baseline `y=6`)
    #    with unobstructed leaning boat oars & mooring bollard (`c22_addon_ferry_oars_2x1`)
    #    + Recessed Right 3w Open-Post Covered Waiting Porch (`x=6..8`, baseline `y=5`, 1 tile north!).
    # =========================================================================
    b4_stamps: list[dict[str, Any]] = [
        # Recessed Right 3w Open-Post Covered Ferry Waiting Shelter (`x=6..8, y=1..5`, baseline `y=5`)
        *_flat_parapet_deck(6, 1, 3, 1, timber_slabs, west_parapet=False, east_parapet=True),
        *_log_eave_span(6, 3, 3),
        {
            "macro": "wall_span",
            "x": 5, "y": 4, "w": 4,
            "left": "wt_wall_clap2f_mA",
            "mids": ["wt_wall_clap2f_mB"],
            "right": "wt_wall_clap2f_r",
        },
        {"part": "c10_addon_open_stall_bay_3x2", "x": 6, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 2},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
        # Timber dock plank apron & anchor ropes in front of side porch (`x=6..8, y=6`)
        {"part": "c12_roof_timber_flat_a", "x": 6, "y": 6},
        {"part": "c12_roof_timber_flat_b", "x": 7, "y": 6},
        {"part": "c12_roof_timber_flat_a", "x": 8, "y": 6},
        {"part": "c06_addon_anchor_ropes_2x1", "x": 7, "y": 6},

        # Forward Left 6w Weathered Timber Flat-Deck Ferry House (`x=0..5, y=0..6`, baseline `y=6`)
        *_flat_parapet_deck(0, 1, 6, 2, timber_slabs),
        {"part": "mc_chimney_1x2", "x": 1, "y": 0},
        {"part": "c11_roof_hatch_1x1", "x": 4, "y": 2},
        *_log_eave_span(0, 4, 6),
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 6,
            "left": "wt_wall_clap2f_l",
            "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
            "right": "wt_wall_clap2f_r",
        },
        {"part": "wt_win_timber_lit_2w", "x": 0, "y": 5},
        # Unobstructed leaning wooden boat oars & mooring post (`x=2..3, y=6`, left of door!)
        {"part": "c22_addon_ferry_oars_2x1", "x": 2, "y": 6},
        {"part": "cavity_single_1x2", "x": 4, "y": 5},
        {"part": "addon_lantern_lit", "x": 5, "y": 5},
    ]
    buildings.append({
        "id": "c22_riverside_ferry_house",
        "name": "강변 목조 평지붕 나루터 집",
        "enName": "Riverside Flat-Deck Ferryman House",
        "description": "역청 먹인 참나무 갑판 평지붕과 등불이 밝혀진 강변 사공의 목조 본채 벽에 나무 노와 계류 말뚝이 기대어 있고, 우측 뒤로 한 칸 물러선 개방형 승객 대기 처마 데크가 이어진 나루터 집.",
        "cat": "town",
        "interior": ["house", "waiting_room"],
        "tags": [
            *COMMON_FLATROOF_TAGS,
            "나루터", "강변집", "사공집", "뱃사공", "선착장", "대합실", "농가",
            "ferry-house", "riverside", "boathouse", "ferryman", "timber-deck",
        ],
        "width": 9,
        "height": 7,
        "stamps": b4_stamps,
        "doorEvents": [
            {
                "x": 4, "y": 5, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 5. `c22_collapsed_flat_stone_ruin` — 난간 붕괴 평지붕 석조 폐허 (10x8, large)
    #    Atmospheric Stepped Flat-Roof Stone Ruin:
    #    Forward Left 6w Ruined Stone Shell (`x=0..5`, baseline `y=7`) with roof breach
    #    (`c10_roof_breach_hole_2x2`), broken south parapet (`c22_roof_parapet_gap_2x1`)
    #    + Recessed Right 4w Lower Crumbled Wing (`x=6..9`, baseline `y=6`, 1 tile north!).
    # =========================================================================
    b5_stamps: list[dict[str, Any]] = [
        # Recessed Right 4w Lower Crumbled Stone Wing (`x=6..9, y=2..6`, baseline `y=6`)
        *_flat_parapet_deck(6, 2, 4, 1, ruin_slabs, west_parapet=False, east_parapet=True, skip_south_cols={7, 8}),
        {"part": "c22_roof_parapet_gap_2x1", "x": 7, "y": 3},
        *_slate_eave_span(6, 4, 4, right_cap=True),
        {
            "macro": "wall_span",
            "x": 5, "y": 5, "w": 5,
            "left": "cf_wall_granite_mA",
            "mids": ["cf_wall_granite_mB", "cf_wall_granite_mA"],
            "right": "cf_wall_granite_r",
        },
        {"part": "lf_ao_wing_seam_1x3", "x": 6, "y": 2},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
        {"part": "mc_win_cellar_grate_1w", "x": 7, "y": 5},
        {"part": "mc_addon_ivy_wall_1x2", "x": 8, "y": 5},
        # Spilled masonry rubble pile in front of recessed ruin wing (`x=7..8, y=7`)
        {"part": "c10_addon_rubble_pile_2x1", "x": 7, "y": 7},

        # Forward Left 6w Cracked & Breached Flat-Roof Stone Ruin (`x=0..5, y=1..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 1, 6, 3, ruin_slabs, skip_south_cols={3, 4}),
        # Collapsed roof rafters hole (`x=1..2, y=2..3`) + crumbled south parapet (`x=3..4, y=4`)!
        {"part": "c10_roof_breach_hole_2x2", "x": 1, "y": 2},
        {"part": "c22_roof_parapet_gap_2x1", "x": 3, "y": 4},
        *_slate_eave_span(0, 5, 6, right_cap=True),
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 6,
            "left": "cf_wall_granite_pl",
            "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"],
            "right": "cf_wall_granite_pr",
        },
        {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 6},
        {"part": "ruin_win_cracked_2w", "x": 1, "y": 6},
        {"part": "cavity_arch_2x2", "x": 3, "y": 6},
        {"part": "addon_lantern_off", "x": 5, "y": 6},
    ]
    buildings.append({
        "id": "c22_collapsed_flat_stone_ruin",
        "name": "난간 붕괴 평지붕 석조 폐허",
        "enName": "Collapsed Parapet Flat-Roof Stone Ruin",
        "description": "균열 간 평석 지붕이 내려앉아 서까래 구멍이 뚫리고 석조 난간이 무너져 잡초와 잔해가 쏟아져 내린 전방 본채와 한 칸 뒤로 물러선 지하 격자창 유적 날개로 이루어진 석조 폐허.",
        "cat": "town",
        "interior": ["cellar"],
        "tags": [
            *COMMON_FLATROOF_TAGS,
            "폐가", "유적", "폐허", "석조폐허", "붕괴건물", "지하실입구", "잔해",
            "ruin", "stone-ruin", "collapsed", "broken-parapet", "cellar",
        ],
        "width": 10,
        "height": 8,
        "stamps": b5_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_weathered_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 6. `c22_overgrown_flat_observatory` — 덩굴 폐허 평지붕 옛 관측소 (11x9, large)
    #    Recessed Left 7w Ivy-Overgrown Mossy Flat-Roof Study Ruin (`x=0..6`, baseline `y=7` = 1 tile north!)
    #    + Forward Right 4w Grounded Dressed-Granite Observatory Ruin Turret (`x=7..10`, baseline `y=8` = +1 tile south!).
    # =========================================================================
    obs_ruin_slabs = ["c22_slab_cracked_ruin_a", "c22_slab_turf_green_a", "c22_slab_cracked_ruin_b"]
    b6_stamps: list[dict[str, Any]] = [
        # --- Recessed Left 7w Ivy-Overgrown Flat-Roof Study Ruin (`x=0..6, y=2..7`, baseline `y=7`) ---
        *_flat_parapet_deck(
            0, 2, 7, 2,
            obs_ruin_slabs,
            west_parapet=True,
            east_parapet=False,
            skip_south_cols={4, 5},
        ),
        {"part": "tc2_roof_fern_2w", "x": 1, "y": 3},
        {"part": "c11_roof_skylight_2x1", "x": 3, "y": 3},
        {"part": "c22_roof_parapet_gap_2x1", "x": 4, "y": 4},
        *_slate_eave_span(0, 5, 7, right_cap=False),
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 7,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_mB",
        },
        # Crisp vertical AO shadow seam cast by forward `x=7..10` observatory turret onto `x=6` (`rows 3..7`, below sky!)
        {"part": "c12_ao_seam_left_1x3", "x": 6, "y": 3},
        {"part": "c12_ao_seam_left_1x3", "x": 6, "y": 5},
        {"part": "tc2_vine_climb_1x2", "x": 0, "y": 6},
        {"part": "ruin_win_cracked_2w", "x": 1, "y": 6},
        {"part": "cavity_arch_2x2", "x": 3, "y": 6},
        {"part": "mc_addon_ivy_wall_1x2", "x": 5, "y": 6},
        {"part": "addon_lantern_off", "x": 6, "y": 6},

        # --- Forward Right 4w Grounded Dressed-Granite Observatory Ruin Turret (`x=7..10, y=0..8`, baseline `y=8`) ---
        {
            "macro": "band_span",
            "x": 7, "y": 0, "w": 4,
            "left": "cf_parapet_granite_l",
            "mids": ["cf_parapet_granite_m"],
            "right": "cf_parapet_granite_r",
        },
        *[
            {"part": obs_ruin_slabs[(cx + cy) % 3], "x": cx, "y": cy}
            for cy in (1, 2)
            for cx in range(7, 11)
        ],
        {"part": "rd_parapet_west_1x1", "x": 7, "y": 1},
        {"part": "rd_parapet_east_1x1", "x": 10, "y": 1},
        {"part": "rd_parapet_south_sw_1x1", "x": 7, "y": 2},
        {"part": "rd_parapet_south_m_1x1", "x": 8, "y": 2},
        {"part": "rd_parapet_south_m_1x1", "x": 9, "y": 2},
        {"part": "rd_parapet_south_se_1x1", "x": 10, "y": 2},
        {"part": "c17_roof_brass_telescope_2x2", "x": 8, "y": 0},
        # 3F Granite Observatory Chart-Room Wall (`x=7..10, y=3..4`)
        {
            "macro": "wall_span",
            "x": 7, "y": 3, "w": 4,
            "left": "cf_wall_granite_l",
            "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"],
            "right": "cf_wall_granite_r",
        },
        {"part": "sl_win_lancet_pair_2w", "x": 8, "y": 3},
        {"part": "mc_addon_ivy_wall_1x2", "x": 10, "y": 3},
        # 2F Granite Observatory Shaft (`x=7..10, y=5..6`)
        {
            "macro": "wall_span",
            "x": 7, "y": 5, "w": 4,
            "left": "cf_wall_granite_l",
            "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"],
            "right": "cf_wall_granite_r",
        },
        {"part": "mc_addon_ivy_wall_1x2", "x": 7, "y": 5},
        {"part": "ruin_win_cracked_2w", "x": 8, "y": 5},
        # 1F Heavy Battered Granite Foundation Plinth (`x=7..10, y=7..8`, grounded cleanly on `y=8`!)
        {
            "macro": "wall_span",
            "x": 7, "y": 7, "w": 4,
            "left": "cf_wall_granite_pl",
            "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"],
            "right": "cf_wall_granite_pr",
        },
        {"part": "mc_win_cellar_grate_1w", "x": 8, "y": 7},
        {"part": "tc2_vine_climb_2x2", "x": 9, "y": 7},
    ]
    buildings.append({
        "id": "c22_overgrown_flat_observatory",
        "name": "덩굴 폐허 평지붕 옛 관측소",
        "enName": "Ivy-Overgrown Ruined Flat Observatory",
        "description": "양치식물과 이끼가 뒤덮인 천창 평지붕 연구동 폐허 오른편 앞으로, 황동 천체망원경이 남겨진 3층 다듬돌 관측탑 유적이 담쟁이덩굴에 감싸인 채 묵직한 석조 기단까지 온전히 지면에 맞닿아 솟아 있는 고대 관측소 유적.",
        "cat": "town",
        "interior": ["cellar", "study"],
        "tags": [
            *COMMON_FLATROOF_TAGS,
            "유적", "폐허", "관측소", "천문대유적", "덩굴폐허", "관측탑", "연구실",
            "observatory", "ruin", "overgrown", "ivy-ruin", "tower-ruin", "study",
        ],
        "width": 11,
        "height": 9,
        "stamps": b6_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_weathered_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 7. `c22_condemned_brick_flat_house` — 판자 봉쇄 적벽돌 평지붕 폐가 (9x8, large)
    #    Reverse-L Grim Abandoned Stepped Brick Townhouse:
    #    Recessed Left 3w Lower Brick Cellar Shed (`x=0..2`, baseline `y=6`, 1 tile north!)
    #    + Forward Right 6w 2-Story Condemned Red-Brick Flat House (`x=3..8`, baseline `y=7`)
    #    with roof breach, boarded windows & X-planks!
    # =========================================================================
    b7_stamps: list[dict[str, Any]] = [
        # Dark slate backing at `x=3, y=3..6` behind `bg_wall_brick2f_l` 2px left inset
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 5},

        # Recessed Left 3w Lower Condemned Brick Annex (`x=0..2, y=2..6`, baseline `y=6`)
        *_flat_parapet_deck(0, 2, 3, 1, ruin_slabs, west_parapet=True, east_parapet=False),
        {
            "macro": "band_span",
            "x": 0, "y": 4, "w": 3,
            "left": "bg_band_l",
            "mids": ["bg_band_m"],
            "right": "bg_band_m",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 3,
            "left": "tc2_wall_brick1f_l",
            "mids": ["tc2_wall_brick1f_mA"],
            "right": "tc2_wall_brick1f_mB",
        },
        {"part": "win_boarded_2w", "x": 0, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 4},
        {"part": "c10_addon_rubble_pile_2x1", "x": 0, "y": 7},

        # Forward Right 6w 2-Story Condemned Brick Flat Townhouse (`x=3..8, y=0..7`, baseline `y=7`)
        *_flat_parapet_deck(3, 0, 6, 2, slate_slabs),
        {"part": "bg_chimney_2x2", "x": 4, "y": 0},
        {"part": "c10_roof_breach_hole_2x2", "x": 6, "y": 1},
        # 2F Red Brick Wall (`x=3..8, y=3..4`)
        {
            "macro": "wall_span",
            "x": 3, "y": 3, "w": 6,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "ruin_win_boarded_2w", "x": 4, "y": 3},
        {"part": "win_single_broken", "x": 7, "y": 3},
        # Brick Stringcourse (`x=3..8, y=5`)
        {
            "macro": "band_span",
            "x": 3, "y": 5, "w": 6,
            "left": "bg_band_l",
            "mids": ["bg_band_m"],
            "right": "bg_band_r",
        },
        # 1F Dark Slate/Brick Ground Wall (`x=3..8, y=6..7`)
        {
            "macro": "wall_span",
            "x": 3, "y": 6, "w": 6,
            "left": "tc2_wall_brick1f_l",
            "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"],
            "right": "tc2_wall_brick1f_r",
        },
        {"part": "addon_lantern_off", "x": 3, "y": 6},
        {"part": "cavity_single_1x2", "x": 4, "y": 6},
        {"part": "c10_addon_boarded_x_2x2", "x": 6, "y": 6},
    ]
    buildings.append({
        "id": "c22_condemned_brick_flat_house",
        "name": "판자 봉쇄 적벽돌 평지붕 폐가",
        "enName": "Boarded Condemned Brick Flat-Roof House",
        "description": "납판 평지붕이 무너져 구멍이 뚫리고 창문과 출입구가 X자 못질 판자로 봉쇄된 음산한 2층 적벽돌 폐가 본채와 좌측 뒤로 물러선 단차 창고 날개가 맞물린 폐가.",
        "cat": "town",
        "interior": ["cellar", "house"],
        "tags": [
            *COMMON_FLATROOF_TAGS,
            "폐가", "유적", "봉쇄건물", "적벽돌폐가", "빈집", "흉가", "판자봉쇄",
            "condemned", "abandoned-house", "boarded", "brick-ruin", "haunted",
        ],
        "width": 9,
        "height": 8,
        "stamps": b7_stamps,
        "doorEvents": [
            {
                "x": 4, "y": 6, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 8. `c22_ancient_flat_slab_shrine` — 고대 평석 평지붕 이끼 신전 유적 (9x8, large)
    #    T-Shaped Symmetrical Sanctuary Massing:
    #    Rear 9w Mossy Flat-Slab Sanctuary Hall (`x=0..8`, baseline `y=6`, 1 tile north!)
    #    + Forward Projecting Central 5w Sanctum Portal (`x=2..6`, baseline `y=7`)
    #    + Carved Stone Altar on right forecourt (`x=7..8, y=7`)!
    # =========================================================================
    b8_stamps: list[dict[str, Any]] = [
        # Rear 9w Ancient Cracked Flat-Slab Sanctuary Hall (`x=0..8, y=1..6`, baseline `y=6`)
        *_flat_parapet_deck(0, 1, 9, 2, ruin_slabs, skip_south_cols={0, 1}),
        {"part": "c22_roof_parapet_gap_2x1", "x": 0, "y": 3},
        {"part": "tc2_roof_fern_2w", "x": 6, "y": 1},
        {
            "macro": "band_span",
            "x": 0, "y": 4, "w": 9,
            "left": "mc_band_l",
            "mids": ["mc_band_m"],
            "right": "mc_band_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 9,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "mc_win_arch_chapel_1w", "x": 1, "y": 5},
        {"part": "mc_win_arch_chapel_1w", "x": 7, "y": 5},
        {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 5},
        {"part": "mc_addon_ivy_wall_1x2", "x": 8, "y": 5},

        # Twin AO shadow seams cast by central projecting sanctum portal onto rear wings (`x=1`, `x=7`)
        {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 5},

        # Left & Right sunken forecourt flagstones (`x=0..1, y=7` and `x=7..8, y=7`) + Ancient Stone Altar!
        {"part": "c22_slab_cracked_ruin_a", "x": 0, "y": 7},
        {"part": "c22_slab_cracked_ruin_b", "x": 1, "y": 7},
        {"part": "c10_addon_rubble_pile_2x1", "x": 0, "y": 7},
        {"part": "c22_slab_cracked_ruin_b", "x": 7, "y": 7},
        {"part": "c22_slab_cracked_ruin_a", "x": 8, "y": 7},
        {"part": "c10_addon_ancient_altar_2x1", "x": 7, "y": 7},

        # Forward Projecting Central 5w Ancient Ashlar Flat-Slab Portal (`x=2..6, y=2..7`, baseline `y=7`)
        *_flat_parapet_deck(2, 2, 5, 2, ruin_slabs, skip_south_cols={4, 5}),
        {"part": "tc2_roof_fern_2w", "x": 3, "y": 3},
        {"part": "c22_roof_parapet_gap_2x1", "x": 4, "y": 4},
        {
            "macro": "band_span",
            "x": 2, "y": 5, "w": 5,
            "left": "sl_band_cornice_l",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        {
            "macro": "wall_span",
            "x": 2, "y": 6, "w": 5,
            "left": "sl_wall_plinth_l",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },
        {"part": "tc2_vine_climb_1x2", "x": 2, "y": 6},
        {"part": "cavity_arch_2x2", "x": 3, "y": 6},
        {"part": "addon_lantern_lit", "x": 5, "y": 6},
        {"part": "mc_addon_ivy_wall_1x2", "x": 6, "y": 6},
    ]
    buildings.append({
        "id": "c22_ancient_flat_slab_shrine",
        "name": "고대 평석 평지붕 이끼 신전 유적",
        "enName": "Ancient Flat-Slab Mossy Temple Ruin",
        "description": "이끼와 양치식물이 자라난 거석 평슬래브 본전 앞으로 전실 석조 포털이 한 칸 돌출하고, 우측 앞마당에 고대 조각 제단과 무너진 흉벽이 자리한 신비로운 평지붕 신전 유적.",
        "cat": "town",
        "interior": ["chapel", "cellar"],
        "tags": [
            *COMMON_FLATROOF_TAGS,
            "유적", "고대신전", "성소", "사당", "제단", "이끼신전", "예배당",
            "shrine", "temple-ruin", "sanctuary", "ancient-ruin", "altar",
        ],
        "width": 9,
        "height": 8,
        "stamps": b8_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_weathered_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 9. `c22_derelict_timber_flat_depot` — 폐허 목조 평지붕 낡은 창고 (10x8, large)
    #    Forward Left 7w Derelict Timber Flat-Deck Warehouse (`x=0..6`, baseline `y=7`)
    #    with breached roof rafters (`c10_roof_breach_hole_2x2`), abandoned hoist & X-planks
    #    + Recessed Right 3w Collapsed Freight Shed (`x=7..9`, baseline `y=6`, 1 tile north!).
    # =========================================================================
    b9_stamps: list[dict[str, Any]] = [
        # Recessed Right 3w Collapsed Timber Freight Shed (`x=7..9, y=2..6`, baseline `y=6`)
        *_flat_parapet_deck(7, 2, 3, 1, timber_slabs, west_parapet=False, east_parapet=True, skip_south_cols={7, 8}),
        {"part": "c22_roof_parapet_gap_2x1", "x": 7, "y": 3},
        *_log_eave_span(7, 4, 3),
        {
            "macro": "wall_span",
            "x": 6, "y": 5, "w": 4,
            "left": "wt_wall_clap2f_mA",
            "mids": ["wt_wall_clap2f_mB", "wt_wall_clap2f_mA"],
            "right": "wt_wall_clap2f_r",
        },
        {"part": "lf_ao_wing_seam_1x3", "x": 7, "y": 2},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 5},
        {"part": "ruin_win_boarded_2w", "x": 8, "y": 5},
        {"part": "c10_addon_rubble_pile_2x1", "x": 7, "y": 7},

        # Forward Left 7w Sagging Derelict Timber Flat Warehouse (`x=0..6, y=1..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 1, 7, 3, timber_slabs),
        {"part": "c10_roof_breach_hole_2x2", "x": 1, "y": 2},
        {"part": "c12_roof_cargo_hoist_2x2", "x": 4, "y": 1},
        *_log_eave_span(0, 5, 7),
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 7,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "c10_addon_boarded_x_2x2", "x": 0, "y": 6},
        {"part": "addon_lantern_off", "x": 2, "y": 6},
        {"part": "cavity_arch_2x2", "x": 3, "y": 6},
        {"part": "win_single_broken", "x": 5, "y": 6},
        {"part": "mc_addon_ivy_wall_1x2", "x": 6, "y": 6},
    ]
    buildings.append({
        "id": "c22_derelict_timber_flat_depot",
        "name": "폐허 목조 평지붕 낡은 창고",
        "enName": "Derelict Timber Flat-Deck Warehouse Ruin",
        "description": "썩어 내려앉은 목조 갑판 평지붕에 서까래 파손 구멍과 버려진 화물 인양기가 남아 있고, 화물칸이 X자 판자로 막힌 본채 옆에 난간 무너진 별동이 이어진 폐허 창고.",
        "cat": "town",
        "interior": ["cellar", "storeroom"],
        "tags": [
            *COMMON_FLATROOF_TAGS,
            "폐가", "유적", "폐창고", "낡은창고", "목조폐허", "부두유적", "창고",
            "warehouse-ruin", "derelict-depot", "abandoned-storage", "timber-ruin",
        ],
        "width": 10,
        "height": 8,
        "stamps": b9_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_weathered_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 10. `c22_flat_stone_mausoleum` — 평지붕 석조 지하묘지·영묘 (8x8, medium)
    #     Solemn Monumental Stepped Crypt / Mausoleum:
    #     Rear 8w Dark-Basalt Vault (`x=0..7`, baseline `y=6`, 1 tile north!)
    #     + Forward Central 4w Dressed-Ashlar Crypt Portal (`x=2..5`, baseline `y=7`)
    #     crowned with `c22_roof_crypt_obelisk_2x2` + wrought-iron arch & funerary urns!
    # =========================================================================
    b10_stamps: list[dict[str, Any]] = [
        # Rear 8w Dark-Basalt & Slate Stepped Mausoleum Vault (`x=0..7, y=1..6`, baseline `y=6`)
        *_flat_parapet_deck(0, 1, 8, 2, slate_slabs),
        # Grounded dead-center on flat slate vault deck (`y=1..2`, spire rising cleanly above north parapet)!
        {"part": "c22_roof_crypt_obelisk_2x2", "x": 3, "y": 1},
        {
            "macro": "band_span",
            "x": 0, "y": 4, "w": 8,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 8,
            "left": "cf_wall_basalt_pl",
            "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"],
            "right": "cf_wall_basalt_pr",
        },
        {"part": "c09_win_prison_bars_1w", "x": 1, "y": 5},
        {"part": "c09_win_prison_bars_1w", "x": 6, "y": 5},
        {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 5},

        # Twin AO shadow seams cast by central crypt portal onto sunken basalt wings (`x=1`, `x=6`)
        {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},

        # Sunken stone forecourt wings (`x=0..1, y=7` and `x=6..7, y=7`) with marble urns!
        {"part": "c11_slab_stone_a", "x": 0, "y": 7},
        {"part": "c11_slab_stone_b", "x": 1, "y": 7},
        {"part": "c07_addon_marble_urns_1x2", "x": 0, "y": 6},
        {"part": "c11_slab_stone_b", "x": 6, "y": 7},
        {"part": "c11_slab_stone_a", "x": 7, "y": 7},
        {"part": "c07_addon_marble_urns_1x2", "x": 7, "y": 6},

        # Forward Central 4w Dressed-Ashlar Sunken Crypt Portal (`x=2..5, y=3..7`, baseline `y=7`)
        *_flat_parapet_deck(2, 3, 4, 1, stone_slabs),
        {
            "macro": "band_span",
            "x": 2, "y": 5, "w": 4,
            "left": "sl_band_cornice_l",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        {
            "macro": "wall_span",
            "x": 2, "y": 6, "w": 4,
            "left": "sl_wall_plinth_l",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },
        {"part": "mc_addon_ivy_wall_1x2", "x": 2, "y": 6},
        {"part": "cavity_arch_2x2", "x": 3, "y": 6},
        {"part": "addon_lantern_lit", "x": 5, "y": 6},
    ]
    buildings.append({
        "id": "c22_flat_stone_mausoleum",
        "name": "평지붕 석조 지하묘지·영묘",
        "enName": "Stepped Flat-Roof Stone Mausoleum & Crypt",
        "description": "현무암 석실 위로 이끼 낀 고대 오벨리스크와 유골함이 솟아 있고, 한 칸 앞으로 돌출한 백석 영묘 입구에 단조 철창 아치문과 대리석 제례 항아리가 엄숙하게 배치된 지하묘지.",
        "cat": "town",
        "interior": ["cellar", "chapel"],
        "tags": [
            *COMMON_FLATROOF_TAGS,
            "영묘", "유적", "지하묘지", "납골당", "무덤입구", "크립트", "고대묘지",
            "mausoleum", "crypt", "tomb", "catacomb", "sepulchre", "obelisk",
        ],
        "width": 8,
        "height": 8,
        "stamps": b10_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    return buildings


def main() -> None:
    new_parts = author_c22_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_flatroof_rural_ruin_buildings()
    pack_doc = emit_pack_outputs(
        "cat22_flatroof_rural_ruins",
        "평지붕 농촌·초원지붕·폐가·유적 10종",
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=0,
    )
    tiers = [f"{b['id']}={b['tier']}({b['width']}x{b['height']})" for b in pack_doc["buildings"]]
    print(
        f"[cat22_flatroof_rural_ruins] OK: new_parts={len(new_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}\n  "
        + "\n  ".join(tiers)
    )


if __name__ == "__main__":
    main()
