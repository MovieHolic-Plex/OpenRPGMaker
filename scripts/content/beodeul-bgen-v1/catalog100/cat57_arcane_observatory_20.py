#!/usr/bin/env python3
"""Category 57 (`cat57_arcane_observatory_20` — 마법사 탑·천문대·연금 연구원·비전 온실 20종) Builder.

Built strictly to the `building-gen-v2` spatial-depth & modular architecture laws (SD1–SD5)
and Mandatory Anti-Prosecutor Zero-Defect Rules:
1. NO flush cardboard towers: every wizard spire, observatory dome wing, entrance portico,
   cloister wing, conservatory vestibule, and mountain terrace has a genuine ±1~2 tile
   baseline offset (`y`) paired with crisp vertical AO shadow seams (`rs_shadow_spire_seam_5h`,
   `ao_seam_right_1x6`, `c12_ao_seam_left_1x3`, `rd_ao_seam_right_1x2`).
2. NO portico entablatures clipping 2F windows: circular rose oculi (`rm_win_rose_oculus_2w`)
   or clockfaces sit cleanly above projecting 1F porticos with zero sill/balcony clipping.
3. NO foreign un-outlined gradient towers: 100% crisp outlined Beodeul hand-pixel architecture.
4. Every flat roof uses `_flat_parapet_deck` showing >=18–34px of 3/4 roof deck.
5. Every conservatory uses true 3/4 beveled glasshouse roof (`c05_greenhouse_roof_*`).
6. `pv=0, av=0, #000000=0px, overlap=0, pixelDiff=0` across 6 brand-new `c57_*` parts
   and 20 genuinely distinct arcane & scholarly silhouettes!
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

from building_gen.assemble import _expand_macro  # noqa: E402
from building_gen.catalog100_lib import (  # noqa: E402
    UnifiedPartLibrary,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)

PACK_SLUG = "cat57_arcane_observatory_20"
PACK_TITLE = "마법사 탑·천문대·연금 연구원·비전 온실 20종"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# LOCKED 91-COLOR BEODEUL-CITY PALETTE TOKENS (`pv=0`, `av=0`, `#000000=0px`)
# =============================================================================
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

# Copper Verdigris & Botanical Greens
T_DK = pal_color("#374243")
T_PAT = pal_color("#5b6667")
T_CERULEAN = pal_color("#3fa2ae")
GR_DK = pal_color("#3f723e")
GR_MD = pal_color("#618c3b")
GR_LT = pal_color("#7aa34b")
GR_HI = pal_color("#8bb14e")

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
# PART A — AUTHOR 6 SIGNATURE ARCANE & OBSERVATORY PARTS (`c57_*`)
# =============================================================================


def _build_dome_brass_astrolabe_4x3() -> Image.Image:
    """`4x3` (`64x48`) Rotating Brass Astrolabe & Verdigris-Copper Observatory Dome (`role=crown`, SD3!)."""
    cv = GridCanvas(4, 3)

    # 1. Curved 3/4 Ashlar & Brass Gear-Track Drum (`x=7..56, y=35..47`) matching 50px cylinder & flat roofs!
    for x in range(7, 57):
        dx_norm = (x - 31.5) / 25.0
        drop = int(round(3.0 * (1.0 - dx_norm * dx_norm)))
        y_top = 35 + drop // 2
        y_bot = min(47, 44 + drop)
        for y in range(y_top, y_bot + 1):
            if x in (7, 56) or y == y_bot:
                col = I0
            elif y == y_top:
                col = G_PALE if x < 27 else (G_GOLD if x < 44 else BRZ_DK)
            elif y == y_top + 1:
                col = BRZ_HI if x < 31 else (COP_LT if x < 46 else W1)
            elif y == y_top + 3 and x % 3 == 1:
                # Brass rotation cog teeth along drum track
                col = G_GOLD if x < 34 else BRZ_MD
            elif y == y_bot - 1:
                col = I2 if x > 36 else S_SHD
            else:
                if x < 21:
                    col = S_WHT if (x + y) % 5 == 0 else S_CRM
                elif x < 39:
                    col = S_CRM if (x + y) % 4 != 0 else S_ASH_A
                elif x < 49:
                    col = S_ASH_B if y % 2 == 0 else S_MD
                else:
                    col = S_SHD if y % 2 == 0 else I4
            cv.px(x, y, col)

    # 2. True 3/4 Hemispherical Verdigris-Copper & Gilded-Brass Dome (`cx=31.5, cy=36.0, rx=24.8, ry=24.5`)
    cx, cy = 31.5, 36.0
    rx, ry = 24.8, 24.5
    for y in range(11, 37):
        dy = (cy - y) / ry
        if dy < 0.0 or dy > 1.0:
            continue
        half_w = rx * math.sqrt(max(0.0, 1.0 - dy * dy))
        x0, x1 = int(round(cx - half_w)), int(round(cx + half_w))
        for x in range(x0, x1 + 1):
            ux = (x - cx) / max(1.0, half_w)
            in_slit_frame = (-0.34 <= ux <= 0.22) and (13 <= y <= 34)
            in_slit_void = (-0.25 <= ux <= 0.13) and (15 <= y <= 33)

            if x in (x0, x1) or (y == 11 and abs(x - cx) <= 6):
                col = I0
            elif in_slit_void:
                # Open observatory shutter revealing rotating brass astrolabe rings + glowing cerulean lens!
                d_ring = math.hypot(x - 29.8, y - 24.0)
                if d_ring <= 2.4:
                    col = S_WHT if (x <= 29 and y <= 23) else T_CERULEAN
                elif 4.0 <= d_ring <= 5.2 or abs((x - 29.8) + (y - 24.0) * 0.6) < 0.85:
                    col = G_PALE if x < 30 else G_GOLD
                elif (x * 3 + y) % 11 == 0:
                    col = B_LAV_A
                else:
                    col = B_ABYSS if y > 21 else B_NAVY
            elif in_slit_frame:
                col = G_PALE if ux < -0.06 else (G_GOLD if y < 27 else BRZ_MD)
            else:
                # Gilded brass meridian ribs + horizontal latitude band at y=23
                rib_dist = min(abs(ux + 0.66), abs(ux - 0.56))
                if rib_dist < 0.08 or y == 23:
                    col = G_PALE if ux < -0.15 else (G_GOLD if ux < 0.38 else BRZ_DK)
                else:
                    # Patinated verdigris-copper & deep teal-slate panels with sunlit upper-left sheen
                    light = -ux * 0.66 + dy * 0.50
                    if light > 0.52:
                        col = S_WHT if (x + y) % 7 == 0 else T_CERULEAN
                    elif light > 0.18:
                        col = T_CERULEAN if (x + y) % 2 == 0 else T_PAT
                    elif light > -0.16:
                        col = T_PAT if (x + y) % 3 != 0 else T_DK
                    elif light > -0.44:
                        col = T_DK if (x + y) % 2 == 0 else B_SLATE
                    else:
                        col = B_SLATE if (x + y) % 3 != 0 else I1
            cv.px(x, y, col)

    # 3. Rotating Brass Astrolabe Ring-Dial Vane at Apex (`y=1..11`)
    cv.rect(28, 10, 35, 11, BRZ_MD)
    cv.hline(28, 34, 10, G_PALE)
    cv.vline(31, 1, 10, G_GOLD)
    cv.vline(32, 2, 10, BRZ_DK)
    for deg in range(0, 360, 9):
        rad = math.radians(deg)
        ox = int(round(31.5 + 5.8 * math.cos(rad)))
        oy = int(round(5.8 + 4.0 * math.sin(rad)))
        cv.px(ox, oy, G_PALE if math.cos(rad) < 0 else G_GOLD)
    # Crosshair alidade pointer + glowing star-white finial tip
    for d in range(-5, 6):
        cv.px(31 + d, 6 + d // 2, S_WHT if d == 0 else (G_PALE if d < 0 else COP_LT))
    cv.hline(30, 32, 1, S_WHT)

    return cv.to_image()


def _build_addon_leyline_obelisk_2x2() -> Image.Image:
    """`2x2` (`32x32`) Glowing Violet-Lavender Ley-Line Resonance Obelisk Plinth (`role=prop_addon`)."""
    cv = GridCanvas(2, 2)

    # 1. Stepped Basalt & Ashlar Octagonal Plinth with Brass Clamps (`x=4..27, y=23..30`)
    cv.hline(5, 28, 30, I0)
    cv.rect(5, 26, 26, 29, I1)
    cv.hline(5, 25, 26, S_ASH_A)
    cv.rect(7, 23, 24, 26, I2)
    cv.hline(7, 23, 23, S_WHT)
    # Brass corner clamps on plinth
    for bx in (6, 24):
        cv.rect(bx, 25, bx + 1, 28, G_GOLD if bx < 16 else BRZ_MD)
    # Glowing ley-line rune dots along plinth base
    for rx in (10, 14, 17, 21):
        cv.px(rx, 28, B_LAV_A if rx in (14, 17) else B_ROYAL)

    # 2. Tapered Dark-Violet & Indigo Monolith Obelisk (`x=9..22, y=2..23`)
    for y in range(2, 24):
        if y <= 6:
            half = max(1, y - 1)  # pyramidion apex y=2..6 (half 1..5)
        elif y <= 14:
            half = 5
        else:
            half = 6
        xl, xr = int(round(15.5 - half)), int(round(15.5 + half))
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 2:
                col = I0 if x == xr else B_VIOLET_DK
            elif abs(x - 15.5) <= 1.1 and 5 <= y <= 21:
                # Glowing Violet-Lavender & Star-White Ley-Line Resonance Fissure!
                if y % 4 == 1:
                    col = S_WHT
                elif x == 15:
                    col = B_LAV_A
                else:
                    col = T_CERULEAN if y % 3 == 0 else B_ROYAL
            elif y in (9, 14, 19) and abs(x - 15.5) <= 3.2:
                # Carved horizontal elder-rune crossbars branching off the fissure
                col = B_LAV_B if x < 16 else B_COBALT
            elif x <= 14:
                # Sunlit left violet-slate facet
                col = B_COBALT if (x == xl + 1 and y <= 12) else B_INDIGO
            else:
                # Shaded right deep-violet facet
                col = B_VIOLET_DK if x < xr - 1 else B_ABYSS
            cv.px(x, y, col)

    # 3. Floating Violet & Cerulean Ley-Line Energy Motes around Obelisk
    for mx, my, mcol in (
        (6, 8, B_LAV_A), (7, 8, B_ROYAL),
        (25, 7, S_WHT), (24, 8, B_LAV_B),
        (5, 16, T_CERULEAN), (6, 17, B_LAV_A),
        (25, 15, B_LAV_A), (26, 16, B_COBALT),
    ):
        cv.px(mx, my, mcol)

    return cv.to_overlay_image("c57_addon_leyline_obelisk_2x2")


def _build_sign_floating_grimoire_1x2() -> Image.Image:
    """`1x2` (`16x32`) Enchanted Floating-Book & Starlight Shop Sign (`role=prop_addon`)."""
    cv = GridCanvas(1, 2)

    # 1. Wrought-Iron & Gilded-Brass Scroll Bracket (`x=1..14, y=2..9`)
    cv.vline(1, 2, 11, I0)
    cv.vline(2, 3, 9, I2)
    cv.hline(1, 13, 4, I0)
    cv.hline(2, 12, 5, G_GOLD)
    cv.px(14, 4, G_PALE)
    cv.px(14, 5, BRZ_MD)
    # Iron curl & hanging gold chain (`x=8, y=6..10`)
    cv.px(4, 6, I1)
    cv.px(5, 7, I1)
    cv.vline(8, 6, 9, G_PALE)
    cv.px(9, 7, BRZ_DK)

    # 2. Enchanted Levitating Open Grimoire (`x=2..14, y=11..22`)
    for y in range(11, 23):
        # Slight 3/4 perspective tilt
        for x in range(2, 15):
            if y in (11, 22) and x in (2, 14):
                continue
            if x in (2, 14) or y == 22:
                # Burgundy-plum leather cover & gilded brass corners
                col = G_GOLD if (x in (2, 14) and y in (12, 21)) else R_DEEP
            elif y == 21:
                col = R_BURG if x != 8 else G_GOLD
            elif y == 11:
                col = I0 if x == 8 else P_WHT if False else S_WHT
            elif x == 8:
                # Central book spine & crimson silk bookmark
                col = R_RUBY if y >= 18 else P_DK
            elif x < 8:
                # Left illuminated parchment page (`x=3..7`)
                if (x, y) in ((4, 14), (5, 15), (6, 14), (5, 18)):
                    col = T_CERULEAN if y == 14 else B_ROYAL
                else:
                    col = P_PCH if (x + y) % 3 != 0 else P_LT1
            else:
                # Right shaded parchment page (`x=9..13`)
                if (x, y) in ((10, 14), (11, 15), (12, 17), (10, 18)):
                    col = G_GOLD if y == 14 else R_CRIM
                else:
                    col = P_IVR if (x + y) % 2 == 0 else P_LT0
            cv.px(x, y, col)

    # Crimson bookmark tail + shimmering levitation starlight motes (`y=23..28`)
    cv.px(8, 23, R_RUBY)
    cv.px(8, 24, G_GOLD)
    for sx, sy, scol in (
        (4, 10, S_WHT), (12, 9, B_LAV_A),
        (5, 25, T_CERULEAN), (11, 25, B_LAV_A),
        (7, 27, S_WHT), (9, 28, B_ROYAL),
    ):
        cv.px(sx, sy, scol)

    return cv.to_overlay_image("c57_sign_floating_grimoire_1x2")


def _build_finial_lightning_coil_2x2() -> Image.Image:
    """`2x2` (`32x32`) Copper Lightning-Rod & Arcane Tesla Spire Cap (`role=crown`)."""
    cv = GridCanvas(2, 2)

    # 1. Riveted Dark-Iron & Copper Insulator Base Collar (`x=8..23, y=23..30`)
    cv.hline(9, 23, 30, I0)
    cv.rect(8, 26, 23, 29, I1)
    cv.hline(8, 22, 26, COP_LT)
    cv.rect(10, 23, 21, 25, BRZ_MD)
    cv.hline(10, 20, 23, G_PALE)
    cv.vline(10, 23, 29, G_GOLD)
    cv.vline(21, 23, 29, W1)

    # 2. Central Dielectric Glass & Cerulean Core Shaft (`x=14..17, y=9..23`)
    for y in range(9, 23):
        cv.px(14, y, S_WHT if y % 2 == 0 else T_CERULEAN)
        cv.px(15, y, T_CERULEAN)
        cv.px(16, y, B_ROYAL)
        cv.px(17, y, I0)

    # 3. Triple Stacked Copper Toroidal Induction Coils (`y=11..12`, `y=15..16`, `y=19..20`)
    for cy_ring, half_r in ((11, 5), (15, 6), (19, 7)):
        xl, xr = 15 - half_r, 16 + half_r
        cv.hline(xl, xr, cy_ring, G_PALE)
        cv.hline(xl, xr, cy_ring + 1, COP_LT)
        cv.px(xl, cy_ring, I0)
        cv.px(xr, cy_ring, I0)
        cv.px(xl, cy_ring + 1, BRZ_DK)
        cv.px(xr, cy_ring + 1, W0)
        # Side brass discharge spheres
        cv.px(xl - 1, cy_ring, G_GOLD)
        cv.px(xr + 1, cy_ring, BRZ_LT)

    # 4. Needle-Sharp Gilded Copper Lightning Rod (`x=15..16, y=1..9`) + Crackling Plasma Arcs!
    cv.vline(15, 1, 9, G_PALE)
    cv.vline(16, 2, 9, BRZ_MD)
    cv.rect(14, 6, 17, 7, G_GOLD)
    cv.px(15, 1, S_WHT)

    # Crisp electric cerulean & star-white spark arcs jumping off coils
    sparks = [
        (6, 14, S_WHT), (7, 15, T_CERULEAN), (6, 16, B_LAV_A), (5, 17, T_CERULEAN),
        (25, 13, S_WHT), (24, 14, T_CERULEAN), (25, 15, B_LAV_A), (26, 16, B_ROYAL),
        (11, 4, B_LAV_A), (12, 5, T_CERULEAN), (13, 5, S_WHT),
        (20, 3, S_WHT), (19, 4, T_CERULEAN), (18, 5, B_LAV_B),
    ]
    for sx, sy, scol in sparks:
        cv.px(sx, sy, scol)

    return cv.to_overlay_image("c57_finial_lightning_coil_2x2")


def _build_cavity_rune_arch_2x2() -> Image.Image:
    """`2x2` (`32x32`) Rune-Carved Basalt & Ashlar Doorway Arch (`role=door_cavity`), exact fit for `door_arch_iron`."""
    cv = GridCanvas(2, 2)

    # Calibrated around `door_arch_iron_f0` (`y=4: x=10..21`, `y=5: x=8..23`, `y=6..28: x=7..24`)
    for y in range(1, 32):
        # Outer stone architrave width
        if y == 1:
            ox0, ox1 = 9, 22
        elif y == 2:
            ox0, ox1 = 6, 25
        elif y == 3:
            ox0, ox1 = 4, 27
        elif y == 4:
            ox0, ox1 = 3, 28
        else:
            ox0, ox1 = 2, 29

        # Inner doorway void width (exact match + 0px gap for `door_arch_iron_f0`)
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
                # Deep arcane threshold interior (visible when 4-frame door swings open!)
                if y <= 6:
                    col = B_NAVY if (x + y) % 3 == 0 else B_ABYSS
                else:
                    col = B_ABYSS
            elif y >= 29:
                # Carved stone threshold step (`y=29..31`) with subtle rune inlay
                if y == 29:
                    col = S_WHT if 8 <= x <= 23 else S_CRM
                elif y == 30:
                    col = T_CERULEAN if x in (11, 15, 16, 20) else S_ASH_A
                else:
                    col = I0
            elif x in (ox0, ox1) or y == 1:
                col = I0 if x == ox1 else I1
            elif 14 <= x <= 17 and 1 <= y <= 4:
                # Gilded brass & cerulean mana-crystal keystone at arch crown!
                if x in (15, 16) and y in (2, 3):
                    col = S_WHT if (x == 15 and y == 2) else T_CERULEAN
                else:
                    col = G_PALE if x <= 15 else G_GOLD
            else:
                # Sculpted basalt/ashlar voussoirs with recessed dark-indigo rune channel
                in_left_channel = (4 <= x <= 5) and (7 <= y <= 26)
                in_right_channel = (26 <= x <= 27) and (7 <= y <= 26)
                if in_left_channel or in_right_channel:
                    if y in (9, 13, 17, 21, 25):
                        col = S_WHT if (y == 17 and x in (4, 26)) else (T_CERULEAN if y % 8 == 1 else B_LAV_A)
                    elif y in (10, 18) and x in (5, 26):
                        col = G_GOLD
                    else:
                        col = B_INDIGO if (x + y) % 2 == 0 else B_ABYSS
                elif x < 16:
                    col = S_CRM if (x == ox0 + 1 or y <= 4) else S_ASH_A
                else:
                    col = I2 if x == ox1 - 1 else S_MD
            cv.px(x, y, col)

    return cv.to_overlay_image("c57_cavity_rune_arch_2x2")


def _build_win_alchemical_retort_2w() -> Image.Image:
    """`2x2` (`32x32`) Alchemical Glass-Retort & Botanical Greenhouse Window (`role=window`)."""
    cv = GridCanvas(2, 2)

    # 1. Wrought-Iron & Riveted-Copper Laboratory Window Frame (`x=2..29, y=2..26`)
    for y in range(2, 27):
        x0 = 4 if y == 2 else (3 if y == 3 else 2)
        x1 = 27 if y == 2 else (28 if y == 3 else 29)
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 2:
                col = I0
            elif x in (x0 + 1, x1 - 1) or y == 3:
                col = COP_LT if (x < 18 and y < 18) else BRZ_DK
            elif x in (15, 16) or y == 11:
                # Central copper mullion & upper transom bar
                col = G_GOLD if (x == 15 and y == 11) else (BRZ_HI if x == 15 else I1)
            elif y < 11:
                # Upper fanlight/transom panes with emerald & cerulean bottle glints
                if (x, y) in ((7, 7), (8, 7), (22, 7), (23, 7)):
                    col = S_WHT if x in (7, 22) else T_CERULEAN
                elif x < 15:
                    col = T_DK if (x + y) % 3 != 0 else T_CERULEAN
                else:
                    col = B_SLATE if (x + y) % 3 != 0 else GR_MD
            elif x < 15:
                # Left Pane (`x=4..14, y=12..25`): Glowing Alchemical Retort & Amber Burner!
                dist_bulb = math.hypot(x - 8.5, y - 19.5)
                if dist_bulb <= 3.2:
                    if x <= 8 and y <= 19:
                        col = S_WHT if dist_bulb <= 1.5 else T_CERULEAN
                    else:
                        col = T_CERULEAN if y <= 20 else GR_HI
                elif (x, y) in ((10, 16), (11, 15), (12, 15), (13, 16), (13, 17)):
                    # Swan-neck glass retort tube
                    col = S_WHT if y == 15 else B_LAV_A
                elif y in (23, 24) and 7 <= x <= 10:
                    # Warm amber spirit-burner flame under retort
                    col = G_PALE if y == 23 else G_GOLD
                else:
                    col = B_ABYSS if y > 18 else B_NAVY
            else:
                # Right Pane (`x=17..27, y=12..25`): Rare Arcane Botanical Moon-Herbs in Terracotta Pot!
                if 20 <= x <= 24 and 22 <= y <= 25:
                    col = COP_LT if x <= 22 else BRZ_DK
                elif 19 <= x <= 25 and 15 <= y <= 21:
                    if (x, y) in ((20, 16), (23, 15), (22, 18)):
                        # Luminous lavender/gold arcane blossoms
                        col = G_PALE if y == 15 else B_LAV_A
                    elif (x + y) % 2 == 0:
                        col = GR_HI if x <= 22 else GR_LT
                    else:
                        col = GR_MD if y <= 19 else GR_DK
                else:
                    col = T_DK if (x + y) % 4 == 0 else B_ABYSS
            cv.px(x, y, col)

    # 2. Molded Limestone Sill with Copper Fume-Vent Grate (`x=1..30, y=26..29`)
    cv.hline(1, 29, 26, S_WHT)
    cv.hline(1, 30, 27, S_CRM)
    cv.hline(2, 30, 28, I2)
    cv.hline(3, 30, 29, I0)
    cv.rect(12, 27, 19, 28, BRZ_MD)
    for vx in (13, 15, 17):
        cv.px(vx, 27, G_PALE)

    return cv.to_overlay_image("c57_win_alchemical_retort_2w")


def author_c57_parts() -> list[Path]:
    """Author and verify all 6 signature `c57_*` parts (`pv=0, av=0, #000000=0px`)."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    return [
        save_verified_part(_build_dome_brass_astrolabe_4x3(), PARTS_DIR / "c57_dome_brass_astrolabe_4x3.png"),
        save_verified_part(_build_addon_leyline_obelisk_2x2(), PARTS_DIR / "c57_addon_leyline_obelisk_2x2.png"),
        save_verified_part(_build_sign_floating_grimoire_1x2(), PARTS_DIR / "c57_sign_floating_grimoire_1x2.png"),
        save_verified_part(_build_finial_lightning_coil_2x2(), PARTS_DIR / "c57_finial_lightning_coil_2x2.png"),
        save_verified_part(_build_cavity_rune_arch_2x2(), PARTS_DIR / "c57_cavity_rune_arch_2x2.png"),
        save_verified_part(_build_win_alchemical_retort_2w(), PARTS_DIR / "c57_win_alchemical_retort_2w.png"),
    ]


# =============================================================================
# PART B — HELPERS & 20 ARCANE / OBSERVATORY / CONSERVATORY BUILDINGS
# =============================================================================

MANDATORY_TAGS = [
    "버들항",
    "마법",
    "마도",
    "천문대",
    "비전",
    "학술",
    "연금술",
    "마탑",
    "beodeul",
    "wizard",
    "arcane",
    "observatory",
    "alchemy",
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
    """Stamp a stone-parapet 3/4 flat-roof deck (`deck_rows >= 1` guarantees >=18..34px visible roof deck!)."""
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


def _courtyard_rect(x0: int, y0: int, w: int, h: int) -> list[dict[str, Any]]:
    return [
        {"part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": cy}
        for cy in range(y0, y0 + h)
        for cx in range(x0, x0 + w)
    ]


def build_20_arcane_observatory_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    stone_tiles = ["c11_slab_stone_a", "c11_slab_stone_b"]
    slate_tiles = ["c11_slab_slate_a", "c11_slab_slate_b"]
    copper_tiles = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    marble_tiles = ["c17_slab_marble_a", "c17_slab_marble_b"]
    basalt_tiles = ["c21_slab_basalt_flat_a", "c21_slab_basalt_flat_b"]
    alpine_tiles = ["c31_roof_stone_shingle_a", "c31_roof_stone_shingle_b"]

    # =========================================================================
    # 1. `c57_apprentice_mage_tower` — 견습 마법사의 룬 소탑 (6x10, medium)
    #    Compact 6x10 violet-slate & ashlar apprentice mage tower (`x=0..5`,
    #    recessed shaft baseline `y=8`) crowned with royal-slate parapet deck +
    #    lightning-coil finial, and +1 tile forward stepped rune doorway (`y=9`)!
    # =========================================================================
    b1_stamps: list[dict[str, Any]] = [
        # Royal-slate parapet deck (`x=0..5, y=1..3`, deck_rows=2 -> 34px 3/4 deck!)
        *_flat_parapet_deck(0, 1, 6, 2, slate_tiles),
        {"part": "c57_finial_lightning_coil_2x2", "x": 2, "y": 0},
        {"part": "c19_roof_temple_brazier_1x2", "x": 0, "y": 1},
        {"part": "c19_roof_temple_brazier_1x2", "x": 5, "y": 1},

        # 2F Study Chamber (`x=0..5, y=4..5`) with circular rose oculus above projecting porch!
        *_wall_span(0, 4, 6, "ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_r"),
        *_wall_span(0, 4, 6, "bg_wall_slate1f_l", ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"], "bg_wall_slate1f_r"),
        {"part": "tw_win_arrow_slit_1w", "x": 0, "y": 4},
        {"part": "rm_win_rose_oculus_2w", "x": 2, "y": 4},
        {"part": "tw_win_arrow_slit_1w", "x": 5, "y": 4},

        # 1F Recessed Flanking Shaft (`x=0..5, y=6..8`, baseline `y=8`)
        *_band_span(0, 6, 6, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_wall_span(0, 7, 6, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "c12_ao_seam_left_1x3", "x": 0, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 7},

        # Forward +1 Tile Stepped Apprentice Rune Entry (`x=1..4, y=7..9`, baseline `y=9`!)
        *_slate_eave_span(1, 7, 4, right_cap=True),
        *_wall_span(1, 8, 4, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "c36_addon_rune_lintel_2x1", "x": 2, "y": 7},
        {"part": "addon_lantern_lit", "x": 1, "y": 8},
        {"part": "c57_cavity_rune_arch_2x2", "x": 2, "y": 8},
        {"part": "c57_sign_floating_grimoire_1x2", "x": 4, "y": 8},
    ]
    buildings.append({
        "id": "c57_apprentice_mage_tower",
        "name": "견습 마법사의 룬 소탑",
        "enName": "Compact Apprentice Mage Tower",
        "description": "구리 피뢰침 코일과 성화 화로가 솟은 청점판암 평지붕 아래 장미 원형창과 1칸 전방 돌출 룬 아치 현관이 자리한 6x10 견습 마법사의 연구 소탑.",
        "cat": "town",
        "interior": ["study", "house"],
        "tags": _tags("견습마법사", "소탑", "마법사탑", "룬소탑", "apprentice-tower", "mage-tower", "wizard-spire"),
        "width": 6,
        "height": 10,
        "stamps": b1_stamps,
        "doorEvents": [
            {
                "x": 2, "y": 8, "w": 2, "h": 2,
                "cavity": "c57_cavity_rune_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 2. `c57_offset_spire_archmage_sanctum` — 대마도사의 좌측 편심 첨탑 성소 (12x11, large)
    #    Left 4w cylindrical wizard spire (`x=0..3`, forward baseline `y=10`)
    #    projecting +1 tile ahead of the right 9w royal-slate sanctum hall
    #    (`x=3..11`, recessed baseline `y=9`) with `ao_seam_right_1x6` & ley-line obelisk!
    # =========================================================================
    b2_stamps: list[dict[str, Any]] = [
        # Recessed Right 9w 2-Story Royal-Slate Sanctum Hall (`x=3..11` tucked under `x=3`, baseline `y=9`)
        *_flat_parapet_deck(3, 2, 9, 2, slate_tiles, west_parapet=False, east_parapet=True),
        {"part": "c57_addon_leyline_obelisk_2x2", "x": 5, "y": 1},
        {"part": "c11_roof_skylight_2x1", "x": 8, "y": 3},

        # 2F Ashlar Wall (`x=3..11, y=5..6`)
        *_wall_span(3, 5, 9, "ge_wall_stone_mA", ["ge_wall_stone_mB", "ge_wall_stone_mA"], "ge_wall_stone_r"),
        {"part": "c36_win_starchart_stained_2w", "x": 5, "y": 5},
        {"part": "c36_win_starchart_stained_2w", "x": 9, "y": 5},

        # Cornice (`y=7`) + 1F Ground Wall (`x=3..11, y=8..9`, baseline `y=9`)
        *_band_span(3, 7, 9, "ge_band_stone_m", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_wall_span(3, 8, 9, "ge_wall_plinth_m", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "addon_lantern_lit", "x": 5, "y": 8},
        {"part": "c36_addon_rune_lintel_2x1", "x": 6, "y": 7},
        {"part": "c57_cavity_rune_arch_2x2", "x": 6, "y": 8},
        {"part": "c57_sign_floating_grimoire_1x2", "x": 8, "y": 8},
        {"part": "rs_win_stained_lancet", "x": 9, "y": 8},

        # Forward +1 Tile Projecting Left Cylinder Spire (`x=0..3, y=0..10`, baseline `y=10`!)
        {"part": "sl_tower_base_cylinder_slit_4x3", "x": 0, "y": 8},
        {"part": "rs_tower_arcane_shaft_4w", "x": 0, "y": 6},
        {"part": "rs_tower_arcane_gallery_4w", "x": 0, "y": 5},
        {"part": "sl_tower_conical_spire", "x": 0, "y": 1},
        {"part": "c36_finial_cerulean_crystal_2x2", "x": 1, "y": 0},

        # Crisp right-edge cylinder AO seam along `x=3, y=6..9` (`x_local=9..10`)!
        {"part": "ao_seam_right_1x6", "x": 3, "y": 4},
    ]
    buildings.append({
        "id": "c57_offset_spire_archmage_sanctum",
        "name": "대마도사의 좌측 편심 첨탑 성소",
        "enName": "Offset-Spire Archmage Sanctum",
        "description": "세룰리안 마력 수정이 빛나는 원통 고깔 첨탑이 본관보다 1칸 앞으로 돌출되고, 우측 슬레이트 평지붕 위에 지맥 오벨리스크가 선 대마도사의 비전 성소.",
        "cat": "town",
        "interior": ["study", "library"],
        "tags": _tags("대마도사", "편심첨탑", "마도성소", "아크메이지", "archmage-sanctum", "offset-spire", "wizard-tower"),
        "width": 12,
        "height": 11,
        "stamps": b2_stamps,
        "doorEvents": [
            {
                "x": 6, "y": 8, "w": 2, "h": 2,
                "cavity": "c57_cavity_rune_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 3. `c57_brass_astrolabe_terrace_observatory` — 황동 아스트롤라베 테라스 천문대 (13x10, large)
    #    Left 8w dome hall (`x=0..7`, baseline `y=8`) crowned with `c57_dome_brass_astrolabe_4x3` +
    #    +1 tile forward portico (`x=2..5`, baseline `y=9` with rose oculus above!) +
    #    -1 tile recessed right stargazing terrace (`x=7..12`, baseline `y=7`)!
    # =========================================================================
    b3_stamps: list[dict[str, Any]] = [
        # Recessed -1 Tile Right Stargazing Telescope & Sundial Terrace (`x=7..12` tucked under `x=7`, baseline `y=7`)
        *_flat_parapet_deck(7, 3, 6, 1, stone_tiles, west_parapet=False, east_parapet=True),
        {"part": "c17_roof_brass_telescope_2x2", "x": 8, "y": 2},
        {"part": "c50_addon_brass_sundial_vane_2x2", "x": 10, "y": 2},
        *_slate_eave_span(7, 5, 6, right_cap=True),
        *_wall_span(7, 6, 6, "ge_wall_plinth_m", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
        {"part": "c36_win_starchart_stained_2w", "x": 9, "y": 6},
        {"part": "addon_lantern_lit", "x": 11, "y": 6},

        # Main Left 8w Astrolabe Observatory Hall (`x=0..7, y=0..8`, baseline `y=8`)
        *_flat_parapet_deck(0, 1, 8, 2, slate_tiles),
        {"part": "c57_dome_brass_astrolabe_4x3", "x": 2, "y": 0},
        *_wall_span(0, 4, 8, "ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_r"),
        # Circular rose oculus centered at `x=3, y=4` cleanly above the `x=2..5` portico!
        {"part": "tw_win_arrow_slit_1w", "x": 0, "y": 4},
        {"part": "rm_win_rose_oculus_2w", "x": 3, "y": 4},
        {"part": "c05_win_arcane_stained_2w", "x": 6, "y": 4},
        *_band_span(0, 6, 8, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_wall_span(0, 7, 8, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "rs_win_stained_lancet", "x": 0, "y": 7},
        {"part": "c17_sign_compass_map_1x1", "x": 6, "y": 7},

        # AO seams framing +1 tile forward portico (`x=2..5`)
        {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 7},

        # Forward +1 Tile Projecting Observatory Portico (`x=2..5, y=6..9`, baseline `y=9`!)
        {"part": "ge_portico_canopy_l", "x": 2, "y": 6},
        {"part": "ge_portico_canopy_m", "x": 3, "y": 6},
        {"part": "ge_portico_canopy_m", "x": 4, "y": 6},
        {"part": "ge_portico_canopy_r", "x": 5, "y": 6},
        *_wall_span(2, 8, 4, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "rs_col_paladin_pier", "x": 2, "y": 7},
        {"part": "c57_cavity_rune_arch_2x2", "x": 3, "y": 8},
        {"part": "rs_col_paladin_pier", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c57_brass_astrolabe_terrace_observatory",
        "name": "황동 아스트롤라베 테라스 천문대",
        "enName": "Brass Astrolabe Terrace Observatory",
        "description": "청록 동판과 황동 아스트롤라베 회전 돔 본관 앞으로 고전 포티코가 돌출되고, 우측 단차 테라스에 굴절 망원경과 해시계가 배치된 천문 관측소.",
        "cat": "town",
        "interior": ["study", "classroom"],
        "tags": _tags("아스트롤라베", "테라스천문대", "별관측소", "망원경", "해시계", "astrolabe-observatory", "terrace-observatory", "astronomy"),
        "width": 13,
        "height": 10,
        "stamps": b3_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 8, "w": 2, "h": 2,
                "cavity": "c57_cavity_rune_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 4. `c57_botanical_alchemy_conservatory` — 마법 식물·연금 유리온실 (12x9, large)
    #    True 3/4 beveled glasshouse conservatory (`x=0..8`, baseline `y=7`, SD3!) +
    #    +1 tile forward glazed botanical pediment vestibule (`x=2..5`, baseline `y=8`) +
    #    -1 tile recessed right copper-roofed herb-drying & potting annex (`x=8..11`, baseline `y=6`)!
    # =========================================================================
    b4_stamps: list[dict[str, Any]] = [
        # Recessed -1 Tile Right Stone & Copper Herb-Drying Potting Annex (`x=8..11`, baseline `y=6`)
        *_flat_parapet_deck(8, 2, 4, 1, copper_tiles, west_parapet=False, east_parapet=True),
        {"part": "c17_roof_herb_drying_2x1", "x": 9, "y": 2},
        *_slate_eave_span(8, 4, 4, right_cap=True),
        *_wall_span(8, 5, 4, "ge_wall_plinth_m", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 5},
        {"part": "c57_win_alchemical_retort_2w", "x": 10, "y": 5},

        # Main 9w True 3/4 Beveled Glass Conservatory (`x=0..8, y=1..7`, baseline `y=7`, SD3!)
        *_ridge_span(0, 1, 9, "c05_greenhouse_roof_l", ["c05_greenhouse_roof_m"], "c05_greenhouse_roof_r"),
        {"part": "rs_addon_arcane_spirelet", "x": 3, "y": 0},
        *_wall_span(0, 4, 9, "ge_wall_stone_l", ["ge_wall_stone_mA"], "ge_wall_stone_r"),
        *_wall_span(0, 6, 9, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "c05_greenhouse_wall_2w", "x": 0, "y": 4},
        {"part": "c05_greenhouse_wall_2w", "x": 2, "y": 4},
        {"part": "c05_greenhouse_wall_2w", "x": 4, "y": 4},
        {"part": "c57_win_alchemical_retort_2w", "x": 6, "y": 4},
        {"part": "c05_addon_herb_planters_2x1", "x": 0, "y": 7},
        {"part": "c05_addon_herb_planters_2x1", "x": 6, "y": 7},

        # AO seams framing +1 tile forward conservatory vestibule (`x=2..5`)
        {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},

        # Forward +1 Tile Projecting Botanical Glass Vestibule (`x=2..5, y=5..8`, baseline `y=8`!)
        {"part": "c05_greenhouse_gable_4x2", "x": 2, "y": 5},
        {"part": "c05_greenhouse_wall_2w", "x": 2, "y": 7},
        {"part": "c05_greenhouse_wall_2w", "x": 4, "y": 7},
        {"part": "c05_sign_potion_1x1", "x": 2, "y": 7},
        {"part": "cavity_double_2x2", "x": 3, "y": 7},
        {"part": "addon_lantern_lit", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c57_botanical_alchemy_conservatory",
        "name": "마법 식물·연금 유리온실",
        "enName": "Botanical Alchemy Conservatory",
        "description": "완만한 3/4 연철 모임지붕 유리온실과 돌출 유리 박공 현관, 레토르트 실험창, 우측 약초 건조 별채가 조화를 이룬 마법 식물·연금술 온실.",
        "cat": "town",
        "interior": ["apothecary", "study"],
        "tags": _tags("유리온실", "마법식물원", "약초온실", "보타니컬", "연금온실", "botanical-conservatory", "glasshouse", "herbarium"),
        "width": 12,
        "height": 9,
        "stamps": b4_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 5. `c57_copper_alembic_distillation_lab` — 구리 알렘빅 증류 연금 연구소 (10x9, large)
    #    Forward left 6w brick-and-slate distillation hall (`x=0..5`, baseline `y=8`)
    #    crowned with copper alembic hood & alchemist flue + `c57_win_alchemical_retort_2w` +
    #    -1 tile recessed right 4w condenser & reagent annex (`x=5..9`, baseline `y=7`)!
    # =========================================================================
    b5_stamps: list[dict[str, Any]] = [
        # Recessed Right 4w Condenser & Reagent Storage Annex (`x=5..9` tucked under `x=5`, baseline `y=7`)
        *_flat_parapet_deck(5, 3, 5, 1, stone_tiles, west_parapet=False, east_parapet=True),
        {"part": "c15_roof_steam_vent_1x2", "x": 8, "y": 2},
        *_slate_eave_span(5, 5, 5, right_cap=True),
        *_wall_span(5, 6, 5, "bg_wall_slate1f_mA", ["bg_wall_slate1f_mB"], "bg_wall_slate1f_r"),
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        {"part": "c57_win_alchemical_retort_2w", "x": 7, "y": 6},
        {"part": "c47_addon_dye_barrels_2x1", "x": 7, "y": 8},

        # Forward Left 6w Copper-Deck Distillation Laboratory (`x=0..5, y=0..8`, baseline `y=8`)
        *_flat_parapet_deck(0, 1, 6, 2, copper_tiles),
        {"part": "c36_chimney_alembic_hood_2x2", "x": 1, "y": 0},
        {"part": "cg_chimney_alchemist_flue", "x": 4, "y": 0},

        # 2F Warm Guild-Brick Lab Wall (`x=0..5, y=4..5`)
        *_wall_span(0, 4, 6, "bg_wall_brick2f_l", ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "bg_wall_brick2f_r"),
        {"part": "c57_win_alchemical_retort_2w", "x": 1, "y": 4},
        {"part": "bg_win_merchant_1w", "x": 4, "y": 4},

        # Cornice (`y=6`) + 1F Slate Plinth (`x=0..5, y=7..8`, baseline `y=8`)
        *_band_span(0, 6, 6, "bg_band_l", ["bg_band_m"], "bg_band_r"),
        *_wall_span(0, 7, 6, "bg_wall_slate1f_l", ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"], "bg_wall_slate1f_r"),
        {"part": "addon_lantern_lit", "x": 0, "y": 7},
        {"part": "c57_cavity_rune_arch_2x2", "x": 1, "y": 7},
        {"part": "c05_sign_potion_1x1", "x": 3, "y": 7},
        {"part": "c57_win_alchemical_retort_2w", "x": 4, "y": 7},
    ]
    buildings.append({
        "id": "c57_copper_alembic_distillation_lab",
        "name": "구리 알렘빅 증류 연금 연구소",
        "enName": "Copper Alembic Distillation Lab",
        "description": "구리 알렘빅 증류탑과 연금 배기통이 솟은 동판 평지붕 벽돌 연구동에 레토르트 실험창과 우측 시약 응축 별채가 맞물린 전문 증류 연구소.",
        "cat": "town",
        "interior": ["apothecary", "workshop"],
        "tags": _tags("알렘빅", "증류연구소", "연금술공방", "레토르트", "엘릭서", "distillation-lab", "alembic", "alchemy-lab"),
        "width": 10,
        "height": 9,
        "stamps": b5_stamps,
        "doorEvents": [
            {
                "x": 1, "y": 7, "w": 2, "h": 2,
                "cavity": "c57_cavity_rune_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 6. `c57_golem_sculpting_arcane_foundry` — 골렘 조각·마도 주조 공방 (12x10, large)
    #    Recessed left 4w stone sculpting annex (`x=0..4`, baseline `y=7`) +
    #    paved outdoor golem-sculpting yard (`x=0..3, y=8..9` with `c36_addon_golem_plinth_2x2`) +
    #    +2 tile forward right 8w fortified basalt foundry hall (`x=4..11`, baseline `y=9`)!
    # =========================================================================
    b6_stamps: list[dict[str, Any]] = [
        # Recessed Left 5w Stone Tool & Kiln Annex (`x=0..4` tucked under `x=4`, `y=3..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 3, 5, 1, basalt_tiles, west_parapet=True, east_parapet=False),
        {"part": "c04_chimney_smokestack_2x2", "x": 1, "y": 2},
        *_slate_eave_span(0, 5, 5, right_cap=False),
        *_wall_span(0, 6, 5, "cf_wall_granite_l", ["cf_wall_granite_mA"], "cf_wall_granite_mB"),
        {"part": "cf_win_granite_2w", "x": 1, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},

        # Paved Outdoor Golem-Sculpting Yard (`x=0..3, y=8..9`)
        *_courtyard_rect(0, 8, 4, 2),
        {"part": "c36_addon_golem_plinth_2x2", "x": 1, "y": 7},
        {"part": "c04_addon_stone_blocks_2x1", "x": 1, "y": 9},

        # Forward Right 8w High-Bay Basalt Arcane Foundry (`x=4..11, y=0..9`, baseline `y=9`!)
        *_flat_parapet_deck(4, 1, 8, 2, basalt_tiles),
        {"part": "cg_chimney_blast_furnace", "x": 5, "y": 0},
        {"part": "c57_finial_lightning_coil_2x2", "x": 7, "y": 0},
        {"part": "c12_roof_cargo_hoist_2x2", "x": 9, "y": 2},

        *_wall_span(4, 4, 8, "cf_wall_basalt_l", ["cf_wall_basalt_mA", "cf_wall_basalt_mB"], "cf_wall_basalt_r"),
        {"part": "c47_win_glass_furnace_2w", "x": 5, "y": 4},
        {"part": "c36_win_starchart_stained_2w", "x": 8, "y": 4},

        *_band_span(4, 6, 8, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_wall_span(4, 7, 8, "cf_wall_granite_l", ["cf_wall_granite_mA", "cf_wall_granite_mB"], "cf_wall_granite_r"),
        *_wall_span(4, 8, 8, "cf_wall_granite_pl", ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "cf_wall_granite_pr"),
        {"part": "addon_lantern_lit", "x": 5, "y": 8},
        {"part": "c57_cavity_rune_arch_2x2", "x": 6, "y": 8},
        {"part": "c16_sign_gear_1x1", "x": 8, "y": 8},
        {"part": "cf_win_granite_2w", "x": 9, "y": 8},
    ]
    buildings.append({
        "id": "c57_golem_sculpting_arcane_foundry",
        "name": "골렘 조각·마도 주조 공방",
        "enName": "Golem-Sculpting Arcane Foundry",
        "description": "피뢰침 방전 코일과 용광로·인양 크레인을 갖춘 현무암 마도 주조 본동 좌측으로 마력핵 골렘 조각틀 야외 작업장이 펼쳐진 아티피서 공방.",
        "cat": "town",
        "interior": ["workshop"],
        "tags": _tags("골렘조각", "마도주조", "오토마톤", "아티피서", "골렘공방", "golem-foundry", "arcane-foundry", "artificer"),
        "width": 12,
        "height": 10,
        "stamps": b6_stamps,
        "doorEvents": [
            {
                "x": 6, "y": 8, "w": 2, "h": 2,
                "cavity": "c57_cavity_rune_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 7. `c57_forbidden_grimoire_rune_vault` — 금서·고대 룬 봉인 서고 (10x10, large)
    #    Fortified basalt & violet-slate archive vault (`x=0..9`, recessed flanking
    #    baseline `y=8`) crowned by ley-line obelisk & twin braziers, rose oculus
    #    above +1 tile forward sealed rune-arch vault portal (`x=3..6`, baseline `y=9`)!
    # =========================================================================
    b7_stamps: list[dict[str, Any]] = [
        # Main 10w Fortified Basalt & Slate Vault (`x=0..9, y=1..8`, baseline `y=8`)
        *_flat_parapet_deck(0, 1, 10, 2, basalt_tiles),
        {"part": "c19_roof_temple_brazier_1x2", "x": 1, "y": 0},
        {"part": "c57_addon_leyline_obelisk_2x2", "x": 4, "y": 0},
        {"part": "c19_roof_temple_brazier_1x2", "x": 8, "y": 0},

        # 2F Barred & Stained-Glass Vault Wall (`x=0..9, y=4..5`) — Rose oculus at `x=4` above portico!
        *_wall_span(0, 4, 10, "cf_wall_basalt_l", ["cf_wall_basalt_mA", "cf_wall_basalt_mB"], "cf_wall_basalt_r"),
        {"part": "c36_win_starchart_stained_2w", "x": 1, "y": 4},
        {"part": "rm_win_rose_oculus_2w", "x": 4, "y": 4},
        {"part": "c36_win_starchart_stained_2w", "x": 7, "y": 4},

        # Cornice (`y=6`) + 1F Barred Vault Plinth (`x=0..9, y=7..8`, baseline `y=8`)
        *_band_span(0, 6, 10, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_wall_span(0, 7, 10, "cf_wall_basalt_pl", ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "cf_wall_basalt_pr"),
        {"part": "c09_win_prison_bars_2w", "x": 0, "y": 7},
        {"part": "c09_win_prison_bars_2w", "x": 8, "y": 7},

        # AO shadow seams flanking +1 tile forward Rune Vault Gate (`x=3..6`)
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 7},

        # Forward +1 Tile Sealed Rune-Arch Portal (`x=3..6, y=6..9`, baseline `y=9`!)
        *_slate_eave_span(3, 6, 4, right_cap=True),
        *_wall_span(3, 8, 4, "cf_wall_granite_l", ["cf_wall_granite_mA"], "cf_wall_granite_r"),
        {"part": "rs_col_paladin_pier", "x": 3, "y": 7},
        {"part": "c36_addon_rune_lintel_2x1", "x": 4, "y": 7},
        {"part": "c57_cavity_rune_arch_2x2", "x": 4, "y": 8},
        {"part": "rs_col_paladin_pier", "x": 6, "y": 7},
    ]
    buildings.append({
        "id": "c57_forbidden_grimoire_rune_vault",
        "name": "금서·고대 룬 봉인 서고",
        "enName": "Forbidden Grimoire & Rune Vault",
        "description": "지맥 수호 오벨리스크와 쇠창살 석벽으로 봉인된 현무암 비전 금고 본관 앞으로 고대 룬 아치 석문이 1칸 돌출된 금서 보관고.",
        "cat": "town",
        "interior": ["library", "study"],
        "tags": _tags("금서고", "룬봉인서고", "그리모어", "비전금고", "고문서보관소", "grimoire-vault", "rune-vault", "forbidden-archive"),
        "width": 10,
        "height": 10,
        "stamps": b7_stamps,
        "doorEvents": [
            {
                "x": 4, "y": 8, "w": 2, "h": 2,
                "cavity": "c57_cavity_rune_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 8. `c57_wand_spellscroll_corner_shop` — 마법 지팡이·주문서 코너 상점 (8x8, medium)
    #    -1 tile recessed left 3w scroll-case wing (`x=0..3`, baseline `y=6`) +
    #    forward right 5w steep slate-gable shopfront (`x=3..7`, baseline `y=7`)
    #    with floating grimoire sign, book display window & outdoor spellbook lectern!
    # =========================================================================
    b8_stamps: list[dict[str, Any]] = [
        # Recessed Left 3w Scroll-Storage Wing (`x=0..3` tucked under `x=3`, `y=2..6`, baseline `y=6`)
        *_flat_parapet_deck(0, 2, 4, 1, slate_tiles, west_parapet=True, east_parapet=False),
        {"part": "c01_chimney_brick_cottage_1x2", "x": 0, "y": 1},
        *_slate_eave_span(0, 4, 4, right_cap=False),
        *_wall_span(0, 5, 4, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_m"),
        {"part": "c05_win_arcane_stained_2w", "x": 0, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 4},
        # Outdoor spellbook lectern & wand rack in front left pocket (`x=0..1, y=7`)!
        {"part": "c36_addon_spellbook_lectern_2x1", "x": 0, "y": 7},

        # Forward Right 5w Steep Royal-Slate Gable Corner Shop (`x=3..7, y=0..7`, baseline `y=7`)
        {"part": "nr_gable_cap_slate_5w", "x": 3, "y": 0},
        {"part": "nr_gable_slope_slate_5w", "x": 3, "y": 2},
        {"part": "nr_gable_front_slate_5w", "x": 3, "y": 3},
        *_band_span(3, 5, 5, "nr_band_oak_l", ["nr_band_oak_m"], "nr_band_oak_r"),
        *_wall_span(3, 6, 5, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "c57_sign_floating_grimoire_1x2", "x": 3, "y": 6},
        {"part": "cavity_single_1x2", "x": 4, "y": 6},
        {"part": "c05_sign_star_wand_1x1", "x": 5, "y": 6},
        {"part": "c02_win_book_display_2w", "x": 6, "y": 6},
    ]
    buildings.append({
        "id": "c57_wand_spellscroll_corner_shop",
        "name": "마법 지팡이·주문서 코너 상점",
        "enName": "Wand & Spell-Scroll Corner Shop",
        "description": "공중에 떠오른 마도서 간판과 별지팡이 휘장, 마법서 진열 쇼윈도와 야외 주문서 독서대가 어우러진 아늑한 코너 마도구 상점.",
        "cat": "town",
        "interior": ["shop", "house"],
        "tags": _tags("지팡이상점", "주문서상점", "마법상점", "마도구점", "스크롤샵", "wand-shop", "scroll-shop", "magic-shop"),
        "width": 8,
        "height": 8,
        "stamps": b8_stamps,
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
    # 9. `c57_crystal_ball_diviner_mansard_salon` — 수정구 점성가 맨사드 살롱 (10x10, large)
    #    Forward left 6w ornate dark-slate mansard diviner's salon (`x=0..5`, baseline `y=9`) +
    #    -1 tile recessed right 4w rooftop ritual-circle parlour (`x=5..9`, baseline `y=8`)!
    # =========================================================================
    b9_stamps: list[dict[str, Any]] = [
        # Recessed Right 4w Rooftop Divination-Circle Parlour (`x=5..9` tucked under `x=5`, baseline `y=8`)
        *_flat_parapet_deck(5, 3, 5, 2, slate_tiles, west_parapet=False, east_parapet=True),
        {"part": "c36_addon_summoning_circle_2x2", "x": 7, "y": 3},
        *_slate_eave_span(5, 6, 5, right_cap=True),
        *_wall_span(5, 7, 5, "rm_wall_rustic1f_mA", ["rm_wall_rustic1f_mB"], "rm_wall_rustic1f_r"),
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 7},
        {"part": "c36_win_crescent_diviner_2w", "x": 7, "y": 7},
        {"part": "addon_lantern_lit", "x": 9, "y": 7},

        # Forward Left 6w Dark-Slate Mansard Salon (`x=0..5, y=0..9`, baseline `y=9`)
        *_flat_parapet_deck(0, 1, 6, 1, slate_tiles),
        {"part": "c36_finial_cerulean_crystal_2x2", "x": 2, "y": 0},
        {"part": "c24_iron_cresting_2x1", "x": 0, "y": 2},
        {"part": "c24_iron_cresting_2x1", "x": 4, "y": 2},
        *_wall_span(0, 3, 6, "c24_mansard_eave_l", ["c24_mansard_eave_m"], "c24_mansard_eave_r"),
        {"part": "c51_dormer_copper_bullseye_2x2", "x": 1, "y": 3},
        {"part": "c24_mansard_oculus_1x2", "x": 4, "y": 3},

        *_wall_span(0, 5, 6, "ge_wall_stone_l", ["ge_wall_stone_mA"], "ge_wall_stone_r"),
        *_wall_span(0, 5, 6, "rm_wall_marble2f_l", ["rm_wall_marble2f_mA"], "rm_wall_marble2f_r"),
        {"part": "c27_banner_crimson_gold_1x2", "x": 0, "y": 5},
        {"part": "c36_win_crescent_diviner_2w", "x": 2, "y": 5},
        {"part": "c57_sign_floating_grimoire_1x2", "x": 5, "y": 5},

        *_band_span(0, 7, 6, "rm_band_l", ["rm_band_m"], "rm_band_r"),
        *_wall_span(0, 8, 6, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        *_wall_span(0, 8, 6, "rm_wall_rustic1f_l", ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"], "rm_wall_rustic1f_r"),
        {"part": "addon_lantern_lit", "x": 0, "y": 8},
        {"part": "cavity_single_1x2", "x": 1, "y": 8},
        {"part": "c05_sign_star_wand_1x1", "x": 2, "y": 8},
        {"part": "c15_addon_bistro_awning_2x1", "x": 3, "y": 7},
        {"part": "c36_win_crescent_diviner_2w", "x": 3, "y": 8},
    ]
    buildings.append({
        "id": "c57_crystal_ball_diviner_mansard_salon",
        "name": "수정구 점성가 맨사드 살롱",
        "enName": "Crystal-Ball Diviner's Mansard Salon",
        "description": "청회색 맨사드 지붕과 황동 원형 도머창, 초승달·수정구 벨벳 아치창, 우측 점성 의식진 옥상 테라스가 어우러진 예언가의 살롱.",
        "cat": "town",
        "interior": ["shop", "study", "house"],
        "tags": _tags("수정구", "점성가", "예언살롱", "타로점집", "맨사드살롱", "diviner-salon", "crystal-ball", "fortune-teller"),
        "width": 10,
        "height": 10,
        "stamps": b9_stamps,
        "doorEvents": [
            {
                "x": 1, "y": 8, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 10. `c57_potion_elixir_apothecary_house` — 포션·엘릭서 연금 약방 (7x8, medium)
    #     Cozy 7x8 village/town apothecary: forward left 4w slate-gable potion shop
    #     (`x=0..3`, baseline `y=7`) + -1 tile recessed right 3w copper-still annex (`x=3..6`, baseline `y=6`)!
    # =========================================================================
    b10_stamps: list[dict[str, Any]] = [
        # Recessed Right 3w Copper-Deck Still & Herb Annex (`x=3..6` tucked under `x=3`, baseline `y=6`)
        *_flat_parapet_deck(3, 2, 4, 1, copper_tiles, west_parapet=False, east_parapet=True),
        {"part": "cg_chimney_alchemist_flue", "x": 5, "y": 1},
        *_slate_eave_span(3, 4, 4, right_cap=True),
        *_wall_span(3, 5, 4, "mc_wall_field1f_mA", ["mc_wall_field1f_mB"], "mc_wall_field1f_r"),
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
        {"part": "c57_win_alchemical_retort_2w", "x": 5, "y": 5},
        {"part": "c05_addon_herb_planters_2x1", "x": 5, "y": 7},

        # Forward Left 4w Steep Slate-Gable Potion Shop (`x=0..3, y=0..7`, baseline `y=7`)
        {"part": "nr_gable_cap_slate_4w", "x": 0, "y": 0},
        {"part": "nr_gable_slope_slate_4w", "x": 0, "y": 2},
        {"part": "nr_gable_front_slate_4w", "x": 0, "y": 3},
        *_band_span(0, 5, 4, "mc_band_l", ["mc_band_m"], "mc_band_r"),
        *_wall_span(0, 6, 4, "mc_wall_field1f_l", ["mc_wall_field1f_mA"], "mc_wall_field1f_r"),
        {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 6},
        {"part": "cavity_single_1x2", "x": 1, "y": 6},
        {"part": "c05_sign_potion_1x1", "x": 2, "y": 6},
        {"part": "tc_win_casement_lit_1w", "x": 3, "y": 6},
    ]
    buildings.append({
        "id": "c57_potion_elixir_apothecary_house",
        "name": "포션·엘릭서 연금 약방",
        "enName": "Potion & Elixir Apothecary House",
        "description": "담쟁이 돌담과 슬레이트 박공 아래 에메랄드 약병 간판, 우측 구리 배기통 증류 별채와 레토르트 실험창·약초 화단이 놓인 연금 약방.",
        "cat": "town",
        "interior": ["apothecary", "shop", "house"],
        "tags": _tags("포션상점", "엘릭서약방", "연금약방", "약초방", "물약상점", "potion-shop", "elixir-apothecary", "apothecary"),
        "width": 7,
        "height": 8,
        "stamps": b10_stamps,
        "doorEvents": [
            {
                "x": 1, "y": 6, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 11. `c57_leyline_resonance_obelisk_hall` — 지맥 공명 오벨리스크 전당 (12x11, large)
    #     U-shaped sacred ley-line sanctuary: recessed central sanctum (`x=3..8`, baseline `y=8`) +
    #     +2 tiles forward twin basalt pylon wings (`x=0..2` & `x=9..11`, baseline `y=10`) +
    #     paved courtyard (`x=3..8, y=9..10`) with twin glowing `c57_addon_leyline_obelisk_2x2`!
    # =========================================================================
    b11_stamps: list[dict[str, Any]] = [
        # Recessed Central Resonance Sanctum (`x=2..9` backing, visible `x=3..8, y=0..8`, baseline `y=8`)
        *_flat_parapet_deck(2, 1, 8, 2, slate_tiles),
        {"part": "c36_finial_cerulean_crystal_2x2", "x": 5, "y": 0},
        *_wall_span(2, 4, 8, "ge_wall_stone_mA", ["ge_wall_stone_mB", "ge_wall_stone_mA"], "ge_wall_stone_mB"),
        {"part": "c36_win_starchart_stained_2w", "x": 3, "y": 4},
        {"part": "c36_win_starchart_stained_2w", "x": 7, "y": 4},
        *_band_span(2, 6, 8, "ge_band_stone_m", ["ge_band_stone_m"], "ge_band_stone_m"),
        *_wall_span(2, 7, 8, "ge_wall_plinth_m", ["ge_wall_plinth_m"], "ge_wall_plinth_m"),
        {"part": "addon_lantern_lit", "x": 4, "y": 7},
        {"part": "c57_cavity_rune_arch_2x2", "x": 5, "y": 7},
        {"part": "addon_lantern_lit", "x": 7, "y": 7},

        # Paved Ley-Line Courtyard (`x=3..8, y=9..10`) + Twin Obelisks flanking approach (`x=5..6` clear!)
        *_courtyard_rect(3, 9, 6, 2),
        {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 6},
        {"part": "c57_addon_leyline_obelisk_2x2", "x": 3, "y": 9},
        {"part": "c57_addon_leyline_obelisk_2x2", "x": 7, "y": 9},

        # Forward +2 Tile West Basalt Pylon Wing (`x=0..2, y=1..10`, baseline `y=10`!)
        *_flat_parapet_deck(0, 2, 3, 2, basalt_tiles),
        {"part": "c19_roof_temple_brazier_1x2", "x": 1, "y": 1},
        *_slate_eave_span(0, 5, 3, right_cap=True),
        *_wall_span(0, 6, 3, "cf_wall_basalt_l", ["cf_wall_basalt_mA"], "cf_wall_basalt_r"),
        {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 6},
        *_band_span(0, 8, 3, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_wall_span(0, 9, 3, "cf_wall_basalt_pl", ["cf_wall_basalt_pmA"], "cf_wall_basalt_pr"),
        {"part": "rs_win_stained_lancet", "x": 0, "y": 9},

        # Forward +2 Tile East Basalt Pylon Wing (`x=9..11, y=1..10`, baseline `y=10`!)
        *_flat_parapet_deck(9, 2, 3, 2, basalt_tiles),
        {"part": "c19_roof_temple_brazier_1x2", "x": 10, "y": 1},
        *_slate_eave_span(9, 5, 3, right_cap=True),
        *_wall_span(9, 6, 3, "cf_wall_basalt_l", ["cf_wall_basalt_mA"], "cf_wall_basalt_r"),
        {"part": "tw_win_arrow_slit_1w", "x": 10, "y": 6},
        *_band_span(9, 8, 3, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_wall_span(9, 9, 3, "cf_wall_basalt_pl", ["cf_wall_basalt_pmA"], "cf_wall_basalt_pr"),
        {"part": "rs_win_stained_lancet", "x": 10, "y": 9},
    ]
    buildings.append({
        "id": "c57_leyline_resonance_obelisk_hall",
        "name": "지맥 공명 오벨리스크 전당",
        "enName": "Ley-Line Resonance Obelisk Hall",
        "description": "성화가 타오르는 좌우 현무암 파일론 익랑 사이 포석 중정에 보랏빛 지맥 오벨리스크 한 쌍이 공명하는 비전 마력 결절점 전당.",
        "cat": "town",
        "interior": ["great_hall", "study"],
        "tags": _tags("지맥공명", "오벨리스크", "마력결절점", "레이라인", "비전전당", "ley-line", "obelisk-hall", "mana-nexus"),
        "width": 12,
        "height": 11,
        "stamps": b11_stamps,
        "doorEvents": [
            {
                "x": 5, "y": 7, "w": 2, "h": 2,
                "cavity": "c57_cavity_rune_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 12. `c57_starchart_cartography_tower` — 성좌 해도·천체 지도 제작탑 (9x11, large)
    #     Recessed left 5w marble-and-slate map scriptorium (`x=0..5`, baseline `y=9`) +
    #     +1 tile forward right 4w cylindrical star-tower (`x=5..8`, baseline `y=10`)
    #     crowned directly by `c57_dome_brass_astrolabe_4x3` + `rs_shadow_spire_seam_5h`!
    # =========================================================================
    b12_stamps: list[dict[str, Any]] = [
        # Recessed Left 6w Marble & Slate Mapmaking Scriptorium (`x=0..5` tucked under `x=5`, baseline `y=9`)
        *_flat_parapet_deck(0, 2, 6, 2, marble_tiles, west_parapet=True, east_parapet=False),
        {"part": "c17_roof_orrery_globe_2x2", "x": 1, "y": 1},
        {"part": "c11_roof_skylight_2x1", "x": 3, "y": 3},

        *_wall_span(0, 5, 6, "ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_mA"),
        *_wall_span(0, 5, 6, "rm_wall_marble2f_l", ["rm_wall_marble2f_mA"], "rm_wall_marble2f_mA"),
        {"part": "c36_win_starchart_stained_2w", "x": 1, "y": 5},
        {"part": "common_win_oculus_1w", "x": 4, "y": 5},

        *_band_span(0, 7, 6, "rm_band_l", ["rm_band_m"], "rm_band_m"),
        *_wall_span(0, 8, 6, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_m"),
        *_wall_span(0, 8, 6, "rm_wall_rustic1f_l", ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"], "rm_wall_rustic1f_mA"),
        {"part": "addon_lantern_lit", "x": 0, "y": 8},
        {"part": "c57_cavity_rune_arch_2x2", "x": 1, "y": 8},
        {"part": "c17_sign_compass_map_1x1", "x": 3, "y": 8},
        {"part": "c57_sign_floating_grimoire_1x2", "x": 4, "y": 8},

        # Crisp Spire-Seam AO Shadow (`x=5, y=5..9`)
        {"part": "rs_shadow_spire_seam_5h", "x": 5, "y": 5},

        # Forward +1 Tile Right Cylindrical Astrolabe Tower (`x=5..8, y=0..10`, baseline `y=10`!)
        {"part": "sl_tower_base_cylinder_slit_4x3", "x": 5, "y": 8},
        {"part": "rs_tower_arcane_shaft_4w", "x": 5, "y": 6},
        {"part": "rs_wall_arcane_cylinder_2f_4w", "x": 5, "y": 4},
        {"part": "rs_tower_arcane_gallery_4w", "x": 5, "y": 3},
        {"part": "c57_dome_brass_astrolabe_4x3", "x": 5, "y": 0},
    ]
    buildings.append({
        "id": "c57_starchart_cartography_tower",
        "name": "성좌 해도·천체 지도 제작탑",
        "enName": "Star-Chart Cartography Tower",
        "description": "옥상 지구본 혼천의가 놓인 대리석 지도 편찬실 우측 앞으로 황동 아스트롤라베 돔 원통 관측탑이 1칸 돌출된 성좌·천체 지도 제작탑.",
        "cat": "town",
        "interior": ["study", "library"],
        "tags": _tags("성좌지도", "천체지도", "지도제작소", "해도편찬", "카토그래피", "star-chart", "cartography-tower", "mapmaker"),
        "width": 9,
        "height": 11,
        "stamps": b12_stamps,
        "doorEvents": [
            {
                "x": 1, "y": 8, "w": 2, "h": 2,
                "cavity": "c57_cavity_rune_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 13. `c57_enchanters_courtyard_cloister` — 마법부여사 회랑 수도 학원 (13x11, large)
    #     Royal-slate hipped-roof central library (`x=3..9`, baseline `y=8`) +
    #     +2 tile forward asymmetric cloister wings (`x=0..2` scriptorium &
    #     `x=10..12` enchanting forge, baseline `y=10`) enclosing a fountain cloister!
    # =========================================================================
    b13_stamps: list[dict[str, Any]] = [
        # Recessed Central Royal-Slate Hipped-Roof Cloister Hall (`x=2..10` backing, visible `x=3..9`, baseline `y=8`)
        *_ridge_span(2, 1, 9, "sl_roof_hip_l", ["sl_roof_hip_mA", "sl_roof_hip_mB"], "sl_roof_hip_r"),
        {"part": "c36_finial_cerulean_crystal_2x2", "x": 6, "y": 0},
        *_wall_span(2, 4, 9, "ge_wall_stone_mA", ["ge_wall_stone_mB", "ge_wall_stone_mA"], "ge_wall_stone_mB"),
        {"part": "c36_win_starchart_stained_2w", "x": 3, "y": 4},
        {"part": "rm_win_rose_oculus_2w", "x": 6, "y": 4},
        {"part": "sl_win_lancet_pair_2w", "x": 8, "y": 4},
        *_band_span(2, 6, 9, "ge_band_stone_m", ["ge_band_stone_m"], "ge_band_stone_m"),
        *_wall_span(2, 7, 9, "ge_wall_plinth_m", ["ge_wall_plinth_m"], "ge_wall_plinth_m"),
        {"part": "c57_sign_floating_grimoire_1x2", "x": 4, "y": 7},
        {"part": "c57_cavity_rune_arch_2x2", "x": 5, "y": 7},
        {"part": "c17_sign_owl_book_1x1", "x": 7, "y": 7},

        # Paved Cloister Courtyard (`x=3..9, y=9..10`) with side marble fountain & scholar statue
        *_courtyard_rect(3, 9, 7, 2),
        {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 6},
        {"part": "c08_addon_fountain_basin_2x2", "x": 8, "y": 9},
        {"part": "c17_addon_marble_statue_1x2", "x": 3, "y": 9},

        # Forward +2 Tile West Scriptorium Wing (`x=0..2, y=2..10`, baseline `y=10`!)
        *_flat_parapet_deck(0, 2, 3, 2, slate_tiles),
        {"part": "c11_roof_skylight_2x1", "x": 0, "y": 3},
        *_slate_eave_span(0, 5, 3, right_cap=True),
        *_wall_span(0, 6, 3, "ge_wall_stone_l", ["ge_wall_stone_mA"], "ge_wall_stone_r"),
        {"part": "c05_win_arcane_stained_2w", "x": 0, "y": 6},
        *_band_span(0, 8, 3, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_wall_span(0, 9, 3, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "rs_win_stained_lancet", "x": 0, "y": 9},

        # Forward +2 Tile East Rune-Enchanting Wing (`x=10..12, y=2..10`, baseline `y=10`!)
        *_flat_parapet_deck(10, 2, 3, 2, slate_tiles),
        {"part": "cg_chimney_alchemist_flue", "x": 11, "y": 1},
        *_slate_eave_span(10, 5, 3, right_cap=True),
        *_wall_span(10, 6, 3, "ge_wall_stone_l", ["ge_wall_stone_mA"], "ge_wall_stone_r"),
        {"part": "c57_win_alchemical_retort_2w", "x": 10, "y": 6},
        *_band_span(10, 8, 3, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_wall_span(10, 9, 3, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "rs_win_stained_lancet", "x": 10, "y": 9},
    ]
    buildings.append({
        "id": "c57_enchanters_courtyard_cloister",
        "name": "마법부여사 회랑 수도 학원",
        "enName": "Enchanter's Courtyard Cloister",
        "description": "수정 피니얼을 얹은 청회색 모임지붕 본관과 천창 필사동·연금 부여동 양 날개가 대리석 분수 회랑 중정을 감싼 마법부여사 학원.",
        "cat": "town",
        "interior": ["classroom", "library", "study"],
        "tags": _tags("마법부여", "인챈트", "회랑학원", "중정수도원", "마법수도원", "enchanter-cloister", "courtyard-cloister", "enchanting"),
        "width": 13,
        "height": 11,
        "stamps": b13_stamps,
        "doorEvents": [
            {
                "x": 5, "y": 7, "w": 2, "h": 2,
                "cavity": "c57_cavity_rune_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 14. `c57_lightning_rod_storm_mage_lab` — 피뢰침 폭풍 마도 연구소 (11x11, large)
    #     Forward left 6w copper-deck high-voltage capacitor hall (`x=0..5`, baseline `y=10`) +
    #     -1 tile recessed right 5w tall stepped basalt lightning-conductor tower
    #     (`x=5..10`, baseline `y=9`) bristling with triple `c57_finial_lightning_coil_2x2`!
    # =========================================================================
    b14_stamps: list[dict[str, Any]] = [
        # Recessed Right 6w Stepped Storm-Conductor Tower Wing (`x=5..10` tucked under `x=5`, baseline `y=9`)
        *_flat_parapet_deck(6, 1, 4, 2, copper_tiles),
        {"part": "c57_finial_lightning_coil_2x2", "x": 7, "y": 0},
        *_wall_span(6, 4, 4, "cf_wall_basalt_l", ["cf_wall_basalt_mA"], "cf_wall_basalt_r"),
        {"part": "c36_win_starchart_stained_2w", "x": 7, "y": 4},
        *_flat_parapet_deck(5, 5, 6, 1, basalt_tiles, west_parapet=False, east_parapet=True),
        {"part": "c18_roof_signal_mast_2x2", "x": 9, "y": 4},
        *_slate_eave_span(5, 7, 6, right_cap=True),
        *_wall_span(5, 8, 6, "cf_wall_basalt_pmA", ["cf_wall_basalt_pmB"], "cf_wall_basalt_pr"),
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 8},
        {"part": "c57_win_alchemical_retort_2w", "x": 7, "y": 8},
        {"part": "addon_lantern_lit", "x": 10, "y": 8},

        # Forward Left 6w Copper-Deck Capacitor Hall (`x=0..5, y=2..10`, baseline `y=10`!)
        *_flat_parapet_deck(0, 3, 6, 2, copper_tiles),
        {"part": "c57_finial_lightning_coil_2x2", "x": 0, "y": 2},
        {"part": "c16_roof_gear_vent_2x2", "x": 2, "y": 3},
        {"part": "c57_finial_lightning_coil_2x2", "x": 4, "y": 2},

        *_wall_span(0, 6, 6, "cf_wall_basalt_l", ["cf_wall_basalt_mA", "cf_wall_basalt_mB"], "cf_wall_basalt_r"),
        {"part": "c57_win_alchemical_retort_2w", "x": 1, "y": 6},
        {"part": "cf_win_basalt_2w", "x": 4, "y": 6},

        *_band_span(0, 8, 6, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_wall_span(0, 9, 6, "cf_wall_granite_l", ["cf_wall_granite_mA", "cf_wall_granite_mB"], "cf_wall_granite_r"),
        {"part": "addon_lantern_lit", "x": 0, "y": 9},
        {"part": "c57_cavity_rune_arch_2x2", "x": 1, "y": 9},
        {"part": "c16_sign_gear_1x1", "x": 3, "y": 9},
        {"part": "c57_win_alchemical_retort_2w", "x": 4, "y": 9},
    ]
    buildings.append({
        "id": "c57_lightning_rod_storm_mage_lab",
        "name": "피뢰침 폭풍 마도 연구소",
        "enName": "Lightning-Rod Storm-Mage Lab",
        "description": "세 기의 구리 테슬라 피뢰침 코일과 기상 관측 마스트가 낙뢰 에너지를 모으는 동판·현무암 단차 구조의 폭풍 마도학 실험실.",
        "cat": "town",
        "interior": ["workshop", "study"],
        "tags": _tags("피뢰침", "폭풍마법", "번개마탑", "테슬라코일", "기상관측", "storm-mage", "lightning-rod", "tesla-lab"),
        "width": 11,
        "height": 11,
        "stamps": b14_stamps,
        "doorEvents": [
            {
                "x": 1, "y": 9, "w": 2, "h": 2,
                "cavity": "c57_cavity_rune_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 15. `c57_clockwork_planetarium_pavilion` — 태엽 플라네타리움 천문관 (12x10, large)
    #     3-plane symmetrical horological astronomy pavilion:
    #     recessed outer marble wings (`x=0..2` & `x=9..11`, baseline `y=7`) ->
    #     middle copper-deck rotunda (`x=2..9`, baseline `y=8`) with `c57_dome_brass_astrolabe_4x3`
    #     & `c07_clockface_2x2` -> +1 tile forward portico (`x=4..7`, baseline `y=9`)!
    # =========================================================================
    b15_stamps: list[dict[str, Any]] = [
        # Recessed Outer 3w Horology & Orrery Galleries (`x=0..2` & `x=9..11`, baseline `y=7`)
        *_flat_parapet_deck(0, 3, 3, 1, marble_tiles, west_parapet=True, east_parapet=False),
        {"part": "c50_addon_brass_sundial_vane_2x2", "x": 0, "y": 2},
        *_slate_eave_span(0, 5, 3, right_cap=False),
        *_wall_span(0, 6, 3, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_m"),
        {"part": "rm_win_pediment_day_2w", "x": 0, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 5},

        *_flat_parapet_deck(9, 3, 3, 1, marble_tiles, west_parapet=False, east_parapet=True),
        {"part": "c17_roof_orrery_globe_2x2", "x": 10, "y": 2},
        *_slate_eave_span(9, 5, 3, right_cap=True),
        *_wall_span(9, 6, 3, "ge_wall_plinth_m", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 6},
        {"part": "rm_win_pediment_day_2w", "x": 10, "y": 6},

        # Middle 8w Marble & Copper-Deck Planetarium Hall (`x=2..9, y=0..8`, baseline `y=8`)
        *_flat_parapet_deck(2, 1, 8, 2, copper_tiles),
        {"part": "c57_dome_brass_astrolabe_4x3", "x": 4, "y": 0},
        *_wall_span(2, 4, 8, "ge_wall_stone_l", ["ge_wall_stone_mA"], "ge_wall_stone_r"),
        *_wall_span(2, 4, 8, "rm_wall_marble2f_l", ["rm_wall_marble2f_mA"], "rm_wall_marble2f_r"),
        # Astronomical clockface (`c07_clockface_2x2`) at `x=5, y=4` cleanly above `y=6` portico!
        {"part": "c36_win_starchart_stained_2w", "x": 2, "y": 4},
        {"part": "c07_clockface_2x2", "x": 5, "y": 4},
        {"part": "c36_win_starchart_stained_2w", "x": 8, "y": 4},

        *_band_span(2, 6, 8, "rm_band_l", ["rm_band_m"], "rm_band_r"),
        *_wall_span(2, 7, 8, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        *_wall_span(2, 7, 8, "rm_wall_rustic1f_l", ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"], "rm_wall_rustic1f_r"),
        {"part": "sl_win_balustrade_1w", "x": 2, "y": 7},
        {"part": "sl_win_balustrade_1w", "x": 9, "y": 7},

        # AO seams framing +1 tile forward Planetarium Portico (`x=4..7`)
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 7},

        # Forward +1 Tile Projecting Portico (`x=4..7, y=6..9`, baseline `y=9`!)
        {"part": "ge_portico_canopy_l", "x": 4, "y": 6},
        {"part": "ge_portico_canopy_m", "x": 5, "y": 6},
        {"part": "ge_portico_canopy_m", "x": 6, "y": 6},
        {"part": "ge_portico_canopy_r", "x": 7, "y": 6},
        *_wall_span(4, 8, 4, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "ge_portico_col_1x2", "x": 4, "y": 8},
        {"part": "cavity_double_2x2", "x": 5, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 7, "y": 8},
    ]
    buildings.append({
        "id": "c57_clockwork_planetarium_pavilion",
        "name": "태엽 플라네타리움 천문관",
        "enName": "Clockwork Planetarium Pavilion",
        "description": "황동 아스트롤라베 회전 돔과 천문 시계판이 정면을 장식하고 좌우 해시계·혼천의 갤러리와 돌출 열주 현관이 3단 입체감을 이루는 태엽 천문관.",
        "cat": "town",
        "interior": ["classroom", "study", "great_hall"],
        "tags": _tags("플라네타리움", "태엽천문관", "천문시계", "투영관", "혼천의", "clockwork-planetarium", "planetarium", "orrery"),
        "width": 12,
        "height": 10,
        "stamps": b15_stamps,
        "doorEvents": [
            {
                "x": 5, "y": 8, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 16. `c57_arcane_relic_curio_museum` — 고대 마도 유물·진기품 박물관 (13x10, large)
    #     Forward twin skylight exhibition wings (`x=0..3` & `x=9..12`, baseline `y=9`)
    #     flanking a -1 tile recessed royal-marble gilded-dome central court (`x=4..8`, baseline `y=8`)!
    # =========================================================================
    b16_stamps: list[dict[str, Any]] = [
        # Recessed Central 5w Gilded-Dome Museum Entrance Court (`x=3..9` backing, visible `x=4..8`, baseline `y=8`)
        *_flat_parapet_deck(3, 1, 7, 2, marble_tiles),
        {"part": "c33_roof_gilded_dome_3x2", "x": 5, "y": 0},
        *_wall_span(3, 4, 7, "ge_wall_stone_mA", ["ge_wall_stone_mB"], "ge_wall_stone_mA"),
        *_wall_span(3, 4, 7, "rm_wall_marble2f_mA", ["rm_wall_marble2f_mA"], "rm_wall_marble2f_mA"),
        {"part": "c20_banner_royal_1x2", "x": 4, "y": 4},
        {"part": "rm_win_rose_oculus_2w", "x": 5, "y": 4},
        {"part": "c20_banner_royal_1x2", "x": 8, "y": 4},
        *_band_span(3, 6, 7, "rm_band_m", ["rm_band_m"], "rm_band_m"),
        *_wall_span(3, 7, 7, "ge_wall_plinth_m", ["ge_wall_plinth_m"], "ge_wall_plinth_m"),
        *_wall_span(3, 7, 7, "rm_wall_rustic1f_mA", ["rm_wall_rustic1f_mB"], "rm_wall_rustic1f_mA"),
        {"part": "rm_cavity_marble_2x2", "x": 5, "y": 7},
        {"part": "c17_sign_owl_book_1x1", "x": 7, "y": 7},

        # Paved Forecourt (`x=4..8, y=9`) with flanking griffin guardian statues!
        *_courtyard_rect(4, 9, 5, 1),
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 6},
        {"part": "c33_addon_griffin_statue_1x2", "x": 4, "y": 8},
        {"part": "c33_addon_griffin_statue_1x2", "x": 8, "y": 8},

        # Forward +1 Tile West Skylight Relic Gallery (`x=0..3, y=2..9`, baseline `y=9`!)
        *_flat_parapet_deck(0, 2, 4, 2, slate_tiles),
        {"part": "c14_roof_green_skylight_2x2", "x": 1, "y": 2},
        *_wall_span(0, 5, 4, "ge_wall_stone_l", ["ge_wall_stone_mA"], "ge_wall_stone_r"),
        *_wall_span(0, 5, 4, "rm_wall_marble2f_l", ["rm_wall_marble2f_mA"], "rm_wall_marble2f_r"),
        {"part": "c36_win_starchart_stained_2w", "x": 1, "y": 5},
        *_band_span(0, 7, 4, "rm_band_l", ["rm_band_m"], "rm_band_r"),
        *_wall_span(0, 8, 4, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        *_wall_span(0, 8, 4, "rm_wall_rustic1f_l", ["rm_wall_rustic1f_mA"], "rm_wall_rustic1f_r"),
        {"part": "c02_win_jeweler_display_2w", "x": 1, "y": 8},
        {"part": "c57_sign_floating_grimoire_1x2", "x": 3, "y": 8},

        # Forward +1 Tile East Skylight Curio Gallery (`x=9..12, y=2..9`, baseline `y=9`!)
        *_flat_parapet_deck(9, 2, 4, 2, slate_tiles),
        {"part": "c14_roof_green_skylight_2x2", "x": 10, "y": 2},
        *_wall_span(9, 5, 4, "ge_wall_stone_l", ["ge_wall_stone_mA"], "ge_wall_stone_r"),
        *_wall_span(9, 5, 4, "rm_wall_marble2f_l", ["rm_wall_marble2f_mA"], "rm_wall_marble2f_r"),
        {"part": "c36_win_starchart_stained_2w", "x": 10, "y": 5},
        *_band_span(9, 7, 4, "rm_band_l", ["rm_band_m"], "rm_band_r"),
        *_wall_span(9, 8, 4, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        *_wall_span(9, 8, 4, "rm_wall_rustic1f_l", ["rm_wall_rustic1f_mA"], "rm_wall_rustic1f_r"),
        {"part": "c02_win_book_display_2w", "x": 10, "y": 8},
    ]
    buildings.append({
        "id": "c57_arcane_relic_curio_museum",
        "name": "고대 마도 유물·진기품 박물관",
        "enName": "Arcane Relic & Curio Museum",
        "description": "황금 돔과 왕실 휘장·그리핀 석상이 호위하는 대리석 중앙 홀 양옆으로 에메랄드 유리 천창 유물 전시관이 전진 배치된 마도 박물관.",
        "cat": "town",
        "interior": ["great_hall", "library", "shop"],
        "tags": _tags("유물박물관", "마도박물관", "고대유물", "진기품전시관", "보물전시관", "relic-museum", "curio-museum", "arcane-museum"),
        "width": 13,
        "height": 10,
        "stamps": b16_stamps,
        "doorEvents": [
            {
                "x": 5, "y": 7, "w": 2, "h": 2,
                "cavity": "rm_cavity_marble_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 17. `c57_summoners_rooftop_circle_study` — 소환술사의 옥상 마법진 연구원 (10x10, large)
    #     `026` flagship stepped flat-roof massing: wide 7w lower dark-slate summoning
    #     deck (`x=0..6`, forward baseline `y=9`) with `c36_addon_summoning_circle_2x2` +
    #     `c57_addon_leyline_obelisk_2x2`, paired with -1 tile recessed 4w 3-story
    #     penthouse tower (`x=6..9`, baseline `y=8`)!
    # =========================================================================
    b17_stamps: list[dict[str, Any]] = [
        # Recessed Right 4w 3-Story Summoner's Penthouse Tower (`x=6..9`, baseline `y=8`)
        *_flat_parapet_deck(6, 1, 4, 1, slate_tiles),
        {"part": "c36_finial_cerulean_crystal_2x2", "x": 7, "y": 0},
        *_wall_span(6, 3, 4, "ge_wall_stone_l", ["ge_wall_stone_mA"], "ge_wall_stone_r"),
        {"part": "c05_win_arcane_stained_2w", "x": 7, "y": 3},
        *_band_span(6, 5, 4, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_wall_span(6, 6, 4, "ge_wall_stone_mA", ["ge_wall_stone_mB"], "ge_wall_stone_r"),
        *_wall_span(6, 7, 4, "ge_wall_plinth_m", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 7},
        {"part": "rs_win_stained_lancet", "x": 8, "y": 7},

        # Forward Left 7w Wide 2-Story Rooftop-Circle Study (`x=0..6, y=2..9`, baseline `y=9`)
        *_flat_parapet_deck(0, 2, 7, 2, basalt_tiles),
        {"part": "c36_addon_summoning_circle_2x2", "x": 1, "y": 2},
        {"part": "c57_addon_leyline_obelisk_2x2", "x": 4, "y": 1},

        *_wall_span(0, 5, 7, "cf_wall_basalt_l", ["cf_wall_basalt_mA", "cf_wall_basalt_mB"], "cf_wall_basalt_r"),
        {"part": "c36_win_starchart_stained_2w", "x": 1, "y": 5},
        {"part": "c36_win_crescent_diviner_2w", "x": 4, "y": 5},

        *_band_span(0, 7, 7, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_wall_span(0, 8, 7, "cf_wall_granite_l", ["cf_wall_granite_mA", "cf_wall_granite_mB"], "cf_wall_granite_r"),
        {"part": "addon_lantern_lit", "x": 1, "y": 8},
        {"part": "c57_cavity_rune_arch_2x2", "x": 2, "y": 8},
        {"part": "c57_sign_floating_grimoire_1x2", "x": 4, "y": 8},
        {"part": "rs_win_stained_lancet", "x": 5, "y": 8},
    ]
    buildings.append({
        "id": "c57_summoners_rooftop_circle_study",
        "name": "소환술사의 옥상 마법진 연구원",
        "enName": "Summoner's Rooftop-Circle Study",
        "description": "현무암 평지붕 테라스 위에 대형 육망성 소환진과 지맥 오벨리스크가 빛나고, 우측 뒤로 3층 수정 펜트하우스 탑이 솟은 소환술 연구원.",
        "cat": "town",
        "interior": ["study", "library"],
        "tags": _tags("소환술사", "소환진", "옥상마법진", "차원소환", "비전연구실", "summoner-study", "summoning-circle", "conjuration"),
        "width": 10,
        "height": 10,
        "stamps": b17_stamps,
        "doorEvents": [
            {
                "x": 2, "y": 8, "w": 2, "h": 2,
                "cavity": "c57_cavity_rune_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 18. `c57_twin_tower_wizard_duel_academy` — 쌍탑 마법 결투 아카데미 (14x11, xlarge)
    #     Twin forward +1 tile cylinder spires (`x=0..3` Storm Spire & `x=10..13`
    #     Crystal Spire, baseline `y=10`) flanking a -1 tile recessed 8w central
    #     rooftop-duel hall (`x=3..10`, baseline `y=9`) with AO seams at both spires!
    # =========================================================================
    b18_stamps: list[dict[str, Any]] = [
        # Recessed Central 8w Rooftop-Arena Duel Hall (`x=3..10` tucked under `x=3` & `x=10`, baseline `y=9`)
        *_flat_parapet_deck(3, 2, 8, 2, slate_tiles, west_parapet=False, east_parapet=False),
        {"part": "c36_addon_summoning_circle_2x2", "x": 6, "y": 2},
        {"part": "c19_roof_temple_brazier_1x2", "x": 4, "y": 2},
        {"part": "c19_roof_temple_brazier_1x2", "x": 9, "y": 2},

        *_wall_span(3, 5, 8, "ge_wall_stone_mA", ["ge_wall_stone_mB", "ge_wall_stone_mA"], "ge_wall_stone_mB"),
        {"part": "c36_win_starchart_stained_2w", "x": 4, "y": 5},
        {"part": "c36_win_starchart_stained_2w", "x": 8, "y": 5},

        *_band_span(3, 7, 8, "ge_band_stone_m", ["ge_band_stone_m"], "ge_band_stone_m"),
        *_wall_span(3, 8, 8, "ge_wall_plinth_m", ["ge_wall_plinth_m"], "ge_wall_plinth_m"),
        {"part": "tc2_banner_crest_alt_1x2", "x": 4, "y": 8},
        {"part": "addon_lantern_lit", "x": 5, "y": 8},
        {"part": "c36_addon_rune_lintel_2x1", "x": 6, "y": 7},
        {"part": "c57_cavity_rune_arch_2x2", "x": 6, "y": 8},
        {"part": "c27_sign_crossed_glaives_1x1", "x": 8, "y": 8},
        {"part": "tc2_banner_guild_1x2", "x": 9, "y": 8},

        # Right Spire AO Seam (`x=10, y=5..9`) BEFORE stamping right spire!
        {"part": "rs_shadow_spire_seam_5h", "x": 10, "y": 5},

        # Forward +1 Tile Left Storm-Coil Duelist Spire (`x=0..3, y=0..10`, baseline `y=10`!)
        {"part": "sl_tower_base_cylinder_slit_4x3", "x": 0, "y": 8},
        {"part": "rs_tower_arcane_shaft_4w", "x": 0, "y": 6},
        {"part": "rs_tower_arcane_gallery_4w", "x": 0, "y": 5},
        {"part": "sl_tower_conical_spire", "x": 0, "y": 1},
        {"part": "c57_finial_lightning_coil_2x2", "x": 1, "y": 0},
        {"part": "ao_seam_right_1x6", "x": 3, "y": 4},

        # Forward +1 Tile Right Astral-Crystal Duelist Spire (`x=10..13, y=0..10`, baseline `y=10`!)
        {"part": "sl_tower_base_cylinder_slit_4x3", "x": 10, "y": 8},
        {"part": "rs_tower_arcane_shaft_4w", "x": 10, "y": 6},
        {"part": "rs_tower_arcane_gallery_4w", "x": 10, "y": 5},
        {"part": "sl_tower_conical_spire", "x": 10, "y": 1},
        {"part": "c36_finial_cerulean_crystal_2x2", "x": 11, "y": 0},
    ]
    buildings.append({
        "id": "c57_twin_tower_wizard_duel_academy",
        "name": "쌍탑 마법 결투 아카데미",
        "enName": "Twin-Tower Wizard Duel Academy",
        "description": "피뢰침 첨탑과 마력 수정 첨탑이 좌우 전방으로 돌출되어 마주 서고, 중앙 옥상 결투장 마법진과 룬 대문이 위용을 뽐내는 마법 결투 학술원.",
        "cat": "town",
        "interior": ["classroom", "great_hall", "study"],
        "tags": _tags("쌍탑아카데미", "마법결투장", "마법사관학교", "트윈타워", "결투아카데미", "twin-tower", "duel-academy", "wizard-academy"),
        "width": 14,
        "height": 11,
        "stamps": b18_stamps,
        "doorEvents": [
            {
                "x": 6, "y": 8, "w": 2, "h": 2,
                "cavity": "c57_cavity_rune_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 19. `c57_sages_terraced_mountain_observatory` — 현자의 계단식 산악 천문대 (13x11, large)
    #     3-step ascending mountain-crag terrace observatory (`y=10 -> y=9 -> y=8`):
    #     Step 1 (`x=0..4`, baseline `y=10`) entry lodge ->
    #     Step 2 (`x=4..8`, baseline `y=9`) telescope & obelisk terrace ->
    #     Step 3 (`x=8..12`, baseline `y=8`) high celestial orrery dome peak!
    # =========================================================================
    b19_stamps: list[dict[str, Any]] = [
        # Step 3 (Highest/Rear Peak, `x=8..12`, baseline `y=8`): Astral Dome Sanctuary (`y=0..8`)
        *_flat_parapet_deck(8, 1, 5, 2, slate_tiles, west_parapet=False, east_parapet=True),
        {"part": "c36_dome_astral_orrery_4x3", "x": 8, "y": 0},
        *_wall_span(8, 4, 5, "ge_wall_stone_mA", ["ge_wall_stone_mB"], "ge_wall_stone_r"),
        {"part": "c36_win_starchart_stained_2w", "x": 10, "y": 4},
        *_band_span(8, 6, 5, "ge_band_stone_m", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_wall_span(8, 7, 5, "mc_wall_field1f_mA", ["mc_wall_field1f_mB"], "mc_wall_field1f_r"),
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 7},
        {"part": "rs_win_stained_lancet", "x": 10, "y": 7},

        # Step 2 (Middle Terrace, `x=4..8`, baseline `y=9`): Brass Telescope & Obelisk Deck (`y=1..9`)
        *_flat_parapet_deck(4, 2, 5, 2, stone_tiles, west_parapet=False, east_parapet=True),
        {"part": "c17_roof_brass_telescope_2x2", "x": 4, "y": 1},
        {"part": "c57_addon_leyline_obelisk_2x2", "x": 6, "y": 1},
        *_wall_span(4, 5, 5, "ge_wall_stone_mA", ["ge_wall_stone_mB"], "ge_wall_stone_r"),
        {"part": "c05_win_arcane_stained_2w", "x": 6, "y": 5},
        *_band_span(4, 7, 5, "mc_band_m", ["mc_band_m"], "mc_band_r"),
        *_wall_span(4, 8, 5, "mc_wall_field1f_mA", ["mc_wall_field1f_mB"], "mc_wall_field1f_r"),
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 8},
        {"part": "mc_win_ivy_lit_2w", "x": 6, "y": 8},

        # Step 1 (Lowest/Forward Lodge, `x=0..4`, baseline `y=10`): Sage's Entry Lodge (`y=5..10`)
        *_flat_parapet_deck(0, 5, 5, 2, alpine_tiles),
        {"part": "c43_chimney_rustic_log_1x2", "x": 0, "y": 4},
        {"part": "ci_addon_roof_ladder_1x4", "x": 4, "y": 5},
        *_band_span(0, 8, 5, "mc_band_l", ["mc_band_m"], "mc_band_r"),
        *_wall_span(0, 9, 5, "mc_wall_field1f_l", ["mc_wall_field1f_mA", "mc_wall_field1f_mB"], "mc_wall_field1f_r"),
        {"part": "addon_lantern_lit", "x": 0, "y": 9},
        {"part": "c57_cavity_rune_arch_2x2", "x": 1, "y": 9},
        {"part": "c17_sign_compass_map_1x1", "x": 3, "y": 9},
        {"part": "mc_addon_ivy_wall_1x2", "x": 4, "y": 9},
    ]
    buildings.append({
        "id": "c57_sages_terraced_mountain_observatory",
        "name": "현자의 계단식 산악 천문대",
        "enName": "Sage's Terraced Mountain Observatory",
        "description": "이끼 낀 산장 입구에서 망원경·오벨리스크 중층 테라스를 거쳐 최상단 천문 혼천의 돔까지 3단 대각선으로 오르는 현자의 산악 천문대.",
        "cat": "town",
        "interior": ["study", "house", "library"],
        "tags": _tags("산악천문대", "현자의집", "계단식천문대", "은둔현자", "별관측산장", "mountain-observatory", "sage-retreat", "terraced"),
        "width": 13,
        "height": 11,
        "stamps": b19_stamps,
        "doorEvents": [
            {
                "x": 1, "y": 9, "w": 2, "h": 2,
                "cavity": "c57_cavity_rune_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 20. `c57_grand_high_arcanum_collegium` — 대마도 최고 학림원 총본산 (16x11, xlarge)
    #     Monumental 16x11 5-part 3-plane convex stepped palace of magic:
    #     Outer obelisk wings (`x=0..2` & `x=13..15`, baseline `y=8`) ->
    #     Inner 10w marble & slate council hall (`x=3..12`, baseline `y=9`) crowned by
    #     `c57_dome_brass_astrolabe_4x3` + twin `c36_finial_cerulean_crystal_2x2` ->
    #     Forward +1 tile 6w marble colonnade (`x=5..10`, baseline `y=10`, rose oculus above!)
    # =========================================================================
    b20_stamps: list[dict[str, Any]] = [
        # --- Plane 1 (Outer Recessed `3w` Ley-Line Obelisk Wings, `x=0..3` & `x=12..15`, baseline `y=8`) ---
        *_flat_parapet_deck(0, 3, 4, 2, slate_tiles, west_parapet=True, east_parapet=False),
        {"part": "c57_addon_leyline_obelisk_2x2", "x": 1, "y": 2},
        *_slate_eave_span(0, 6, 4, right_cap=False),
        *_wall_span(0, 7, 4, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_m"),
        *_wall_span(0, 7, 4, "rm_wall_rustic1f_l", ["rm_wall_rustic1f_mA"], "rm_wall_rustic1f_mB"),
        {"part": "c36_win_starchart_stained_2w", "x": 0, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 6},

        *_flat_parapet_deck(12, 3, 4, 2, slate_tiles, west_parapet=False, east_parapet=True),
        {"part": "c57_addon_leyline_obelisk_2x2", "x": 13, "y": 2},
        *_slate_eave_span(12, 6, 4, right_cap=True),
        *_wall_span(12, 7, 4, "ge_wall_plinth_m", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        *_wall_span(12, 7, 4, "rm_wall_rustic1f_mA", ["rm_wall_rustic1f_mB"], "rm_wall_rustic1f_r"),
        {"part": "rd_ao_seam_right_1x2", "x": 13, "y": 7},
        {"part": "c36_win_starchart_stained_2w", "x": 14, "y": 7},

        # --- Plane 2 (Middle `10w` Royal-Marble & Slate High Council Hall, `x=3..12, y=0..9`, baseline `y=9`) ---
        *_flat_parapet_deck(3, 1, 10, 2, marble_tiles),
        {"part": "c36_finial_cerulean_crystal_2x2", "x": 3, "y": 0},
        {"part": "c57_dome_brass_astrolabe_4x3", "x": 6, "y": 0},
        {"part": "c36_finial_cerulean_crystal_2x2", "x": 11, "y": 0},

        # Solid stone backing (`x=3..12`) so zero quoin transparency leak
        *_wall_span(3, 4, 10, "ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_r"),
        *_wall_span(3, 5, 10, "ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_r"),
        *_wall_span(3, 5, 10, "rm_wall_marble2f_l", ["rm_wall_marble2f_mA"], "rm_wall_marble2f_r"),
        # Circular rose oculus at `x=7, y=5` cleanly above `y=7` portico entablature!
        {"part": "c36_win_starchart_stained_2w", "x": 3, "y": 5},
        {"part": "c20_banner_royal_1x2", "x": 6, "y": 5},
        {"part": "rm_win_rose_oculus_2w", "x": 7, "y": 5},
        {"part": "c20_banner_royal_1x2", "x": 9, "y": 5},
        {"part": "c36_win_starchart_stained_2w", "x": 11, "y": 5},

        *_band_span(3, 7, 10, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_band_span(3, 7, 10, "rm_band_l", ["rm_band_m"], "rm_band_r"),
        *_wall_span(3, 8, 10, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        *_wall_span(3, 8, 10, "rm_wall_rustic1f_l", ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"], "rm_wall_rustic1f_r"),
        {"part": "c17_addon_marble_statue_1x2", "x": 3, "y": 8},
        {"part": "c17_addon_marble_statue_1x2", "x": 12, "y": 8},

        # AO seams framing Plane 3 Colonnade (`x=5..10`)
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 11, "y": 8},

        # --- Plane 3 (+1 Tile Forward `6w` Grand High-Arcanum Colonnade, `x=5..10, y=7..10`, baseline `y=10`!) ---
        {"part": "ge_portico_canopy_l", "x": 5, "y": 7},
        {"part": "ge_portico_canopy_m", "x": 6, "y": 7},
        {"part": "ge_portico_canopy_m", "x": 7, "y": 7},
        {"part": "ge_portico_canopy_m", "x": 8, "y": 7},
        {"part": "ge_portico_canopy_m", "x": 9, "y": 7},
        {"part": "ge_portico_canopy_r", "x": 10, "y": 7},
        {"part": "c36_addon_rune_lintel_2x1", "x": 7, "y": 7},

        *[{"part": "ge_portico_recess_1x2", "x": cx, "y": 9} for cx in range(5, 11)],
        {"part": "ge_portico_col_1x2", "x": 5, "y": 9},
        {"part": "ge_portico_col_1x2", "x": 6, "y": 9},
        {"part": "cavity_double_2x2", "x": 7, "y": 9},
        {"part": "ge_portico_col_1x2", "x": 9, "y": 9},
        {"part": "ge_portico_col_1x2", "x": 10, "y": 9},
        {"part": "c57_sign_floating_grimoire_1x2", "x": 9, "y": 8},
    ]
    buildings.append({
        "id": "c57_grand_high_arcanum_collegium",
        "name": "대마도 최고 학림원 총본산",
        "enName": "Grand High-Arcanum Collegium",
        "description": "황동 아스트롤라베 대돔과 쌍수정 피니얼, 좌우 지맥 오벨리스크 익랑, 4열주 대리석 콜로네이드가 3단 볼록 매스로 위용을 드러내는 대마법 최고 학림원.",
        "cat": "town",
        "interior": ["great_hall", "classroom", "library", "study"],
        "tags": _tags("최고학림원", "대마법대학", "아르카눔", "마법평의회", "총본산", "high-arcanum", "arcane-collegium", "grand-college"),
        "width": 16,
        "height": 11,
        "stamps": b20_stamps,
        "doorEvents": [
            {
                "x": 7, "y": 9, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    return buildings


def _audit_anti_prosecutor_laws(buildings: list[dict[str, Any]], lib: UnifiedPartLibrary) -> None:
    """Enforce zero interior vertical voids, valid stepped baselines, valid doors, and exact 20 specs."""
    assert len(buildings) == 20, f"Expected 20 buildings, got {len(buildings)}"
    allowed_interiors = {
        "study",
        "library",
        "apothecary",
        "workshop",
        "shop",
        "classroom",
        "great_hall",
        "house",
    }
    seen_ids: set[str] = set()
    for b in buildings:
        bid = b["id"]
        assert bid.startswith("c57_") and bid not in seen_ids, f"Invalid/duplicate id: {bid}"
        seen_ids.add(bid)
        assert b["cat"] == "town", f"{bid}: cat must be town"
        assert set(b["interior"]).issubset(allowed_interiors) and b["interior"], f"{bid}: bad interior {b['interior']}"

        tw, th = int(b["width"]), int(b["height"])
        expanded: list[dict[str, Any]] = []
        for op in b["stamps"]:
            expanded.extend(_expand_macro(op))

        struct_grid = [[False] * tw for _ in range(th)]
        seen_openings = [[""] * tw for _ in range(th)]
        for st in expanded:
            pid = str(st["part"])
            sx, sy = int(st["x"]), int(st["y"])
            role = lib.part_roles[pid]
            cells = lib.part_cells[pid]
            for dy, rcells in enumerate(cells):
                gy = sy + dy
                if 0 <= gy < th:
                    for dx, entry in enumerate(rcells):
                        gx = sx + dx
                        if 0 <= gx < tw and entry is not None:
                            if role in ("window", "door_cavity"):
                                seen_openings[gy][gx] = pid
                            elif role == "structural":
                                struct_grid[gy][gx] = True
                                if entry[1] and seen_openings[gy][gx]:
                                    raise AssertionError(
                                        f"{bid}: structural '{pid}' at ({gx},{gy}) overwrites opening '{seen_openings[gy][gx]}'"
                                    )

        max_bot = -1
        for gx in range(tw):
            ys = [gy for gy in range(th) if struct_grid[gy][gx]]
            assert ys, f"{bid}: empty structural column x={gx}"
            expected = list(range(ys[0], ys[-1] + 1))
            assert ys == expected, f"{bid}: vertical structural gap/void in column x={gx}: {ys}"
            max_bot = max(max_bot, ys[-1])
        assert max_bot == th - 1, f"{bid}: no mass reaches bottom row th-1 ({max_bot} != {th - 1})"

        doors = b.get("doorEvents") or []
        assert doors, f"{bid}: missing doorEvents"
        for d in doors:
            dx, dy, dw, dh = int(d["x"]), int(d["y"]), int(d["w"]), int(d["h"])
            assert dh == 2 and dy + dh <= th and (dy + dh - 1) >= th - 4, f"{bid}: invalid door {d}"
            for cx in range(dx, dx + dw):
                assert struct_grid[dy][cx] and struct_grid[dy + 1][cx], f"{bid}: door floats without wall at ({cx},{dy})"


def main() -> None:
    new_parts = author_c57_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])

    # Explicit semantic roles for C_NO_OPENING_OVERLAP & clean 2-layer compilation
    lib.part_roles["c57_dome_brass_astrolabe_4x3"] = "crown"
    lib.part_roles["c57_addon_leyline_obelisk_2x2"] = "prop_addon"
    lib.part_roles["c57_sign_floating_grimoire_1x2"] = "prop_addon"
    lib.part_roles["c57_finial_lightning_coil_2x2"] = "crown"
    lib.part_roles["c57_cavity_rune_arch_2x2"] = "door_cavity"
    lib.part_roles["c57_win_alchemical_retort_2w"] = "window"

    for pid, role in [
        ("c36_dome_astral_orrery_4x3", "crown"),
        ("c36_finial_cerulean_crystal_2x2", "crown"),
        ("c36_addon_rune_lintel_2x1", "prop_addon"),
        ("c36_chimney_alembic_hood_2x2", "chimney_topdown"),
        ("c36_addon_golem_plinth_2x2", "prop_addon"),
        ("c36_win_starchart_stained_2w", "window"),
        ("c36_addon_summoning_circle_2x2", "prop_addon"),
        ("c36_addon_spellbook_lectern_2x1", "prop_addon"),
        ("c36_win_crescent_diviner_2w", "window"),
        ("c24_mansard_dormer_2x2", "window"),
        ("c24_mansard_oculus_1x2", "window"),
        ("c24_iron_cresting_2x1", "crown"),
        ("c51_dormer_copper_bullseye_2x2", "window"),
        ("rm_cavity_marble_2x2", "door_cavity"),
        ("c07_clockface_2x2", "prop_addon"),
        ("c33_roof_gilded_dome_3x2", "crown"),
        ("c17_roof_brass_telescope_2x2", "prop_addon"),
        ("c17_roof_orrery_globe_2x2", "prop_addon"),
        ("c17_roof_herb_drying_2x1", "prop_addon"),
        ("c19_roof_temple_brazier_1x2", "crown"),
        ("c14_roof_green_skylight_2x2", "prop_addon"),
        ("c11_roof_skylight_2x1", "prop_addon"),
        ("c12_roof_cargo_hoist_2x2", "prop_addon"),
        ("c15_roof_steam_vent_1x2", "chimney_topdown"),
        ("c16_roof_gear_vent_2x2", "prop_addon"),
        ("c18_roof_signal_mast_2x2", "crown"),
        ("rs_col_paladin_pier", "porch_column"),
        ("ge_portico_col_1x2", "porch_column"),
    ]:
        if pid in lib.part_roles:
            lib.part_roles[pid] = role

    buildings = build_20_arcane_observatory_buildings()
    _audit_anti_prosecutor_laws(buildings, lib)

    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=2,  # #03 Brass Astrolabe Terrace Observatory
    )
    tiers = [
        f"{i + 1:02d}. {b['id']}={b['tier']}({b['width']}x{b['height']}, doors={len(b['doorEvents'])})"
        for i, b in enumerate(pack_doc["buildings"])
    ]
    print(
        f"[{PACK_SLUG}] OK: new_parts={len(new_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}\n  "
        + "\n  ".join(tiers)
    )


if __name__ == "__main__":
    main()
