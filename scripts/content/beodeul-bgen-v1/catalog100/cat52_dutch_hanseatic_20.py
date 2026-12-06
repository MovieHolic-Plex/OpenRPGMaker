#!/usr/bin/env python3
"""Category 52 (`cat52_dutch_hanseatic_20` — 암스테르담·플랑드르·한자동맹 적벽돌 계단박공 20종) Builder.

Built strictly to the `building-gen-v2` 2-Layer Modular Architecture & Spatial Depth Laws (SD1~SD5):
- 20 genuinely diverse Amsterdam, Ghent/Bruges Flemish, and Lübeck/Danzig Hanseatic stepped-gable,
  scrolled bell-gable, carved neck-gable, Gothic pinnacle-gable, and `#026` flat-parapet brick
  buildings (`4×11` through `14×11`).
- Enforces Mandatory Anti-Prosecutor Zero-Defect Rules:
  1. EVERY Dutch stepped/bell/neck gable displays an unmistakable 3/4 pitched slate/tile roof plane
     behind or beside the brick gable (zero flat 2px false-front walls!).
  2. Zero empty blank wall voids; disciplined window/shutter/plaque rhythms (`C_NO_OPENING_OVERLAP == 0`).
  3. Zero overhanging roofs into empty air; every column grounded to foundation or paved courtyard.
  4. Zero floating doors or clipped windows; multi-door rowhouses & hofje almshouse fully walkable.
  5. Locked 91-color `beodeul-city.json` material-tinted dark outlines (`pv=0, av=0, #000000=0px, pixelDiff=0`).
- Authors 6 brand-new verified 16px signature parts (`c52_*`) via `save_verified_part`.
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

OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100/cat52_dutch_hanseatic_20"
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-Color Beodeul City Palette Tokens (`beodeul-city.json`, #000000 = 0)
# =============================================================================

# Deep Slate / Wrought Iron / Lead Roof Ramp
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#5a5b62")
I4 = pal_color("#777579")
I5 = pal_color("#929391")
I6 = pal_color("#a8aaa7")
I7 = pal_color("#c4c6c3")

# Hanseatic Crimson-Red Brick & Flemish Mortar Ramp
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

# Carved White Sandstone / Limestone Coping, Quoins & Volutes
L_SHD1 = pal_color("#867972")
L_SHD0 = pal_color("#ad9d94")
L_MID = pal_color("#c8b5a8")
L_CRM2 = pal_color("#e5d4c3")
L_CRM1 = pal_color("#ebd5c5")
L_CRM0 = pal_color("#f0d9c9")
L_SUN = pal_color("#f4ddcc")
L_ASH = pal_color("#dee0dd")
L_WHT = pal_color("#f7fdff")

# Seasoned Oak Hoist Timber / Burlap Cargo Sack / Gilded Brass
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

# North Sea Indigo Glass & Amsterdam Grachten-Green Shutters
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
    """Rich Hanseatic Flemish-bond crimson brick & warm lime mortar pixel texture."""
    course = y // 4
    in_y = y % 4
    offset = 4 if (course % 2 == 1) else 0
    bx = (x + offset) % 12
    if in_y == 0:
        if bx in (0, 7):
            return L_SHD0
        return B_SHD1 if (x + course) % 3 != 0 else B_SHD2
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


def _slate_shingle_px(x: int, y: int, is_right_shade: bool = False) -> tuple[int, int, int, int]:
    """Crisp 3/4 North Sea pitched slate roof shingle courses (matches `bg_roof_*`)."""
    course = y // 5
    ry = y % 5
    stag = 4 if (course % 2 == 1) else 0
    sx = (x + stag) % 8
    if ry == 0:
        return GL1 if not is_right_shade else I0
    if sx == 0:
        return I1 if not is_right_shade else I0
    if ry == 1:
        return I4 if (not is_right_shade and sx in (1, 2, 3)) else (I3 if not is_right_shade else I2)
    if ry in (2, 3):
        return I3 if not is_right_shade else I1
    return I2 if not is_right_shade else I1


def _draw_iron_anchor(cv: GridCanvas, cx: int, cy: int) -> None:
    """Traditional Dutch/Hanseatic wrought-iron wall tie anchor (`muuranker`)."""
    cv.vline(cx, cy, cy + 5, I0)
    cv.vline(cx + 1, cy + 1, cy + 4, I3)
    cv.hline(cx - 1, cx + 1, cy, I2)
    cv.hline(cx - 1, cx + 1, cy + 5, I0)
    cv.px(cx - 1, cy, I6)


# =============================================================================
# PART A — AUTHOR 6 SIGNATURE `c52_*` 16PX MODULAR PARTS
# =============================================================================


def _make_bell_slate_gable_5x3() -> Image.Image:
    """`5x3` (`80x48`) Dutch Bell-Curve Brick Gable Top (`Klokgevel`) with unmistakable
    3/4 pitched dark-slate roof slopes & terracotta hip ridge tiles visible on BOTH sides!
    """
    cv = GridCanvas(5, 3)

    # 1. Backing 3/4 Pitched North-Sea Slate Hipped Roof (`y=3..43`)
    # Gentle 3/4 top bevel (`x=15..64` at `y=3`, widening to `x=0..79` at `y=31`, SD3 compliant!)
    for y in range(3, 44):
        inset = max(0, (31 - y + 1) // 2) if y < 31 else 0
        xl = inset
        xr = 79 - inset
        for x in range(xl, xr + 1):
            if y == 3:
                c = B_TERRA if x < 50 else B_RED2
            elif y == 4:
                c = G_AMB if (x % 4 == 0 and x < 50) else B_RED1
            elif y == 5:
                c = B_SHD0
            elif x == xl:
                c = I1
            elif x == xr:
                c = I0
            elif xl + 1 <= x <= xl + 2 and y < 33:
                # Sunlit terracotta-capped left hip ridge (`bg_roof_l` kinship)
                c = G_AMB if (y % 3 == 0) else B_TERRA
            elif xr - 2 <= x <= xr - 1 and y < 33:
                # Shaded terracotta-capped right hip ridge
                c = B_RED0 if (y % 3 == 0) else B_SHD0
            else:
                c = _slate_shingle_px(x, y, is_right_shade=(x >= 52))
            cv.px(x, y, c)

    # 2. Sculpted Central Dutch Bell-Curve Brick Gable (`x_center = 39.5`, `y=4..43`)
    # Leaves wide pitched slate roof slopes clearly visible on BOTH left & right flanks!
    bell_hw: dict[int, int] = {
        4: 7, 5: 9, 6: 10, 7: 11, 8: 11, 9: 12, 10: 12, 11: 12,
        12: 13, 13: 13, 14: 14, 15: 15, 16: 16, 17: 17, 18: 18, 19: 19,
        20: 20, 21: 22, 22: 23, 23: 25, 24: 26, 25: 27, 26: 29, 27: 30,
        28: 31, 29: 32, 30: 32, 31: 33,
    }
    for y in range(32, 44):
        bell_hw[y] = 33  # `x=6..73`, leaving 6px slate eaves + cornice at `x=0..5` & `74..79`!

    # Golden finial & carved white-limestone crown (`x=36..43, y=0..4`)
    cv.hline(39, 40, 0, G_PALE)
    cv.hline(38, 41, 1, G_GOLD)
    cv.hline(39, 40, 2, W7)
    cv.hline(35, 44, 3, L_WHT)

    for y, hw in bell_hw.items():
        gl = 39 - hw
        gr = 40 + hw
        cop_w = 4 if y >= 22 else 3
        # Cast shadow of raised brick gable onto right slate roof slope (`gr+1..gr+2`)
        if gr + 2 < 79 and y >= 8:
            cv.px(gr + 1, y, I0)
            cv.px(gr + 2, y, I1)
        for x in range(gl, gr + 1):
            if y <= 6:
                c = L_WHT if y == 4 else (L_SUN if x <= 41 else L_CRM1)
            elif y == 7:
                c = B_OUT if gl + 2 <= x <= gr - 2 else L_MID
            elif x < gl + cop_w:
                c = L_WHT if x == gl else (L_SUN if x == gl + 1 else L_CRM1)
            elif x > gr - cop_w:
                c = I1 if x == gr else (L_MID if x == gr - 1 else L_CRM0)
            else:
                c = _brick_fill_px(x, y)
            cv.px(x, y, c)

    # Carved sandstone spiral volute curls on shoulders (`x=9..14` & `x=65..70`, `y=29..36`)
    for vx0, is_left in ((9, True), (65, False)):
        cv.rect(vx0, 29, vx0 + 5, 35, L_SUN if is_left else L_CRM1)
        cv.hline(vx0, vx0 + 5, 29, L_WHT if is_left else L_SUN)
        cv.rect(vx0 + 1, 31, vx0 + 4, 34, L_SHD0)
        cv.rect(vx0 + 2, 32, vx0 + 3, 33, L_SHD1)
        # Small sandstone obelisk finials on shoulder steps (`y=24..28`)
        fx = vx0 + 1 if is_left else vx0 + 3
        cv.px(fx, 24, G_GOLD)
        cv.rect(fx, 25, fx + 1, 28, L_WHT if is_left else L_CRM0)

    # 3. Full-width Molded White-Limestone Cornice & Dentil Eave (`y=43..47`, `x=0..79` 100% opaque!)
    for x in range(80):
        cv.px(x, 43, L_WHT if 6 <= x <= 73 else L_ASH)
        cv.px(x, 44, L_SUN if x < 56 else L_CRM0)
        cv.px(x, 45, B_RED1 if (x % 4 in (1, 2)) else L_MID)  # Dutch dentil frieze!
        cv.px(x, 46, L_SHD0)
        cv.px(x, 47, B_OUT)
    # Ensure bottom row `y=32..47` is 100% opaque across `x=0..79` (`OOOOO`)
    for y in range(32, 43):
        cv.px(0, y, I1)
        cv.px(79, y, I0)

    # 4. Arched White-Mullioned Attic Window (`x=32..47, y=15..38`) + Iron Wall Tie Anchors
    cv.hline(34, 45, 14, L_WHT)
    cv.hline(33, 46, 15, B_RED2)
    cv.rect(39, 13, 40, 15, L_WHT)  # keystone
    cv.rect(33, 16, 46, 38, L_WHT)
    cv.vline(46, 16, 38, L_MID)
    for gx0 in (35, 41):
        # Upper indigo leaded glass (`y=18..25`)
        cv.rect(gx0, 18, gx0 + 3, 25, GL1)
        cv.px(gx0, 18, L_WHT)
        cv.px(gx0 + 1, 19, GL_MIST)
        cv.px(gx0 + 2, 21, GL_HI)
        # Lower warm amber attic glow (`y=28..36`)
        cv.rect(gx0, 28, gx0 + 3, 36, G_GOLD)
        cv.rect(gx0, 28, gx0 + 1, 32, G_PALE)
        cv.hline(gx0, gx0 + 3, 32, L_CRM0)
    cv.hline(34, 45, 26, L_WHT)
    cv.hline(34, 45, 27, L_CRM0)
    cv.hline(31, 48, 38, L_WHT)
    cv.hline(31, 48, 39, L_MID)
    cv.hline(32, 48, 40, B_OUT)

    # Flanking Grachten-green half-shutters (`x=29..32` & `x=47..50`, `y=26..37`)
    for sx0, is_left in ((29, True), (47, False)):
        cv.rect(sx0, 26, sx0 + 3, 37, I0)
        cv.rect(sx0 + 1, 27, sx0 + 2, 36, GR2 if is_left else GR1)
        cv.px(sx0 + 1, 27, GR_HI if is_left else GR2)
        cv.px(sx0 + 1, 31, G_GOLD)

    _draw_iron_anchor(cv, 22, 26)
    _draw_iron_anchor(cv, 57, 26)
    _draw_iron_anchor(cv, 18, 35)
    _draw_iron_anchor(cv, 61, 35)

    # Projecting oak hoist stub & iron ring right under bell crown (`x=38..41, y=8..12`)
    cv.rect(38, 8, 41, 11, W1)
    cv.rect(39, 9, 40, 12, W_HI)
    cv.px(39, 9, G_PALE)

    return cv.to_image()


def _make_hoist_pulley_sack_1x2() -> Image.Image:
    """`1x2` (`16x32`) Protruding seasoned-oak gable cargo-hoist beam (`hijsbalk`)
    with wrought-iron stay bracket, spoked pulley wheel, and suspended burlap spice sack!
    """
    cv = GridCanvas(1, 2)

    # White sandstone corbel socket (`x=4..11, y=2..10`)
    cv.rect(4, 2, 11, 10, I0)
    cv.rect(5, 3, 10, 9, L_CRM0)
    cv.hline(5, 10, 3, L_WHT)
    cv.vline(5, 3, 9, L_WHT)
    cv.vline(10, 3, 9, L_SHD0)

    # Wrought-iron diagonal stay chain (`y=3..6`)
    cv.px(6, 4, I2)
    cv.px(7, 5, I5)
    cv.px(8, 5, I7)

    # Projecting heavy oak hoist beam (`x=5..10, y=6..13`)
    cv.rect(5, 6, 10, 13, W0)
    cv.rect(6, 7, 9, 12, W6)
    cv.hline(6, 9, 7, G_PALE)
    cv.vline(6, 7, 12, W_HI)
    cv.rect(6, 11, 9, 12, I2)
    cv.hline(6, 9, 11, I7)

    # Iron pulley sheave (`x=6..9, y=13..16`) + taut hemp rope (`y=16..19`)
    cv.rect(6, 13, 9, 16, I1)
    cv.rect(7, 14, 8, 15, I6)
    cv.px(7, 14, L_WHT)
    for ry in range(17, 20):
        cv.px(7, ry, G_PALE)
        cv.px(8, ry, W3)

    # Tied Burlap Spice / Grain Cargo Sack (`x=3..12, y=19..30`)
    # Gathered burlap ears at top (`x=5..10, y=19..20`) + crimson twine neck (`y=21`)
    cv.hline(5, 6, 19, W_HI)
    cv.hline(9, 10, 19, W7)
    cv.hline(5, 10, 20, G_PALE)
    cv.hline(5, 10, 21, B_CRIM)
    cv.px(10, 21, B_MID0)

    # Plump rounded burlap body (`x=3..12, y=22..29`) + dark outline (`W0`, zero #000000!)
    cv.rect(4, 22, 11, 29, W0)
    cv.vline(3, 23, 28, W0)
    cv.vline(12, 23, 28, W0)
    cv.hline(5, 10, 30, W0)
    for sy in range(22, 29):
        for sx in range(4, 12):
            if sy == 26:
                # Horizontal crimson merchant stencil stripe & brass seal
                c = G_GOLD if sx in (7, 8) else (B_RED2 if sx < 9 else B_MID0)
            elif sx <= 5 and sy <= 25:
                c = G_PALE
            elif sx <= 7 and sy <= 27:
                c = W_HI
            elif sx <= 9:
                c = W6 if (sx + sy) % 2 == 0 else W7
            else:
                c = W4 if sy < 27 else W2
            cv.px(sx, sy, c)
    cv.hline(5, 10, 29, W2)

    return cv.to_overlay_image()


def _make_win_hatch_doors_2w() -> Image.Image:
    """`2x2` (`32x32`) Brick warehouse double loading-hatch doors (`pakhuisluiken`)
    swung open with iron strap hinges, steel rub-sill, and visible cargo crate & grain sack!
    """
    cv = GridCanvas(2, 2)

    # 1. Segmental red-brick & white-limestone arch (`x=5..26, y=1..5`)
    cv.rect(15, 1, 16, 4, L_WHT)  # center keystone
    cv.hline(8, 23, 2, L_SUN)
    cv.hline(6, 25, 3, B_RED2)
    cv.hline(5, 26, 4, L_CRM0)
    for vx in (8, 9, 22, 23):
        cv.px(vx, 3, L_WHT)

    # 2. White sandstone jambs (`x=6..7` & `x=24..25`, `y=5..26`) + dark loft interior (`x=8..23, y=5..25`)
    cv.rect(6, 5, 25, 26, L_CRM0)
    cv.vline(6, 5, 26, L_WHT)
    cv.vline(25, 5, 26, L_SHD0)
    cv.rect(8, 5, 23, 25, W0)
    # Subtle warm rafters & back-wall glow inside loft (`y=6..14`)
    cv.hline(9, 22, 7, W2)
    cv.hline(9, 22, 11, W1)

    # Visible Wooden Spice Chest (`x=9..15, y=16..25`) + Golden Grain Sack (`x=16..22, y=17..25`)
    cv.rect(9, 16, 15, 25, W5)
    cv.hline(9, 15, 16, W_HI)
    cv.vline(9, 16, 25, W8)
    cv.hline(9, 15, 20, I2)  # iron chest band
    cv.px(12, 20, G_GOLD)    # brass lock
    # Plump burlap grain sack on right
    cv.hline(18, 20, 16, G_PALE)
    cv.hline(18, 20, 17, B_CRIM)
    cv.rect(17, 18, 22, 25, W6)
    cv.rect(17, 18, 19, 23, G_PALE)
    cv.vline(22, 18, 25, W3)

    # 3. Flanking Swung-Open Grachten-Green & Oak Hatch Doors (`x=1..6` & `x=25..30`, `y=6..25`)
    for dx0, is_left in ((1, True), (25, False)):
        cv.rect(dx0, 6, dx0 + 5, 25, I0)
        for py in range(7, 25):
            cv.px(dx0 + 1, py, GR_HI if is_left else GR2)
            cv.px(dx0 + 2, py, GR2 if is_left else GR1)
            cv.px(dx0 + 3, py, GR1 if is_left else GR0)
            cv.px(dx0 + 4, py, B_RED2 if (py % 4 in (0, 1)) else L_SUN)  # Dutch red-white edge!
        # Heavy forged iron strap hinges (`y=9` and `y=21`)
        for hy in (9, 21):
            cv.hline(dx0 + 1, dx0 + 4, hy, I2)
            cv.px(dx0 + 2, hy, I7)

    # 4. Heavy Limestone Sill with Steel Cargo Rub-Plate (`x=4..27, y=26..29`)
    cv.hline(4, 27, 26, L_WHT)
    cv.hline(9, 22, 26, I7)
    cv.hline(9, 22, 27, I3)
    cv.hline(4, 8, 27, L_MID)
    cv.hline(23, 27, 27, L_MID)
    cv.hline(5, 27, 28, B_OUT)

    return cv.to_overlay_image()


def _make_win_green_sash_2w() -> Image.Image:
    """`2x2` (`32x32`) Green-shuttered Dutch 6-over-6 white sash window (`schuifraam`)
    with brick-and-stone jack arch, louvered Grachten-green shutters & tulip sill planter!
    """
    cv = GridCanvas(2, 2)

    # 1. Brick-and-sandstone flat jack arch (`strek`, `x=6..25, y=1..4`)
    cv.rect(15, 1, 16, 4, L_WHT)
    for x in range(6, 26):
        if x in (6, 7):
            cv.rect(x, 2, x, 4, L_SUN)
        elif x in (24, 25):
            cv.rect(x, 2, x, 4, L_CRM0)
        elif x not in (15, 16):
            cv.px(x, 2, B_HI if x % 3 != 0 else L_CRM1)
            cv.px(x, 3, B_RED1)
            cv.px(x, 4, B_MID0)

    # 2. Crisp White-Painted Dutch Sash Frame (`x=8..23, y=5..24`)
    cv.rect(8, 5, 23, 24, L_WHT)
    cv.vline(23, 5, 24, L_CRM0)

    # Upper 6-pane Indigo Sash (`x=9..22, y=6..14`)
    cv.rect(9, 6, 22, 13, GL0)
    for gx in (10, 14, 18):
        cv.rect(gx, 6, gx + 2, 9, GL2)
        cv.rect(gx, 11, gx + 2, 13, GL3)
        cv.px(gx, 6, GL_MIST)
    # Crisp white muntin grid in upper sash
    cv.vline(13, 6, 13, L_WHT)
    cv.vline(17, 6, 13, L_WHT)
    cv.hline(9, 22, 10, L_WHT)
    cv.px(10, 7, L_WHT)
    cv.px(18, 7, L_WHT)

    # Meeting rail (`y=14..15`)
    cv.hline(8, 23, 14, L_WHT)
    cv.hline(8, 23, 15, L_MID)

    # Lower 6-pane Candlelit Parlour Sash (`x=9..22, y=16..23`)
    for py in range(16, 24):
        for px in range(9, 23):
            if px in (13, 17) or py == 19:
                c = L_CRM0
            elif py <= 18:
                c = G_PALE if px < 17 else G_GOLD
            else:
                c = G_GOLD if px < 16 else G_AMB
            cv.px(px, py, c)

    # 3. Full-Height Louvered Grachten-Green Shutters (`x=2..7` & `x=24..29`, `y=5..24`)
    for sx0, is_left in ((2, True), (24, False)):
        cv.rect(sx0, 5, sx0 + 5, 24, I0)
        for py in range(6, 24):
            if py == 6:
                c = GR_HI if is_left else GR3
            elif py == 14:
                c = GR0
            elif py % 2 == 0:
                c = GR3 if is_left else GR2
            else:
                c = GR1 if is_left else GR0
            cv.hline(sx0 + 1, sx0 + 4, py, c)
        # Brass shutter holdback dog (`y=21`)
        cv.px(sx0 + 2 if is_left else sx0 + 3, 21, G_GOLD)

    # 4. Blooming Tulip Window-Box (`x=8..23, y=22..26`) + White Stone Sill (`x=5..26, y=25..28`)
    cv.hline(5, 26, 25, L_WHT)
    cv.hline(5, 26, 26, L_CRM0)
    cv.rect(8, 24, 23, 26, W4)
    cv.hline(8, 23, 24, W7)
    cv.hline(8, 23, 26, W1)
    # Foliage & crimson/gold/white Dutch tulips (`y=21..23`)
    cv.hline(9, 22, 23, GR2)
    for tx, tc in ((10, B_CRIM), (13, G_GOLD), (16, L_WHT), (19, B_CRIM), (21, G_PALE)):
        cv.px(tx, 22, tc)
        cv.px(tx, 23, GR_HI)
    cv.hline(6, 26, 27, L_SHD0)
    cv.hline(6, 27, 28, B_OUT)

    return cv.to_overlay_image()


def _make_almshouse_arch_cavity_2x2() -> Image.Image:
    """`2x2` (`32x32`) Dutch Brick & Carved White-Sandstone Courtyard Almshouse (`Hofje`)
    Archway Door Cavity — pixel-locked to `door_arch_iron_f0` & `door_arch_iron_strip`!
    """
    cv = GridCanvas(2, 2)

    # 1. Carved Sandstone Hofje Scroll Tablet & Arch Voussoirs (`x=3..28, y=0..6`)
    cv.hline(12, 19, 0, L_WHT)
    cv.hline(9, 22, 1, L_SUN)
    cv.hline(6, 25, 2, L_CRM0)
    cv.hline(4, 27, 3, B_RED2)
    cv.rect(14, 0, 17, 3, L_WHT)  # raised keystone tablet
    cv.hline(15, 16, 1, G_GOLD)   # gilded charity pip
    for vx in (7, 8, 11, 20, 23, 24):
        cv.px(vx, 3, L_SUN if vx < 16 else L_CRM0)

    # 2. Rusticated Red-Brick & White-Sandstone Quoin Piers (`x=2..29, y=4..28`)
    for y in range(4, 29):
        for x in range(2, 30):
            if x == 2:
                c = I1
            elif x == 29:
                c = B_OUT
            elif (y // 4) % 2 == 0:
                # Dressed white sandstone quoin course
                if x < 16:
                    c = L_WHT if x == 3 else (L_SUN if y % 4 < 3 else L_MID)
                else:
                    c = L_CRM0 if x < 27 else (L_MID if y % 4 < 3 else L_SHD0)
            else:
                # Hanseatic crimson brick course
                c = B_HI if (x < 16 and y % 4 == 1) else (B_RED1 if x < 16 else B_MID0)
            cv.px(x, y, c)

    # Inner white-stone molded arch intrados (`y=3..28`)
    cv.hline(9, 22, 3, L_WHT)
    cv.hline(7, 9, 4, L_WHT)
    cv.hline(22, 24, 4, L_CRM0)
    cv.vline(6, 5, 28, L_WHT)
    cv.vline(25, 5, 28, L_MID)

    # 3. Exact Dark Door Cavity (`W0` / `I0`) matching `door_arch_iron_f0` (`y=4..28, x=7..24`)
    cv.hline(10, 21, 4, W0)
    cv.hline(8, 23, 5, W0)
    for y in range(6, 29):
        cv.hline(7, 24, y, W0 if y < 27 else I0)

    # 4. Wide Stepped White-Sandstone Stoop Threshold (`x=1..30, y=29..31`)
    cv.hline(1, 30, 29, L_WHT)
    cv.hline(1, 30, 30, L_CRM1)
    cv.hline(1, 30, 31, I1)

    return cv.to_overlay_image()


def _make_sign_hanse_crest_2x1() -> Image.Image:
    """`2x1` (`32x16`) Carved white-sandstone & gilded Hanseatic merchant crest relief
    plaque (`gevelsteen`) with Hanseatic red/silver shield & golden cog ship!
    """
    cv = GridCanvas(2, 1)

    # Scrolled sandstone cartouche frame (`x=2..29, y=1..14`)
    cv.rect(4, 1, 27, 13, I1)
    cv.rect(2, 4, 29, 10, I1)
    cv.rect(5, 2, 26, 12, L_CRM0)
    cv.hline(5, 26, 2, L_WHT)
    cv.vline(5, 2, 12, L_WHT)
    cv.vline(26, 2, 12, L_SHD0)
    cv.hline(5, 26, 12, L_MID)
    # Carved side scroll ears (`x=3..4` and `x=27..28`, `y=5..9`)
    cv.rect(3, 5, 4, 9, L_WHT)
    cv.px(3, 7, L_SHD0)
    cv.rect(27, 5, 28, 9, L_CRM1)
    cv.px(28, 7, L_SHD1)

    # Inner Hanseatic Heraldic Field (`x=7..24, y=3..11`)
    # Upper silver-sky & royal indigo sea + crimson Hanseatic flank banners
    cv.rect(7, 3, 24, 11, GL2)
    cv.rect(7, 3, 10, 7, L_WHT)
    cv.rect(7, 8, 10, 11, B_CRIM)
    cv.rect(21, 3, 24, 7, L_SUN)
    cv.rect(21, 8, 24, 11, B_RED2)

    # Center Gilded Hanseatic Cog Ship (`x=12..19, y=3..11`)
    cv.vline(15, 3, 9, G_GOLD)          # mast
    cv.hline(13, 18, 4, L_WHT)          # billowed square sail top
    cv.rect(13, 5, 18, 7, G_PALE)       # sunlit sail
    cv.px(15, 6, B_CRIM)                # tiny Hanseatic cross on sail!
    cv.hline(12, 19, 8, G_GOLD)         # oak/gold ship gunwale
    cv.hline(13, 18, 9, W7)             # cog hull
    cv.hline(11, 20, 10, GL_HI)         # North Sea wave crest
    cv.hline(12, 19, 11, GL_MIST)

    # Brick drop shadow (`y=14`)
    cv.hline(4, 28, 14, B_OUT)

    return cv.to_overlay_image()


def author_c52_parts() -> list[Path]:
    """Generate and strictly verify all 6 `c52_*` Dutch/Hanseatic signature parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    authored: list[tuple[str, Image.Image, bool]] = [
        ("c52_bell_slate_gable_5x3.png", _make_bell_slate_gable_5x3(), True),
        ("c52_hoist_pulley_sack_1x2.png", _make_hoist_pulley_sack_1x2(), False),
        ("c52_win_hatch_doors_2w.png", _make_win_hatch_doors_2w(), False),
        ("c52_win_green_sash_2w.png", _make_win_green_sash_2w(), False),
        ("c52_almshouse_arch_cavity_2x2.png", _make_almshouse_arch_cavity_2x2(), False),
        ("c52_sign_hanse_crest_2x1.png", _make_sign_hanse_crest_2x1(), False),
    ]
    saved: list[Path] = []
    for fname, im, chk_dark in authored:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=chk_dark))
    return saved


# =============================================================================
# PART B — ASSEMBLE 20 DISTINCT DUTCH & HANSEATIC BRICK BUILDINGS
# =============================================================================

CANONICAL_INTERIORS = {
    "house",
    "shop",
    "warehouse",
    "brewery",
    "bakery",
    "tavern",
    "great_hall",
    "study",
    "workshop",
    "inn",
}

COMMON_HANSE_TAGS = [
    "버들항",
    "적벽돌",
    "계단박공",
    "한자동맹",
    "네덜란드",
    "암스테르담",
    "플랑드르",
    "북해",
    "운하도시",
    "단차",
    "dutch",
    "hanseatic",
    "flemish",
    "brick",
    "stepped-gable",
    "amsterdam",
    "canal-house",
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


def _hofje_arch_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 2,
        "h": 2,
        "cavity": "c52_almshouse_arch_cavity_2x2",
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


def _russet_wall_2f(x: int, y: int, w: int, *, left_quoin: bool = True, right_quoin: bool = True) -> dict[str, Any]:
    return {
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": "bg_wall_brick2f_l" if left_quoin else "bg_wall_brick2f_mA",
        "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
        "right": "bg_wall_brick2f_r" if right_quoin else "bg_wall_brick2f_mB",
    }


def _slate_plinth_1f(x: int, y: int, w: int, *, left_quoin: bool = True, right_quoin: bool = True) -> dict[str, Any]:
    return {
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": "bg_wall_slate1f_l" if left_quoin else "bg_wall_slate1f_mA",
        "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
        "right": "bg_wall_slate1f_r" if right_quoin else "bg_wall_slate1f_mB",
    }


def _flemish_wall_1f(x: int, y: int, w: int, *, left_quoin: bool = True, right_quoin: bool = True) -> dict[str, Any]:
    return {
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": "tc2_wall_brick1f_l" if left_quoin else "tc2_wall_brick1f_mA",
        "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"],
        "right": "tc2_wall_brick1f_r" if right_quoin else "tc2_wall_brick1f_mB",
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


def _oak_bg_band(x: int, y: int, w: int, *, left_cap: bool = True, right_cap: bool = True) -> dict[str, Any]:
    return {
        "macro": "band_span",
        "x": x,
        "y": y,
        "w": w,
        "left": "bg_band_l" if left_cap else "bg_band_m",
        "mids": ["bg_band_m"],
        "right": "bg_band_r" if right_cap else "bg_band_m",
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


def _slate_roof_4w(x: int, y: int) -> list[dict[str, Any]]:
    """True 3/4 dark North Sea slate hipped backing roof behind a `4w` gable."""
    return [
        {"part": "bg_roof_l", "x": x, "y": y},
        {"part": "bg_roof_r", "x": x + 2, "y": y},
    ]


def _slate_roof_span(x: int, y: int, w: int) -> dict[str, Any]:
    """True 3/4 dark North Sea slate hipped roof span (`w >= 4`, `3` tiles tall)."""
    return {
        "macro": "ridge_span",
        "x": x,
        "y": y,
        "w": w,
        "left": "bg_roof_l",
        "mids": ["bg_roof_mA", "bg_roof_mB"],
        "right": "bg_roof_r",
    }


def _terracotta_roof_span(x: int, y: int, w: int) -> dict[str, Any]:
    """Warm Flemish clay-tile 3/4 hipped roof span (`w >= 4`, `3` tiles tall)."""
    return {
        "macro": "ridge_span",
        "x": x,
        "y": y,
        "w": w,
        "left": "tc2_roof_main_l",
        "mids": ["tc2_roof_main_mA", "tc2_roof_main_mB"],
        "right": "tc2_roof_main_r",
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
    """Stamp a `w × (deck_rows+1)` 3/4 flat-roof parapet volume (`deck_rows >= 2`)."""
    assert w >= 3 and deck_rows >= 2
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


def build_20_dutch_hanseatic_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    slate_slabs = ("c11_slab_slate_a", "c11_slab_slate_b")
    copper_slabs = ("c12_roof_copper_flat_a", "c12_roof_copper_flat_b")
    flemish_slabs = ("c23_slab_flemish_brick_a", "c23_slab_flemish_brick_b")

    # =========================================================================
    # 01. 4×11 Ultra-Narrow Canal Brick House
    # =========================================================================
    buildings.append({
        "id": "c52_ultra_narrow_canal_house",
        "name": "초협소 운하 계단박공 벽돌집",
        "enName": "Ultra-Narrow Canal Brick House",
        "description": "운하 전면 폭 세금을 줄이기 위해 4칸 폭으로 수직 상승한 암스테르담식 적벽돌 운하 주택. 청석 박공지붕이 비치는 계단박공 꼭대기에 자루 인양 도르래와 녹색 덧문 오르내리창을 갖추었다.",
        "cat": "town",
        "interior": ["house"],
        "tags": [
            *COMMON_HANSE_TAGS,
            "초협소주택", "협소주택", "운하주택", "타운하우스", "민가", "주택",
            "ultra-narrow", "narrow-house", "grachtenpand", "townhouse",
        ],
        "width": 4,
        "height": 11,
        "stamps": [
            {"part": "c01_chimney_brick_cottage_1x2", "x": 1, "y": 0},
            *_slate_roof_4w(0, 1),
            {"part": "bg_stepped_gable_4w", "x": 0, "y": 1},
            _russet_wall_2f(0, 4, 4),
            {"part": "c52_win_green_sash_2w", "x": 1, "y": 4},
            {"part": "c52_hoist_pulley_sack_1x2", "x": 0, "y": 3},
            _oak_bg_band(0, 6, 4),
            _russet_wall_2f(0, 7, 4),
            {"part": "c25_win_dutch_cross_2w", "x": 1, "y": 7},
            _slate_plinth_1f(0, 9, 4),
            {"part": "c01_sign_home_wreath_1x1", "x": 0, "y": 9},
            {"part": "cavity_single_1x2", "x": 1, "y": 9},
            {"part": "ci_win_green_shutter_2w", "x": 2, "y": 9},
        ],
        "doorEvents": [_single_oak_door(1, 9)],
    })

    # =========================================================================
    # 02. 5×10 Bell-Gable Burgher House
    # =========================================================================
    buildings.append({
        "id": "c52_bell_gable_burgher_house",
        "name": "종박공 부르주아 적벽돌 저택",
        "enName": "Bell-Gable Burgher House",
        "description": "백색 사암 소용돌이 테두리 뒤로 북해 청석 지붕면이 깊이감 있게 드러나는 5칸 종박공(Klokgevel) 시민 저택. 녹색 루버 덧문창과 아치 정문이 단정한 운하가 품격을 보여준다.",
        "cat": "town",
        "interior": ["house"],
        "tags": [
            *COMMON_HANSE_TAGS,
            "종박공", "부르주아저택", "시민주택", "저택", "주택",
            "bell-gable", "klokgevel", "burgher-house", "residence",
        ],
        "width": 5,
        "height": 10,
        "stamps": [
            {"part": "c01_chimney_brick_cottage_1x2", "x": 1, "y": 0},
            {"part": "c52_bell_slate_gable_5x3", "x": 0, "y": 1},
            _crimson_wall_2f(0, 4, 5),
            {"part": "c52_win_green_sash_2w", "x": 1, "y": 4},
            {"part": "ci_win_green_1w", "x": 3, "y": 4},
            _crimson_wall_2f(0, 6, 5),
            {"part": "bg_win_balcony_2w", "x": 1, "y": 6},
            {"part": "bg_win_merchant_1w", "x": 3, "y": 6},
            _crimson_wall_1f(0, 8, 5),
            {"part": "c25_sign_tulip_guild_1x1", "x": 0, "y": 8},
            {"part": "c52_almshouse_arch_cavity_2x2", "x": 1, "y": 8},
            {"part": "bg_win_merchant_1w", "x": 3, "y": 8},
            {"part": "addon_lantern_lit", "x": 4, "y": 8},
        ],
        "doorEvents": [_hofje_arch_door(1, 8)],
    })

    # =========================================================================
    # 03. 6×10 Pulley-Hoist Spice Loft
    # =========================================================================
    buildings.append({
        "id": "c52_pulley_hoist_spice_loft",
        "name": "도르래 인양 향신료 벽돌 다락창고",
        "enName": "Pulley-Hoist Spice Loft",
        "description": "6칸 청석 모임지붕 중앙에 암스테르담 목박공(Halsgevel)을 세우고 도르래 보에 향신료 마대자루를 매단 부두 다락창고. 활짝 열린 상하층 목재 하역문 안으로 향신료 궤짝이 가득하다.",
        "cat": "harbour",
        "interior": ["warehouse", "shop"],
        "tags": [
            *COMMON_HANSE_TAGS,
            "향신료창고", "다락창고", "도르래창고", "무역창고", "창고", "항구창고",
            "spice-loft", "pakhuis", "pulley-hoist", "warehouse", "harbour-loft",
        ],
        "width": 6,
        "height": 10,
        "stamps": [
            {"part": "bg_chimney_2x2", "x": 4, "y": 0},
            _slate_roof_span(0, 1, 6),
            {"part": "c25_dutch_neck_gable_4x3", "x": 1, "y": 1},
            {"part": "c52_hoist_pulley_sack_1x2", "x": 1, "y": 2},
            _russet_wall_2f(0, 4, 6),
            {"part": "c52_win_hatch_doors_2w", "x": 1, "y": 4},
            {"part": "c25_win_spice_shutter_2w", "x": 3, "y": 4},
            _russet_wall_2f(0, 6, 6),
            {"part": "c25_win_spice_shutter_2w", "x": 1, "y": 6},
            {"part": "c52_win_hatch_doors_2w", "x": 3, "y": 6},
            _slate_plinth_1f(0, 8, 6),
            {"part": "c14_sign_tea_spice_1x1", "x": 0, "y": 8},
            {"part": "cavity_double_2x2", "x": 1, "y": 8},
            {"part": "mc_win_cellar_grate_1w", "x": 3, "y": 8},
            {"part": "mc_win_cellar_grate_1w", "x": 4, "y": 8},
            {"part": "c04_addon_grain_sacks_2x1", "x": 3, "y": 9},
            {"part": "addon_lantern_lit", "x": 5, "y": 8},
        ],
        "doorEvents": [_double_oak_door(1, 8)],
    })

    # =========================================================================
    # 04. 7×9 Stepped-Gable Bakery
    # =========================================================================
    buildings.append({
        "id": "c52_stepped_gable_bakery",
        "name": "플랑드르 계단박공 화덕 빵집",
        "enName": "Stepped-Gable Bakery",
        "description": "청석 지붕이 받치는 좌측 4칸 계단박공 빵집 본채 옆으로, 굵은 벽돌 화덕 굴뚝이 솟은 우측 3칸 평지붕 제빵 화덕실이 한 칸 후퇴해 맞물린 네덜란드 동네 빵집.",
        "cat": "town",
        "interior": ["bakery", "shop"],
        "tags": [
            *COMMON_HANSE_TAGS,
            "빵집", "베이커리", "화덕빵집", "제과점", "상점",
            "bakery", "bakkerij", "bread-shop", "stepped-gable-bakery",
        ],
        "width": 7,
        "height": 9,
        "stamps": [
            # Recessed Right 3w Brick-Oven Wing (`x=4..6, y=1..7`, baseline `y=7`)
            *_brick_flat_parapet_deck(4, 2, 3, 2, slate_slabs, west_parapet=False, east_parapet=True),
            {"part": "c04_chimney_smokestack_2x2", "x": 4, "y": 1},
            _stone_band_span(4, 5, 3, left_cap=False, right_cap=True),
            _crimson_wall_1f(4, 6, 3, left_quoin=False, right_quoin=True),
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "tc_win_casement_lit_1w", "x": 5, "y": 6},
            {"part": "c29_sign_pretzel_1x1", "x": 6, "y": 6},
            {"part": "c04_addon_grain_sacks_2x1", "x": 4, "y": 7},

            # Forward Left 4w Stepped-Gable Bakery (`x=0..3, y=0..8`, baseline `y=8`)
            {"part": "c01_chimney_brick_cottage_1x2", "x": 1, "y": 0},
            *_slate_roof_4w(0, 1),
            {"part": "bg_stepped_gable_4w", "x": 0, "y": 1},
            _crimson_wall_2f(0, 4, 4),
            {"part": "c52_win_green_sash_2w", "x": 1, "y": 4},
            _stone_band_span(0, 6, 4),
            _crimson_wall_1f(0, 7, 4),
            {"part": "c02_sign_bakery_1x1", "x": 0, "y": 7},
            {"part": "cavity_single_1x2", "x": 1, "y": 7},
            {"part": "nr_win_narrow_shop_1w", "x": 2, "y": 7},
            {"part": "addon_lantern_lit", "x": 3, "y": 7},
        ],
        "doorEvents": [_single_oak_door(1, 7)],
    })

    # =========================================================================
    # 05. 8×9 Cheese & Butter Weigh-House
    # =========================================================================
    buildings.append({
        "id": "c52_cheese_butter_weigh_house",
        "name": "알크마르 치즈·버터 계량소",
        "enName": "Cheese & Butter Weigh-House",
        "description": "황금 치즈 바퀴를 달아 무게를 재는 알크마르식 치즈·버터 계량소(Kaaswaag). 종탑이 솟은 우측 5칸 종박공 계량 본관과 동판 평지붕 좌측 치즈 숙성·인양 익랑이 입체 단차를 이룬다.",
        "cat": "town",
        "interior": ["shop", "great_hall"],
        "tags": [
            *COMMON_HANSE_TAGS,
            "치즈계량소", "계량소", "치즈상점", "버터시장", "교역회관", "상점",
            "cheese-weigh-house", "kaaswaag", "weigh-house", "dairy-market",
        ],
        "width": 8,
        "height": 9,
        "stamps": [
            # Recessed Left 3w Copper-Deck Cheese Hoist Wing (`x=0..2, y=2..7`, baseline `y=7`)
            *_brick_flat_parapet_deck(0, 2, 3, 2, copper_slabs, west_parapet=True, east_parapet=False),
            {"part": "c25_roof_hoist_beam_1x2", "x": 1, "y": 3},
            _stone_band_span(0, 5, 3, left_cap=True, right_cap=False),
            _crimson_wall_1f(0, 6, 3, left_quoin=True, right_quoin=False),
            {"part": "c19_sign_scales_law_1x1", "x": 0, "y": 6},
            {"part": "bg_win_merchant_1w", "x": 1, "y": 6},
            {"part": "c29_addon_cheese_rack_2x1", "x": 0, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},

            # Forward Right 5w Bell-Slate Weigh Hall (`x=3..7, y=0..8`, baseline `y=8`)
            {"part": "c01_chimney_brick_cottage_1x2", "x": 4, "y": 0},
            {"part": "c52_bell_slate_gable_5x3", "x": 3, "y": 1},
            _crimson_wall_2f(3, 4, 5),
            {"part": "c25_win_dutch_cross_2w", "x": 4, "y": 4},
            {"part": "bg_win_merchant_1w", "x": 6, "y": 4},
            _stone_band_span(3, 6, 5),
            {"part": "c52_sign_hanse_crest_2x1", "x": 4, "y": 6},
            _crimson_wall_1f(3, 7, 5),
            {"part": "addon_lantern_lit", "x": 3, "y": 7},
            {"part": "cavity_double_2x2", "x": 4, "y": 7},
            {"part": "bg_win_merchant_1w", "x": 6, "y": 7},
            {"part": "c07_sign_bank_coins_1x1", "x": 7, "y": 7},
        ],
        "doorEvents": [_double_oak_door(4, 7)],
    })

    # =========================================================================
    # 06. 8×10 Twin-Shutter Brick Residence
    # =========================================================================
    buildings.append({
        "id": "c52_twin_shutter_brick_residence",
        "name": "녹색 덧문 적벽돌 부유층 주택",
        "enName": "Twin-Shutter Brick Residence",
        "description": "운하 녹색(Grachtengroen) 루버 덧문과 튤립 창가 화분이 층마다 정돈된 5칸 플랑드르 계단박공 본채 옆으로, 3칸 적벽돌 테라스 온실 익랑이 한 칸 물러선 운하 상류층 주택.",
        "cat": "town",
        "interior": ["house"],
        "tags": [
            *COMMON_HANSE_TAGS,
            "녹색덧문", "부유층주택", "적벽돌주택", "상류층저택", "민가", "주택",
            "shutter-residence", "green-shutter", "flemish-house", "canal-residence",
        ],
        "width": 8,
        "height": 10,
        "stamps": [
            # Recessed Right 3w Flemish-Brick Terrace Wing (`x=5..7, y=2..8`, baseline `y=8`)
            *_brick_flat_parapet_deck(5, 2, 3, 2, flemish_slabs, west_parapet=False, east_parapet=True),
            {"part": "c13_roof_potted_herbs_2x1", "x": 5, "y": 3},
            _crimson_wall_2f(5, 5, 3, left_quoin=False, right_quoin=True),
            {"part": "c52_win_green_sash_2w", "x": 5, "y": 5},
            _crimson_wall_1f(5, 7, 3, left_quoin=False, right_quoin=True),
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 7},
            {"part": "ci_win_green_1w", "x": 6, "y": 7},
            {"part": "c01_addon_flowerbed_2x1", "x": 5, "y": 8},

            # Forward Left 5w Flemish Crowstep Residence (`x=0..4, y=0..9`, baseline `y=9`)
            {"part": "eu_flemish_crowstep_gable_5w", "x": 0, "y": 0},
            _crimson_wall_2f(0, 5, 5),
            {"part": "c52_win_green_sash_2w", "x": 1, "y": 5},
            {"part": "ci_win_green_1w", "x": 3, "y": 5},
            _stone_band_span(0, 7, 5),
            _crimson_wall_1f(0, 8, 5),
            {"part": "c01_sign_home_wreath_1x1", "x": 0, "y": 8},
            {"part": "c52_almshouse_arch_cavity_2x2", "x": 1, "y": 8},
            {"part": "ci_win_green_1w", "x": 3, "y": 8},
            {"part": "addon_lantern_lit", "x": 4, "y": 8},
        ],
        "doorEvents": [_hofje_arch_door(1, 8)],
    })

    # =========================================================================
    # 07. 9×9 Hanseatic Cloth-Dyer's House
    # =========================================================================
    buildings.append({
        "id": "c52_hanseatic_cloth_dyers_house",
        "name": "한자 직물 염색공 적벽돌 공방",
        "enName": "Hanseatic Cloth-Dyer's House",
        "description": "겐트·뤼베크 모직물 길드 장인의 직물 염색 공방 겸 직매장. 원단 자루 인양기가 달린 4칸 계단박공 공방동 옆 평지붕 테라스 위에서 오색 염색 천이 바닷바람에 건조된다.",
        "cat": "town",
        "interior": ["workshop", "shop"],
        "tags": [
            *COMMON_HANSE_TAGS,
            "염색공방", "직물공방", "포목점", "재단소", "공방", "상점",
            "cloth-dyer", "dyeworks", "textile-workshop", "draper", "workshop",
        ],
        "width": 9,
        "height": 9,
        "stamps": [
            # Recessed Right 5w Dyeing Terrace Workshop (`x=4..8, y=2..7`, baseline `y=7`)
            *_brick_flat_parapet_deck(4, 2, 5, 2, slate_slabs, west_parapet=False, east_parapet=True),
            {"part": "c16_roof_dye_racks_2x2", "x": 5, "y": 2},
            {"part": "c52_hoist_pulley_sack_1x2", "x": 7, "y": 3},
            _oak_bg_band(4, 5, 5, left_cap=False, right_cap=True),
            _slate_plinth_1f(4, 6, 5, left_quoin=False, right_quoin=True),
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "c02_win_tailor_display_2w", "x": 5, "y": 6},
            {"part": "c01_addon_water_barrel_1x2", "x": 7, "y": 6},
            {"part": "c16_addon_dye_vats_2x1", "x": 5, "y": 7},

            # Forward Left 4w Russet-Brick Crowstep Loft (`x=0..3, y=0..8`, baseline `y=8`)
            {"part": "c01_chimney_brick_cottage_1x2", "x": 1, "y": 0},
            *_slate_roof_4w(0, 1),
            {"part": "bg_stepped_gable_4w", "x": 0, "y": 1},
            _russet_wall_2f(0, 4, 4),
            {"part": "tc_win_ajar_laundry_2w", "x": 1, "y": 4},
            _oak_bg_band(0, 6, 4),
            _slate_plinth_1f(0, 7, 4),
            {"part": "c02_sign_tailor_1x1", "x": 0, "y": 7},
            {"part": "cavity_single_1x2", "x": 1, "y": 7},
            {"part": "bg_win_merchant_1w", "x": 2, "y": 7},
            {"part": "addon_lantern_lit", "x": 3, "y": 7},
        ],
        "doorEvents": [_single_oak_door(1, 7)],
    })

    # =========================================================================
    # 08. 9×10 Brick Clock-Gable Counting Office
    # =========================================================================
    buildings.append({
        "id": "c52_brick_clock_counting_office",
        "name": "시계박공 적벽돌 회계사무소",
        "enName": "Brick Clock-Gable Counting Office",
        "description": "황금 시계판과 한자 범선 문장 부조가 정중앙을 장식하는 우측 4칸 종박공 회계탑 옆으로, 철창 금고창을 갖춘 좌측 5칸 동판 평지붕 원장 보관실이 연결된 한자 콘토르(Kontor) 회계소.",
        "cat": "town",
        "interior": ["study", "great_hall"],
        "tags": [
            *COMMON_HANSE_TAGS,
            "회계사무소", "회계소", "시계박공", "환전소", "은행", "서재",
            "counting-office", "kontor", "clock-gable", "ledger-house", "study",
        ],
        "width": 9,
        "height": 10,
        "stamps": [
            # Recessed Left 5w Copper-Parapet Ledger Vault Wing (`x=0..4, y=2..8`, baseline `y=8`)
            *_brick_flat_parapet_deck(0, 2, 5, 2, copper_slabs, west_parapet=True, east_parapet=False),
            {"part": "c11_roof_skylight_2x1", "x": 1, "y": 3},
            _crimson_wall_2f(0, 5, 5, left_quoin=True, right_quoin=False),
            {"part": "c52_win_green_sash_2w", "x": 1, "y": 5},
            {"part": "bg_win_merchant_1w", "x": 3, "y": 5},
            _crimson_wall_1f(0, 7, 5, left_quoin=True, right_quoin=False),
            {"part": "c28_sign_crown_ledger_1x1", "x": 0, "y": 7},
            {"part": "c09_win_prison_bars_2w", "x": 1, "y": 7},
            {"part": "bg_win_merchant_1w", "x": 3, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 6},

            # Forward Right 4w Bell-Gable Clock Counting Tower (`x=5..8, y=0..9`, baseline `y=9`)
            *_slate_roof_4w(5, 0),
            {"part": "c25_dutch_bell_gable_4x3", "x": 5, "y": 0},
            _crimson_wall_2f(5, 3, 4),
            {"part": "c07_clockface_2x2", "x": 6, "y": 3},
            _stone_band_span(5, 5, 4),
            {"part": "c52_sign_hanse_crest_2x1", "x": 6, "y": 5},
            _crimson_wall_2f(5, 6, 4),
            {"part": "bg_win_balcony_2w", "x": 6, "y": 6},
            _crimson_wall_1f(5, 8, 4),
            {"part": "c07_sign_bank_coins_1x1", "x": 5, "y": 8},
            {"part": "c52_almshouse_arch_cavity_2x2", "x": 6, "y": 8},
            {"part": "addon_lantern_lit", "x": 8, "y": 8},
        ],
        "doorEvents": [_hofje_arch_door(6, 8)],
    })

    # =========================================================================
    # 09. 10×9 Twin-Gable Dock Warehouse
    # =========================================================================
    buildings.append({
        "id": "c52_twin_gable_dock_warehouse",
        "name": "쌍박공 부두 적벽돌 하역창고",
        "enName": "Twin-Gable Dock Warehouse",
        "description": "습기에 강한 현무암·청석 기단 위에 계단박공과 목박공 두 채의 하역 타워를 마주 세우고, 중앙 후퇴 하역장과 계류 기둥·닻 사슬을 배치한 함부르크·뤼베크식 부두 창고.",
        "cat": "harbour",
        "interior": ["warehouse"],
        "tags": [
            *COMMON_HANSE_TAGS,
            "부두창고", "하역창고", "쌍박공창고", "항만창고", "창고", "해운창고",
            "dock-warehouse", "speicher", "twin-gable", "harbour-warehouse", "cargo-depot",
        ],
        "width": 10,
        "height": 9,
        "stamps": [
            # Recessed Center Bridged Cargo Link (`x=3..6, y=2..7`, baseline `y=7` + cobble apron `y=8`)
            *_brick_flat_parapet_deck(3, 2, 4, 2, slate_slabs, west_parapet=False, east_parapet=False),
            {"part": "c52_hoist_pulley_sack_1x2", "x": 4, "y": 3},
            _oak_bg_band(3, 5, 4, left_cap=False, right_cap=False),
            {"part": "c52_sign_hanse_crest_2x1", "x": 4, "y": 5},
            _slate_plinth_1f(3, 6, 4, left_quoin=False, right_quoin=False),
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 5},
            {"part": "cavity_double_2x2", "x": 4, "y": 6},
            {"part": "tc2_courtyard_floor_mA", "x": 4, "y": 8},
            {"part": "tc2_courtyard_floor_mB", "x": 5, "y": 8},

            # Forward Left 4w Crowstep Dock Tower (`x=0..3, y=0..8`, baseline `y=8`)
            {"part": "c01_chimney_brick_cottage_1x2", "x": 1, "y": 0},
            *_slate_roof_4w(0, 1),
            {"part": "bg_stepped_gable_4w", "x": 0, "y": 1},
            _russet_wall_2f(0, 4, 4),
            {"part": "c52_win_hatch_doors_2w", "x": 1, "y": 4},
            _oak_bg_band(0, 6, 4),
            _slate_plinth_1f(0, 7, 4),
            {"part": "c06_sign_anchor_1x1", "x": 0, "y": 7},
            {"part": "mc_win_cellar_grate_1w", "x": 1, "y": 7},
            {"part": "mc_win_cellar_grate_1w", "x": 2, "y": 7},
            {"part": "c23_addon_mooring_posts_2x1", "x": 1, "y": 8},

            # Forward Right 4w Neck-Gable Dock Tower (`x=6..9, y=0..8`, baseline `y=8`)
            {"part": "c01_chimney_brick_cottage_1x2", "x": 7, "y": 0},
            *_slate_roof_4w(6, 1),
            {"part": "c25_dutch_neck_gable_4x3", "x": 6, "y": 1},
            _russet_wall_2f(6, 4, 4),
            {"part": "c52_win_hatch_doors_2w", "x": 7, "y": 4},
            _oak_bg_band(6, 6, 4),
            _slate_plinth_1f(6, 7, 4),
            {"part": "mc_win_cellar_grate_1w", "x": 7, "y": 7},
            {"part": "mc_win_cellar_grate_1w", "x": 8, "y": 7},
            {"part": "c35_addon_anchor_chain_2x1", "x": 7, "y": 8},
        ],
        "doorEvents": [_double_oak_door(4, 6)],
    })

    # =========================================================================
    # 10. 10×9 Brick Brew-House & Malt Loft
    # =========================================================================
    buildings.append({
        "id": "c52_brick_brewhouse_malt_loft",
        "name": "적벽돌 양조장·맥아 건조 다락",
        "enName": "Brick Brew-House & Malt Loft",
        "description": "보리 자루 인양기가 달린 좌측 5칸 플랑드르 계단박공 맥아 다락동과 원추형 적벽돌 맥아 건조탑(Oast Kiln)이 솟은 우측 당화 가마솥 별관이 맞물린 북해 전통 맥주 양조장.",
        "cat": "town",
        "interior": ["brewery", "workshop"],
        "tags": [
            *COMMON_HANSE_TAGS,
            "양조장", "맥주양조장", "맥아다락", "브루어리", "주조장", "공방",
            "brewhouse", "brewery", "brouwerij", "malt-loft", "oast-kiln",
        ],
        "width": 10,
        "height": 9,
        "stamps": [
            # Recessed Right 5w Malt-Kiln & Mash Wing (`x=5..9, y=0..7`, baseline `y=7`)
            *_brick_flat_parapet_deck(5, 2, 5, 2, slate_slabs, west_parapet=False, east_parapet=True),
            {"part": "c38_roof_oast_kiln_cowl_3x4", "x": 6, "y": 0},
            _stone_band_span(5, 5, 5, left_cap=False, right_cap=True),
            _crimson_wall_1f(5, 6, 5, left_quoin=False, right_quoin=True),
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 6},
            {"part": "c03_win_warm_hearth_2w", "x": 6, "y": 6},
            {"part": "c03_sign_wine_cask_1x1", "x": 8, "y": 6},
            {"part": "c03_addon_keg_rack_2x1", "x": 6, "y": 7},

            # Forward Left 5w Flemish Crowstep Malt-Loft Hall (`x=0..4, y=0..8`, baseline `y=8`)
            {"part": "eu_flemish_crowstep_gable_5w", "x": 0, "y": 0},
            {"part": "c52_hoist_pulley_sack_1x2", "x": 2, "y": 1},
            _oak_bg_band(0, 5, 5),
            _stone_band_span(0, 6, 5),
            _crimson_wall_1f(0, 7, 5),
            {"part": "c04_sign_brewery_1x1", "x": 0, "y": 7},
            {"part": "cavity_double_2x2", "x": 1, "y": 7},
            {"part": "bg_win_merchant_1w", "x": 3, "y": 7},
            {"part": "addon_lantern_lit", "x": 4, "y": 7},
        ],
        "doorEvents": [_double_oak_door(1, 7)],
    })

    # =========================================================================
    # 11. 10×10 Double-Frontage Dutch Rowhouses (2 doors)
    # =========================================================================
    buildings.append({
        "id": "c52_double_frontage_rowhouses",
        "name": "쌍둥이 전면 네덜란드 적벽돌 연립주택",
        "enName": "Double-Frontage Dutch Rowhouses",
        "description": "붉은 종박공 주택과 한 칸 북쪽으로 물러선 한자 첨탑박공 주택 두 채가 나란히 붙은 2세대 적벽돌 연립주택. 서로 다른 벽돌 색조와 개별 현관문·화단 앞마당이 생동감을 준다.",
        "cat": "town",
        "interior": ["house"],
        "tags": [
            *COMMON_HANSE_TAGS,
            "연립주택", "2세대주택", "쌍둥이주택", "타운하우스", "민가", "주택",
            "double-frontage", "rowhouses", "two-door", "duplex", "canal-row",
        ],
        "width": 10,
        "height": 10,
        "stamps": [
            # Recessed Right 5w Hanseatic Pinnacle Rowhouse B (`x=5..9, y=0..8`, baseline `y=8` + stoop `y=9`)
            {"part": "eu_hanse_pinnacle_gable_5w", "x": 5, "y": 0},
            _russet_wall_2f(5, 5, 5),
            {"part": "c25_win_dutch_cross_2w", "x": 6, "y": 5},
            {"part": "bg_win_merchant_1w", "x": 8, "y": 5},
            _slate_plinth_1f(5, 7, 5),
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 7},
            {"part": "cavity_single_1x2", "x": 6, "y": 7},
            {"part": "c52_win_green_sash_2w", "x": 7, "y": 7},
            *[
                {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 9}
                for cx in range(5, 10)
            ],
            {"part": "c01_addon_flowerbed_2x1", "x": 7, "y": 9},

            # Forward Left 5w Bell-Slate Rowhouse A (`x=0..4, y=0..9`, baseline `y=9`)
            {"part": "c01_chimney_brick_cottage_1x2", "x": 1, "y": 0},
            {"part": "c52_bell_slate_gable_5x3", "x": 0, "y": 1},
            _crimson_wall_2f(0, 4, 5),
            {"part": "c52_win_green_sash_2w", "x": 1, "y": 4},
            {"part": "ci_win_green_1w", "x": 3, "y": 4},
            _crimson_wall_2f(0, 6, 5),
            {"part": "tc_win_flowerbox_lit_2w", "x": 1, "y": 6},
            {"part": "ci_win_green_1w", "x": 3, "y": 6},
            _crimson_wall_1f(0, 8, 5),
            {"part": "addon_lantern_lit", "x": 0, "y": 8},
            {"part": "cavity_single_1x2", "x": 1, "y": 8},
            {"part": "ci_win_green_shutter_2w", "x": 2, "y": 8},
        ],
        "doorEvents": [
            _single_oak_door(1, 8),
            _single_oak_door(6, 7),
        ],
    })

    # =========================================================================
    # 12. 11×9 Dutch Flower-Bulb Market Shop
    # =========================================================================
    buildings.append({
        "id": "c52_flower_bulb_market_shop",
        "name": "네덜란드 튤립·구근 화훼상점",
        "enName": "Dutch Flower-Bulb Market Shop",
        "description": "따스한 황토빛 벽돌 종박공과 기와 모임지붕이 어우러진 6칸 구근 전문 본점 옆으로, 유리 천창 온실 평지붕을 얹은 5칸 화훼 진열 별관이 이어진 암스테르담 꽃시장 상점.",
        "cat": "town",
        "interior": ["shop"],
        "tags": [
            *COMMON_HANSE_TAGS,
            "꽃집", "화훼상점", "튤립상점", "구근시장", "원예점", "상점",
            "flower-market", "bulb-shop", "bloemenmarkt", "florist", "tulip-shop",
        ],
        "width": 11,
        "height": 9,
        "stamps": [
            # Recessed Right 5w Skylight Bulb-Forcing Wing (`x=6..10, y=2..7`, baseline `y=7`)
            *_brick_flat_parapet_deck(6, 2, 5, 2, flemish_slabs, west_parapet=False, east_parapet=True),
            {"part": "c14_roof_green_skylight_2x2", "x": 7, "y": 2},
            {"part": "c12_roof_planter_trim_2x1", "x": 9, "y": 3},
            _oak_bg_band(6, 5, 5, left_cap=False, right_cap=True),
            _crimson_wall_1f(6, 6, 5, left_quoin=False, right_quoin=True),
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
            {"part": "ci_win_green_flowerbox_2w", "x": 7, "y": 6},
            {"part": "c14_sign_florist_1x1", "x": 9, "y": 6},
            {"part": "c14_addon_flower_stall_2x1", "x": 7, "y": 7},
            {"part": "c05_addon_herb_planters_2x1", "x": 9, "y": 7},

            # Forward Left 6w Golden-Brick Bell-Gable Emporium (`x=0..5, y=0..8`, baseline `y=8`)
            _slate_roof_span(0, 0, 6),
            {"part": "eu_dutch_bell_gable_6w", "x": 0, "y": 0},
            _oak_bg_band(0, 5, 6),
            _stone_band_span(0, 6, 6),
            {"part": "c14_addon_striped_awning_3x1", "x": 1, "y": 6},
            _crimson_wall_1f(0, 7, 6),
            {"part": "c25_sign_tulip_guild_1x1", "x": 0, "y": 7},
            {"part": "tc_win_flowerbox_day_2w", "x": 1, "y": 7},
            {"part": "cavity_double_2x2", "x": 3, "y": 7},
            {"part": "addon_lantern_lit", "x": 5, "y": 7},
        ],
        "doorEvents": [_double_oak_door(3, 7)],
    })

    # =========================================================================
    # 13. 11×10 Stepped-Gable Apothecary & Lab
    # =========================================================================
    buildings.append({
        "id": "c52_stepped_gable_apothecary_lab",
        "name": "계단박공 연금 약재상·증류 연구소",
        "enName": "Stepped-Gable Apothecary & Lab",
        "description": "동제 증류기 굴뚝과 약초 건조대가 얹힌 좌측 5칸 동판 평지붕 연금 연구동 앞으로, 6칸 청석 모임지붕과 계단박공을 얹은 약재 조제 본관이 한 칸 돌출된 라이덴식 약방.",
        "cat": "town",
        "interior": ["shop", "study", "workshop"],
        "tags": [
            *COMMON_HANSE_TAGS,
            "약방", "약재상", "연금술사", "증류연구소", "약국", "공방", "상점",
            "apothecary", "alchemy-lab", "herbalist", "dispensary", "laboratory",
        ],
        "width": 11,
        "height": 10,
        "stamps": [
            # Recessed Left 5w Copper-Roof Alembic Lab Wing (`x=0..4, y=1..8`, baseline `y=8`)
            *_brick_flat_parapet_deck(0, 2, 5, 2, copper_slabs, west_parapet=True, east_parapet=False),
            {"part": "c36_chimney_alembic_hood_2x2", "x": 1, "y": 1},
            {"part": "c17_roof_herb_drying_2x1", "x": 3, "y": 3},
            _crimson_wall_2f(0, 5, 5, left_quoin=True, right_quoin=False),
            {"part": "c05_win_arcane_stained_2w", "x": 1, "y": 5},
            {"part": "common_win_oculus_1w", "x": 3, "y": 5},
            _crimson_wall_1f(0, 7, 5, left_quoin=True, right_quoin=False),
            {"part": "c05_sign_star_wand_1x1", "x": 0, "y": 7},
            {"part": "c52_win_green_sash_2w", "x": 1, "y": 7},
            {"part": "c05_addon_herb_planters_2x1", "x": 1, "y": 8},
            {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 6},

            # Forward Right 6w Stepped-Gable Dispensary (`x=5..10, y=0..9`, baseline `y=9`)
            {"part": "bg_chimney_2x2", "x": 8, "y": 0},
            _slate_roof_span(5, 1, 6),
            {"part": "bg_stepped_gable_4w", "x": 6, "y": 1},
            _crimson_wall_2f(5, 4, 6),
            {"part": "c52_win_green_sash_2w", "x": 6, "y": 4},
            {"part": "c25_win_dutch_cross_2w", "x": 8, "y": 4},
            _crimson_wall_2f(5, 6, 6),
            {"part": "c25_win_dutch_cross_2w", "x": 6, "y": 6},
            {"part": "c52_win_green_sash_2w", "x": 8, "y": 6},
            _crimson_wall_1f(5, 8, 6),
            {"part": "c05_sign_potion_1x1", "x": 5, "y": 8},
            {"part": "c52_almshouse_arch_cavity_2x2", "x": 6, "y": 8},
            {"part": "tc_win_shop_awning_2w", "x": 8, "y": 8},
            {"part": "addon_lantern_lit", "x": 10, "y": 8},
        ],
        "doorEvents": [_hofje_arch_door(6, 8)],
    })

    # =========================================================================
    # 14. 12×9 Hanseatic Grain Exchange
    # =========================================================================
    buildings.append({
        "id": "c52_hanseatic_grain_exchange",
        "name": "한자동맹 곡물 거래소",
        "enName": "Hanseatic Grain Exchange",
        "description": "발트해와 북해의 밀·호밀 시세를 결정하는 단치히·리가풍 한자동맹 곡물 거래소(Kornbörse). 대리석 코핑 평지붕 곡물 저장 익랑 앞으로 종박공과 범선 문장 부조가 빛나는 중앙 본관이 돌출되어 있다.",
        "cat": "harbour",
        "interior": ["great_hall", "warehouse"],
        "tags": [
            *COMMON_HANSE_TAGS,
            "곡물거래소", "거래소", "곡물창고", "상업회관", "무역회관", "항만거래소",
            "grain-exchange", "kornboerse", "corn-exchange", "bourse", "staple-hall",
        ],
        "width": 12,
        "height": 9,
        "stamps": [
            # Recessed 12w Marble-Coping Grain Storage Wings (`x=0..11, y=2..7`, baseline `y=7`)
            *_brick_flat_parapet_deck(0, 2, 12, 2, slate_slabs, marble_coping=True),
            {"part": "c22_roof_grain_drying_2x1", "x": 1, "y": 3},
            {"part": "c12_roof_cargo_hoist_2x2", "x": 9, "y": 2},
            _oak_bg_band(0, 5, 12),
            _slate_plinth_1f(0, 6, 12),
            {"part": "bg_win_merchant_1w", "x": 1, "y": 6},
            {"part": "c04_addon_grain_sacks_2x1", "x": 0, "y": 7},
            {"part": "bg_win_merchant_1w", "x": 10, "y": 6},
            {"part": "c04_addon_grain_sacks_2x1", "x": 10, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},

            # Forward Center 6w Bell-Gable Grain Hall (`x=3..8, y=0..8`, baseline `y=8`)
            _slate_roof_span(3, 0, 6),
            {"part": "c25_dutch_bell_gable_4x3", "x": 4, "y": 0},
            {"part": "c52_hoist_pulley_sack_1x2", "x": 3, "y": 1},
            _russet_wall_2f(3, 3, 6),
            {"part": "c52_win_hatch_doors_2w", "x": 4, "y": 3},
            {"part": "c25_win_dutch_cross_2w", "x": 6, "y": 3},
            _stone_band_span(3, 5, 6),
            _oak_bg_band(3, 6, 6),
            {"part": "c52_sign_hanse_crest_2x1", "x": 5, "y": 5},
            _slate_plinth_1f(3, 7, 6),
            {"part": "c19_sign_scales_law_1x1", "x": 3, "y": 7},
            {"part": "bg_win_merchant_1w", "x": 4, "y": 7},
            {"part": "cavity_double_2x2", "x": 5, "y": 7},
            {"part": "bg_win_merchant_1w", "x": 7, "y": 7},
            {"part": "addon_lantern_lit", "x": 8, "y": 7},
        ],
        "doorEvents": [_double_oak_door(5, 7)],
    })

    # =========================================================================
    # 15. 12×10 Triple-Unit Brick Canal Terrace (3 doors)
    # =========================================================================
    buildings.append({
        "id": "c52_triple_canal_terrace",
        "name": "3연속 운하 계단박공 테라스 주택",
        "enName": "Triple-Unit Brick Canal Terrace",
        "description": "목박공·계단박공·종박공 4칸씩 세 채가 운하를 따라 리듬감 있게 늘어선 3세대 적벽돌 테라스 주택. 중앙 세대를 한 칸 북쪽으로 물려 포석 현관 마당과 세 개의 독립 출입구를 마련했다.",
        "cat": "town",
        "interior": ["house"],
        "tags": [
            *COMMON_HANSE_TAGS,
            "3연주택", "테라스주택", "운하연립", "다세대주택", "타운하우스", "주택",
            "triple-terrace", "three-door", "canal-terrace", "rowhouses",
        ],
        "width": 12,
        "height": 10,
        "stamps": [
            # Middle Unit 2 (`x=4..7`, recessed `baseline y=8` + cobble stoop `y=9`)
            *_slate_roof_4w(4, 0),
            {"part": "bg_stepped_gable_4w", "x": 4, "y": 0},
            _russet_wall_2f(4, 3, 4),
            {"part": "c25_win_dutch_cross_2w", "x": 5, "y": 3},
            _russet_wall_2f(4, 5, 4),
            {"part": "c52_win_green_sash_2w", "x": 5, "y": 5},
            _slate_plinth_1f(4, 7, 4),
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 6},
            {"part": "cavity_single_1x2", "x": 5, "y": 7},
            {"part": "bg_win_merchant_1w", "x": 6, "y": 7},
            *[
                {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 9}
                for cx in range(4, 8)
            ],
            {"part": "c01_addon_flowerbed_2x1", "x": 6, "y": 9},

            # Left Unit 1 (`x=0..3`, forward `baseline y=9`, Neck Gable)
            {"part": "c01_chimney_brick_cottage_1x2", "x": 1, "y": 0},
            *_slate_roof_4w(0, 1),
            {"part": "c25_dutch_neck_gable_4x3", "x": 0, "y": 1},
            _crimson_wall_2f(0, 4, 4),
            {"part": "c52_win_green_sash_2w", "x": 1, "y": 4},
            _crimson_wall_2f(0, 6, 4),
            {"part": "tc_win_flowerbox_lit_2w", "x": 1, "y": 6},
            _crimson_wall_1f(0, 8, 4),
            {"part": "addon_lantern_lit", "x": 0, "y": 8},
            {"part": "cavity_single_1x2", "x": 1, "y": 8},
            {"part": "ci_win_green_shutter_2w", "x": 2, "y": 8},

            # Right Unit 3 (`x=8..11`, forward `baseline y=9`, Bell Gable)
            {"part": "c01_chimney_brick_cottage_1x2", "x": 9, "y": 0},
            *_slate_roof_4w(8, 1),
            {"part": "c25_dutch_bell_gable_4x3", "x": 8, "y": 1},
            _crimson_wall_2f(8, 4, 4),
            {"part": "bg_win_arch_lit_2w", "x": 9, "y": 4},
            _crimson_wall_2f(8, 6, 4),
            {"part": "bg_win_balcony_2w", "x": 9, "y": 6},
            _crimson_wall_1f(8, 8, 4),
            {"part": "c01_sign_home_wreath_1x1", "x": 8, "y": 8},
            {"part": "cavity_single_1x2", "x": 9, "y": 8},
            {"part": "bg_win_merchant_1w", "x": 10, "y": 8},
            {"part": "addon_lantern_lit", "x": 11, "y": 8},
        ],
        "doorEvents": [
            _single_oak_door(1, 8),
            _single_oak_door(5, 7),
            _single_oak_door(9, 8),
        ],
    })

    # =========================================================================
    # 16. 13×10 Brick Courtyard Almshouse (`Hofje`, 2 doors)
    # =========================================================================
    buildings.append({
        "id": "c52_brick_courtyard_hofje",
        "name": "호프예 적벽돌 중정 구빈원",
        "enName": "Brick Courtyard Almshouse (Hofje)",
        "description": "하를럼·라이덴의 전통 자선 중정 공동체인 호프예(Hofje) 적벽돌 구빈원. 2칸 후퇴한 중앙 종박공 예배·사감동 아치문과 전진 배치된 좌측 계단박공 문지기채 출입문 두 곳을 갖춘 아늑한 U자 중정 건축이다.",
        "cat": "town",
        "interior": ["house", "great_hall"],
        "tags": [
            *COMMON_HANSE_TAGS,
            "호프예", "구빈원", "자선원", "중정주택", "기숙사", "양로원",
            "hofje", "almshouse", "courtyard-almshouse", "two-door", "charity-court",
        ],
        "width": 13,
        "height": 10,
        "stamps": [
            # Recessed Central 5w Hofje Regent Chapel (`x=4..8, y=0..7`, baseline `y=7` + courtyard `y=8..9`)
            {"part": "c01_chimney_brick_cottage_1x2", "x": 5, "y": 0},
            {"part": "c52_bell_slate_gable_5x3", "x": 4, "y": 1},
            _crimson_wall_2f(4, 4, 5),
            {"part": "c52_win_green_sash_2w", "x": 5, "y": 4},
            {"part": "ci_win_green_1w", "x": 7, "y": 4},
            _crimson_wall_1f(4, 6, 5),
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 5},
            {"part": "c19_sign_hearth_cross_1x1", "x": 4, "y": 6},
            {"part": "c52_almshouse_arch_cavity_2x2", "x": 5, "y": 6},
            {"part": "ci_win_green_1w", "x": 7, "y": 6},
            *[
                {"part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": cy}
                for cy in (8, 9)
                for cx in range(4, 9)
            ],
            {"part": "c01_addon_flowerbed_2x1", "x": 7, "y": 9},

            # Forward Left 4w Crowstep Gatekeeper Cottage (`x=0..3, y=1..9`, baseline `y=9`, Door #1)
            *_slate_roof_4w(0, 1),
            {"part": "bg_stepped_gable_4w", "x": 0, "y": 1},
            _crimson_wall_2f(0, 4, 4),
            {"part": "c52_win_green_sash_2w", "x": 1, "y": 4},
            _crimson_wall_2f(0, 6, 4),
            {"part": "c25_win_dutch_cross_2w", "x": 1, "y": 6},
            _crimson_wall_1f(0, 8, 4),
            {"part": "addon_lantern_lit", "x": 0, "y": 8},
            {"part": "cavity_single_1x2", "x": 1, "y": 8},
            {"part": "ci_win_green_shutter_2w", "x": 2, "y": 8},

            # Forward Right 4w Flat Brick-Parapet Matron Wing (`x=9..12, y=1..9`, baseline `y=9`)
            *_brick_flat_parapet_deck(9, 2, 4, 2, slate_slabs),
            {"part": "c30_roof_school_belfry_2x2", "x": 10, "y": 1},
            _crimson_wall_2f(9, 5, 4),
            {"part": "c52_win_green_sash_2w", "x": 10, "y": 5},
            _stone_band_span(9, 7, 4),
            _crimson_wall_1f(9, 8, 4),
            {"part": "ci_win_green_flowerbox_2w", "x": 10, "y": 8},
        ],
        "doorEvents": [
            _single_oak_door(1, 8),
            _hofje_arch_door(5, 6),
        ],
    })

    # =========================================================================
    # 17. 13×10 Brewers' Guild Hall
    # =========================================================================
    buildings.append({
        "id": "c52_brewers_guild_hall",
        "name": "한자 양조업자 길드회관",
        "enName": "Brewers' Guild Hall",
        "description": "안트베르펜·브뤼허 양조 조합을 본뜬 3단 계단식 적벽돌 길드회관. 5칸 고딕 첨탑박공 연회 본관에서 4칸 청석 지붕 시음동, 4칸 동판 평지붕 비어가든 별관으로 1칸씩 후퇴하는 깊이를 자랑한다.",
        "cat": "town",
        "interior": ["brewery", "tavern", "great_hall"],
        "tags": [
            *COMMON_HANSE_TAGS,
            "양조길드", "길드회관", "양조장", "비어가든", "연회장", "주점",
            "brewers-guild", "guildhall", "brouwershuis", "beer-hall", "brewery",
        ],
        "width": 13,
        "height": 10,
        "stamps": [
            # Tier 3 Rightmost 4w Copper Beer-Garden Wing (`x=9..12, y=3..7`, baseline `y=7`)
            *_brick_flat_parapet_deck(9, 3, 4, 2, copper_slabs, west_parapet=False, east_parapet=True),
            {"part": "c12_roof_pergola_2x2", "x": 10, "y": 3},
            _crimson_wall_1f(9, 6, 4, left_quoin=False, right_quoin=True),
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},
            {"part": "c03_win_warm_hearth_2w", "x": 10, "y": 6},
            {"part": "c03_addon_tavern_table_2x1", "x": 10, "y": 7},

            # Tier 2 Middle 4w Pitched-Slate Tasting Hall (`x=5..8, y=0..8`, baseline `y=8`)
            {"part": "bg_chimney_2x2", "x": 6, "y": 0},
            *_slate_roof_4w(5, 1),
            _crimson_wall_2f(5, 4, 4, left_quoin=False, right_quoin=True),
            {"part": "c52_win_green_sash_2w", "x": 6, "y": 4},
            _stone_band_span(5, 6, 4, left_cap=False, right_cap=True),
            _crimson_wall_1f(5, 7, 4, left_quoin=False, right_quoin=True),
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 7},
            {"part": "tc_win_leaded_tavern_2w", "x": 6, "y": 7},
            {"part": "c03_addon_keg_rack_2x1", "x": 6, "y": 8},

            # Tier 1 Forward Left 5w Hanseatic Pinnacle Guild Hall (`x=0..4, y=0..9`, baseline `y=9`)
            {"part": "eu_hanse_pinnacle_gable_5w", "x": 0, "y": 0},
            _crimson_wall_2f(0, 5, 5),
            {"part": "tc2_banner_guild_1x2", "x": 0, "y": 5},
            {"part": "rm_win_juliette_lit_2w", "x": 1, "y": 5},
            {"part": "bg_win_merchant_1w", "x": 3, "y": 5},
            {"part": "tc2_banner_crest_alt_1x2", "x": 4, "y": 5},
            _stone_band_span(0, 7, 5),
            {"part": "c52_sign_hanse_crest_2x1", "x": 1, "y": 7},
            _crimson_wall_1f(0, 8, 5),
            {"part": "c04_sign_brewery_1x1", "x": 0, "y": 8},
            {"part": "c52_almshouse_arch_cavity_2x2", "x": 1, "y": 8},
            {"part": "bg_win_merchant_1w", "x": 3, "y": 8},
            {"part": "addon_lantern_lit", "x": 4, "y": 8},
        ],
        "doorEvents": [_hofje_arch_door(1, 8)],
    })

    # =========================================================================
    # 18. 14×10 Grand Hanseatic Staple Market
    # =========================================================================
    buildings.append({
        "id": "c52_grand_hanseatic_staple_market",
        "name": "한자동맹 대집산 시장회관",
        "enName": "Grand Hanseatic Staple Market",
        "description": "입항 선박의 화물을 의무 집하·경매하는 한자동맹 대집산장(Stapelhaus). 좌우 대칭 4칸 계단박공 도르래 하역탑 사이에 청동 종탑 큐폴라를 얹은 6칸 중앙 경매홀이 위엄 있게 자리한다.",
        "cat": "harbour",
        "interior": ["great_hall", "shop", "warehouse"],
        "tags": [
            *COMMON_HANSE_TAGS,
            "집산시장", "대시장", "경매장", "상공회관", "항만시장", "무역장터",
            "staple-market", "stapelhaus", "cloth-hall", "trade-market", "harbour-market",
        ],
        "width": 14,
        "height": 10,
        "stamps": [
            # Recessed Central 6w Bronze-Bell Cupola Staple Hall (`x=4..9, y=0..8`, baseline `y=8` + apron `y=9`)
            _slate_roof_span(4, 2, 6),
            {"part": "c40_cupola_bronze_bell_4x3", "x": 5, "y": 0},
            {"part": "c52_hoist_pulley_sack_1x2", "x": 4, "y": 3},
            _russet_wall_2f(4, 5, 6),
            {"part": "bg_win_arch_lit_2w", "x": 5, "y": 5},
            {"part": "bg_win_arch_lit_2w", "x": 7, "y": 5},
            {"part": "c52_sign_hanse_crest_2x1", "x": 6, "y": 4},
            _slate_plinth_1f(4, 7, 6),
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 6},
            {"part": "bg_win_merchant_1w", "x": 5, "y": 7},
            {"part": "cavity_double_2x2", "x": 6, "y": 7},
            {"part": "bg_win_merchant_1w", "x": 8, "y": 7},
            *[
                {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 9}
                for cx in range(4, 10)
            ],
            {"part": "c02_addon_goods_crates_2x1", "x": 4, "y": 9},

            # Forward Left 4w Crowstep Hoist Tower (`x=0..3, y=0..9`, baseline `y=9`)
            {"part": "c01_chimney_brick_cottage_1x2", "x": 1, "y": 0},
            *_slate_roof_4w(0, 1),
            {"part": "bg_stepped_gable_4w", "x": 0, "y": 1},
            _russet_wall_2f(0, 4, 4),
            {"part": "c52_win_hatch_doors_2w", "x": 1, "y": 4},
            _russet_wall_2f(0, 6, 4),
            {"part": "c25_win_spice_shutter_2w", "x": 1, "y": 6},
            _slate_plinth_1f(0, 8, 4),
            {"part": "c19_sign_scales_law_1x1", "x": 0, "y": 8},
            {"part": "tc_win_shop_awning_2w", "x": 1, "y": 8},
            {"part": "c04_addon_grain_sacks_2x1", "x": 1, "y": 9},

            # Forward Right 4w Crowstep Hoist Tower (`x=10..13, y=0..9`, baseline `y=9`)
            {"part": "c01_chimney_brick_cottage_1x2", "x": 11, "y": 0},
            *_slate_roof_4w(10, 1),
            {"part": "bg_stepped_gable_4w", "x": 10, "y": 1},
            _russet_wall_2f(10, 4, 4),
            {"part": "c52_win_hatch_doors_2w", "x": 11, "y": 4},
            _russet_wall_2f(10, 6, 4),
            {"part": "c25_win_spice_shutter_2w", "x": 11, "y": 6},
            _slate_plinth_1f(10, 8, 4),
            {"part": "tc_win_shop_awning_2w", "x": 11, "y": 8},
            {"part": "c07_sign_guild_crest_1x1", "x": 13, "y": 8},
            {"part": "c06_addon_fish_crates_2x1", "x": 11, "y": 9},
        ],
        "doorEvents": [_double_oak_door(6, 7)],
    })

    # =========================================================================
    # 19. 9×8 Compact Brick Mariner's Pub
    # =========================================================================
    buildings.append({
        "id": "c52_compact_mariners_pub",
        "name": "항구 적벽돌 선원 주점",
        "enName": "Compact Brick Mariner's Pub",
        "description": "북해 뱃사람들이 항해를 마치고 모여드는 아담한 부두 적벽돌 주점(Zeemanskroeg). 5칸 종박공 주점 본채 옆으로 신호 마스트가 선 4칸 럼주 저장 별채가 바짝 붙어 정겨운 항구 분위기를 낸다.",
        "cat": "harbour",
        "interior": ["tavern", "inn"],
        "tags": [
            *COMMON_HANSE_TAGS,
            "선원주점", "항구주점", "선술집", "맥주집", "여관", "타번",
            "mariners-pub", "sailor-tavern", "harbour-pub", "alehouse", "inn",
        ],
        "width": 9,
        "height": 8,
        "stamps": [
            # Recessed Right 4w Signal-Mast Rum Cellar Wing (`x=5..8, y=1..6`, baseline `y=6`)
            *_brick_flat_parapet_deck(5, 1, 4, 2, slate_slabs, west_parapet=False, east_parapet=True),
            {"part": "c18_roof_signal_mast_2x2", "x": 6, "y": 1},
            _oak_bg_band(5, 4, 4, left_cap=False, right_cap=True),
            _slate_plinth_1f(5, 5, 4, left_quoin=False, right_quoin=True),
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 2},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
            {"part": "tc_win_leaded_tavern_2w", "x": 6, "y": 5},
            {"part": "c18_sign_helm_1x1", "x": 8, "y": 5},
            {"part": "c06_addon_anchor_ropes_2x1", "x": 5, "y": 6},
            {"part": "c03_addon_keg_rack_2x1", "x": 7, "y": 6},

            # Forward Left 5w Bell-Slate Mariner's Pub (`x=0..4, y=0..7`, baseline `y=7`)
            {"part": "c52_bell_slate_gable_5x3", "x": 0, "y": 0},
            _russet_wall_2f(0, 3, 5),
            {"part": "c52_win_green_sash_2w", "x": 1, "y": 3},
            {"part": "c06_win_porthole_1w", "x": 3, "y": 3},
            _oak_bg_band(0, 5, 5),
            _slate_plinth_1f(0, 6, 5),
            {"part": "c06_sign_anchor_1x1", "x": 0, "y": 6},
            {"part": "cavity_double_2x2", "x": 1, "y": 6},
            {"part": "c03_sign_mug_1x1", "x": 3, "y": 6},
            {"part": "addon_lantern_lit", "x": 4, "y": 6},
        ],
        "doorEvents": [_double_oak_door(1, 6)],
    })

    # =========================================================================
    # 20. 14×11 Grand Dutch East-Trade Headquarters
    # =========================================================================
    buildings.append({
        "id": "c52_grand_east_trade_hq",
        "name": "네덜란드 동방무역 총본산 회관",
        "enName": "Grand Dutch East-Trade Headquarters",
        "description": "암스테르담 동인도회관(Oost-Indisch Huis)의 웅장한 위용을 재현한 대양 교역 총본산. 천구의와 화물 도르래가 놓인 대리석 코핑 동판 평지붕 양익 앞으로, 큐폴라와 조각 목박공·한자 범선 부조를 갖춘 6칸 중앙 본관이 위풍당당하게 솟아 있다.",
        "cat": "harbour",
        "interior": ["great_hall", "study", "warehouse"],
        "tags": [
            *COMMON_HANSE_TAGS,
            "동방무역회관", "무역총본산", "동인도회관", "상선사령부", "대교역소", "본부",
            "east-trade-hq", "oost-indisch-huis", "trade-headquarters", "admiralty", "flagship",
        ],
        "width": 14,
        "height": 11,
        "stamps": [
            # Recessed 14w Marble-Coping Copper-Deck Trade Wings (`x=0..13, y=2..9`, baseline `y=9`)
            *_brick_flat_parapet_deck(0, 2, 14, 2, copper_slabs, marble_coping=True),
            {"part": "c17_roof_orrery_globe_2x2", "x": 1, "y": 2},
            {"part": "c11_roof_skylight_2x1", "x": 10, "y": 3},
            {"part": "c52_hoist_pulley_sack_1x2", "x": 12, "y": 3},
            _crimson_wall_2f(0, 5, 14),
            {"part": "c25_win_dutch_cross_2w", "x": 1, "y": 5},
            {"part": "c52_win_hatch_doors_2w", "x": 11, "y": 5},
            _stone_band_span(0, 7, 14),
            _crimson_wall_1f(0, 8, 14),
            {"part": "c25_sign_tulip_guild_1x1", "x": 0, "y": 8},
            {"part": "c52_win_green_sash_2w", "x": 1, "y": 8},
            {"part": "c25_win_spice_shutter_2w", "x": 11, "y": 8},
            {"part": "c17_sign_compass_map_1x1", "x": 13, "y": 8},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 7},
            {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 8},

            # Forward Center 6w Neck-Gable & Cupola Flagship Pavilion (`x=4..9, y=0..10`, baseline `y=10`)
            _slate_roof_span(4, 1, 6),
            {"part": "c08_crown_estate_cupola_2x2", "x": 6, "y": 0},
            {"part": "c25_dutch_neck_gable_4x3", "x": 5, "y": 1},
            _crimson_wall_2f(4, 4, 6),
            {"part": "c52_win_green_sash_2w", "x": 5, "y": 4},
            {"part": "c52_win_green_sash_2w", "x": 7, "y": 4},
            _stone_band_span(4, 6, 6),
            {"part": "c52_sign_hanse_crest_2x1", "x": 6, "y": 6},
            _crimson_wall_2f(4, 7, 6),
            {"part": "tc2_banner_guild_1x2", "x": 4, "y": 7},
            {"part": "rm_win_juliette_lit_2w", "x": 5, "y": 7},
            {"part": "rm_win_juliette_lit_2w", "x": 7, "y": 7},
            {"part": "tc2_banner_crest_alt_1x2", "x": 9, "y": 7},
            _crimson_wall_1f(4, 9, 6),
            {"part": "addon_lantern_lit", "x": 4, "y": 9},
            {"part": "bg_win_merchant_1w", "x": 5, "y": 9},
            {"part": "c52_almshouse_arch_cavity_2x2", "x": 6, "y": 9},
            {"part": "bg_win_merchant_1w", "x": 8, "y": 9},
            {"part": "addon_lantern_lit", "x": 9, "y": 9},
        ],
        "doorEvents": [_hofje_arch_door(6, 9)],
    })

    return buildings


def _run_prosecutor_audit(buildings: list[dict[str, Any]], lib: UnifiedPartLibrary) -> None:
    """Strict automated anti-prosecutor check across all 20 buildings before/after compile."""
    expected_dims = [
        (4, 11), (5, 10), (6, 10), (7, 9), (8, 9),
        (8, 10), (9, 9), (9, 10), (10, 9), (10, 9),
        (10, 10), (11, 9), (11, 10), (12, 9), (12, 10),
        (13, 10), (13, 10), (14, 10), (9, 8), (14, 11),
    ]
    assert len(buildings) == 20, f"Expected 20 buildings, got {len(buildings)}"
    seen_ids: set[str] = set()
    for idx, (b, exp_wh) in enumerate(zip(buildings, expected_dims, strict=True), start=1):
        bid = b["id"]
        assert bid.startswith("c52_") and bid not in seen_ids, f"Invalid/duplicate id {bid}"
        seen_ids.add(bid)
        assert (b["width"], b["height"]) == exp_wh, (
            f"#{idx:02d} {bid}: size {(b['width'], b['height'])} != {exp_wh}"
        )
        assert b["cat"] in ("town", "harbour"), f"{bid}: invalid cat {b['cat']}"
        assert b["interior"] and set(b["interior"]).issubset(CANONICAL_INTERIORS), (
            f"{bid}: non-canonical interior {b['interior']}"
        )
        doors = b.get("doorEvents") or []
        if idx in (11, 16):
            assert len(doors) == 2, f"#{idx:02d} {bid}: expected 2 doors, got {len(doors)}"
        elif idx == 15:
            assert len(doors) == 3, f"#{idx:02d} {bid}: expected 3 doors, got {len(doors)}"
        else:
            assert len(doors) >= 1, f"#{idx:02d} {bid}: missing doors"

        # Verify zero vertical seam gaps and zero overhanging roofs on rendered closedImage
        from building_gen.combinator import LayeredTileAtlas
        res = lib.compile_building(b, LayeredTileAtlas(), render_images=True)
        alpha = np.asarray(res["closedImage"])[:, :, 3]
        h_px, w_px = alpha.shape
        for tx in range(b["width"]):
            # Sample interior column pixels `tx*16 + 4 .. tx*16 + 11`
            col_a = (alpha[:, tx * 16 + 4 : tx * 16 + 12] == 255).all(axis=1)
            ys = np.where(col_a)[0]
            assert len(ys) >= 32, f"{bid}: column tx={tx} lacks grounded wall+roof volume"
            # Bottom of solid column must touch a valid grounded wing baseline (within 3 tiles of south edge)
            assert ys.max() >= (b["height"] - 3) * 16 - 1, (
                f"{bid}: overhanging/floating column tx={tx}, max_y={ys.max()}/{h_px-1}"
            )
            # Verify bottom contiguous wall+roof mass has zero horizontal gaps and >= 48px solid height
            bot_y = int(ys[-1])
            top_contiguous = bot_y
            while top_contiguous > 0 and (alpha[top_contiguous - 1, tx * 16 + 4 : tx * 16 + 12] > 0).any():
                top_contiguous -= 1
            solid_span = bot_y - top_contiguous + 1
            assert solid_span >= 48, (
                f"{bid}: horizontal wall/roof gap or thin mass in column tx={tx} (solid_span={solid_span}px)"
            )


def main() -> None:
    saved_parts = author_c52_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_20_dutch_hanseatic_buildings()
    _run_prosecutor_audit(buildings, lib)
    doc = emit_pack_outputs(
        "cat52_dutch_hanseatic_20",
        "Dutch, Flemish & Hanseatic Brick 20",
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=19,
    )
    print(
        f"[cat52_dutch_hanseatic_20] Authored {len(saved_parts)} c52_* parts, "
        f"compiled {doc['typesCount']} buildings -> {doc['unique2LayerTiles']} unique 2-layer tiles "
        f"(pv={doc['pvErrors']}, overlap={doc['overlapErrors']})."
    )


if __name__ == "__main__":
    main()
