#!/usr/bin/env python3
"""Category 17 (`cat17_flatroof_scholars_arcane` — 평지붕 학술·천문·연금·온실 10종) Builder.

Built strictly to the `building-gen-v2` spatial-depth & flat-roof art direction (SD1–SD5):
- SD1: Every attached round turret, classical portico, entrance vestibule, courtyard wing,
  and stepped annex is offset ±1~2 tiles in plan depth (`y`) with crisp vertical AO shadow seams.
- SD2: Cohesive roof palettes across stepped volumes + disciplined horizontal/vertical window grids
  with zero opening overlaps (`C_NO_OPENING_OVERLAP == 0`).
- SD3: True 3/4 top-down architectural volume on glass clerestory lanterns (gentle ~5px roof bevel,
  horizontal ridge crest, molded stone curb — zero steep 2D triangle pyramids).
- SD4: Clean stone, marble, lead-slate, copper-patina & timber flat parapet roofs across 10
  dramatically diverse scholarly, astronomical, alchemical, botanical & museum silhouettes.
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

OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100/cat17_flatroof_scholars_arcane"
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# LOCKED 91-COLOR BEODEUL-CITY PALETTE TOKENS (`pv=0`, `av=0`, `#000000=0px`)
# =============================================================================
# Iron & Neutral Stone Greys
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#5a5b62")
I4 = pal_color("#777579")
I5 = pal_color("#797a84")
S_SHD = pal_color("#929391")
S_MRT = pal_color("#929491")
S_MD = pal_color("#a8aaa7")
S_ASH_A = pal_color("#c4c6c3")
S_ASH_B = pal_color("#c5c7c4")
S_LIME = pal_color("#d9d2be")
S_CRM = pal_color("#dee0dd")
S_WHT = pal_color("#f7fdff")

# Warm Plaster / Parchment / Marble Undertones
P_DK = pal_color("#867972")
P_MD = pal_color("#ad9d94")
P_LT0 = pal_color("#c8b5a8")
P_LT1 = pal_color("#e5d4c3")
P_IVR = pal_color("#ebd5c5")
P_PCH = pal_color("#f4ddcc")

# Blues, Indigos & Lavender Glass
B_ABYSS = pal_color("#071528")
B_NAVY = pal_color("#201e45")
B_SLATE = pal_color("#212d42")
B_INDIGO = pal_color("#2e2b66")
B_COBALT = pal_color("#524cb1")
B_ROYAL = pal_color("#5650b5")
B_LAV_A = pal_color("#cbc6e5")
B_LAV_B = pal_color("#ccc7e6")

# Teals & Copper Patina
T_DK = pal_color("#374243")
T_PAT = pal_color("#5b6667")
T_GLASS = pal_color("#3fa2ae")

# Brass, Gold, Bronze & Seasoned Timber
W0 = pal_color("#22150c")
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#653f23")
W4 = pal_color("#744c2a")
BRZ_DK = pal_color("#885a26")
BRZ_MD = pal_color("#ae6930")
BRZ_LT = pal_color("#c97a33")
BRZ_HI = pal_color("#c69250")
G_GOLD = pal_color("#fbc10d")
G_PALE = pal_color("#f0df97")

# Botanical Greens & Alchemical Crimsons
GR_DK = pal_color("#3f723e")
GR_MD = pal_color("#618c3b")
GR_HERB = pal_color("#729c44")
GR_LEAF = pal_color("#84ab52")
GR_HI = pal_color("#8bb14e")

R_PLUM = pal_color("#4d2338")
R_BURG = pal_color("#5f2b45")
R_DK = pal_color("#6b2c2b")
R_CRIM = pal_color("#8a3837")
R_ROSE = pal_color("#c4b1b1")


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

    def to_opaque_image(self) -> Image.Image:
        assert bool((self.arr[:, :, 3] == 255).all()), "Flat roof slab tile must be 100% opaque"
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
# PART A — AUTHOR 9 NEW SCHOLARLY & ARCANE FLAT-ROOF PARTS (`c17_*`)
# =============================================================================


def _build_slab_marble(*, variant_b: bool) -> Image.Image:
    """`1x1` (`16x16`) Cohesive pale Carrara/ivory marble flat roof paving slabs (`check_dark0=True`)."""
    cv = GridCanvas(1, 1)
    cv.rect(0, 0, 15, 7, S_CRM if not variant_b else S_WHT)
    cv.rect(0, 8, 15, 15, P_IVR if not variant_b else S_CRM)

    # Subtle veined Carrara tone blocks
    if not variant_b:
        cv.rect(1, 1, 9, 6, S_WHT)
        cv.rect(11, 1, 15, 6, S_CRM)
        cv.rect(0, 9, 4, 14, S_CRM)
        cv.rect(6, 9, 14, 14, S_LIME)
        # Delicate diagonal marble vein whispers
        for vx, vy in ((3, 2), (4, 3), (5, 3), (12, 4), (13, 5), (8, 11), (9, 12), (10, 12)):
            cv.px(vx, vy, S_ASH_A)
        jx_top, jx_bot = 10, 5
    else:
        cv.rect(0, 1, 5, 6, S_CRM)
        cv.rect(7, 1, 14, 6, S_WHT)
        cv.rect(1, 9, 11, 14, S_CRM)
        cv.rect(13, 9, 15, 14, P_IVR)
        for vx, vy in ((9, 2), (10, 3), (11, 4), (3, 10), (4, 11), (5, 11)):
            cv.px(vx, vy, S_ASH_B)
        jx_top, jx_bot = 6, 12

    # Crisp dressed-marble mortar & sunlit bevel seams
    cv.hline(0, 15, 0, S_WHT)
    cv.hline(0, 15, 7, S_MD)
    cv.hline(0, 15, 8, S_WHT)
    cv.hline(0, 15, 15, S_MD)
    cv.vline(jx_top, 0, 7, S_MD)
    cv.vline((jx_top + 1) % 16, 1, 6, S_WHT)
    cv.vline(jx_bot, 8, 15, S_MD)
    cv.vline((jx_bot + 1) % 16, 9, 14, S_WHT)
    return cv.to_opaque_image()


def _build_roof_brass_telescope_2x2() -> Image.Image:
    """`2x2` (`32x32`) Brass tripod astronomical refractor telescope + star-chart lectern on flat roof."""
    cv = GridCanvas(2, 2)

    # 1. Raised octagonal stone azimuth pad on left (`x=4..19, y=23..29`)
    cv.hline(5, 19, 29, I0)
    cv.rect(5, 24, 18, 28, S_ASH_A)
    cv.hline(6, 17, 23, S_WHT)
    cv.hline(5, 18, 24, S_CRM)
    cv.hline(5, 18, 28, I2)
    cv.vline(5, 24, 28, S_WHT)
    cv.vline(18, 24, 28, I3)
    # Engraved brass azimuth ring on stone pad
    cv.hline(8, 15, 26, BRZ_MD)
    cv.hline(9, 14, 25, G_PALE)

    # 2. Splayed mahogany & brass tripod legs (`y=15..27`) + central equatorial pillar (`x=11..12, y=13..22`)
    for step in range(9):
        # Left leg (11,16) -> (6,26)
        lx = 11 - (step * 5) // 8
        ly = 17 + step
        cv.px(lx, ly, BRZ_HI)
        cv.px(lx + 1, ly, W1)
        # Right leg (12,16) -> (17,26)
        rx = 12 + (step * 5) // 8
        cv.px(rx, ly, W2)
        cv.px(rx - 1, ly, BRZ_MD)
    # Front-center leg
    cv.vline(11, 16, 27, G_PALE)
    cv.vline(12, 16, 27, W0)
    # Brass spreader tray at y=21
    cv.hline(9, 14, 21, G_GOLD)

    # Equatorial mount head & iron counterweight (`x=9..16, y=12..17`)
    cv.rect(10, 13, 13, 16, I1)
    cv.rect(11, 13, 12, 15, G_GOLD)
    # Counterweight rod extending lower-left/right `(13,15) -> (16,18)`
    cv.px(14, 16, I5)
    cv.px(15, 17, I1)
    cv.rect(15, 17, 16, 18, I2)
    cv.px(15, 17, S_ASH_A)

    # 3. Gleaming angled brass refractor telescope barrel (`(18, 17) -> (4, 4)`)
    steps = 22
    for i in range(steps + 1):
        t = i / float(steps)
        bx = 18.0 - t * 13.5
        by = 17.5 - t * 13.0
        half_w = 1.9 if t < 0.76 else 2.5  # Flared objective dew-shield at upper-left tip
        for oy in range(-3, 4):
            for ox in range(-3, 4):
                px_i, py_i = int(round(bx + ox)), int(round(by + oy))
                perp = (px_i - bx) * 0.694 - (py_i - by) * 0.720
                along = (px_i - 18.0) * (-0.720) + (py_i - 17.5) * (-0.694)
                if 0.0 <= along <= 19.0 and abs(perp) <= half_w:
                    if along >= 17.6:
                        col = S_WHT if perp <= 0 else T_GLASS
                    elif abs(perp) >= half_w - 0.65:
                        col = I0 if perp > 0 else W2
                    elif int(round(along)) in (5, 12):
                        col = S_WHT if perp < 0 else G_GOLD
                    elif perp < -0.4:
                        col = G_PALE
                    elif perp < 0.5:
                        col = G_GOLD
                    else:
                        col = BRZ_MD if perp < 1.2 else BRZ_DK
                    cv.px(px_i, py_i, col)

    # Brass eyepiece at `(19, 18)` + parallel finder scope on top of barrel
    cv.rect(18, 17, 19, 18, I0)
    cv.px(19, 18, G_PALE)
    for fs in range(5):
        cv.px(13 - fs, 10 - fs, G_PALE)
        cv.px(14 - fs, 10 - fs, BRZ_DK)

    # 4. Carved Oak Star-Chart Lectern & Glowing Brass Reading Lamp on Right (`x=20..29, y=13..28`)
    cv.hline(21, 29, 29, I0)
    cv.vline(29, 17, 29, I0)
    # Lectern pedestal & base (`x=22..27, y=20..28`)
    cv.rect(23, 20, 26, 27, W2)
    cv.vline(24, 20, 27, BRZ_HI)
    cv.vline(25, 20, 27, W3)
    cv.rect(21, 27, 28, 28, W1)
    cv.hline(21, 27, 27, BRZ_MD)
    # Slanted oak desk & cobalt/parchment celestial star chart (`x=20..29, y=14..20`)
    cv.rect(20, 14, 29, 20, W1)
    cv.hline(20, 29, 14, BRZ_HI)
    cv.hline(20, 29, 20, G_GOLD)
    # Open cobalt star-map folio (`x=21..28, y=15..19`)
    cv.rect(21, 15, 24, 19, B_INDIGO)
    cv.rect(25, 15, 28, 19, P_PCH)
    # Constellation stars & geometric compass lines on folio
    cv.px(22, 16, S_WHT)
    cv.px(23, 18, G_PALE)
    cv.px(24, 17, T_GLASS)
    cv.px(26, 16, B_COBALT)
    cv.px(27, 17, R_CRIM)
    cv.px(26, 18, BRZ_DK)
    # Tiny brass astrolabe / oil lamp perched on lectern corner (`x=27..28, y=12..13`)
    cv.px(27, 12, S_WHT)
    cv.px(27, 13, G_GOLD)
    cv.px(28, 13, BRZ_MD)

    return cv.to_overlay_image("c17_roof_brass_telescope_2x2")


def _build_roof_orrery_globe_2x2() -> Image.Image:
    """`2x2` (`32x32`) Gilded armillary sphere / brass astrolabe crowning a flat scholar parapet roof."""
    cv = GridCanvas(2, 2)

    # 1. Stepped octagonal pale-ashlar & bronze pedestal plinth (`x=6..25, y=21..29`)
    cv.hline(7, 26, 29, I0)
    cv.vline(26, 23, 29, I0)
    # Lower plinth step (`x=6..25, y=26..28`)
    cv.rect(6, 26, 25, 28, S_ASH_A)
    cv.hline(6, 25, 26, S_WHT)
    cv.hline(6, 25, 28, I2)
    # Sculpted pedestal die with recessed cobalt/gold zodiac relief (`x=8..23, y=21..25`)
    cv.rect(8, 21, 23, 25, S_CRM)
    cv.hline(8, 23, 21, S_WHT)
    cv.vline(8, 21, 25, S_WHT)
    cv.vline(23, 21, 25, I3)
    cv.rect(11, 22, 20, 24, B_INDIGO)
    cv.hline(12, 19, 23, G_GOLD)
    cv.px(15, 22, G_PALE)
    cv.px(16, 24, G_PALE)

    # Cradle yoke supporting the sphere (`x=11..20, y=18..20`)
    cv.vline(15, 19, 21, G_GOLD)
    cv.vline(16, 19, 21, BRZ_DK)
    cv.hline(11, 20, 19, BRZ_MD)
    cv.px(10, 18, G_PALE)
    cv.px(21, 18, BRZ_DK)

    # 2. Intersecting 3D Brass Meridian, Horizon & Ecliptic Armillary Rings (`cx=15.5, cy=11.5`)
    cx, cy = 15.5, 11.5
    # Back meridian & shadow ring first for crisp 3D depth
    for deg in range(0, 360, 4):
        rad = math.radians(deg)
        # Outer meridian circle (rx=8.5, ry=8.0)
        mx = int(round(cx + 8.5 * math.cos(rad)))
        my = int(round(cy + 8.0 * math.sin(rad)))
        is_lit = (math.cos(rad) + math.sin(rad)) < 0.2
        cv.px(mx, my, G_PALE if (math.cos(rad) < -0.3 and math.sin(rad) < 0.2) else (G_GOLD if is_lit else BRZ_DK))
        if math.sin(rad) > 0.35:
            cv.px(mx, my + 1, I0)  # Crisp lower rim outline for contrast on pale stone roofs

    # Tilted ecliptic zodiac band (`rx=9.2, ry=3.6`, tilted -22 deg)
    tilt = math.radians(-22)
    for deg in range(0, 360, 4):
        rad = math.radians(deg)
        ex0 = 9.2 * math.cos(rad)
        ey0 = 3.6 * math.sin(rad)
        ex = int(round(cx + ex0 * math.cos(tilt) - ey0 * math.sin(tilt)))
        ey = int(round(cy + ex0 * math.sin(tilt) + ey0 * math.cos(tilt)))
        front = math.sin(rad) >= 0
        if front:
            cv.px(ex, ey, G_PALE if ex < 15 else G_GOLD)
            cv.px(ex, ey + 1, W1)
        else:
            cv.px(ex, ey, BRZ_MD)

    # Inner colure ellipse (`rx=4.5, ry=7.8`)
    for deg in range(0, 360, 6):
        rad = math.radians(deg)
        ix = int(round(cx + 4.5 * math.cos(rad)))
        iy = int(round(cy + 7.8 * math.sin(rad)))
        cv.px(ix, iy, G_GOLD if math.cos(rad) < 0 else BRZ_DK)

    # 3. Diagonal Celestial Polar Axis Arrow (`(9, 17) -> (22, 4)`) + Finial Star Tip
    for s in range(13):
        cv.px(9 + s, 17 - s, G_PALE if s > 6 else BRZ_HI)
    # North celestial arrow pointer at `(22, 4)`
    cv.px(23, 3, S_WHT)
    cv.px(22, 3, G_PALE)
    cv.px(23, 4, G_GOLD)
    cv.px(21, 4, G_GOLD)

    # 4. Glowing Central Sun Orb (`x=14..17, y=10..13`) + Orbiting Azure Earth & Silver Moon
    cv.rect(14, 10, 17, 13, G_GOLD)
    cv.rect(14, 10, 15, 11, S_WHT)
    cv.px(16, 10, G_PALE)
    cv.px(14, 12, G_PALE)
    cv.px(17, 13, BRZ_LT)
    # Orbiting azure-teal planetary bead at `(10, 11)` & silver moon at `(20, 9)`
    cv.rect(10, 10, 11, 11, T_GLASS)
    cv.px(10, 10, S_WHT)
    cv.px(20, 9, B_LAV_A)

    return cv.to_overlay_image("c17_roof_orrery_globe_2x2")


def _build_roof_herb_drying_2x1() -> Image.Image:
    """`2x1` (`32x16`) Neat wooden rooftop herb-drying flat trays with green sage & lavender sprigs."""
    cv = GridCanvas(2, 1)

    # Two distinct slatted cedar drying racks side by side: Left (`x=2..14, y=2..13`), Right (`x=17..29, y=2..13`)
    for rx0, is_lavender in ((2, False), (17, True)):
        rx1 = rx0 + 12
        # Rooftop drop shadow & corner trestle legs (`y=13..14`)
        cv.hline(rx0 + 1, rx1 + 1, 14, I0)
        cv.vline(rx1 + 1, 4, 14, I0)
        cv.px(rx0, 13, W0)
        cv.px(rx1, 13, W0)

        # Seasoned cedar tray frame (`y=2..12`)
        cv.rect(rx0, 2, rx1, 12, W1)
        cv.hline(rx0, rx1, 2, BRZ_HI)
        cv.vline(rx0, 2, 12, G_PALE)
        cv.hline(rx0, rx1, 12, W2)
        cv.vline(rx1, 2, 12, W3)

        # Woven slatted linen/bamboo drying screen interior (`x=rx0+1..rx1-1, y=3..11`)
        for sy in range(3, 12):
            for sx in range(rx0 + 1, rx1):
                cv.px(sx, sy, P_LT1 if (sx + sy) % 2 == 0 else P_LT0)

        if not is_lavender:
            # Tray 1: Neat tied bunches of green medicinal sage, rosemary & golden chamomile (`y=4..10`)
            for bx in (rx0 + 2, rx0 + 6, rx0 + 9):
                # Stems tied at bottom `y=9..10` with hemp twine
                cv.px(bx + 1, 10, BRZ_HI)
                cv.px(bx + 1, 9, GR_DK)
                # Leafy green herb sprigs (`y=4..8`)
                cv.rect(bx, 5, bx + 2, 8, GR_HERB)
                cv.px(bx, 4, GR_HI)
                cv.px(bx + 1, 5, GR_HI)
                cv.px(bx + 2, 6, GR_MD)
                cv.px(bx + 2, 8, GR_DK)
            # Golden chamomile blossoms in middle bunch
            cv.px(rx0 + 6, 4, S_WHT)
            cv.px(rx0 + 7, 4, G_GOLD)
            cv.px(rx0 + 7, 6, G_PALE)
        else:
            # Tray 2: Neat rows of purple arcane lavender spikes & dried crimson rosehips (`y=4..10`)
            for bx in (rx0 + 2, rx0 + 5, rx0 + 8):
                cv.px(bx + 1, 10, GR_MD)
                cv.px(bx + 1, 9, GR_DK)
                cv.px(bx, 8, GR_HERB)
                # Fragrant violet/indigo lavender flower spikes (`y=4..7`)
                cv.px(bx, 4, B_LAV_A)
                cv.px(bx + 1, 4, B_ROYAL)
                cv.px(bx, 5, B_ROYAL)
                cv.px(bx + 1, 5, B_LAV_B)
                cv.px(bx, 6, B_COBALT)
                cv.px(bx + 1, 6, B_INDIGO)
                cv.px(bx + 1, 7, GR_HERB)
            # Dried crimson alchemist rosehips along right edge (`x=rx0+10..11`)
            cv.px(rx0 + 10, 5, R_CRIM)
            cv.px(rx0 + 11, 6, R_DK)
            cv.px(rx0 + 10, 8, R_CRIM)
            cv.px(rx0 + 11, 9, GR_DK)

    return cv.to_overlay_image("c17_roof_herb_drying_2x1")


def _build_roof_glass_lantern_3x2() -> Image.Image:
    """`3x2` (`48x32`) True 3/4 flat-roof glass botanical clerestory lantern box with iron mullions (SD3!)."""
    cv = GridCanvas(3, 2)

    # Keep outer ring (`x=0..2`, `x=45..47`, `y=0..2`, `y=30..31`) transparent so all 6 cells stay overlay!
    # 1. Crisp 1px rooftop cast shadow (`x=4..45, y=29` + right edge `x=45, y=13..29`)
    cv.hline(4, 45, 29, I0)
    cv.vline(45, 13, 29, I0)

    # 2. Molded pale-limestone & lead flashing curb (`x=3..44, y=25..28`)
    cv.rect(3, 25, 44, 28, S_ASH_A)
    cv.hline(3, 44, 25, S_WHT)
    cv.hline(3, 44, 26, S_CRM)
    cv.hline(3, 44, 28, I2)
    cv.vline(3, 25, 28, S_WHT)
    cv.vline(44, 25, 28, I2)

    # 3. Vertical 3/4 Wrought-Iron & Glazed Clerestory Box (`x=4..43, y=13..24`)
    cv.rect(4, 13, 43, 24, I1)
    cv.hline(4, 43, 13, I0)  # Crisp eave soffit shadow under glass roof overhang
    # Structural iron corner & bay mullions (`x=4..5`, `14`, `23..24`, `33`, `42..43`)
    for mx in (4, 14, 23, 24, 33, 42):
        cv.vline(mx, 14, 24, I5 if mx in (4, 23) else I2)
    cv.vline(5, 14, 24, I1)
    cv.vline(43, 14, 24, I0)

    # Four glazed botanical clerestory bays: `(6..13)`, `(15..22)`, `(25..32)`, `(34..41)`
    bays = [(6, 13), (15, 22), (25, 32), (34, 41)]
    for b_idx, (bx0, bx1) in enumerate(bays):
        for y in range(14, 25):
            for x in range(bx0, bx1 + 1):
                if y == 17:
                    col = I2  # Horizontal iron transom bar
                elif y >= 21:
                    # Lush botanical fern/herb crowns & warm conservatory glow visible inside lower glass
                    lx = x - bx0
                    if lx in (2, 3, 5, 6) and y >= 22:
                        col = GR_HI if (x + y) % 2 == 0 else GR_HERB
                    elif lx == 4 and y == 21:
                        col = B_LAV_A if b_idx % 2 == 1 else G_GOLD
                    elif lx in (1, 6) and y == 24:
                        col = BRZ_MD  # Terracotta pot rims
                    else:
                        col = GR_DK if y == 24 else T_DK
                else:
                    # Cool sky & teal glass with diagonal white/lavender specular sheen
                    diag = (x - bx0) + (y - 14)
                    if diag in (2, 3):
                        col = S_WHT if diag == 2 else B_LAV_A
                    elif diag == 6:
                        col = T_GLASS
                    else:
                        col = B_COBALT if y <= 16 else (T_GLASS if x < 24 else B_SLATE)
                cv.px(x, y, col)

    # 4. Gentle 3/4 Hipped Glass Roof (`y=4..12`, gentle 6px bevel `x=3..44` -> `x=9..38`, SD3!)
    for y in range(4, 13):
        # Gentle 6px bevel over 8 rows (NEVER a steep 2D triangle pyramid!)
        inset = ((12 - y) * 6) // 8
        xl, xr = 3 + inset, 44 - inset
        for x in range(xl, xr + 1):
            if y == 12:
                col = S_CRM if x < 26 else S_MD  # Crisp metal eave drip cornice
            elif x == xl or x == xr:
                col = I5 if x == xl else I0
            elif x in (xl + 1, xr - 1):
                col = B_LAV_A if x == xl + 1 else I1
            elif x in (14, 23, 24, 33):
                # Iron roof rafters aligned strictly with vertical clerestory mullions below!
                col = I5 if x in (14, 23) else I1
            else:
                # 3/4 top-down glazed roof panes catching bright sky reflection
                shimmer = (x + y * 2) % 9
                if y <= 6:
                    col = S_WHT if shimmer == 0 else (B_LAV_A if x < 30 else T_GLASS)
                elif shimmer in (0, 1):
                    col = S_WHT if shimmer == 0 else B_LAV_B
                elif x < 24:
                    col = T_GLASS if (x + y) % 2 == 0 else B_COBALT
                else:
                    col = B_COBALT if (x + y) % 2 == 0 else B_INDIGO
            cv.px(x, y, col)

    # 5. Horizontal Gilded Brass Ventilation Ridge Crest (`x=9..38, y=3..4`)
    cv.hline(9, 38, 4, G_GOLD)
    cv.hline(10, 37, 3, G_PALE)
    for fx in (10, 23, 24, 37):
        cv.px(fx, 3, S_WHT if fx <= 23 else G_GOLD)

    return cv.to_overlay_image("c17_roof_glass_lantern_3x2")


def _build_sign_compass_map_1x1() -> Image.Image:
    """`1x1` (`16x16`) Hanging cartographer compass-rose & sea/world chart sign."""
    cv = GridCanvas(1, 1)

    # Wrought-iron wall bracket (`x=1..14, y=1..6`) + golden finial
    cv.vline(1, 1, 6, I0)
    for x in range(1, 14):
        cv.px(x, 2, I0 if x % 2 == 0 else I2)
    cv.px(14, 2, G_GOLD)
    cv.px(5, 3, BRZ_HI)
    cv.px(11, 3, BRZ_HI)

    # Brass-trimmed parchment & azure cartographer sign board (`x=3..13, y=4..14`)
    for y in range(4, 15):
        x0, x1 = (4, 12) if y in (4, 14) else (3, 13)
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (4, 14):
                col = I0 if (x == x1 or y == 14) else BRZ_MD
            else:
                # Parchment continent on upper-left, azure sea on lower-right
                col = P_PCH if (x + y < 17) else (T_GLASS if (x + y == 17) else B_INDIGO)
            cv.px(x, y, col)

    # Crisp 8-point gilded & crimson compass rose centered at `(8, 9)`
    cv.px(8, 9, S_WHT)
    # Cardinal N/S/E/W points
    cv.px(8, 5, R_CRIM)  # North red needle tip
    cv.px(8, 6, R_CRIM)
    cv.px(8, 7, G_PALE)
    cv.px(8, 8, G_GOLD)
    cv.px(8, 10, G_GOLD)
    cv.px(8, 11, BRZ_LT)
    cv.px(8, 12, G_PALE)
    for dx in (5, 6, 7):
        cv.px(dx, 9, G_PALE if dx <= 6 else G_GOLD)
    for dx in (9, 10, 11):
        cv.px(dx, 9, G_GOLD if dx == 9 else BRZ_LT)
    # Diagonal ordinal rays
    for ox, oy in ((6, 7), (10, 7), (6, 11), (10, 11)):
        cv.px(ox, oy, BRZ_HI)

    return cv.to_overlay_image("c17_sign_compass_map_1x1")


def _build_sign_owl_book_1x1() -> Image.Image:
    """`1x1` (`16x16`) Hanging scholar/museum owl & open tome emblem."""
    cv = GridCanvas(1, 1)

    # Wrought-iron scroll bracket (`x=1..14, y=1..6`)
    cv.vline(1, 1, 6, I0)
    for x in range(1, 14):
        cv.px(x, 2, I0 if x % 2 == 0 else I2)
    cv.px(14, 2, G_GOLD)
    cv.px(5, 3, G_PALE)
    cv.px(11, 3, G_PALE)

    # Royal burgundy & brass shield (`x=3..13, y=4..14`)
    for y in range(4, 15):
        x0, x1 = (4, 12) if y in (4, 13) else ((5, 11) if y == 14 else (3, 13))
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (4, 14):
                col = W0 if (x == x1 or y == 14) else G_GOLD
            else:
                col = R_BURG if (x + y) % 2 == 0 else R_PLUM
            cv.px(x, y, col)

    # Perched ivory & gold scholarly owl (`x=6..10, y=5..10`)
    cv.px(6, 5, G_PALE)   # Left ear tuft
    cv.px(10, 5, G_GOLD)  # Right ear tuft
    cv.hline(6, 10, 6, P_IVR)
    # Owl eyes + golden beak (`y=7`)
    cv.px(6, 7, S_WHT)
    cv.px(7, 7, G_GOLD)
    cv.px(8, 7, BRZ_LT)
    cv.px(9, 7, G_GOLD)
    cv.px(10, 7, P_LT0)
    # Sculpted owl breast & folded wing (`y=8..10`)
    cv.hline(6, 10, 8, P_PCH)
    cv.px(10, 8, P_MD)
    cv.hline(6, 10, 9, P_LT1)
    cv.px(9, 9, P_MD)
    cv.px(7, 10, G_GOLD)
    cv.px(9, 10, G_GOLD)

    # Open white-paged tome beneath owl's talons (`x=5..11, y=11..13`)
    cv.hline(5, 7, 11, S_WHT)
    cv.px(8, 11, R_CRIM)
    cv.hline(9, 11, 11, S_CRM)
    cv.hline(5, 7, 12, P_IVR)
    cv.px(8, 12, G_GOLD)
    cv.hline(9, 11, 12, S_ASH_A)
    cv.hline(5, 11, 13, BRZ_HI)

    return cv.to_overlay_image("c17_sign_owl_book_1x1")


def _build_addon_marble_statue_1x2() -> Image.Image:
    """`1x2` (`16x32`) Carved classical white-marble scholar/muse statue on fluted plinth."""
    cv = GridCanvas(1, 2)

    # Sculpted dark-slate 1px relief outline & drop shadow so white marble pops against royal-marble walls!
    cv.rect(2, 18, 13, 30, I1)
    cv.hline(3, 13, 30, I0)
    cv.vline(13, 19, 30, I0)

    # 1. Classical Fluted Marble Pedestal Plinth (`x=3..12, y=19..29`)
    cv.rect(3, 27, 12, 29, S_ASH_A)
    cv.hline(3, 11, 27, S_WHT)
    cv.hline(3, 12, 29, I3)
    # Fluted die (`x=4..11, y=21..26`) with gilded bronze laurel emblem
    cv.rect(3, 21, 3, 26, I2)
    cv.rect(12, 21, 12, 26, I1)
    cv.rect(4, 21, 11, 26, S_CRM)
    cv.vline(4, 21, 26, S_WHT)
    cv.vline(6, 22, 25, S_MD)
    cv.vline(9, 22, 25, S_MD)
    cv.vline(11, 21, 26, S_SHD)
    cv.rect(7, 23, 8, 24, G_GOLD)
    cv.px(7, 23, G_PALE)
    # Pedestal cornice cap (`x=3..12, y=19..20`)
    cv.hline(3, 11, 19, S_WHT)
    cv.px(12, 19, S_ASH_A)
    cv.hline(3, 12, 20, S_MD)

    # 2. Sculpted Classical Draped Scholar / Muse Figure (`x=4..11, y=2..18`) with crisp relief contour
    cv.rect(4, 11, 11, 18, I1)
    for y in range(11, 19):
        for x in range(5, 11):
            if x == 5:
                col = S_WHT
            elif x in (6, 8):
                col = S_CRM if y % 2 == 0 else S_WHT
            elif x == 7:
                col = S_ASH_A  # Sculpted vertical drapery fold
            elif x == 9:
                col = S_ASH_B if y < 15 else S_MD
            else:
                col = S_SHD
            cv.px(x, y, col)
    cv.vline(11, 11, 18, I1)

    # Torso & draped shoulder (`x=3..12, y=6..11`)
    cv.rect(3, 7, 11, 11, I1)
    cv.rect(5, 7, 10, 10, S_CRM)
    cv.vline(4, 8, 11, S_WHT)   # Raised left arm cradling scroll
    cv.vline(5, 7, 10, S_WHT)
    cv.vline(10, 7, 11, S_MD)
    cv.vline(11, 7, 11, I1)
    # Gilded scroll / celestial orb held at chest/hand (`x=4..6, y=9..10` & `x=9..10, y=8..9`)
    cv.px(4, 9, G_PALE)
    cv.px(5, 10, G_GOLD)
    cv.rect(9, 8, 10, 9, G_GOLD)
    cv.px(9, 8, S_WHT)

    # Classical sculpted head & golden laurel wreath (`x=5..10, y=1..6`)
    cv.rect(5, 2, 10, 6, I1)
    cv.hline(6, 9, 1, I2)
    cv.rect(6, 3, 9, 5, S_CRM)
    cv.vline(6, 3, 5, S_WHT)
    cv.px(7, 2, S_WHT)
    cv.px(8, 2, S_CRM)
    cv.px(6, 3, G_PALE)   # Laurel crown highlight
    cv.px(7, 3, G_GOLD)
    cv.px(8, 3, BRZ_HI)
    cv.px(9, 4, S_MD)
    cv.hline(7, 8, 6, S_ASH_A)  # Neck

    return cv.to_overlay_image("c17_addon_marble_statue_1x2")


def author_c17_parts() -> list[Path]:
    """Author and verify all 9 new `c17_*` parts under locked Beodeul 91-color rules."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    saved = [
        save_verified_part(_build_roof_brass_telescope_2x2(), PARTS_DIR / "c17_roof_brass_telescope_2x2.png"),
        save_verified_part(_build_roof_orrery_globe_2x2(), PARTS_DIR / "c17_roof_orrery_globe_2x2.png"),
        save_verified_part(_build_roof_herb_drying_2x1(), PARTS_DIR / "c17_roof_herb_drying_2x1.png"),
        save_verified_part(_build_roof_glass_lantern_3x2(), PARTS_DIR / "c17_roof_glass_lantern_3x2.png"),
        save_verified_part(_build_sign_compass_map_1x1(), PARTS_DIR / "c17_sign_compass_map_1x1.png"),
        save_verified_part(_build_sign_owl_book_1x1(), PARTS_DIR / "c17_sign_owl_book_1x1.png"),
        save_verified_part(_build_addon_marble_statue_1x2(), PARTS_DIR / "c17_addon_marble_statue_1x2.png"),
        save_verified_part(_build_slab_marble(variant_b=False), PARTS_DIR / "c17_slab_marble_a.png", check_dark0=True),
        save_verified_part(_build_slab_marble(variant_b=True), PARTS_DIR / "c17_slab_marble_b.png", check_dark0=True),
    ]
    return saved


# =============================================================================
# PART B — ASSEMBLE 10 GENUINELY DIVERSE FLAT-ROOF SCHOLARLY & ARCANE BUILDINGS
# =============================================================================

MANDATORY_TAGS = [
    "평지붕",
    "단차",
    "flatroof",
    "flat-roof",
    "학술",
    "마법",
    "버들항",
    "파라펫",
    "stepped-roof",
    "scholar",
    "arcane",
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


def _terra_eave_span(x0: int, y: int, w: int, *, right_cap: bool = True) -> list[dict[str, Any]]:
    end_mid = x0 + w - 1 if right_cap else x0 + w
    out = [
        {"part": "rd_skirt_eave_mA" if (cx - x0) % 2 == 0 else "rd_skirt_eave_mB", "x": cx, "y": y}
        for cx in range(x0, end_mid)
    ]
    if right_cap:
        out.append({"part": "rd_skirt_eave_r", "x": x0 + w - 1, "y": y})
    return out


def _wall_span(x: int, y: int, w: int, left: str, mids: list[str], right: str) -> list[dict[str, Any]]:
    return [{"macro": "wall_span", "x": x, "y": y, "w": w, "left": left, "mids": mids, "right": right}]


def _band_span(x: int, y: int, w: int, left: str, mids: list[str], right: str) -> list[dict[str, Any]]:
    return [{"macro": "band_span", "x": x, "y": y, "w": w, "left": left, "mids": mids, "right": right}]


def build_10_scholarly_flatroof_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    stone_tiles = ["c11_slab_stone_a", "c11_slab_stone_b"]
    slate_tiles = ["c11_slab_slate_a", "c11_slab_slate_b"]
    copper_tiles = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    timber_tiles = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]
    marble_tiles = ["c17_slab_marble_a", "c17_slab_marble_b"]

    # =========================================================================
    # 1. `c17_stargazing_terrace_house` — 평지붕 천체 관측 테라스 연구소 (12x9, large)
    #    Forward Left 8w Ashlar Flat-Roof Stargazing Manor (`x=0..7`, baseline `y=8`)
    #    topped with `c17_roof_brass_telescope_2x2` + Recessed Right 4w Taller
    #    Indigo-Slate Study Wing (`x=8..11`, baseline `y=7` = -1 tile recessed!)
    # =========================================================================
    b1_stamps: list[dict[str, Any]] = [
        # Recessed Right Taller Slate-Gable Study Wing (`x=8..11, y=0..7`, tucked at `x=7`)
        {"part": "sl_gable_valley_4w", "x": 8, "y": 0},
        {"part": "sl_gable_slope_4w", "x": 8, "y": 2},
        {"part": "sl_gable_front_4w", "x": 8, "y": 3},
        *_band_span(7, 5, 5, "ge_band_stone_m", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_wall_span(7, 6, 5, "ge_wall_plinth_m", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
        {"part": "c05_win_arcane_stained_2w", "x": 9, "y": 6},

        # Forward Left Clean Stone-Slab Flat-Roof Stargazing Manor (`x=0..7, y=2..8`, baseline `y=8`)
        *_flat_parapet_deck(0, 2, 8, 3, stone_tiles),
        {"part": "c11_roof_chimney_flat_1x2", "x": 1, "y": 1},
        {"part": "c17_roof_brass_telescope_2x2", "x": 3, "y": 2},
        {"part": "c11_roof_hatch_1x1", "x": 6, "y": 4},
        *_slate_eave_span(0, 6, 8, right_cap=True),
        *_wall_span(0, 7, 8, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "addon_lantern_lit", "x": 1, "y": 7},
        {"part": "cavity_arch_2x2", "x": 2, "y": 7},
        {"part": "c05_sign_star_wand_1x1", "x": 4, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c17_stargazing_terrace_house",
        "name": "평지붕 천체 관측 테라스 연구소",
        "enName": "Flat-Roof Stargazing Terrace Observatory",
        "description": "정갈한 다듬돌 슬래브 평지붕 위에 황동 굴절 망원경과 성좌 독서대가 설치된 전방 관측 본채와, 한 칸 뒤로 물러선 청회색 슬레이트 박공 서재동이 맞물린 천체 연구소.",
        "cat": "town",
        "interior": ["study"],
        "tags": _tags(
            "천문대", "천체관측소", "관측테라스", "망원경", "별자리연구소", "서재",
            "observatory", "stargazing", "astronomy", "telescope", "study-house",
        ),
        "width": 12,
        "height": 9,
        "stamps": b1_stamps,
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
    # 2. `c17_flatroof_botanical_lab` — 2단 평지붕 약초 온실 연구동 (11x9, large)
    #    2-Tier Stepped Copper-Slate Flat-Roof Conservatory (`x=0..6, y=1..7` +
    #    recessed lower right extraction wing `x=7..10, y=3..7`) topped by true 3/4
    #    `c17_roof_glass_lantern_3x2` + glazed ground bays + +1 tile forward entry (`y=8`)!
    # =========================================================================
    b2_stamps: list[dict[str, Any]] = [
        # Lower Stepped Right Botanical Extraction Flat-Roof Wing (`x=7..10, y=2..7`, baseline `y=7`)
        *_flat_parapet_deck(6, 2, 5, 2, copper_tiles, west_parapet=False, east_parapet=True),
        {"part": "cg_chimney_alchemist_flue", "x": 8, "y": 1},
        *_slate_eave_span(6, 5, 5, right_cap=True),
        *_wall_span(6, 6, 5, "ge_wall_plinth_m", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "c05_greenhouse_wall_2w", "x": 8, "y": 6},

        # Upper Left Main Conservatory Flat-Roof Lab (`x=0..6, y=1..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 1, 7, 3, copper_tiles),
        {"part": "c17_roof_glass_lantern_3x2", "x": 2, "y": 2},
        *_slate_eave_span(0, 5, 7, right_cap=True),
        *_wall_span(0, 6, 7, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        # Glazed botanical conservatory bay on left (`x=0..1, y=6..7`)
        {"part": "c05_greenhouse_wall_2w", "x": 0, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 5},

        # Forward +1 Tile Projecting Stone Entrance Vestibule (`x=2..5, y=5..8`, baseline `y=8`!)
        *_flat_parapet_deck(2, 5, 4, 1, copper_tiles),
        *_wall_span(2, 7, 4, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        # AO shadow seams cast left & right onto recessed `y=7` bays
        {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        {"part": "c05_sign_potion_1x1", "x": 2, "y": 7},
        {"part": "cavity_double_2x2", "x": 3, "y": 7},
        {"part": "addon_lantern_lit", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c17_flatroof_botanical_lab",
        "name": "2단 평지붕 약초 온실 연구동",
        "enName": "Two-Tier Flat-Roof Botanical Laboratory",
        "description": "높낮이가 다른 2단 동판 평지붕 위에 정통 3/4 철골 유리 고측창 온실 박스가 솟아 있고, 1층 유리 온실 베이와 전방으로 1칸 돌출된 석조 현관이 입체감을 이루는 약초 연구동.",
        "cat": "town",
        "interior": ["apothecary", "study"],
        "tags": _tags(
            "온실", "식물원", "약초연구소", "보타니컬", "유리온실", "연금약초",
            "botanical", "greenhouse", "conservatory", "herbal-lab", "apothecary",
        ),
        "width": 11,
        "height": 9,
        "stamps": b2_stamps,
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
    # 3. `c17_marble_lecture_hall` — 백대리석 평지붕 대학 강당 (13x10, large/xlarge)
    #    Royal white-marble 2-tier flat balustrade roof (`x=3..8, y=0..2` upper +
    #    `x=0..11, y=2..4` main + recessed `x=12, y=3..7` east scholar bay) +
    #    projecting +1 tile classical 4w Doric portico (`x=4..7, y=6..9`) + statues!
    # =========================================================================
    b3_stamps: list[dict[str, Any]] = [
        # Recessed -1 Tile East Scholar Stair Bay (`x=11..12, y=3..7`, baseline `y=7`)
        *_flat_parapet_deck(11, 3, 2, 1, marble_tiles, west_parapet=False, east_parapet=True),
        {"part": "ge_band_stone_r", "x": 12, "y": 5},
        {"part": "ge_wall_plinth_m", "x": 11, "y": 6},
        {"part": "ge_wall_plinth_r", "x": 12, "y": 6},
        {"part": "sl_win_balustrade_1w", "x": 12, "y": 6},

        # Solid Ashlar Backing across `x=0..11, y=4..8` so 2px `rm_*` outer quoin margins are 100% opaque!
        *_wall_span(0, 4, 12, "ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_r"),
        *_band_span(0, 6, 12, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_wall_span(0, 7, 12, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "rd_ao_seam_right_1x2", "x": 12, "y": 6},

        # Lower Main 12w White-Marble Flat Balustrade Roof (`x=0..11, y=2..3`)
        *_flat_parapet_deck(0, 2, 12, 1, marble_tiles),
        {"part": "c08_addon_marble_balustrade_2x1", "x": 1, "y": 3},
        {"part": "c08_addon_marble_balustrade_2x1", "x": 9, "y": 3},

        # Upper 2nd-Tier Clerestory Marble Flat Roof (`x=3..8, y=0..2`)
        *_flat_parapet_deck(3, 0, 6, 2, marble_tiles),
        {"part": "c11_roof_skylight_2x1", "x": 5, "y": 1},
        {"part": "c08_addon_marble_balustrade_2x1", "x": 4, "y": 2},
        {"part": "c08_addon_marble_balustrade_2x1", "x": 6, "y": 2},
        *_band_span(3, 3, 6, "rm_band_l", ["rm_band_m"], "rm_band_r"),

        # 2F & 1F Royal Marble Facade (`x=0..11, y=4..8`, baseline `y=8`)
        *_wall_span(0, 4, 12, "rm_wall_marble2f_l", ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"], "rm_wall_marble2f_r"),
        *_band_span(0, 6, 12, "rm_band_l", ["rm_band_m"], "rm_band_r"),
        *_wall_span(0, 7, 12, "rm_wall_rustic1f_l", ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"], "rm_wall_rustic1f_r"),

        # Aligned 2F & 1F Classical Windows (`x=1..2`, `x=5..6` 2F, `x=9..10`)
        {"part": "rm_win_pediment_day_2w", "x": 1, "y": 4},
        {"part": "c08_win_french_balcony_2w", "x": 5, "y": 4},
        {"part": "rm_win_pediment_day_2w", "x": 9, "y": 4},

        {"part": "rm_win_juliette_lit_2w", "x": 1, "y": 7},
        {"part": "rm_win_juliette_lit_2w", "x": 9, "y": 7},

        # Twin Classical Marble Scholar Statues flanking the projecting portico (`x=3, y=7` & `x=8, y=7`)
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 7},
        {"part": "c17_addon_marble_statue_1x2", "x": 3, "y": 7},
        {"part": "c17_addon_marble_statue_1x2", "x": 8, "y": 7},

        # Projecting +1 Tile Classical Doric Portico (`x=4..7, y=6..9`, baseline `y=9`!)
        {"part": "ge_portico_canopy_l", "x": 4, "y": 6},
        {"part": "ge_portico_canopy_m", "x": 5, "y": 6},
        {"part": "ge_portico_canopy_m", "x": 6, "y": 6},
        {"part": "ge_portico_canopy_r", "x": 7, "y": 6},
        {"part": "c08_crest_pediment_2x1", "x": 5, "y": 6},
        {"part": "ge_portico_recess_1x2", "x": 4, "y": 8},
        {"part": "ge_portico_recess_1x2", "x": 5, "y": 8},
        {"part": "ge_portico_recess_1x2", "x": 6, "y": 8},
        {"part": "ge_portico_recess_1x2", "x": 7, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 4, "y": 8},
        {"part": "cavity_double_2x2", "x": 5, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 7, "y": 8},
    ]
    buildings.append({
        "id": "c17_marble_lecture_hall",
        "name": "백대리석 평지붕 대학 강당",
        "enName": "Royal Marble Flat-Roof University Lecture Hall",
        "description": "백대리석 난간을 두른 2단 평지붕과 천창 아래, 전방으로 1칸 돌출된 고전 열주 포티코와 대리석 학자 조각상이 위엄을 더하는 대학 대강당.",
        "cat": "town",
        "interior": ["classroom", "library", "study"],
        "tags": _tags(
            "대학강당", "아카데미", "백대리석", "강의동", "학술원", "포티코", "조각상",
            "lecture-hall", "university", "academy", "marble-hall", "classroom", "portico",
        ),
        "width": 13,
        "height": 10,
        "stamps": b3_stamps,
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
    # 4. `c17_narrow_alchemist_parapet` — 협소 청석 평지붕 연금술 공방 (6x10, medium)
    #    Tall dark-slate flat-roof alchemist lab (`x=0..5, y=0..8`) with twin
    #    copper/brick flue chimneys + +1 tile forward stepped potion shopfront (`x=0..3, y=6..9`)!
    # =========================================================================
    b4_stamps: list[dict[str, Any]] = [
        # Main Tall 6w Dark-Slate Flat-Roof Alchemist Tower (`x=0..5, y=0..8`, recessed right baseline `y=8`)
        *_flat_parapet_deck(0, 1, 6, 2, slate_tiles),
        {"part": "cg_chimney_alchemist_flue", "x": 0, "y": 0},
        {"part": "cg_chimney_alchemist_flue", "x": 4, "y": 0},
        {"part": "c11_roof_hatch_1x1", "x": 2, "y": 2},
        *_slate_eave_span(0, 4, 6, right_cap=True),

        # 2F Dark Slate Laboratory Wall (`x=0..5, y=5..6`)
        *_wall_span(0, 5, 6, "bg_wall_slate1f_l", ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"], "bg_wall_slate1f_r"),
        {"part": "c05_win_arcane_stained_2w", "x": 1, "y": 5},
        {"part": "tc_win_amber_lit", "x": 4, "y": 5},

        # Recessed Right 2w Cellar/Furnace Bay (`x=3..5, y=7..8`, baseline `y=8`)
        *_wall_span(3, 7, 3, "bg_wall_slate1f_mA", ["bg_wall_slate1f_mB"], "bg_wall_slate1f_r"),
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
        {"part": "mc_win_cellar_grate_1w", "x": 5, "y": 7},

        # Forward +1 Tile Projecting Alchemist Shopfront (`x=0..3, y=7..9`, baseline `y=9`!)
        *_slate_eave_span(0, 7, 4, right_cap=True),
        *_wall_span(0, 8, 4, "bg_wall_slate1f_l", ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"], "bg_wall_slate1f_r"),
        {"part": "addon_lantern_lit", "x": 0, "y": 8},
        {"part": "cavity_single_1x2", "x": 1, "y": 8},
        {"part": "c05_sign_potion_1x1", "x": 2, "y": 8},
        {"part": "tc_win_casement_lit_1w", "x": 3, "y": 8},
    ]
    buildings.append({
        "id": "c17_narrow_alchemist_parapet",
        "name": "협소 청석 평지붕 연금술 공방",
        "enName": "Narrow Slate-Parapet Alchemist Lab",
        "description": "어두운 청석 벽체와 납판 평지붕 위로 한 쌍의 연금 증류 굴뚝이 솟아 있고, 포션 간판이 걸린 1층 전면 작업장이 한 칸 앞으로 돌출된 도심형 연금술 공방.",
        "cat": "town",
        "interior": ["apothecary", "study"],
        "tags": _tags(
            "연금술공방", "연금술사", "포션상점", "청석공방", "협소주택", "증류굴뚝",
            "alchemist", "alchemy-lab", "potion-shop", "narrow-townhouse", "slate-parapet",
        ),
        "width": 6,
        "height": 10,
        "stamps": b4_stamps,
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
    # 5. `c17_courtyard_arcane_archive` — U자 중정 평지붕 마도 기록관 (14x11, xlarge)
    #    U-plan flat slate roofs wrapping a paved south courtyard (`x=4..9, y=9..10`) +
    #    skylights + cupola + arcane stained windows (`+2` tile wing projection)!
    # =========================================================================
    b5_stamps: list[dict[str, Any]] = [
        # Recessed Central Corps de Logis (`x=3..10` backing for 0px wing seams, visible `x=4..9`, `y=0..8`)
        *_flat_parapet_deck(3, 0, 8, 3, slate_tiles),
        {"part": "c12_roof_lantern_cupola_2x2", "x": 6, "y": 1},
        {"part": "c11_roof_skylight_2x1", "x": 4, "y": 2},
        {"part": "c11_roof_skylight_2x1", "x": 8, "y": 2},
        *_wall_span(3, 4, 8, "ge_wall_stone_mA", ["ge_wall_stone_mB", "ge_wall_stone_mA"], "ge_wall_stone_mB"),
        {"part": "c05_win_arcane_stained_2w", "x": 4, "y": 4},
        {"part": "rs_win_arcane_arch", "x": 6, "y": 4},
        {"part": "c05_win_arcane_stained_2w", "x": 8, "y": 4},
        *_band_span(3, 6, 8, "ge_band_stone_m", ["ge_band_stone_m"], "ge_band_stone_m"),
        *_wall_span(3, 7, 8, "ge_wall_plinth_m", ["ge_wall_plinth_m"], "ge_wall_plinth_m"),
        {"part": "addon_lantern_lit", "x": 5, "y": 7},
        {"part": "cavity_arch_2x2", "x": 6, "y": 7},
        {"part": "c05_sign_star_wand_1x1", "x": 8, "y": 7},

        # Paved Flagstone Courtyard (`x=4..9, y=9..10`) — keep central lane `x=5..8` 100% open & walkable!
        *[
            {"part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": cy}
            for cy in (9, 10)
            for cx in range(4, 10)
        ],
        # AO wing shadows + outer corner statues (`x=4` & `x=9` outside central `x=5..8` walk lane!)
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 6},
        {"part": "c17_addon_marble_statue_1x2", "x": 4, "y": 8},
        {"part": "c17_addon_marble_statue_1x2", "x": 9, "y": 8},

        # Forward-Projecting (+2 tiles south to `y=10`!) West 4w Flat-Slate Wing (`x=0..3, y=2..10`)
        *_flat_parapet_deck(0, 2, 4, 2, slate_tiles),
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 3},
        *_slate_eave_span(0, 5, 4, right_cap=True),
        *_wall_span(0, 6, 4, "ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_r"),
        {"part": "c05_win_arcane_stained_2w", "x": 1, "y": 6},
        *_band_span(0, 8, 4, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_wall_span(0, 9, 4, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "rs_win_stained_lancet", "x": 1, "y": 9},

        # Forward-Projecting (+2 tiles south to `y=10`!) East 4w Flat-Slate Wing (`x=10..13, y=2..10`)
        *_flat_parapet_deck(10, 2, 4, 2, slate_tiles),
        {"part": "c11_roof_skylight_2x1", "x": 11, "y": 3},
        *_slate_eave_span(10, 5, 4, right_cap=True),
        *_wall_span(10, 6, 4, "ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_r"),
        {"part": "c05_win_arcane_stained_2w", "x": 11, "y": 6},
        *_band_span(10, 8, 4, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_wall_span(10, 9, 4, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "rs_win_stained_lancet", "x": 11, "y": 9},
    ]
    buildings.append({
        "id": "c17_courtyard_arcane_archive",
        "name": "U자 중정 평지붕 마도 기록관",
        "enName": "U-Courtyard Flat-Roof Arcane Archive",
        "description": "납·슬레이트 평지붕과 천창을 얹은 본관 양옆으로 한 쌍의 열람 익랑이 2칸 전진하여 포석 중정을 U자로 감싸고, 성좌 스테인드글라스가 빛나는 대마도 기록관.",
        "cat": "town",
        "interior": ["library", "study"],
        "tags": _tags(
            "마도기록관", "마도서관", "대도서관", "중정", "기록보관소", "스테인드글라스",
            "arcane-archive", "courtyard-library", "grimoire-hall", "library", "u-plan",
        ),
        "width": 14,
        "height": 11,
        "stamps": b5_stamps,
        "doorEvents": [
            {
                "x": 6, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 6. `c17_cartographers_map_hall` — 평지붕 지도제작·항해 서고 (10x9, large)
    #    Reverse-L Brick & Ashlar Flat-Roof Mapmaker Guild:
    #    Recessed Left Drafting Wing (`x=0..3`, baseline `y=7`, unified slate roof) +
    #    Forward Right 2F Brick & Ashlar Hall (`x=4..9`, baseline `y=8`) topped
    #    with `c17_roof_orrery_globe_2x2` + `c17_sign_compass_map_1x1`!
    # =========================================================================
    b6_stamps: list[dict[str, Any]] = [
        # Recessed Left Drafting Annex (`x=0..4` tucked under `x=4`, visible `x=0..3`, baseline `y=7`)
        *_flat_parapet_deck(0, 2, 5, 2, slate_tiles, west_parapet=True, east_parapet=False),
        {"part": "c11_roof_hatch_1x1", "x": 1, "y": 3},
        *_band_span(0, 5, 5, "bg_band_l", ["bg_band_m"], "bg_band_m"),
        *_wall_span(0, 6, 5, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_m"),
        {"part": "c02_win_book_display_2w", "x": 1, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},

        # Solid Ashlar Backing behind `bg_wall_brick2f_*` (`x=4..9, y=4..8`) so 0px quoin gap!
        *_wall_span(4, 4, 6, "ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_r"),
        *_band_span(4, 6, 6, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_wall_span(4, 7, 6, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),

        # Forward Right 2F Brick & Ashlar Mapmaker Guild Hall (`x=4..9, y=0..8`, baseline `y=8`)
        *_flat_parapet_deck(4, 1, 6, 2, slate_tiles),
        {"part": "c17_roof_orrery_globe_2x2", "x": 6, "y": 1},
        *_wall_span(4, 4, 6, "bg_wall_brick2f_l", ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"], "bg_wall_brick2f_r"),
        {"part": "bg_win_arch_lit_2w", "x": 5, "y": 4},
        {"part": "c06_win_porthole_1w", "x": 8, "y": 4},
        *_band_span(4, 6, 6, "bg_band_l", ["bg_band_m"], "bg_band_r"),
        {"part": "addon_lantern_lit", "x": 4, "y": 7},
        {"part": "cavity_double_2x2", "x": 5, "y": 7},
        {"part": "c17_sign_compass_map_1x1", "x": 7, "y": 7},
        {"part": "bg_win_merchant_1w", "x": 8, "y": 7},
    ]
    buildings.append({
        "id": "c17_cartographers_map_hall",
        "name": "평지붕 지도제작·항해 서고",
        "enName": "Flat-Roof Cartographers' Map Hall",
        "description": "황금 혼천의 조형물이 납·슬레이트 평지붕을 장식하는 적벽돌·다듬돌 전방 서고와 좌측 뒤로 한 칸 물러선 해도 제도실이 어우러진 지도제작사 길드관.",
        "cat": "town",
        "interior": ["study", "shop"],
        "tags": _tags(
            "지도제작소", "해도서고", "항해서고", "나침반", "혼천의", "탐험가길드",
            "cartographer", "map-hall", "navigation", "compass", "orrery", "map-shop",
        ),
        "width": 10,
        "height": 9,
        "stamps": b6_stamps,
        "doorEvents": [
            {
                "x": 5, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 7. `c17_offset_turret_mage_college` — 전방 원통첨탑 평지붕 마법대학 (13x10, large)
    #    Clean standing-seam slate flat-roof 2F college wing (`x=0..9`, baseline `y=8`) +
    #    +1 tile FORWARD offset round stone conical turret (`x=9..12`, baseline `y=9`!) + AO seam!
    # =========================================================================
    b7_stamps: list[dict[str, Any]] = [
        # Recessed Main 10w 2-Story Standing-Seam Slate Flat-Roof College Wing (`x=0..9, y=1..8`, baseline `y=8`)
        *_flat_parapet_deck(0, 1, 10, 2, slate_tiles),
        {"part": "c11_roof_chimney_flat_1x2", "x": 1, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 4, "y": 2},
        {"part": "c11_roof_skylight_2x1", "x": 7, "y": 2},

        # 2F Ashlar Lecture Hall (`x=0..9, y=4..5`) with disciplined aligned window columns (`x=1, 4, 7`)
        *_wall_span(0, 4, 10, "ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_r"),
        {"part": "c05_win_arcane_stained_2w", "x": 1, "y": 4},
        {"part": "c05_win_arcane_stained_2w", "x": 4, "y": 4},
        {"part": "c05_win_arcane_stained_2w", "x": 7, "y": 4},

        # Molded Ashlar Cornice (`x=0..9, y=6`)
        *_band_span(0, 6, 10, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),

        # 1F Ashlar Ground Plinth (`x=0..9, y=7..8`, baseline `y=8`)
        *_wall_span(0, 7, 10, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "rs_win_stained_lancet", "x": 1, "y": 7},
        {"part": "addon_lantern_lit", "x": 3, "y": 7},
        {"part": "cavity_arch_2x2", "x": 4, "y": 7},
        {"part": "c05_sign_star_wand_1x1", "x": 6, "y": 7},
        {"part": "rs_win_stained_lancet", "x": 7, "y": 7},

        # Crisp Spire-Seam AO Shadow (`xs=0..10`) hugging the exact curved cylinder seam at `x=9` (`xs=6..7`)!
        {"part": "rs_shadow_spire_seam_5h", "x": 9, "y": 4},

        # Forward +1 Tile Projecting Round Stone Conical Turret (`x=9..12, y=1..9`, baseline `y=9`!)
        {"part": "sl_tower_base_cylinder_slit_4x3", "x": 9, "y": 7},
        {"part": "sl_wall_cylinder_lancet_4w", "x": 9, "y": 5},
        {"part": "sl_tower_conical_spire", "x": 9, "y": 1},
    ]
    buildings.append({
        "id": "c17_offset_turret_mage_college",
        "name": "전방 원통첨탑 평지붕 마법대학",
        "enName": "Offset-Turret Flat-Roof Mage College",
        "description": "청회색 슬레이트 평지붕과 정돈된 1·2층 스테인드글라스 창열을 갖춘 본관 우측 앞으로 원통형 석조 원추 첨탑이 1칸 전진 돌출되어 깊은 입체 음영을 드리우는 마법대학.",
        "cat": "town",
        "interior": ["classroom", "study"],
        "tags": _tags(
            "마법대학", "마법학교", "원통첨탑", "마도학부", "강의실", "슬레이트평지붕",
            "mage-college", "magic-school", "wizard-college", "offset-turret", "classroom",
        ),
        "width": 13,
        "height": 10,
        "stamps": b7_stamps,
        "doorEvents": [
            {
                "x": 4, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 8. `c17_herb_drying_apothecary` — 평지붕 약초 건조 약방 (9x8, medium/large)
    #    Mossy fieldstone flat-roof apothecary (`x=0..5`, baseline `y=7`) with
    #    `c17_roof_herb_drying_2x1` trays, ivy & herb troughs + Recessed Right
    #    Drying Shed Wing (`x=6..8`, baseline `y=6` = -1 tile recessed!)
    # =========================================================================
    b8_stamps: list[dict[str, Any]] = [
        # Recessed Right 3w Herb Curing Wing (`x=5..8` tucked at `x=5`, baseline `y=6`, unified stone roof!)
        *_flat_parapet_deck(5, 1, 4, 2, stone_tiles, west_parapet=False, east_parapet=True),
        {"part": "mc_chimney_1x2", "x": 7, "y": 0},
        *_terra_eave_span(5, 4, 4, right_cap=True),
        *_wall_span(5, 5, 4, "ge_wall_plinth_m", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        *_wall_span(5, 5, 4, "mc_wall_field1f_mA", ["mc_wall_field1f_mB"], "mc_wall_field1f_r"),
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
        {"part": "mc_win_arch_chapel_1w", "x": 8, "y": 5},
        {"part": "c05_addon_herb_planters_2x1", "x": 6, "y": 6},

        # Forward Left 6w Mossy Stone Flat-Roof Apothecary (`x=0..5, y=1..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 1, 6, 3, stone_tiles),
        {"part": "c17_roof_herb_drying_2x1", "x": 1, "y": 2},
        {"part": "c17_roof_herb_drying_2x1", "x": 3, "y": 3},
        *_terra_eave_span(0, 5, 6, right_cap=True),
        *_wall_span(0, 6, 6, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        *_wall_span(0, 6, 6, "mc_wall_field1f_l", ["mc_wall_field1f_mA", "mc_wall_field1f_mB"], "mc_wall_field1f_r"),
        {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 6},
        {"part": "cavity_single_1x2", "x": 1, "y": 6},
        {"part": "c05_sign_potion_1x1", "x": 2, "y": 6},
        {"part": "ci_win_green_flowerbox_2w", "x": 3, "y": 6},
        {"part": "addon_lantern_lit", "x": 5, "y": 6},
    ]
    buildings.append({
        "id": "c17_herb_drying_apothecary",
        "name": "평지붕 약초 건조 약방",
        "enName": "Flat-Roof Herb-Drying Apothecary",
        "description": "이끼 낀 자연석과 다듬돌 평지붕 위에 라벤더·세이지 약초 건조 채반이 가지런히 놓여 있고, 담쟁이 덩굴과 약초 화단·후퇴 건조 별채가 정겨운 마을 약방.",
        "cat": "town",
        "interior": ["apothecary", "pharmacy_shop"],
        "tags": _tags(
            "약방", "약초방", "약국", "약초건조", "라벤더", "연금약방", "화단",
            "apothecary", "pharmacy", "herbalist", "herb-drying", "botanical-shop",
        ),
        "width": 9,
        "height": 8,
        "stamps": b8_stamps,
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
    # 9. `c17_marble_relic_museum` — 평지붕 백대리석 유물 박물관 (14x10, large/xlarge)
    #    Symmetrical 3-bay royal white-marble flat-roof museum:
    #    Flanking 4w Recessed Rose-Window Gallery Wings (`x=0..3` & `x=10..13`, baseline `y=8`)
    #    + Central Taller & +1 Tile Forward Projecting 6w Colonnade Entrance (`x=4..9`, baseline `y=9`),
    #    owl & tome emblem (`c17_sign_owl_book_1x1`), and classical marble statues!
    # =========================================================================
    b9_stamps: list[dict[str, Any]] = [
        # Solid Ashlar Backing across `x=0..13, y=4..8` so `rm_*` 2px edges never leak grass
        *_wall_span(0, 4, 14, "ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_r"),
        *_band_span(0, 6, 14, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_wall_span(0, 7, 14, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),

        # West & East Recessed 4w Marble Gallery Wings (`x=0..3` & `x=10..13`, `y=1..8`, baseline `y=8`)
        *_flat_parapet_deck(0, 1, 5, 2, marble_tiles, west_parapet=True, east_parapet=False),
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 2},
        *_flat_parapet_deck(9, 1, 5, 2, marble_tiles, west_parapet=False, east_parapet=True),
        {"part": "c11_roof_skylight_2x1", "x": 11, "y": 2},

        *_wall_span(0, 4, 14, "rm_wall_marble2f_l", ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"], "rm_wall_marble2f_r"),
        *_band_span(0, 6, 14, "rm_band_l", ["rm_band_m"], "rm_band_r"),
        *_wall_span(0, 7, 14, "rm_wall_rustic1f_l", ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"], "rm_wall_rustic1f_r"),

        # Symmetric Gallery Rose Oculus (2F) + Pediment Windows (1F) + Flanking Classical Statues
        {"part": "rm_win_rose_oculus_2w", "x": 1, "y": 4},
        {"part": "rm_win_rose_oculus_2w", "x": 11, "y": 4},
        {"part": "rm_win_pediment_day_2w", "x": 1, "y": 7},
        {"part": "rm_win_pediment_day_2w", "x": 11, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 7},
        {"part": "c17_addon_marble_statue_1x2", "x": 3, "y": 7},
        {"part": "c17_addon_marble_statue_1x2", "x": 10, "y": 7},

        # Central Taller & +1 Tile Forward Projecting 6w Grand Museum Pavilion (`x=4..9, y=0..9`, baseline `y=9`!)
        *_flat_parapet_deck(4, 0, 6, 3, marble_tiles),
        {"part": "c12_roof_lantern_cupola_2x2", "x": 6, "y": 1},
        {"part": "c08_addon_marble_balustrade_2x1", "x": 4, "y": 3},
        {"part": "c08_addon_marble_balustrade_2x1", "x": 8, "y": 3},
        *_wall_span(4, 4, 6, "ge_wall_stone_l", ["ge_wall_stone_mA"], "ge_wall_stone_r"),
        *_wall_span(4, 4, 6, "rm_wall_marble2f_l", ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"], "rm_wall_marble2f_r"),
        {"part": "sl_win_balustrade_1w", "x": 4, "y": 4},
        {"part": "c08_win_french_balcony_2w", "x": 6, "y": 4},
        {"part": "sl_win_balustrade_1w", "x": 9, "y": 4},

        # 6w Classical Colonnade Entablature (`y=6..7`) & 4-Column Portico (`y=8..9`, baseline `y=9`!)
        {"part": "ge_portico_canopy_l", "x": 4, "y": 6},
        {"part": "ge_portico_canopy_m", "x": 5, "y": 6},
        {"part": "ge_portico_canopy_m", "x": 6, "y": 6},
        {"part": "ge_portico_canopy_m", "x": 7, "y": 6},
        {"part": "ge_portico_canopy_m", "x": 8, "y": 6},
        {"part": "ge_portico_canopy_r", "x": 9, "y": 6},
        {"part": "c08_crest_pediment_2x1", "x": 6, "y": 6},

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
        "id": "c17_marble_relic_museum",
        "name": "평지붕 백대리석 유물 박물관",
        "enName": "Flat-Roof Royal Marble Relic Museum",
        "description": "유리 채광 천창을 올린 좌우 대칭 백대리석 전시익과, 한 칸 앞으로 웅장하게 돌출된 4열주 평지붕 현관·부엉이 고서 엠블럼·석조 학자상이 어우러진 왕립 유물 박물관.",
        "cat": "town",
        "interior": ["great_hall", "study"],
        "tags": _tags(
            "박물관", "유물박물관", "고대유물관", "전시관", "백대리석", "부엉이문장", "조각상",
            "museum", "relic-museum", "antiquities", "gallery", "marble-museum", "colonnade",
        ),
        "width": 14,
        "height": 10,
        "stamps": b9_stamps,
        "doorEvents": [
            {
                "x": 6, "y": 8, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 10. `c17_stepped_philosopher_tower` — 3단 계단 평지붕 현자의 관측각 (11x11, large)
    #     Asymmetric 3-Tier Stepped Flat-Roof Observatory (`3w + 4w + 4w = 11w`):
    #     - Tier 1 (Left 3w Lower Study Terrace, `x=0..2`, roof `y=5..7` 24px deck, baseline `y=9`)
    #     - Tier 2 (Center-Left 4w Forward Scholarly Hall, `x=3..6`, roof `y=3..5` 24px deck, baseline `y=10`!)
    #     - Tier 3 (Asymmetric Right 4w Tall Observatory Tower, `x=7..10`, roof `y=1..3` 24px deck + golden orrery, baseline `y=8`!)
    # =========================================================================
    b10_stamps: list[dict[str, Any]] = [
        # --- Tier 1 (Left 3w Recessed Lower Study Terrace, `x=0..2`, tucked at `x=3`; baseline `y=9`) ---
        *_flat_parapet_deck(0, 5, 4, 2, stone_tiles, west_parapet=True, east_parapet=False),
        {"part": "c11_roof_hatch_1x1", "x": 1, "y": 6},
        *_wall_span(0, 8, 4, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_m"),
        {"part": "sl_win_balustrade_1w", "x": 1, "y": 8},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 7},

        # --- Tier 3 (Asymmetric Right 4w Tall Observatory Tower, `x=7..10`, tucked at `x=6`; baseline `y=8`) ---
        *_flat_parapet_deck(7, 1, 4, 2, stone_tiles, west_parapet=True, east_parapet=True),
        {"part": "c17_roof_orrery_globe_2x2", "x": 8, "y": 0},
        *_wall_span(6, 4, 5, "ge_wall_stone_mA", ["ge_wall_stone_mB", "ge_wall_stone_mA"], "ge_wall_stone_r"),
        {"part": "c05_win_arcane_stained_2w", "x": 8, "y": 4},
        *_band_span(6, 6, 5, "ge_band_stone_m", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_wall_span(6, 7, 5, "ge_wall_plinth_m", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "rs_win_stained_lancet", "x": 8, "y": 7},
        # Continuous vertical contact AO seam cast rightward onto recessed Tier 3 (`x=7, y=4..8`)
        {"part": "lf_ao_wing_seam_1x3", "x": 7, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 7},

        # --- Tier 2 (Center-Left 4w Forward Entrance Hall, `x=3..6, y=3..10`; baseline `y=10` = +1 tile south!) ---
        *_flat_parapet_deck(3, 3, 4, 2, stone_tiles, west_parapet=True, east_parapet=True),
        {"part": "c11_roof_chimney_flat_1x2", "x": 4, "y": 2},
        *_wall_span(3, 6, 4, "ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_r"),
        {"part": "rs_win_stained_lancet", "x": 4, "y": 6},
        *_band_span(3, 8, 4, "ge_band_stone_l", ["ge_band_stone_m"], "ge_band_stone_r"),
        *_wall_span(3, 9, 4, "ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
        {"part": "addon_lantern_lit", "x": 3, "y": 9},
        {"part": "cavity_arch_2x2", "x": 4, "y": 9},
        {"part": "c17_sign_owl_book_1x1", "x": 6, "y": 9},
    ]
    buildings.append({
        "id": "c17_stepped_philosopher_tower",
        "name": "3단 계단 평지붕 현자의 관측각",
        "enName": "Three-Tier Stepped Philosopher's Tower",
        "description": "낮은 좌측 열람 테라스와 전방 돌출 중앙 서고, 우측 뒤로 솟은 천문 성소까지 비대칭 3단 계단식 평지붕과 수직 단차 음영이 입체적으로 맞물리고 꼭대기 황금 혼천의가 빛나는 현자의 관측각.",
        "cat": "town",
        "interior": ["study", "library"],
        "tags": _tags(
            "현자의탑", "관측각", "3단평지붕", "지구라트", "철학관", "마법탑", "혼천의",
            "philosopher-tower", "ziggurat", "stepped-tower", "sage-sanctum", "orrery",
        ),
        "width": 11,
        "height": 11,
        "stamps": b10_stamps,
        "doorEvents": [
            {
                "x": 4, "y": 9, "w": 2, "h": 2,
                "cavity": "cavity_arch_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    return buildings


def main() -> None:
    new_parts = author_c17_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_scholarly_flatroof_buildings()
    pack_doc = emit_pack_outputs(
        "cat17_flatroof_scholars_arcane",
        "평지붕 학술·천문·연금·온실 10종",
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
        f"[cat17_flatroof_scholars_arcane] OK: new_parts={len(new_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}\n  "
        + "\n  ".join(tiers)
    )


if __name__ == "__main__":
    main()
