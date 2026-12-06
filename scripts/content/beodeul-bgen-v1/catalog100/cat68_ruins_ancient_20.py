#!/usr/bin/env python3
"""Category 68 (`cat68_ruins_ancient_20` — 이끼 낀 고대 유적·영묘·카타콤·무너진 감시탑·고대 성소 20종) Builder.

Built strictly to the `building-gen-v2` 2-Layer Modular Architecture & Spatial Depth Laws (SD1–SD5)
and Anti-Prosecutor Zero-Defect Rules:
  1. ZERO floating ruin towers or detached 3px rubble stubs — every ruined tower, wing, and rubble
     cluster grounds cleanly and contiguously to its mass baseline row.
  2. ZERO overhanging roofs into empty air — every roof span matches its underlying grounded wall span.
  3. Every flat/broken roof shows >=16–48px of genuine 3/4 roof deck slabs between north/south parapets.
  4. Locked 91-color Beodeul material-tinted dark outlines (`pv=0`, `av=0`, `#000000=0px`, `overlap=0`,
     `pixelDiff=0`).
  5. 20 genuinely distinct ancient/ruined silhouettes (`c68_*`) across `small`, `medium`, `large`, `xlarge`.
"""
from __future__ import annotations

import json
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
    BGEN_ROOT,
    UnifiedPartLibrary,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)
from building_gen.combinator import LayeredTileAtlas  # noqa: E402

PACK_SLUG = "cat68_ruins_ancient_20"
PACK_TITLE = "이끼 낀 고대 유적·영묘·카타콤·무너진 감시탑·고대 성소 20종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

CANONICAL_INTERIORS = {
    "chapel",
    "cellar",
    "storeroom",
    "guard_room",
    "study",
    "library",
    "house",
    "great_hall",
}

# =============================================================================
# Locked 91-Color Beodeul City Palette Tokens (`beodeul-city.json`, zero #000000)
# =============================================================================
# Deep cavern / threshold voids & ancient rune blue-lavender ramp
B_ABYSS = pal_color("#071528")
B_INDIGO0 = pal_color("#201e45")
B_SLATE_DK = pal_color("#212d42")
B_INDIGO1 = pal_color("#2e2b66")
B_RUNE = pal_color("#524cb1")
B_RUNE_HI = pal_color("#5650b5")
B_LAV = pal_color("#cbc6e5")
B_LAV_HI = pal_color("#ccc7e6")

# Verdigris copper & subterranean teal ramp
T_DK = pal_color("#374243")
T_PATINA = pal_color("#5b6667")
T_CYAN = pal_color("#3fa2ae")

# Material-tinted iron, basalt, weathered ashlar, limestone & alabaster ramp
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#595b58")
I4 = pal_color("#5a5b62")
S_DK = pal_color("#777579")
S_SLATE = pal_color("#797a84")
S_MOSS_GR = pal_color("#8d8c84")
S_MID = pal_color("#929391")
S_LT = pal_color("#a8aaa7")
S_ASH_A = pal_color("#c4c6c3")
S_ASH_B = pal_color("#c5c7c4")
S_LIME = pal_color("#d9d2be")
S_ALAB = pal_color("#dee0dd")
S_WHT = pal_color("#f7fdff")

# Warm weathered marble, taupe mortar & sandstone ramp
P_EARTH = pal_color("#867972")
P_WARM0 = pal_color("#9a8c81")
P_TAUPE = pal_color("#b1a094")
P_SAND = pal_color("#c8b5a8")
P_MARB0 = pal_color("#e5d4c3")
P_MARB1 = pal_color("#ebd5c5")
P_MARB_HI = pal_color("#f4ddcc")
FL_ROSE = pal_color("#e8d2d2")
FL_BLUSH = pal_color("#c4b1b1")

# Lush creeping moss, ivy & wild fern green ramp
G0 = pal_color("#3f723e")
G1 = pal_color("#618c3b")
G2 = pal_color("#6e9943")
G3 = pal_color("#729c44")
G4 = pal_color("#7aa34b")
G5 = pal_color("#84ab52")
G6 = pal_color("#8bb14e")

# Seasoned oak timber, splintered rafters, tarnished bronze & gold accents
W0 = pal_color("#1e150a")
W1 = pal_color("#22150c")
W2 = pal_color("#312210")
W3 = pal_color("#452a17")
W4 = pal_color("#573921")
W5 = pal_color("#6f4725")
W6 = pal_color("#885a26")
W7 = pal_color("#ae6930")
W_BRASS = pal_color("#c69250")
G_GOLD = pal_color("#fbc10d")
G_PALE = pal_color("#f0df97")

COMMON_RUIN_TAGS = [
    "버들항",
    "고대유적",
    "폐허",
    "이끼유적",
    "단차",
    "공간감",
    "beodeul",
    "ancient",
    "ruins",
    "overgrown",
    "mossy",
]


class GridCanvas:
    """Deterministic 16px-grid RGBA pixel canvas with strict 2-layer guards."""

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
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.px(x, y, col)

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.arr, mode="RGBA")

    def to_overlay_image(self, label: str = "overlay") -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"{label}: sub-cell ({tx},{ty}) is 100% opaque; must keep transparent pixels"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 6 SIGNATURE ANCIENT RUIN & CRYPT PARTS (`c68_*`)
# =============================================================================


def make_c68_addon_broken_fluted_col_1x2() -> Image.Image:
    """`c68_addon_broken_fluted_col_1x2` (`1x2`): cracked classical fluted marble broken column."""
    cv = GridCanvas(1, 2)

    # 1. Grounded Attic marble plinth & torus molding (`x=1..14, y=25..30`)
    cv.hline(1, 14, 30, I0)
    cv.rect(1, 28, 13, 29, P_TAUPE)
    cv.hline(1, 12, 28, S_WHT)
    cv.vline(13, 28, 29, I2)
    # Curved torus rings (`x=2..12, y=25..27`)
    cv.hline(2, 12, 27, I2)
    cv.hline(2, 11, 26, S_ALAB)
    cv.hline(3, 11, 25, S_WHT)
    cv.px(12, 25, S_MID)
    cv.px(12, 26, S_DK)

    # 2. Fluted white-marble shaft (`x=3..11, y=9..24`) with jagged diagonal fracture top
    fracture_top = {3: 12, 4: 11, 5: 9, 6: 8, 7: 9, 8: 7, 9: 8, 10: 10, 11: 11}
    for x in range(3, 12):
        yt = fracture_top[x]
        for y in range(yt, 25):
            if y == yt:
                # Sunlit fractured marble core rim
                col = S_WHT if x <= 8 else S_LIME
            elif y == yt + 1:
                col = P_MARB_HI if x <= 7 else P_TAUPE
            elif x == 3:
                col = S_WHT
            elif x == 11:
                col = I2
            elif x in (5, 7, 9):
                # Recessed vertical classical flutes
                col = P_TAUPE if x == 5 else (P_WARM0 if x == 7 else I3)
            else:
                # Sunlit & midtone arris ridges between flutes (`x=4, 6, 8, 10`)
                col = S_WHT if x == 4 else (S_ALAB if x == 6 else (S_LIME if x == 8 else S_MID))
            cv.px(x, y, col)

    # Horizontal drum joint seam (`y=18`) + diagonal structural crack (`y=13..20`)
    cv.hline(3, 11, 18, P_WARM0)
    cv.px(3, 18, S_ALAB)
    cv.px(11, 18, I1)
    for cx, cy in ((5, 13), (6, 14), (6, 15), (7, 16), (8, 17), (8, 19), (9, 20)):
        cv.px(cx, cy, I1)

    # 3. Creeping moss cushion & tiny white blossom on fractured column top (`x=3..9, y=6..11`)
    moss_pts = [
        (4, 10, G1), (5, 8, G3), (5, 9, G0), (6, 7, G5), (6, 8, G2),
        (7, 7, G6), (7, 8, G1), (8, 6, G4), (8, 7, G2), (3, 27, G1), (4, 27, G3),
    ]
    for mx, my, mc in moss_pts:
        cv.px(mx, my, mc)
    cv.px(6, 6, S_WHT)
    cv.px(7, 6, G_PALE)

    # 4. Tumbled fluted drum wedge resting solidly at right foot (`x=10..14, y=26..29`)
    cv.rect(10, 27, 14, 29, S_MID)
    cv.hline(10, 13, 26, S_ALAB)
    cv.px(11, 27, S_LIME)
    cv.px(14, 28, I1)
    cv.px(14, 29, I0)

    return cv.to_overlay_image("c68_addon_broken_fluted_col_1x2")


def make_c68_mossy_arch_cavity_2x2() -> Image.Image:
    """`c68_mossy_arch_cavity_2x2` (`2x2`): overgrown mossy weathered stone arch doorway (`role=door_cavity`).

    Inner doorway void `x=7..24, y=4..28` aligns pixel-for-pixel with `door_arch_weathered_f0`
    and `door_arch_iron_f0` (`x=7..24, y=4..28`).
    """
    cv = GridCanvas(2, 2)

    for y in range(1, 32):
        if y <= 2:
            ox0, ox1 = 7, 24
        elif y <= 4:
            ox0, ox1 = 5, 26
        elif y <= 7:
            ox0, ox1 = 3, 28
        else:
            ox0, ox1 = 2, 29

        if y < 4 or y > 28:
            ix0, ix1 = 99, -1
        elif y == 4:
            ix0, ix1 = 10, 21
        elif y == 5:
            ix0, ix1 = 8, 23
        else:
            ix0, ix1 = 7, 24

        for x in range(ox0, ox1 + 1):
            if ix0 <= x <= ix1:
                # Deep pitch-dark crypt/ruin interior threshold (visible when door opens)
                cv.px(x, y, B_INDIGO0 if (y <= 6 and (x + y) % 3 == 0) else B_ABYSS)
            elif y >= 29:
                # Cracked mossy stone threshold step (`y=29..31`)
                if y == 29:
                    col = S_LIME if 6 <= x <= 21 else S_ASH_A
                elif y == 30:
                    col = G1 if x in (5, 6, 24, 25) else S_MID
                else:
                    col = I0
                cv.px(x, y, col)
            elif x in (ox0, ox1) or y == 1:
                # Material-tinted stone outer border (chipped notch at x=29, y=13..14)
                if x == 29 and y in (13, 14):
                    continue
                cv.px(x, y, I0 if x == ox1 else I1)
            elif 14 <= x <= 17 and 1 <= y <= 4:
                # Split trapezoidal ancient keystone at arch crown
                if x == 16 and y in (2, 3):
                    col = I1  # vertical fracture crack through keystone
                else:
                    col = S_WHT if x <= 15 else S_LIME
                cv.px(x, y, col)
            else:
                # Radial stone voussoirs & weathered ashlar jamb blocks
                mortar_row = y in (9, 14, 19, 24)
                if mortar_row:
                    col = I2 if x > 16 else S_DK
                elif x < 16:
                    col = S_ALAB if (x == ox0 + 1 or y <= 4) else (S_LIME if (x + y) % 5 != 0 else P_TAUPE)
                else:
                    col = I2 if x == ox1 - 1 else (S_MID if (x + y) % 4 != 0 else S_MOSS_GR)
                cv.px(x, y, col)

    # Trailing emerald ivy & moss garlands draping over upper-left arch & lower-right jamb
    ivy_clusters = [
        # Upper-left arch shoulder garland (`x=2..12, y=2..16`)
        (6, 2, G2), (7, 2, G5), (8, 2, G3), (9, 3, G6), (10, 3, G2), (11, 3, G0),
        (4, 4, G3), (5, 4, G5), (6, 4, G1), (7, 4, G0), (8, 4, G4),
        (3, 5, G2), (4, 5, G6), (5, 5, G3), (6, 5, G0),
        (3, 6, G1), (4, 6, G4), (5, 6, G2), (6, 6, G0),
        (2, 7, G0), (3, 7, G5), (4, 7, G2), (5, 7, G0),
        (3, 8, G3), (4, 8, G6), (5, 8, G1),
        (3, 9, G1), (4, 9, G4), (4, 10, G2), (5, 10, G0),
        (3, 11, G3), (4, 11, G5), (3, 12, G1), (4, 13, G2), (3, 14, G0), (4, 15, G3),
        # Keystone & upper-right moss tufts
        (13, 2, G1), (18, 2, G2), (19, 3, G4), (20, 3, G1),
        # Lower-right jamb creeping moss (`x=25..28, y=20..28`)
        (26, 20, G2), (27, 21, G4), (26, 22, G1), (27, 22, G5), (28, 23, G0),
        (25, 24, G2), (26, 25, G4), (27, 25, G1), (25, 26, G5), (26, 27, G2), (27, 27, G0),
        (4, 27, G2), (5, 28, G4), (6, 28, G0),
    ]
    for vx, vy, vc in ivy_clusters:
        cv.px(vx, vy, vc)

    return cv.to_overlay_image("c68_mossy_arch_cavity_2x2")


def make_c68_addon_rune_stele_2x2() -> Image.Image:
    """`c68_addon_rune_stele_2x2` (`2x2`): ancient weathered rune monolith stele & votive plinth."""
    cv = GridCanvas(2, 2)

    # 1. Grounded stepped basalt & mossy limestone ritual plinth (`x=2..29, y=25..30`)
    cv.hline(2, 29, 30, I0)
    cv.rect(2, 27, 29, 29, I2)
    cv.hline(2, 27, 27, S_ASH_A)
    cv.rect(5, 25, 26, 27, S_DK)
    cv.hline(5, 25, 25, S_LIME)
    cv.vline(29, 27, 29, I0)

    # 2. Tapered weathered dark-basalt monolith stele (`x=8..23, y=2..24`) with chipped right notch
    for y in range(2, 25):
        if y <= 5:
            x0 = 8 + (6 - y)
            x1 = 23 - (6 - y)
        else:
            x0, x1 = 8, 23
        # Battle-weathered chipped notch at upper-right (`y=5..8`)
        if 5 <= y <= 7:
            x1 -= (8 - y)
        for x in range(x0, x1 + 1):
            if x == x0:
                col = S_ASH_A if y > 4 else S_WHT
            elif x == x1:
                col = I0
            elif y == 2 or (y <= 5 and x == x0 + 1):
                col = S_WHT
            elif x == x0 + 1:
                col = S_LT if y % 4 != 0 else S_MID
            elif x == x1 - 1:
                col = I1
            elif 12 <= x <= 19 and 6 <= y <= 22:
                # Sunken dark-indigo carved inscription tablet panel
                col = B_INDIGO0 if (x + y) % 3 != 0 else B_SLATE_DK
            else:
                col = I2 if (x + y) % 2 == 0 else I4
            cv.px(x, y, col)

    # 3. Luminous cerulean & lavender ancient runic glyphs down central register (`x=13..18, y=7..21`)
    # Solar-eye header glyph (`y=7..9`)
    cv.hline(14, 17, 7, T_CYAN)
    cv.px(13, 8, B_LAV)
    cv.px(15, 8, S_WHT)
    cv.px(16, 8, T_CYAN)
    cv.px(18, 8, B_RUNE_HI)
    cv.hline(14, 17, 9, B_RUNE_HI)
    # Three tiered angular elder runes (`y=11..21`)
    rune_coords = [
        (14, 11, T_CYAN), (15, 11, S_WHT), (17, 11, B_LAV),
        (15, 12, T_CYAN), (16, 12, B_RUNE_HI),
        (13, 13, B_LAV), (15, 13, T_CYAN), (18, 13, T_CYAN),
        (14, 15, B_LAV_HI), (16, 15, T_CYAN), (17, 15, S_WHT),
        (15, 16, T_CYAN), (13, 17, B_RUNE_HI), (16, 17, B_LAV), (18, 17, B_RUNE),
        (14, 19, T_CYAN), (15, 19, B_LAV_HI), (17, 19, T_CYAN),
        (15, 20, S_WHT), (16, 20, B_RUNE_HI), (14, 21, B_RUNE_HI), (17, 21, B_LAV),
    ]
    for rx, ry, rc in rune_coords:
        cv.px(rx, ry, rc)

    # Diagonal age crack across stele waist (`y=13..15`)
    cv.px(9, 13, I0)
    cv.px(10, 14, I0)
    cv.px(11, 14, I1)
    cv.px(20, 16, I0)
    cv.px(21, 17, I0)

    # 4. Cracked stone votive bowl on left plinth (`x=3..7, y=23..26`) + lush moss cushions
    cv.hline(3, 7, 24, S_ALAB)
    cv.rect(3, 25, 7, 26, S_MID)
    cv.px(5, 24, T_CYAN)  # rainwater / mana dew gleam inside bowl
    cv.px(7, 25, I1)
    for mx, my, mc in [
        (8, 24, G1), (9, 23, G4), (9, 24, G2), (10, 24, G0),
        (21, 24, G2), (22, 23, G5), (22, 24, G1), (23, 25, G3), (24, 25, G0),
        (10, 3, G2), (11, 2, G5), (11, 3, G1), (3, 28, G2), (4, 28, G4), (26, 28, G1),
    ]:
        cv.px(mx, my, mc)

    return cv.to_overlay_image("c68_addon_rune_stele_2x2")


def make_c68_roof_collapsed_skylight_3x2() -> Image.Image:
    """`c68_roof_collapsed_skylight_3x2` (`3x2`): collapsed-timber skylight breach framed on roof deck.

    Positioned at `x=3..44, y=10..30` so when stamped at `y = y_north` of any `deck_rows >= 2`
    flat roof, `y=0..9` stays transparent over the north parapet coping (`y=6..9`) and `y=10..30`
    sits cleanly inside the 3/4 roof deck!
    """
    cv = GridCanvas(3, 2)

    # 1. Raised 3/4 weathered limestone & oxidized-copper roof curb (`x=3..44, y=10..29`)
    cv.hline(4, 44, 30, I0)
    cv.vline(44, 12, 30, I0)
    cv.rect(3, 10, 43, 29, S_MID)
    # Sunlit north & west curb bevels
    cv.hline(3, 43, 10, S_WHT)
    cv.hline(4, 42, 11, S_LIME)
    cv.vline(3, 10, 29, S_ALAB)
    cv.vline(4, 11, 28, S_LIME)
    # South curb front skirt (`y=26..29`) for crisp 3/4 roof curb thickness
    cv.hline(3, 43, 26, S_WHT)
    cv.hline(3, 43, 27, P_TAUPE)
    cv.hline(3, 43, 28, S_DK)
    cv.hline(3, 43, 29, I1)
    # Oxidized patinated copper flashing collar (`x=5..41, y=12..25`)
    cv.rect(5, 12, 41, 25, T_PATINA)
    cv.hline(5, 41, 12, T_CYAN)
    cv.vline(5, 12, 25, T_CYAN)

    # 2. Inner skylight well (`x=6..40, y=13..24`)
    # Left Bay (`x=6..18`): surviving cracked verdigris-copper & dusty glass panes
    for y in range(13, 25):
        for x in range(6, 19):
            if x == 12 or y == 19:
                col = T_PATINA if x == 12 else T_DK
            elif (x + y) in (23, 24, 33):
                col = S_WHT if (x + y) == 23 else B_LAV
            else:
                col = T_DK if (x + y) % 2 == 0 else B_SLATE_DK
            cv.px(x, y, col)
    # Jagged glass shard edge along x=19..21 where glass shattered away
    jagged_glass = [(19, 13), (20, 14), (19, 15), (21, 19), (20, 20), (19, 21), (20, 23), (19, 24)]
    for gx, gy in jagged_glass:
        cv.px(gx, gy, S_WHT if gy % 2 == 0 else T_CYAN)

    # Center & Right Bays (`x=19..40, y=13..24`): collapsed abyssal breach + splintered oak rafters!
    for y in range(13, 25):
        for x in range(19, 41):
            if (x, y) in jagged_glass:
                continue
            if y <= 14:
                col = I1 if (x + y) % 3 != 0 else I2
            elif y == 15:
                col = B_INDIGO0
            else:
                col = B_ABYSS
            cv.px(x, y, col)

    # Splintered oak roof rafters & broken purlin jutting into the collapsed void
    cv.hline(19, 33, 17, W_BRASS)
    cv.hline(19, 35, 18, W6)
    cv.hline(19, 32, 19, W2)
    cv.px(36, 18, W7)
    for ry in range(13, 23):
        cv.px(25, ry, W_BRASS if ry < 18 else W7)
        cv.px(26, ry, W5)
        cv.px(27, ry, W1)
    for ry in range(19, 25):
        cv.px(34, ry, W7)
        cv.px(35, ry, W4)
        cv.px(36, ry, W1)
    cv.px(34, 18, W_BRASS)

    # 3. Crumbled curb gap on south-east (`x=31..38, y=25..28`) + wild ferns & moss
    cv.rect(32, 26, 38, 28, I2)
    cv.hline(33, 37, 25, S_MID)
    for mx, my, mc in [
        (4, 11, G2), (5, 10, G5), (5, 11, G1), (6, 11, G3),
        (30, 25, G2), (31, 24, G5), (31, 25, G1), (32, 25, G0),
        (38, 24, G4), (39, 23, G6), (39, 24, G2), (40, 25, G1), (41, 26, G3),
        (21, 13, G1), (22, 12, G4), (22, 13, G2),
    ]:
        cv.px(mx, my, mc)

    return cv.to_overlay_image("c68_roof_collapsed_skylight_3x2")


def make_c68_win_ivy_sarcophagus_2w() -> Image.Image:
    """`c68_win_ivy_sarcophagus_2w` (`2x2`): ivy-draped arched stone sarcophagus wall niche (`role=window`)."""
    cv = GridCanvas(2, 2)

    # 1. Molded Romanesque arched wall niche surround (`x=2..29, y=2..28`)
    for y in range(2, 29):
        for x in range(2, 30):
            if y < 12:
                dx = (x - 15.5) / 13.5
                dy = (y - 12.0) / 10.0
                if dx * dx + dy * dy > 1.05:
                    continue
            if x in (2, 29) or y == 2:
                col = I0 if x == 29 else I1
            elif y < 12:
                dx = (x - 15.5) / 10.2
                dy = (y - 12.0) / 7.5
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    col = B_ABYSS if y < 10 else B_INDIGO0
                else:
                    col = S_WHT if (x < 16 and y <= 7) else (S_LIME if x < 18 else S_MID)
            elif 5 <= x <= 26 and y <= 26:
                col = B_ABYSS if y < 16 else B_SLATE_DK
            else:
                col = S_ALAB if x <= 4 else (S_MID if x >= 27 else S_LIME)
            cv.px(x, y, col)

    # Projecting molded stone niche sill (`x=2..29, y=27..29`)
    cv.hline(2, 29, 27, S_WHT)
    cv.hline(2, 29, 28, P_TAUPE)
    cv.hline(3, 29, 29, I0)

    # 2. Sculpted limestone sarcophagus chest & beveled effigy lid (`x=6..25, y=15..26`)
    # Beveled tomb lid (`y=15..17`)
    cv.hline(7, 24, 15, S_WHT)
    cv.hline(6, 25, 16, S_LIME)
    cv.hline(6, 25, 17, I1)
    # Carved chest body (`x=7..24, y=18..26`) with 3 recessed relief panels
    cv.rect(7, 18, 24, 26, S_ASH_A)
    cv.vline(7, 18, 26, S_WHT)
    cv.vline(24, 18, 26, I2)
    cv.hline(7, 24, 26, I1)
    for px0 in (9, 14, 19):
        cv.rect(px0, 19, px0 + 3, 24, P_WARM0)
        cv.vline(px0 + 3, 19, 24, S_ALAB)
    # Tiny gilded/carved cross relief in central sarcophagus panel (`x=15..16, y=20..23`)
    cv.vline(15, 20, 23, G_PALE)
    cv.hline(14, 16, 21, G_PALE)

    # 3. Cascading ivy vine & pale memorial blossoms (`x=2..14, y=3..22` & sill)
    ivy_pts = [
        (5, 4, G2), (6, 3, G5), (7, 3, G3), (8, 4, G6), (9, 4, G1),
        (3, 6, G3), (4, 5, G5), (5, 5, G1), (6, 5, G4), (7, 6, G0),
        (2, 8, G1), (3, 7, G6), (4, 7, G2), (5, 8, G4), (6, 9, G0),
        (3, 9, G2), (4, 10, G5), (5, 11, G1), (3, 11, G4),
        (4, 12, G3), (5, 13, G6), (4, 14, G1), (5, 15, G2),
        (6, 16, G4), (7, 17, G2), (8, 18, G1),
        (22, 25, G2), (23, 24, G4), (23, 25, G1), (25, 26, G3),
    ]
    for vx, vy, vc in ivy_pts:
        cv.px(vx, vy, vc)
    # Pale rose memorial blossoms on sarcophagus lid & sill
    cv.px(4, 8, FL_ROSE)
    cv.px(19, 15, FL_ROSE)
    cv.px(20, 15, S_WHT)

    return cv.to_overlay_image("c68_win_ivy_sarcophagus_2w")


def make_c68_crown_ruined_watchtower_4x3() -> Image.Image:
    """`c68_crown_ruined_watchtower_4x3` (`4x3`, `64x48`): moss-capped ruined watchtower parapet crown.

    Features:
      - `y=2..11`: Jagged weathered north battlements with collapsed right merlon & lush moss caps.
      - `y=12..29`: Full **18px** visible 3/4 cracked flagstone watchtower deck (`>=12-16px` rule!)
        with dark iron trapdoor hatch (`x=10..21, y=16..24`) and spilled rubble blocks.
      - `y=30..47`: Broken south stone parapet (`x=0..63`) + corbelled machicolation cornice sitting
        100% flush onto any `4w` (`64px`) basalt/granite/stone tower shaft (`x=0..63`).
    """
    cv = GridCanvas(4, 3)

    # 1. North broken stone merlons (`y=2..11`, 3 merlons + broken right stump)
    merlon_spans = [
        (0, 13, 3),    # NW corner merlon
        (18, 30, 3),   # North-left merlon
        (35, 46, 5),   # Partially chipped north-right merlon
        (52, 63, 7),   # Collapsed NE corner stump
    ]
    # Continuous low north breastwork base (`x=0..63, y=8..11`)
    cv.rect(0, 8, 63, 11, S_MID)
    cv.hline(0, 63, 8, S_ALAB)
    cv.hline(0, 63, 11, I1)
    for x0, x1, y_top in merlon_spans:
        cv.rect(x0, y_top, x1, 10, S_LT)
        cv.hline(x0, x1, y_top, S_WHT)
        cv.hline(x0, x1, y_top + 1, S_LIME)
        cv.vline(x0, y_top, 10, S_ALAB)
        cv.vline(x1, y_top, 10, I1)
    cv.vline(0, 3, 47, I1)
    cv.vline(63, 7, 47, I0)

    # 2. Full 3/4 Cracked Flagstone Watchtower Roof Deck (`x=0..63, y=12..39`, backing south breach!)
    for y in range(12, 40):
        for x in range(0, 64):
            if x == 0:
                col = S_ALAB if y < 22 else S_LT
            elif x == 63:
                col = I0
            elif x in (1, 2):
                # West side parapet top coping (`x=1..2`)
                col = S_WHT if x == 1 else S_MID
            elif x in (61, 62):
                # East side parapet top coping (`x=61..62`)
                col = S_LT if x == 61 else I2
            elif y in (17, 23, 29) or (x % 12 == 0 and y % 6 < 5):
                # Weathered stone flagstone mortar grid
                col = I3 if (x + y) % 2 == 0 else S_DK
            else:
                tone = (x // 12 + y // 6) % 3
                col = S_LIME if tone == 0 else (S_ASH_A if tone == 1 else P_TAUPE)
            cv.px(x, y, col)

    # Iron-bound timber stair hatch on west deck (`x=9..21, y=16..24`)
    cv.rect(9, 16, 21, 24, W2)
    cv.hline(9, 20, 16, S_LT)
    cv.rect(10, 17, 20, 23, W4)
    for hx in (12, 15, 18):
        cv.vline(hx, 17, 23, W2)
    cv.hline(10, 20, 18, I1)
    cv.hline(10, 20, 22, I1)
    cv.px(19, 20, G_PALE)  # iron/brass pull ring

    # Diagonal deck fracture + tumbled masonry blocks on east deck (`x=42..57, y=18..27`)
    for cx, cy in ((28, 14), (29, 15), (30, 16), (30, 17), (31, 18), (32, 19), (33, 20)):
        cv.px(cx, cy, I1)
    cv.rect(45, 20, 50, 23, S_MID)
    cv.hline(45, 49, 20, S_ALAB)
    cv.hline(45, 50, 23, I1)
    cv.rect(52, 23, 56, 26, S_DK)
    cv.hline(52, 55, 23, S_LIME)

    # 3. Broken South Battlement Parapet (`x=0..63, y=30..41`) with jagged breach at `x=35..51`
    south_top: dict[int, int] = {}
    for x in range(0, 64):
        if x <= 13:
            south_top[x] = 30
        elif x <= 17:
            south_top[x] = 33  # intact embrasure
        elif x <= 31:
            south_top[x] = 30
        elif x <= 52:
            # Jagged collapsed parapet breach dipping down to y=38!
            dip = [32, 33, 35, 36, 37, 38, 38, 37, 38, 38, 37, 36, 37, 36, 35, 34, 34, 33, 32, 31, 31]
            south_top[x] = dip[x - 32]
        else:
            south_top[x] = 31

    for x, yt in south_top.items():
        for y in range(yt, 42):
            if x == 0:
                col = I1
            elif x == 63:
                col = I0
            elif y == yt:
                col = S_WHT if x < 34 else S_LIME
            elif y == yt + 1:
                col = S_ASH_A if x < 42 else S_LT
            elif y == 41:
                col = I1
            elif (x + (y // 3) * 5) % 8 == 0 or y in (35, 38):
                col = I3
            else:
                col = S_LT if x < 28 else (S_MID if x < 48 else S_DK)
            cv.px(x, y, col)

    # 4. Corbelled Stone Machicolation Band & Deep Eave Shadow (`x=0..63, y=42..47`)
    cv.rect(0, 42, 63, 47, I1)
    cv.hline(0, 63, 42, S_ASH_A)
    cv.hline(0, 63, 47, I0)
    for bx in range(2, 61, 6):
        # Projecting stone corbel brackets (`3px` wide) with dark murder-hole shadow pockets between
        cv.hline(bx, bx + 2, 43, S_LT if bx < 38 else S_MID)
        cv.hline(bx, bx + 2, 44, S_MID if bx < 38 else S_DK)
        cv.hline(bx, bx + 2, 45, I2)
        cv.rect(bx + 3, 43, min(62, bx + 5), 46, B_ABYSS)

    # 5. Lush moss cushions capping north & south merlons + breach weeds
    moss_caps = [
        (3, 2, G3), (4, 2, G5), (5, 2, G2), (6, 3, G1), (7, 3, G4),
        (21, 2, G2), (22, 2, G6), (23, 2, G4), (24, 3, G1), (25, 3, G0),
        (46, 5, G3), (47, 6, G5), (48, 7, G2), (49, 7, G0),
        (4, 29, G2), (5, 29, G5), (6, 30, G1), (7, 30, G3),
        (37, 35, G4), (38, 34, G6), (38, 35, G2), (39, 36, G1), (40, 36, G0),
        (44, 35, G5), (45, 36, G2), (46, 36, G0), (50, 22, G2), (51, 22, G4),
    ]
    for mx, my, mc in moss_caps:
        cv.px(mx, my, mc)

    return cv.to_image()


def author_c68_parts() -> list[Path]:
    """Author & strictly verify all 6 `c68_*` signature ancient ruin & crypt parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    for stale in PARTS_DIR.glob("*.png"):
        stale.unlink()

    specs: list[tuple[str, Image.Image]] = [
        ("c68_addon_broken_fluted_col_1x2.png", make_c68_addon_broken_fluted_col_1x2()),
        ("c68_mossy_arch_cavity_2x2.png", make_c68_mossy_arch_cavity_2x2()),
        ("c68_addon_rune_stele_2x2.png", make_c68_addon_rune_stele_2x2()),
        ("c68_roof_collapsed_skylight_3x2.png", make_c68_roof_collapsed_skylight_3x2()),
        ("c68_win_ivy_sarcophagus_2w.png", make_c68_win_ivy_sarcophagus_2w()),
        ("c68_crown_ruined_watchtower_4x3.png", make_c68_crown_ruined_watchtower_4x3()),
    ]
    saved: list[Path] = []
    for fname, im in specs:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=False))
    return saved


# =============================================================================
# PART B — SHARED ROOF DECK, EAVE & DOOR HELPERS
# =============================================================================


def _ruin_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    deck_variants: list[str],
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
    skip_south_cols: set[int] | None = None,
) -> list[dict[str, Any]]:
    """Stamp a stone-parapet 3/4 flat roof (`deck_rows >= 1` => `16-48px` visible deck!).

    Whenever `skip_south_cols` omits south parapet tiles, `c22_roof_parapet_gap_2x1` can be
    placed there over the opaque deck slab for a crisp crumbled parapet breach.
    """
    assert deck_rows >= 1, "Every flat/broken roof must expose >= 16px of 3/4 roof deck"
    stamps: list[dict[str, Any]] = []
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    skip_s = skip_south_cols or set()

    stamps.append(
        {"part": "rd_parapet_north_nw_1x1" if west_parapet else "rd_parapet_north_m_1x1", "x": x0, "y": y_north}
    )
    for cx in range(x0 + 1, x1):
        stamps.append({"part": "rd_parapet_north_m_1x1", "x": cx, "y": y_north})
    stamps.append(
        {"part": "rd_parapet_north_ne_1x1" if east_parapet else "rd_parapet_north_m_1x1", "x": x1, "y": y_north}
    )

    n_var = len(deck_variants)
    for cy in range(y_north + 1, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": deck_variants[(cx * 3 + cy) % n_var], "x": cx, "y": cy})

    for cy in range(y_north + 1, y_south):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})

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


def _marble_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    deck_variants: list[str],
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
    skip_south_cols: set[int] | None = None,
) -> list[dict[str, Any]]:
    """Stamp a classical marble-parapet 3/4 flat roof (`deck_rows >= 1` => `16-48px` visible deck!)."""
    assert deck_rows >= 1, "Every flat/broken roof must expose >= 16px of 3/4 roof deck"
    stamps: list[dict[str, Any]] = []
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    skip_s = skip_south_cols or set()

    for cx in range(x0, x1 + 1):
        stamps.append({"part": "c19_parapet_marble_n", "x": cx, "y": y_north})

    n_var = len(deck_variants)
    for cy in range(y_north + 1, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": deck_variants[(cx * 3 + cy) % n_var], "x": cx, "y": cy})

    for cy in range(y_north + 1, y_south + 1):
        if west_parapet and not (cy == y_south and x0 in skip_s):
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet and not (cy == y_south and x1 in skip_s):
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})

    for cx in range(x0, x1 + 1):
        if cx not in skip_s:
            stamps.append({"part": "c19_parapet_marble_s", "x": cx, "y": y_south})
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


def _turf_log_eave_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c22_turf_eave_log_m", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _mossy_arch_door(x: int, y: int, *, iron: bool = False) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 2,
        "h": 2,
        "cavity": "c68_mossy_arch_cavity_2x2",
        "doorClosed": "door_arch_iron_f0" if iron else "door_arch_weathered_f0",
        "doorStrip": "door_arch_iron_strip",
    }


def _arch_door(x: int, y: int, *, weathered: bool = False) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 2,
        "h": 2,
        "cavity": "cavity_arch_2x2",
        "doorClosed": "door_arch_weathered_f0" if weathered else "door_arch_iron_f0",
        "doorStrip": "door_arch_iron_strip",
    }


def _double_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 2,
        "h": 2,
        "cavity": "cavity_double_2x2",
        "doorClosed": "door_tavern_double_f0",
        "doorStrip": "door_tavern_double_strip",
    }


def _single_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 1,
        "h": 2,
        "cavity": "cavity_single_1x2",
        "doorClosed": "door_oak_single_f0",
        "doorStrip": "door_oak_single_strip",
    }


# =============================================================================
# PART C — ASSEMBLE EXACTLY 20 DISTINCT RUINS, CRYPTS & ANCIENT SHRINES (`c68_*`)
# =============================================================================


def build_20_ruins_ancient_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    ruin_slabs = ["c22_slab_cracked_ruin_a", "c22_slab_cracked_ruin_b"]
    turf_slabs = ["c22_slab_turf_green_a", "c22_slab_turf_green_b"]
    moss_slabs = ["c13_slab_moss_a", "c13_slab_moss_b"]
    mossy_basalt_slabs = ["c32_slab_mossy_basalt_a", "c21_slab_basalt_flat_b"]
    basalt_slabs = ["c21_slab_basalt_flat_a", "c21_slab_basalt_flat_b"]
    granite_slabs = ["c21_slab_fort_stone_a", "c21_slab_fort_stone_b"]
    marble_slabs = ["c19_slab_marble_coffer_1x1", "c17_slab_marble_a"]
    sandstone_slabs = ["c41_slab_sandstone_1x1", "c22_slab_cracked_ruin_a"]
    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]
    timber_slabs = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]
    whitewash_slabs = ["c18_slab_whitewash_a", "c22_slab_cracked_ruin_b"]

    # =========================================================================
    # 01. `c68_mossy_wayside_ruin` — 이끼 낀 길가 석조 성소 유적 (6x6, small)
    #     Recessed Left 2w Broken-Column Buttress Cell (x=0..1, y=1..4, baseline y=4)
    #     + Forward Right (+1 south, baseline y=5) 4w Overgrown Wayside Shrine (x=2..5, y=0..5)
    # =========================================================================
    st_01: list[dict[str, Any]] = [
        *_ruin_parapet_deck(0, 1, 2, 1, ruin_slabs, east_parapet=False),
        {
            "macro": "wall_span",
            "x": 0, "y": 3, "w": 2,
            "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_m",
        },
        {"part": "c68_addon_broken_fluted_col_1x2", "x": 0, "y": 3},
        {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 2},
        # Forward Right (+1 south, baseline `y=5`) 4w Mossy Wayside Shrine (`x=2..5, y=0..5`)
        *_ruin_parapet_deck(2, 0, 4, 2, ruin_slabs, skip_south_cols={2, 3}),
        {"part": "tc2_roof_fern_2w", "x": 3, "y": 0},
        {"part": "c22_roof_parapet_gap_2x1", "x": 2, "y": 2},
        *_slate_eave_span(2, 3, 4, right_cap=True),
        {
            "macro": "wall_span",
            "x": 2, "y": 4, "w": 4,
            "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r",
        },
        {"part": "c68_mossy_arch_cavity_2x2", "x": 3, "y": 4},
        {"part": "mc_addon_ivy_wall_1x2", "x": 2, "y": 4},
        {"part": "addon_lantern_off", "x": 5, "y": 4},
    ]
    buildings.append({
        "id": "c68_mossy_wayside_ruin",
        "name": "이끼 낀 길가 석조 성소 유적",
        "enName": "Compact Mossy Wayside Ruin",
        "description": "부러진 대리석 홈기둥이 선 서쪽 석조 감실 앞으로 흉벽이 허물어지고 양치식물과 담쟁이가 뒤덮인 4칸 길가 아치 성소가 한 칸 돌출한 6x6 소형 유적.",
        "cat": "town",
        "interior": ["chapel", "cellar"],
        "tags": [*COMMON_RUIN_TAGS, "길가유적", "소형유적", "돌성소", "부러진기둥", "wayside", "shrine-ruin", "small", "town"],
        "width": 6,
        "height": 6,
        "stamps": st_01,
        "doorEvents": [_mossy_arch_door(3, 4)],
    })

    # =========================================================================
    # 02. `c68_overgrown_turf_root_bunker` — 초원 뗏장지붕 나무뿌리 벙커 유적 (8x7, medium)
    #     Forward Left 5w Lush Turf-Sod Root Bunker (x=0..4, y=1..6, baseline y=6, 32px turf deck!)
    #     + Recessed Right (-1 north, baseline y=5) 3w Sunken Stone Root Cellar (x=5..7, y=1..5)
    # =========================================================================
    st_02: list[dict[str, Any]] = [
        # Recessed Right (-1 north, baseline `y=5`) 3w Sunken Root Cellar (`x=5..7, y=1..5`)
        *_ruin_parapet_deck(5, 1, 3, 1, turf_slabs, west_parapet=False, east_parapet=True),
        *_turf_log_eave_span(5, 3, 3),
        {
            "macro": "wall_span",
            "x": 5, "y": 4, "w": 3,
            "left": "cf_wall_granite_mA", "mids": ["cf_wall_granite_mB"], "right": "cf_wall_granite_r",
        },
        {"part": "mc_win_cellar_grate_1w", "x": 6, "y": 4},
        {"part": "c10_addon_rubble_pile_2x1", "x": 6, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 2},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
        # Forward Left (+1 south, baseline `y=6`) 5w Overgrown Turf-Roof Root Bunker (`x=0..4, y=1..6`)
        *_ruin_parapet_deck(0, 1, 5, 2, turf_slabs, skip_south_cols={0, 1}),
        {"part": "tc2_roof_fern_2w", "x": 2, "y": 1},
        {"part": "c22_roof_parapet_gap_2x1", "x": 0, "y": 3},
        *_turf_log_eave_span(0, 4, 5),
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 5,
            "left": "cf_wall_granite_pl", "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "right": "cf_wall_granite_pr",
        },
        {"part": "tc2_vine_climb_1x2", "x": 0, "y": 5},
        {"part": "ruin_win_cracked_1w", "x": 1, "y": 5},
        {"part": "c68_mossy_arch_cavity_2x2", "x": 2, "y": 5},
        {"part": "mc_addon_ivy_wall_1x2", "x": 4, "y": 5},
    ]
    buildings.append({
        "id": "c68_overgrown_turf_root_bunker",
        "name": "초원 뗏장지붕 나무뿌리 벙커 유적",
        "enName": "Overgrown Turf-Roof Root Bunker",
        "description": "야생화와 양치식물이 무성한 초원 뗏장 평지붕과 통나무 처마 아래로 이끼 낀 석조 아치문과 지하 통풍 철창 별채가 단차 결합된 고대 나무뿌리 지하 벙커.",
        "cat": "town",
        "interior": ["cellar", "storeroom"],
        "tags": [*COMMON_RUIN_TAGS, "뗏장지붕", "초원지붕", "지하벙커", "토굴", "뿌리유적", "turf-roof", "bunker", "root-cellar", "town"],
        "width": 8,
        "height": 7,
        "stamps": st_02,
        "doorEvents": [_mossy_arch_door(2, 5)],
    })

    # =========================================================================
    # 03. `c68_gravekeepers_ivy_crypt_cottage` — 묘지기 담쟁이 오두막과 지하납골당 (10x8, medium w/ 2 doors)
    #     Forward Left 5w Mossy-Roof Gravekeeper's Ivy Cottage (x=0..4, y=0..7, baseline y=7)
    #     + Recessed Right (-1 north, baseline y=6) 5w Basalt Family Crypt (x=5..9, y=1..6)
    # =========================================================================
    st_03: list[dict[str, Any]] = [
        # Recessed Right (-1 north, baseline `y=6`) 5w Basalt Family Crypt (`x=5..9, y=1..6`)
        *_ruin_parapet_deck(5, 1, 5, 2, mossy_basalt_slabs, west_parapet=False),
        {"part": "c22_roof_crypt_obelisk_2x2", "x": 7, "y": 0},
        *_slate_eave_span(5, 4, 5, right_cap=True),
        {
            "macro": "wall_span",
            "x": 5, "y": 5, "w": 5,
            "left": "cf_wall_basalt_mA", "mids": ["cf_wall_basalt_mB", "cf_wall_basalt_mA"], "right": "cf_wall_basalt_r",
        },
        {"part": "c68_mossy_arch_cavity_2x2", "x": 6, "y": 5},
        {"part": "c32_addon_gravestones_2x1", "x": 8, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        # Forward Left (+1 south, baseline `y=7`) 5w Gravekeeper's Ivy Cottage (`x=0..4, y=0..7`)
        {"part": "mc_chimney_1x2", "x": 1, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 5, "left": "mc_roof_l", "mids": ["mc_roof_mA", "mc_roof_mB"], "right": "mc_roof_r"},
        {"part": "c43_dormer_moss_thatch_2x2", "x": 2, "y": 1},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 5, "left": "mc_wall_stucco2f_l", "mids": ["mc_wall_stucco2f_mA", "mc_wall_stucco2f_mB"], "right": "mc_wall_stucco2f_r"},
        {"part": "mc_win_ivy_lit_2w", "x": 1, "y": 4},
        {"part": "ruin_win_cracked_1w", "x": 3, "y": 4},
        {"macro": "band_span", "x": 0, "y": 5, "w": 5, "left": "mc_band_l", "mids": ["mc_band_m"], "right": "mc_band_r"},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 5, "left": "mc_wall_field1f_l", "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"], "right": "mc_wall_field1f_r"},
        {"part": "tc2_vine_climb_1x2", "x": 0, "y": 6},
        {"part": "addon_lantern_lit", "x": 1, "y": 6},
        {"part": "cavity_single_1x2", "x": 2, "y": 6},
        {"part": "c43_addon_woodshed_leanto_2x2", "x": 3, "y": 6},
    ]
    buildings.append({
        "id": "c68_gravekeepers_ivy_crypt_cottage",
        "name": "묘지기 담쟁이 오두막과 지하납골당",
        "enName": "Gravekeeper's Ivy Cottage & Crypt",
        "description": "이끼 지붕창과 등불이 켜진 묘지기의 야석 담쟁이 오두막 오른편으로 오벨리스크와 묘비석이 세워진 현무암 지하납골당이 한 칸 물러서 이어진 복합 유적.",
        "cat": "town",
        "interior": ["house", "cellar"],
        "tags": [*COMMON_RUIN_TAGS, "묘지기오두막", "납골당", "담쟁이집", "공동묘지", "gravekeeper", "cottage", "crypt", "ivy", "town"],
        "width": 10,
        "height": 8,
        "stamps": st_03,
        "doorEvents": [_single_door(2, 6), _mossy_arch_door(6, 5, iron=True)],
    })

    # =========================================================================
    # 04. `c68_noble_marble_mausoleum` — 귀족 백대리석 영묘와 제례 항아리 (10x8, large)
    #     Recessed 10w Coffered-Marble Mausoleum Cella (x=0..9, y=1..6, baseline y=6, 32px marble deck!)
    #     + Forward Central (+1 south, baseline y=7) Symmetrical 4w Pediment Sepulchre Portico (x=3..6, y=2..7)
    # =========================================================================
    st_04: list[dict[str, Any]] = [
        *_marble_parapet_deck(0, 1, 10, 2, marble_slabs),
        {"part": "c20_roof_cypress_urn_1x2", "x": 1, "y": 0},
        {"part": "c20_roof_cypress_urn_1x2", "x": 8, "y": 0},
        {"macro": "band_span", "x": 0, "y": 4, "w": 10, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 10, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"part": "c68_win_ivy_sarcophagus_2w", "x": 0, "y": 5},
        {"part": "c07_addon_marble_urns_1x2", "x": 2, "y": 5},
        {"part": "c07_addon_marble_urns_1x2", "x": 7, "y": 5},
        {"part": "c68_win_ivy_sarcophagus_2w", "x": 8, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 5},
        # Forward Central (+1 south, baseline `y=7`) Symmetrical 4w Marble Pediment Portico (`x=3..6, y=2..7`)
        *_marble_parapet_deck(3, 3, 4, 1, marble_slabs),
        {"part": "rm_pediment_4w", "x": 3, "y": 2},
        {"macro": "band_span", "x": 3, "y": 5, "w": 4, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {"macro": "wall_span", "x": 3, "y": 6, "w": 4, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "c68_addon_broken_fluted_col_1x2", "x": 3, "y": 6},
        {"part": "cavity_arch_2x2", "x": 4, "y": 6},
        {"part": "ge_portico_col_1x2", "x": 6, "y": 6},
    ]
    buildings.append({
        "id": "c68_noble_marble_mausoleum",
        "name": "귀족 백대리석 영묘와 제례 항아리",
        "enName": "Noble Marble Mausoleum & Urns",
        "description": "담쟁이 석관 벽감과 사이프러스 제례 화병이 좌우 대칭을 이루는 백대리석 평지붕 본당 앞으로 부러진 홈기둥과 고전 박공 포티코가 정중앙 돌출한 귀족 가문 대영묘.",
        "cat": "town",
        "interior": ["chapel", "cellar"],
        "tags": [*COMMON_RUIN_TAGS, "영묘", "백대리석", "석관", "귀족무덤", "제례항아리", "mausoleum", "marble", "urns", "sepulchre", "town"],
        "width": 10,
        "height": 8,
        "stamps": st_04,
        "doorEvents": [_arch_door(4, 6)],
    })

    # =========================================================================
    # 05. `c68_sunken_stone_catacomb_entrance` — 침강한 석조 카타콤 지하묘지 입구 (10x8, large)
    #     U-Shaped Sunken Descent: Twin Forward 3w Basalt Monolith Pylons (x=0..2 & x=7..9, baseline y=7)
    #     + Recessed Central (-1 north, baseline y=6) 4w Sunken Catacomb Portal (x=3..6, y=1..6)
    # =========================================================================
    st_05: list[dict[str, Any]] = [
        # Recessed Central (-1 north, baseline `y=6`) 4w Sunken Catacomb Portal (`x=3..6, y=1..6`)
        *_ruin_parapet_deck(3, 1, 4, 2, ruin_slabs, skip_south_cols={4, 5}),
        {"part": "c32_roof_gargoyle_crest_2x1", "x": 4, "y": 3},
        *_slate_eave_span(3, 4, 4, right_cap=True),
        {
            "macro": "wall_span",
            "x": 3, "y": 5, "w": 4,
            "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "right": "cf_wall_basalt_pr",
        },
        {"part": "addon_lantern_lit", "x": 3, "y": 5},
        {"part": "c68_mossy_arch_cavity_2x2", "x": 4, "y": 5},
        {"part": "addon_lantern_off", "x": 6, "y": 5},
        {"part": "lf_ao_wing_seam_1x3", "x": 3, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 6, "y": 4},
        # Walkable sunken cracked flagstone approach court (`x=3..6, y=7` — center `x=4..5` clear!)
        {"part": "c22_slab_cracked_ruin_a", "x": 3, "y": 7},
        {"part": "c22_slab_cracked_ruin_b", "x": 4, "y": 7},
        {"part": "c22_slab_cracked_ruin_a", "x": 5, "y": 7},
        {"part": "c22_slab_cracked_ruin_b", "x": 6, "y": 7},
        # Forward Left 3w Basalt Pylon (`x=0..2, y=1..7`, baseline `y=7`)
        *_ruin_parapet_deck(0, 1, 3, 2, mossy_basalt_slabs, skip_south_cols={0, 1}),
        {"part": "c22_roof_parapet_gap_2x1", "x": 0, "y": 3},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 3, "left": "cf_wall_basalt_l", "mids": ["cf_wall_basalt_mA"], "right": "cf_wall_basalt_r"},
        {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 4},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 3, "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmA"], "right": "cf_wall_basalt_pr"},
        {"part": "c68_addon_rune_stele_2x2", "x": 0, "y": 6},
        # Forward Right 3w Basalt Pylon (`x=7..9, y=1..7`, baseline `y=7`)
        *_ruin_parapet_deck(7, 1, 3, 2, mossy_basalt_slabs),
        {"part": "c22_roof_crypt_obelisk_2x2", "x": 7, "y": 1},
        {"macro": "wall_span", "x": 7, "y": 4, "w": 3, "left": "cf_wall_basalt_l", "mids": ["cf_wall_basalt_mB"], "right": "cf_wall_basalt_r"},
        {"part": "tw_win_arrow_slit_1w", "x": 8, "y": 4},
        {"macro": "wall_span", "x": 7, "y": 6, "w": 3, "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmB"], "right": "cf_wall_basalt_pr"},
        {"part": "c32_addon_gravestones_2x1", "x": 7, "y": 7},
    ]
    buildings.append({
        "id": "c68_sunken_stone_catacomb_entrance",
        "name": "침강한 석조 카타콤 지하묘지 입구",
        "enName": "Sunken Stone Catacomb Entrance",
        "description": "고대 룬 비석과 오벨리스크가 지키는 좌우 전진 현무암 보루 사이로 금이 간 침강 석판 계단과 가고일 문장 지하 아치문이 깊숙이 내려앉은 카타콤 입구.",
        "cat": "town",
        "interior": ["cellar", "chapel"],
        "tags": [*COMMON_RUIN_TAGS, "카타콤", "지하묘지", "침강유적", "던전입구", "룬비석", "catacomb", "sunken", "crypt-entrance", "dungeon", "town"],
        "width": 10,
        "height": 8,
        "stamps": st_05,
        "doorEvents": [_mossy_arch_door(4, 5, iron=True)],
    })

    # =========================================================================
    # 06. `c68_broken_parapet_watchtower` — 무너진 흉벽의 고대 감시탑 유적 (8x10, large, castle)
    #     Forward Left 4w Soaring Ruined Watchtower Keep (x=0..3, y=0..9, baseline y=9)
    #     + Recessed Right (-1 north, baseline y=8) 4w Collapsed Guardhouse Annex (x=4..7, y=3..8)
    # =========================================================================
    st_06: list[dict[str, Any]] = [
        # Recessed Right (-1 north, baseline `y=8`) 4w Collapsed Guardhouse Annex (`x=4..7, y=3..8`)
        *_ruin_parapet_deck(4, 3, 4, 2, basalt_slabs, west_parapet=False, skip_south_cols={5, 6}),
        {"part": "c22_roof_parapet_gap_2x1", "x": 5, "y": 5},
        *_slate_eave_span(4, 6, 4, right_cap=True),
        {
            "macro": "wall_span",
            "x": 4, "y": 7, "w": 4,
            "left": "cf_wall_basalt_mA", "mids": ["cf_wall_basalt_mB", "cf_wall_basalt_mA"], "right": "cf_wall_basalt_r",
        },
        {"part": "ruin_win_boarded_2w", "x": 5, "y": 7},
        {"part": "c10_addon_rubble_pile_2x1", "x": 5, "y": 8},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
        # Forward Left (+1 south, baseline `y=9`) 4w Broken-Parapet Ruined Watchtower (`x=0..3, y=0..9`)
        {"part": "c68_crown_ruined_watchtower_4x3", "x": 0, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 3, "w": 4, "left": "cf_wall_basalt_l", "mids": ["cf_wall_basalt_mA", "cf_wall_basalt_mB"], "right": "cf_wall_basalt_r"},
        {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 3},
        {"part": "tw_win_arrow_slit_1w", "x": 2, "y": 3},
        {"macro": "band_span", "x": 0, "y": 5, "w": 4, "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r"},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 4, "left": "cf_wall_basalt_l", "mids": ["cf_wall_basalt_mB", "cf_wall_basalt_mA"], "right": "cf_wall_basalt_r"},
        {"part": "ruin_win_cracked_2w", "x": 1, "y": 6},
        {"macro": "wall_span", "x": 0, "y": 8, "w": 4, "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "right": "cf_wall_basalt_pr"},
        {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 8},
        {"part": "c68_mossy_arch_cavity_2x2", "x": 1, "y": 8},
        {"part": "c09_banner_shield_1x2", "x": 3, "y": 8},
    ]
    buildings.append({
        "id": "c68_broken_parapet_watchtower",
        "name": "무너진 흉벽의 고대 감시탑 유적",
        "enName": "Broken-Parapet Ruined Watchtower",
        "description": "이끼 덮인 부서진 성가퀴와 18px 석판 망루 갑판이 드러난 3층 현무암 감시탑 본체 오른편으로 판자 봉쇄된 붕괴 초소 별채가 한 칸 물러서 접지된 고대 감시탑 유적.",
        "cat": "castle",
        "interior": ["guard_room", "cellar"],
        "tags": [*COMMON_RUIN_TAGS, "감시탑", "망루유적", "초소유적", "흉벽", "성탑폐허", "watchtower", "broken-parapet", "tower-ruin", "castle"],
        "width": 8,
        "height": 10,
        "stamps": st_06,
        "doorEvents": [_mossy_arch_door(1, 8, iron=True)],
    })

    # =========================================================================
    # 07. `c68_cracked_aqueduct_shrine_ruin` — 균열된 고대 수도교 성소 유적 (11x9, large)
    #     Recessed Left 6w Ancient Aqueduct Arcade Span (x=0..5, y=2..7, baseline y=7)
    #     + Forward Right (+1 south, baseline y=8) 5w Water-Sanctum Ruin (x=6..10, y=1..8)
    # =========================================================================
    st_07: list[dict[str, Any]] = [
        # Recessed Left (-1 north, baseline `y=7`) 6w Ancient Aqueduct Channel & Arches (`x=0..5, y=2..7`)
        *_ruin_parapet_deck(0, 2, 6, 2, moss_slabs, east_parapet=False, skip_south_cols={2, 3}),
        {"part": "c22_roof_parapet_gap_2x1", "x": 2, "y": 4},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 6, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_mA"},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 6, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_m"},
        {"part": "c40_aqueduct_arch_pier_2x3", "x": 0, "y": 5},
        {"part": "c40_aqueduct_arch_pier_2x3", "x": 2, "y": 5},
        {"part": "c55_addon_pilgrim_fountain_2x2", "x": 4, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 5},
        # Forward Right (+1 south, baseline `y=8`) 5w Water-Nymph Aqueduct Shrine (`x=6..10, y=1..8`)
        *_marble_parapet_deck(6, 1, 5, 2, ruin_slabs, skip_south_cols={8, 9}),
        {"part": "tc2_roof_fern_2w", "x": 7, "y": 1},
        {"part": "c22_roof_parapet_gap_2x1", "x": 8, "y": 3},
        {"macro": "wall_span", "x": 6, "y": 4, "w": 5, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"part": "c68_win_ivy_sarcophagus_2w", "x": 7, "y": 4},
        {"part": "common_win_oculus_1w", "x": 9, "y": 4},
        {"macro": "band_span", "x": 6, "y": 6, "w": 5, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {"macro": "wall_span", "x": 6, "y": 7, "w": 5, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "c68_addon_broken_fluted_col_1x2", "x": 6, "y": 7},
        {"part": "c68_mossy_arch_cavity_2x2", "x": 7, "y": 7},
        {"part": "c68_addon_rune_stele_2x2", "x": 9, "y": 7},
    ]
    buildings.append({
        "id": "c68_cracked_aqueduct_shrine_ruin",
        "name": "균열된 고대 수도교 성소 유적",
        "enName": "Cracked Aqueduct Shrine Ruin",
        "description": "이끼 낀 고대 수도교 교각 아치와 성수 분수대가 이어진 수로 익랑 오른편으로 석관 부조 벽감과 룬 비석을 품은 2층 수로 성소가 한 칸 돌출한 수도교 유적.",
        "cat": "town",
        "interior": ["chapel", "cellar"],
        "tags": [*COMMON_RUIN_TAGS, "수도교", "수로성소", "교각아치", "분수유적", "aqueduct", "water-shrine", "arch-ruin", "town"],
        "width": 11,
        "height": 9,
        "stamps": st_07,
        "doorEvents": [_mossy_arch_door(7, 7)],
    })

    # =========================================================================
    # 08. `c68_abandoned_stone_watermill_ruin` — 버려진 석조 방앗간과 이끼 수차 유적 (11x9, large)
    #     Forward Left 7w Collapsed-Skylight Stone & Timber Millhouse (x=0..6, y=1..8, baseline y=8)
    #     + Recessed Right (-1 north, baseline y=7) 4w Mossy Granite Waterwheel Millrace (x=7..10, y=2..7)
    # =========================================================================
    st_08: list[dict[str, Any]] = [
        # Recessed Right (-1 north, baseline `y=7`) 4w Granite Millrace & Mossy Waterwheel (`x=7..10, y=2..7`)
        *_ruin_parapet_deck(7, 2, 4, 1, moss_slabs, west_parapet=False),
        {"part": "c32_roof_water_wheel_pump_2x2", "x": 8, "y": 1},
        *_slate_eave_span(7, 4, 4, right_cap=True),
        {"macro": "wall_span", "x": 7, "y": 5, "w": 4, "left": "cf_wall_granite_mA", "mids": ["cf_wall_granite_mB", "cf_wall_granite_mA"], "right": "cf_wall_granite_r"},
        {"macro": "wall_span", "x": 7, "y": 6, "w": 4, "left": "cf_wall_granite_pmA", "mids": ["cf_wall_granite_pmB", "cf_wall_granite_pmA"], "right": "cf_wall_granite_pr"},
        {"part": "c04_waterwheel_side_2x3", "x": 8, "y": 5},
        {"part": "mc_addon_ivy_wall_1x2", "x": 10, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
        # Forward Left (+1 south, baseline `y=8`) 7w Abandoned Stone Millhouse (`x=0..6, y=1..8`)
        *_ruin_parapet_deck(0, 1, 7, 2, timber_slabs, skip_south_cols={0, 1}),
        {"part": "c68_roof_collapsed_skylight_3x2", "x": 2, "y": 1},
        {"part": "c22_roof_parapet_gap_2x1", "x": 0, "y": 3},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 7, "left": "wt_wall_clap2f_l", "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"], "right": "wt_wall_clap2f_r"},
        {"part": "c38_win_hayloft_hoist_2x2", "x": 1, "y": 4},
        {"part": "ruin_win_boarded_2w", "x": 4, "y": 4},
        {"macro": "band_span", "x": 0, "y": 6, "w": 7, "left": "wt_band_l", "mids": ["wt_band_m"], "right": "wt_band_r"},
        {"macro": "wall_span", "x": 0, "y": 7, "w": 7, "left": "cf_wall_granite_pl", "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "right": "cf_wall_granite_pr"},
        {"part": "c16_addon_wagon_wheel_2x1", "x": 0, "y": 8},
        {"part": "cavity_double_2x2", "x": 2, "y": 7},
        {"part": "win_broken_2w", "x": 4, "y": 7},
        {"part": "tc2_vine_climb_1x2", "x": 6, "y": 7},
    ]
    buildings.append({
        "id": "c68_abandoned_stone_watermill_ruin",
        "name": "버려진 석조 방앗간과 이끼 수차 유적",
        "enName": "Abandoned Stone Mill & Mossy Wheel",
        "description": "서까래 천창이 내려앉은 평지붕과 다락 도르래·판자 봉쇄 창이 남은 방앗간 본동 옆으로 거대한 목조 수차가 달린 이끼 화강암 수로실이 단차 결합된 폐방앗간 유적.",
        "cat": "town",
        "interior": ["storeroom", "cellar"],
        "tags": [*COMMON_RUIN_TAGS, "폐방앗간", "수차유적", "물레방아", "버려진공방", "watermill", "mill-ruin", "waterwheel", "abandoned", "town"],
        "width": 11,
        "height": 9,
        "stamps": st_08,
        "doorEvents": [_double_door(2, 7)],
    })

    # =========================================================================
    # 09. `c68_ancient_obelisk_temple_sanctuary` — 고대 오벨리스크 거석 신전 성소 (12x9, large)
    #     Recessed 12w Sandstone & Limestone Sanctuary (x=0..11, y=2..7, baseline y=7, 32px deck!)
    #     + Forward Central (+1 south, baseline y=8) Symmetrical 4w Obelisk Pediment Pylon (x=4..7, y=0..8)
    # =========================================================================
    st_09: list[dict[str, Any]] = [
        *_marble_parapet_deck(0, 2, 12, 2, sandstone_slabs),
        {"part": "c22_roof_crypt_obelisk_2x2", "x": 1, "y": 1},
        {"part": "c57_addon_leyline_obelisk_2x2", "x": 9, "y": 1},
        {"macro": "band_span", "x": 0, "y": 5, "w": 12, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 12, "left": "cf_wall_sandstone_l", "mids": ["cf_wall_sandstone_mA", "cf_wall_sandstone_mB"], "right": "cf_wall_sandstone_r"},
        {"part": "c68_addon_rune_stele_2x2", "x": 1, "y": 6},
        {"part": "cf_win_sandstone_2w", "x": 9, "y": 6},
        {"part": "c10_addon_ancient_altar_2x1", "x": 8, "y": 7},
        {"part": "c55_addon_incense_tripod_1x2", "x": 11, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
        # Forward Central (+1 south, baseline `y=8`) Symmetrical 4w Obelisk Temple Pylon (`x=4..7, y=0..8`)
        *_marble_parapet_deck(4, 3, 4, 1, sandstone_slabs),
        {"part": "c40_pediment_civic_obelisk_4x4", "x": 4, "y": 0},
        {"macro": "band_span", "x": 4, "y": 5, "w": 4, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {"macro": "wall_span", "x": 4, "y": 6, "w": 4, "left": "cf_wall_sandstone_l", "mids": ["cf_wall_sandstone_mA", "cf_wall_sandstone_mB"], "right": "cf_wall_sandstone_r"},
        {"macro": "wall_span", "x": 4, "y": 7, "w": 4, "left": "cf_wall_sandstone_pl", "mids": ["cf_wall_sandstone_pmA", "cf_wall_sandstone_pmB"], "right": "cf_wall_sandstone_pr"},
        {"part": "c68_addon_broken_fluted_col_1x2", "x": 4, "y": 7},
        {"part": "c68_mossy_arch_cavity_2x2", "x": 5, "y": 7},
        {"part": "ge_portico_col_1x2", "x": 7, "y": 7},
    ]
    buildings.append({
        "id": "c68_ancient_obelisk_temple_sanctuary",
        "name": "고대 오벨리스크 거석 신전 성소",
        "enName": "Ancient Obelisk Temple Sanctuary",
        "description": "쌍둥이 비전 오벨리스크와 룬 비석·고대 제단이 늘어선 사암 평지붕 성소 정중앙으로 거대한 오벨리스크 박공 파일런 현관이 돌출한 고대 거석 신전 성소.",
        "cat": "town",
        "interior": ["chapel", "study"],
        "tags": [*COMMON_RUIN_TAGS, "오벨리스크", "거석신전", "고대성소", "사암유적", "룬성소", "obelisk", "temple-sanctuary", "monolith", "town"],
        "width": 12,
        "height": 9,
        "stamps": st_09,
        "doorEvents": [_mossy_arch_door(5, 7)],
    })

    # =========================================================================
    # 10. `c68_ruined_flatroof_observatory_keep` — 폐허가 된 평지붕 고대 천문대 아성 (11x10, large, castle)
    #     Forward Left 7w 026-Lineage Collapsed-Skylight Astrolabe Deck (x=0..6, y=3..9, baseline y=9)
    #     + Recessed Right (-1 north, baseline y=8) 4w Verdigris Astrolabe Dome Tower (x=7..10, y=0..8)
    # =========================================================================
    st_10: list[dict[str, Any]] = [
        # Recessed Right (-1 north, baseline `y=8`) 4w Ancient Observatory Dome Tower (`x=7..10, y=0..8`)
        *_marble_parapet_deck(7, 2, 4, 1, slate_slabs, west_parapet=False),
        {"part": "c57_dome_brass_astrolabe_4x3", "x": 7, "y": 0},
        {"macro": "wall_span", "x": 7, "y": 4, "w": 4, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"part": "c36_win_starchart_stained_2w", "x": 8, "y": 4},
        {"macro": "band_span", "x": 7, "y": 6, "w": 4, "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
        {"macro": "wall_span", "x": 7, "y": 7, "w": 4, "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "right": "cf_wall_basalt_pr"},
        {"part": "tw_win_arrow_slit_1w", "x": 8, "y": 7},
        {"part": "mc_addon_ivy_wall_1x2", "x": 10, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 7},
        # Forward Left (+1 south, baseline `y=9`) 7w Flat-Roof Ruined Observatory Hall (`x=0..6, y=3..9`)
        *_ruin_parapet_deck(0, 3, 7, 2, slate_slabs, skip_south_cols={0, 1}),
        {"part": "c68_roof_collapsed_skylight_3x2", "x": 1, "y": 3},
        {"part": "c17_roof_brass_telescope_2x2", "x": 4, "y": 3},
        {"part": "c22_roof_parapet_gap_2x1", "x": 0, "y": 5},
        *_slate_eave_span(0, 6, 7, right_cap=True),
        {"macro": "wall_span", "x": 0, "y": 7, "w": 7, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"macro": "wall_span", "x": 0, "y": 8, "w": 7, "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "right": "cf_wall_basalt_pr"},
        {"part": "c68_addon_rune_stele_2x2", "x": 0, "y": 8},
        {"part": "ruin_win_cracked_2w", "x": 2, "y": 7},
        {"part": "c68_mossy_arch_cavity_2x2", "x": 4, "y": 8},
        {"part": "addon_lantern_lit", "x": 6, "y": 8},
    ]
    buildings.append({
        "id": "c68_ruined_flatroof_observatory_keep",
        "name": "폐허가 된 평지붕 고대 천문대 아성",
        "enName": "Ruined Flat-Roof Observatory Keep",
        "description": "붕괴된 서까래 천창과 황동 망원경이 남은 026 계보 평지붕 관측 본관 오른편으로 청록 녹청 혼천의 돔과 성좌 스테인드글라스 탑이 한 칸 물러서 솟은 천문대 아성.",
        "cat": "castle",
        "interior": ["study", "library"],
        "tags": [*COMMON_RUIN_TAGS, "평지붕", "천문대유적", "고대관측소", "혼천의돔", "망원경", "observatory", "flatroof", "keep", "astrolabe", "castle"],
        "width": 11,
        "height": 10,
        "stamps": st_10,
        "doorEvents": [_mossy_arch_door(4, 8, iron=True)],
    })

    # =========================================================================
    # 11. `c68_ivy_romanesque_cloister_ruin` — 담쟁이 뒤덮인 로마네스크 회랑 수도원 유적 (12x9, large)
    #     Recessed Left 8w Overgrown Romanesque Cloister Walk (x=0..7, y=2..7, baseline y=7)
    #     + Forward Right (+1 south, baseline y=8) 4w Ruined Rose-Window Chapter Wing (x=8..11, y=1..8)
    # =========================================================================
    st_11: list[dict[str, Any]] = [
        *_ruin_parapet_deck(0, 2, 8, 2, moss_slabs, east_parapet=False, skip_south_cols={2, 3}),
        {"part": "tc2_roof_fern_2w", "x": 1, "y": 2},
        {"part": "c19_roof_bell_arch_2x2", "x": 5, "y": 1},
        {"part": "c22_roof_parapet_gap_2x1", "x": 2, "y": 4},
        *_slate_eave_span(0, 5, 8, right_cap=False),
        {"macro": "wall_span", "x": 0, "y": 6, "w": 8, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_m"},
        {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 6},
        {"part": "c55_arcade_cloister_bay_2x2", "x": 1, "y": 6},
        {"part": "c55_arcade_cloister_bay_2x2", "x": 3, "y": 6},
        {"part": "c68_win_ivy_sarcophagus_2w", "x": 5, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 5},
        # Forward Right (+1 south, baseline `y=8`) 4w Romanesque Chapter-House Gable (`x=8..11, y=1..8`)
        {"part": "mc_roof_l", "x": 8, "y": 1},
        {"part": "mc_roof_r", "x": 10, "y": 1},
        {"part": "cc_vestibule_gable_4x2", "x": 8, "y": 2},
        {"macro": "wall_span", "x": 8, "y": 4, "w": 4, "left": "mc_wall_stucco2f_l", "mids": ["mc_wall_stucco2f_mA", "mc_wall_stucco2f_mB"], "right": "mc_wall_stucco2f_r"},
        {"part": "cc_win_rose_chapel_2w", "x": 9, "y": 4},
        {"macro": "band_span", "x": 8, "y": 6, "w": 4, "left": "mc_band_l", "mids": ["mc_band_m"], "right": "mc_band_r"},
        {"macro": "wall_span", "x": 8, "y": 7, "w": 4, "left": "mc_wall_field1f_l", "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"], "right": "mc_wall_field1f_r"},
        {"part": "tc2_vine_climb_1x2", "x": 8, "y": 7},
        {"part": "c68_mossy_arch_cavity_2x2", "x": 9, "y": 7},
        {"part": "mc_addon_ivy_wall_1x2", "x": 11, "y": 7},
    ]
    buildings.append({
        "id": "c68_ivy_romanesque_cloister_ruin",
        "name": "담쟁이 뒤덮인 로마네스크 회랑 수도원 유적",
        "enName": "Ivy-Covered Romanesque Cloister Ruin",
        "description": "쌍열 아치 회랑과 담쟁이 석관 벽감·종루 아치가 이어진 이끼 평지붕 회랑 오른편으로 장미창 박공 참사회관 유적이 한 칸 전진한 로마네스크 수도원 유적.",
        "cat": "town",
        "interior": ["chapel", "library"],
        "tags": [*COMMON_RUIN_TAGS, "회랑유적", "수도원폐허", "로마네스크", "담쟁이회랑", "cloister", "romanesque", "abbey-ruin", "ivy", "town"],
        "width": 12,
        "height": 9,
        "stamps": st_11,
        "doorEvents": [_mossy_arch_door(9, 7)],
    })

    # =========================================================================
    # 12. `c68_weathered_ossuary_bell_crypt` — 풍화된 유골당과 고대 종루 납골 성소 (10x10, large)
    #     Recessed Left 6w Basalt Ossuary Sarcophagus Vault (x=0..5, y=3..8, baseline y=8)
    #     + Forward Right (+1 south, baseline y=9) 4w Ruined Bell-Crypt Tower (x=6..9, y=0..9)
    # =========================================================================
    st_12: list[dict[str, Any]] = [
        *_ruin_parapet_deck(0, 3, 6, 2, mossy_basalt_slabs, east_parapet=False, skip_south_cols={0, 1}),
        {"part": "c22_roof_crypt_obelisk_2x2", "x": 1, "y": 2},
        {"part": "c32_roof_gargoyle_crest_2x1", "x": 3, "y": 5},
        {"part": "c22_roof_parapet_gap_2x1", "x": 0, "y": 5},
        *_slate_eave_span(0, 6, 6, right_cap=False),
        {"macro": "wall_span", "x": 0, "y": 7, "w": 6, "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "right": "cf_wall_basalt_pmA"},
        {"part": "c68_win_ivy_sarcophagus_2w", "x": 1, "y": 7},
        {"part": "c68_win_ivy_sarcophagus_2w", "x": 3, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 6},
        # Forward Right (+1 south, baseline `y=9`) 4w Weathered Bell-Crypt Tower (`x=6..9, y=0..9`)
        {"part": "c68_crown_ruined_watchtower_4x3", "x": 6, "y": 0},
        {"part": "c19_roof_bell_arch_2x2", "x": 7, "y": 0},
        {"macro": "wall_span", "x": 6, "y": 3, "w": 4, "left": "cf_wall_basalt_l", "mids": ["cf_wall_basalt_mA", "cf_wall_basalt_mB"], "right": "cf_wall_basalt_r"},
        {"part": "rd_win_watchtower_belfry_2w", "x": 7, "y": 3},
        {"macro": "band_span", "x": 6, "y": 5, "w": 4, "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
        {"macro": "wall_span", "x": 6, "y": 6, "w": 4, "left": "cf_wall_basalt_l", "mids": ["cf_wall_basalt_mB", "cf_wall_basalt_mA"], "right": "cf_wall_basalt_r"},
        {"part": "mc_win_arch_chapel_1w", "x": 7, "y": 6},
        {"part": "mc_win_arch_chapel_1w", "x": 8, "y": 6},
        {"macro": "wall_span", "x": 6, "y": 8, "w": 4, "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "right": "cf_wall_basalt_pr"},
        {"part": "addon_lantern_lit", "x": 6, "y": 8},
        {"part": "c68_mossy_arch_cavity_2x2", "x": 7, "y": 8},
        {"part": "c07_addon_marble_urns_1x2", "x": 9, "y": 8},
    ]
    buildings.append({
        "id": "c68_weathered_ossuary_bell_crypt",
        "name": "풍화된 유골당과 고대 종루 납골 성소",
        "enName": "Weathered Ossuary & Bell Crypt",
        "description": "가고일 난간과 쌍둥이 석관 벽감이 새겨진 현무암 유골당 본실 오른편으로 장례 종루 아치와 무너진 흉벽을 이고 선 3층 납골 종탑이 전진 배치된 유골 성소.",
        "cat": "town",
        "interior": ["chapel", "cellar"],
        "tags": [*COMMON_RUIN_TAGS, "유골당", "종루납골당", "오수아리", "장례종탑", "ossuary", "bell-crypt", "belfry-ruin", "sarcophagus", "town"],
        "width": 10,
        "height": 10,
        "stamps": st_12,
        "doorEvents": [_mossy_arch_door(7, 8, iron=True)],
    })

    # =========================================================================
    # 13. `c68_collapsed_skylight_ancient_archive` — 천창이 무너진 고대 비전 문서고 유적 (12x9, large)
    #     Forward Left 4w Rune-Arch Archive Pavilion (x=0..3, y=2..8, baseline y=8)
    #     + Recessed Right (-1 north, baseline y=7) 8w Collapsed-Skylight Reading Hall (x=4..11, y=1..7, 48px deck!)
    # =========================================================================
    st_13: list[dict[str, Any]] = [
        # Recessed Right (-1 north, baseline `y=7`) 8w Collapsed-Skylight Reading Hall (`x=4..11, y=1..7`)
        *_marble_parapet_deck(4, 1, 8, 3, marble_slabs, west_parapet=False, skip_south_cols={9, 10}),
        {"part": "c68_roof_collapsed_skylight_3x2", "x": 5, "y": 1},
        {"part": "c22_roof_parapet_gap_2x1", "x": 9, "y": 4},
        {"macro": "band_span", "x": 4, "y": 5, "w": 8, "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
        {"macro": "wall_span", "x": 4, "y": 6, "w": 8, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"part": "c55_win_stained_triptych_3w", "x": 5, "y": 6},
        {"part": "c36_addon_spellbook_lectern_2x1", "x": 8, "y": 7},
        {"part": "c68_addon_broken_fluted_col_1x2", "x": 10, "y": 6},
        {"part": "mc_addon_ivy_wall_1x2", "x": 11, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
        # Forward Left (+1 south, baseline `y=8`) 4w Classical Archive Portal (`x=0..3, y=2..8`)
        *_marble_parapet_deck(0, 3, 4, 1, marble_slabs),
        {"part": "rm_pediment_4w", "x": 0, "y": 2},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 4, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"part": "rm_win_rose_oculus_2w", "x": 1, "y": 5},
        {"macro": "wall_span", "x": 0, "y": 7, "w": 4, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "c68_addon_broken_fluted_col_1x2", "x": 0, "y": 7},
        {"part": "c57_cavity_rune_arch_2x2", "x": 1, "y": 7},
        {"part": "c17_sign_owl_book_1x1", "x": 3, "y": 7},
    ]
    buildings.append({
        "id": "c68_collapsed_skylight_ancient_archive",
        "name": "천창이 무너진 고대 비전 문서고 유적",
        "enName": "Collapsed-Skylight Ancient Archive",
        "description": "장미 원창과 룬 아치문을 지닌 고전 박공 현관 오른편으로 48px 대리석 평지붕 위 청동·서까래 천창이 내려앉은 고대 비전 열람실이 펼쳐진 고문서고 유적.",
        "cat": "town",
        "interior": ["library", "study"],
        "tags": [*COMMON_RUIN_TAGS, "고대서고", "문서고유적", "폐도서관", "무너진천창", "비전서고", "archive", "library-ruin", "skylight", "town"],
        "width": 12,
        "height": 9,
        "stamps": st_13,
        "doorEvents": [{
            "x": 1, "y": 7, "w": 2, "h": 2,
            "cavity": "c57_cavity_rune_arch_2x2",
            "doorClosed": "door_arch_iron_f0",
            "doorStrip": "door_arch_iron_strip",
        }],
    })

    # =========================================================================
    # 14. `c68_sewer_grate_subterranean_vault` — 쇠창살 수로와 지하 봉인 금고 관문 (11x8, large)
    #     Recessed Left 5w Mossy Sewer-Grate Sluice Channel (x=0..4, y=1..6, baseline y=6)
    #     + Forward Right (+1 south, baseline y=7) 6w Fortified Subterranean Vault Gate (x=5..10, y=0..7)
    # =========================================================================
    st_14: list[dict[str, Any]] = [
        # Recessed Left (-1 north, baseline `y=6`) 5w Mossy Sewer-Grate Sluice (`x=0..4, y=1..6`)
        *_ruin_parapet_deck(0, 1, 5, 2, mossy_basalt_slabs, east_parapet=False, skip_south_cols={1, 2}),
        {"part": "c22_roof_parapet_gap_2x1", "x": 1, "y": 3},
        *_slate_eave_span(0, 4, 5, right_cap=False),
        {"macro": "wall_span", "x": 0, "y": 5, "w": 5, "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "right": "cf_wall_basalt_pmA"},
        {"part": "c32_sewer_grate_arch_2x2", "x": 0, "y": 5},
        {"part": "c49_canal_portcullis_arch_2x2", "x": 2, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 4},
        # Forward Right (+1 south, baseline `y=7`) 6w Subterranean Vault Gatehouse (`x=5..10, y=0..7`)
        *_ruin_parapet_deck(5, 0, 6, 2, basalt_slabs),
        {"part": "c21_roof_watch_brazier_1x1", "x": 6, "y": 1},
        {"part": "c21_roof_watch_brazier_1x1", "x": 9, "y": 1},
        {"macro": "wall_span", "x": 5, "y": 3, "w": 6, "left": "cf_wall_granite_l", "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"], "right": "cf_wall_granite_r"},
        {"part": "c09_win_prison_bars_1w", "x": 5, "y": 3},
        {"part": "c09_addon_portcullis_arch_2x2", "x": 7, "y": 3},
        {"part": "c09_win_prison_bars_1w", "x": 10, "y": 3},
        {"macro": "band_span", "x": 5, "y": 5, "w": 6, "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r"},
        {"macro": "wall_span", "x": 5, "y": 6, "w": 6, "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "right": "cf_wall_basalt_pr"},
        {"part": "c68_addon_rune_stele_2x2", "x": 5, "y": 6},
        {"part": "c68_mossy_arch_cavity_2x2", "x": 7, "y": 6},
        {"part": "addon_lantern_lit", "x": 9, "y": 6},
        {"part": "mc_addon_ivy_wall_1x2", "x": 10, "y": 6},
    ]
    buildings.append({
        "id": "c68_sewer_grate_subterranean_vault",
        "name": "쇠창살 수로와 지하 봉인 금고 관문",
        "enName": "Sewer-Grate Subterranean Vault Gate",
        "description": "어두운 지하수가 흐르는 이중 쇠창살 수문 아치 왼편과 포트컬리스·룬 비석·성화대가 지키는 2층 현무암 지하 금고 관문이 맞물린 지하도시 유적 입구.",
        "cat": "town",
        "interior": ["cellar", "guard_room"],
        "tags": [*COMMON_RUIN_TAGS, "지하수로", "쇠창살수문", "지하금고", "봉인관문", "하수도던전", "sewer-grate", "subterranean", "vault-gate", "sluice", "town"],
        "width": 11,
        "height": 8,
        "stamps": st_14,
        "doorEvents": [_mossy_arch_door(7, 6, iron=True)],
    })

    # =========================================================================
    # 15. `c68_ruined_border_gatehouse_rubble` — 허물어진 변경 성문채와 잔해 보루 (12x9, large, castle)
    #     Asymmetric Twin-Bastion Gatehouse: Forward Left 4w Tall Ruined Watchtower (x=0..3, y=0..8)
    #     + Recessed Center (-1 north, y=2..7) 4w Gate Passage + Forward Right 4w Truncated Stump Bastion (x=8..11, y=3..8)
    # =========================================================================
    st_15: list[dict[str, Any]] = [
        # Recessed Center (-1 north, baseline `y=7`) 4w Fortified Gate Passage (`x=4..7, y=2..7`)
        *_ruin_parapet_deck(4, 2, 4, 1, granite_slabs, skip_south_cols={5, 6}),
        {"part": "c34_machicolation_corbel_2x1", "x": 5, "y": 3},
        {"macro": "wall_span", "x": 4, "y": 4, "w": 4, "left": "cf_wall_granite_l", "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"], "right": "cf_wall_granite_r"},
        {"part": "c09_addon_portcullis_arch_2x2", "x": 5, "y": 4},
        {"macro": "wall_span", "x": 4, "y": 6, "w": 4, "left": "cf_wall_granite_pl", "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "right": "cf_wall_granite_pr"},
        {"part": "cavity_arch_2x2", "x": 5, "y": 6},
        {"part": "lf_ao_wing_seam_1x3", "x": 4, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 5},
        # Walkable paved gate passage (`x=4..7, y=8` — center `x=5..6` clear!)
        {"part": "c21_slab_fort_stone_a", "x": 4, "y": 8},
        {"part": "c22_slab_cracked_ruin_a", "x": 5, "y": 8},
        {"part": "c22_slab_cracked_ruin_b", "x": 6, "y": 8},
        {"part": "c21_slab_fort_stone_b", "x": 7, "y": 8},
        # Forward Left 4w Tall Standing Ruined Watchtower Bastion (`x=0..3, y=0..8`, baseline `y=8`)
        {"part": "c68_crown_ruined_watchtower_4x3", "x": 0, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 3, "w": 4, "left": "cf_wall_granite_l", "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"], "right": "cf_wall_granite_r"},
        {"part": "c34_win_bastion_slits_2x2", "x": 1, "y": 3},
        {"macro": "band_span", "x": 0, "y": 5, "w": 4, "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r"},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 4, "left": "cf_wall_granite_l", "mids": ["cf_wall_granite_mB", "cf_wall_granite_mA"], "right": "cf_wall_granite_r"},
        {"macro": "wall_span", "x": 0, "y": 7, "w": 4, "left": "cf_wall_granite_pl", "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "right": "cf_wall_granite_pr"},
        {"part": "c59_addon_pavise_barricade_2x1", "x": 1, "y": 8},
        # Forward Right 4w Truncated Siege-Collapsed Stump Bastion (`x=8..11, y=3..8`, baseline `y=8`)
        *_ruin_parapet_deck(8, 3, 4, 2, granite_slabs, skip_south_cols={9, 10}),
        {"part": "c10_roof_breach_hole_2x2", "x": 9, "y": 3},
        {"part": "c22_roof_parapet_gap_2x1", "x": 9, "y": 5},
        *_slate_eave_span(8, 6, 4, right_cap=True),
        {"macro": "wall_span", "x": 8, "y": 7, "w": 4, "left": "cf_wall_granite_pl", "mids": ["cf_wall_granite_pmB", "cf_wall_granite_pmA"], "right": "cf_wall_granite_pr"},
        {"part": "ruin_win_cracked_1w", "x": 8, "y": 7},
        {"part": "c10_addon_rubble_pile_2x1", "x": 9, "y": 8},
        {"part": "mc_addon_ivy_wall_1x2", "x": 11, "y": 7},
    ]
    buildings.append({
        "id": "c68_ruined_border_gatehouse_rubble",
        "name": "허물어진 변경 성문채와 잔해 보루",
        "enName": "Ruined Border Gatehouse & Rubble",
        "description": "3층 흉벽이 남은 좌측 감시 보루와 공성전으로 상층부가 무너져 내린 우측 그루터기 보루가 비대칭 대비를 이루며 중앙 포트컬리스 성문을 감싸는 변경 성문채 유적.",
        "cat": "castle",
        "interior": ["guard_room", "storeroom"],
        "tags": [*COMMON_RUIN_TAGS, "변경성문", "성문유적", "공성폐허", "잔해보루", "비대칭성탑", "border-gatehouse", "rubble", "bastion-ruin", "castle"],
        "width": 12,
        "height": 9,
        "stamps": st_15,
        "doorEvents": [_arch_door(5, 6, weathered=True)],
    })

    # =========================================================================
    # 16. `c68_moss_cliffside_lighthouse_ruin` — 이끼 덮인 해안 절벽 고대 등대 유적 (10x10, large)
    #     Forward Left 4w Cylindrical Beacon Rising from Granite Cliff Bastion (x=0..3, y=0..9, baseline y=9)
    #     + Recessed Right (-1 north, baseline y=8) 6w Cracked Whitewash Keeper's Hall (x=4..9, y=3..8)
    # =========================================================================
    st_16: list[dict[str, Any]] = [
        # Recessed Right (-1 north, baseline `y=8`) 6w Keeper's Hall Ruin (`x=4..9, y=3..8`)
        *_marble_parapet_deck(4, 3, 6, 2, whitewash_slabs, west_parapet=False, skip_south_cols={7, 8}),
        {"part": "c18_roof_beacon_brazier_2x2", "x": 5, "y": 2},
        {"part": "c22_roof_parapet_gap_2x1", "x": 7, "y": 5},
        {"macro": "band_span", "x": 4, "y": 6, "w": 6, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {"macro": "wall_span", "x": 4, "y": 7, "w": 6, "left": "c26_wall_stucco_m", "mids": ["c26_wall_stucco_m"], "right": "c26_wall_stucco_r"},
        {"part": "ruin_win_cracked_2w", "x": 5, "y": 7},
        {"part": "c06_addon_anchor_ropes_2x1", "x": 7, "y": 8},
        {"part": "mc_addon_ivy_wall_1x2", "x": 9, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
        # Forward Left (+1 south, baseline `y=9`) 4w Granite Cliff Bastion (`y=5..9`) + Round Lighthouse (`y=0..5`)
        *_ruin_parapet_deck(0, 5, 4, 2, granite_slabs),
        {"part": "c06_lighthouse_lantern_4x4", "x": 0, "y": 0},
        {"part": "c06_lighthouse_stripe_shaft_4x2", "x": 0, "y": 4},
        {"macro": "wall_span", "x": 0, "y": 8, "w": 4, "left": "cf_wall_granite_pl", "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "right": "cf_wall_granite_pr"},
        {"part": "tc2_vine_climb_1x2", "x": 0, "y": 8},
        {"part": "c68_mossy_arch_cavity_2x2", "x": 1, "y": 8},
        {"part": "c06_sign_anchor_1x1", "x": 3, "y": 8},
    ]
    buildings.append({
        "id": "c68_moss_cliffside_lighthouse_ruin",
        "name": "이끼 덮인 해안 절벽 고대 등대 유적",
        "enName": "Moss-Draped Cliffside Lighthouse Ruin",
        "description": "해풍과 덩굴에 뒤덮인 화강암 보루 갑판 위로 줄무늬 원통 등탑과 유리 등실이 솟아 있고, 오른편에 봉화 화로와 녹슨 닻이 놓인 등대지기 회벽 폐허가 이어진 절벽 등대 유적.",
        "cat": "town",
        "interior": ["guard_room", "study"],
        "tags": [*COMMON_RUIN_TAGS, "고대등대", "해안유적", "절벽등대", "등대폐허", "항해유적", "lighthouse", "cliffside", "beacon-ruin", "coastal", "town"],
        "width": 10,
        "height": 10,
        "stamps": st_16,
        "doorEvents": [_mossy_arch_door(1, 8)],
    })

    # =========================================================================
    # 17. `c68_ancient_sun_temple_colonnade` — 무너진 열주의 고대 태양신전 유적 (16x10, xlarge)
    #     Recessed 16w Classical Peripteral Sun-Temple Ruin (x=0..15, y=1..8, baseline y=8, 48px deck!)
    #     + Forward Central (+1 south, baseline y=9) Symmetrical 4w Sunburst Pediment Pronaos (x=6..9, y=2..9)
    # =========================================================================
    st_17: list[dict[str, Any]] = [
        *_marble_parapet_deck(0, 1, 16, 3, marble_slabs, skip_south_cols={12, 13}),
        {"part": "c19_roof_temple_brazier_1x2", "x": 1, "y": 0},
        {"part": "c68_roof_collapsed_skylight_3x2", "x": 2, "y": 1},
        {"part": "c22_roof_parapet_gap_2x1", "x": 12, "y": 4},
        {"part": "c19_roof_temple_brazier_1x2", "x": 14, "y": 0},
        {"macro": "band_span", "x": 0, "y": 5, "w": 16, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 16, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"macro": "wall_span", "x": 0, "y": 7, "w": 16, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        # Broken & intact classical colonnade rhythm across both 6w temple wings!
        {"part": "c68_addon_broken_fluted_col_1x2", "x": 0, "y": 7},
        {"part": "c55_win_stained_triptych_3w", "x": 1, "y": 6},
        {"part": "ge_portico_col_1x2", "x": 4, "y": 7},
        {"part": "ge_portico_col_1x2", "x": 11, "y": 7},
        {"part": "c68_win_ivy_sarcophagus_2w", "x": 12, "y": 6},
        {"part": "c68_addon_broken_fluted_col_1x2", "x": 14, "y": 7},
        {"part": "mc_addon_ivy_wall_1x2", "x": 15, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 7},
        # Forward Central (+1 south, baseline `y=9`) Symmetrical 4w Sunburst Pediment Pronaos (`x=6..9, y=2..9`)
        *_marble_parapet_deck(6, 3, 4, 2, marble_slabs),
        {"part": "c55_crest_sunburst_pediment_4x2", "x": 6, "y": 2},
        {"macro": "band_span", "x": 6, "y": 6, "w": 4, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {"macro": "wall_span", "x": 6, "y": 7, "w": 4, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"macro": "wall_span", "x": 6, "y": 8, "w": 4, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "c68_addon_broken_fluted_col_1x2", "x": 6, "y": 8},
        {"part": "c68_mossy_arch_cavity_2x2", "x": 7, "y": 8},
        {"part": "c55_addon_incense_tripod_1x2", "x": 9, "y": 8},
    ]
    buildings.append({
        "id": "c68_ancient_sun_temple_colonnade",
        "name": "무너진 열주의 고대 태양신전 유적",
        "enName": "Ancient Sun-Temple Broken Colonnade",
        "description": "부러진 홈기둥과 온전한 대리석 열주가 교차하고 48px 평지붕 천창이 무너져 내린 대열주 본전 정중앙으로 황금 태양 박공 전실이 돌출한 고대 태양신전 유적.",
        "cat": "town",
        "interior": ["chapel", "great_hall"],
        "tags": [*COMMON_RUIN_TAGS, "태양신전", "열주신전유적", "부러진열주", "대신전폐허", "sun-temple", "colonnade", "classical-ruin", "xlarge", "town"],
        "width": 16,
        "height": 10,
        "stamps": st_17,
        "doorEvents": [_mossy_arch_door(7, 8)],
    })

    # =========================================================================
    # 18. `c68_forgotten_alchemists_overgrown_villa` — 잊혀진 연금술사의 덩굴 저택 유적 (12x9, large)
    #     Recessed Left 7w Cracked-Skylight Conservatory Lab (x=0..6, y=1..7, baseline y=7)
    #     + Forward Right (+1 south, baseline y=8) 5w Steep Slate Alchemist's Manor (x=7..11, y=0..8)
    # =========================================================================
    st_18: list[dict[str, Any]] = [
        # Recessed Left (-1 north, baseline `y=7`) 7w Overgrown Retort Lab Wing (`x=0..6, y=1..7`)
        *_ruin_parapet_deck(0, 1, 7, 2, moss_slabs, east_parapet=False, skip_south_cols={0, 1}),
        {"part": "c36_chimney_alembic_hood_2x2", "x": 1, "y": 0},
        {"part": "c68_roof_collapsed_skylight_3x2", "x": 3, "y": 1},
        {"part": "c22_roof_parapet_gap_2x1", "x": 0, "y": 3},
        *_slate_eave_span(0, 4, 7, right_cap=False),
        {"macro": "band_span", "x": 0, "y": 5, "w": 7, "left": "mc_band_l", "mids": ["mc_band_m"], "right": "mc_band_m"},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 7, "left": "mc_wall_field1f_l", "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"], "right": "mc_wall_field1f_mA"},
        {"part": "tc2_vine_climb_2x2", "x": 0, "y": 6},
        {"part": "c57_win_alchemical_retort_2w", "x": 2, "y": 6},
        {"part": "mc_win_ivy_lit_2w", "x": 4, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 6, "y": 5},
        # Forward Right (+1 south, baseline `y=8`) 5w Slate-Gable Alchemist's Villa (`x=7..11, y=0..8`)
        {"part": "nr_gable_cap_slate_5w", "x": 7, "y": 0},
        {"part": "nr_gable_front_slate_5w", "x": 7, "y": 2},
        {"macro": "wall_span", "x": 7, "y": 5, "w": 5, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"part": "c36_win_crescent_diviner_2w", "x": 8, "y": 5},
        {"part": "ruin_win_cracked_1w", "x": 10, "y": 5},
        {"macro": "wall_span", "x": 7, "y": 7, "w": 5, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "c05_sign_potion_1x1", "x": 7, "y": 7},
        {"part": "c68_mossy_arch_cavity_2x2", "x": 8, "y": 7},
        {"part": "c05_addon_herb_planters_2x1", "x": 10, "y": 8},
    ]
    buildings.append({
        "id": "c68_forgotten_alchemists_overgrown_villa",
        "name": "잊혀진 연금술사의 덩굴 저택 유적",
        "enName": "Forgotten Alchemist's Overgrown Villa",
        "description": "증류기 굴뚝과 무너진 천창, 빛나는 레토르트 실험창이 덩굴에 잠긴 좌측 온실 연구동과 초승달 점성창 슬레이트 박공 본채가 어우러진 잊혀진 연금술사 저택 유적.",
        "cat": "town",
        "interior": ["study", "house", "cellar"],
        "tags": [*COMMON_RUIN_TAGS, "연금술사저택", "덩굴저택", "폐연구소", "마법사별장", "alchemist", "overgrown-villa", "laboratory-ruin", "town"],
        "width": 12,
        "height": 9,
        "stamps": st_18,
        "doorEvents": [_mossy_arch_door(8, 7)],
    })

    # =========================================================================
    # 19. `c68_fortified_royal_catacomb_gatehouse` — 요새화된 왕립 대영묘 성채 관문 (13x10, large, castle)
    #     Twin Forward 4w Royal Sepulchre Bastions (x=0..3 & x=9..12, baseline y=9)
    #     + Recessed Central (-1 north, baseline y=8) 5w Crown-Crest Crypt Gate (x=4..8, y=2..8)
    # =========================================================================
    st_19: list[dict[str, Any]] = [
        # Recessed Central (-1 north, baseline `y=8`) 5w Royal Crypt Gatehouse (`x=4..8, y=2..8`)
        *_marble_parapet_deck(4, 2, 5, 2, basalt_slabs),
        {"part": "c33_crest_crown_2x1", "x": 5, "y": 4},
        {"macro": "wall_span", "x": 4, "y": 5, "w": 5, "left": "cf_wall_basalt_l", "mids": ["cf_wall_basalt_mA", "cf_wall_basalt_mB"], "right": "cf_wall_basalt_r"},
        {"part": "c09_addon_portcullis_arch_2x2", "x": 5, "y": 5},
        {"part": "c09_win_prison_bars_1w", "x": 7, "y": 5},
        {"macro": "wall_span", "x": 4, "y": 7, "w": 5, "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "right": "cf_wall_basalt_pr"},
        {"part": "c33_banner_velvet_gold_1x2", "x": 4, "y": 7},
        {"part": "cavity_arch_2x2", "x": 5, "y": 7},
        {"part": "c33_banner_velvet_gold_1x2", "x": 7, "y": 7},
        {"part": "lf_ao_wing_seam_1x3", "x": 4, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 6},
        # Sunken marble-and-basalt royal approach court (`x=4..8, y=9`)
        {"part": "c19_slab_marble_coffer_1x1", "x": 4, "y": 9},
        {"part": "c21_slab_basalt_flat_a", "x": 5, "y": 9},
        {"part": "c21_slab_basalt_flat_b", "x": 6, "y": 9},
        {"part": "c21_slab_basalt_flat_a", "x": 7, "y": 9},
        {"part": "c19_slab_marble_coffer_1x1", "x": 8, "y": 9},
        # Forward Left 4w Ruined Watchtower Sepulchre Bastion (`x=0..3, y=0..9`, baseline `y=9`)
        {"part": "c68_crown_ruined_watchtower_4x3", "x": 0, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 3, "w": 4, "left": "cf_wall_basalt_l", "mids": ["cf_wall_basalt_mA", "cf_wall_basalt_mB"], "right": "cf_wall_basalt_r"},
        {"part": "sl_win_lancet_stained", "x": 1, "y": 3},
        {"macro": "band_span", "x": 0, "y": 5, "w": 4, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 4, "left": "cf_wall_basalt_l", "mids": ["cf_wall_basalt_mB", "cf_wall_basalt_mA"], "right": "cf_wall_basalt_r"},
        {"macro": "wall_span", "x": 0, "y": 8, "w": 4, "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "right": "cf_wall_basalt_pr"},
        {"part": "c68_win_ivy_sarcophagus_2w", "x": 1, "y": 7},
        {"part": "c68_addon_broken_fluted_col_1x2", "x": 0, "y": 8},
        # Forward Right 4w Royal Dome Sepulchre Bastion (`x=9..12, y=1..9`, baseline `y=9`)
        *_marble_parapet_deck(9, 2, 4, 1, marble_slabs),
        {"part": "sl_crown_royal_dome", "x": 9, "y": 0},
        {"macro": "wall_span", "x": 9, "y": 4, "w": 4, "left": "cf_wall_basalt_l", "mids": ["cf_wall_basalt_mA", "cf_wall_basalt_mB"], "right": "cf_wall_basalt_r"},
        {"part": "sl_win_lancet_stained", "x": 10, "y": 4},
        {"macro": "band_span", "x": 9, "y": 6, "w": 4, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {"macro": "wall_span", "x": 9, "y": 7, "w": 4, "left": "cf_wall_basalt_l", "mids": ["cf_wall_basalt_mB", "cf_wall_basalt_mA"], "right": "cf_wall_basalt_r"},
        {"macro": "wall_span", "x": 9, "y": 8, "w": 4, "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "right": "cf_wall_basalt_pr"},
        {"part": "c68_win_ivy_sarcophagus_2w", "x": 10, "y": 7},
        {"part": "c07_addon_marble_urns_1x2", "x": 12, "y": 8},
    ]
    buildings.append({
        "id": "c68_fortified_royal_catacomb_gatehouse",
        "name": "요새화된 왕립 대영묘 성채 관문",
        "enName": "Fortified Royal Catacomb Gatehouse",
        "description": "선왕의 석관 벽감을 품은 좌측 붕괴 망루 보루와 우측 청금 왕립 돔 보루 사이로 왕관 문장 포트컬리스와 진홍 배너 성문이 자리한 요새형 왕립 대영묘 관문.",
        "cat": "castle",
        "interior": ["chapel", "guard_room", "cellar"],
        "tags": [*COMMON_RUIN_TAGS, "왕립영묘", "왕릉관문", "성채영묘", "요새카타콤", "royal-catacomb", "gatehouse", "mausoleum-fort", "castle"],
        "width": 13,
        "height": 10,
        "stamps": st_19,
        "doorEvents": [_arch_door(5, 7)],
    })

    # =========================================================================
    # 20. `c68_grand_sunken_citadel_sanctuary` — 태고의 침강 대성채 성소 유적 (14x10, large, castle)
    #     EXACT 14x10 Flagship Citadel Ruin:
    #     Recessed Central 6w Verdigris Rotunda & Sunburst Sanctum (x=4..9, y=0..8, baseline y=8)
    #     + Twin Forward (+1 south, baseline y=9) 4w Ruined Citadel Bastions (x=0..3 & x=10..13)
    # =========================================================================
    st_20: list[dict[str, Any]] = [
        # Recessed Central (-1 north, baseline `y=8`) 6w Rotunda Sanctum (`x=4..9, y=0..8`)
        *_marble_parapet_deck(4, 2, 6, 2, marble_slabs),
        {"part": "cg_rotunda_library_dome_6w", "x": 4, "y": 0},
        {"part": "c55_crest_sunburst_pediment_4x2", "x": 5, "y": 3},
        {"macro": "wall_span", "x": 4, "y": 5, "w": 6, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"part": "c55_win_stained_triptych_3w", "x": 5, "y": 5},
        {"part": "mc_win_arch_chapel_1w", "x": 8, "y": 5},
        {"macro": "wall_span", "x": 4, "y": 7, "w": 6, "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "right": "cf_wall_basalt_pr"},
        {"part": "c68_addon_rune_stele_2x2", "x": 4, "y": 7},
        {"part": "c68_mossy_arch_cavity_2x2", "x": 6, "y": 7},
        {"part": "c55_addon_incense_tripod_1x2", "x": 8, "y": 7},
        {"part": "addon_lantern_lit", "x": 9, "y": 7},
        {"part": "lf_ao_wing_seam_1x3", "x": 4, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 6},
        # Walkable Sunken Citadel Sanctuary Forecourt (`x=4..9, y=9`)
        {"part": "c22_slab_cracked_ruin_a", "x": 4, "y": 9},
        {"part": "c19_slab_marble_coffer_1x1", "x": 5, "y": 9},
        {"part": "c22_slab_cracked_ruin_b", "x": 6, "y": 9},
        {"part": "c22_slab_cracked_ruin_a", "x": 7, "y": 9},
        {"part": "c19_slab_marble_coffer_1x1", "x": 8, "y": 9},
        {"part": "c22_slab_cracked_ruin_b", "x": 9, "y": 9},
        # Forward Left 4w Tall Ruined Citadel Watchtower Bastion (`x=0..3, y=0..9`, baseline `y=9`)
        {"part": "c68_crown_ruined_watchtower_4x3", "x": 0, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 3, "w": 4, "left": "cf_wall_basalt_l", "mids": ["cf_wall_basalt_mA", "cf_wall_basalt_mB"], "right": "cf_wall_basalt_r"},
        {"part": "c34_win_bastion_slits_2x2", "x": 1, "y": 3},
        {"macro": "band_span", "x": 0, "y": 5, "w": 4, "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 4, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"part": "c68_win_ivy_sarcophagus_2w", "x": 1, "y": 6},
        {"macro": "wall_span", "x": 0, "y": 8, "w": 4, "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "right": "cf_wall_basalt_pr"},
        {"part": "c68_addon_broken_fluted_col_1x2", "x": 0, "y": 8},
        {"part": "c10_addon_ancient_altar_2x1", "x": 1, "y": 9},
        {"part": "mc_addon_ivy_wall_1x2", "x": 3, "y": 8},
        # Forward Right 4w Collapsed-Skylight Bastion (`x=10..13, y=2..9`, baseline `y=9`)
        *_ruin_parapet_deck(10, 2, 4, 2, mossy_basalt_slabs, skip_south_cols={11, 12}),
        {"part": "c68_roof_collapsed_skylight_3x2", "x": 10, "y": 2},
        {"part": "c21_roof_watch_brazier_1x1", "x": 13, "y": 3},
        {"part": "c22_roof_parapet_gap_2x1", "x": 11, "y": 4},
        {"macro": "band_span", "x": 10, "y": 5, "w": 4, "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
        {"macro": "wall_span", "x": 10, "y": 6, "w": 4, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mB", "ge_wall_stone_mA"], "right": "ge_wall_stone_r"},
        {"part": "ruin_win_cracked_2w", "x": 11, "y": 6},
        {"macro": "wall_span", "x": 10, "y": 8, "w": 4, "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmB", "cf_wall_basalt_pmA"], "right": "cf_wall_basalt_pr"},
        {"part": "c68_addon_rune_stele_2x2", "x": 10, "y": 8},
        {"part": "c68_addon_broken_fluted_col_1x2", "x": 12, "y": 8},
        {"part": "tc2_vine_climb_1x2", "x": 13, "y": 8},
    ]
    buildings.append({
        "id": "c68_grand_sunken_citadel_sanctuary",
        "name": "태고의 침강 대성채 성소 유적",
        "enName": "Grand Ancient Sunken Citadel Sanctuary",
        "description": "무너진 감시탑 좌측 성루와 천창이 부서진 봉화 우측 성루 사이로 녹청 원형 돔·황금 태양 박공·룬 비석 본전이 침강 중정 너머 웅장하게 솟은 14x10 태고의 대성채 성소.",
        "cat": "castle",
        "interior": ["great_hall", "chapel", "cellar"],
        "tags": [*COMMON_RUIN_TAGS, "고대성채", "침강성채", "대성소유적", "태고유적", "보스성소", "sunken-citadel", "grand-sanctuary", "ancient-citadel", "castle"],
        "width": 14,
        "height": 10,
        "stamps": st_20,
        "doorEvents": [_mossy_arch_door(6, 7, iron=True)],
    })

    return buildings


# =============================================================================
# PART D — AUTOMATED PROSECUTOR ZERO-DEFECT AUDIT & PACK EMISSION
# =============================================================================


def _run_prosecutor_audit(buildings: list[dict[str, Any]], lib: UnifiedPartLibrary) -> None:
    """Strict automated anti-prosecutor check across all 20 ancient ruin & crypt buildings."""
    expected_dims = [
        (6, 6), (8, 7), (10, 8), (10, 8), (10, 8),
        (8, 10), (11, 9), (11, 9), (12, 9), (11, 10),
        (12, 9), (10, 10), (12, 9), (11, 8), (12, 9),
        (10, 10), (16, 10), (12, 9), (13, 10), (14, 10),
    ]
    assert len(buildings) == 20, f"Expected 20 buildings, got {len(buildings)}"
    seen_ids: set[str] = set()

    for idx, (b, exp_wh) in enumerate(zip(buildings, expected_dims, strict=True), start=1):
        bid = b["id"]
        assert bid.startswith("c68_") and bid not in seen_ids, f"Invalid/duplicate id {bid}"
        seen_ids.add(bid)
        assert (b["width"], b["height"]) == exp_wh, (
            f"#{idx:02d} {bid}: size {(b['width'], b['height'])} != {exp_wh}"
        )
        assert b["cat"] in ("town", "castle"), f"{bid}: invalid cat {b['cat']}"
        assert b["interior"] and set(b["interior"]).issubset(CANONICAL_INTERIORS), (
            f"{bid}: non-canonical interior {b['interior']}"
        )
        doors = b.get("doorEvents") or []
        assert len(doors) >= 1, f"#{idx:02d} {bid}: missing doors"

        res = lib.compile_building(b, LayeredTileAtlas(), render_images=True)
        alpha = np.asarray(res["closedImage"])[:, :, 3]
        h_px, _ = alpha.shape
        col_bots: set[int] = set()
        for tx in range(b["width"]):
            col_a = (alpha[:, tx * 16 + 4 : tx * 16 + 12] == 255).all(axis=1)
            ys = np.where(col_a)[0]
            assert len(ys) >= 32, f"{bid}: column tx={tx} lacks grounded wall+roof volume"
            assert ys.max() >= (b["height"] - 3) * 16 - 1, (
                f"{bid}: overhanging/floating column tx={tx}, max_y={ys.max()}/{h_px - 1}"
            )
            bot_y = int(ys[-1])
            col_bots.add(bot_y // 16)

            # Verify ZERO detached floating rubble stubs below `bot_y`!
            any_below = np.where((alpha[bot_y + 1 :, tx * 16 : (tx + 1) * 16] > 0).any(axis=1))[0]
            assert len(any_below) == 0, (
                f"{bid}: detached rubble/stub below grounded base at tx={tx}, dy={any_below.tolist()}"
            )

            top_contiguous = bot_y
            while top_contiguous > 0 and (alpha[top_contiguous - 1, tx * 16 + 4 : tx * 16 + 12] > 0).any():
                top_contiguous -= 1
            solid_span = bot_y - top_contiguous + 1
            min_span = 40 if b["height"] <= 6 else 48
            assert solid_span >= min_span, (
                f"{bid}: horizontal wall/roof gap or thin mass in column tx={tx} (solid_span={solid_span}px)"
            )
            # Verify ZERO floating tower/crown islands detached above `top_contiguous`!
            if top_contiguous > 2:
                floating_above = np.where((alpha[: top_contiguous - 2, tx * 16 + 5 : tx * 16 + 11] == 255).all(axis=1))[0]
                assert len(floating_above) == 0, (
                    f"{bid}: floating tower/crown island above gap at tx={tx}, y={floating_above.tolist()} (gap at {top_contiguous})"
                )

        # SD1: Verify genuine multi-baseline depth offset (except U-court paved full south row)
        u_courtyard_ids = {
            "c68_sunken_stone_catacomb_entrance",
            "c68_ruined_border_gatehouse_rubble",
            "c68_fortified_royal_catacomb_gatehouse",
            "c68_grand_sunken_citadel_sanctuary",
        }
        if bid not in u_courtyard_ids:
            assert len(col_bots) >= 2, f"{bid}: missing SD1 baseline depth offset ({col_bots})"


def main() -> None:
    saved_parts = author_c68_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_20_ruins_ancient_buildings()
    _run_prosecutor_audit(buildings, lib)

    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=19,
    )
    print(json.dumps({
        "status": "ok",
        "packSlug": pack_doc["packSlug"],
        "newPartsCount": len(saved_parts),
        "typesCount": pack_doc["typesCount"],
        "unique2LayerTiles": pack_doc["unique2LayerTiles"],
        "pvErrors": pack_doc["pvErrors"],
        "overlapErrors": pack_doc["overlapErrors"],
        "tiers": {b["id"]: b["tier"] for b in pack_doc["buildings"]},
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
