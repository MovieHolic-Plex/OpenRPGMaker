#!/usr/bin/env python3
"""Category 38 (`cat38_estates_orchards_farms` — 농원·포도원·과수원·낙농헛간·방앗간 10종) Builder.

Built strictly to the `building-gen-v2` 2-Layer Modular Architecture & 5 Spatial-Depth Laws (`SD1`–`SD5`):
- Part A: Authors 9 brand-new pastoral estate, vineyard, orchard, granary & farmstead 16px-grid parts (`c38_*`)
  locked to the 91-color `beodeul-city.json` palette (`pv=0`, `av=0`, `#000000=0px`):
  1. `c38_addon_vine_pergola_3x1`       — Grapevine trellis pergola awning with burgundy grape clusters
  2. `c38_silo_stone_top_3x3`           — Cylindrical stone grain silo conical roof, finial & hopper hatch
  3. `c38_silo_stone_body_3x5`          — Cylindrical stone grain silo iron-hooped drum, chute & ashlar plinth
  4. `c38_win_hayloft_hoist_2x2`        — Gable hayloft double doors with iron pulley & hoisted golden hay bale
  5. `c38_addon_orchard_stand_2x1`      — Orchard wicker fruit-basket stand (red apples, golden pears, plums)
  6. `c38_addon_cask_barrel_shelter_2x2`— Terracotta-roofed oak wine-barrel aging rack & bottle crate
  7. `c38_roof_oast_kiln_cowl_3x4`      — Hop-drying oast house steep brick kiln roof & white pivoting wind-cowl
  8. `c38_roof_dovecote_dormer_2x2`     — Whitewashed farmhouse dovecote cupola dormer with perched doves
  9. `c38_addon_stone_wellhead_2x2`     — Rustic mossy stone wellhead with shingle roof, windlass & water bucket
- Part B: Assembles 10 distinct rural estate, vineyard, orchard, dairy, sheepfold, watermill, apiary,
  courtyard manor, oast brewery & horse-breeder stable buildings (`cat: "town"`, mix of `small`,
  `medium`, `large`, strict `SD1`–`SD5` offsets, contact AO seams, roof cohesion, `pv=0`, `overlap=0`).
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

OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100/cat38_estates_orchards_farms"
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-Color Beodeul City Palette Tokens (`beodeul-city.json`, zero #000000)
# =============================================================================
# Deep shadows, wrought iron & dressed stone greys
C_DARK_WARM = pal_color("#1e150a")
C_DARK_DEEP = pal_color("#130d06")
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#5a5b62")
I4 = pal_color("#777579")
I5 = pal_color("#797a84")
I6 = pal_color("#929391")
I7 = pal_color("#a8aaa7")
I8 = pal_color("#c4c6c3")

# Warm Limestone / Sunlit Stucco / Dovecote Whitewash ramp
S_EARTH = pal_color("#867972")
S_WARM0 = pal_color("#9a8c81")
S_WARM1 = pal_color("#b1a094")
S_PLAST = pal_color("#c8b5a8")
S_LIME = pal_color("#d9d2be")
S_CREAM = pal_color("#dee0dd")
S_IVORY = pal_color("#ebd5c5")
S_SUN = pal_color("#f4ddcc")
S_WHT = pal_color("#f7fdff")

# Seasoned Oak / Honey Timber / Terracotta Tile ramp
W0 = pal_color("#22150c")
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#653f23")
W5 = pal_color("#744c2a")
W6 = pal_color("#885a26")
W7 = pal_color("#9b5d2b")
W8 = pal_color("#ae6930")
TC_RUST = pal_color("#b85530")
TC_MID = pal_color("#ba7033")
TC_SUN = pal_color("#c97a33")
W_HI = pal_color("#c69250")
HAY_OLIVE = pal_color("#694b05")

# Vineyard Foliage / Orchard Leaf / Pasture Moss ramp
G0 = pal_color("#3f723e")
G1 = pal_color("#618c3b")
G2 = pal_color("#6e9943")
G3 = pal_color("#729c44")
G4 = pal_color("#7aa34b")
G5 = pal_color("#84ab52")
G6 = pal_color("#8bb14e")

# Wine Grapes / Scarlet Apples / Kiln Brick / Golden Harvest & Stream Water
GRAPE_DK = pal_color("#341826")
GRAPE_MD = pal_color("#4d2338")
GRAPE_PLUM = pal_color("#562945")
GRAPE_HI = pal_color("#6b3356")
GRAPE_BLOOM = pal_color("#cbc6e5")

R_WINE = pal_color("#502120")
R_DK = pal_color("#6b2c2b")
R_MD = pal_color("#7f3433")
R_BRICK = pal_color("#8a3837")
R_HI = pal_color("#923b3a")
R_APPLE = pal_color("#a40100")
R_PETAL = pal_color("#e8d2d2")

GOLD_HI = pal_color("#fbc10d")
GOLD_PALE = pal_color("#f0df97")
WT_DEEP = pal_color("#212d42")
WT_SLATE = pal_color("#374243")
WT_TEAL = pal_color("#3fa2ae")

COMMON_ESTATE_FARM_TAGS = [
    "버들항",
    "농장",
    "농원",
    "목장",
    "전원",
    "단차",
    "공간감",
    "beodeul",
    "farm",
    "estate",
    "pastoral",
    "countryside",
    "rural",
]


class GridCanvas:
    """Deterministic 16px-grid RGBA pixel canvas with strict opaque/overlay guards."""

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


# =============================================================================
# PART A — AUTHOR 9 NEW PASTORAL ESTATE, VINEYARD & FARM 16px PARTS (`c38_*`)
# =============================================================================


def _make_addon_vine_pergola_3x1() -> Image.Image:
    """`3x1` (`48x16`) Projecting 3/4 honey-oak grapevine trellis pergola with wine-grape clusters."""
    cv = GridCanvas(3, 1)

    # 1. Rear wall ledger beam (`x=1..46, y=1..2`) + front trellis purlin (`x=2..45, y=6..7`)
    cv.hline(1, 46, 1, W8)
    cv.hline(1, 46, 2, W3)
    cv.hline(2, 45, 6, W_HI)
    cv.hline(2, 45, 7, W4)
    cv.hline(3, 44, 8, W1)  # crisp underside beam shadow

    # 2. Six 3/4 projecting carved oak pergola rafters (`y=1..9`) + cast wall pockets
    rafter_xs = (3, 11, 19, 28, 36, 43)
    for rx in rafter_xs:
        cv.rect(rx, 1, rx + 1, 8, W7)
        cv.vline(rx, 1, 7, GOLD_PALE)
        cv.px(rx, 9, W5)      # notched rafter tail tip
        cv.px(rx + 1, 9, W2)
        cv.vline(rx + 2, 2, 9, C_DARK_WARM)

    # Cross-lath strips across top of pergola (`y=4`)
    cv.hline(2, 45, 4, W6)

    # 3. Lush sunlit Mediterranean grapevine canopy (`y=2..9`)
    canopy_spans = ((4, 15), (17, 31), (33, 43))
    for x0, x1 in canopy_spans:
        for y in range(2, 9):
            for x in range(x0, x1 + 1):
                if (y == 2 or y == 8) and (x + y) % 3 == 0:
                    continue
                leaf = (x * 5 + y * 3) % 7
                if y <= 3:
                    col = G6 if leaf in (0, 2, 4) else G4
                elif y <= 5:
                    col = G5 if leaf == 0 else (G3 if leaf in (1, 3, 5) else G2)
                else:
                    col = G2 if leaf in (0, 2) else (G1 if leaf in (1, 4) else G0)
                cv.px(x, y, col)
        # Trailing vine tendrils at y=9..10
        cv.px(x0 + 2, 9, G2)
        cv.px(x0 + 2, 10, G0)
        cv.px(x1 - 2, 9, G3)

    # 4. Five plump hanging burgundy-purple wine-grape clusters (`y=7..13`)
    grape_xs = (7, 14, 23, 30, 39)
    for gx in grape_xs:
        # Top shoulder of grape bunch (`4px` wide at y=7..9)
        cv.hline(gx, gx + 3, 7, GRAPE_PLUM)
        cv.hline(gx, gx + 3, 8, GRAPE_HI)
        cv.hline(gx, gx + 3, 9, GRAPE_MD)
        # Tapered lower berries (`y=10..12`)
        cv.hline(gx + 1, gx + 2, 10, GRAPE_PLUM)
        cv.hline(gx + 1, gx + 2, 11, GRAPE_MD)
        cv.px(gx + 1, 12, GRAPE_DK)
        # Dusty pale-violet grape bloom highlights on sunlit top-left berries!
        cv.px(gx, 7, GRAPE_BLOOM)
        cv.px(gx + 2, 8, GRAPE_BLOOM)
        cv.px(gx + 1, 10, GRAPE_HI)
        # Soft wall shadow behind grape cluster
        cv.vline(gx + 4, 8, 11, C_DARK_WARM)

    return cv.to_overlay_image()


def _paint_silo_stone_row(cv: GridCanvas, y: int, xl: int, xr: int, *, iron_hoop: bool = False) -> None:
    """Paint one curved 3/4 cylindrical limestone masonry row from `xl` to `xr`."""
    cx = (xl + xr) / 2.0
    half = max(1.0, (xr - xl) / 2.0)
    course = y // 4
    is_mortar = (y % 4 == 0)

    for x in range(xl, xr + 1):
        nx = (x - cx) / half  # -1.0 (west/left) .. +1.0 (east/right)
        if x == xl:
            col = I3 if iron_hoop else S_WARM0
        elif x == xr:
            col = C_DARK_WARM
        elif iron_hoop:
            if nx < -0.55:
                col = I6
            elif nx < -0.15:
                col = I8 if x % 6 == 2 else I5
            elif nx < 0.35:
                col = I3
            elif nx < 0.72:
                col = I2
            else:
                col = I0
        elif is_mortar:
            col = S_WARM1 if nx < -0.1 else (S_EARTH if nx < 0.45 else I2)
        else:
            joint = ((x + (course % 2) * 4) % 8 == 0) and (-0.82 < nx < 0.82)
            if joint:
                col = S_WARM0 if nx < 0.1 else I3
            elif nx < -0.68:
                col = S_IVORY
            elif nx < -0.22:
                col = S_SUN if (x + course) % 5 == 0 else S_IVORY
            elif nx < 0.22:
                col = S_LIME if (x + course) % 2 == 0 else S_PLAST
            elif nx < 0.56:
                col = S_WARM1 if (x + course) % 2 == 0 else S_WARM0
            elif nx < 0.82:
                col = S_EARTH
            else:
                col = I2
        cv.px(x, y, col)


def _make_silo_stone_top_3x3() -> Image.Image:
    """`3x3` (`48x48`) Cylindrical stone grain silo conical terracotta-ribbed roof, finial & hopper hatch."""
    cv = GridCanvas(3, 3)

    # 1. Lower cylindrical dressed-limestone upper drum (`y=24..47`, `x=3..44`)
    for y in range(24, 48):
        _paint_silo_stone_row(cv, y, 3, 44, iron_hoop=(y in (38, 39)))

    # 2. Curved 3/4 conical terracotta-and-oak-ribbed silo roof (`y=5..26`)
    #    Bottom lip curves downward in center (`y=26` at center, `y=23` at edges) for true 3/4 cylinder depth!
    cx = 23.5
    for y in range(5, 25):
        t = (y - 5) / 19.0  # 0.0 apex -> 1.0 eave
        hw = 2.0 + 20.5 * (t ** 0.88)
        xl = max(1, int(round(cx - hw)))
        xr = min(46, int(round(cx + hw)))
        shingle_band = (y % 3 == 0)
        for x in range(xl, xr + 1):
            nx = (x - cx) / max(1.0, hw)
            rib = abs((nx * 4.0) - round(nx * 4.0)) < 0.11 and y > 8
            if x == xl:
                col = W4
            elif x == xr:
                col = C_DARK_WARM
            elif shingle_band:
                col = W6 if nx < 0.0 else (W3 if nx < 0.5 else W1)
            elif rib:
                col = GOLD_PALE if nx < -0.2 else (W5 if nx < 0.4 else W2)
            elif nx < -0.45:
                col = TC_SUN
            elif nx < -0.05:
                col = TC_MID if (x + y) % 2 == 0 else W8
            elif nx < 0.35:
                col = W7 if (x + y) % 2 == 0 else W6
            elif nx < 0.70:
                col = W4
            else:
                col = W2
            cv.px(x, y, col)

    # Curved 3/4 overhanging eave lip (`x=1..46`) + dark curved cast shadow on stone drum (`y=24..28`)
    for x in range(1, 47):
        nx = abs((x - cx) / 22.5)
        ey = int(round(25.5 - 2.2 * (nx * nx)))
        cv.px(x, ey - 1, TC_SUN if x < 22 else (W7 if x < 34 else W3))
        cv.px(x, ey, W2 if x < 34 else W0)
        if 3 <= x <= 44:
            cv.px(x, ey + 1, W0)
            cv.px(x, ey + 2, I2 if x < 26 else I1)

    # 3. Brass weather-finial & lightning spire at cone apex (`x=22..25, y=0..5`)
    cv.vline(23, 0, 4, GOLD_HI)
    cv.vline(24, 1, 4, W7)
    cv.hline(22, 25, 3, GOLD_PALE)
    cv.hline(21, 26, 5, I5)

    # 4. Projecting wooden grain-loading dormer hatch & iron pulley on front-left (`x=16..27, y=13..23`)
    # Mini pitched hood (`y=12..15`)
    cv.hline(18, 25, 12, GOLD_PALE)
    cv.hline(17, 26, 13, TC_SUN)
    cv.hline(16, 27, 14, W6)
    cv.rect(17, 15, 26, 22, W3)
    cv.vline(17, 15, 22, W8)
    cv.vline(26, 15, 22, W1)
    # Recessed dark hopper opening (`x=19..24, y=16..21`) with golden wheat gleam & pulley hook
    cv.rect(19, 16, 24, 21, C_DARK_WARM)
    cv.hline(19, 24, 20, GOLD_HI)
    cv.hline(19, 24, 21, W8)
    cv.hline(17, 26, 22, S_LIME)  # stone/timber sill
    cv.vline(22, 14, 19, GOLD_PALE)  # pulley rope

    # Vertical iron ladder top rungs on left-front (`x=10..13, y=28..47`)
    cv.vline(10, 28, 47, I4)
    cv.vline(13, 28, 47, I2)
    for ry in range(30, 47, 4):
        cv.hline(10, 13, ry, I7)

    return cv.to_image()


def _make_silo_stone_body_3x5() -> Image.Image:
    """`3x5` (`48x80`) Cylindrical stone grain silo drum with iron hoops, ladder, chute & flared plinth."""
    cv = GridCanvas(3, 5)

    # 1. Main cylindrical limestone shaft (`y=0..69`, `x=3..44`) with 3 riveted iron tension hoops
    hoop_rows = {14, 15, 36, 37, 58, 59}
    for y in range(0, 70):
        _paint_silo_stone_row(cv, y, 3, 44, iron_hoop=(y in hoop_rows))

    # 2. Flared dressed-ashlar circular plinth base (`y=70..79`, `x=1..46`)
    cv.hline(2, 45, 70, S_WHT)  # sunlit water-table bevel
    for y in range(71, 79):
        _paint_silo_stone_row(cv, y, 1, 46, iron_hoop=False)
    # Ground contact shadow (`y=79`)
    cv.hline(2, 45, 79, C_DARK_WARM)

    # 3. Continuous iron inspection ladder on left-front (`x=10..13, y=0..68`)
    cv.vline(10, 0, 68, I4)
    cv.vline(13, 0, 68, I2)
    for ry in range(2, 68, 4):
        cv.hline(10, 13, ry, I7)

    # 4. Narrow ventilated grain-drying slit window (`x=22..25, y=19..29`)
    cv.rect(21, 18, 26, 30, S_WARM0)
    cv.hline(21, 26, 18, S_WHT)
    cv.rect(22, 19, 25, 29, C_DARK_WARM)
    for ly in (21, 24, 27):
        cv.hline(22, 25, ly, W6)  # oak louver slats
    cv.hline(21, 26, 30, S_IVORY)

    # 5. Heavy iron-bound grain discharge chute & arched hatch (`x=18..30, y=44..66`)
    # Dressed stone arch surround (`x=18..30, y=44..64`)
    cv.rect(18, 46, 30, 64, S_WARM1)
    cv.hline(19, 29, 44, S_WHT)
    cv.hline(18, 30, 45, S_IVORY)
    cv.vline(18, 46, 64, S_WHT)
    cv.vline(30, 46, 64, I2)
    # Riveted wrought-iron hatch door (`x=20..28, y=47..63`) + slanted wooden sack-filling chute (`y=61..67`)
    cv.rect(20, 47, 28, 62, I2)
    cv.vline(20, 47, 62, I5)
    cv.hline(20, 28, 51, I6)
    cv.hline(20, 28, 57, I6)
    cv.px(26, 54, GOLD_HI)  # brass wheel-latch
    cv.px(27, 54, GOLD_PALE)
    # Projecting oak & iron grain-bagging spout (`x=19..29, y=61..67`)
    cv.rect(19, 61, 29, 65, W6)
    cv.hline(19, 29, 61, GOLD_PALE)
    cv.hline(19, 29, 65, W2)
    cv.hline(20, 28, 66, C_DARK_WARM)

    return cv.to_image()


def _make_win_hayloft_hoist_2x2() -> Image.Image:
    """`2x2` (`32x32`) Barn gable hayloft double-shutter doors with pulley & hoisted golden hay bale."""
    cv = GridCanvas(2, 2)

    # 1. Projecting peaked timber gablet hood & cathead hoist beam (`x=8..23, y=1..7`)
    cv.hline(10, 21, 2, W_HI)
    cv.hline(8, 23, 3, W7)
    cv.hline(6, 25, 4, W5)
    cv.hline(5, 26, 5, W2)
    # Cathead hoist beam jutting south (`x=14..17, y=1..6`) + iron pulley wheel (`y=6..8`)
    cv.rect(14, 1, 17, 5, W8)
    cv.vline(14, 1, 5, GOLD_PALE)
    cv.vline(17, 1, 5, W3)
    cv.rect(15, 6, 16, 8, I6)
    cv.px(15, 6, S_WHT)

    # 2. Sturdy oak hayloft frame (`x=4..27, y=6..28`) + 1px wall drop shadow
    cv.hline(5, 28, 29, C_DARK_WARM)
    cv.vline(28, 7, 29, C_DARK_WARM)
    cv.rect(4, 6, 27, 28, W2)
    cv.hline(4, 27, 6, W8)
    cv.hline(3, 28, 27, W_HI)
    cv.hline(3, 28, 28, W3)

    # 3. Warm dark loft interior (`x=10..21, y=8..26`) with stacked golden hay bales inside
    cv.rect(10, 8, 21, 26, C_DARK_WARM)
    for y in range(20, 27):
        for x in range(10, 22):
            cv.px(x, y, GOLD_HI if (x + y) % 3 == 0 else (W_HI if y > 22 else GOLD_PALE))

    # 4. Wide-open red-ochre & oak Z-braced barn shutters (`x=3..9` and `x=22..28`, `y=7..26`)
    for sx0, sx1 in ((3, 9), (22, 28)):
        cv.rect(sx0, 7, sx1, 26, R_BRICK)
        cv.vline(sx0, 7, 26, TC_SUN if sx0 == 3 else W7)
        cv.vline(sx1, 7, 26, W2)
        # White/oak Z-brace battens & iron strap hinges
        cv.hline(sx0 + 1, sx1 - 1, 10, GOLD_PALE)
        cv.hline(sx0 + 1, sx1 - 1, 23, GOLD_PALE)
        for i in range(11):
            bx = (sx0 + 1 + (i // 2)) if sx0 == 3 else (sx1 - 1 - (i // 2))
            cv.px(bx, 11 + i, W_HI)
        cv.hline(sx0, sx0 + 2, 9, I5)
        cv.hline(sx0, sx0 + 2, 24, I5)

    # 5. Taut hemp rope (`x=15..16, y=8..14`) + mid-air bound golden hay bale (`x=12..19, y=14..20`)!
    cv.vline(15, 8, 14, GOLD_PALE)
    cv.vline(16, 8, 14, W5)
    cv.rect(12, 14, 19, 20, GOLD_HI)
    cv.hline(12, 19, 14, GOLD_PALE)
    cv.hline(12, 19, 20, W6)
    cv.vline(19, 14, 20, W7)
    # Red-twine bindings around the hoisted hay bale
    cv.vline(14, 14, 20, R_MD)
    cv.vline(17, 14, 20, R_MD)

    return cv.to_overlay_image()


def _make_addon_orchard_stand_2x1() -> Image.Image:
    """`2x1` (`32x16`) Slanted pine orchard stand with wicker baskets of red apples, pears & plums."""
    cv = GridCanvas(2, 1)

    # Ground contact shadow (`y=15`, keeping outer `x=0..1, 30..31` transparent)
    cv.hline(2, 29, 15, C_DARK_WARM)

    # 1. Slanted rustic pine display rack (`x=2..24, y=4..14`)
    cv.rect(2, 5, 24, 14, W3)
    cv.hline(2, 24, 4, W_HI)   # top wooden rail
    cv.hline(2, 24, 10, W8)    # front basket lip
    cv.hline(2, 24, 11, W4)
    cv.vline(2, 4, 14, W8)
    cv.vline(13, 5, 14, W5)
    cv.vline(24, 4, 14, W1)

    # 2. Three brimming woven wicker fruit baskets (`x=3..9`, `x=10..16`, `x=17..23`, `y=3..9`)
    baskets = (
        # Left basket: Glossy scarlet orchard apples!
        (3, 9, R_APPLE, R_HI, R_PETAL),
        # Center basket: Sun-ripened golden orchard pears!
        (10, 16, GOLD_HI, W_HI, GOLD_PALE),
        # Right basket: Deep purple damson plums & grapes!
        (17, 23, GRAPE_HI, GRAPE_PLUM, GRAPE_BLOOM),
    )
    for bx0, bx1, c_main, c_shd, c_hi in baskets:
        # Woven wicker basket rim (`y=8..9`)
        for x in range(bx0, bx1 + 1):
            cv.px(x, 8, GOLD_PALE if x % 2 == 0 else W6)
            cv.px(x, 9, W7 if x % 2 == 1 else W4)
        # Mounded orchard fruit (`y=3..7`)
        for y in range(3, 8):
            inset = 1 if y <= 4 else 0
            for x in range(bx0 + inset, bx1 + 1 - inset):
                fruit = (x * 3 + y * 2) % 5
                col = c_hi if fruit == 0 else (c_main if fruit in (1, 2, 3) else c_shd)
                cv.px(x, y, col)
        # Tiny green orchard leaf sprig tucked on top!
        cv.px(bx0 + 2, 3, G5)
        cv.px(bx0 + 3, 2, G3)

    # Bottom shelf (`y=12..14`): Stoneware sweet-cider jugs (`x=5..8` and `x=16..19`)
    for jx in (5, 16):
        cv.rect(jx, 12, jx + 2, 14, S_PLAST)
        cv.px(jx + 1, 11, R_MD)  # red wax cork!
        cv.vline(jx, 12, 14, S_IVORY)

    # 3. Companion brimming apple barrel / chalkboard sign on right (`x=25..29, y=6..14`)
    cv.rect(25, 7, 29, 14, W5)
    cv.vline(25, 7, 14, W8)
    cv.vline(29, 7, 14, W1)
    cv.hline(25, 29, 9, I4)
    cv.hline(25, 29, 13, I3)
    # Red apples heaped at barrel top (`y=5..7`)
    cv.hline(26, 28, 5, R_APPLE)
    cv.hline(25, 29, 6, R_HI)
    cv.px(26, 6, R_PETAL)

    return cv.to_overlay_image()


def _make_addon_cask_barrel_shelter_2x2() -> Image.Image:
    """`2x2` (`32x32`) Terracotta-roofed oak wine-barrel aging rack shelter & vintage bottle crate."""
    cv = GridCanvas(2, 2)

    # Ground shadow (`y=30`)
    cv.hline(2, 29, 30, C_DARK_WARM)

    # 1. Slanted 3/4 Mediterranean terracotta tile rooflet (`x=1..30, y=2..10`)
    for y in range(2, 10):
        xl = 2 if y < 4 else 1
        xr = 29 if y < 4 else 30
        for x in range(xl, xr + 1):
            pan = x % 4
            if y == 2:
                col = TC_SUN if pan != 0 else W6
            elif y == 9:
                col = W2 if pan != 1 else TC_MID
            elif pan == 0:
                col = W4  # recessed tile valley
            elif pan == 1:
                col = GOLD_PALE if y < 5 else TC_SUN
            else:
                col = TC_MID if y < 7 else W7
            cv.px(x, y, col)
    cv.hline(2, 29, 10, C_DARK_WARM)

    # 2. Sturdy corner oak posts & heavy barrel cradle timbers (`y=10..29`)
    for px0 in (2, 27):
        cv.rect(px0, 10, px0 + 1, 29, W6)
        cv.vline(px0, 10, 29, W_HI)
        cv.vline(px0 + 2, 11, 29, W1)
    cv.rect(4, 11, 26, 28, W0)  # deep shaded cellar-rack interior
    cv.hline(3, 27, 21, W7)     # middle oak cradle rail
    cv.hline(3, 27, 28, W6)     # lower oak cradle rail

    # 3. Three plump iron-hooped oak aging wine casks in 3/4 view!
    #    Two bottom casks (`x=5..13, y=21..28` & `x=15..23, y=21..28`) + one top cask (`x=9..18, y=13..20`)
    casks = ((5, 13, 21), (15, 23, 21), (9, 18, 13))
    for cx0, cx1, cy0 in casks:
        # Circular front oak barrel head (`cx0..cx0+5, cy0..cy0+6`) + 3/4 staves (`cx0+5..cx1`)
        cv.rect(cx0 + 4, cy0, cx1, cy0 + 6, W4)
        cv.hline(cx0 + 4, cx1, cy0, W7)
        cv.hline(cx0 + 4, cx1, cy0 + 6, W1)
        # Iron hoops around staves
        cv.vline(cx0 + 6, cy0, cy0 + 6, I5)
        cv.vline(cx1 - 1, cy0, cy0 + 6, I2)
        # Recessed round oak head on left-front (`cx0..cx0+4`)
        cv.rect(cx0 + 1, cy0, cx0 + 4, cy0 + 6, W6)
        cv.vline(cx0, cy0 + 1, cy0 + 5, GOLD_PALE)
        cv.rect(cx0 + 1, cy0 + 1, cx0 + 3, cy0 + 5, W8)
        # Red-wine stained bung & gleaming brass tasting tap!
        cv.px(cx0 + 2, cy0 + 2, R_APPLE)
        cv.px(cx0 + 2, cy0 + 4, GOLD_HI)

    # 4. Small wooden crate with dark-green/burgundy wine bottles on right (`x=23..29, y=23..29`)
    cv.rect(23, 25, 29, 29, W7)
    cv.hline(23, 29, 25, GOLD_PALE)
    cv.hline(23, 29, 29, W2)
    for bx in (24, 26, 28):
        cv.vline(bx, 22, 24, G0)
        cv.px(bx, 21, R_APPLE)  # crimson wax bottle seal!

    return cv.to_overlay_image()


def _make_roof_oast_kiln_cowl_3x4() -> Image.Image:
    """`3x4` (`48x64`) Hop-drying oast house steep brick/terracotta conical kiln roof & white wind-cowl."""
    cv = GridCanvas(3, 4)
    cx = 23.5

    # 1. Steep 3/4 frustum red-brick & terracotta shingle kiln roof (`y=19..58`)
    #    Widens smoothly from neck `x=18..29` (`y=19`) to full `3w` cornice `x=1..46` (`y=57`)
    for y in range(19, 58):
        t = (y - 19) / 38.0
        hw = 5.5 + 17.0 * (t ** 0.92)
        xl = max(1, int(round(cx - hw)))
        xr = min(46, int(round(cx + hw)))
        course_line = (y % 4 == 0)
        for x in range(xl, xr + 1):
            nx = (x - cx) / max(1.0, hw)
            seam = ((x + (y // 4) * 3) % 6 == 0) and (-0.8 < nx < 0.8)
            if x == xl:
                col = W4
            elif x == xr:
                col = C_DARK_WARM
            elif course_line:
                col = W6 if nx < -0.1 else (R_DK if nx < 0.45 else W1)
            elif seam:
                col = R_DK if nx < 0.2 else R_WINE
            elif nx < -0.48:
                col = TC_SUN
            elif nx < -0.08:
                col = TC_RUST if (x + y) % 2 == 0 else TC_MID
            elif nx < 0.32:
                col = R_HI if (x + y) % 2 == 0 else R_BRICK
            elif nx < 0.68:
                col = R_MD
            else:
                col = R_DK if nx < 0.86 else R_WINE
            cv.px(x, y, col)

    # 2. Corbeled dentil brick & limestone collar base (`x=0..47, y=58..63`) seating onto `3w` brick tower
    cv.hline(1, 46, 58, S_WHT)
    cv.hline(0, 47, 59, S_LIME)
    for x in range(0, 48):
        dentil = (x % 3 == 0)
        cv.px(x, 60, I4 if dentil else S_WARM1)
        cv.px(x, 61, R_HI if x < 28 else R_DK)
        cv.px(x, 62, R_BRICK if x < 26 else R_WINE)
        cv.px(x, 63, C_DARK_WARM)

    # 3. Iconic Whitewashed Wooden Pivoting Oast Wind-Cowl & Steering Vane (`y=1..19`)
    # Iron swivel collar ring at neck (`x=17..30, y=18..19`)
    cv.hline(17, 30, 18, I6)
    cv.hline(17, 30, 19, I1)

    # Curved whitewashed cowl hood (`x=15..31, y=2..17`) facing left/south-west with dark vent mouth
    for y in range(2, 18):
        if y <= 5:
            xl, xr = 19 - (y - 2), 27 + (y - 2) // 2
        elif y <= 12:
            xl, xr = 15, 30
        else:
            xl, xr = 17, 30
        for x in range(xl, xr + 1):
            if x == xl:
                col = S_WHT
            elif x == xr:
                col = I4
            elif 6 <= y <= 13 and xl + 1 <= x <= xl + 5:
                # Dark curved steam-exhaust opening of the cowl!
                col = I1 if x == xl + 5 else I0
            elif x < 23:
                col = S_WHT if (x + y) % 4 != 0 else S_CREAM
            elif x < 27:
                col = S_LIME
            else:
                col = S_WARM1
            cv.px(x, y, col)
    # Finial tip on cowl (`x=22..23, y=0..1`)
    cv.px(22, 0, GOLD_HI)
    cv.hline(21, 24, 1, S_WHT)

    # Projecting whitewashed wooden weather-vane tail fin (`x=30..43, y=6..12`)
    cv.hline(30, 42, 9, S_WHT)
    cv.hline(30, 42, 10, S_LIME)
    # Fin paddle (`x=37..43, y=6..12`)
    cv.rect(37, 6, 43, 12, S_CREAM)
    cv.hline(37, 43, 6, S_WHT)
    cv.vline(43, 6, 12, I4)
    cv.hline(37, 43, 12, S_WARM0)

    return cv.to_image()


def _make_roof_dovecote_dormer_2x2() -> Image.Image:
    """`2x2` (`32x32`) Whitewashed farmhouse dovecote cupola dormer with 6 nesting holes & perched doves."""
    cv = GridCanvas(2, 2)

    # Rooftop contact shadow (`x=5..28, y=29`)
    cv.hline(5, 28, 29, C_DARK_WARM)

    # 1. Pitched warm terracotta-and-oak shingle cupola cap (`x=3..28, y=3..12`) + brass weather-finial
    cv.vline(15, 0, 2, GOLD_HI)
    cv.px(16, 1, GOLD_PALE)
    for y in range(3, 13):
        hw = 2 + int((y - 3) * 1.15)
        xl, xr = 15 - hw, 16 + hw
        for x in range(xl, xr + 1):
            if x == xl:
                col = GOLD_PALE if y < 8 else TC_SUN
            elif x == xr:
                col = W1
            elif y == 12:
                col = W2
            elif x < 15:
                col = TC_SUN if (x + y) % 2 == 0 else TC_MID
            elif x < 21:
                col = W7 if (x + y) % 2 == 0 else W6
            else:
                col = W4
            cv.px(x, y, col)

    # 2. Limewashed plaster & oak-framed dovecote box (`x=6..25, y=13..28`)
    cv.rect(6, 13, 25, 28, S_CREAM)
    cv.rect(21, 13, 25, 28, S_WARM1)  # 3/4 shaded eastern side face!
    cv.hline(6, 25, 13, W1)           # eave shadow under cap
    # Oak corner framing posts & base sill
    for px0 in (6, 20, 25):
        cv.vline(px0, 13, 28, W6 if px0 == 6 else (W4 if px0 == 20 else W1))
    cv.hline(5, 26, 27, W7)
    cv.hline(5, 26, 28, W3)

    # 3. Two tiers of 3 arched dark pigeon nesting holes (`x=8..9`, `12..13`, `16..17` at `y=15..18` & `y=21..24`)
    for row_y in (15, 21):
        for hx in (8, 12, 16):
            cv.rect(hx, row_y, hx + 1, row_y + 2, C_DARK_WARM)
        # Continuous sunlit wooden alighting perch ledge beneath each tier (`x=7..19`)
        cv.hline(7, 19, row_y + 3, GOLD_PALE)
        cv.hline(7, 19, row_y + 4, W5)

    # 4. Three cute white farm doves perched on the ledges & roof (`S_WHT` + `I7` wing + `GOLD_HI` beak)!
    # Dove 1 on upper left ledge (`x=8..10, y=17..18`)
    cv.px(9, 16, S_WHT)
    cv.hline(8, 10, 17, S_WHT)
    cv.px(8, 17, I7)
    cv.px(10, 16, GOLD_HI)
    # Dove 2 on lower right ledge (`x=15..17, y=23..24`)
    cv.px(15, 22, S_WHT)
    cv.hline(15, 17, 23, S_WHT)
    cv.px(17, 23, I7)
    # Dove 3 perched on sunlit left roof slope (`x=8..9, y=7..8`)
    cv.px(8, 6, S_WHT)
    cv.hline(8, 9, 7, S_CREAM)

    return cv.to_overlay_image()


def _make_addon_stone_wellhead_2x2() -> Image.Image:
    """`2x2` (`32x32`) Rustic mossy stone farmstead wellhead with shingle roof, windlass & water bucket."""
    cv = GridCanvas(2, 2)

    # Ground flagstone shadow (`x=4..28, y=30`)
    cv.hline(4, 28, 30, C_DARK_WARM)

    # 1. Pitched split-larch shingle mini canopy (`x=3..28, y=2..10`)
    cv.hline(7, 24, 2, GOLD_PALE)
    for y in range(3, 10):
        inset = max(0, 6 - (y - 2) * 2)
        xl, xr = 3 + inset, 28 - inset
        for x in range(xl, xr + 1):
            if y == 9:
                col = W1
            elif x < 15:
                col = W_HI if (x + y) % 3 == 0 else W8
            elif x < 22:
                col = W6 if (x + y) % 2 == 0 else W5
            else:
                col = W3
            cv.px(x, y, col)
    cv.hline(4, 27, 10, W2)

    # 2. Twin oak uprights (`x=6..7` & `x=24..25, y=10..20`) + windlass roller & iron crank (`y=13..15`)
    for ux in (6, 24):
        cv.vline(ux, 10, 20, W8)
        cv.vline(ux + 1, 10, 20, W3)
    cv.hline(8, 23, 13, W7)
    cv.hline(8, 23, 14, W3)
    # Coiled hemp rope (`x=14..17`) + iron S-crank on right (`x=26..28, y=13..17`)
    cv.rect(14, 13, 17, 14, GOLD_PALE)
    cv.hline(26, 27, 13, I6)
    cv.vline(27, 13, 16, I3)
    cv.px(28, 16, W8)

    # 3. Hanging oak bucket brimming with cool blue-teal spring water (`x=13..18, y=15..20`)
    cv.vline(15, 15, 16, GOLD_PALE)
    cv.rect(13, 17, 18, 20, W5)
    cv.hline(14, 17, 17, WT_TEAL)
    cv.px(15, 17, S_WHT)  # sparkling water highlight!
    cv.hline(13, 18, 19, I4)

    # 4. Circular coursed fieldstone well curb (`x=4..27, y=19..29`) with lush pasture moss
    # Dark interior water shaft (`x=8..23, y=19..21`)
    cv.rect(8, 19, 23, 21, WT_DEEP)
    cv.hline(7, 24, 18, I5)  # rear stone rim
    for y in range(20, 30):
        xl = 5 if y in (20, 29) else 4
        xr = 26 if y in (20, 29) else 27
        for x in range(xl, xr + 1):
            if y == 20:
                col = S_WHT if x < 16 else S_LIME  # sunlit stone coping lip!
            elif y == 29:
                col = I1
            elif (y == 24) or ((x + (y // 4) * 3) % 6 == 0):
                col = I2  # stone mortar joints
            elif x < 12:
                col = S_LIME if (x + y) % 2 == 0 else I8
            elif x < 20:
                col = I7 if (x + y) % 2 == 0 else I6
            else:
                col = I4 if x < 24 else I2
            cv.px(x, y, col)

    # Emerald moss tufts creeping over damp well stones
    for mx, my, mc in [
        (6, 21, G4), (7, 21, G5), (6, 22, G2), (7, 23, G0),
        (21, 25, G3), (22, 26, G2), (23, 27, G1), (11, 27, G2), (12, 28, G0),
    ]:
        cv.px(mx, my, mc)

    return cv.to_overlay_image()


def author_c38_parts() -> list[Path]:
    """Author and strictly verify all 9 `c38_*` pastoral estate, vineyard & farm parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    saved = [
        save_verified_part(_make_addon_vine_pergola_3x1(), PARTS_DIR / "c38_addon_vine_pergola_3x1.png"),
        save_verified_part(_make_silo_stone_top_3x3(), PARTS_DIR / "c38_silo_stone_top_3x3.png", check_dark0=True),
        save_verified_part(_make_silo_stone_body_3x5(), PARTS_DIR / "c38_silo_stone_body_3x5.png", check_dark0=True),
        save_verified_part(_make_win_hayloft_hoist_2x2(), PARTS_DIR / "c38_win_hayloft_hoist_2x2.png"),
        save_verified_part(_make_addon_orchard_stand_2x1(), PARTS_DIR / "c38_addon_orchard_stand_2x1.png"),
        save_verified_part(_make_addon_cask_barrel_shelter_2x2(), PARTS_DIR / "c38_addon_cask_barrel_shelter_2x2.png"),
        save_verified_part(_make_roof_oast_kiln_cowl_3x4(), PARTS_DIR / "c38_roof_oast_kiln_cowl_3x4.png", check_dark0=True),
        save_verified_part(_make_roof_dovecote_dormer_2x2(), PARTS_DIR / "c38_roof_dovecote_dormer_2x2.png"),
        save_verified_part(_make_addon_stone_wellhead_2x2(), PARTS_DIR / "c38_addon_stone_wellhead_2x2.png"),
    ]
    return saved


# =============================================================================
# PART B — ASSEMBLE 10 DISTINCT RURAL ESTATES, VINEYARDS, ORCHARDS & FARMS
# =============================================================================


def _flat_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slab_variants: list[str],
    *,
    terracotta_parapet: bool = False,
    west_parapet: bool = True,
    east_parapet: bool = True,
    south_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a clean stone- or terracotta-parapet flat-roof volume (`x0..x0+w-1`, `y_north..y_north+deck_rows`)."""
    assert w >= 3 and deck_rows >= 1
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    n_mid = "c13_parapet_terracotta_n" if terracotta_parapet else "rd_parapet_north_m_1x1"
    s_mid = "c13_parapet_terracotta_s" if terracotta_parapet else "rd_parapet_south_m_1x1"
    n_var = len(slab_variants)

    stamps: list[dict[str, Any]] = [
        {"part": "rd_parapet_north_nw_1x1" if west_parapet else n_mid, "x": x0, "y": y_north},
        *[{"part": n_mid, "x": cx, "y": y_north} for cx in range(x0 + 1, x1)],
        {"part": "rd_parapet_north_ne_1x1" if east_parapet else n_mid, "x": x1, "y": y_north},
        *[
            {"part": slab_variants[(cx * 3 + cy) % n_var], "x": cx, "y": cy}
            for cy in range(y_north + 1, y_south + 1)
            for cx in range(x0, x1 + 1)
        ],
    ]
    side_end = y_south if south_parapet else y_south + 1
    for cy in range(y_north + 1, side_end):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})

    if south_parapet:
        stamps.append({"part": "rd_parapet_south_sw_1x1" if west_parapet else s_mid, "x": x0, "y": y_south})
        for cx in range(x0 + 1, x1):
            stamps.append({"part": s_mid, "x": cx, "y": y_south})
        stamps.append({"part": "rd_parapet_south_se_1x1" if east_parapet else s_mid, "x": x1, "y": y_south})
    return stamps


def _terra_eave_span(x0: int, y: int, w: int, *, right_cap: bool = True) -> list[dict[str, Any]]:
    end_mid = x0 + w - 1 if right_cap else x0 + w
    out = [
        {"part": "rd_skirt_eave_mA" if (cx - x0) % 2 == 0 else "rd_skirt_eave_mB", "x": cx, "y": y}
        for cx in range(x0, end_mid)
    ]
    if right_cap:
        out.append({"part": "rd_skirt_eave_r", "x": x0 + w - 1, "y": y})
    return out


def _alpine_eave_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c31_alpine_eave_beam_m", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _turf_log_eave_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c22_turf_eave_log_m", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _patio_tiles(x0: int, y0: int, w: int, h: int) -> list[dict[str, Any]]:
    return [
        {
            "part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB",
            "x": cx,
            "y": cy,
        }
        for cy in range(y0, y0 + h)
        for cx in range(x0, x0 + w)
    ]


def _farm_tags(*extra: str) -> list[str]:
    return list(dict.fromkeys([*COMMON_ESTATE_FARM_TAGS, *extra]))


def build_10_estates_orchards_farms() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []
    plaster_slabs = ["c13_slab_plaster_a", "c13_slab_plaster_b"]
    whitewash_slabs = ["c18_slab_whitewash_a", "c18_slab_whitewash_b"]
    stone_slabs = ["c11_slab_stone_a", "c11_slab_stone_b"]
    shingle_slabs = ["c31_roof_stone_shingle_a", "c31_roof_stone_shingle_b"]
    timber_slabs = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]
    turf_slabs = ["c22_slab_turf_green_a", "c22_slab_turf_green_b"]

    # =========================================================================
    # 01. `c38_sunlit_vineyard_winery` — 햇살 포도원 와이너리·오크통 저장고
    #     (12x9, 1 door -> area=108 `large`, Featured GIF!)
    #     Forward Left 7w 2F Warm Stucco & Terracotta-Eave Manor (`x=0..6`, baseline `y=8`)
    #     with `c38_addon_vine_pergola_3x1` grapevine pergola + Recessed Right 5w Cool
    #     Stone Barrel Cellar (`x=7..11`, baseline `y=7`, 1 tile north!) fronted by
    #     `c38_addon_wine_barrel_shelter_2x2` & terracotta amphorae!
    # =========================================================================
    b1_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 6},

        # Recessed Right 5w Cool Stone Barrel-Aging Cellar Wing (`x=7..11, y=2..7`, baseline `y=7` — 1 tile north!)
        *_flat_parapet_deck(7, 2, 5, 2, plaster_slabs, terracotta_parapet=True, west_parapet=False),
        {"part": "c11_roof_hatch_1x1", "x": 9, "y": 3},
        {"part": "c20_roof_cypress_urn_1x2", "x": 11, "y": 2},
        *_terra_eave_span(7, 5, 5),
        {
            "macro": "wall_span",
            "x": 7, "y": 6, "w": 5,
            "left": "mc_wall_field1f_mA",
            "mids": ["mc_wall_field1f_mB", "mc_wall_field1f_mA"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
        {"part": "mc_win_cellar_grate_1w", "x": 9, "y": 6},
        {"part": "mc_win_cellar_grate_1w", "x": 10, "y": 6},
        {"part": "mc_addon_ivy_wall_1x2", "x": 11, "y": 6},
        # Sunny paved cellar patio (`x=7..11, y=8`) with roofed wine-barrel rack shelter & amphorae!
        *_patio_tiles(7, 8, 5, 1),
        {"part": "c38_addon_cask_barrel_shelter_2x2", "x": 7, "y": 7},
        {"part": "c26_addon_amphora_citrus_2x1", "x": 10, "y": 8},

        # Forward Left 7w 2-Story Sunlit Stucco & Terracotta Winery Manor (`x=0..6, y=0..8`, baseline `y=8`)
        *_flat_parapet_deck(0, 0, 7, 2, whitewash_slabs, terracotta_parapet=True),
        {"part": "ci_chimney_hearth_2x2", "x": 1, "y": 0},
        {"part": "c20_roof_vine_arbor_3x1", "x": 3, "y": 1},
        *_terra_eave_span(0, 3, 7),
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 7,
            "left": "c26_wall_stucco_l",
            "mids": ["c26_wall_stucco_m"],
            "right": "c26_wall_stucco_r",
        },
        {"part": "ci_win_green_shutter_2w", "x": 1, "y": 4},
        {"part": "c26_sign_olive_wine_1x1", "x": 3, "y": 4},
        {"part": "ci_win_green_shutter_2w", "x": 4, "y": 4},
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 7,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        # Signature purple-grapevine trellis pergola shading the arched winery entrance!
        {"part": "c38_addon_vine_pergola_3x1", "x": 3, "y": 6},
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 7,
            "left": "c26_wall_stucco_l",
            "mids": ["c26_wall_stucco_m"],
            "right": "c26_wall_stucco_r",
        },
        {"part": "c26_loggia_arch_2x2", "x": 1, "y": 7},
        {"part": "addon_lantern_lit", "x": 3, "y": 7},
        {"part": "cavity_arch_2x2", "x": 4, "y": 7},
        {"part": "c03_sign_wine_cask_1x1", "x": 6, "y": 7},
    ]
    buildings.append({
        "id": "c38_sunlit_vineyard_winery",
        "name": "햇살 포도원 와이너리·오크통 저장고",
        "enName": "Sunlit Vineyard Winery & Barrel Cellar",
        "description": "탐스러운 보랏빛 포도송이가 주렁주렁 매달린 참나무 파골라 차양과 테라코타 처마가 어우러진 2층 회벽 와이너리 본관 옆으로, 1칸 북쪽에 서늘한 석조 지하 숙성고와 지붕 달린 오크통 선반이 이어진 포도주 농원.",
        "cat": "town",
        "interior": ["brewery", "warehouse"],
        "tags": _farm_tags(
            "포도원", "와이너리", "양조장", "포도주", "오크통", "저장고", "파골라",
            "vineyard", "winery", "wine-cellar", "pergola", "barrels", "vintage",
        ),
        "width": 12,
        "height": 9,
        "stamps": b1_stamps,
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
    # 02. `c38_stone_granary_silo` — 원통 석조 사일로·곡물 창고
    #     (10x8, 1 door -> area=80 `large`)
    #     Forward Left 3w Towering Cylindrical Stone Grain Silo (`x=0..2, y=0..7`,
    #     baseline `y=7`, +1 tile forward!) + Recessed Right 7w Stepped Flat-Roof
    #     Ashlar Grain Storehouse (`x=2..9`, visible `x=3..9`, baseline `y=6`)!
    # =========================================================================
    b2_stamps: list[dict[str, Any]] = [
        # Recessed Right Ashlar Grain Storehouse (`x=2..9`, tucked 1 tile behind curved silo edge at `x=2` for 0px gap!)
        *_flat_parapet_deck(2, 0, 8, 1, stone_slabs, west_parapet=False, east_parapet=True),
        {"part": "c22_roof_grain_drying_2x1", "x": 4, "y": 1},
        {"part": "c12_roof_cargo_hoist_2x2", "x": 7, "y": 0},
        # 2F Ashlar Loft with Hayloft Pulley Hatch & Ventilation Louvers (`y=2..3`)
        {
            "macro": "wall_span",
            "x": 2, "y": 2, "w": 8,
            "left": "sl_wall_ashlar_mA",
            "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "tw_win_arrow_slit_1w", "x": 4, "y": 2},
        {"part": "c38_win_hayloft_hoist_2x2", "x": 5, "y": 2},
        {"part": "tw_win_arrow_slit_1w", "x": 8, "y": 2},
        {
            "macro": "band_span",
            "x": 2, "y": 4, "w": 8,
            "left": "ge_band_stone_m",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        # 1F Heavy Dressed Plinth Wall (`y=5..6`)
        {
            "macro": "wall_span",
            "x": 2, "y": 5, "w": 8,
            "left": "ge_wall_plinth_m",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        # Contact AO shadow cast by the +1 forward cylindrical silo onto the storehouse!
        {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 2},
        {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 5},
        {"part": "addon_lantern_lit", "x": 4, "y": 5},
        {"part": "cavity_double_2x2", "x": 5, "y": 5},
        {"part": "tw_win_arrow_slit_1w", "x": 8, "y": 5},

        # Paved grain-loading apron (`x=3..9, y=7`, keeping `x=5..6` clear for door approach)
        *_patio_tiles(3, 7, 7, 1),
        {"part": "c04_addon_grain_sacks_2x1", "x": 7, "y": 7},

        # Forward Left 3w Cylindrical Stone Grain Silo (`x=0..2, y=0..7`, baseline `y=7` — +1 tile SOUTH!)
        {"part": "c38_silo_stone_top_3x3", "x": 0, "y": 0},
        {"part": "c38_silo_stone_body_3x5", "x": 0, "y": 3},
    ]
    buildings.append({
        "id": "c38_stone_granary_silo",
        "name": "원통 석조 사일로·곡물 창고",
        "enName": "Tall Stone Granary & Cylindrical Grain Silo",
        "description": "철제 테와 곡물 배출 슈트·원추형 테라코타 고깔지붕을 갖춘 전방 돌출 원통형 석조 사일로와, 옥상 곡물 건조 멍석·건초 도르래 문을 지닌 2층 다듬돌 곡물 창고가 맞물린 대농장 저장고.",
        "cat": "town",
        "interior": ["storeroom", "warehouse"],
        "tags": _farm_tags(
            "곡물창고", "사일로", "곡창", "밀창고", "식량창고", "타작마당",
            "granary", "grain-silo", "silo", "storehouse", "wheat-storage", "warehouse",
        ),
        "width": 10,
        "height": 8,
        "stamps": b2_stamps,
        "doorEvents": [
            {
                "x": 5, "y": 5, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 03. `c38_orchard_cider_house` — 사과 과수원 사이더 양조·과일 가판 오두막
    #     (9x7, 1 door -> area=63 `medium`)
    #     Forward Left 5w Cozy Shingle-Roof Cider Cottage (`x=0..4`, baseline `y=6`)
    #     with striped awning & `c38_addon_orchard_stand_2x1` fruit baskets + Recessed
    #     Right 4w Timber Pressing Barn (`x=5..8`, baseline `y=5`) with oak cider press!
    # =========================================================================
    b3_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 4},

        # Recessed Right 4w Timber Cider-Pressing Barn (`x=5..8, y=1..5`, baseline `y=5` — 1 tile north!)
        *_flat_parapet_deck(5, 1, 4, 1, timber_slabs, west_parapet=False, east_parapet=True, south_parapet=False),
        *_alpine_eave_span(5, 3, 4),
        {
            "macro": "wall_span",
            "x": 5, "y": 4, "w": 4,
            "left": "wt_wall_cobble1f_mA",
            "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 2},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
        {"part": "wt_win_net_shutter_2w", "x": 6, "y": 4},
        # Sunny cider-pressing yard (`x=5..8, y=6`) with oak screw cider press & keg rack!
        *_patio_tiles(5, 6, 4, 1),
        {"part": "c29_addon_cider_press_2x1", "x": 5, "y": 6},
        {"part": "c03_addon_keg_rack_2x1", "x": 7, "y": 6},

        # Forward Left 5w Cozy Wood-Shingle Cider Cottage & Fruit Stand (`x=0..4, y=0..6`, baseline `y=6`)
        {
            "macro": "ridge_span",
            "x": 0, "y": 1, "w": 5,
            "left": "lf_roof_shingle_l",
            "mids": ["lf_roof_shingle_mA"],
            "right": "lf_roof_shingle_r",
        },
        {"part": "c01_chimney_brick_cottage_1x2", "x": 1, "y": 0},
        {"part": "lf_dormer_pointed_2w", "x": 2, "y": 1},
        {
            "macro": "band_span",
            "x": 0, "y": 4, "w": 5,
            "left": "nr_band_oak_l",
            "mids": ["nr_band_oak_m"],
            "right": "nr_band_oak_r",
        },
        {"part": "c14_addon_striped_awning_3x1", "x": 0, "y": 4},
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 5,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "c02_sign_grocer_1x1", "x": 0, "y": 5},
        {"part": "ci_win_green_1w", "x": 2, "y": 5},
        {"part": "cavity_single_1x2", "x": 3, "y": 5},
        {"part": "addon_lantern_lit", "x": 4, "y": 5},
        # Brimming apple, golden-pear & plum wicker baskets right beneath the shop awning (`x=0..1, y=6`)!
        {"part": "c38_addon_orchard_stand_2x1", "x": 0, "y": 6},
    ]
    buildings.append({
        "id": "c38_orchard_cider_house",
        "name": "사과 과수원 사이더 양조·과일 가판 오두막",
        "enName": "Orchard Cider-House & Fruit Basket Stand",
        "description": "빨간 사과·황금 배·자두 바구니 가판대와 줄무늬 차양이 반기는 너와지붕 과수원 오두막 옆으로, 1칸 뒤로 물러선 착즙 헛간 앞마당에 참나무 사과 압착기와 숙성 오크통이 놓인 사이더 농가.",
        "cat": "town",
        "interior": ["brewery", "shop"],
        "tags": _farm_tags(
            "과수원", "사과농장", "사이더", "사과주", "과일가게", "청과상", "착즙소",
            "orchard", "cider-house", "cider-mill", "fruit-stand", "apple-farm", "cidery",
        ),
        "width": 9,
        "height": 7,
        "stamps": b3_stamps,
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
    # 04. `c38_dairy_hayloft_farmstead` — 낙농 목장 건초다락 큰 헛간
    #     (12x9, 1 door -> area=108 `large`)
    #     Forward Left 8w Broad Timber Dairy & Hayloft Barn (`x=0..7`, baseline `y=8`)
    #     with `c38_win_hayloft_hoist_2x2` & open cow stall + Recessed Right 4w Warm
    #     Plaster Farmhouse Wing (`x=8..11`, baseline `y=7`) with milk churn & cheeses!
    # =========================================================================
    b4_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 6},

        # Recessed Right 4w Stepped Plaster Dairy Farmhouse Wing (`x=8..11, y=2..7`, baseline `y=7` — 1 tile north!)
        *_flat_parapet_deck(8, 2, 4, 2, shingle_slabs, west_parapet=False, east_parapet=True, south_parapet=False),
        {"part": "c01_chimney_brick_cottage_1x2", "x": 10, "y": 1},
        *_alpine_eave_span(8, 5, 4),
        {
            "macro": "wall_span",
            "x": 8, "y": 6, "w": 4,
            "left": "ci_wall_plaster1f_mA",
            "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
        {"part": "ci_win_green_flowerbox_2w", "x": 9, "y": 6},
        # Sunny dairy forecourt (`x=8..11, y=8`) with milk churn / cheese wheels & drinking trough!
        *_patio_tiles(8, 8, 4, 1),
        {"part": "c29_addon_cheese_rack_2x1", "x": 8, "y": 8},
        {"part": "c10_addon_water_trough_2x1", "x": 10, "y": 8},

        # Forward Left 8w Broad Seasoned-Timber Dairy & Hayloft Barn (`x=0..7, y=0..8`, baseline `y=8`)
        {
            "macro": "ridge_span",
            "x": 0, "y": 1, "w": 8,
            "left": "wt_roof_l",
            "mids": ["wt_roof_mA", "wt_roof_mB", "wt_roof_mA", "wt_roof_mB"],
            "right": "wt_roof_r",
        },
        {"part": "ci_crown_weathervane_2x2", "x": 3, "y": 0},
        # 2F Hayloft Plank Wall (`x=0..7, y=4..5`) with central pulley hayloft door!
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 8,
            "left": "nr_wall_plank2f_l",
            "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
            "right": "nr_wall_plank2f_r",
        },
        {"part": "wt_win_porthole_1w", "x": 1, "y": 4},
        {"part": "c38_win_hayloft_hoist_2x2", "x": 3, "y": 4},
        {"part": "wt_win_porthole_1w", "x": 6, "y": 4},
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 8,
            "left": "wt_band_l",
            "mids": ["wt_band_m"],
            "right": "wt_band_r",
        },
        # 1F Timber & Stone Dairy Barn Wall (`x=0..7, y=7..8`)
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 8,
            "left": "tg_wall_farm1f_l",
            "mids": ["tg_wall_farm1f_mA", "tg_wall_farm1f_mB"],
            "right": "tg_wall_farm1f_r",
        },
        {"part": "c10_addon_open_stall_bay_3x2", "x": 0, "y": 7},
        {"part": "addon_lantern_lit", "x": 3, "y": 7},
        {"part": "cavity_double_2x2", "x": 4, "y": 7},
        {"part": "c10_addon_hay_bales_2x1", "x": 6, "y": 8},
    ]
    buildings.append({
        "id": "c38_dairy_hayloft_farmstead",
        "name": "낙농 목장 건초다락 큰 헛간",
        "enName": "Dairy Farmstead & Hayloft Hoist Barn",
        "description": "풍향계 지붕 아래 황금 건초 더미를 도르래로 끌어올리는 다락문과 개방형 외양간을 갖춘 넓은 목조 헛간 본채 옆에, 우유통·치즈 선반이 놓인 크림 회벽 살림채가 단차로 이어진 낙농 목장.",
        "cat": "town",
        "interior": ["stable", "house"],
        "tags": _farm_tags(
            "낙농목장", "외양간", "헛간", "건초다락", "우유목장", "소목장", "농가",
            "dairy-farm", "dairy-barn", "hayloft", "cow-barn", "farmstead", "milk-farm",
        ),
        "width": 12,
        "height": 9,
        "stamps": b4_stamps,
        "doorEvents": [
            {
                "x": 4, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 05. `c38_sheepfold_shearing_shed` — 초원 뗏장지붕 양떼 우리·양털 깎기 막사
    #     (7x5, 1 door -> area=35 `small`!)
    #     Compact pastoral gem: Forward Left 4w Low Fieldstone & Wildflower-Turf Roof
    #     Shearing Shed (`x=0..3`, baseline `y=4`) + Recessed Right 3w Open Timber
    #     Sheepfold Paddock Pen (`x=4..6`, baseline `y=3`, 1 tile north!)!
    # =========================================================================
    b5_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 2},

        # Recessed Right 3w Open Timber Sheepfold Paddock Pen (`x=4..6, y=0..3`, baseline `y=3` — 1 tile north!)
        *_flat_parapet_deck(4, 0, 3, 1, turf_slabs, west_parapet=False, east_parapet=True),
        {
            "macro": "wall_span",
            "x": 4, "y": 2, "w": 3,
            "left": "tg_wall_farm1f_mA",
            "mids": ["tg_wall_farm1f_mB"],
            "right": "tg_wall_farm1f_r",
        },
        {"part": "c10_addon_open_stall_bay_3x2", "x": 4, "y": 2},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 2},
        # Sunny sheep paddock yard (`x=4..6, y=4`) with drinking trough!
        {"part": "tc2_courtyard_floor_mA", "x": 4, "y": 4},
        {"part": "c10_addon_water_trough_2x1", "x": 5, "y": 4},

        # Forward Left 4w Low Fieldstone & Turf-Roof Shearing Shed (`x=0..3, y=0..4`, baseline `y=4`)
        *_flat_parapet_deck(0, 0, 4, 1, turf_slabs, south_parapet=False),
        *_turf_log_eave_span(0, 2, 4),
        {
            "macro": "wall_span",
            "x": 0, "y": 3, "w": 4,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 3},
        {"part": "ci_win_green_1w", "x": 1, "y": 3},
        {"part": "cavity_single_1x2", "x": 2, "y": 3},
        {"part": "addon_lantern_lit", "x": 3, "y": 3},
    ]
    buildings.append({
        "id": "c38_sheepfold_shearing_shed",
        "name": "초원 뗏장지붕 양떼 우리·양털 깎기 막사",
        "enName": "Turf-Roof Sheepfold & Wool-Shearing Shed",
        "description": "들꽃 뗏장을 얹은 낮은 이끼 자연석 양털 깎기 막사와 1칸 북쪽으로 물러선 개방형 참나무 양떼 우리·여물 물통이 아담하게 맞물린 초원 목동 축사.",
        "cat": "town",
        "interior": ["stable", "storeroom"],
        "tags": _farm_tags(
            "양우리", "양떼목장", "양털깎기", "목동막사", "축사", "초원지붕", "소형헛간",
            "sheepfold", "shearing-shed", "wool-barn", "shepherd-hut", "paddock", "turf-roof",
        ),
        "width": 7,
        "height": 5,
        "stamps": b5_stamps,
        "doorEvents": [
            {
                "x": 2, "y": 3, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 06. `c38_streamside_flour_watermill` — 시냇가 수차 제분소·방앗간
    #     (12x9, 2 doors -> area=54 `medium`!)
    #     Recessed Left 4w Cozy Stepped Miller's Cottage (`x=0..3`, baseline `y=7`,
    #     own cottage door!) + Forward Center 7w Stone & Clapboard Flour Millhouse
    #     (`x=4..10`, baseline `y=8`) + Side Wooden Paddle Waterwheel (`x=10..11, y=6..8`)!
    # =========================================================================
    b6_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 6},

        # Recessed Left 4w Stepped Miller's Plaster Cottage (`x=0..3, y=2..7`, baseline `y=7` — 1 tile north!)
        *_flat_parapet_deck(0, 2, 4, 2, shingle_slabs, west_parapet=True, east_parapet=False, south_parapet=False),
        {"part": "c01_chimney_brick_cottage_1x2", "x": 1, "y": 1},
        *_alpine_eave_span(0, 5, 4),
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 4,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_mA",
        },
        {"part": "ci_win_green_1w", "x": 1, "y": 6},
        {"part": "cavity_single_1x2", "x": 2, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
        # Sunny miller's forecourt (`x=0..1, y=8` flour sacks, keeping `x=2, y=8` clear for cottage door!)
        *_patio_tiles(0, 8, 4, 1),
        {"part": "c04_addon_grain_sacks_2x1", "x": 0, "y": 8},

        # Forward Center 7w 2-Story Stone & Clapboard Flour Millhouse (`x=4..10, y=0..8`, baseline `y=8`)
        *_flat_parapet_deck(4, 1, 7, 2, shingle_slabs),
        {"part": "c12_roof_cargo_hoist_2x2", "x": 5, "y": 1},
        {"part": "ci_crown_weathervane_2x2", "x": 8, "y": 0},
        # 2F Clapboard Grain-Hopper Loft (`x=4..10, y=4..5`)
        {
            "macro": "wall_span",
            "x": 4, "y": 4, "w": 7,
            "left": "wt_wall_clap2f_l",
            "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
            "right": "wt_wall_clap2f_r",
        },
        {"part": "c38_win_hayloft_hoist_2x2", "x": 5, "y": 4},
        {"part": "wt_win_timber_lit_2w", "x": 8, "y": 4},
        {
            "macro": "band_span",
            "x": 4, "y": 6, "w": 7,
            "left": "wt_band_l",
            "mids": ["wt_band_m"],
            "right": "wt_band_r",
        },
        # 1F Heavy River-Cobble Millhouse Plinth (`x=4..10, y=7..8`)
        {
            "macro": "wall_span",
            "x": 4, "y": 7, "w": 7,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "tc_win_casement_lit_1w", "x": 5, "y": 7},
        {"part": "cavity_double_2x2", "x": 6, "y": 7},
        {"part": "addon_lantern_lit", "x": 8, "y": 7},
        {"part": "c04_addon_grain_sacks_2x1", "x": 8, "y": 8},
        # Side-mounted 3/4 wooden paddle waterwheel & splashing millrace (`x=10..11, y=6..8`)!
        {"part": "c04_waterwheel_side_2x3", "x": 10, "y": 6},
    ]
    buildings.append({
        "id": "c38_streamside_flour_watermill",
        "name": "시냇가 수차 제분소·방앗간",
        "enName": "Stream-Side Flour Watermill & Miller's Cottage",
        "description": "물보라를 일으키며 도는 측면 목제 수차와 다락 곡물 인양문·밀가루 포대가 놓인 2층 석조 방앗간 본채 왼편으로, 1칸 뒤로 물러선 방앗간 주인 살림 오두막이 나란히 붙은 시냇가 제분소.",
        "cat": "town",
        "interior": ["mill", "workshop"],
        "tags": _farm_tags(
            "물레방아", "방앗간", "제분소", "수차", "밀가루", "시냇가", "곡물제분",
            "watermill", "flour-mill", "gristmill", "waterwheel", "millhouse", "miller-cottage",
        ),
        "width": 12,
        "height": 9,
        "stamps": b6_stamps,
        "doorEvents": [
            {
                "x": 6, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
            {
                "x": 2, "y": 6, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 07. `c38_beekeeper_orchard_cottage` — 과수원 양봉가의 꽃지붕 오두막
    #     (7x7, 1 door -> area=49 `medium`)
    #     Compact 7x7 sunny cottage: Recessed Left 2w Apiary Shed (`x=0..1`, baseline
    #     `y=5`) fronted by golden woven skep beehives + Forward Right 5w Wildflower
    #     Turf-Roof Cottage (`x=2..6`, baseline `y=6`) with roof planter & jam crates!
    # =========================================================================
    b7_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 2, "y": 4},

        # Recessed Left Apiary Extraction Shed (`x=0..2`, visible `x=0..1`, baseline `y=5` — 1 tile north!)
        *_flat_parapet_deck(0, 1, 3, 1, turf_slabs, west_parapet=True, east_parapet=False, south_parapet=False),
        *_turf_log_eave_span(0, 3, 3),
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 3,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA"],
            "right": "ci_wall_plaster1f_mB",
        },
        {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 3},
        # Sunny south bee-garden (`x=0..1, y=6`) with golden straw skep beehives!
        {"part": "c29_addon_beehives_2x1", "x": 0, "y": 6},

        # Forward Right 5w Sunny Wildflower-Roof Beekeeper Cottage (`x=2..6, y=0..6`, baseline `y=6`)
        *_flat_parapet_deck(2, 1, 5, 2, turf_slabs, south_parapet=False),
        {"part": "c01_chimney_brick_cottage_1x2", "x": 3, "y": 0},
        {"part": "c13_roof_potted_herbs_2x1", "x": 4, "y": 2},
        *_turf_log_eave_span(2, 4, 5),
        {
            "macro": "wall_span",
            "x": 2, "y": 5, "w": 5,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "addon_lantern_lit", "x": 2, "y": 5},
        {"part": "cavity_single_1x2", "x": 3, "y": 5},
        {"part": "ci_win_green_1w", "x": 4, "y": 5},
        {"part": "c29_sign_honey_bee_1x1", "x": 5, "y": 5},
        # Honey & orchard-jam wooden crates stacked neatly below the bee sign (`x=5..6, y=6`)!
        {"part": "c02_addon_goods_crates_2x1", "x": 5, "y": 6},
    ]
    buildings.append({
        "id": "c38_beekeeper_orchard_cottage",
        "name": "과수원 양봉가의 꽃지붕 오두막",
        "enName": "Beekeeper's Sunny Orchard & Beehive Cottage",
        "description": "야생화 화분과 클로버 뗏장이 피어난 아담한 7×7 양봉가 오두막으로, 꿀벌 간판과 과일잼 상자가 놓인 따뜻한 회벽 본채 옆 앞마당에 황금빛 짚단 벌통 두 채가 햇살을 받고 있다.",
        "cat": "town",
        "interior": ["house", "shop"],
        "tags": _farm_tags(
            "양봉가", "양봉장", "꿀오두막", "벌통", "과수원집", "잼공방", "꽃지붕",
            "beekeeper", "apiary-cottage", "beehives", "honey-cottage", "jam-shop", "sunny-cottage",
        ),
        "width": 7,
        "height": 7,
        "stamps": b7_stamps,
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
    # 08. `c38_country_squire_manor` — 시골 영주의 비둘기집 중정 농원 저택
    #     (14x10, 1 door -> area=140 `large`)
    #     `050` U-Shaped Courtyard Estate: Central 8w 2F Manor (`x=3..10`, baseline `y=7`)
    #     crowned with `c38_roof_dovecote_dormer_2x2` + Two +2-tile FORWARD wings
    #     (`x=0..3` study wing & `x=10..13` open carriage shed, baseline `y=9`) framing
    #     a sunny cobblestone courtyard with `c38_addon_stone_wellhead_2x2`!
    # =========================================================================
    b8_stamps: list[dict[str, Any]] = [
        # Recessed Central 8w 2-Story Country Squire's Manor (`x=3..10, y=0..7`, baseline `y=7`)
        {
            "macro": "ridge_span",
            "x": 3, "y": 0, "w": 8,
            "left": "ci_roof_hip_l",
            "mids": ["ci_roof_hip_mA", "ci_roof_hip_mB", "ci_roof_hip_mA", "ci_roof_hip_mB"],
            "right": "ci_roof_hip_r",
        },
        {"part": "c08_chimney_noble_pair_2x2", "x": 4, "y": 0},
        # Signature whitewashed farmhouse dovecote cupola with perched farm doves!
        {"part": "c38_roof_dovecote_dormer_2x2", "x": 6, "y": 0},
        # 2F Manor Gallery (`x=3..10, y=3..4`)
        {
            "macro": "wall_span",
            "x": 3, "y": 3, "w": 8,
            "left": "ci_wall_plaster2f_l",
            "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
            "right": "ci_wall_plaster2f_r",
        },
        {"part": "ci_win_green_shutter_2w", "x": 4, "y": 3},
        {"part": "c08_win_french_balcony_2w", "x": 6, "y": 3},
        {"part": "ci_win_green_shutter_2w", "x": 8, "y": 3},
        {
            "macro": "band_span",
            "x": 3, "y": 5, "w": 8,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {"part": "c38_addon_vine_pergola_3x1", "x": 5, "y": 5},
        # 1F Dressed Stone Plinth & Manor Portal (`x=3..10, y=6..7`)
        {
            "macro": "wall_span",
            "x": 3, "y": 6, "w": 8,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "addon_lantern_lit", "x": 5, "y": 6},
        {"part": "cavity_arch_2x2", "x": 6, "y": 6},
        {"part": "addon_lantern_lit", "x": 8, "y": 6},

        # Courtyard contact AO shadows cast by the two +2-tile forward wings (`x=3`, `x=10`)
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 5},

        # Sunny Cobblestone Courtyard (`x=4..9, y=8..9`, keeping `x=6..7` clear walk to manor door!)
        *_patio_tiles(4, 8, 6, 2),
        {"part": "c38_addon_stone_wellhead_2x2", "x": 4, "y": 8},
        {"part": "c01_addon_flowerbed_2x1", "x": 8, "y": 9},

        # Forward Left 4w Squire's Study & Pantry Wing (`x=0..3, y=4..9`, baseline `y=9` — +2 tiles SOUTH!)
        *_flat_parapet_deck(0, 4, 4, 2, plaster_slabs, terracotta_parapet=True),
        *_terra_eave_span(0, 7, 4),
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 4,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "ci_win_green_flowerbox_2w", "x": 1, "y": 8},

        # Forward Right 4w Open Timber Carriage Shed Wing (`x=10..13, y=4..9`, baseline `y=9` — +2 tiles SOUTH!)
        *_flat_parapet_deck(10, 4, 4, 2, plaster_slabs, terracotta_parapet=True),
        *_terra_eave_span(10, 7, 4),
        {
            "macro": "wall_span",
            "x": 10, "y": 8, "w": 4,
            "left": "tg_wall_farm1f_l",
            "mids": ["tg_wall_farm1f_mA", "tg_wall_farm1f_mB"],
            "right": "tg_wall_farm1f_r",
        },
        {"part": "c10_addon_open_stall_bay_3x2", "x": 10, "y": 8},
        {"part": "addon_lantern_lit", "x": 13, "y": 8},
    ]
    buildings.append({
        "id": "c38_country_squire_manor",
        "name": "시골 영주의 비둘기집 중정 농원 저택",
        "enName": "Country Squire's Courtyard Farm Manor",
        "description": "하얀 비둘기집 망루(도브코트)를 얹은 2층 본관 앞으로 서재 익랑과 마차 보관 헛간 익랑이 두 칸 돌출해 U자 포석 중정을 감싸고, 중정 한쪽에 이끼 낀 돌우물이 자리한 시골 영주 농원 저택.",
        "cat": "town",
        "interior": ["house", "storeroom"],
        "tags": _farm_tags(
            "영주저택", "농원저택", "시골장원", "U자중정", "비둘기집", "돌우물", "마차헛간",
            "squire-manor", "country-estate", "courtyard-manor", "dovecote", "wellhead", "carriage-shed",
        ),
        "width": 14,
        "height": 10,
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
    # 09. `c38_hop_oast_brewery` — 홉 건조 오스트하우스·농장 양조장
    #     (11x9, 1 door -> area=99 `large`)
    #     Recessed Left 8w Half-Timber Farmhouse Brewing Wing (`x=0..7`, baseline `y=7`)
    #     + Forward Right 3w Brick Hop-Drying Oast Kiln Tower (`x=8..10`, baseline `y=8`,
    #     +1 tile SOUTH!) crowned with `c38_roof_oast_kiln_cowl_3x4` white wind-cowl!
    # =========================================================================
    b9_stamps: list[dict[str, Any]] = [
        {"part": "tc2_wall_brick1f_mA", "x": 8, "y": 4},
        {"part": "tc2_wall_brick1f_mA", "x": 8, "y": 6},

        # Recessed Left 8w Half-Timber Farmhouse Brewing Wing (`x=0..7, y=0..7`, baseline `y=7` — 1 tile north!)
        {
            "macro": "ridge_span",
            "x": 0, "y": 0, "w": 8,
            "left": "ci_roof_hip_l",
            "mids": ["ci_roof_hip_mA", "ci_roof_hip_mB", "ci_roof_hip_mA", "ci_roof_hip_mB"],
            "right": "ci_roof_hip_r",
        },
        {"part": "c04_chimney_smokestack_2x2", "x": 1, "y": 0},
        # 2F Half-Timber Hop-Loft (`x=0..7, y=3..4`)
        {
            "macro": "wall_span",
            "x": 0, "y": 3, "w": 8,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tc_win_leaded_tavern_2w", "x": 1, "y": 3},
        {"part": "c38_win_hayloft_hoist_2x2", "x": 4, "y": 3},
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 8,
            "left": "tc_band_oak_l",
            "mids": ["tc_band_oak_m"],
            "right": "tc_band_oak_r",
        },
        # 1F Stone Farmhouse Brewhouse (`x=0..7, y=6..7`)
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 8,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "c04_sign_brewery_1x1", "x": 1, "y": 6},
        {"part": "tc_win_leaded_tavern_2w", "x": 2, "y": 6},
        {"part": "addon_lantern_lit", "x": 4, "y": 6},
        {"part": "cavity_double_2x2", "x": 5, "y": 6},
        # Contact AO shadow cast by the +1 forward Oast Kiln Tower (`x=7`)
        {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 5},
        # Brewery cask yard (`x=0..4, y=8`, keeping `x=5..6, y=8` clear for brewery door!)
        *_patio_tiles(0, 8, 5, 1),
        {"part": "c38_addon_cask_barrel_shelter_2x2", "x": 0, "y": 7},
        {"part": "c03_addon_keg_rack_2x1", "x": 2, "y": 8},

        # Forward Right 3w Red-Brick Hop-Drying Oast Kiln Tower (`x=8..10, y=0..8`, baseline `y=8` — +1 tile SOUTH!)
        {"part": "c38_roof_oast_kiln_cowl_3x4", "x": 8, "y": 0},
        {
            "macro": "wall_span",
            "x": 8, "y": 4, "w": 3,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "tw_win_arrow_slit_1w", "x": 9, "y": 4},
        {
            "macro": "band_span",
            "x": 8, "y": 6, "w": 3,
            "left": "bg_band_l",
            "mids": ["bg_band_m"],
            "right": "bg_band_r",
        },
        {
            "macro": "wall_span",
            "x": 8, "y": 7, "w": 3,
            "left": "tc2_wall_brick1f_l",
            "mids": ["tc2_wall_brick1f_mA"],
            "right": "tc2_wall_brick1f_r",
        },
        {"part": "tc_win_amber_lit", "x": 9, "y": 7},
    ]
    buildings.append({
        "id": "c38_hop_oast_brewery",
        "name": "홉 건조 오스트하우스·농장 양조장",
        "enName": "Hop-Drying Oast House & Farm Brewery",
        "description": "바람 방향을 따라 도는 하얀 목제 환기 고깔(윈드카울)을 얹은 가파른 적벽돌 홉 건조 가마탑과, 홉 포대 인양문·맥주통 차양이 갖춰진 반목조 농장 양조동이 맞물린 에일 양조 농원.",
        "cat": "town",
        "interior": ["brewery", "workshop"],
        "tags": _farm_tags(
            "오스트하우스", "홉건조장", "농장양조장", "맥주양조장", "에일공방", "가마탑",
            "oast-house", "hop-kiln", "farm-brewery", "alehouse", "brewhouse", "hop-farm",
        ),
        "width": 11,
        "height": 9,
        "stamps": b9_stamps,
        "doorEvents": [
            {
                "x": 5, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 10. `c38_horse_breeder_long_stable` — 종마 목장 장방형 마구간·마방
    #     (12x8, 1 door -> area=96 `large`)
    #     Exact 12x8 long stable block: Forward Left 3w 2F Groom's Loft & Tack Room
    #     (`x=0..2`, baseline `y=7`) + Recessed Right 9w Stone-Plinth Stable Block
    #     (`x=3..11`, baseline `y=6`, 1 tile north!) with 3 contiguous open stall bays!
    # =========================================================================
    b10_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 2, "y": 3},
        {"part": "bg_wall_slate1f_mA", "x": 2, "y": 5},

        # Recessed Right 9w Stone-Plinth 3-Bay Horse Stable Block (`x=3..11, y=0..6`, baseline `y=6` — 1 tile north!)
        *_flat_parapet_deck(3, 1, 9, 2, shingle_slabs, west_parapet=False, east_parapet=True, south_parapet=False),
        {"part": "ci_crown_weathervane_2x2", "x": 5, "y": 0},
        {"part": "c38_roof_dovecote_dormer_2x2", "x": 8, "y": 1},
        *_alpine_eave_span(3, 4, 9),
        {
            "macro": "wall_span",
            "x": 3, "y": 5, "w": 9,
            "left": "wt_wall_cobble1f_mA",
            "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"],
            "right": "wt_wall_cobble1f_r",
        },
        # Three full 3x2 open horse-stall bays (`x=3..5`, `x=6..8`, `x=9..11`)!
        {"part": "c10_addon_open_stall_bay_3x2", "x": 3, "y": 5},
        {"part": "c10_addon_open_stall_bay_3x2", "x": 6, "y": 5},
        {"part": "c10_addon_open_stall_bay_3x2", "x": 9, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 5},
        # Sunny paddock apron (`x=3..11, y=7`) with hay bales, drinking trough & oat sacks!
        *_patio_tiles(3, 7, 9, 1),
        {"part": "c10_addon_hay_bales_2x1", "x": 4, "y": 7},
        {"part": "c10_addon_water_trough_2x1", "x": 7, "y": 7},
        {"part": "c04_addon_grain_sacks_2x1", "x": 10, "y": 7},

        # Forward Left 3w 2-Story Groom's Loft & Tack Entrance (`x=0..2, y=0..7`, baseline `y=7` — +1 tile SOUTH!)
        *_flat_parapet_deck(0, 0, 3, 2, shingle_slabs),
        {
            "macro": "wall_span",
            "x": 0, "y": 3, "w": 3,
            "left": "nr_wall_plank2f_l",
            "mids": ["nr_wall_plank2f_mA"],
            "right": "nr_wall_plank2f_r",
        },
        {"part": "c01_win_round_attic_1w", "x": 1, "y": 3},
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 3,
            "left": "wt_band_l",
            "mids": ["wt_band_m"],
            "right": "wt_band_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 3,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "c31_sign_antler_1x1", "x": 0, "y": 6},
        {"part": "cavity_single_1x2", "x": 1, "y": 6},
        {"part": "addon_lantern_lit", "x": 2, "y": 6},
    ]
    buildings.append({
        "id": "c38_horse_breeder_long_stable",
        "name": "종마 목장 장방형 마구간·마방",
        "enName": "Horse-Breeder's Paddock & 3-Bay Long Stable",
        "description": "편자 장식과 건초 구유가 달린 3연속 개방형 마방 칸막이·자연석 기단 장방형 마구간 동 왼편으로, 2층 마부 다락방과 마구 보관실이 1칸 앞으로 돌출된 12×8 종마 목장.",
        "cat": "town",
        "interior": ["stable", "storeroom"],
        "tags": _farm_tags(
            "종마목장", "마구간", "마방", "말목장", "승마장", "마부다락", "장방형마구간",
            "horse-stable", "stud-farm", "paddock", "long-stable", "equestrian", "groom-loft",
        ),
        "width": 12,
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

    return buildings


def main() -> None:
    new_parts = author_c38_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_estates_orchards_farms()
    pack_doc = emit_pack_outputs(
        "cat38_estates_orchards_farms",
        "농원·포도원·과수원·낙농헛간·방앗간 10종",
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=0,
    )
    tiers = [f"{b['id']}={b['tier']}({b['width']}x{b['height']})" for b in pack_doc["buildings"]]
    print(
        f"[cat38_estates_orchards_farms] OK: new_parts={len(new_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}\n  "
        + "\n  ".join(tiers)
    )


if __name__ == "__main__":
    main()
