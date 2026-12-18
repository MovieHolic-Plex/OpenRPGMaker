#!/usr/bin/env python3
"""Category 36 (`cat36_wizard_arcane_sanctums` — 마도 성소·천문 혼천의·골렘 공방·비전 서고 10종) Builder.

Built strictly to the `building-gen-v2` spatial-depth & modular architecture laws (SD1–SD5):
- SD1: Every wizard spire, astral dome pavilion, entrance portico, courtyard cloister wing,
  golem sculpting yard, and living annex has a genuine ±1~2 tile plan-depth offset (`y`)
  paired with vertical AO shadow seams (`rs_shadow_spire_seam_5h`, `rd_ao_seam_right_1x2`,
  `c12_ao_seam_left_1x3`). Zero flush cardboard spires!
- SD2: Strictly cohesive royal-slate, basalt, copper-patina, and Carrara-marble roof palettes
  plus disciplined horizontal/vertical window grids (`C_NO_OPENING_OVERLAP == 0`).
- SD3: True 3/4 top-down volume on celestial domes (`c36_dome_astral_orrery_4x3`) and beveled
  glass herbariums (`c05_greenhouse_roof_*`) — gentle bevels, horizontal ridge/drum, zero 2D pyramids.
- SD4 & SD5: 9 brand-new verified `c36_*` signature parts (`pv=0`, `av=0`, `#000000=0px`)
  compiled across 10 distinct arcane & scholarly silhouettes (`pixelDiff == 0`).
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

OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100/cat36_wizard_arcane_sanctums"
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# LOCKED 91-COLOR BEODEUL-CITY PALETTE TOKENS (`pv=0`, `av=0`, `#000000=0px`)
# =============================================================================
# Iron, Basalt & Ashlar Stone Greys
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#5a5b62")
I4 = pal_color("#777579")
I5 = pal_color("#797a84")
S_SHD = pal_color("#929391")
S_MD = pal_color("#a8aaa7")
S_ASH_A = pal_color("#c4c6c3")
S_ASH_B = pal_color("#c5c7c4")
S_LIME = pal_color("#d9d2be")
S_CRM = pal_color("#dee0dd")
S_WHT = pal_color("#f7fdff")

# Warm Parchment & Marble Undertones
P_DK = pal_color("#867972")
P_MD = pal_color("#ad9d94")
P_LT0 = pal_color("#c8b5a8")
P_LT1 = pal_color("#e5d4c3")
P_IVR = pal_color("#ebd5c5")
P_PCH = pal_color("#f4ddcc")

# Arcane Indigos, Violet-Slates, Cerulean Teal & Starlight Lavender
B_ABYSS = pal_color("#071528")
B_NAVY = pal_color("#201e45")
B_VIOLET_DK = pal_color("#2b203f")
B_SLATE = pal_color("#212d42")
B_INDIGO = pal_color("#2e2b66")
B_COBALT = pal_color("#524cb1")
B_ROYAL = pal_color("#5650b5")
B_LAV_A = pal_color("#cbc6e5")
B_LAV_B = pal_color("#ccc7e6")

T_DK = pal_color("#374243")
T_PAT = pal_color("#5b6667")
T_CERULEAN = pal_color("#3fa2ae")

# Gilded Brass, Copper, Bronze & Seasoned Walnut
W0 = pal_color("#22150c")
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#653f23")
W4 = pal_color("#744c2a")
BRZ_DK = pal_color("#885a26")
BRZ_MD = pal_color("#ae6930")
COP_LT = pal_color("#c87937")
BRZ_LT = pal_color("#c97a33")
BRZ_HI = pal_color("#c69250")
G_GOLD = pal_color("#fbc10d")
G_PALE = pal_color("#f0df97")

# Alchemical Velvet, Plum & Crimson Accents
R_DEEP = pal_color("#341826")
R_PLUM = pal_color("#4d2338")
R_VIOLET = pal_color("#562945")
R_BURG = pal_color("#5f2b45")
R_MAUVE = pal_color("#6b3356")
R_DK = pal_color("#6b2c2b")
R_CRIM = pal_color("#8a3837")
R_RUBY = pal_color("#a40100")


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

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.arr, mode="RGBA")

    def to_overlay_image(self, label: str = "overlay") -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"{label}: cell ({tx},{ty}) is 100% opaque; overlay parts must retain transparent pixels per cell"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 9 NEW ARCANE & WIZARD SANCTUM SIGNATURE PARTS (`c36_*`)
# =============================================================================


def _build_dome_astral_orrery_4x3() -> Image.Image:
    """`4x3` (`64x48`) True 3/4 Indigo-Slate & Gilded-Brass Astral Orrery Dome (`role=crown`, SD3!)."""
    cv = GridCanvas(4, 3)

    # 1. Curved 3/4 Molded Limestone & Gilded-Brass Zodiac Rotation Drum (`x=6..57, y=35..47`)
    for x in range(6, 58):
        dx_norm = (x - 31.5) / 26.0
        drop = int(round(3.0 * (1.0 - dx_norm * dx_norm)))
        y_top = 35 + drop // 2
        y_bot = min(47, 44 + drop)
        for y in range(y_top, y_bot + 1):
            if x in (6, 57) or y == y_bot:
                col = I0
            elif y == y_top:
                col = G_PALE if x < 26 else (G_GOLD if x < 44 else BRZ_DK)
            elif y == y_top + 1:
                col = BRZ_HI if x < 30 else (BRZ_MD if x < 46 else W1)
            elif y == y_bot - 1:
                col = I2 if x > 36 else S_SHD
            elif y == y_top + 4 and x % 4 in (1, 2):
                # Recessed indigo zodiac metope tablets with tiny gold star glyphs
                col = G_GOLD if (x % 8 == 1) else B_INDIGO
            else:
                if x < 20:
                    col = S_WHT if (x + y) % 5 == 0 else S_CRM
                elif x < 38:
                    col = S_CRM if (x + y) % 4 != 0 else S_ASH_A
                elif x < 49:
                    col = S_ASH_B if y % 2 == 0 else S_MD
                else:
                    col = S_SHD if y % 2 == 0 else I4
            cv.px(x, y, col)

    # 2. True 3/4 Hemispherical Indigo-Slate Ribbed Dome (`cx=31.5, cy=36.0, rx=25.5, ry=25.0`, y=11..36)
    cx, cy = 31.5, 36.0
    rx, ry = 25.5, 25.0
    for y in range(11, 37):
        dy = (cy - y) / ry
        if dy < 0.0 or dy > 1.0:
            continue
        half_w = rx * math.sqrt(max(0.0, 1.0 - dy * dy))
        x0, x1 = int(round(cx - half_w)), int(round(cx + half_w))
        for x in range(x0, x1 + 1):
            ux = (x - cx) / max(1.0, half_w)  # -1..+1 across dome width at this latitude
            # Viewing aperture slit (`ux` in `-0.16 .. +0.26`, `y=14..33`)
            in_slit_frame = (-0.23 <= ux <= 0.33) and (13 <= y <= 34)
            in_slit_void = (-0.15 <= ux <= 0.25) and (15 <= y <= 33)

            if x in (x0, x1) or (y == 11 and abs(x - cx) <= 6):
                col = I0
            elif in_slit_void:
                # Deep night-sky observatory aperture with gleaming brass orrery/lens inside!
                dist_lens = math.hypot(x - 33.0, y - 24.0)
                if dist_lens <= 3.3:
                    if dist_lens <= 1.5:
                        col = S_WHT
                    elif x + y < 57:
                        col = T_CERULEAN
                    else:
                        col = B_ROYAL
                elif abs(dist_lens - 4.3) <= 0.8:
                    col = G_PALE if x < 33 else G_GOLD
                elif (x + y * 3) % 11 == 0:
                    col = B_LAV_A
                else:
                    col = B_ABYSS if y > 20 else B_NAVY
            elif in_slit_frame:
                col = G_PALE if ux < 0 else (G_GOLD if y < 26 else BRZ_MD)
            else:
                # Gilded brass meridian ribs at ux = -0.62, +0.62 + horizontal latitude ring at y=24
                rib_dist = min(abs(ux + 0.62), abs(ux - 0.62))
                if rib_dist < 0.075 or y == 24:
                    col = G_PALE if ux < -0.2 else (G_GOLD if ux < 0.4 else BRZ_DK)
                else:
                    # Smooth 3/4 indigo-slate sunlit upper-left -> deep abyss lower-right shading
                    light = -ux * 0.68 + dy * 0.52
                    if light > 0.58:
                        col = B_LAV_A if (x + y) % 3 == 0 else B_ROYAL
                    elif light > 0.25:
                        col = B_ROYAL if (x + y) % 2 == 0 else B_COBALT
                    elif light > -0.12:
                        col = B_INDIGO if (x + y) % 3 != 0 else B_COBALT
                    elif light > -0.42:
                        col = B_NAVY if (x + y) % 2 == 0 else B_INDIGO
                    else:
                        col = B_ABYSS if (x + y) % 3 == 0 else B_NAVY
            cv.px(x, y, col)

    # 3. Crowning Brass Armillary Orrery Finial (`cx=31.5, cy=6.5`, `y=1..12`)
    cv.rect(28, 10, 35, 12, BRZ_MD)
    cv.hline(28, 34, 10, G_PALE)
    cv.vline(31, 1, 10, G_GOLD)
    cv.vline(32, 2, 10, BRZ_DK)
    # Outer brass meridian ring (`rx=6, ry=4.5`)
    for deg in range(0, 360, 8):
        rad = math.radians(deg)
        ox = int(round(31.5 + 6.0 * math.cos(rad)))
        oy = int(round(6.0 + 4.2 * math.sin(rad)))
        cv.px(ox, oy, G_PALE if math.cos(rad) < 0 else G_GOLD)
    # Tilted ecliptic band + cerulean & gold sun-planet core
    for s in range(-6, 7):
        cv.px(31 + s, 6 - s // 3, G_PALE if s < 0 else BRZ_LT)
    cv.rect(30, 5, 32, 7, T_CERULEAN)
    cv.px(30, 5, S_WHT)
    cv.px(35, 4, G_PALE)
    cv.px(27, 8, B_LAV_A)
    cv.hline(30, 32, 1, S_WHT)

    return cv.to_image()


def _build_finial_cerulean_crystal_2x2() -> Image.Image:
    """`2x2` (`32x32`) Glowing Cerulean Mana Crystal Spire Finial with Golden Orbit Rings."""
    cv = GridCanvas(2, 2)

    # 1. Gilded Bronze & Dark-Slate Octagonal Pedestal Collar (`x=9..22, y=21..29`)
    cv.hline(10, 22, 30, I0)
    cv.rect(9, 26, 22, 29, I1)
    cv.hline(9, 21, 26, G_GOLD)
    cv.rect(10, 27, 21, 28, B_SLATE)
    cv.vline(10, 26, 29, G_PALE)
    cv.vline(21, 26, 29, BRZ_DK)
    # Upper chalice prongs cradling the levitating crystal (`x=11..20, y=20..25`)
    cv.rect(12, 22, 19, 25, BRZ_MD)
    cv.hline(12, 18, 22, G_PALE)
    cv.vline(11, 19, 23, G_PALE)
    cv.vline(12, 20, 24, G_GOLD)
    cv.vline(20, 19, 23, BRZ_DK)
    cv.vline(19, 20, 24, BRZ_LT)

    # 2. Back Half of Tilted Golden Arcane Halo Ring (`y=9..17`)
    cx, cy = 15.5, 12.5
    tilt = math.radians(-24)
    for deg in range(180, 360, 5):
        rad = math.radians(deg)
        rx0, ry0 = 10.5 * math.cos(rad), 3.6 * math.sin(rad)
        px_i = int(round(cx + rx0 * math.cos(tilt) - ry0 * math.sin(tilt)))
        py_i = int(round(cy + rx0 * math.sin(tilt) + ry0 * math.cos(tilt)))
        cv.px(px_i, py_i, BRZ_MD)

    # 3. Faceted Levitating Cerulean Crystal Prism (`x=11..20, y=2..21`)
    for y in range(2, 22):
        if y <= 7:
            half = ((y - 2) * 4) // 5 + 1  # 1 -> 5
        elif y <= 15:
            half = 5
        else:
            half = ((21 - y) * 4) // 5 + 1  # 5 -> 1
        xl, xr = int(round(15.5 - half)), int(round(15.5 + half))
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y in (2, 21):
                col = B_NAVY if (x == xr or y == 21) else B_COBALT
            elif x <= 14 and y <= 13:
                # Sunlit upper-left diamond facet
                col = S_WHT if (x == xl + 1 or y <= 5 or (x == 14 and y <= 10)) else B_LAV_A
            elif x == 15:
                # Bright central prism ridge
                col = S_WHT if y <= 14 else T_CERULEAN
            elif x <= 17:
                # Glowing cerulean heart
                col = T_CERULEAN if (x + y) % 4 != 0 else B_LAV_B
            else:
                # Deep royal-cobalt & indigo right facet
                col = B_ROYAL if y <= 13 else B_INDIGO
            cv.px(x, y, col)

    # 4. Front Half of Tilted Golden Arcane Halo Ring + Floating Starlight Motes
    for deg in range(0, 181, 5):
        rad = math.radians(deg)
        rx0, ry0 = 10.5 * math.cos(rad), 3.6 * math.sin(rad)
        px_i = int(round(cx + rx0 * math.cos(tilt) - ry0 * math.sin(tilt)))
        py_i = int(round(cy + rx0 * math.sin(tilt) + ry0 * math.cos(tilt)))
        cv.px(px_i, py_i, S_WHT if deg in (70, 80) else (G_PALE if px_i < 16 else G_GOLD))

    # Crisp arcane starlight sparkles around crystal
    for sx, sy, scol in ((5, 6, S_WHT), (6, 6, T_CERULEAN), (5, 7, B_LAV_A), (25, 5, S_WHT), (24, 5, G_PALE), (7, 18, T_CERULEAN), (24, 17, B_LAV_A)):
        cv.px(sx, sy, scol)

    return cv.to_overlay_image("c36_finial_cerulean_crystal_2x2")


def _build_addon_rune_lintel_2x1() -> Image.Image:
    """`2x1` (`32x16`) Carved Arcane Rune Lintel & Star-Crystal Keystone Hood (`role=prop_addon`)."""
    cv = GridCanvas(2, 1)

    # 1. Drop shadow under lintel soffit & corbels (`y=13..14`)
    cv.hline(3, 29, 14, I0)
    cv.vline(29, 5, 14, I0)

    # 2. Stepped Molded Ashlar & Dark-Slate Cornice Cap (`x=2..29, y=3..5`)
    cv.hline(2, 28, 3, S_WHT)
    cv.hline(2, 29, 4, S_CRM)
    cv.hline(2, 29, 5, I2)

    # 3. Carved Corbel Brackets (`x=3..5` & `x=26..28`, `y=6..13`) + Midnight-Indigo Rune Frieze (`x=6..25, y=6..12`)
    cv.rect(3, 6, 28, 12, I1)
    cv.hline(3, 28, 13, S_MD)
    # Left & Right sculpted stone corbels
    for bx in (3, 26):
        cv.rect(bx, 6, bx + 2, 13, S_ASH_A)
        cv.vline(bx, 6, 13, S_WHT)
        cv.vline(bx + 2, 6, 13, I2)
        cv.px(bx + 1, 9, G_GOLD)

    # Recessed indigo rune channel (`x=6..25, y=6..11`)
    cv.rect(6, 6, 25, 11, B_ABYSS)
    cv.hline(6, 25, 6, B_INDIGO)
    cv.hline(6, 25, 11, G_GOLD)

    # Glowing Cerulean & Pale-Gold Carved Arcane Glyphs on Left (`x=7..12`) & Right (`x=19..24`)
    glyph_pixels = [
        (7, 8, T_CERULEAN), (8, 7, S_WHT), (8, 9, T_CERULEAN), (9, 8, B_LAV_A),
        (11, 7, G_PALE), (11, 8, T_CERULEAN), (11, 9, T_CERULEAN), (12, 8, S_WHT),
        (19, 8, S_WHT), (20, 7, T_CERULEAN), (20, 9, G_PALE), (21, 8, T_CERULEAN),
        (23, 7, B_LAV_A), (23, 8, T_CERULEAN), (24, 8, S_WHT), (24, 9, T_CERULEAN),
    ]
    for gx, gy, gcol in glyph_pixels:
        cv.px(gx, gy, gcol)

    # 4. Central Gilded Keystone with Faceted Cerulean Mana Gem (`x=13..18, y=2..13`)
    cv.rect(13, 2, 18, 13, I1)
    cv.rect(14, 3, 17, 12, G_GOLD)
    cv.vline(14, 3, 11, G_PALE)
    cv.vline(17, 3, 12, BRZ_MD)
    cv.rect(15, 5, 16, 10, T_CERULEAN)
    cv.px(15, 5, S_WHT)
    cv.px(15, 6, B_LAV_A)
    cv.px(16, 10, B_ROYAL)

    return cv.to_overlay_image("c36_addon_rune_lintel_2x1")


def _build_chimney_alembic_hood_2x2() -> Image.Image:
    """`2x2` (`32x32`) Copper Alembic Distillation Fume Hood & Condenser Stack (`role=chimney_topdown`)."""
    cv = GridCanvas(2, 2)

    # 1. Molded Limestone & Iron Rooftop Curb (`x=4..27, y=23..29`)
    cv.hline(5, 28, 29, I0)
    cv.vline(28, 24, 29, I0)
    cv.rect(4, 24, 27, 28, S_ASH_A)
    cv.hline(4, 27, 23, S_WHT)
    cv.hline(4, 27, 24, S_CRM)
    cv.hline(4, 27, 28, I2)
    cv.vline(4, 24, 28, S_WHT)
    cv.vline(27, 24, 28, I2)

    # 2. Bulbous Riveted Copper Alembic Boiler on Left (`x=5..15, y=11..23`)
    for y in range(11, 24):
        inset = 2 if y in (11, 23) else (1 if y in (12, 22) else 0)
        x0, x1 = 5 + inset, 15 - inset
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 11:
                col = W0 if x == x1 else W2
            elif y == 17:
                # Riveted brass belly band
                col = S_WHT if x == x0 + 1 else (G_PALE if x % 2 == 0 else BRZ_MD)
            elif 8 <= x <= 12 and 13 <= y <= 16:
                # Glowing cerulean/gold sight-glass porthole!
                if x in (8, 12) or y in (13, 16):
                    col = G_GOLD
                else:
                    col = S_WHT if (x == 9 and y == 14) else T_CERULEAN
            elif x <= x0 + 2:
                col = G_PALE if x == x0 + 1 else BRZ_HI
            elif x <= 11:
                col = BRZ_LT if (x + y) % 3 != 0 else COP_LT
            else:
                col = BRZ_MD if x < 14 else BRZ_DK
            cv.px(x, y, col)

    # 3. Arching Copper Swan-Neck Retort Tube (`(10,10) -> (22,9)`)
    neck_pts = [
        (9, 10), (10, 9), (10, 8), (11, 7), (12, 6), (13, 5), (14, 5), (15, 5),
        (16, 5), (17, 6), (18, 6), (19, 7), (20, 8), (21, 9), (22, 10),
    ]
    for nx, ny in neck_pts:
        cv.px(nx, ny - 1, W1)
        cv.px(nx, ny, G_PALE if ny <= 6 else G_GOLD)
        cv.px(nx, ny + 1, BRZ_MD)
        cv.px(nx, ny + 2, W0)

    # 4. Tall Condenser Column & Glowing Alchemical Receiver Flask on Right (`x=18..26, y=10..23`)
    cv.rect(19, 10, 25, 23, I1)
    for y in range(11, 23):
        for x in range(20, 25):
            if y in (13, 16, 19):
                # Copper cooling coil rings around glass condenser
                col = G_PALE if x <= 21 else (G_GOLD if x == 22 else BRZ_DK)
            else:
                col = S_WHT if x == 20 else (T_CERULEAN if x <= 22 else B_ROYAL)
            cv.px(x, y, col)
    # Flared copper fume vent & ethereal lavender-cerulean vapor puffs (`x=7..12, y=2..4` & `x=21..25, y=2..7`)
    cv.rect(21, 7, 24, 10, BRZ_MD)
    cv.hline(20, 25, 7, G_GOLD)
    for vx, vy, vcol in (
        (22, 5, T_CERULEAN), (23, 4, B_LAV_A), (24, 3, S_WHT), (22, 2, B_LAV_B), (25, 2, B_LAV_A),
    ):
        cv.px(vx, vy, vcol)

    return cv.to_overlay_image("c36_chimney_alembic_hood_2x2")


def _build_addon_golem_plinth_2x2() -> Image.Image:
    """`2x2` (`32x32`) Stone Golem-Sculpting Yard Frame & Rune Core Automaton (`role=prop_addon`)."""
    cv = GridCanvas(2, 2)

    # 1. Ground Cast Shadow & Engraved Limestone Rune Plinth (`x=3..28, y=24..29`)
    cv.hline(4, 29, 29, I0)
    cv.rect(6, 25, 25, 28, S_ASH_A)
    cv.hline(6, 25, 24, S_WHT)
    cv.hline(6, 25, 28, I2)
    # Glowing cerulean runes along plinth base (`y=26`)
    for rx in (9, 12, 15, 18, 21):
        cv.px(rx, 26, T_CERULEAN if rx != 15 else S_WHT)

    # 2. Heavy Seasoned-Oak & Iron Sculptor's Gantry Frame (`x=3..28, y=2..28`)
    # Left & Right timber posts
    for px0 in (3, 26):
        cv.rect(px0, 3, px0 + 2, 28, W1)
        cv.vline(px0, 3, 28, BRZ_HI)
        cv.vline(px0 + 1, 3, 28, W3)
        cv.vline(px0 + 2, 3, 28, W0)
    # Crossbeam (`x=2..29, y=2..4`) + corner iron gussets + central chain pulley (`x=15..16, y=5..8`)
    cv.rect(2, 2, 29, 4, W2)
    cv.hline(2, 29, 2, G_PALE)
    cv.hline(2, 29, 4, W0)
    cv.rect(14, 2, 17, 5, I1)
    cv.px(15, 3, G_GOLD)
    cv.vline(15, 5, 8, S_ASH_A)
    cv.vline(16, 5, 8, I0)

    # 3. Half-Carved Bulky Granite Automaton / Golem Torso & Visor Head (`x=8..23, y=8..24`)
    # Head (`x=12..19, y=8..12`)
    cv.rect(12, 8, 19, 12, I1)
    cv.rect(13, 9, 18, 11, S_MD)
    cv.hline(13, 17, 8, S_WHT)
    # Glowing cerulean visor slit (`y=10`)
    cv.hline(14, 17, 10, T_CERULEAN)
    cv.px(15, 10, S_WHT)

    # Broad Armored Stone Shoulders & Chest (`x=8..23, y=12..24`)
    for y in range(12, 25):
        x0, x1 = (8, 23) if y <= 19 else (10, 21)
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 12:
                col = I0 if x == x1 else I2
            elif y == 13 and x < 20:
                col = S_WHT if x < 15 else S_CRM
            elif 13 <= x <= 18 and 14 <= y <= 19:
                # Recessed octagonal chest socket housing awakened cerulean mana core!
                if x in (13, 18) or y in (14, 19):
                    col = G_GOLD if (x + y) < 32 else BRZ_DK
                elif 15 <= x <= 16 and 16 <= y <= 17:
                    col = S_WHT if x == 15 and y == 16 else T_CERULEAN
                else:
                    col = T_CERULEAN if (x + y) % 2 == 0 else B_ROYAL
            elif x <= x0 + 2:
                # Left chiseled stone arm highlight
                col = S_CRM if y < 18 else S_ASH_A
            elif x >= x1 - 2:
                # Right shaded stone arm
                col = I3 if y < 18 else I2
            else:
                col = S_ASH_B if (x + y) % 3 != 0 else S_MD
            cv.px(x, y, col)

    # Sculptor's brass mallet resting on right plinth (`x=22..24, y=22..24`)
    cv.rect(22, 23, 24, 24, BRZ_HI)
    cv.px(21, 24, W2)

    return cv.to_overlay_image("c36_addon_golem_plinth_2x2")


def _build_win_starchart_stained_2w() -> Image.Image:
    """`2x2` (`32x32`) Twin Gothic Lancet Glowing Star-Chart Stained Glass Window (`role=window`)."""
    cv = GridCanvas(2, 2)

    # 1. Carved Ashlar Gothic Twin-Lancet Arch Frame & Central Mullion (`x=2..29, y=2..29`)
    for y in range(2, 27):
        for x in range(2, 30):
            # Left lancet center x=9, Right lancet center x=22
            in_left = False
            in_right = False
            if y >= 9:
                in_left = 3 <= x <= 14
                in_right = 17 <= x <= 28
            else:
                hw = max(0, y - 2)  # pointed arch from y=2 (hw=0) to y=8 (hw=6)
                in_left = abs(x - 9) <= hw and x <= 14
                in_right = abs(x - 22) <= hw and x >= 17

            # Outer stone hood-mold 1-2px around pointed arches
            in_hood = False
            if y >= 8:
                in_hood = 2 <= x <= 29
            else:
                hw_h = y - 1
                in_hood = (abs(x - 9) <= hw_h) or (abs(x - 22) <= hw_h)

            if in_left or in_right:
                # Celestial Midnight-Indigo Stained Glass with Golden Zodiac Ecliptic Arc & Stars!
                ecliptic_y = int(round(19.0 - 6.0 * math.sin((x - 4) / 22.0 * math.pi)))
                if y in (14, 20):
                    col = I1  # Delicate leaded iron saddle bars
                elif abs(y - ecliptic_y) == 0:
                    col = S_WHT if x in (8, 21) else (G_PALE if x % 2 == 0 else G_GOLD)
                elif (x, y) in ((6, 10), (11, 12), (9, 17), (7, 23), (20, 9), (25, 11), (22, 16), (24, 22)):
                    col = S_WHT if (x + y) % 2 == 0 else T_CERULEAN
                elif (x, y) in ((12, 18), (6, 16), (19, 18), (26, 16)):
                    col = B_LAV_A
                else:
                    # Rich cathedral stained-glass facets
                    sh = (x * 3 + y * 2) % 7
                    if y <= 11:
                        col = B_ROYAL if sh in (0, 1) else (T_CERULEAN if sh == 2 else B_INDIGO)
                    elif y <= 19:
                        col = B_COBALT if sh in (0, 2) else B_INDIGO
                    else:
                        col = B_NAVY if sh != 0 else B_COBALT
                cv.px(x, y, col)
            elif in_hood:
                if x in (2, 29) or y == 2:
                    col = I1 if x == 29 else S_CRM
                elif x in (15, 16):
                    # Carved central stone mullion + golden star rosette at y=7..8
                    if y in (7, 8):
                        col = G_PALE if x == 15 else G_GOLD
                    else:
                        col = S_WHT if x == 15 else I2
                elif x < 16:
                    col = S_WHT if x <= 4 else S_ASH_A
                else:
                    col = I2 if x >= 27 else S_MD
                cv.px(x, y, col)

    # 2. Molded Stone Window Sill & Corbel Blocks (`x=1..30, y=26..29`)
    cv.hline(1, 29, 26, S_WHT)
    cv.hline(1, 30, 27, S_CRM)
    cv.hline(2, 30, 28, I2)
    cv.hline(3, 30, 29, I0)
    for cx0 in (3, 15, 26):
        cv.rect(cx0, 28, cx0 + 1, 29, S_ASH_A)

    return cv.to_overlay_image("c36_win_starchart_stained_2w")


def _build_addon_summoning_circle_2x2() -> Image.Image:
    """`2x2` (`32x32`) 3/4 Foreshortened Arcane Summoning Parapet Circle & Ritual Braziers (`role=prop_addon`)."""
    cv = GridCanvas(2, 2)

    cx, cy = 15.5, 16.5
    rx, ry = 12.5, 9.0

    # 1. Subtle Recessed Dark-Slate Inlay Groove & Glowing Outer/Inner Sigil Rings
    for y in range(5, 28):
        for x in range(2, 30):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            r = math.hypot(nx, ny)
            if 0.88 <= r <= 1.04:
                col = S_WHT if (x + y) % 9 == 0 else (T_CERULEAN if r < 0.96 else B_COBALT)
                cv.px(x, y, col)
            elif 0.56 <= r <= 0.66:
                cv.px(x, y, G_PALE if y < 16 else G_GOLD)
            elif r <= 0.22:
                # Glowing central mana nexus
                cv.px(x, y, S_WHT if r <= 0.11 else T_CERULEAN)

    # 2. Inscribed 6-Point Foreshortened Arcane Hexagram (`deg = 0, 60, 120, 180, 240, 300`)
    verts = []
    for deg in range(30, 390, 60):
        rad = math.radians(deg)
        verts.append((cx + 11.2 * math.cos(rad), cy + 8.0 * math.sin(rad)))
    for tri in ((0, 2, 4), (1, 3, 5)):
        for k in range(3):
            x0, y0 = verts[tri[k]]
            x1, y1 = verts[tri[(k + 1) % 3]]
            for s in range(21):
                t = s / 20.0
                px_i = int(round(x0 + (x1 - x0) * t))
                py_i = int(round(y0 + (y1 - y0) * t))
                cv.px(px_i, py_i, B_LAV_A if (s % 4 == 0) else T_CERULEAN)

    # 3. Four Corner Wrought-Iron & Gold Ritual Candle Braziers
    for bx, by in ((4, 9), (26, 9), (4, 23), (26, 23)):
        cv.rect(bx, by + 2, bx + 1, by + 4, I0)
        cv.hline(bx, bx + 1, by + 1, BRZ_HI)
        cv.px(bx, by, S_WHT)
        cv.px(bx + 1, by, G_GOLD)
        cv.px(bx, by - 1, G_PALE)

    return cv.to_overlay_image("c36_addon_summoning_circle_2x2")


def _build_addon_spellbook_lectern_2x1() -> Image.Image:
    """`2x1` (`32x16`) Spellbook Shop Lectern Display & Crystal Wand Rack (`role=prop_addon`)."""
    cv = GridCanvas(2, 1)

    # 1. Left: Burgundy-Velvet & Gilded Walnut Grimoire Display Lectern (`x=2..15, y=2..14`)
    cv.hline(3, 15, 14, I0)
    # Pedestal base (`x=5..12, y=10..13`)
    cv.rect(6, 10, 11, 13, W1)
    cv.vline(7, 10, 13, BRZ_HI)
    cv.hline(4, 13, 13, W2)
    cv.hline(5, 12, 12, G_GOLD)
    # Slanted velvet book board (`x=2..15, y=3..9`)
    cv.rect(2, 3, 15, 9, R_BURG)
    cv.hline(2, 15, 3, G_PALE)
    cv.hline(2, 15, 9, G_GOLD)
    cv.vline(2, 3, 9, G_GOLD)
    cv.vline(15, 3, 9, W0)
    # Open Illuminated Spellbook (`x=4..13, y=4..8`)
    cv.rect(4, 4, 8, 8, P_PCH)
    cv.rect(9, 4, 13, 8, P_IVR)
    cv.vline(8, 4, 8, R_CRIM)  # Book spine ribbon
    cv.px(8, 9, G_GOLD)
    # Glowing cerulean & cobalt rune diagrams on pages
    cv.px(5, 5, B_ROYAL)
    cv.px(6, 6, T_CERULEAN)
    cv.px(6, 7, S_WHT)
    cv.px(10, 5, R_CRIM)
    cv.px(11, 6, B_INDIGO)
    cv.px(11, 7, G_GOLD)

    # 2. Right: Polished Oak Arcane Wand & Crystal Staff Display Stand (`x=18..29, y=2..14`)
    cv.hline(19, 30, 14, I0)
    cv.rect(18, 11, 29, 13, W1)
    cv.hline(18, 29, 11, BRZ_HI)
    cv.vline(19, 5, 12, W2)
    cv.vline(28, 5, 12, W0)
    cv.hline(18, 29, 7, BRZ_MD)
    # Three upright arcane wands with glowing cerulean, gold & crimson crystal tips!
    for wx, tip_hi, tip_lo in ((21, S_WHT, T_CERULEAN), (24, G_PALE, G_GOLD), (26, B_LAV_A, R_RUBY)):
        cv.vline(wx, 4, 11, W3 if wx != 24 else BRZ_HI)
        cv.px(wx, 2, tip_hi)
        cv.px(wx, 3, tip_lo)
        cv.px(wx + 1, 3, tip_lo)

    return cv.to_overlay_image("c36_addon_spellbook_lectern_2x1")


def _build_win_crescent_diviner_2w() -> Image.Image:
    """`2x2` (`32x32`) Ornate Diviner's Salon Arched Window with Velvet Drapes & Crescent Orb (`role=window`)."""
    cv = GridCanvas(2, 2)

    # 1. Ornate Arched Limestone & Gilded Brass Salon Frame (`x=2..29, y=2..29`)
    for y in range(2, 27):
        if y >= 10:
            x0, x1 = 2, 29
        else:
            dy = 10 - y
            inset = int(round(12.0 - math.sqrt(max(0.0, 144.0 - dy * dy * 2.1))))
            x0, x1 = 2 + inset, 29 - inset
        for x in range(x0, x1 + 1):
            dist_edge = min(x - x0, x1 - x)
            if dist_edge == 0 or y == 2:
                col = I0 if x > 16 else I2
            elif dist_edge == 1 or y == 3:
                col = G_PALE if (x < 16 and y < 16) else (G_GOLD if x < 22 else BRZ_MD)
            elif dist_edge == 2:
                col = S_CRM if x < 16 else S_MD
            else:
                # Interior: Swagged Burgundy-Plum Velvet Curtains + Midnight Indigo Scrying Parlour!
                in_curtain_l = x <= x0 + 5 - ((y - 10) // 5 if y > 10 else 0)
                in_curtain_r = x >= x1 - 5 + ((y - 10) // 5 if y > 10 else 0)
                if (in_curtain_l or in_curtain_r) and y >= 5:
                    if y == 18:
                        col = G_GOLD  # Golden curtain tie-back tassels!
                    elif (x + y) % 3 == 0:
                        col = R_CRIM if x < 16 else R_BURG
                    elif (x + y) % 3 == 1:
                        col = R_BURG
                    else:
                        col = R_PLUM if x < 16 else R_DEEP
                else:
                    # Gilded Crescent Moon (`cx=16, cy=10`) + Glowing Cerulean Scrying Orb (`cx=16, cy=20`)
                    d_moon_outer = math.hypot(x - 15.5, y - 10.0)
                    d_moon_cut = math.hypot(x - 17.3, y - 9.3)
                    d_orb = math.hypot(x - 15.5, y - 20.0)
                    if d_moon_outer <= 3.6 and d_moon_cut > 2.8:
                        col = S_WHT if y <= 8 else (G_PALE if x <= 15 else G_GOLD)
                    elif d_orb <= 2.9:
                        col = S_WHT if (x <= 15 and y <= 19) else (T_CERULEAN if d_orb <= 2.1 else B_LAV_A)
                    elif y in (23, 24) and 13 <= x <= 18:
                        col = G_GOLD if x <= 15 else BRZ_DK  # Brass crystal-ball stand
                    elif (x, y) in ((11, 8), (20, 12), (11, 15), (20, 16)):
                        col = S_WHT if x == 11 else B_LAV_A
                    else:
                        col = B_ABYSS if y > 15 else B_INDIGO
            cv.px(x, y, col)

    # 2. Carved Stone Sill with Velvet Runner & Votive Candles (`x=1..30, y=26..29`)
    cv.hline(1, 29, 26, S_WHT)
    cv.hline(1, 30, 27, S_CRM)
    cv.hline(2, 30, 28, I2)
    cv.hline(3, 30, 29, I0)
    # Draped velvet sill cloth in center (`x=12..19, y=26..28`)
    cv.rect(12, 26, 19, 28, R_BURG)
    cv.hline(12, 19, 28, G_GOLD)

    return cv.to_overlay_image("c36_win_crescent_diviner_2w")


def author_c36_parts() -> list[Path]:
    """Author and verify all 9 signature `c36_*` parts under locked Beodeul 91-color rules."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    saved = [
        save_verified_part(_build_dome_astral_orrery_4x3(), PARTS_DIR / "c36_dome_astral_orrery_4x3.png"),
        save_verified_part(_build_finial_cerulean_crystal_2x2(), PARTS_DIR / "c36_finial_cerulean_crystal_2x2.png"),
        save_verified_part(_build_addon_rune_lintel_2x1(), PARTS_DIR / "c36_addon_rune_lintel_2x1.png"),
        save_verified_part(_build_chimney_alembic_hood_2x2(), PARTS_DIR / "c36_chimney_alembic_hood_2x2.png"),
        save_verified_part(_build_addon_golem_plinth_2x2(), PARTS_DIR / "c36_addon_golem_plinth_2x2.png"),
        save_verified_part(_build_win_starchart_stained_2w(), PARTS_DIR / "c36_win_starchart_stained_2w.png"),
        save_verified_part(_build_addon_summoning_circle_2x2(), PARTS_DIR / "c36_addon_summoning_circle_2x2.png"),
        save_verified_part(_build_addon_spellbook_lectern_2x1(), PARTS_DIR / "c36_addon_spellbook_lectern_2x1.png"),
        save_verified_part(_build_win_crescent_diviner_2w(), PARTS_DIR / "c36_win_crescent_diviner_2w.png"),
    ]
    return saved


# =============================================================================
# PART B — ASSEMBLE 10 GENUINELY DIVERSE WIZARD & ARCANE SANCTUM BUILDINGS
# =============================================================================

MANDATORY_TAGS = [
    "마법",
    "마도",
    "성소",
    "비전",
    "학술",
    "버들항",
    "wizard",
    "arcane",
    "sanctum",
    "mage",
    "scholar",
]


def _tags(*extra: str) -> list[str]:
    return list(dict.fromkeys([*MANDATORY_TAGS, *extra]))


def _flat_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slab_variants: list[str],
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a crisp stone-parapet flat-roof volume (`x0 .. x0+w-1`, `y_north .. y_north+deck_rows`)."""
    assert w >= 2 and deck_rows >= 1
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    stamps: list[dict[str, Any]] = [
        {"part": "rd_parapet_north_nw_1x1" if west_parapet else "rd_parapet_north_m_1x1", "x": x0, "y": y_north},
        *[{"part": "rd_parapet_north_m_1x1", "x": cx, "y": y_north} for cx in range(x0 + 1, x1)],
        {"part": "rd_parapet_north_ne_1x1" if east_parapet else "rd_parapet_north_m_1x1", "x": x1, "y": y_north},
    ]
    n_var = len(slab_variants)
    for cy in range(y_north + 1, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": slab_variants[(cx * 3 + cy) % n_var], "x": cx, "y": cy})
    for cy in range(y_north + 1, y_south):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})
    stamps.append({"part": "rd_parapet_south_sw_1x1" if west_parapet else "rd_parapet_south_m_1x1", "x": x0, "y": y_south})
    for cx in range(x0 + 1, x1):
        stamps.append({"part": "rd_parapet_south_m_1x1", "x": cx, "y": y_south})
    stamps.append({"part": "rd_parapet_south_se_1x1" if east_parapet else "rd_parapet_south_m_1x1", "x": x1, "y": y_south})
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


def _wall_span(x: int, y: int, w: int, left: str, mids: list[str], right: str) -> list[dict[str, Any]]:
    return [{"macro": "wall_span", "x": x, "y": y, "w": w, "left": left, "mids": mids, "right": right}]


def _band_span(x: int, y: int, w: int, left: str, mids: list[str], right: str) -> list[dict[str, Any]]:
    return [{"macro": "band_span", "x": x, "y": y, "w": w, "left": left, "mids": mids, "right": right}]


def _ridge_span(x: int, y: int, w: int, left: str, mids: list[str], right: str) -> list[dict[str, Any]]:
    return [{"macro": "ridge_span", "x": x, "y": y, "w": w, "left": left, "mids": mids, "right": right}]


def build_10_wizard_arcane_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    stone_tiles = ["c11_slab_stone_a", "c11_slab_stone_b"]
    slate_tiles = ["c11_slab_slate_a", "c11_slab_slate_b"]
    copper_tiles = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    marble_tiles = ["c17_slab_marble_a", "c17_slab_marble_b"]
    basalt_tiles = ["c21_slab_basalt_flat_a", "c21_slab_basalt_flat_b"]

    # =========================================================================
    # 1. `c36_archmage_spire_sanctum` — 대마도사의 전방 첨탑 성소 (12x11, large)
    #    Royal-slate flat-roof academy wing (`x=0..7`, recessed baseline `y=9`)
    #    with rooftop summoning circle + tall offset wizard spire (`x=8..11`)
    #    PROJECTING +1 tile forward (`y=10`!) with glowing cerulean crystal finial & AO seam!
    # =========================================================================
    b1_stamps: list[dict[str, Any]] = [
        # Recessed Left 8w 2-Story Royal-Slate Flat-Roof Academy Wing (`x=0..8` tucked under `x=8`, baseline `y=9`)
        *_flat_parapet_deck(0, 2, 9, 2, slate_tiles, west_parapet=True, east_parapet=False),
        {"part": "c36_addon_summoning_circle_2x2", "x": 1, "y": 2},
        {"part": "c11_roof_skylight_2x1", "x": 5, "y": 3},

        # 2F Ashlar Wall (`x=0..8, y=5..6`) with aligned star-chart stained glass (`x=1` & `x=5`)
        *_wall_span(0, 5, 9, "ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_mA"),
        {"part": "c36_win_starchart_stained_2w", "x": 1, "y": 5},
        {"part": "c36_win_starchart_stained_2w", "x": 5, "y": 5},

        # Molded Cornice (`y=7`) + 1F Ground Wall (`x=0..8, y=8..9`, baseline `y=9`)
        *_band_span(0, 7, 9, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_m"),
        *_wall_span(0, 8, 9, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_m"),
        {"part": "rs_win_stained_lancet", "x": 1, "y": 8},
        {"part": "addon_lantern_lit", "x": 3, "y": 8},
        {"part": "c36_addon_rune_lintel_2x1", "x": 4, "y": 7},
        {"part": "cavity_arch_2x2", "x": 4, "y": 8},
        {"part": "c05_sign_star_wand_1x1", "x": 6, "y": 8},

        # Crisp Vertical Spire-Seam AO Shadow along curved cylinder seam (`x=8, y=5..9`)!
        {"part": "rs_shadow_spire_seam_5h", "x": 8, "y": 5},

        # Forward +1 Tile Projecting Tall Offset Wizard Spire (`x=8..11, y=0..10`, baseline `y=10`!)
        {"part": "sl_tower_base_cylinder_slit_4x3", "x": 8, "y": 8},
        {"part": "rs_tower_arcane_shaft_4w", "x": 8, "y": 6},
        {"part": "rs_tower_arcane_gallery_4w", "x": 8, "y": 5},
        {"part": "sl_tower_conical_spire", "x": 8, "y": 1},
        {"part": "c36_finial_cerulean_crystal_2x2", "x": 9, "y": 0},
    ]
    buildings.append({
        "id": "c36_archmage_spire_sanctum",
        "name": "대마도사의 전방 첨탑 성소",
        "enName": "High Archmage's Offset Spire Sanctum",
        "description": "소환진과 채광창이 놓인 청회색 슬레이트 평지붕 연구 본관 우측 전방으로 마력 수정 피니얼이 빛나는 고깔 원통 마법사 첨탑이 1칸 돌출된 대마도사의 성소.",
        "cat": "town",
        "interior": ["study", "library"],
        "tags": _tags(
            "대마도사", "마법사탑", "마탑", "첨탑성소", "소환진", "마력수정", "룬문설주",
            "archmage", "wizard-spire", "offset-spire", "arcane-sanctum", "summoning-circle",
        ),
        "width": 12,
        "height": 11,
        "stamps": b1_stamps,
        "doorEvents": [
            {
                "x": 4, "y": 8, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 2. `c36_astral_orrery_pavilion` — 대천문 황동 혼천의 관측전 (13x10, large)
    #    Stepped limestone & indigo-slate dome hall (`x=4..12`, baseline `y=8`)
    #    crowned by `c36_dome_astral_orrery_4x3` + rooftop brass orrery (`x=9..10`) +
    #    recessed left stargazing telescope terrace (`x=0..4`, baseline `y=7`) +
    #    +1 tile forward projecting rune entrance pavilion (`x=5..8`, baseline `y=9`)!
    # =========================================================================
    b2_stamps: list[dict[str, Any]] = [
        # Recessed -1 Tile Left Stargazing Telescope Terrace Wing (`x=0..4, y=3..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 3, 5, 1, stone_tiles, west_parapet=True, east_parapet=False),
        {"part": "c17_roof_brass_telescope_2x2", "x": 1, "y": 2},
        *_slate_eave_span(0, 5, 5, right_cap=False),
        *_wall_span(0, 6, 5, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_m"),
        {"part": "c36_win_starchart_stained_2w", "x": 1, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},

        # Middle Stepped Limestone & Indigo-Slate Dome Hall (`x=4..12, y=0..8`, baseline `y=8`)
        *_flat_parapet_deck(4, 1, 9, 2, slate_tiles),
        {"part": "c36_dome_astral_orrery_4x3", "x": 5, "y": 0},
        {"part": "c17_roof_orrery_globe_2x2", "x": 10, "y": 1},
        *_wall_span(4, 4, 9, "ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_r"),
        {"part": "rm_win_rose_oculus_2w", "x": 6, "y": 4},
        {"part": "c36_win_starchart_stained_2w", "x": 10, "y": 4},
        *_band_span(4, 6, 9, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_wall_span(4, 7, 9, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "c36_win_starchart_stained_2w", "x": 10, "y": 7},

        # AO shadow seams framing the +1 tile forward projecting entrance pavilion (`x=5..8`)
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 7},

        # Forward +1 Tile Projecting Astral Portico (`x=5..8, y=6..9`, baseline `y=9`!)
        {"part": "ge_portico_canopy_l", "x": 5, "y": 6},
        {"part": "ge_portico_canopy_m", "x": 6, "y": 6},
        {"part": "ge_portico_canopy_m", "x": 7, "y": 6},
        {"part": "ge_portico_canopy_r", "x": 8, "y": 6},
        {"part": "c08_crest_pediment_2x1", "x": 6, "y": 6},
        *_wall_span(5, 8, 4, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "rs_col_paladin_pier", "x": 5, "y": 7},
        {"part": "c36_addon_rune_lintel_2x1", "x": 6, "y": 7},
        {"part": "cavity_arch_2x2", "x": 6, "y": 8},
        {"part": "rs_col_paladin_pier", "x": 8, "y": 7},
        {"part": "c17_sign_compass_map_1x1", "x": 9, "y": 7},
    ]
    buildings.append({
        "id": "c36_astral_orrery_pavilion",
        "name": "대천문 황동 혼천의 관측전",
        "enName": "Grand Astral Orrery Pavilion",
        "description": "청남색 슬레이트와 황동 경선 리브가 어우러진 대천문 돔과 옥상 혼천의·좌측 단차 망원경 관측 테라스·전방 돌출 룬 현관이 조화를 이룬 천문 관측전.",
        "cat": "town",
        "interior": ["study", "classroom"],
        "tags": _tags(
            "천문대", "혼천의", "천체관측전", "천문돔", "망원경", "별자리", "점성학",
            "astral-orrery", "observatory", "orrery-dome", "planetarium", "telescope",
        ),
        "width": 13,
        "height": 10,
        "stamps": b2_stamps,
        "doorEvents": [
            {
                "x": 6, "y": 8, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 3. `c36_golem_automaton_foundry` — 마도 골렘·오토마톤 주조 공방 (12x9, large)
    #    Fortified basalt/granite workshop (`x=0..7`, baseline `y=8`) with hoist crane &
    #    glowing blast furnace vent + recessed stone tool annex (`x=8..11`, baseline `y=6`)
    #    and paved outdoor stone golem sculpting yard (`c36_addon_golem_plinth_2x2`)!
    # =========================================================================
    b3_stamps: list[dict[str, Any]] = [
        # Recessed Right Stone Sculpting Tool Annex (`x=7..11` tucked under `x=7`, `y=2..6`, baseline `y=6`)
        *_flat_parapet_deck(7, 2, 5, 1, basalt_tiles, west_parapet=False, east_parapet=True),
        *_slate_eave_span(7, 4, 5, right_cap=True),
        *_wall_span(7, 5, 5, "cf_wall_granite_mA", ["cf_wall_granite_mB"], "cf_wall_granite_r"),
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 5},
        {"part": "cf_win_granite_2w", "x": 9, "y": 5},

        # Paved Outdoor Golem-Sculpting Yard (`x=8..11, y=7..8`) + Golem Plinth Frame!
        *[
            {"part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": cy}
            for cy in (7, 8)
            for cx in range(8, 12)
        ],
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 7},
        {"part": "c36_addon_golem_plinth_2x2", "x": 9, "y": 6},
        {"part": "c04_addon_stone_blocks_2x1", "x": 9, "y": 8},

        # Forward Left 8w Fortified Basalt & Granite Foundry Hall (`x=0..7, y=0..8`, baseline `y=8`)
        *_flat_parapet_deck(0, 1, 8, 2, basalt_tiles),
        {"part": "cg_chimney_blast_furnace", "x": 1, "y": 0},
        {"part": "c16_roof_gear_vent_2x2", "x": 3, "y": 1},
        {"part": "c12_roof_cargo_hoist_2x2", "x": 5, "y": 2},

        # 2F Fortified Basalt Wall (`x=0..7, y=4..5`)
        *_wall_span(0, 4, 8, "cf_wall_basalt_l", ["cf_wall_basalt_mA", "cf_wall_basalt_mB"], "cf_wall_basalt_r"),
        {"part": "cf_win_basalt_2w", "x": 1, "y": 4},
        {"part": "c36_win_starchart_stained_2w", "x": 4, "y": 4},

        # Stone Cornice (`y=6`) + 1F Heavy Granite Foundry Facade (`x=0..7, y=7..8`, baseline `y=8`)
        *_band_span(0, 6, 8, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_wall_span(0, 7, 8, "cf_wall_granite_l", ["cf_wall_granite_mA", "cf_wall_granite_mB"], "cf_wall_granite_r"),
        {"part": "addon_lantern_lit", "x": 1, "y": 7},
        {"part": "c36_addon_rune_lintel_2x1", "x": 2, "y": 6},
        {"part": "cavity_arch_2x2", "x": 2, "y": 7},
        {"part": "c16_sign_gear_1x1", "x": 4, "y": 7},
        {"part": "cf_win_granite_2w", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c36_golem_automaton_foundry",
        "name": "마도 골렘·오토마톤 주조 공방",
        "enName": "Golem & Automaton Foundry",
        "description": "인양 크레인과 용광로 환기구가 솟은 현무암 주조 본동 옆으로 야외 포석 작업장과 마력핵 석조 골렘 조각틀이 펼쳐진 마도 공학 주조소.",
        "cat": "town",
        "interior": ["workshop"],
        "tags": _tags(
            "골렘공방", "오토마톤", "마도공학", "주조소", "대장간", "자동인형", "크레인",
            "golem-foundry", "automaton", "artificer", "workshop", "forge", "construct",
        ),
        "width": 12,
        "height": 9,
        "stamps": b3_stamps,
        "doorEvents": [
            {
                "x": 2, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 4. `c36_alchemist_distillation_conservatory` — 연금술 증류 유리온실 연구원 (12x9, large)
    #    Stepped copper-patina flat-roof apothecary (`x=0..5`, forward baseline `y=8`)
    #    crowned with `c36_chimney_alembic_hood_2x2` + recessed proper 3/4 beveled
    #    glass herbarium (`x=6..11`, baseline `y=7` = -1 tile recessed, SD3!)
    # =========================================================================
    b4_stamps: list[dict[str, Any]] = [
        # Recessed Right 6w True 3/4 Beveled Glass Herbarium Wing (`x=5..11` tucked under `x=5`, baseline `y=7`)
        *_ridge_span(5, 2, 7, "c05_greenhouse_roof_l", ["c05_greenhouse_roof_m"], "c05_greenhouse_roof_r"),
        {"part": "c05_greenhouse_wall_2w", "x": 6, "y": 5},
        {"part": "c05_greenhouse_wall_2w", "x": 8, "y": 5},
        {"part": "c05_greenhouse_wall_2w", "x": 10, "y": 5},
        *_wall_span(6, 6, 6, "ge_wall_plinth_m", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "c05_greenhouse_wall_2w", "x": 6, "y": 5},
        {"part": "c05_greenhouse_wall_2w", "x": 8, "y": 5},
        {"part": "c05_greenhouse_wall_2w", "x": 10, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        {"part": "c05_addon_herb_planters_2x1", "x": 7, "y": 7},
        {"part": "c05_addon_herb_planters_2x1", "x": 10, "y": 7},

        # Forward Left 6w Stepped Copper Flat-Roof Distillation Apothecary (`x=0..5, y=0..8`, baseline `y=8`)
        *_flat_parapet_deck(0, 1, 6, 2, copper_tiles),
        {"part": "c36_chimney_alembic_hood_2x2", "x": 1, "y": 0},
        {"part": "cg_chimney_alchemist_flue", "x": 4, "y": 0},
        *_wall_span(0, 4, 6, "ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_r"),
        {"part": "c36_win_starchart_stained_2w", "x": 1, "y": 4},
        {"part": "tc_win_amber_lit", "x": 4, "y": 4},
        *_band_span(0, 6, 6, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_wall_span(0, 7, 6, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "addon_lantern_lit", "x": 0, "y": 7},
        {"part": "c36_addon_rune_lintel_2x1", "x": 1, "y": 6},
        {"part": "cavity_arch_2x2", "x": 1, "y": 7},
        {"part": "c05_sign_potion_1x1", "x": 3, "y": 7},
        {"part": "tc_win_casement_lit_2w", "x": 4, "y": 7},
    ]
    buildings.append({
        "id": "c36_alchemist_distillation_conservatory",
        "name": "연금술 증류 유리온실 연구원",
        "enName": "Alchemist's Distillation Conservatory",
        "description": "구리 알렘빅 증류기 후드가 솟아 있는 동판 평지붕 연금 연구동과, 한 칸 뒤로 물러선 정통 3/4 완만한 모임지붕 유리 약초원이 맞물린 연금술 연구원.",
        "cat": "town",
        "interior": ["apothecary", "study"],
        "tags": _tags(
            "연금술연구원", "증류소", "알렘빅", "유리온실", "약초원", "포션공방",
            "alchemist", "distillation", "alembic", "conservatory", "herbarium", "apothecary",
        ),
        "width": 12,
        "height": 9,
        "stamps": b4_stamps,
        "doorEvents": [
            {
                "x": 1, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 5. `c36_forbidden_rune_archive` — 금서·고대 룬 문헌 보관고 (11x10, large)
    #    Window-aligned royal-slate gothic vault (`x=0..7`, baseline `y=8`) +
    #    +1 tile forward carved rune portal (`x=2..5`, baseline `y=9`) +
    #    -1 tile recessed quiet reading wing (`x=8..10`, baseline `y=7`)!
    # =========================================================================
    b5_stamps: list[dict[str, Any]] = [
        # Recessed Right 3w Quiet Reading Wing (`x=7..10` tucked under `x=7`, `y=2..7`, baseline `y=7`)
        *_flat_parapet_deck(7, 2, 4, 2, slate_tiles, west_parapet=False, east_parapet=True),
        {"part": "c11_roof_skylight_2x1", "x": 8, "y": 3},
        *_slate_eave_span(7, 5, 4, right_cap=True),
        *_wall_span(7, 6, 4, "ge_wall_plinth_m", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
        {"part": "rs_win_stained_lancet", "x": 9, "y": 6},

        # Main 8w 2-Story Royal-Slate Gothic Vault (`x=0..7, y=1..8`, baseline `y=8`)
        *_ridge_span(0, 1, 8, "sl_roof_hip_l", ["sl_roof_hip_mA", "sl_roof_hip_mB"], "sl_roof_hip_r"),
        {"part": "c36_finial_cerulean_crystal_2x2", "x": 3, "y": 0},
        {"part": "sl_gable_valley_4w", "x": 2, "y": 1},
        {"part": "sl_gable_front_4w", "x": 2, "y": 3},

        # Strict Horizontal & Vertical Window Alignment (`x=0..1`, `x=3..4`, `x=6..7`)
        *_wall_span(0, 4, 8, "ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_r"),
        {"part": "sl_win_lancet_pair_2w", "x": 0, "y": 4},
        {"part": "c36_win_starchart_stained_2w", "x": 3, "y": 4},
        {"part": "sl_win_lancet_pair_2w", "x": 6, "y": 4},

        *_band_span(0, 6, 8, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_wall_span(0, 7, 8, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "rs_win_stained_lancet", "x": 0, "y": 7},
        {"part": "rs_win_stained_lancet", "x": 6, "y": 7},

        # AO shadow seams flanking the +1 tile forward Carved Rune Portal (`x=2..5`)
        {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 7},

        # Forward +1 Tile Projecting Carved Rune Portal (`x=2..5, y=6..9`, baseline `y=9`!)
        *_slate_eave_span(2, 6, 4, right_cap=True),
        *_wall_span(2, 8, 4, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "rs_col_paladin_pier", "x": 2, "y": 7},
        {"part": "c36_addon_rune_lintel_2x1", "x": 3, "y": 7},
        {"part": "cavity_arch_2x2", "x": 3, "y": 8},
        {"part": "rs_col_paladin_pier", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c36_forbidden_rune_archive",
        "name": "금서·고대 룬 문헌 보관고",
        "enName": "Forbidden Rune & Grimoire Archive",
        "description": "정렬된 고딕 성좌 스테인드글라스 창열과 로열 슬레이트 지붕 아래, 고대 룬 문설주가 새겨진 전방 돌출 현관과 우측 후퇴 열람동이 맞물린 금서 보관고.",
        "cat": "town",
        "interior": ["library", "study"],
        "tags": _tags(
            "금서보관소", "룬문헌고", "고딕서고", "마도서관", "그리모어", "고문서관",
            "rune-archive", "grimoire-vault", "forbidden-library", "scriptorium", "library",
        ),
        "width": 11,
        "height": 10,
        "stamps": b5_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 8, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 6. `c36_spellscroll_wand_emporium` — 마법 주문서·지팡이 만물상 (9x9, large)
    #    Cozy arcane corner shop (`x=0..4`, baseline `y=8`) with intact steep slate
    #    attic gable, starry banner, glowing book display window, `c36_addon_spellbook_lectern_2x1`,
    #    and -1 tile recessed living annex (`x=5..8`, baseline `y=7`)!
    # =========================================================================
    b6_stamps: list[dict[str, Any]] = [
        # Recessed Right 4w Wizard's Cozy Living Annex (`x=4..8` tucked under `x=4`, `y=2..7`, baseline `y=7`)
        *_flat_parapet_deck(4, 2, 5, 2, slate_tiles, west_parapet=False, east_parapet=True),
        {"part": "nr_chimney_twinpot_2x2", "x": 7, "y": 1},
        *_slate_eave_span(4, 5, 5, right_cap=True),
        *_wall_span(4, 6, 5, "ge_wall_plinth_m", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 6},
        {"part": "c36_win_starchart_stained_2w", "x": 6, "y": 6},
        {"part": "addon_lantern_lit", "x": 8, "y": 6},
        # Outdoor spellbook lectern & wand rack nestled in the front corner pocket (`x=6..7, y=8`)!
        {"part": "c36_addon_spellbook_lectern_2x1", "x": 6, "y": 8},

        # Forward Left 5w Steep Royal-Slate Gable Arcane Shop (`x=0..4, y=0..8`, baseline `y=8`)
        {"part": "nr_gable_cap_slate_5w", "x": 0, "y": 0},
        {"part": "nr_gable_slope_slate_5w", "x": 0, "y": 2},
        {"part": "nr_gable_front_slate_5w", "x": 0, "y": 3},
        *_band_span(0, 6, 5, "nr_band_oak_l", ["nr_band_oak_m"], "nr_band_oak_r"),
        *_wall_span(0, 7, 5, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "tc2_banner_crest_alt_1x2", "x": 0, "y": 7},
        {"part": "cavity_single_1x2", "x": 1, "y": 7},
        {"part": "c05_sign_star_wand_1x1", "x": 2, "y": 7},
        {"part": "c02_win_book_display_2w", "x": 3, "y": 7},
    ]
    buildings.append({
        "id": "c36_spellscroll_wand_emporium",
        "name": "마법 주문서·지팡이 만물상",
        "enName": "Spell-Scroll & Wand Emporium",
        "description": "급경사 슬레이트 다락 박공 아래 별빛 휘장과 고서 쇼윈도, 야외 마도서 독서대·지팡이 진열대가 손님을 맞이하고 우측 뒤로 살림 별채가 물러선 마법 도구 상점.",
        "cat": "town",
        "interior": ["shop", "house"],
        "tags": _tags(
            "마법상점", "주문서상점", "지팡이상점", "마도구점", "스크롤", "만물상",
            "wand-shop", "scroll-shop", "magic-shop", "arcane-emporium", "shop",
        ),
        "width": 9,
        "height": 9,
        "stamps": b6_stamps,
        "doorEvents": [
            {
                "x": 1, "y": 7, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 7. `c36_elemental_resonance_tower` — 원소 공명 마도사 탑 (6x11, medium)
    #    Compact tall 6x11 violet-slate mage tower (`x=0..5, y=0..9`) with glowing
    #    parapet braziers & cerulean crystal resonator + +1 tile forward stepped doorway (`y=10`)!
    # =========================================================================
    b7_stamps: list[dict[str, Any]] = [
        # Upper Parapet Deck (`x=0..5, y=2..4`) crowned with Crystal Finial + Twin Glowing Braziers
        *_flat_parapet_deck(0, 2, 6, 2, slate_tiles),
        {"part": "c19_roof_temple_brazier_1x2", "x": 0, "y": 1},
        {"part": "c36_finial_cerulean_crystal_2x2", "x": 2, "y": 0},
        {"part": "c19_roof_temple_brazier_1x2", "x": 5, "y": 1},

        # 3F Resonance Chamber (`x=0..5, y=5..6`)
        *_wall_span(0, 5, 6, "ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_r"),
        *_wall_span(0, 5, 6, "bg_wall_slate1f_l", ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"], "bg_wall_slate1f_r"),
        {"part": "tw_win_arrow_slit_1w", "x": 0, "y": 5},
        {"part": "c36_win_starchart_stained_2w", "x": 2, "y": 5},
        {"part": "tw_win_arrow_slit_1w", "x": 5, "y": 5},

        # 2F/1F Recessed Flanking Shaft (`x=0..5, y=7..9`, baseline `y=9`)
        *_band_span(0, 7, 6, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_wall_span(0, 8, 6, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        *_wall_span(0, 8, 6, "bg_wall_slate1f_l", ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"], "bg_wall_slate1f_r"),
        {"part": "c12_ao_seam_left_1x3", "x": 0, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 8},

        # Forward +1 Tile Stepped Arcane Doorway (`x=1..4, y=7..10`, baseline `y=10`!)
        *_slate_eave_span(1, 7, 4, right_cap=True),
        *_wall_span(1, 9, 4, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "addon_lantern_lit", "x": 1, "y": 9},
        {"part": "c36_addon_rune_lintel_2x1", "x": 2, "y": 8},
        {"part": "cavity_arch_2x2", "x": 2, "y": 9},
        {"part": "c05_sign_star_wand_1x1", "x": 4, "y": 9},
    ]
    buildings.append({
        "id": "c36_elemental_resonance_tower",
        "name": "원소 공명 마도사 탑",
        "enName": "Elemental Resonance Tower",
        "description": "청자색 점판암 탑신 꼭대기 난간에 한 쌍의 성화 화로와 세룰리안 공명 수정이 타오르고, 1층에 단차 돌출 룬 출입구가 자리한 고층 마도사 탑.",
        "cat": "town",
        "interior": ["study"],
        "tags": _tags(
            "원소탑", "마도사탑", "공명탑", "마탑", "성화화로", "청석탑",
            "elemental-tower", "mage-tower", "resonance-spire", "brazier", "wizard-tower",
        ),
        "width": 6,
        "height": 11,
        "stamps": b7_stamps,
        "doorEvents": [
            {
                "x": 2, "y": 9, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 8. `c36_enchanters_courtyard_academy` — 마법부여사 중정 학술원 (14x11, xlarge)
    #    U-shaped scholars' cloister: recessed central hall (`x=4..9`, baseline `y=8`) +
    #    +2 tiles forward twin skylight wings (`x=0..3` & `x=10..13`, baseline `y=10`) +
    #    paved central fountain courtyard (`x=4..9, y=9..10`)!
    # =========================================================================
    b8_stamps: list[dict[str, Any]] = [
        # Recessed Central Cloister Hall (`x=3..10` backing, visible `x=4..9, y=0..8`, baseline `y=8`)
        *_flat_parapet_deck(3, 0, 8, 2, slate_tiles),
        {"part": "c36_finial_cerulean_crystal_2x2", "x": 6, "y": 0},
        *_wall_span(3, 3, 8, "ge_wall_stone_mA", ["ge_wall_stone_mB", "ge_wall_stone_mA"], "ge_wall_stone_mB"),
        {"part": "c36_win_starchart_stained_2w", "x": 4, "y": 3},
        {"part": "c36_win_starchart_stained_2w", "x": 8, "y": 3},
        *_band_span(3, 5, 8, "ge_band_stone_m", ["ge_band_stone_m"], "ge_band_stone_m"),
        *_wall_span(3, 6, 8, "ge_wall_plinth_m", ["ge_wall_plinth_m"], "ge_wall_plinth_m"),
        {"part": "c36_addon_rune_lintel_2x1", "x": 6, "y": 5},
        {"part": "addon_lantern_lit", "x": 5, "y": 6},
        {"part": "cavity_arch_2x2", "x": 6, "y": 6},
        {"part": "c17_sign_owl_book_1x1", "x": 8, "y": 6},

        # Paved Flagstone Cloister Courtyard (`x=4..9, y=8..10`) + Central Marble Fountain (`y=9..10`)!
        *[
            {"part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": cy}
            for cy in (8, 9, 10)
            for cx in range(4, 10)
        ],
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 6},
        {"part": "eu_mudejar_patio_fountain_2w", "x": 6, "y": 9},
        {"part": "c17_addon_marble_statue_1x2", "x": 4, "y": 8},
        {"part": "c17_addon_marble_statue_1x2", "x": 9, "y": 8},

        # Forward +2 Tile West Skylight Wing (`x=0..3, y=1..10`, baseline `y=10`!)
        *_flat_parapet_deck(0, 1, 4, 3, slate_tiles),
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 2},
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 3},
        *_slate_eave_span(0, 5, 4, right_cap=True),
        *_wall_span(0, 6, 4, "ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_r"),
        {"part": "c36_win_starchart_stained_2w", "x": 1, "y": 6},
        *_band_span(0, 8, 4, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_wall_span(0, 9, 4, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "rs_win_stained_lancet", "x": 1, "y": 9},

        # Forward +2 Tile East Skylight Wing (`x=10..13, y=1..10`, baseline `y=10`!)
        *_flat_parapet_deck(10, 1, 4, 3, slate_tiles),
        {"part": "c11_roof_skylight_2x1", "x": 11, "y": 2},
        {"part": "c11_roof_skylight_2x1", "x": 11, "y": 3},
        *_slate_eave_span(10, 5, 4, right_cap=True),
        *_wall_span(10, 6, 4, "ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_r"),
        {"part": "c36_win_starchart_stained_2w", "x": 11, "y": 6},
        *_band_span(10, 8, 4, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_wall_span(10, 9, 4, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "rs_win_stained_lancet", "x": 11, "y": 9},
    ]
    buildings.append({
        "id": "c36_enchanters_courtyard_academy",
        "name": "마법부여사 중정 학술원",
        "enName": "Enchanter's Courtyard Academy",
        "description": "유리 채광 천창을 얹은 좌우 대칭 연구 익랑이 포석 분수 중정을 U자로 감싸 안고, 중앙 회랑 본관에 수정 피니얼과 룬 현관이 빛나는 마법부여 학술원.",
        "cat": "town",
        "interior": ["classroom", "library", "study"],
        "tags": _tags(
            "마법부여", "인챈트학술원", "중정학술원", "분수중정", "마법학교", "천창익랑",
            "enchanter-academy", "courtyard-cloister", "fountain-courtyard", "magic-academy", "classroom",
        ),
        "width": 14,
        "height": 11,
        "stamps": b8_stamps,
        "doorEvents": [
            {
                "x": 6, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 9. `c36_diviners_fortune_salon` — 점성술·예언가의 벨벳 살롱 (9x10, large)
    #    Ornate indigo-slate mansard townhouse (`x=3..8`, forward baseline `y=9`) with
    #    `c36_win_crescent_diviner_2w`, velvet awning & candle lantern +
    #    -1 tile recessed parlour annex (`x=0..2`, baseline `y=8`)!
    # =========================================================================
    b9_stamps: list[dict[str, Any]] = [
        # Recessed Left 3w Parlour Reading Annex (`x=0..3` tucked under `x=3`, `y=4..8`, baseline `y=8`)
        *_flat_parapet_deck(0, 4, 4, 1, slate_tiles, west_parapet=True, east_parapet=False),
        *_slate_eave_span(0, 6, 4, right_cap=False),
        *_wall_span(0, 7, 4, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_m"),
        {"part": "c05_win_arcane_stained_2w", "x": 0, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 6},

        # Forward Right 6w Ornate Mansard Diviner's Salon (`x=3..8, y=0..9`, baseline `y=9`)
        *_flat_parapet_deck(3, 1, 6, 1, slate_tiles),
        {"part": "c24_iron_cresting_2x1", "x": 4, "y": 0},
        {"part": "c24_iron_cresting_2x1", "x": 6, "y": 0},
        *_wall_span(3, 3, 6, "c24_mansard_eave_l", ["c24_mansard_eave_m"], "c24_mansard_eave_r"),
        {"part": "c24_mansard_dormer_2x2", "x": 4, "y": 3},
        {"part": "c24_mansard_oculus_1x2", "x": 7, "y": 3},

        # 2F Diviner's Parlour (`x=3..8, y=5..6`) with Crescent Moon & Velvet Window!
        *_wall_span(3, 5, 6, "ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_r"),
        *_wall_span(3, 5, 6, "rm_wall_marble2f_l", ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"], "rm_wall_marble2f_r"),
        {"part": "c27_banner_crimson_gold_1x2", "x": 3, "y": 5},
        {"part": "c36_win_crescent_diviner_2w", "x": 5, "y": 5},
        {"part": "addon_lantern_lit", "x": 8, "y": 5},

        # Molded Marble Cornice (`y=7`) + 1F Salon Shopfront (`x=3..8, y=8..9`, baseline `y=9`)
        *_band_span(3, 7, 6, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_band_span(3, 7, 6, "rm_band_l", ["rm_band_m"], "rm_band_r"),
        *_wall_span(3, 8, 6, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        *_wall_span(3, 8, 6, "rm_wall_rustic1f_l", ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"], "rm_wall_rustic1f_r"),
        {"part": "addon_lantern_lit", "x": 3, "y": 8},
        {"part": "cavity_single_1x2", "x": 4, "y": 8},
        {"part": "c05_sign_star_wand_1x1", "x": 5, "y": 8},
        {"part": "c15_addon_bistro_awning_2x1", "x": 6, "y": 7},
        {"part": "c36_win_crescent_diviner_2w", "x": 6, "y": 8},
    ]
    buildings.append({
        "id": "c36_diviners_fortune_salon",
        "name": "점성술·예언가의 벨벳 살롱",
        "enName": "Diviner's & Fortune-Teller's Salon",
        "description": "우아한 청회색 맨사드 지붕과 초승달·수정구 벨벳 아치창, 자주색 차양과 촛불 등불이 신비로운 분위기를 자아내는 점성술·예언가의 살롱.",
        "cat": "town",
        "interior": ["shop", "study", "house"],
        "tags": _tags(
            "점성술살롱", "예언가", "점술집", "타로살롱", "수정구", "초승달창", "맨사드",
            "diviner", "fortune-teller", "astrology-salon", "tarot", "mansard", "mystic-shop",
        ),
        "width": 9,
        "height": 10,
        "stamps": b9_stamps,
        "doorEvents": [
            {
                "x": 4, "y": 8, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 10. `c36_grand_arcane_collegium` — 대마법 평의회 총본산 학림원 (14x10, large)
    #     Imposing 14x10 symmetrical 3-tier stepped slate-and-marble college:
    #     Tier 1 (`14w` recessed marble/slate wings `y=2..8`) -> Tier 2 (`8w` council deck `y=1..3`)
    #     -> Tier 3 (`c36_dome_astral_orrery_4x3` apex `y=0..2`) + +1 tile forward projecting
    #     central 6w marble colonnade (`x=4..9`, baseline `y=9`!)
    # =========================================================================
    b10_stamps: list[dict[str, Any]] = [
        # Solid Ashlar Backing across `x=0..13, y=4..8` so 0px quoin leak on `rm_*` edges
        *_wall_span(0, 4, 14, "ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_r"),
        *_band_span(0, 6, 14, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_wall_span(0, 7, 14, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),

        # --- Tier 1: Outer Symmetrical 14w Slate-and-Marble Wings (`x=0..3` & `x=10..13`, baseline `y=8`) ---
        *_flat_parapet_deck(0, 2, 4, 1, slate_tiles, west_parapet=True, east_parapet=False),
        {"part": "c08_addon_marble_balustrade_2x1", "x": 1, "y": 3},
        *_flat_parapet_deck(10, 2, 4, 1, slate_tiles, west_parapet=False, east_parapet=True),
        {"part": "c08_addon_marble_balustrade_2x1", "x": 11, "y": 3},

        *_wall_span(0, 4, 14, "rm_wall_marble2f_l", ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"], "rm_wall_marble2f_r"),
        *_band_span(0, 6, 14, "rm_band_l", ["rm_band_m"], "rm_band_r"),
        *_wall_span(0, 7, 14, "rm_wall_rustic1f_l", ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"], "rm_wall_rustic1f_r"),

        {"part": "c36_win_starchart_stained_2w", "x": 1, "y": 4},
        {"part": "c36_win_starchart_stained_2w", "x": 11, "y": 4},
        {"part": "rm_win_pediment_day_2w", "x": 1, "y": 7},
        {"part": "rm_win_pediment_day_2w", "x": 11, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 7},
        {"part": "c17_addon_marble_statue_1x2", "x": 3, "y": 7},
        {"part": "c17_addon_marble_statue_1x2", "x": 10, "y": 7},

        # --- Tier 2: Stepped 8w Upper Marble-and-Slate Council Deck (`x=3..10, y=1..3`) ---
        *_flat_parapet_deck(3, 1, 8, 2, marble_tiles),
        {"part": "c36_finial_cerulean_crystal_2x2", "x": 3, "y": 0},
        {"part": "c36_finial_cerulean_crystal_2x2", "x": 9, "y": 0},

        # --- Tier 3: Crowning Astral Orrery Dome (`x=5..8, y=0..2`) ---
        {"part": "c36_dome_astral_orrery_4x3", "x": 5, "y": 0},

        # --- Central +1 Tile Forward Projecting 6w Grand Colonnade (`x=4..9, y=4..9`, baseline `y=9`!) ---
        *_wall_span(4, 4, 6, "ge_wall_stone_l", ["ge_wall_stone_mA"], "ge_wall_stone_r"),
        *_wall_span(4, 4, 6, "rm_wall_marble2f_l", ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"], "rm_wall_marble2f_r"),
        {"part": "sl_win_balustrade_1w", "x": 4, "y": 4},
        {"part": "c36_win_starchart_stained_2w", "x": 6, "y": 4},
        {"part": "sl_win_balustrade_1w", "x": 9, "y": 4},

        {"part": "ge_portico_canopy_l", "x": 4, "y": 6},
        {"part": "ge_portico_canopy_m", "x": 5, "y": 6},
        {"part": "ge_portico_canopy_m", "x": 6, "y": 6},
        {"part": "ge_portico_canopy_m", "x": 7, "y": 6},
        {"part": "ge_portico_canopy_m", "x": 8, "y": 6},
        {"part": "ge_portico_canopy_r", "x": 9, "y": 6},
        {"part": "c36_addon_rune_lintel_2x1", "x": 6, "y": 6},

        {"part": "ge_portico_recess_1x2", "x": 4, "y": 8},
        {"part": "ge_portico_recess_1x2", "x": 5, "y": 8},
        {"part": "ge_portico_recess_1x2", "x": 6, "y": 8},
        {"part": "ge_portico_recess_1x2", "x": 7, "y": 8},
        {"part": "ge_portico_recess_1x2", "x": 8, "y": 8},
        {"part": "ge_portico_recess_1x2", "x": 9, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 4, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 5, "y": 8},
        {"part": "cavity_double_2x2", "x": 6, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 8, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 9, "y": 8},
        {"part": "c17_sign_owl_book_1x1", "x": 8, "y": 7},
    ]
    buildings.append({
        "id": "c36_grand_arcane_collegium",
        "name": "대마법 평의회 총본산 학림원",
        "enName": "Grand Arcane Council Collegium",
        "description": "대칭형 청석·백대리석 3단 계단식 매스 꼭대기에 대천문 돔과 쌍수정 첨탑이 솟고, 중앙 전방으로 4열주 대리석 콜로네이드가 돌출된 대마법 평의회 총본산.",
        "cat": "town",
        "interior": ["great_hall", "classroom", "library"],
        "tags": _tags(
            "대마법평의회", "학림원", "마법의회", "총본산", "마법대학본관", "콜로네이드", "3단평지붕",
            "arcane-collegium", "mage-council", "grand-college", "colonnade", "great-hall",
        ),
        "width": 14,
        "height": 10,
        "stamps": b10_stamps,
        "doorEvents": [
            {
                "x": 6, "y": 8, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    return buildings


def main() -> None:
    new_parts = author_c36_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_wizard_arcane_buildings()
    pack_doc = emit_pack_outputs(
        "cat36_wizard_arcane_sanctums",
        "마도 성소·천문 혼천의·골렘 공방·비전 서고 10종",
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=0,
    )
    tiers = [
        f"{b['id']}={b['tier']}({b['width']}x{b['height']}, dual={b['dualCells']}, diff={b['pixelDiff']})"
        for b in pack_doc["buildings"]
    ]
    print(
        f"[cat36_wizard_arcane_sanctums] OK: new_parts={len(new_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}\n  "
        + "\n  ".join(tiers)
    )


if __name__ == "__main__":
    main()
