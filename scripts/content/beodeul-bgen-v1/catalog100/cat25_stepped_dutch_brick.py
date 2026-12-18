#!/usr/bin/env python3
"""Category 25 (`cat25_stepped_dutch_brick` — 북해·한자동맹 계단박공·적벽돌 상가 10종) Builder.

Wave 1 of the `building-gen-v2` 210→400 modular catalog expansion!
Built strictly to the `building-gen-v2` 2-Layer Modular Architecture & Spatial Depth Laws (SD1~SD5):
- 10 distinct Amsterdam / Ghent / Lübeck Hanseatic red-brick & white-limestone stepped-gable,
  scrolled bell-gable, carved neck-gable, and flat-parapet brick buildings (`4×11`, `8×10`,
  `10×9`, `10×11`, `11×9`, `12×10`, `13×10`, `13×11`, `14×10`).
- Enforces SD1 (`±1~2` tile Mass Depth Offset + vertical AO seam shadows), SD2 (cohesive dark
  North Sea slate & copper-patina roofs + disciplined window grids with `C_NO_OPENING_OVERLAP == 0`),
  SD3 (true 3/4 orthographic volume), SD4 (`#026` flat-parapet & stepped wings, `#027` twin-gable
  spice pakhuis, `#038` corner bakery + oven annex, `#050` U-shaped Dutch hofje almshouse),
  and SD5 (zero-diff 2-layer compilation + `24×32` 4-frame animated doors + rich assistant tags).
- Authors 8 verified Hanseatic brick 16px modular parts (`c25_*`) locked to the 91-color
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

OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100/cat25_stepped_dutch_brick"
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-Color Beodeul City Palette Tokens (`beodeul-city.json`, #000000 = 0)
# =============================================================================

# Deep Iron / Wrought Anchor / Slate Neutrals
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#5a5b62")
I4 = pal_color("#777579")
I5 = pal_color("#929391")
I6 = pal_color("#a8aaa7")
I7 = pal_color("#c4c6c3")

# Hanseatic Red-Brick & Flemish Mortar Ramp (harmonized with `cf_wall_crimson_*` & `bg_*`)
B_OUT = pal_color("#341826")
B_SHD0 = pal_color("#502120")
B_SHD1 = pal_color("#57273f")
B_SHD2 = pal_color("#582840")
B_MID0 = pal_color("#6b2c2b")
B_MID1 = pal_color("#703f57")
B_MID2 = pal_color("#793130")
B_RED0 = pal_color("#7f3433")
B_RED1 = pal_color("#863736")
B_RED2 = pal_color("#8a3837")
B_HI = pal_color("#923b3a")
B_CRIM = pal_color("#a40100")
B_TERRA = pal_color("#b85530")

# Carved White Limestone / Sandstone Volutes, Coping & Quoins
L_SHD1 = pal_color("#867972")
L_SHD0 = pal_color("#ad9d94")
L_MID = pal_color("#c8b5a8")
L_CRM2 = pal_color("#e5d4c3")
L_CRM1 = pal_color("#ebd5c5")
L_CRM0 = pal_color("#f0d9c9")
L_SUN = pal_color("#f4ddcc")
L_ASH = pal_color("#dee0dd")
L_WHT = pal_color("#f7fdff")

# Seasoned Oak Hoist Timber / Pulley / Brass / Tulip Gold
W0 = pal_color("#22150c")
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#653f23")
W5 = pal_color("#744c2a")
W6 = pal_color("#885a26")
W7 = pal_color("#9b5d2b")
W8 = pal_color("#ae6930")
W_HI = pal_color("#c69250")
G_AMB = pal_color("#c97a33")
G_GOLD = pal_color("#fbc10d")
G_PALE = pal_color("#f0df97")

# North Sea Glass Indigo & Grachten-Green Shutters
GL0 = pal_color("#071528")
GL1 = pal_color("#212d42")
GL2 = pal_color("#201e45")
GL3 = pal_color("#2e2b66")
GL_HI = pal_color("#5650b5")
GL_MIST = pal_color("#cbc6e5")

GR0 = pal_color("#3f723e")
GR1 = pal_color("#618c3b")
GR2 = pal_color("#6e9943")
GR3 = pal_color("#7aa34b")
GR_HI = pal_color("#8bb14e")


class GridCanvas:
    """Deterministic 16px-grid RGBA pixel canvas with strict 2-layer assertions."""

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

    def to_overlay_image(self) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"Overlay sub-cell ({tx},{ty}) is 100% opaque; must keep transparent pixels"
                )
        return Image.fromarray(self.arr, mode="RGBA")


def _brick_fill_px(x: int, y: int) -> tuple[int, int, int, int]:
    """Rich Hanseatic Flemish-bond brick & mortar pixel texture."""
    course = y // 4
    in_y = y % 4
    offset = 4 if (course % 2 == 1) else 0
    bx = (x + offset) % 12
    # Horizontal mortar bed line with subtle warm lime mortar ticks
    if in_y == 0:
        if bx in (0, 7):
            return L_SHD0
        return B_SHD1 if (x + course) % 3 != 0 else B_SHD2
    # Vertical perpend joint (stretcher 7px + header 4px)
    if bx in (0, 8):
        return L_SHD1 if in_y == 1 else B_SHD1
    is_header = bx > 8
    tone = (course * 3 + (x + offset) // 12) % 5
    if is_header:
        return B_MID1 if in_y < 3 else B_SHD1
    if in_y == 1:
        return B_HI if tone in (0, 2) else (B_RED2 if tone in (1, 3) else B_TERRA)
    if in_y == 2:
        return B_RED1 if tone in (0, 1, 3) else B_RED0
    return B_MID0 if tone != 4 else B_SHD0


def _draw_iron_anchor(cv: GridCanvas, cx: int, cy: int) -> None:
    """Traditional Dutch/Hanseatic wrought-iron X/I wall tie anchor (`muuranker`)."""
    cv.vline(cx, cy, cy + 5, I0)
    cv.vline(cx + 1, cy + 1, cy + 4, I3)
    cv.hline(cx - 1, cx + 1, cy, I2)
    cv.hline(cx - 1, cx + 1, cy + 5, I0)
    cv.px(cx - 1, cy, I6)


# =============================================================================
# PART A — AUTHOR 8 NEW HANSEATIC BRICK 16PX MODULAR PARTS (`c25_*`)
# =============================================================================


def _make_dutch_bell_gable_4x3() -> Image.Image:
    """`4x3` (`64x48`) Scrolled Dutch brick-and-white-stone bell gable (`klokgevel`)
    with projecting oak cargo hoist beam & hook. Upper-outer corners are transparent
    (`.TT. / TTTT / OOOO`) so pitched slate roofs peek cleanly behind the scroll curves!
    """
    cv = GridCanvas(4, 3)

    # S-curved bell-gable half-widths for `y=4..31` (`x_center = 31.5`), sweeping out
    # from narrow rounded bell neck (`hw=9` at `y=4`) to wide volute shoulders (`hw=29` at `y=31`).
    bell_hw = {
        4: 7, 5: 9, 6: 10, 7: 11, 8: 11, 9: 11, 10: 11, 11: 12,
        12: 12, 13: 13, 14: 13, 15: 14,
        16: 15, 17: 16, 18: 17, 19: 18, 20: 19, 21: 20, 22: 21, 23: 22,
        24: 24, 25: 25, 26: 26, 27: 27, 28: 28, 29: 28, 30: 29, 31: 29,
    }

    # 1. Brick core + thick carved white-limestone S-scroll coping (`y=4..31`)
    for y, hw in bell_hw.items():
        xl = 31 - hw
        xr = 32 + hw
        cop_w = 4 if y >= 22 else 3
        for x in range(xl, xr + 1):
            if y <= 6:
                # Top arched limestone bell pediment cap
                c = L_WHT if y == 4 else (L_SUN if x < 34 else L_CRM1)
            elif y == 7:
                c = B_OUT if xl + 2 <= x <= xr - 2 else L_MID
            elif x < xl + cop_w:
                # Sunlit left white-sandstone scroll coping
                c = L_WHT if x == xl else (L_SUN if x == xl + 1 else L_CRM1)
            elif x > xr - cop_w:
                # Shaded right white-sandstone scroll coping + crisp 1px dark outer edge
                c = I1 if x == xr else (L_MID if x == xr - 1 else L_CRM0)
            else:
                c = _brick_fill_px(x, y)
            cv.px(x, y, c)

    # Golden bell-gable finial & stone crest (`x=29..34, y=0..4`)
    cv.hline(31, 32, 0, G_PALE)
    cv.hline(30, 33, 1, G_GOLD)
    cv.hline(31, 32, 2, W7)
    cv.hline(28, 35, 3, L_WHT)

    # 2. Full-width bottom gable base row (`y=32..47`, `OOOO` 100% opaque `0..63`)
    for y in range(32, 48):
        for x in range(64):
            if y == 44:
                c = L_WHT
            elif y == 45:
                c = L_SUN if x < 48 else L_CRM0
            elif y == 46:
                c = L_MID
            elif y == 47:
                c = B_OUT
            elif x in (0, 1):
                c = I1 if x == 0 else L_MID
            elif x in (62, 63):
                c = B_OUT if x == 63 else I1
            elif 2 <= x <= 7 and y <= 43:
                # Left carved white-limestone scroll pedestal & corner quoin
                c = L_WHT if (x == 2 or y == 32) else (L_SUN if x <= 5 else L_MID)
            elif 56 <= x <= 61 and y <= 43:
                # Right carved white-limestone scroll pedestal & corner quoin
                c = L_CRM0 if (x == 56 or y == 32) else (L_MID if x <= 59 else L_SHD0)
            else:
                c = _brick_fill_px(x, y)
            cv.px(x, y, c)

    # Carved spiral volute curl eyes on left (`x=5..9, y=28..35`) & right (`x=54..58, y=28..35`)
    for vx0, is_left in ((5, True), (54, False)):
        cv.rect(vx0, 29, vx0 + 4, 34, L_SUN if is_left else L_CRM1)
        cv.hline(vx0, vx0 + 4, 29, L_WHT if is_left else L_SUN)
        cv.rect(vx0 + 1, 31, vx0 + 3, 33, L_SHD0)
        cv.px(vx0 + 2, 32, L_SHD1)

    # 3. Arched Attic Hoist-Loft Opening with Grachten-Green Shutters (`x=24..39, y=18..38`)
    # Alternating red-brick & white-stone voussoir arch (`y=17..20`)
    cv.hline(26, 37, 17, L_SUN)
    cv.hline(25, 38, 18, B_RED2)
    cv.rect(31, 16, 32, 18, L_WHT)  # keystone
    cv.px(26, 18, L_SUN)
    cv.px(37, 18, L_CRM0)
    # Stone jamb frame & projecting sill (`x=25..38, y=19..39`)
    cv.rect(25, 19, 38, 38, L_CRM0)
    cv.vline(25, 19, 38, L_WHT)
    cv.vline(38, 19, 38, L_SHD0)
    cv.hline(24, 39, 38, L_WHT)
    cv.hline(24, 39, 39, B_OUT)
    # Recessed dark oak & green hoist-loft double doors (`x=26..37, y=20..37`)
    cv.rect(26, 20, 37, 37, GR0)
    for dy in range(21, 37):
        cv.hline(27, 30, dy, GR2 if dy % 3 != 0 else GR1)
        cv.hline(33, 36, dy, GR1 if dy % 3 != 0 else GR0)
    cv.vline(31, 20, 37, W1)
    cv.vline(32, 20, 37, W3)
    # Iron strap hinges across loft doors
    for hy in (23, 33):
        cv.hline(26, 30, hy, I2)
        cv.hline(33, 37, hy, I1)
        cv.px(27, hy, I6)

    # Flanking wrought-iron wall tie anchors (`muurankers`)
    _draw_iron_anchor(cv, 17, 27)
    _draw_iron_anchor(cv, 46, 27)
    _draw_iron_anchor(cv, 13, 36)
    _draw_iron_anchor(cv, 50, 36)

    # 4. Projecting Timber Cargo Hoist Beam (`hijsbalk`), Pulley & Iron Hook (`x=29..34, y=8..19`)
    cv.rect(29, 8, 34, 13, W0)        # recessed iron-framed timber socket
    cv.rect(30, 9, 33, 14, W7)        # projecting oak beam shaft
    cv.hline(30, 33, 9, G_PALE)       # sunlit oak top bevel
    cv.vline(30, 9, 14, W_HI)
    cv.hline(30, 33, 14, W1)          # beam underside shadow
    # Forged pulley wheel & golden hemp rope + steel hook (`y=15..22`)
    cv.rect(31, 15, 32, 17, I6)
    cv.px(31, 15, L_WHT)
    cv.vline(31, 18, 21, G_PALE)
    cv.px(32, 18, W2)
    cv.hline(30, 32, 21, I7)
    cv.px(30, 22, I6)
    cv.px(31, 22, I1)

    return cv.to_image()


def _make_dutch_neck_gable_4x3() -> Image.Image:
    """`4x3` (`64x48`) Tall narrow 17th-century Amsterdam neck-gable (`halsgevel`)
    with vertical brick neck, white limestone triangular pediment, carved baroque
    claw-piece volutes (`klauwstukken`) & corner stone finials (`.TT. / TTTT / OOOO`).
    """
    cv = GridCanvas(4, 3)

    # 1. Upper Triangular Limestone Pediment (`x=18..45, y=0..8`)
    cv.hline(31, 32, 0, G_PALE)
    cv.hline(30, 33, 1, G_GOLD)
    for py in range(2, 8):
        hw = 2 + (py - 2) * 2  # widens cleanly from 6px to 26px (`x=19..44`)
        xl, xr = 31 - hw, 32 + hw
        for x in range(xl, xr + 1):
            if py == 7:
                c = L_WHT
            elif x in (xl, xl + 1):
                c = L_WHT if x == xl else L_SUN
            elif x in (xr, xr - 1):
                c = I2 if x == xr else L_MID
            else:
                c = L_CRM1 if py < 6 else L_SHD0
            cv.px(x, py, c)
    cv.hline(19, 44, 8, B_OUT)

    # 2. Tall Vertical Amsterdam Brick Neck (`x=20..43, y=9..31`) framed by white pilasters
    for y in range(9, 32):
        for x in range(20, 44):
            if x in (20, 21, 22):
                c = L_WHT if x == 20 else (L_SUN if x == 21 else L_MID)
            elif x in (41, 42, 43):
                c = L_CRM0 if x == 41 else (L_MID if x == 42 else I2)
            else:
                c = _brick_fill_px(x, y)
            cv.px(x, y, c)

    # Carved white-sandstone baroque claw-piece volutes (`klauwstukken`) flanking neck (`y=15..31`)
    for step_y in range(15, 32):
        out = 2 + (step_y - 15) * 11 // 16  # sweeps 2px -> 13px outward (`x=7..19` and `x=44..56`)
        # Left carved sandstone volute
        lx0 = 20 - out
        for x in range(lx0, 20):
            if x == lx0 or step_y == 15:
                c = L_WHT
            elif x == lx0 + 1:
                c = L_SUN
            elif (x - lx0 >= 3) and (21 <= step_y <= 28) and ((x + step_y) % 4 == 0):
                c = L_SHD0  # carved leaf relief groove
            else:
                c = L_CRM1 if x < 17 else L_MID
            cv.px(x, step_y, c)
        # Right carved sandstone volute
        rx1 = 43 + out
        for x in range(44, rx1 + 1):
            if x == rx1:
                c = I2
            elif step_y == 15 or x == 44:
                c = L_SUN
            elif (rx1 - x >= 3) and (21 <= step_y <= 28) and ((x + step_y) % 4 == 0):
                c = L_SHD0
            else:
                c = L_CRM0 if x < rx1 - 1 else L_MID
            cv.px(x, step_y, c)

    # Twin miniature outer stone obelisk finials on shoulder steps (`x=4..7` and `x=56..59`, `y=23..31`)
    for fx0 in (4, 56):
        cv.hline(fx0 + 1, fx0 + 2, 23, G_GOLD)
        cv.rect(fx0 + 1, 24, fx0 + 2, 26, L_WHT if fx0 == 4 else L_SUN)
        cv.rect(fx0, 27, fx0 + 3, 31, L_SUN if fx0 == 4 else L_CRM0)
        cv.vline(fx0 + 3, 27, 31, L_SHD0)

    # 3. Full-width opaque lower neck-gable frieze (`y=32..47`, `OOOO` `0..63`)
    for y in range(32, 48):
        for x in range(64):
            if y == 32:
                c = L_WHT if 2 <= x <= 61 else I1
            elif y == 44:
                c = L_WHT
            elif y == 45:
                c = L_SUN if x < 48 else L_CRM0
            elif y == 46:
                c = L_MID
            elif y == 47:
                c = B_OUT
            elif x in (0, 1):
                c = I1 if x == 0 else L_MID
            elif x in (62, 63):
                c = B_OUT if x == 63 else I1
            elif x in (2, 3, 4, 20, 21, 42, 43, 59, 60, 61):
                # Continuous limestone pilasters down to main cornice
                is_hi = x in (2, 20, 42, 59)
                c = L_WHT if is_hi else (L_SUN if x < 45 else L_MID)
            else:
                c = _brick_fill_px(x, y)
            cv.px(x, y, c)

    # 4. Tall Neck Attic Hoist Shutter + Integrated Top Hoist Beam (`x=25..38, y=10..40`)
    # Projecting oak hoist beam right under neck pediment (`x=30..33, y=9..14`)
    cv.rect(30, 9, 33, 13, W1)
    cv.rect(31, 10, 32, 14, W_HI)
    cv.px(31, 10, G_PALE)
    cv.hline(30, 32, 15, I7)  # forged iron cargo hook
    # White-framed attic shuttered oval/arch loft window (`x=26..37, y=17..40`)
    cv.hline(27, 36, 17, L_WHT)
    cv.rect(26, 18, 37, 40, L_CRM0)
    cv.vline(26, 18, 40, L_WHT)
    cv.vline(37, 18, 40, L_SHD0)
    # Upper glazed semicircular fanlight (`y=19..24`) + lower crimson-and-oak loft shutter (`y=25..39`)
    cv.rect(27, 19, 36, 24, GL1)
    cv.px(28, 20, L_WHT)
    cv.px(29, 21, GL_MIST)
    cv.vline(31, 19, 24, L_SUN)
    cv.hline(27, 36, 24, L_WHT)
    cv.rect(27, 25, 36, 39, W3)
    for sy in range(26, 39):
        cv.hline(28, 30, sy, B_RED2 if sy < 33 else W5)
        cv.hline(33, 35, sy, B_RED0 if sy < 33 else W4)
    cv.vline(31, 25, 39, W1)
    cv.vline(32, 25, 39, W6)
    cv.hline(25, 38, 40, L_WHT)
    cv.hline(25, 38, 41, B_OUT)

    # Carved stone cartouche panels in side spandrels (`x=9..15` and `x=48..54`, `y=35..41`)
    for cx0 in (9, 48):
        cv.rect(cx0, 35, cx0 + 6, 41, L_CRM1)
        cv.hline(cx0, cx0 + 6, 35, L_WHT)
        cv.rect(cx0 + 1, 36, cx0 + 5, 40, B_MID1)
        cv.rect(cx0 + 2, 37, cx0 + 4, 39, G_GOLD if cx0 == 9 else L_SUN)

    return cv.to_image()


def _make_brick_parapet_n() -> Image.Image:
    """`1x1` (`16x16`) Crisp Hanseatic red-brick north parapet with white limestone
    coping stone (`y=0..5` transparent sky, `y=6..15` opaque — matches `rd_parapet_north_m_1x1`).
    """
    cv = GridCanvas(1, 1)
    # y=6..9: Dressed white limestone coping slab with sunlit bevel & block joints
    cv.hline(0, 15, 6, I2)
    cv.hline(0, 15, 7, L_WHT)
    cv.hline(0, 15, 8, L_SUN)
    cv.hline(0, 15, 9, L_MID)
    for jx in (7, 15):
        cv.px(jx, 7, L_CRM1)
        cv.px(jx, 8, L_SHD0)
        cv.px(jx, 9, L_SHD1)
    # y=10..15: Inner Hanseatic red-brick parapet courses + cast shadow onto flat deck
    cv.hline(0, 15, 10, B_HI)
    cv.hline(0, 15, 11, B_RED1)
    cv.hline(0, 15, 12, B_SHD1)
    cv.hline(0, 15, 13, B_HI)
    cv.hline(0, 15, 14, B_MID0)
    cv.hline(0, 15, 15, B_OUT)
    for mx in (3, 11):
        cv.px(mx, 10, L_SHD0)
        cv.px(mx, 11, B_SHD1)
    for mx in (7, 15):
        cv.px(mx, 13, L_SHD0)
        cv.px(mx, 14, B_SHD1)
    return cv.to_overlay_image()


def _make_brick_parapet_s() -> Image.Image:
    """`1x1` (`16x16`) Crisp Hanseatic red-brick south parapet with white limestone
    coping stone (`y=0..7` transparent over slab, `y=8..15` opaque — matches `rd_parapet_south_m_1x1`).
    """
    cv = GridCanvas(1, 1)
    # y=8..10: Crisp white limestone coping stone cap seen from 3/4 south front
    cv.hline(0, 15, 8, I2)
    cv.hline(0, 15, 9, L_WHT)
    cv.hline(0, 15, 10, L_CRM0)
    for jx in (7, 15):
        cv.px(jx, 9, L_MID)
        cv.px(jx, 10, L_SHD0)
    # y=11..13: Two crisp red-brick parapet courses with Flemish mortar headers
    cv.hline(0, 15, 11, B_HI)
    cv.hline(0, 15, 12, B_RED0)
    cv.hline(0, 15, 13, L_SUN)  # narrow white limestone drip stringcourse
    for mx in (2, 6, 10, 14):
        cv.px(mx, 11, L_CRM1 if mx % 4 == 2 else B_MID1)
        cv.px(mx, 12, B_SHD1)
    # y=14..15: Molded stone underside + deep burgundy-brick cornice shadow
    cv.hline(0, 15, 14, L_SHD0)
    cv.hline(0, 15, 15, B_OUT)
    return cv.to_overlay_image()


def _make_win_dutch_cross_2w() -> Image.Image:
    """`2x2` (`32x32`) White-mullioned Dutch cross-bar casement window (`kruiskozijn`)
    with brick-and-limestone voussoir relieving arch & classic Dutch green/crimson shutters!
    """
    cv = GridCanvas(2, 2)

    # 1. Stepped brick & white-limestone relieving arch (`ontlastingsboog`, `x=6..25, y=2..5`)
    cv.hline(9, 22, 2, B_RED2)
    cv.hline(7, 24, 3, B_RED1)
    cv.hline(6, 25, 4, B_MID0)
    # White limestone keystone (`x=15..16, y=2..4`) + alternating stone voussoir blocks
    cv.rect(15, 2, 16, 4, L_WHT)
    for vx in (9, 10, 21, 22):
        cv.px(vx, 3, L_SUN)
        cv.px(vx, 4, L_CRM0)
    cv. rect(6, 4, 7, 5, L_SUN)
    cv.rect(24, 4, 25, 5, L_CRM0)

    # 2. Crisp white-painted stone outer frame & crossbars (`x=7..24, y=5..26`)
    cv.rect(7, 5, 24, 26, L_WHT)
    cv.vline(24, 5, 26, L_MID)
    cv.hline(7, 24, 5, L_WHT)

    # Upper leaded dark-indigo glass transoms (`x=9..14` and `x=17..22`, `y=7..13`)
    for gx0 in (9, 17):
        cv.rect(gx0, 7, gx0 + 5, 13, GL0)
        cv.rect(gx0 + 1, 8, gx0 + 4, 12, GL2)
        # Leaded diamond lattice & sky glint
        cv.px(gx0 + 1, 8, L_WHT)
        cv.px(gx0 + 2, 9, GL_MIST)
        cv.px(gx0 + 3, 10, GL_HI)
        cv.px(gx0 + 1, 11, GL_HI)

    # Horizontal stone transom bar (`y=14..15`) & vertical center mullion (`x=15..16`)
    cv.rect(8, 14, 23, 15, L_WHT)
    cv.hline(8, 23, 15, L_CRM1)
    cv.rect(15, 6, 16, 25, L_WHT)
    cv.vline(16, 6, 25, L_CRM0)

    # Lower warm candlelit casement panes (`x=9..14` and `x=17..22`, `y=16..25`)
    for gx0 in (9, 17):
        cv.rect(gx0, 16, gx0 + 5, 25, W2)
        for py in range(17, 25):
            for px in range(gx0 + 1, gx0 + 5):
                if py == 21:
                    c = L_CRM0  # thin glazing bar
                elif py <= 19:
                    c = G_PALE if px <= gx0 + 2 else G_GOLD
                else:
                    c = G_GOLD if px <= gx0 + 2 else G_AMB
                cv.px(px, py, c)

    # 3. Flanking half-height Dutch Red-and-Green Wooden Shutters (`x=2..6` and `x=25..29`, `y=14..25`)
    for sx0, is_left in ((2, True), (25, False)):
        cv.rect(sx0, 14, sx0 + 4, 25, I0)
        # Canal-green outer stile (`GR0..GR2`) + crimson-red inner hourglass/bevel (`B_CRIM`/`B_RED2`)
        cv.rect(sx0 + 1, 15, sx0 + 3, 24, GR2 if is_left else GR1)
        cv.hline(sx0 + 1, sx0 + 3, 15, GR_HI if is_left else GR2)
        cv.rect(sx0 + 1, 17, sx0 + 3, 19, B_CRIM if is_left else B_RED2)
        cv.rect(sx0 + 1, 21, sx0 + 3, 23, B_RED2 if is_left else B_MID0)
        cv.px(sx0 + 2, 18, L_SUN)  # tiny white Dutch diamond pip!
        cv.px(sx0 + 2, 22, L_CRM0)

    # 4. Projecting White Limestone Sill & Brick Cast Shadow (`x=5..26, y=26..29`)
    cv.hline(5, 26, 26, L_WHT)
    cv.hline(5, 26, 27, L_CRM0)
    cv.hline(6, 26, 28, L_SHD0)
    cv.hline(6, 27, 29, B_OUT)

    return cv.to_overlay_image()


def _make_roof_hoist_beam_1x2() -> Image.Image:
    """`1x2` (`16x32`) Projecting seasoned-oak warehouse cargo hoist beam (`hijsbalk`),
    wrought-iron stay rod, spoked iron pulley wheel & golden hemp rope hook!
    """
    cv = GridCanvas(1, 2)

    # Carved stone wall corbel & iron mounting plate (`x=4..11, y=3..13`)
    cv.rect(4, 3, 11, 13, I0)
    cv.rect(5, 4, 10, 12, L_CRM0)
    cv.hline(5, 10, 4, L_WHT)
    cv.vline(5, 4, 12, L_WHT)
    cv.vline(10, 4, 12, L_SHD0)

    # Diagonal wrought-iron stay chain from top plate down to beam tip (`y=4..9`)
    cv.px(6, 5, I1)
    cv.px(7, 6, I3)
    cv.px(8, 6, I6)

    # Projecting heavy oak hoist beam in 3/4 foreshortened view (`x=5..10, y=7..16`)
    cv.rect(5, 7, 10, 16, W0)
    cv.rect(6, 8, 9, 15, W6)
    cv.hline(6, 9, 8, G_PALE)
    cv.hline(6, 9, 9, W_HI)
    cv.vline(6, 8, 15, W_HI)
    cv.vline(9, 8, 15, W3)
    # Iron end-collar & bolted front cap (`x=6..9, y=13..15`)
    cv.rect(6, 13, 9, 15, I2)
    cv.hline(6, 9, 13, I7)
    cv.px(7, 14, L_WHT)

    # Round iron pulley sheave (`x=6..9, y=16..19`)
    cv.rect(6, 16, 9, 19, I1)
    cv.rect(7, 17, 8, 18, I6)
    cv.px(7, 17, L_WHT)

    # Taut golden hemp hoist rope (`x=7..8, y=20..26`) + forged steel cargo hook (`y=26..29`)
    for ry in range(20, 27):
        cv.px(7, ry, G_PALE if ry % 2 == 0 else G_GOLD)
        cv.px(8, ry, W2)
    cv.hline(6, 9, 26, I6)
    cv.px(6, 27, I7)
    cv.px(9, 27, I2)
    cv.px(6, 28, L_WHT)
    cv.hline(7, 9, 28, I6)
    cv.px(8, 29, I0)

    return cv.to_overlay_image()


def _make_sign_tulip_guild_1x1() -> Image.Image:
    """`1x1` (`16x16`) Hanging Dutch merchant guild sign with wrought-iron scroll arm
    and golden-crimson tulip emblem on a royal-indigo shield!
    """
    cv = GridCanvas(1, 1)

    # Wrought-iron wall mount (`x=1..2, y=1..9`) & horizontal scroll arm (`x=2..14, y=2..3`)
    cv.vline(1, 1, 9, I0)
    cv.vline(2, 2, 8, I3)
    cv.hline(2, 13, 2, I1)
    cv.hline(2, 12, 3, I0)
    cv.px(13, 1, G_GOLD)
    cv.px(14, 2, G_PALE)
    cv.px(13, 3, W7)
    # Twin brass suspension rings (`x=5` and `x=11`, `y=4`)
    cv.px(5, 4, G_GOLD)
    cv.px(11, 4, G_GOLD)

    # Ornate Dutch Merchant Shield (`x=3..13, y=5..14`)
    cv.rect(3, 5, 13, 12, W1)
    cv.hline(4, 12, 13, W1)
    cv.hline(6, 10, 14, I0)
    # Burnished gold rim + deep royal-indigo enamel field
    cv.rect(4, 5, 12, 12, G_GOLD)
    cv.hline(4, 12, 5, G_PALE)
    cv.rect(5, 6, 11, 11, GL2)
    cv.hline(6, 10, 12, GL3)

    # Iconic 3-petal Golden & Crimson Dutch Tulip (`x=6..10, y=6..12`)
    cv.px(6, 7, G_GOLD)
    cv.px(8, 6, L_WHT)
    cv.px(10, 7, G_GOLD)
    cv.hline(6, 10, 8, G_PALE)
    cv.px(8, 7, B_CRIM)
    cv.px(7, 8, B_CRIM)
    cv.px(9, 8, B_CRIM)
    cv.hline(7, 9, 9, G_GOLD)
    # Green stem & twin tulip leaves (`y=10..12`)
    cv.vline(8, 10, 12, GR_HI)
    cv.px(6, 10, GR2)
    cv.px(7, 11, GR3)
    cv.px(10, 10, GR1)
    cv.px(9, 11, GR2)

    return cv.to_overlay_image()


def _make_win_spice_shutter_2w() -> Image.Image:
    """`2x2` (`32x32`) Authentic Hanseatic/Dutch spice-warehouse double loading loft
    shutter (`pakhuisluiken`) with red-and-white hourglass markings & iron strap hinges!
    """
    cv = GridCanvas(2, 2)

    # Dressed white limestone lintel arch & jambs (`x=4..27, y=3..28`)
    cv.hline(6, 25, 3, L_WHT)
    cv.hline(5, 26, 4, L_SUN)
    cv.rect(15, 2, 16, 4, L_WHT)  # center keystone
    cv.rect(5, 5, 26, 26, L_CRM0)
    cv.vline(5, 5, 26, L_WHT)
    cv.vline(26, 5, 26, L_SHD0)

    # Recessed iron-framed oak warehouse loft opening (`x=7..24, y=6..25`)
    cv.rect(7, 6, 24, 25, W0)

    # Left (`x=8..15`) & Right (`x=16..23`) Dutch Diaper-Painted Shutters
    for lx0, is_left in ((8, True), (16, False)):
        base_r = B_RED2 if is_left else B_RED0
        hi_w = L_SUN if is_left else L_CRM1
        cv.rect(lx0, 7, lx0 + 7, 24, base_r)
        # Classic Dutch hourglass/diamond white triangles top & bottom
        for dy in range(4):
            span_l = lx0 + 1 + dy
            span_r = lx0 + 6 - dy
            if span_l <= span_r:
                cv.hline(span_l, span_r, 8 + dy, hi_w)
                cv.hline(span_l, span_r, 23 - dy, hi_w)
        # Center emerald-green diamond medallion (`y=14..17`)
        cv.hline(lx0 + 3, lx0 + 4, 14, GR_HI)
        cv.hline(lx0 + 2, lx0 + 5, 15, GR2 if is_left else GR1)
        cv.hline(lx0 + 2, lx0 + 5, 16, GR1 if is_left else GR0)
        cv.hline(lx0 + 3, lx0 + 4, 17, GR0)
        # Outer dark timber frame bevel
        cv.vline(lx0, 7, 24, W2)
        cv.vline(lx0 + 7, 7, 24, W1)

    # Center vertical meeting seam + heavy iron drop-bar latch (`x=14..17, y=15..16`)
    cv.vline(15, 6, 25, I0)
    cv.hline(13, 18, 15, I7)
    cv.hline(13, 18, 16, I1)

    # Heavy forged iron strap hinges (`y=9` and `y=21`)
    for hy in (9, 21):
        cv.hline(6, 12, hy, I1)
        cv.hline(19, 25, hy, I1)
        cv.px(7, hy, I7)
        cv.px(10, hy, I6)
        cv.px(21, hy, I6)
        cv.px(24, hy, I5)

    # Heavy projecting stone loading sill with iron wear-plate (`x=4..27, y=26..29`)
    cv.hline(4, 27, 26, L_WHT)
    cv.hline(10, 21, 26, I7)  # iron rub-plate for cargo sacks
    cv.hline(4, 27, 27, L_MID)
    cv.hline(5, 27, 28, B_OUT)

    return cv.to_overlay_image()


def author_c25_parts() -> list[Path]:
    """Generate and strictly verify all 8 `c25_*` Hanseatic brick modular parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    authored: list[tuple[str, Image.Image, bool]] = [
        ("c25_dutch_bell_gable_4x3.png", _make_dutch_bell_gable_4x3(), True),
        ("c25_dutch_neck_gable_4x3.png", _make_dutch_neck_gable_4x3(), True),
        ("c25_brick_parapet_n.png", _make_brick_parapet_n(), False),
        ("c25_brick_parapet_s.png", _make_brick_parapet_s(), False),
        ("c25_win_dutch_cross_2w.png", _make_win_dutch_cross_2w(), False),
        ("c25_roof_hoist_beam_1x2.png", _make_roof_hoist_beam_1x2(), False),
        ("c25_sign_tulip_guild_1x1.png", _make_sign_tulip_guild_1x1(), False),
        ("c25_win_spice_shutter_2w.png", _make_win_spice_shutter_2w(), False),
    ]
    saved: list[Path] = []
    for fname, im, chk_dark in authored:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=chk_dark))
    return saved


# =============================================================================
# PART B — ASSEMBLE 10 DISTINCT HANSEATIC / DUTCH BRICK BUILDINGS (`cat: "town"`)
# =============================================================================

COMMON_DUTCH_BRICK_TAGS = [
    "버들항",
    "적벽돌",
    "계단박공",
    "한자동맹",
    "북해",
    "평지붕",
    "단차",
    "운하도시",
    "암스테르담",
    "뤼베크",
    "dutch",
    "hanseatic",
    "brick",
    "stepped-gable",
    "flatroof",
    "canal-house",
    "flemish",
    "north-sea",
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


def _brick_flat_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slab_pair: tuple[str, str],
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
    marble_coping: bool = False,
) -> list[dict[str, Any]]:
    """Stamp a `w × (deck_rows+1)` flat-roof parapet volume with `c25_brick_parapet_n/s`."""
    assert w >= 3 and deck_rows >= 1
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    n_mid = "c19_parapet_marble_n" if marble_coping else "c25_brick_parapet_n"
    s_mid = "c19_parapet_marble_s" if marble_coping else "c25_brick_parapet_s"

    stamps: list[dict[str, Any]] = [
        {"part": "rd_parapet_north_nw_1x1" if west_parapet else n_mid, "x": x0, "y": y_north},
        *[{"part": n_mid, "x": cx, "y": y_north} for cx in range(x0 + 1, x1)],
        {"part": "rd_parapet_north_ne_1x1" if east_parapet else n_mid, "x": x1, "y": y_north},
        *[
            {"part": slab_pair[(cx + cy) % 2], "x": cx, "y": cy}
            for cy in range(y_north + 1, y_south + 1)
            for cx in range(x0, x1 + 1)
        ],
    ]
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


def _crimson_wall_2f(x: int, y: int, w: int, *, left_quoin: bool = True, right_quoin: bool = True) -> dict[str, Any]:
    return {
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": "cf_wall_crimson_l" if left_quoin else "cf_wall_crimson_mA",
        "mids": ["cf_wall_crimson_mA", "cf_wall_crimson_mB"],
        "right": "cf_wall_crimson_r" if right_quoin else "cf_wall_crimson_mB",
    }


def _crimson_wall_1f(x: int, y: int, w: int, *, left_quoin: bool = True, right_quoin: bool = True) -> dict[str, Any]:
    return {
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": "cf_wall_crimson_pl" if left_quoin else "cf_wall_crimson_pmA",
        "mids": ["cf_wall_crimson_pmA", "cf_wall_crimson_pmB"],
        "right": "cf_wall_crimson_pr" if right_quoin else "cf_wall_crimson_pmB",
    }


def _brick_frieze_span(x: int, y: int, w: int, *, left_cap: bool = True, right_cap: bool = True) -> dict[str, Any]:
    return {
        "macro": "band_span",
        "x": x,
        "y": y,
        "w": w,
        "left": "tc2_frieze_brick_l" if left_cap else "tc2_frieze_brick_mA",
        "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB"],
        "right": "tc2_frieze_brick_r" if right_cap else "tc2_frieze_brick_mB",
    }


def _stone_band_span(x: int, y: int, w: int, *, left_cap: bool = True, right_cap: bool = True) -> dict[str, Any]:
    return {
        "macro": "band_span",
        "x": x,
        "y": y,
        "w": w,
        "left": "ge_band_stone_l" if left_cap else "ge_band_stone_m",
        "mids": ["ge_band_stone_m"],
        "right": "ge_band_stone_r" if right_cap else "ge_band_stone_m",
    }


def _slate_roof_4w(x: int, y: int) -> list[dict[str, Any]]:
    """True 3/4 dark North Sea slate hipped backing roof behind a `4x3` gable."""
    return [
        {"part": "bg_roof_l", "x": x, "y": y},
        {"part": "bg_roof_r", "x": x + 2, "y": y},
    ]


def build_10_dutch_brick_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    slate_slabs = ("c11_slab_slate_a", "c11_slab_slate_b")
    copper_slabs = ("c12_roof_copper_flat_a", "c12_roof_copper_flat_b")

    # =========================================================================
    # 01. `c25_narrow_amsterdam_house` — 암스테르담풍 협소 목박공 주택 (4×11, medium)
    # Ultra-narrow 3-story + attic Amsterdam canal house crowned with carved
    # limestone volute neck-gable (`c25_dutch_neck_gable_4x3`) & hoist beam!
    # =========================================================================
    buildings.append({
        "id": "c25_narrow_amsterdam_house",
        "name": "암스테르담풍 협소 목박공 주택",
        "enName": "Narrow Amsterdam Neck-Gable Canal House",
        "description": "운하 세금을 아끼기 위해 폭 4칸으로 높게 솟아오른 암스테르담식 적벽돌 상인 주택. 백색 사암 소용돌이 조각이 감싸는 목박공(Halsgevel)과 지붕 화물 도르래 보가 정통 북해 운하가의 정취를 살린다.",
        "cat": "town",
        "interior": ["house", "living"],
        "tags": [
            *COMMON_DUTCH_BRICK_TAGS,
            "목박공", "협소주택", "운하주택", "타운하우스", "민가", "주택",
            "neck-gable", "halsgevel", "narrow-house", "amsterdam", "townhouse",
        ],
        "width": 4,
        "height": 11,
        "stamps": [
            {"part": "c01_chimney_brick_cottage_1x2", "x": 1, "y": 0},
            *_slate_roof_4w(0, 1),
            {"part": "c25_dutch_neck_gable_4x3", "x": 0, "y": 1},
            # 3F Dutch Cross-Window Salon (`y=4..5`) + Limestone Floor Band (`y=6`)
            _crimson_wall_2f(0, 4, 4),
            {"part": "c25_win_dutch_cross_2w", "x": 1, "y": 4},
            _stone_band_span(0, 6, 4),
            # 2F Piano Nobile with wrought-iron Juliette balcony (`y=7..8`)
            _crimson_wall_2f(0, 7, 4),
            {"part": "bg_win_balcony_2w", "x": 1, "y": 7},
            # 1F Limestone-Plinth Canal Stoop (`y=9..10`)
            _crimson_wall_1f(0, 9, 4),
            {"part": "c25_sign_tulip_guild_1x1", "x": 0, "y": 9},
            {"part": "bg_win_merchant_1w", "x": 1, "y": 9},
            {"part": "cavity_single_1x2", "x": 2, "y": 9},
            {"part": "addon_lantern_lit", "x": 3, "y": 9},
        ],
        "doorEvents": [_single_oak_door(2, 9)],
    })

    # =========================================================================
    # 02. `c25_bell_gable_merchant` — 종박공 북해 상인 저택 (8×10, large)
    # `#026` Flagship Kinship: Forward Left 4w Scrolled Dutch Bell-Gable Mansion
    # (`x=0..3, y=0..9`, baseline `y=9`) + Recessed Right 4w Flat-Roof Brick
    # Counting-House Wing (`x=4..7, y=2..8`, baseline `y=8` = 1 tile north!)
    # =========================================================================
    buildings.append({
        "id": "c25_bell_gable_merchant",
        "name": "종박공 북해 상인 저택",
        "enName": "Dutch Bell-Gable Merchant Townhouse",
        "description": "우아한 S자 곡선 백석 테두리와 화물 도르래가 달린 종박공(Klokgevel) 본채 옆으로, 한 칸 북쪽으로 물러선 적벽돌 평지붕 회계 별채가 맞물린 북해 대상인의 저택 겸 상점.",
        "cat": "town",
        "interior": ["house", "shop"],
        "tags": [
            *COMMON_DUTCH_BRICK_TAGS,
            "종박공", "상인저택", "상관", "상점", "회계소",
            "bell-gable", "klokgevel", "merchant-house", "counting-house",
        ],
        "width": 8,
        "height": 10,
        "stamps": [
            # --- Recessed Right 4w Flat-Parapet Brick Office Wing (`x=4..7, y=2..8`, baseline `y=8`) ---
            *_brick_flat_parapet_deck(4, 2, 4, 2, slate_slabs, west_parapet=False, east_parapet=True),
            {"part": "c11_roof_skylight_2x1", "x": 4, "y": 3},
            {"part": "c25_roof_hoist_beam_1x2", "x": 6, "y": 3},
            _crimson_wall_2f(4, 5, 4, left_quoin=False, right_quoin=True),
            {"part": "c25_win_dutch_cross_2w", "x": 5, "y": 5},
            _crimson_wall_1f(4, 7, 4, left_quoin=False, right_quoin=True),
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
            {"part": "tc_win_shop_awning_2w", "x": 5, "y": 7},
            {"part": "c02_addon_goods_crates_2x1", "x": 5, "y": 8},

            # --- Forward Left 4w Scrolled Bell-Gable Mansion (`x=0..3, y=0..9`, baseline `y=9`) ---
            *_slate_roof_4w(0, 0),
            {"part": "c25_dutch_bell_gable_4x3", "x": 0, "y": 0},
            _crimson_wall_2f(0, 3, 4),
            {"part": "bg_win_arch_lit_2w", "x": 1, "y": 3},
            _crimson_wall_2f(0, 5, 4),
            {"part": "c25_win_dutch_cross_2w", "x": 1, "y": 5},
            _stone_band_span(0, 7, 4),
            _crimson_wall_1f(0, 8, 4),
            {"part": "c25_sign_tulip_guild_1x1", "x": 0, "y": 8},
            {"part": "cavity_arch_2x2", "x": 1, "y": 8},
            {"part": "addon_lantern_lit", "x": 3, "y": 8},
        ],
        "doorEvents": [_arch_iron_door(1, 8)],
    })

    # =========================================================================
    # 03. `c25_twin_gable_spice_depot` — 쌍계단박공 한자 향신료 창고 (10×11, large)
    # `#027` Twin-Gable Kinship: Twin forward 4w stepped/bell brick pakhuis towers
    # (`x=0..3` & `x=6..9`, baseline `y=10`) with hoist beams & red-white spice
    # shutters flanking a recessed flat-parapet central loading bay (`x=4..5`, `y=9`)!
    # =========================================================================
    buildings.append({
        "id": "c25_twin_gable_spice_depot",
        "name": "쌍계단박공 한자 향신료 창고",
        "enName": "Twin-Gable Hanseatic Spice Warehouse",
        "description": "계단박공과 종박공을 나란히 세운 쌍둥이 적벽돌 창고동 사이에 한 칸 후퇴한 평지붕 하역 중정을 둔 한자동맹 향신료 창고(Pakhuis). 홍백 모래시계 무늬 다락 덧문과 도르래 보가 이국적인 교역항의 활기를 전한다.",
        "cat": "town",
        "interior": ["warehouse", "storeroom"],
        "tags": [
            *COMMON_DUTCH_BRICK_TAGS,
            "향신료창고", "쌍박공", "창고", "하역장", "물류창고", "무역창고",
            "warehouse", "spice-depot", "pakhuis", "twin-gable", "storeroom",
        ],
        "width": 10,
        "height": 11,
        "stamps": [
            # --- Recessed Center Bridged Flat-Parapet Loading Link (`x=3..6` behind `0..3` & `6..9`, `y=3..9`) ---
            *_brick_flat_parapet_deck(3, 3, 4, 1, slate_slabs, west_parapet=False, east_parapet=False),
            {"part": "c25_roof_hoist_beam_1x2", "x": 4, "y": 3},
            _crimson_wall_2f(3, 5, 4, left_quoin=False, right_quoin=False),
            {"part": "bg_win_arch_lit_2w", "x": 4, "y": 5},
            _stone_band_span(3, 7, 4, left_cap=False, right_cap=False),
            _crimson_wall_1f(3, 8, 4, left_quoin=False, right_quoin=False),
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 8},
            {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 6},
            {"part": "cavity_double_2x2", "x": 4, "y": 8},
            # Walkable cobblestone loading court approach (`x=4..5, y=10`)
            {"part": "tc2_courtyard_floor_mA", "x": 4, "y": 10},
            {"part": "tc2_courtyard_floor_mB", "x": 5, "y": 10},

            # --- Forward Left 4w Crowstep Spice Tower (`x=0..3, y=0..10`, baseline `y=10`) ---
            {"part": "c01_chimney_brick_cottage_1x2", "x": 1, "y": 0},
            *_slate_roof_4w(0, 1),
            {"part": "bg_stepped_gable_4w", "x": 0, "y": 1},
            _crimson_wall_2f(0, 4, 4),
            {"part": "c25_win_spice_shutter_2w", "x": 1, "y": 4},
            _stone_band_span(0, 6, 4),
            _crimson_wall_2f(0, 7, 4),
            {"part": "c25_win_spice_shutter_2w", "x": 1, "y": 7},
            _crimson_wall_1f(0, 9, 4),
            {"part": "mc_win_cellar_grate_1w", "x": 1, "y": 9},
            {"part": "mc_win_cellar_grate_1w", "x": 2, "y": 9},
            {"part": "c04_addon_grain_sacks_2x1", "x": 1, "y": 10},

            # --- Forward Right 4w Bell-Gable Tea & Pepper Tower (`x=6..9, y=0..10`, baseline `y=10`) ---
            {"part": "c01_chimney_brick_cottage_1x2", "x": 8, "y": 0},
            *_slate_roof_4w(6, 1),
            {"part": "c25_dutch_bell_gable_4x3", "x": 6, "y": 1},
            _crimson_wall_2f(6, 4, 4),
            {"part": "c25_win_spice_shutter_2w", "x": 7, "y": 4},
            _stone_band_span(6, 6, 4),
            _crimson_wall_2f(6, 7, 4),
            {"part": "c25_win_spice_shutter_2w", "x": 7, "y": 7},
            _crimson_wall_1f(6, 9, 4),
            {"part": "c14_sign_tea_spice_1x1", "x": 6, "y": 9},
            {"part": "mc_win_cellar_grate_1w", "x": 7, "y": 9},
            {"part": "mc_win_cellar_grate_1w", "x": 8, "y": 9},
            {"part": "c02_addon_goods_crates_2x1", "x": 7, "y": 10},
        ],
        "doorEvents": [_double_oak_door(4, 8)],
    })

    # =========================================================================
    # 04. `c25_hanseatic_weigh_house` — 한자동맹 계량소·교역회관 (12×10, large)
    # Symmetrical civic *Waag*: Recessed 12w copper-slate flat-parapet weigh wings
    # (`y=2..8`, baseline `y=8`) + Forward Center 4w Stepped-Gable Weigh Portico
    # (`x=4..7, y=0..9`, baseline `y=9` = +1 tile south!)
    # =========================================================================
    buildings.append({
        "id": "c25_hanseatic_weigh_house",
        "name": "한자동맹 계량소·교역회관",
        "enName": "Hanseatic Civic Weigh House (Waag)",
        "description": "공정한 도량형과 관세를 관장하는 한자동맹 도시의 공식 계량소(Waag). 동판·청석 평지붕 좌우 계량 익랑 앞으로 백석 테두리 계단박공 중앙 포티코가 한 칸 당당히 돌출되어 공신력을 드러낸다.",
        "cat": "town",
        "interior": ["great_hall", "waiting_room"],
        "tags": [
            *COMMON_DUTCH_BRICK_TAGS,
            "계량소", "교역회관", "세관", "상공회의소", "시청사", "길드회관",
            "weigh-house", "waag", "customs-hall", "trade-hall", "civic",
        ],
        "width": 12,
        "height": 10,
        "stamps": [
            # --- Recessed 12w Flat-Parapet Brick Weigh Wings (`x=0..11, y=2..8`, baseline `y=8`) ---
            *_brick_flat_parapet_deck(0, 2, 12, 2, copper_slabs),
            {"part": "c12_roof_cargo_hoist_2x2", "x": 1, "y": 2},
            {"part": "c12_roof_lantern_cupola_2x2", "x": 9, "y": 2},
            _crimson_wall_2f(0, 5, 12),
            {"part": "c25_win_dutch_cross_2w", "x": 1, "y": 5},
            {"part": "c25_win_dutch_cross_2w", "x": 9, "y": 5},
            _crimson_wall_1f(0, 7, 12),
            {"part": "c19_sign_scales_law_1x1", "x": 0, "y": 7},
            {"part": "c25_win_spice_shutter_2w", "x": 1, "y": 7},
            {"part": "c25_win_spice_shutter_2w", "x": 9, "y": 7},
            {"part": "c07_sign_guild_crest_1x1", "x": 11, "y": 7},
            # Vertical AO shadow seams flanking the projecting center portico
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 7},

            # --- Forward Center 4w Stepped-Gable Civic Portico (`x=4..7, y=0..9`, baseline `y=9`) ---
            *_slate_roof_4w(4, 0),
            {"part": "bg_stepped_gable_4w", "x": 4, "y": 0},
            _crimson_wall_2f(4, 3, 4),
            {"part": "bg_win_arch_lit_2w", "x": 5, "y": 3},
            _crimson_wall_2f(4, 5, 4),
            {"part": "tc2_banner_guild_1x2", "x": 4, "y": 5},
            {"part": "rm_win_juliette_lit_2w", "x": 5, "y": 5},
            {"part": "tc2_banner_crest_alt_1x2", "x": 7, "y": 5},
            _stone_band_span(4, 7, 4),
            _crimson_wall_1f(4, 8, 4),
            {"part": "addon_lantern_lit", "x": 4, "y": 8},
            {"part": "cavity_arch_2x2", "x": 5, "y": 8},
            {"part": "addon_lantern_lit", "x": 7, "y": 8},
        ],
        "doorEvents": [_arch_iron_door(5, 8)],
    })

    # =========================================================================
    # 05. `c25_brick_clock_guild` — 적벽돌 시계박공 길드관 (10×11, large)
    # Forward Left 4w Crowstep Brick Clock-Tower Hall (`x=0..3, y=0..10`, with
    # dead-center `c07_clockface_2x2`) + Recessed Right 6w Flat-Slate Parapet
    # Council Annex (`x=4..9, y=2..9`, baseline `y=9` = 1 tile north!)
    # =========================================================================
    buildings.append({
        "id": "c25_brick_clock_guild",
        "name": "적벽돌 시계박공 길드관",
        "enName": "Brick Clock-Gable Merchant Guildhall",
        "description": "황금 시계판이 박힌 4칸 계단박공 시계탑 본관과 한 칸 북쪽으로 물러선 6칸 청석 평지붕 회의 별관이 결합된 한자 상인 길드관. 항구와 시장의 표준 시각을 알리는 랜드마크 회관이다.",
        "cat": "town",
        "interior": ["great_hall"],
        "tags": [
            *COMMON_DUTCH_BRICK_TAGS,
            "시계박공", "길드관", "상인길드", "시계탑", "회관", "길드",
            "clock-guild", "guildhall", "clocktower", "merchant-guild",
        ],
        "width": 10,
        "height": 11,
        "stamps": [
            # --- Recessed Right 6w Flat-Slate Parapet Council Annex (`x=4..9, y=2..9`, baseline `y=9`) ---
            *_brick_flat_parapet_deck(4, 2, 6, 2, slate_slabs, west_parapet=False, east_parapet=True),
            {"part": "c11_roof_skylight_2x1", "x": 5, "y": 3},
            {"part": "c11_roof_chimney_flat_1x2", "x": 8, "y": 2},
            _crimson_wall_2f(4, 5, 6, left_quoin=False, right_quoin=True),
            {"part": "c25_win_dutch_cross_2w", "x": 5, "y": 5},
            {"part": "c25_win_dutch_cross_2w", "x": 7, "y": 5},
            _stone_band_span(4, 7, 6, left_cap=False, right_cap=True),
            _crimson_wall_1f(4, 8, 6, left_quoin=False, right_quoin=True),
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 8},
            {"part": "bg_win_arch_lit_2w", "x": 5, "y": 8},
            {"part": "bg_win_arch_lit_2w", "x": 7, "y": 8},

            # --- Forward Left 4w Crowstep Clock-Gable Tower (`x=0..3, y=0..10`, baseline `y=10`) ---
            {"part": "ci_crown_weathervane_2x2", "x": 1, "y": 0},
            *_slate_roof_4w(0, 1),
            {"part": "bg_stepped_gable_4w", "x": 0, "y": 1},
            _crimson_wall_2f(0, 4, 4),
            {"part": "c07_clockface_2x2", "x": 1, "y": 4},
            _stone_band_span(0, 6, 4),
            _crimson_wall_2f(0, 7, 4),
            {"part": "bg_win_balcony_2w", "x": 1, "y": 7},
            _crimson_wall_1f(0, 9, 4),
            {"part": "c07_sign_guild_crest_1x1", "x": 0, "y": 9},
            {"part": "cavity_arch_2x2", "x": 1, "y": 9},
            {"part": "addon_lantern_lit", "x": 3, "y": 9},
        ],
        "doorEvents": [_arch_iron_door(1, 9)],
    })

    # =========================================================================
    # 06. `c25_dutch_corner_bakery` — 적벽돌 계단박공 코너 빵집 (10×9, large)
    # `#038` Asymmetric Workshop Kinship (Right-Forward / Left-Recessed!):
    # Recessed Left 5w Flat Brick-Parapet Brick-Oven Annex with tall smokestack
    # (`x=0..4, y=1..7`, baseline `y=7`) + Forward Right 5w Flemish Crowstep
    # Corner Bakery (`x=5..9, y=0..8`, baseline `y=8` = +1 tile south!)
    # =========================================================================
    buildings.append({
        "id": "c25_dutch_corner_bakery",
        "name": "적벽돌 계단박공 코너 빵집",
        "enName": "Stepped-Brick Corner Bakery & Oven Annex",
        "description": "높은 화덕 굴뚝이 솟은 좌측 평지붕 화덕실 별채와 우측 전방으로 한 칸 돌출된 플랑드르 계단박공 매장이 어우러진 코너 빵집(Bakkerij). 고소한 호밀빵과 프레첼 진열창이 길모퉁이를 밝힌다.",
        "cat": "town",
        "interior": ["bakery_shop", "shop"],
        "tags": [
            *COMMON_DUTCH_BRICK_TAGS,
            "빵집", "베이커리", "제과점", "화덕빵집", "코너상가", "상점",
            "bakery", "bakkerij", "bread-shop", "corner-bakery", "oven",
        ],
        "width": 10,
        "height": 9,
        "stamps": [
            # --- Recessed Left 5w Flat Brick-Parapet Oven Wing (`x=0..4, y=1..7`, baseline `y=7`) ---
            *_brick_flat_parapet_deck(0, 2, 5, 2, slate_slabs, west_parapet=True, east_parapet=False),
            {"part": "c04_chimney_smokestack_2x2", "x": 1, "y": 1},
            {"part": "c11_roof_hatch_1x1", "x": 3, "y": 3},
            _stone_band_span(0, 5, 5, left_cap=True, right_cap=False),
            _crimson_wall_1f(0, 6, 5, left_quoin=True, right_quoin=False),
            {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 6},
            {"part": "c04_addon_grain_sacks_2x1", "x": 3, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 5},

            # --- Forward Right 5w Flemish Crowstep Bakery (`x=5..9, y=0..8`, baseline `y=8`) ---
            {"part": "eu_flemish_crowstep_gable_5w", "x": 5, "y": 0},
            _crimson_wall_2f(5, 5, 5),
            {"part": "c25_win_dutch_cross_2w", "x": 6, "y": 5},
            {"part": "tc_win_casement_lit_1w", "x": 8, "y": 5},
            _crimson_wall_1f(5, 7, 5),
            {"part": "c02_sign_bakery_1x1", "x": 5, "y": 7},
            {"part": "cavity_single_1x2", "x": 6, "y": 7},
            {"part": "c02_win_bakery_display_2w", "x": 7, "y": 7},
            {"part": "c15_addon_bistro_awning_2x1", "x": 7, "y": 6},
        ],
        "doorEvents": [_single_oak_door(6, 7)],
    })

    # =========================================================================
    # 07. `c25_brick_corner_tavern` — 북해 적벽돌 코너 선술집 (11×9, large)
    # Warm Amsterdam canal-corner *Bruin Café*: Forward Left 6w Bell-Gable
    # Brick Tavern (`x=0..5, y=0..8`, baseline `y=8`) + Recessed Right 5w
    # Flat-Slate Parapet Dining & Keg Wing (`x=6..10, y=2..7`, baseline `y=7`)!
    # =========================================================================
    buildings.append({
        "id": "c25_brick_corner_tavern",
        "name": "북해 적벽돌 코너 선술집",
        "enName": "North Sea Brick Corner Alehouse",
        "description": "줄무늬 차양과 맥주잔 간판이 내걸린 6칸 종박공 적벽돌 주점 본관 옆으로, 오크통 선반과 덩굴 페르골라 평지붕을 갖춘 5칸 식당 익랑이 단차지게 이어진 북해 선술집.",
        "cat": "town",
        "interior": ["tavern"],
        "tags": [
            *COMMON_DUTCH_BRICK_TAGS,
            "선술집", "주점", "맥주집", "여관", "타번", "코너주점",
            "tavern", "alehouse", "bruin-cafe", "pub", "inn",
        ],
        "width": 11,
        "height": 9,
        "stamps": [
            # --- Recessed Right 5w Flat-Parapet Dining & Keg Wing (`x=6..10, y=2..7`, baseline `y=7`) ---
            *_brick_flat_parapet_deck(6, 2, 5, 2, slate_slabs, west_parapet=False, east_parapet=True),
            {"part": "c12_roof_pergola_2x2", "x": 7, "y": 2},
            _stone_band_span(6, 5, 5, left_cap=False, right_cap=True),
            _crimson_wall_1f(6, 6, 5, left_quoin=False, right_quoin=True),
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
            {"part": "c03_win_warm_hearth_2w", "x": 7, "y": 6},
            {"part": "c03_sign_wine_cask_1x1", "x": 9, "y": 6},
            {"part": "c03_addon_keg_rack_2x1", "x": 7, "y": 7},
            {"part": "c03_addon_tavern_table_2x1", "x": 9, "y": 7},

            # --- Forward Left 6w Bell-Gable Brick Alehouse (`x=0..5, y=0..8`, baseline `y=8`) ---
            {"part": "bg_chimney_2x2", "x": 4, "y": 0},
            {
                "macro": "ridge_span",
                "x": 0, "y": 1, "w": 6,
                "left": "bg_roof_l",
                "mids": ["bg_roof_mA", "bg_roof_mB"],
                "right": "bg_roof_r",
            },
            {"part": "c25_dutch_bell_gable_4x3", "x": 1, "y": 1},
            _crimson_wall_2f(0, 4, 6),
            {"part": "c25_win_dutch_cross_2w", "x": 1, "y": 4},
            {"part": "c25_win_dutch_cross_2w", "x": 3, "y": 4},
            _stone_band_span(0, 6, 6),
            _crimson_wall_1f(0, 7, 6),
            {"part": "c03_sign_mug_1x1", "x": 0, "y": 7},
            {"part": "tc_win_leaded_tavern_2w", "x": 1, "y": 7},
            {"part": "c15_addon_bistro_awning_2x1", "x": 1, "y": 6},
            {"part": "cavity_double_2x2", "x": 3, "y": 7},
            {"part": "c03_addon_lantern_post_1x2", "x": 5, "y": 7},
        ],
        "doorEvents": [_double_oak_door(3, 7)],
    })

    # =========================================================================
    # 08. `c25_dutch_trio_rowhouses` — 3연 북해 박공 연립주택 (13×11, 3 doors!)
    # 3 distinct narrow brick canal houses side-by-side (`4w + 5w + 4w = 13w`):
    # - Left (`x=0..3`, forward `y=10`): Amsterdam Neck Gable + Door #1
    # - Middle (`x=4..8`, recessed `y=9` + cobble stoop `y=10`): Flemish Crowstep Gable + Door #2
    # - Right (`x=9..12`, forward `y=10`): Scrolled Dutch Bell Gable + Door #3
    # =========================================================================
    buildings.append({
        "id": "c25_dutch_trio_rowhouses",
        "name": "3연 북해 박공 연립주택",
        "enName": "Trio of Dutch Gable Canal Rowhouses",
        "description": "목박공·계단박공·종박공 세 가지 정통 북해 박공을 나란히 얹은 3연속 운하 연립주택. 가운데 세대를 한 칸 북쪽으로 물려 돌계단 앞마당과 입체 그림자를 만들고 세 개의 독립 출입문을 갖추었다.",
        "cat": "town",
        "interior": ["house", "living"],
        "tags": [
            *COMMON_DUTCH_BRICK_TAGS,
            "연립주택", "3연주택", "운하연립", "다세대주택", "타운하우스", "민가",
            "rowhouses", "canal-row", "trio-houses", "three-door", "terrace-houses",
        ],
        "width": 13,
        "height": 11,
        "stamps": [
            # --- Middle House B (`x=4..8`, recessed `baseline y=9` + cobble stoop `y=10`) ---
            {"part": "eu_flemish_crowstep_gable_5w", "x": 4, "y": 0},
            _crimson_wall_2f(4, 5, 5),
            {"part": "c25_win_dutch_cross_2w", "x": 5, "y": 5},
            {"part": "ci_win_green_1w", "x": 7, "y": 5},
            _stone_band_span(4, 7, 5),
            _crimson_wall_1f(4, 8, 5),
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 8},
            {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 7},
            {"part": "ci_win_green_1w", "x": 5, "y": 8},
            {"part": "cavity_arch_2x2", "x": 6, "y": 8},
            # Paved canal stoop at `y=10` (clear walkable lane in front of Door #2 at `x=6..7`)
            *[
                {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 10}
                for cx in range(4, 9)
            ],
            {"part": "c01_addon_flowerbed_2x1", "x": 4, "y": 10},

            # --- Left House A (`x=0..3`, forward `baseline y=10`, Amsterdam Neck Gable) ---
            {"part": "c01_chimney_brick_cottage_1x2", "x": 1, "y": 0},
            *_slate_roof_4w(0, 1),
            {"part": "c25_dutch_neck_gable_4x3", "x": 0, "y": 1},
            _crimson_wall_2f(0, 4, 4),
            {"part": "c25_win_dutch_cross_2w", "x": 1, "y": 4},
            _stone_band_span(0, 6, 4),
            _crimson_wall_2f(0, 7, 4),
            {"part": "tc_win_flowerbox_lit_2w", "x": 1, "y": 7},
            _crimson_wall_1f(0, 9, 4),
            {"part": "addon_lantern_lit", "x": 0, "y": 9},
            {"part": "cavity_single_1x2", "x": 1, "y": 9},
            {"part": "ci_win_green_shutter_2w", "x": 2, "y": 9},

            # --- Right House C (`x=9..12`, forward `baseline y=10`, Scrolled Dutch Bell Gable) ---
            {"part": "c01_chimney_brick_cottage_1x2", "x": 11, "y": 0},
            *_slate_roof_4w(9, 1),
            {"part": "c25_dutch_bell_gable_4x3", "x": 9, "y": 1},
            _crimson_wall_2f(9, 4, 4),
            {"part": "bg_win_arch_lit_2w", "x": 10, "y": 4},
            _stone_band_span(9, 6, 4),
            _crimson_wall_2f(9, 7, 4),
            {"part": "bg_win_balcony_2w", "x": 10, "y": 7},
            _crimson_wall_1f(9, 9, 4),
            {"part": "c01_sign_home_wreath_1x1", "x": 9, "y": 9},
            {"part": "cavity_single_1x2", "x": 10, "y": 9},
            {"part": "bg_win_merchant_1w", "x": 11, "y": 9},
        ],
        "doorEvents": [
            _single_oak_door(1, 9),
            _arch_iron_door(6, 8),
            _single_oak_door(10, 9),
        ],
    })

    # =========================================================================
    # 09. `c25_brick_courtyard_almshouse` — U자 중정 적벽돌 구빈원·기숙사 (14×10)
    # `#050` U-Courtyard Kinship: Dutch *Hofje* charity courtyard almshouse!
    # Recessed Central 6w Bell-Gable Warden Hall (`x=4..9, y=0..7`, baseline `y=7`)
    # + Twin Forward 4w Flat Brick-Parapet Dormitory Wings (`x=0..3` & `x=10..13`,
    # `y=2..9`, baseline `y=9` = +2 tiles south!) framing a flowerbed courtyard!
    # =========================================================================
    buildings.append({
        "id": "c25_brick_courtyard_almshouse",
        "name": "U자 중정 적벽돌 구빈원·기숙사",
        "enName": "Dutch Hofje Courtyard Brick Almshouse",
        "description": "네덜란드 하를럼·라이덴의 전통 자선 중정 주택인 호프예(Hofje) 양식의 적벽돌 구빈원 겸 기숙사. 종박공 중앙 예배·사감동 양옆으로 백석 코핑 평지붕 숙소 익랑이 2칸 전진해 고즈넉한 화단 중정을 품는다.",
        "cat": "town",
        "interior": ["house", "waiting_room"],
        "tags": [
            *COMMON_DUTCH_BRICK_TAGS,
            "구빈원", "기숙사", "호프예", "중정주택", "자선원", "수녀원", "사택",
            "almshouse", "hofje", "courtyard", "dormitory", "charity-house",
        ],
        "width": 14,
        "height": 10,
        "stamps": [
            # --- Recessed Central 6w Bell-Gable Warden Hall (`x=4..9, y=0..7`, baseline `y=7`) ---
            {
                "macro": "ridge_span",
                "x": 4, "y": 0, "w": 6,
                "left": "bg_roof_l",
                "mids": ["bg_roof_mA", "bg_roof_mB"],
                "right": "bg_roof_r",
            },
            {"part": "c25_dutch_bell_gable_4x3", "x": 5, "y": 0},
            _crimson_wall_2f(4, 3, 6),
            {"part": "c25_win_dutch_cross_2w", "x": 5, "y": 3},
            {"part": "c25_win_dutch_cross_2w", "x": 7, "y": 3},
            _stone_band_span(4, 5, 6),
            _crimson_wall_1f(4, 6, 6),
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 5},
            {"part": "c19_sign_hearth_cross_1x1", "x": 5, "y": 6},
            {"part": "cavity_arch_2x2", "x": 6, "y": 6},
            {"part": "addon_lantern_lit", "x": 8, "y": 6},

            # Paved Hofje Courtyard (`x=4..9, y=8..9`) with flanking flowerbeds & clear central walk
            *[
                {"part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": cy}
                for cy in (8, 9)
                for cx in range(4, 10)
            ],
            {"part": "c01_addon_flowerbed_2x1", "x": 4, "y": 9},
            {"part": "c01_addon_flowerbed_2x1", "x": 8, "y": 9},

            # --- Forward Left 4w Flat Brick-Parapet Dormitory Wing (`x=0..3, y=2..9`, baseline `y=9`) ---
            *_brick_flat_parapet_deck(0, 2, 4, 2, slate_slabs),
            {"part": "c01_chimney_brick_cottage_1x2", "x": 1, "y": 2},
            _crimson_wall_2f(0, 5, 4),
            {"part": "c25_win_dutch_cross_2w", "x": 1, "y": 5},
            _stone_band_span(0, 7, 4),
            _crimson_wall_1f(0, 8, 4),
            {"part": "ci_win_green_shutter_2w", "x": 1, "y": 8},

            # --- Forward Right 4w Flat Brick-Parapet Dormitory Wing (`x=10..13, y=2..9`, baseline `y=9`) ---
            *_brick_flat_parapet_deck(10, 2, 4, 2, slate_slabs),
            {"part": "c01_chimney_brick_cottage_1x2", "x": 12, "y": 2},
            _crimson_wall_2f(10, 5, 4),
            {"part": "c25_win_dutch_cross_2w", "x": 11, "y": 5},
            _stone_band_span(10, 7, 4),
            _crimson_wall_1f(10, 8, 4),
            {"part": "ci_win_green_shutter_2w", "x": 11, "y": 8},
        ],
        "doorEvents": [_arch_iron_door(6, 6)],
    })

    # =========================================================================
    # 10. `c25_dutch_tulip_exchange` — 튤립·곡물 북해 거래소 (13×10, large)
    # Grand Amsterdam/Antwerp *Beurs* (Bourse): Recessed Left & Right 4w
    # Marble-Coping Flat-Slate Arcade Wings (`x=0..3` & `x=9..12`, baseline `y=8`)
    # + Forward Center 5w Hanseatic Pinnacle-Gable Exchange Hall (`x=4..8, y=0..9`)!
    # =========================================================================
    buildings.append({
        "id": "c25_dutch_tulip_exchange",
        "name": "튤립·곡물 북해 거래소",
        "enName": "North Sea Tulip & Grain Bourse",
        "description": "황금 튤립 길드 문장과 백석 첨탑 박공(Pinnacle Gable)이 위용을 뽐내는 북해 상품·튤립 거래소(Beurs). 좌우로 뻗은 대리석 코핑 평지붕 회랑 아래 아케이드 장터에서 구근과 곡물·금화가 활발히 거래된다.",
        "cat": "town",
        "interior": ["great_hall", "shop"],
        "tags": [
            *COMMON_DUTCH_BRICK_TAGS,
            "거래소", "튤립거래소", "곡물거래소", "증권거래소", "교역소", "상업회관", "시장",
            "tulip-exchange", "bourse", "beurs", "commodity-exchange", "market-hall",
        ],
        "width": 13,
        "height": 10,
        "stamps": [
            # --- Recessed 13w Flat-Slate & Marble-Coping Bourse Wings (`x=0..12, y=2..8`, baseline `y=8`) ---
            *_brick_flat_parapet_deck(0, 2, 13, 2, slate_slabs, marble_coping=True),
            {"part": "c17_roof_glass_lantern_3x2", "x": 1, "y": 2},
            {"part": "c12_roof_lantern_cupola_2x2", "x": 10, "y": 2},
            _crimson_wall_2f(0, 5, 13),
            {"part": "c25_win_dutch_cross_2w", "x": 1, "y": 5},
            {"part": "c25_win_dutch_cross_2w", "x": 10, "y": 5},
            # 1F Open Merchant Trading Arcade Bays (`x=0..3` & `x=9..12`, `y=7..8`)
            {"part": "tc_arcade_market_bayA", "x": 0, "y": 7},
            {"part": "tc_arcade_market_bayB", "x": 9, "y": 7},
            {"part": "c14_addon_flower_stall_2x1", "x": 1, "y": 8},
            # Vertical AO shadow seams where 5w center hall steps +1 tile south
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 7},

            # --- Forward Center 5w Hanseatic Pinnacle-Gable Bourse Hall (`x=4..8, y=0..9`, baseline `y=9`) ---
            {"part": "eu_hanse_pinnacle_gable_5w", "x": 4, "y": 0},
            _crimson_wall_2f(4, 5, 5),
            {"part": "rm_win_juliette_lit_2w", "x": 5, "y": 5},
            {"part": "bg_win_merchant_1w", "x": 7, "y": 5},
            _stone_band_span(4, 7, 5),
            _crimson_wall_1f(4, 8, 5),
            {"part": "c25_sign_tulip_guild_1x1", "x": 4, "y": 8},
            {"part": "tc2_win_guild_arch_1w", "x": 5, "y": 8},
            {"part": "cavity_double_2x2", "x": 6, "y": 8},
            {"part": "c07_sign_bank_coins_1x1", "x": 8, "y": 8},
        ],
        "doorEvents": [_double_oak_door(6, 8)],
    })

    return buildings


def main() -> None:
    saved_parts = author_c25_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_dutch_brick_buildings()
    doc = emit_pack_outputs(
        "cat25_stepped_dutch_brick",
        "북해·한자동맹 계단박공·적벽돌 10종",
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=1,
    )
    print(
        f"[cat25_stepped_dutch_brick] Authored {len(saved_parts)} parts, "
        f"compiled {doc['typesCount']} buildings -> {doc['unique2LayerTiles']} unique 2-layer tiles "
        f"(pv={doc['pvErrors']}, overlap={doc['overlapErrors']})."
    )


if __name__ == "__main__":
    main()
