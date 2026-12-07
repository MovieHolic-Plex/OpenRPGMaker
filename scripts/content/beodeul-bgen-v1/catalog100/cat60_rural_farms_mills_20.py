#!/usr/bin/env python3
"""Category 60 (`cat60_rural_farms_mills_20` — 시골 농장·헛간·사일로·풍차·물레방아·포도원·과수원 20종) Builder.

Built strictly to the `building-gen-v2` 2-Layer Modular Architecture, 5 Spatial-Depth Laws (`SD1`–`SD5`),
and Anti-Prosecutor Zero-Defect Rules:
- Part A: Authors 6 brand-new crisp 16px-grid signature pastoral & mill parts (`c60_*`) locked to the
  91-color `beodeul-city.json` palette (`pv=0`, `av=0`, `#000000=0px`, `dark0Ratio <= 0.28`):
  1. `c60_addon_chicken_coop_hutch_2x2`    — Raised timber chicken-coop hutch, wire run, ramp & hens
  2. `c60_addon_pumpkin_harvest_stand_2x1` — Autumn pumpkin, golden squash & green cabbage crate stand
  3. `c60_crown_red_barn_cupola_2x2`       — Red-painted barn cupola louver with white trim & rooster vane
  4. `c60_addon_hay_cart_shelter_3x2`      — Wooden shingle shelter with spoked hay-bale farm cart & fork
  5. `c60_addon_cider_press_vat_2x2`       — Stone-curbed cider/grape oak screw-press vat & juice tub bay
  6. `c60_addon_farm_gate_fence_2x1`       — Rustic split-rail X-braced farm paddock gate & milk-can post
- Part B: Assembles EXACTLY 20 genuinely diverse Rural Farmsteads, Barns, Grain Silos, Windmills,
  Watermills, Vineyards & Orchards (`cat: "town"`, canonical `interior` kinds strictly from
  `house`, `stable`, `storeroom`, `mill`, `brewery`, `warehouse`, `shop`, `workshop`, spanning
  `small`, `medium`, `large`, `xlarge`, with `pv=0`, `overlap=0`, `pixelDiff=0`).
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

from building_gen.catalog100_lib import (  # noqa: E402
    BGEN_ROOT,
    UnifiedPartLibrary,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)

PACK_SLUG = "cat60_rural_farms_mills_20"
PACK_TITLE = "시골 농장·헛간·사일로·풍차·물레방아·포도원·과수원 20종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-Color Beodeul City Palette Tokens (`beodeul-city.json`, zero #000000)
# =============================================================================
C_DARK_DEEP = pal_color("#130d06")
C_DARK_WARM = pal_color("#1e150a")
SHD = pal_color("#22150c")

# Wrought Iron & Dressed Stone Greys
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#5a5b62")
I4 = pal_color("#777579")
I5 = pal_color("#797a84")
I6 = pal_color("#929391")
I7 = pal_color("#a8aaa7")
I8 = pal_color("#c4c6c3")

# Limestone / Whitewash / Plaster
S_EARTH = pal_color("#867972")
S_WARM0 = pal_color("#9a8c81")
S_WARM1 = pal_color("#b1a094")
S_PLAST = pal_color("#c8b5a8")
S_LIME = pal_color("#d9d2be")
S_CREAM = pal_color("#dee0dd")
S_IVORY = pal_color("#ebd5c5")
S_SUN = pal_color("#f4ddcc")
S_WHT = pal_color("#f7fdff")

# Seasoned Oak / Honey Timber / Pumpkin & Terracotta Ramp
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
TC_ORG = pal_color("#c87937")
TC_SUN = pal_color("#c97a33")
W_HI = pal_color("#c69250")
HAY_OLIVE = pal_color("#694b05")

# Golden Straw / Brass / Harvest Squash
GOLD_HI = pal_color("#fbc10d")
GOLD_PALE = pal_color("#f0df97")

# Pasture Foliage / Cabbage / Vine Stem Ramp
G0 = pal_color("#3f723e")
G1 = pal_color("#618c3b")
G2 = pal_color("#6e9943")
G3 = pal_color("#729c44")
G4 = pal_color("#7aa34b")
G5 = pal_color("#84ab52")
G6 = pal_color("#8bb14e")

# Barn Red / Apple Cider / Plum Accents
R_WINE = pal_color("#502120")
R_DK = pal_color("#6b2c2b")
R_MD = pal_color("#7f3433")
R_BRICK = pal_color("#8a3837")
R_HI = pal_color("#923b3a")
R_APPLE = pal_color("#a40100")
R_PETAL = pal_color("#e8d2d2")
GRAPE_PLUM = pal_color("#562945")
GRAPE_HI = pal_color("#6b3356")

COMMON_RURAL_TAGS = [
    "버들항",
    "농장",
    "농가",
    "목장",
    "전원",
    "시골",
    "헛간",
    "단차",
    "공간감",
    "beodeul",
    "farm",
    "farmstead",
    "rural",
    "pastoral",
    "countryside",
    "agriculture",
]

ALLOWED_INTERIORS = {
    "house",
    "stable",
    "storeroom",
    "mill",
    "brewery",
    "warehouse",
    "shop",
    "workshop",
}


class GridCanvas:
    """Deterministic 16px-grid RGBA pixel buffer with overlay transparency verification."""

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

    def to_overlay_image(self) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"Overlay sub-cell ({tx},{ty}) is 100% opaque; must preserve transparent border pixels"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 6 NEW PASTORAL FARM & MILL 16px SIGNATURE PARTS (`c60_*`)
# =============================================================================


def make_c60_addon_chicken_coop_hutch_2x2() -> Image.Image:
    """`2x2` (`32x32`): Raised honey-timber chicken-coop hutch with wire run, ramp, eggs & 2 hens."""
    cv = GridCanvas(2, 2)

    # Ground contact shadow (`x=2..29, y=30`, leaving y=31 transparent)
    cv.hline(2, 29, 30, C_DARK_WARM)

    # 1. Left wire-mesh poultry run frame (`x=2..16, y=13..29`)
    cv.hline(2, 16, 13, W8)
    cv.hline(2, 16, 14, W4)
    cv.hline(2, 16, 28, W6)
    cv.hline(2, 16, 29, W2)
    cv.vline(2, 13, 29, W7)
    cv.vline(3, 14, 28, W3)
    cv.vline(10, 14, 28, W5)

    # Fine sunlit poultry wire lattice (`x=4..15, y=15..27`) over dark shaded earth floor (`y=25..27`)
    cv.rect(4, 25, 15, 27, W1)
    for y in range(15, 28):
        for x in range(4, 16):
            if (x + y) % 3 == 0 and x != 10:
                cv.px(x, y, I6 if y < 22 else I4)

    # 2. Raised Wooden Hen-House Hutch on stout oak stilts (`x=15..29, y=3..29`)
    # Slanted 3/4 terracotta-red & cedar shingle coop roof (`x=14..30, y=3..10`)
    for y in range(3, 11):
        xl = 15 if y < 5 else 14
        xr = 29 if y < 5 else 30
        for x in range(xl, xr + 1):
            if y == 3:
                col = GOLD_PALE if x < 24 else TC_SUN
            elif y == 10:
                col = W1
            elif (x + y) % 3 == 0:
                col = R_HI if x < 24 else R_DK
            else:
                col = TC_RUST if x < 23 else R_BRICK
            cv.px(x, y, col)

    # Timber hutch cabin body (`x=16..28, y=11..21`) + protruding nest box (`x=25..29, y=14..20`)
    cv.rect(16, 11, 28, 21, W6)
    cv.rect(24, 11, 28, 21, W4)  # 3/4 shaded right cheek
    cv.hline(16, 28, 11, W1)     # eave shadow
    cv.vline(16, 11, 29, W8)     # front-left stilt leg
    cv.vline(17, 21, 29, W3)
    cv.vline(27, 11, 29, W4)     # rear-right stilt leg
    cv.vline(28, 11, 29, W1)
    cv.hline(16, 28, 20, W_HI)
    cv.hline(16, 28, 21, W2)

    # Arched pop-hole hen doorway (`x=18..21, y=14..19`) + warm straw nest box (`x=23..27, y=15..19`)
    cv.rect(18, 15, 21, 19, C_DARK_WARM)
    cv.hline(19, 20, 14, C_DARK_WARM)
    cv.hline(18, 21, 19, GOLD_HI)  # straw threshold!
    # Nest box lid & 2 gleaming white farm eggs (`S_WHT`) on golden straw (`x=23..27, y=15..18`)
    cv.hline(23, 28, 14, W_HI)
    cv.rect(23, 15, 27, 18, W2)
    cv.hline(23, 27, 18, GOLD_HI)
    cv.px(24, 17, S_WHT)
    cv.px(26, 17, S_WHT)

    # 3. Slanted cleated wooden hen ramp descending left (`x=11..19, y=20..28`)
    for step in range(9):
        rx = 19 - step
        ry = 20 + step
        cv.hline(rx - 1, rx + 1, ry, GOLD_PALE if step % 2 == 0 else W7)
        cv.px(rx + 2, ry, W2)

    # 4. Two lively farm hens!
    # Hen 1: Plump white Leghorn hen inside/front of run (`x=5..9, y=22..26`) with red comb & beak
    cv.px(6, 22, R_APPLE)          # red comb
    cv.px(5, 23, GOLD_HI)          # golden beak
    cv.hline(6, 8, 23, S_WHT)
    cv.hline(6, 9, 24, S_WHT)
    cv.px(9, 23, S_CREAM)          # tail feathers
    cv.hline(7, 8, 25, S_CREAM)
    cv.px(7, 26, GOLD_HI)
    # Scattered golden corn kernels on ground (`x=4..6, y=27`)
    cv.px(4, 27, GOLD_HI)
    cv.px(6, 27, GOLD_PALE)

    # Hen 2: Warm russet-brown Rhode Island hen perched under hutch (`x=20..24, y=25..28`)
    cv.px(23, 24, R_APPLE)
    cv.px(24, 25, GOLD_HI)
    cv.hline(20, 23, 25, TC_SUN)
    cv.hline(20, 23, 26, W7)
    cv.px(20, 24, W8)
    cv.px(21, 27, GOLD_HI)

    return cv.to_overlay_image()


def make_c60_addon_pumpkin_harvest_stand_2x1() -> Image.Image:
    """`2x1` (`32x16`): Autumn pumpkin, golden squash & green cabbage crate market stand."""
    cv = GridCanvas(2, 1)

    # Ground contact shadow (`x=2..29, y=15`)
    cv.hline(2, 29, 15, C_DARK_WARM)

    # 1. Rustic pine harvest display bench & slatted crates (`x=2..22, y=5..14`)
    cv.rect(2, 6, 22, 14, W4)
    cv.hline(2, 22, 5, W_HI)
    cv.hline(2, 22, 10, W8)
    cv.hline(2, 22, 11, W2)
    cv.vline(2, 5, 14, W8)
    cv.vline(12, 6, 14, W6)
    cv.vline(22, 5, 14, W1)

    # 2. Left Crate (`x=3..11, y=3..9`): Two plump ribbed orange harvest pumpkins!
    for px0, py0 in ((3, 4), (8, 5)):
        cv.rect(px0, py0, px0 + 3, py0 + 4, TC_ORG)
        cv.vline(px0, py0 + 1, py0 + 3, GOLD_HI)       # sunlit pumpkin rib
        cv.vline(px0 + 1, py0, py0 + 4, TC_SUN)
        cv.vline(px0 + 2, py0, py0 + 4, TC_RUST)       # shaded rib crease
        cv.vline(px0 + 3, py0 + 1, py0 + 3, W6)
        cv.px(px0 + 1, py0 - 1, G1)                    # curly green pumpkin stem!
        cv.px(px0 + 2, py0 - 1, G4)

    # 3. Right Crate (`x=13..21, y=3..9`): Leafy green cabbages & golden-husk sweet corn!
    # Two crisp green cabbages (`x=13..17, y=4..8`)
    for cx0 in (13, 16):
        cv.rect(cx0, 5, cx0 + 2, 8, G3)
        cv.px(cx0, 5, G6)
        cv.px(cx0 + 1, 6, G5)
        cv.px(cx0 + 2, 8, G0)
    # Golden corn ears / butternut squash (`x=19..21, y=4..8`)
    cv.rect(19, 4, 21, 8, GOLD_HI)
    cv.vline(19, 4, 7, GOLD_PALE)
    cv.vline(21, 5, 8, G2)

    # Lower shelf (`x=4..20, y=12..14`): Purple turnips & straw bedding
    cv.hline(4, 10, 13, GOLD_PALE)
    cv.hline(14, 19, 12, GRAPE_HI)
    cv.hline(14, 19, 13, S_CREAM)

    # 4. Giant prize-winning jumbo pumpkin & bushel basket on ground right (`x=23..29, y=7..14`)!
    cv.rect(23, 9, 29, 14, TC_SUN)
    cv.hline(24, 28, 8, TC_ORG)
    cv.vline(23, 10, 13, GOLD_HI)
    cv.vline(25, 8, 14, TC_RUST)   # deep pumpkin rib groove
    cv.vline(27, 8, 14, TC_MID)
    cv.vline(29, 10, 13, W5)
    cv.hline(24, 28, 14, W3)
    # Thick curly green vine stem on top (`x=25..27, y=6..7`)
    cv.px(26, 6, G4)
    cv.hline(25, 27, 7, G1)

    return cv.to_overlay_image()


def make_c60_crown_red_barn_cupola_2x2() -> Image.Image:
    """`2x2` (`32x32`): Red-painted timber barn ventilation cupola with white trim & rooster weathervane."""
    cv = GridCanvas(2, 2)

    # Rooftop seating shadow (`x=4..28, y=29`)
    cv.hline(4, 28, 29, C_DARK_WARM)

    # 1. Golden Farm Rooster Weathervane & Cardinal Crossbar (`x=12..19, y=0..7`)
    cv.vline(15, 1, 7, I5)
    cv.hline(12, 18, 6, I7)  # N-S-E-W iron crossbar
    # Proud golden rooster silhouette (`x=13..18, y=1..4`) with scarlet comb!
    cv.px(14, 0, R_APPLE)
    cv.hline(14, 17, 1, GOLD_HI)
    cv.hline(13, 18, 2, GOLD_PALE)
    cv.px(18, 1, GOLD_HI)    # arched rooster tail plume
    cv.px(18, 3, W8)
    cv.hline(14, 16, 3, W_HI)

    # 2. Pitched Dark-Slate & Shingle Cupola Pyramid Cap (`x=3..28, y=7..15`)
    for y in range(7, 16):
        hw = 2 + int((y - 7) * 1.25)
        xl = max(3, 15 - hw)
        xr = min(28, 16 + hw)
        for x in range(xl, xr + 1):
            if x == xl:
                col = I8 if y < 12 else I6
            elif x == xr:
                col = I0
            elif y == 15:
                col = I1
            elif x < 15:
                col = I7 if (x + y) % 2 == 0 else I5
            elif x < 21:
                col = I4 if (x + y) % 2 == 0 else I3
            else:
                col = I2
            cv.px(x, y, col)

    # 3. Classic Barn-Red Cupola Housing (`x=6..25, y=16..28`) with crisp whitewashed corner boards!
    cv.rect(6, 16, 20, 27, R_BRICK)   # sunlit south front face
    cv.rect(21, 16, 25, 27, R_DK)     # 3/4 shaded east side face
    cv.hline(6, 25, 16, R_WINE)       # crisp eave shadow under cap
    # Whitewashed corner trim posts (`S_WHT` / `S_CREAM`)
    cv.vline(6, 16, 27, S_WHT)
    cv.vline(7, 17, 26, S_CREAM)
    cv.vline(20, 16, 27, S_CREAM)
    cv.vline(25, 16, 27, S_WARM1)

    # Twin recessed slatted timber louver vents on south face (`x=9..12` & `x=15..18, y=18..25`)
    for vx in (9, 15):
        cv.rect(vx, 18, vx + 3, 25, C_DARK_WARM)
        cv.hline(vx, vx + 3, 18, S_WHT)
        for ly in (20, 22, 24):
            cv.hline(vx, vx + 3, ly, W_HI)
    # Side louver slit on east face (`x=22..23, y=19..24`)
    cv.rect(22, 19, 23, 24, C_DARK_WARM)
    cv.hline(22, 23, 21, W5)
    cv.hline(22, 23, 23, W5)

    # Flared whitewashed & red flashing skirt seating onto barn ridge (`x=4..27, y=27..28`)
    cv.hline(5, 26, 27, S_WHT)
    cv.hline(4, 27, 28, R_MD)

    return cv.to_overlay_image()


def make_c60_addon_hay_cart_shelter_3x2() -> Image.Image:
    """`3x2` (`48x32`): Open-sided split-shingle shelter housing a spoked farm cart piled with golden hay."""
    cv = GridCanvas(3, 2)

    # Ground wheel & post contact shadow (`x=2..45, y=30`)
    cv.hline(2, 45, 30, C_DARK_WARM)

    # 1. Slanted 3/4 Split-Shingle Timber Lean-To Roof (`x=1..46, y=2..10`)
    for y in range(2, 11):
        xl = 2 if y < 4 else 1
        xr = 45 if y < 4 else 46
        for x in range(xl, xr + 1):
            course = (y % 3 == 0)
            seam = ((x + (y // 3) * 3) % 5 == 0)
            if y == 2:
                col = GOLD_PALE if x < 30 else W_HI
            elif y == 10:
                col = W1
            elif course:
                col = W6 if x < 28 else W3
            elif seam:
                col = W4 if x < 30 else W2
            elif x < 18:
                col = W_HI if (x + y) % 2 == 0 else W8
            elif x < 34:
                col = W7 if (x + y) % 2 == 0 else W6
            else:
                col = W4
            cv.px(x, y, col)
    cv.hline(2, 45, 11, C_DARK_WARM)

    # 2. Stout Oak Support Posts (`x=2..3`, `x=23..24` rear, `x=43..44`) + Dark Shaded Bay Interior
    cv.rect(4, 11, 42, 27, W0)
    for px0 in (2, 43):
        cv.vline(px0, 10, 29, W_HI)
        cv.vline(px0 + 1, 10, 29, W4)
        cv.vline(px0 + 2, 11, 29, W1)
    # Knee braces at upper corners
    cv.px(4, 11, W7); cv.px(5, 12, W7)
    cv.px(42, 11, W5); cv.px(41, 12, W5)

    # 3. Heaped Sunlit Golden Hay Mound in Cart (`x=8..33, y=12..21`)!
    for y in range(12, 22):
        inset = max(0, (16 - y) * 2) if y < 16 else 0
        for x in range(8 + inset, 34 - inset):
            straw = (x * 5 + y * 3) % 6
            if y <= 14:
                col = GOLD_PALE if straw in (0, 2, 4) else GOLD_HI
            elif y <= 18:
                col = GOLD_HI if straw in (0, 1, 3) else W_HI
            else:
                col = W_HI if straw % 2 == 0 else W8
            cv.px(x, y, col)

    # 4. Wooden Slat-Sided Farm Wagon Bed (`x=7..35, y=20..25`) + Hitch Shafts (`x=35..42, y=23..25`)
    cv.rect(7, 20, 35, 25, W6)
    cv.hline(7, 35, 20, GOLD_PALE)   # top rail
    cv.hline(7, 35, 25, W2)          # bottom chassis beam
    for rx in range(9, 34, 4):
        cv.vline(rx, 21, 24, W3)     # vertical wagon stake slats
    # Projecting wooden wagon shafts on right (`x=35..42, y=23..25`)
    cv.hline(35, 42, 23, W_HI)
    cv.hline(35, 42, 24, W5)

    # 5. Twin Iron-Rimmed Spoked Wooden Cart Wheels (`cx=14, cy=25` and `cx=29, cy=25`, radius 4.5px)
    for wcx in (14, 29):
        for wy in range(21, 30):
            for wx in range(wcx - 4, wcx + 5):
                d = math.hypot(wx - wcx, wy - 25)
                if 3.4 <= d <= 4.6:
                    cv.px(wx, wy, I6 if wy < 25 else I2)  # iron wheel rim
                elif 2.3 <= d < 3.4:
                    cv.px(wx, wy, W8 if wy < 25 else W5)  # oak felloe
                elif d <= 1.2:
                    cv.px(wx, wy, GOLD_HI)                # brass axle hub
                elif wx == wcx or wy == 25 or abs(wx - wcx) == abs(wy - 25):
                    cv.px(wx, wy, GOLD_PALE)              # wooden spokes!

    # 6. Steel-tined hay pitchfork leaning on left post (`x=5..7, y=15..29`)
    cv.vline(6, 18, 29, W_HI)
    cv.hline(5, 7, 17, I7)
    cv.vline(5, 14, 17, S_WHT)
    cv.vline(7, 14, 17, I7)

    return cv.to_overlay_image()


def make_c60_addon_cider_press_vat_2x2() -> Image.Image:
    """`2x2` (`32x32`): Stone-curbed cider/grape oak screw-press vat bay & iron-hooped juice tub."""
    cv = GridCanvas(2, 2)

    # Ground contact shadow (`x=2..29, y=30`)
    cv.hline(2, 29, 30, C_DARK_WARM)

    # 1. Small Slanted Shingle Hood Protecting Press Beam (`x=2..25, y=2..7`)
    for y in range(2, 8):
        for x in range(3 if y < 4 else 2, (24 if y < 4 else 25) + 1):
            cv.px(x, y, GOLD_PALE if y == 2 else (W8 if (x + y) % 2 == 0 else W6))
    cv.hline(2, 25, 7, W2)

    # 2. Heavy Twin Oak Press Uprights (`x=4..5` & `x=20..21, y=7..26`) + Crossbeam (`y=8..10`)
    for ux in (4, 20):
        cv.vline(ux, 7, 26, W_HI)
        cv.vline(ux + 1, 7, 26, W4)
    cv.rect(3, 8, 22, 10, W7)
    cv.hline(3, 22, 8, GOLD_PALE)

    # 3. Central Wrought-Iron Screw Spindle & Turning Lever Bar (`x=11..18, y=5..16`)
    cv.vline(12, 5, 16, I7)
    cv.vline(13, 5, 16, I3)
    for sy in range(11, 16, 2):
        cv.px(12, sy, S_WHT)  # screw threads!
    cv.hline(8, 18, 12, W8)   # wooden capstan lever bar
    cv.px(18, 12, GOLD_HI)

    # 4. Slotted Oak Stave Press Basket (`x=7..18, y=15..24`) Brimming with Crushed Red Apples!
    cv.hline(8, 17, 15, R_APPLE)
    cv.hline(7, 18, 16, R_HI)
    cv.px(10, 15, R_PETAL)
    cv.px(15, 15, GOLD_HI)
    for y in range(17, 25):
        for x in range(7, 19):
            if y in (18, 23):
                col = I6 if x < 14 else I2  # iron press hoops
            elif x % 2 == 1:
                col = W_HI if x < 13 else W6  # vertical oak slats
            else:
                col = R_MD  # crushed red fruit visible through stave gaps!
            cv.px(x, y, col)

    # 5. Carved Limestone Catch-Bed & Pouring Spout (`x=3..22, y=25..29`)
    cv.rect(3, 25, 22, 29, S_WARM1)
    cv.hline(3, 22, 25, S_WHT)
    cv.hline(3, 22, 29, I2)
    # Ruby juice stream pouring from stone spout (`x=21..24, y=25..27`) into collecting tub (`x=22..29, y=22..29`)!
    cv.hline(21, 24, 25, R_APPLE)
    cv.vline(24, 25, 27, R_APPLE)

    # 6. Iron-Hooped Oak Juice-Collecting Tub on Right (`x=22..29, y=22..29`)
    cv.rect(22, 23, 29, 29, W5)
    cv.hline(23, 28, 22, R_HI)    # ruby-amber fresh cider/must surface!
    cv.px(25, 22, R_PETAL)
    cv.hline(22, 29, 25, I5)
    cv.hline(22, 29, 28, I2)
    cv.vline(22, 23, 29, W8)
    cv.vline(29, 23, 29, W1)

    return cv.to_overlay_image()


def make_c60_addon_farm_gate_fence_2x1() -> Image.Image:
    """`2x1` (`32x16`): Rustic split-rail oak paddock gate with X-brace, stone pier & brass milk can."""
    cv = GridCanvas(2, 1)

    # Ground contact shadow (`x=1..30, y=15`)
    cv.hline(1, 30, 15, C_DARK_WARM)

    # 1. Left Coursed Stone Gate-Post Pier (`x=2..6, y=3..14`) + Right Oak Latch Post (`x=23..25, y=4..14`)
    cv.rect(2, 4, 6, 14, S_WARM1)
    cv.hline(2, 6, 3, S_WHT)    # pyramidal stone cap
    cv.vline(2, 4, 14, S_IVORY)
    cv.vline(6, 4, 14, I2)
    cv.hline(2, 6, 8, I3)       # mortar course
    cv.hline(2, 6, 12, I3)

    cv.vline(23, 4, 14, W_HI)
    cv.vline(24, 4, 14, W5)
    cv.vline(25, 5, 14, W1)
    cv.hline(23, 25, 3, GOLD_PALE)

    # 2. Swinging X-Braced Oak Paddock Gate (`x=7..22, y=5..13`) with wrought-iron strap hinges!
    # Top, middle & bottom horizontal split rails
    for ry in (5, 9, 12):
        cv.hline(7, 22, ry, GOLD_PALE if ry == 5 else W_HI)
        cv.hline(7, 22, ry + 1, W5)
    # Iron strap hinges on left stone pier (`x=6..9, y=6` & `y=12`)
    cv.hline(6, 9, 6, I6)
    cv.hline(6, 9, 12, I5)
    # Crisp diagonal wooden X-brace (`x=8..21, y=6..12`)
    for i in range(7):
        lx = 8 + i * 2
        rx = 21 - i * 2
        yy = 6 + i
        cv.px(lx, yy, GOLD_PALE)
        cv.px(lx + 1, yy, W7)
        cv.px(rx, yy, W_HI)

    # 3. Gleaming Dairy Milk-Churn Can & Pasture Grass Tufts on Right (`x=26..29, y=7..14`)!
    cv.hline(27, 28, 7, GOLD_HI)     # brass lid knob
    cv.hline(26, 29, 8, S_WHT)       # flared milk-can neck
    cv.rect(26, 9, 29, 14, I7)
    cv.vline(26, 9, 14, S_WHT)       # tin/silver gleam
    cv.vline(29, 9, 14, I3)
    cv.hline(26, 29, 11, GOLD_PALE)  # brass shoulder band

    # Emerald grass tufts along stone pier & latch post (`y=13..14`)
    for gx, gc in ((1, G3), (2, G5), (7, G2), (22, G4), (25, G2), (30, G1)):
        cv.px(gx, 14, gc)

    return cv.to_overlay_image()


def author_c60_parts() -> list[Path]:
    """Author and strictly verify all 6 `c60_*` signature pastoral & mill 16px parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, Image.Image]] = [
        ("c60_addon_chicken_coop_hutch_2x2.png", make_c60_addon_chicken_coop_hutch_2x2()),
        ("c60_addon_pumpkin_harvest_stand_2x1.png", make_c60_addon_pumpkin_harvest_stand_2x1()),
        ("c60_crown_red_barn_cupola_2x2.png", make_c60_crown_red_barn_cupola_2x2()),
        ("c60_addon_hay_cart_shelter_3x2.png", make_c60_addon_hay_cart_shelter_3x2()),
        ("c60_addon_cider_press_vat_2x2.png", make_c60_addon_cider_press_vat_2x2()),
        ("c60_addon_farm_gate_fence_2x1.png", make_c60_addon_farm_gate_fence_2x1()),
    ]
    saved: list[Path] = []
    for fname, im in specs:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=True))
    return saved


# =============================================================================
# PART B — ASSEMBLE EXACTLY 20 DIVERSE RURAL FARMS, BARNS, SILOS & MILLS
# =============================================================================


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


def _double_barn_door(x: int, y: int) -> dict[str, Any]:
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
    slab_variants: list[str],
    *,
    terracotta_parapet: bool = False,
    west_parapet: bool = True,
    east_parapet: bool = True,
    south_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a stone- or terracotta-parapet 3/4 flat/turf/shingle roof volume (`x0..x0+w-1`).

    Anti-Prosecutor Rule 5:
    - `south_parapet=True` requires `deck_rows >= 2` (>=24–32px visible 3/4 roof deck).
    - `south_parapet=False` (above an eave beam) requires `deck_rows >= 1` (>=16–32px visible 3/4 deck).
    """
    assert w >= 3 and deck_rows >= 1
    if south_parapet:
        assert deck_rows >= 2, "south_parapet=True requires deck_rows >= 2 for >=24px visible 3/4 deck"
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


def _alpine_eave_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c31_alpine_eave_beam_m", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _turf_log_eave_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c22_turf_eave_log_m", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _terra_eave_span(x0: int, y: int, w: int, *, right_cap: bool = True) -> list[dict[str, Any]]:
    end_mid = x0 + w - 1 if right_cap else x0 + w
    out = [
        {"part": "rd_skirt_eave_mA" if (cx - x0) % 2 == 0 else "rd_skirt_eave_mB", "x": cx, "y": y}
        for cx in range(x0, end_mid)
    ]
    if right_cap:
        out.append({"part": "rd_skirt_eave_r", "x": x0 + w - 1, "y": y})
    return out


def _slate_eave_span(x0: int, y: int, w: int, *, right_cap: bool = True) -> list[dict[str, Any]]:
    end_mid = x0 + w - 1 if right_cap else x0 + w
    out = [
        {"part": "c11_slate_eave_mA" if (cx - x0) % 2 == 0 else "c11_slate_eave_mB", "x": cx, "y": y}
        for cx in range(x0, end_mid)
    ]
    if right_cap:
        out.append({"part": "c11_slate_eave_r", "x": x0 + w - 1, "y": y})
    return out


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


def _tags(*extra: str) -> list[str]:
    return list(dict.fromkeys([*COMMON_RURAL_TAGS, *extra]))


def build_20_rural_farms_mills() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    turf_slabs = ["c22_slab_turf_green_a", "c22_slab_turf_green_b"]
    shingle_slabs = ["c31_roof_stone_shingle_a", "c31_roof_stone_shingle_b"]
    timber_slabs = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]
    stone_slabs = ["c11_slab_stone_a", "c11_slab_stone_b"]
    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]
    plaster_slabs = ["c13_slab_plaster_a", "c13_slab_plaster_b"]
    whitewash_slabs = ["c18_slab_whitewash_a", "c18_slab_whitewash_b"]

    # =========================================================================
    # 01. `c60_chicken_coop_tool_shed` — 꼬꼬댁 닭장·농기구 소형 헛간 (6x6, small)
    #     Compact 6×6 Chicken-Coop & Tool Shed: Forward Left 4w Golden-Thatch
    #     Tool Shed (`x=0..3, y=0..5`, baseline `y=5`) + Recessed Right 2w
    #     Timber Feed Annex (`x=3..5, y=1..4`, baseline `y=4`, 1 tile north!)
    #     fronted by our signature `c60_addon_chicken_coop_hutch_2x2`!
    # =========================================================================
    buildings.append({
        "id": "c60_chicken_coop_tool_shed",
        "name": "꼬꼬댁 닭장·농기구 소형 헛간",
        "enName": "Compact 6×6 Chicken-Coop & Tool Shed",
        "description": "황금 초가지붕과 풍향계가 얹힌 아담한 4폭 농기구 헛간 오른편으로, 1칸 뒤로 물러선 사료 칸막이 앞에 철망 놀이터·경사로·둥지 달린 2층 목조 닭장과 암탉들이 자리한 6×6 소형 가금류 농막.",
        "cat": "town",
        "interior": ["storeroom", "stable"],
        "tags": _tags(
            "닭장", "양계장", "농기구헛간", "소형헛간", "가금류", "달걀", "농막",
            "chicken-coop", "poultry-shed", "tool-shed", "hen-house", "small-barn",
        ),
        "width": 6,
        "height": 6,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 3, "y": 2},
            {"part": "bg_wall_slate1f_mA", "x": 3, "y": 3},
            # Recessed Right Timber Feed Annex (`x=3..5`, visible `x=4..5`, baseline `y=4` — 1 tile north!)
            *_flat_parapet_deck(3, 0, 3, 1, timber_slabs, west_parapet=False, east_parapet=True, south_parapet=False),
            *_alpine_eave_span(3, 2, 3),
            {
                "macro": "wall_span",
                "x": 3, "y": 3, "w": 3,
                "left": "tg_wall_farm1f_mA",
                "mids": ["tg_wall_farm1f_mB"],
                "right": "tg_wall_farm1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
            *_patio_tiles(4, 5, 2, 1),
            {"part": "c60_addon_chicken_coop_hutch_2x2", "x": 4, "y": 4},

            # Forward Left 4w Golden-Thatch Tool Shed (`x=0..3, y=0..5`, baseline `y=5`)
            {"part": "tg_roof_l", "x": 0, "y": 1},
            {"part": "tg_roof_r", "x": 2, "y": 1},
            {"part": "ci_crown_weathervane_2x2", "x": 1, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 4,
                "left": "tg_wall_farm1f_l",
                "mids": ["tg_wall_farm1f_mA", "tg_wall_farm1f_mB"],
                "right": "tg_wall_farm1f_r",
            },
            {"part": "addon_lantern_lit", "x": 0, "y": 4},
            {"part": "cavity_single_1x2", "x": 1, "y": 4},
            {"part": "ci_win_green_1w", "x": 2, "y": 4},
            {"part": "c01_addon_water_barrel_1x2", "x": 3, "y": 4},
        ],
        "doorEvents": [_single_oak_door(1, 4)],
    })

    # =========================================================================
    # 02. `c60_thatch_hay_barn_loft` — 초가 건초 헛간·도르래 다락창고 (10x8, large)
    #     Thatch Hay-Barn & Grain Loft: Forward Left 7w 2F Golden-Thatch Hay-Barn
    #     (`x=0..6, y=0..7`, baseline `y=7`) with mossy thatch dormer & hayloft
    #     pulley hoist + Recessed Right 3w Timber Annex (`x=7..9`, baseline `y=6`)
    #     fronted by our signature `c60_addon_hay_cart_shelter_3x2`!
    # =========================================================================
    buildings.append({
        "id": "c60_thatch_hay_barn_loft",
        "name": "초가 건초 헛간·도르래 다락창고",
        "enName": "Thatch Hay-Barn & Grain Loft",
        "description": "두툼한 황금 짚단 초가지붕과 이끼 도머 아래로 도르래 건초 인양문이 열린 2층 목조 건초 헛간 본채 오른편에, 바퀴 달린 건초 수레와 쇠스랑이 보관된 개방형 수레 차양이 단차로 이어진 시골 큰 헛간.",
        "cat": "town",
        "interior": ["warehouse", "storeroom"],
        "tags": _tags(
            "건초헛간", "초가헛간", "다락창고", "건초다락", "건초수레", "곡물보관",
            "hay-barn", "thatch-barn", "grain-loft", "hayloft", "hay-cart",
        ),
        "width": 10,
        "height": 8,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 6, "y": 3},
            {"part": "bg_wall_slate1f_mA", "x": 6, "y": 5},
            # Recessed Right 3w Timber Wagon-Bay Annex (`x=7..9, y=2..6`, baseline `y=6` — 1 tile north!)
            *_flat_parapet_deck(7, 2, 3, 1, timber_slabs, west_parapet=False, east_parapet=True, south_parapet=False),
            *_alpine_eave_span(7, 4, 3),
            {
                "macro": "wall_span",
                "x": 7, "y": 5, "w": 3,
                "left": "tg_wall_farm1f_mA",
                "mids": ["tg_wall_farm1f_mB"],
                "right": "tg_wall_farm1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 5},
            *_patio_tiles(7, 7, 3, 1),
            {"part": "c60_addon_hay_cart_shelter_3x2", "x": 7, "y": 6},

            # Forward Left 7w 2-Story Golden-Thatch Hay-Barn (`x=0..6, y=0..7`, baseline `y=7`)
            {
                "macro": "ridge_span",
                "x": 0, "y": 0, "w": 7,
                "left": "tg_roof_l",
                "mids": ["tg_roof_mA", "tg_roof_mB", "tg_roof_mA"],
                "right": "tg_roof_r",
            },
            {"part": "c43_dormer_moss_thatch_2x2", "x": 1, "y": 0},
            {"part": "ci_crown_weathervane_2x2", "x": 4, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 7,
                "left": "nr_wall_plank2f_l",
                "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
                "right": "nr_wall_plank2f_r",
            },
            {"part": "wt_win_porthole_1w", "x": 1, "y": 3},
            {"part": "c38_win_hayloft_hoist_2x2", "x": 3, "y": 3},
            {"part": "wt_win_porthole_1w", "x": 5, "y": 3},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 7,
                "left": "wt_band_l",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 7,
                "left": "tg_wall_farm1f_l",
                "mids": ["tg_wall_farm1f_mA", "tg_wall_farm1f_mB"],
                "right": "tg_wall_farm1f_r",
            },
            {"part": "c10_addon_hay_bales_2x1", "x": 0, "y": 7},
            {"part": "addon_lantern_lit", "x": 2, "y": 6},
            {"part": "cavity_double_2x2", "x": 3, "y": 6},
            {"part": "c04_addon_grain_sacks_2x1", "x": 5, "y": 7},
        ],
        "doorEvents": [_double_barn_door(3, 6)],
    })

    # =========================================================================
    # 03. `c60_stone_silo_granary` — 원통 석조 사일로·계량 곡창 (11x8, large)
    #     Stone Cylindrical Silo & Granary: Asymmetrical U-stepped stone complex!
    #     Left +1-Forward Weigh-Scale Office (`x=0..2`, baseline `y=7`) + Center
    #     Recessed 2F Slate-Deck Ashlar Granary (`x=3..8`, baseline `y=6`, 1 tile
    #     north!) + Right +1-Forward Cylindrical Stone Silo (`x=8..10, y=0..7`)!
    # =========================================================================
    buildings.append({
        "id": "c60_stone_silo_granary",
        "name": "원통 석조 사일로·계량 곡창",
        "enName": "Stone Cylindrical Silo & Granary",
        "description": "우측 전방에 우뚝 솟은 철제 테 원통형 석조 곡물 사일로와 좌측 전방 곡물 계량 사무동 사이로, 도르래 포대 인양기와 석판 옥상을 갖춘 2층 다듬돌 곡창 본채가 오목하게 자리 잡은 석조 곡물 저장소.",
        "cat": "town",
        "interior": ["warehouse", "storeroom"],
        "tags": _tags(
            "사일로", "석조곡창", "곡물창고", "원통사일로", "밀창고", "식량창고", "계량소",
            "grain-silo", "stone-granary", "silo", "corn-crib", "wheat-warehouse",
        ),
        "width": 11,
        "height": 8,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 2, "y": 3},
            {"part": "bg_wall_slate1f_mA", "x": 2, "y": 5},
            # Center Recessed 2F Ashlar Granary (`x=2..8` walls tucked behind silo; `x=2..7` deck so silo cone rises free!)
            *_flat_parapet_deck(2, 0, 6, 1, slate_slabs, west_parapet=True, east_parapet=True, south_parapet=False),
            {"part": "c22_roof_grain_drying_2x1", "x": 3, "y": 1},
            {"part": "c11_roof_hatch_1x1", "x": 6, "y": 1},
            *_slate_eave_span(2, 2, 7, right_cap=False),
            {
                "macro": "wall_span",
                "x": 2, "y": 3, "w": 7,
                "left": "sl_wall_ashlar_mA",
                "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
                "right": "sl_wall_ashlar_mB",
            },
            {"part": "c52_win_hatch_doors_2w", "x": 4, "y": 3},
            {"part": "c52_hoist_pulley_sack_1x2", "x": 6, "y": 3},
            {
                "macro": "band_span",
                "x": 2, "y": 4, "w": 7,
                "left": "ge_band_stone_m",
                "mids": ["ge_band_stone_m"],
                "right": "ge_band_stone_m",
            },
            {
                "macro": "wall_span",
                "x": 2, "y": 5, "w": 7,
                "left": "ge_wall_plinth_m",
                "mids": ["ge_wall_plinth_m"],
                "right": "ge_wall_plinth_m",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 4},
            {"part": "addon_lantern_lit", "x": 4, "y": 5},
            {"part": "cavity_double_2x2", "x": 5, "y": 5},
            # Paved central grain-loading apron (`x=3..7, y=7`, keeping `x=5..6` clear to granary door!)
            *_patio_tiles(3, 7, 5, 1),
            {"part": "c04_addon_grain_sacks_2x1", "x": 3, "y": 7},

            # Left +1-Forward Stone Weigh-Scale Office (`x=0..2, y=2..7`, baseline `y=7`)
            *_flat_parapet_deck(0, 2, 3, 2, slate_slabs),
            *_slate_eave_span(0, 5, 3),
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 3,
                "left": "ge_wall_stone_l",
                "mids": ["ge_wall_stone_mA"],
                "right": "ge_wall_stone_r",
            },
            {"part": "c23_sign_toll_scale_1x1", "x": 0, "y": 6},
            {"part": "tc_win_casement_lit_1w", "x": 1, "y": 6},

            # Right +1-Forward Cylindrical Stone Grain Silo (`x=8..10, y=0..7`, baseline `y=7`)
            {"part": "c38_silo_stone_top_3x3", "x": 8, "y": 0},
            {"part": "c38_silo_stone_body_3x5", "x": 8, "y": 3},
        ],
        "doorEvents": [_double_barn_door(5, 5)],
    })

    # =========================================================================
    # 04. `c60_timber_windmill_cottage` — 목조 풍차 방앗간·풍차지기 살림집 (10x9, medium)
    #     Timber Windmill & Miller's Cottage (Featured GIF!): Towering Right +1
    #     Forward 4w Nordic-Stave Timber Windmill (`x=6..9, y=0..8`, baseline `y=8`)
    #     with `c04_windmill_sails_4x4` + Recessed Left 6w Cozy Shingle Miller's
    #     Cottage (`x=0..6`, visible `x=0..5`, baseline `y=7`, own cottage door!)!
    # =========================================================================
    buildings.append({
        "id": "c60_timber_windmill_cottage",
        "name": "목조 풍차 방앗간·풍차지기 살림집",
        "enName": "Timber Windmill & Miller's Cottage",
        "description": "커다란 4엽 캔버스 돛 날개가 힘차게 돌아가는 우측 전방 목조 스태브 풍차탑과, 1칸 북쪽으로 아늑하게 물러선 너와지붕 풍차지기 살림집·목책 대문·밀가루 포대 마당이 어우러진 언덕 위 풍차 방앗간.",
        "cat": "town",
        "interior": ["mill", "house"],
        "tags": _tags(
            "풍차", "목조풍차", "방앗간", "제분소", "풍차지기", "밀가루", "언덕풍차",
            "windmill", "timber-windmill", "gristmill", "miller-cottage", "flour-mill",
        ),
        "width": 10,
        "height": 9,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 6, "y": 3},
            {"part": "bg_wall_slate1f_mA", "x": 6, "y": 5},
            # Recessed Left 6w Miller's Shingle Cottage (`x=0..5, y=1..7`, baseline `y=7` — 1 tile north!)
            {
                "macro": "ridge_span",
                "x": 0, "y": 2, "w": 6,
                "left": "lf_roof_shingle_l",
                "mids": ["lf_roof_shingle_mA", "lf_roof_shingle_mB"],
                "right": "lf_roof_shingle_r",
            },
            {"part": "c01_chimney_brick_cottage_1x2", "x": 1, "y": 1},
            {"part": "lf_dormer_pointed_2w", "x": 3, "y": 2},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 6,
                "left": "nr_band_oak_l",
                "mids": ["nr_band_oak_m"],
                "right": "nr_band_oak_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 6,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "ci_win_green_flowerbox_2w", "x": 0, "y": 6},
            {"part": "cavity_single_1x2", "x": 2, "y": 6},
            {"part": "addon_lantern_lit", "x": 3, "y": 6},
            {"part": "ci_win_green_shutter_2w", "x": 4, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 5},
            # Sunny miller's forecourt (`x=0..5, y=8`, keeping `x=2, y=8` clear walk to cottage door!)
            *_patio_tiles(0, 8, 6, 1),
            {"part": "c60_addon_farm_gate_fence_2x1", "x": 0, "y": 8},
            {"part": "c04_addon_grain_sacks_2x1", "x": 4, "y": 8},

            # Forward Right 4w Timber Smock & River-Cobble Windmill Tower (`x=6..9, y=0..8`, baseline `y=8`)
            {"part": "nr_gable_cap_wood_4w", "x": 6, "y": 0},
            {"part": "nr_gable_slope_wood_4w", "x": 6, "y": 2},
            {"part": "nr_gable_front_wood_4w", "x": 6, "y": 3},
            {
                "macro": "band_span",
                "x": 6, "y": 6, "w": 4,
                "left": "wt_band_l",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
            {
                "macro": "wall_span",
                "x": 6, "y": 7, "w": 4,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "addon_lantern_lit", "x": 6, "y": 7},
            {"part": "cavity_arch_2x2", "x": 7, "y": 7},
            {"part": "c16_sign_gear_1x1", "x": 9, "y": 7},
            {"part": "c04_windmill_sails_4x4", "x": 6, "y": 0},
        ],
        "doorEvents": [
            _arch_iron_door(7, 7),
            _single_oak_door(2, 6),
        ],
    })

    # =========================================================================
    # 05. `c60_streamside_flour_watermill` — 계곡 수차 물레방앗간·제분 창고 (11x8, large)
    #     Stream-Side Flour Watermill: Recessed Left 3w Grain-Sack Annex (`x=0..2`,
    #     baseline `y=6`) + Forward Center 6w 2F Half-Timber & Cobble Gristmill
    #     (`x=3..8, y=0..7`, baseline `y=7`) crowned with `c60_crown_red_barn_cupola_2x2`
    #     + Right Millrace Sluice & Side Wooden Waterwheel (`c04_waterwheel_side_2x3`)!
    # =========================================================================
    buildings.append({
        "id": "c60_streamside_flour_watermill",
        "name": "계곡 수차 물레방앗간·제분 창고",
        "enName": "Stream-Side Flour Watermill",
        "description": "붉은 환기 큐폴라가 솟은 2층 반목조·강돌 제분소 본채 오른편 수로에서 대형 목제 물레방아가 시원한 물보라를 일으키고, 왼편 단차 부속 창고 앞에 갓 빻은 밀가루 포대가 쌓인 계곡 방앗간.",
        "cat": "town",
        "interior": ["mill", "workshop"],
        "tags": _tags(
            "물레방아", "수차방앗간", "제분소", "계곡방앗간", "물레방앗간", "밀가루창고",
            "watermill", "flour-watermill", "waterwheel", "gristmill", "millrace",
        ),
        "width": 11,
        "height": 8,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 3, "y": 3},
            {"part": "bg_wall_slate1f_mA", "x": 3, "y": 5},
            {"part": "bg_wall_slate1f_mA", "x": 8, "y": 3},
            {"part": "bg_wall_slate1f_mA", "x": 8, "y": 5},

            # Recessed Left 3w Flour-Sack Storage Lean-To (`x=0..2, y=2..6`, baseline `y=6`)
            *_flat_parapet_deck(0, 2, 3, 1, shingle_slabs, west_parapet=True, east_parapet=False, south_parapet=False),
            *_alpine_eave_span(0, 4, 3),
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 3,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA"],
                "right": "wt_wall_cobble1f_mB",
            },
            {"part": "wt_win_porthole_1w", "x": 1, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 4},
            *_patio_tiles(0, 7, 3, 1),
            {"part": "c04_addon_grain_sacks_2x1", "x": 0, "y": 7},

            # Recessed Right Millrace Gear Sluice (`x=8..10, y=2..6`, backing the 2x3 waterwheel!)
            *_flat_parapet_deck(8, 2, 3, 1, shingle_slabs, west_parapet=False, east_parapet=True, south_parapet=False),
            *_alpine_eave_span(8, 4, 3),
            {
                "macro": "wall_span",
                "x": 8, "y": 5, "w": 3,
                "left": "wt_wall_cobble1f_mA",
                "mids": ["wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 5},

            # Forward Center 6w 2-Story Half-Timber & Cobble Gristmill (`x=3..8, y=0..7`, baseline `y=7`)
            {
                "macro": "ridge_span",
                "x": 3, "y": 0, "w": 6,
                "left": "wt_roof_l",
                "mids": ["wt_roof_mA", "wt_roof_mB"],
                "right": "wt_roof_r",
            },
            {"part": "c60_crown_red_barn_cupola_2x2", "x": 5, "y": 0},
            {
                "macro": "wall_span",
                "x": 3, "y": 3, "w": 6,
                "left": "tc_wall_timber2f_l",
                "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
                "right": "tc_wall_timber2f_r",
            },
            {"part": "c52_win_hatch_doors_2w", "x": 4, "y": 3},
            {"part": "c52_hoist_pulley_sack_1x2", "x": 6, "y": 3},
            {"part": "tc_win_casement_lit_1w", "x": 7, "y": 3},
            {
                "macro": "band_span",
                "x": 3, "y": 5, "w": 6,
                "left": "wt_band_l",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
            {
                "macro": "wall_span",
                "x": 3, "y": 6, "w": 6,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "c16_sign_gear_1x1", "x": 3, "y": 6},
            {"part": "addon_lantern_lit", "x": 4, "y": 6},
            {"part": "cavity_double_2x2", "x": 5, "y": 6},
            {"part": "tc_win_amber_lit", "x": 7, "y": 6},
            # Splashing 3/4 wooden paddle waterwheel mounted on the east millrace (`x=9..10, y=5..7`)!
            {"part": "c04_waterwheel_side_2x3", "x": 9, "y": 5},
        ],
        "doorEvents": [_double_barn_door(5, 6)],
    })

    # =========================================================================
    # 06. `c60_vineyard_trellis_winery` — 포도넝쿨 트렐리스 와이너리·양조 지하실 (11x9, large)
    #     Vineyard Trellis Winery & Cellar: Forward Right 6w Terracotta Front-Gable
    #     Stucco Winery (`x=5..10, y=0..8`, baseline `y=8`) with `c38_addon_vine_pergola_3x1`
    #     + Recessed Left 5w Cool Fieldstone Pressing & Aging Cellar (`x=0..4`,
    #     baseline `y=7`) fronted by `c60_addon_cider_press_vat_2x2` & barrel rack!
    # =========================================================================
    buildings.append({
        "id": "c60_vineyard_trellis_winery",
        "name": "포도넝쿨 트렐리스 와이너리·양조 지하실",
        "enName": "Vineyard Trellis Winery & Cellar",
        "description": "따스한 테라코타 앞박공과 보랏빛 포도송이 트렐리스 파골라가 현관을 감싼 2층 회벽 와이너리 본채 왼편으로, 석조 착즙 나사 프레스조와 지붕 달린 오크통 숙성고가 1칸 단차로 이어진 포도주 농원.",
        "cat": "town",
        "interior": ["brewery", "warehouse"],
        "tags": _tags(
            "포도원", "와이너리", "포도주양조장", "트렐리스", "파골라", "지하저장고", "오크통",
            "vineyard", "winery", "trellis", "wine-cellar", "grape-press", "vintage",
        ),
        "width": 11,
        "height": 9,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 5, "y": 4},
            {"part": "bg_wall_slate1f_mA", "x": 5, "y": 6},

            # Recessed Left 5w Cool Fieldstone Barrel Cellar (`x=0..4, y=2..7`, baseline `y=7` — 1 tile north!)
            *_flat_parapet_deck(0, 2, 5, 2, plaster_slabs, terracotta_parapet=True, east_parapet=False),
            {"part": "c20_roof_vine_arbor_3x1", "x": 1, "y": 3},
            *_terra_eave_span(0, 5, 5, right_cap=False),
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 5,
                "left": "mc_wall_field1f_l",
                "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
                "right": "mc_wall_field1f_mA",
            },
            {"part": "mc_win_cellar_grate_1w", "x": 1, "y": 6},
            {"part": "mc_win_cellar_grate_1w", "x": 3, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 5},
            # Sunny stone pressing & aging forecourt (`x=0..4, y=8`)!
            *_patio_tiles(0, 8, 5, 1),
            {"part": "c60_addon_cider_press_vat_2x2", "x": 0, "y": 7},
            {"part": "c38_addon_cask_barrel_shelter_2x2", "x": 2, "y": 7},

            # Forward Right 6w Terracotta Front-Gable Winery Manor (`x=5..10, y=0..8`, baseline `y=8`)
            {"part": "nr_gable_cap_terra_6w", "x": 5, "y": 0},
            {"part": "ci_chimney_hearth_2x2", "x": 9, "y": 0},
            {"part": "nr_gable_slope_terra_6w", "x": 5, "y": 2},
            {"part": "nr_gable_front_terra_6w", "x": 5, "y": 3},
            {
                "macro": "band_span",
                "x": 5, "y": 6, "w": 6,
                "left": "ge_band_stone_l",
                "mids": ["ge_band_stone_m"],
                "right": "ge_band_stone_r",
            },
            {"part": "c38_addon_vine_pergola_3x1", "x": 6, "y": 6},
            {"part": "c26_sign_olive_wine_1x1", "x": 9, "y": 6},
            {
                "macro": "wall_span",
                "x": 5, "y": 7, "w": 6,
                "left": "c26_wall_stucco_l",
                "mids": ["c26_wall_stucco_m"],
                "right": "c26_wall_stucco_r",
            },
            {"part": "c03_sign_wine_cask_1x1", "x": 5, "y": 7},
            {"part": "addon_lantern_lit", "x": 6, "y": 7},
            {"part": "cavity_arch_2x2", "x": 7, "y": 7},
            {"part": "c26_win_blue_shutter_2w", "x": 9, "y": 7},
        ],
        "doorEvents": [_arch_iron_door(7, 7)],
    })

    # =========================================================================
    # 07. `c60_orchard_cider_press_stand` — 과수원 사과 압착소·과일 직판장 (10x7, medium)
    #     Orchard Cider-Press & Fruit Stand: `038` Asymmetric Barn-Shop + Open
    #     Pressing Shed! Recessed Left 4w Cider-Pressing Bay (`x=0..3`, baseline
    #     `y=5`) with `c60_addon_cider_press_vat_2x2` + Forward Right 6w Thatch
    #     Orchard Shop (`x=4..9`, baseline `y=6`) with fruit baskets & awning!
    # =========================================================================
    buildings.append({
        "id": "c60_orchard_cider_press_stand",
        "name": "과수원 사과 압착소·과일 직판장",
        "enName": "Orchard Cider-Press & Fruit Stand",
        "description": "이끼 낀 초가 도머와 줄무늬 차양 아래 사과·배·자두 바구니 직판대가 펼쳐진 과수원 농가 오른편과, 참나무 나사 과즙 압착조가 돌아가는 좌측 단차 착즙 작업장이 맞물린 사과주 직판 농원.",
        "cat": "town",
        "interior": ["brewery", "shop"],
        "tags": _tags(
            "과수원", "사과압착소", "사이더양조", "과일직판장", "사과농장", "배농장", "착즙장",
            "orchard", "cider-press", "fruit-stand", "apple-cider", "farm-shop",
        ),
        "width": 10,
        "height": 7,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 4},

            # Recessed Left 4w Timber Cider-Pressing Shed (`x=0..3, y=1..5`, baseline `y=5` — 1 tile north!)
            *_flat_parapet_deck(0, 1, 4, 1, timber_slabs, west_parapet=True, east_parapet=False, south_parapet=False),
            *_alpine_eave_span(0, 3, 4),
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 4,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_mA",
            },
            {"part": "wt_win_net_shutter_2w", "x": 1, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 3},
            *_patio_tiles(0, 6, 4, 1),
            {"part": "c60_addon_cider_press_vat_2x2", "x": 0, "y": 5},
            {"part": "c03_addon_keg_rack_2x1", "x": 2, "y": 6},

            # Forward Right 6w Golden-Thatch Orchard Shop (`x=4..9, y=0..6`, baseline `y=6`)
            {
                "macro": "ridge_span",
                "x": 4, "y": 1, "w": 6,
                "left": "tg_roof_l",
                "mids": ["tg_roof_mA", "tg_roof_mB"],
                "right": "tg_roof_r",
            },
            {"part": "c43_dormer_moss_thatch_2x2", "x": 5, "y": 1},
            {"part": "c01_chimney_brick_cottage_1x2", "x": 8, "y": 0},
            {
                "macro": "band_span",
                "x": 4, "y": 4, "w": 6,
                "left": "nr_band_oak_l",
                "mids": ["nr_band_oak_m"],
                "right": "nr_band_oak_r",
            },
            {"part": "c14_addon_striped_awning_3x1", "x": 7, "y": 4},
            {
                "macro": "wall_span",
                "x": 4, "y": 5, "w": 6,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "addon_lantern_lit", "x": 4, "y": 5},
            {"part": "cavity_double_2x2", "x": 5, "y": 5},
            {"part": "c02_sign_grocer_1x1", "x": 7, "y": 5},
            {"part": "ci_win_green_1w", "x": 8, "y": 5},
            {"part": "c38_addon_orchard_stand_2x1", "x": 7, "y": 6},
        ],
        "doorEvents": [_double_barn_door(5, 5)],
    })

    # =========================================================================
    # 08. `c60_dairy_cow_barn_milkhouse` — 붉은 환기탑 젖소 외양간·우유 착유실 (12x9, medium)
    #     Dairy Cow-Barn & Milk House (12×9, 2 doors -> area=54 `medium`):
    #     Forward Left 8w 2F Timber Dairy Barn (`x=0..7`, baseline `y=8`) crowned
    #     with `c60_crown_red_barn_cupola_2x2` + Recessed Right 4w Whitewashed
    #     Cool Milk-House (`x=8..11`, baseline `y=7`, own milk-room door!)!
    # =========================================================================
    buildings.append({
        "id": "c60_dairy_cow_barn_milkhouse",
        "name": "붉은 환기탑 젖소 외양간·우유 착유실",
        "enName": "Dairy Cow-Barn & Milk House",
        "description": "수탉 풍향계가 달린 붉은 목조 환기탑(큐폴라)과 건초 도르래 다락문·개방형 젖소 외양간을 갖춘 대형 목조 축사 오른편에, 서늘한 회벽 우유 착유·치즈 숙성실과 목책 우유통 울타리가 이어진 낙농 목장.",
        "cat": "town",
        "interior": ["stable", "workshop"],
        "tags": _tags(
            "젖소외양간", "낙농목장", "우유착유실", "치즈숙성실", "붉은환기탑", "소외양간",
            "dairy-barn", "cow-barn", "milk-house", "creamery", "red-cupola",
        ),
        "width": 12,
        "height": 9,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 7, "y": 4},
            {"part": "bg_wall_slate1f_mA", "x": 7, "y": 6},

            # Recessed Right 4w Cool Whitewashed Milk-House & Creamery (`x=8..11, y=2..7`, baseline `y=7`)
            *_flat_parapet_deck(8, 2, 4, 2, shingle_slabs, west_parapet=False, east_parapet=True, south_parapet=False),
            {"part": "c13_roof_water_tank_1x2", "x": 10, "y": 2},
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
            {"part": "cavity_single_1x2", "x": 9, "y": 6},
            {"part": "ci_win_green_1w", "x": 10, "y": 6},
            # Milk-house forecourt (`x=8..11, y=8`, keeping `x=9, y=8` open walk to milk-house door!)
            *_patio_tiles(8, 8, 4, 1),
            {"part": "c29_addon_cheese_rack_2x1", "x": 10, "y": 8},

            # Forward Left 8w 2-Story Timber Dairy & Hayloft Barn (`x=0..7, y=0..8`, baseline `y=8`)
            {
                "macro": "ridge_span",
                "x": 0, "y": 1, "w": 8,
                "left": "wt_roof_l",
                "mids": ["wt_roof_mA", "wt_roof_mB", "wt_roof_mA", "wt_roof_mB"],
                "right": "wt_roof_r",
            },
            {"part": "c60_crown_red_barn_cupola_2x2", "x": 3, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 8,
                "left": "nr_wall_plank2f_l",
                "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
                "right": "nr_wall_plank2f_r",
            },
            {"part": "tc_win_shutter_louver_2w", "x": 0, "y": 4},
            {"part": "c38_win_hayloft_hoist_2x2", "x": 3, "y": 4},
            {"part": "tc_win_shutter_louver_2w", "x": 6, "y": 4},
            {
                "macro": "band_span",
                "x": 0, "y": 6, "w": 8,
                "left": "wt_band_l",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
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
            {"part": "c60_addon_farm_gate_fence_2x1", "x": 6, "y": 8},
        ],
        "doorEvents": [
            _double_barn_door(4, 7),
            _single_oak_door(9, 6),
        ],
    })

    # =========================================================================
    # 09. `c60_turf_sheepfold_wool_shed` — 풀지붕 양떼 축사·양모 선별 창고 (9x6, medium)
    #     Turf-Roof Sheepfold & Wool Shed: Recessed Left 4w Open Sheepfold Pen
    #     (`x=0..3`, baseline `y=4`) enclosed by `c60_addon_farm_gate_fence_2x1`
    #     + Forward Right 5w Lush Emerald Turf-Roof Fieldstone Wool Shed (`x=4..8`)!
    # =========================================================================
    buildings.append({
        "id": "c60_turf_sheepfold_wool_shed",
        "name": "풀지붕 양떼 축사·양모 선별 창고",
        "enName": "Turf-Roof Sheepfold & Wool Shed",
        "description": "푸른 풀떼기 지붕과 통나무 처마를 얹은 자연석 양모 선별 창고 왼편으로, X자 참나무 목장 대문과 여물 물통이 둘러싼 개방형 양떼 우리가 1칸 뒤로 아늑하게 물러선 고원 양 목장.",
        "cat": "town",
        "interior": ["stable", "storeroom"],
        "tags": _tags(
            "양우리", "양떼목장", "양모창고", "양털깎기", "풀지붕", "뗏장지붕", "목동축사",
            "sheepfold", "wool-shed", "turf-roof", "sheep-pen", "pasture-barn",
        ),
        "width": 9,
        "height": 6,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 2},
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 3},

            # Recessed Left 4w Open Sheepfold Shelter (`x=0..3, y=0..4`, baseline `y=4` — 1 tile north!)
            *_flat_parapet_deck(0, 0, 4, 1, turf_slabs, west_parapet=True, east_parapet=False, south_parapet=False),
            *_turf_log_eave_span(0, 2, 4),
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 4,
                "left": "tg_wall_farm1f_l",
                "mids": ["tg_wall_farm1f_mA", "tg_wall_farm1f_mB"],
                "right": "tg_wall_farm1f_mA",
            },
            {"part": "c10_addon_open_stall_bay_3x2", "x": 0, "y": 3},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 2},
            # Fenced sheep paddock apron (`x=0..3, y=5`)!
            *_patio_tiles(0, 5, 4, 1),
            {"part": "c60_addon_farm_gate_fence_2x1", "x": 0, "y": 5},
            {"part": "c10_addon_water_trough_2x1", "x": 2, "y": 5},

            # Forward Right 5w Lush Turf-Roof Fieldstone Wool Shed (`x=4..8, y=0..5`, baseline `y=5`)
            *_flat_parapet_deck(4, 0, 5, 2, turf_slabs, south_parapet=False),
            {"part": "c43_chimney_rustic_log_1x2", "x": 7, "y": 0},
            *_turf_log_eave_span(4, 3, 5),
            {
                "macro": "wall_span",
                "x": 4, "y": 4, "w": 5,
                "left": "mc_wall_field1f_l",
                "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
                "right": "mc_wall_field1f_r",
            },
            {"part": "c02_sign_tailor_1x1", "x": 4, "y": 4},
            {"part": "cavity_single_1x2", "x": 5, "y": 4},
            {"part": "ci_win_green_1w", "x": 6, "y": 4},
            {"part": "c04_addon_grain_sacks_2x1", "x": 7, "y": 5},
        ],
        "doorEvents": [_single_oak_door(5, 4)],
    })

    # =========================================================================
    # 10. `c60_beekeeper_honey_wax_cottage` — 양봉가의 꿀·밀랍 초가 공방 (8x7, medium)
    #     Beekeeper's Honey & Wax Cottage: Forward Left 5w Golden-Thatch Cottage
    #     (`x=0..4`, baseline `y=6`) with mossy thatch dormer, honey-bee & wax
    #     candle signs + Recessed Right 3w Herb-Deck Apiary Shed & Skep Beehives!
    # =========================================================================
    buildings.append({
        "id": "c60_beekeeper_honey_wax_cottage",
        "name": "양봉가의 꿀·밀랍 초가 공방",
        "enName": "Beekeeper's Honey & Wax Cottage",
        "description": "이끼 초가 도머와 꿀벌·밀랍초 간판이 걸린 아늑한 황금 초가 공방 오른편으로, 허브 화분 풀지붕 채밀실과 황금 짚단 벌통들이 꽃밭 앞마당에 늘어선 8×7 양봉 농가.",
        "cat": "town",
        "interior": ["house", "shop"],
        "tags": _tags(
            "양봉가", "양봉장", "꿀공방", "밀랍초", "벌통", "채밀실", "초가공방",
            "beekeeper", "honey-cottage", "beeswax", "apiary", "beehives", "candle-maker",
        ),
        "width": 8,
        "height": 7,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 4},

            # Recessed Right 3w Turf-Deck Honey Extraction Shed (`x=5..7, y=1..5`, baseline `y=5`)
            *_flat_parapet_deck(5, 1, 3, 1, turf_slabs, west_parapet=False, east_parapet=True, south_parapet=False),
            {"part": "c13_roof_potted_herbs_2x1", "x": 5, "y": 2},
            *_turf_log_eave_span(5, 3, 3),
            {
                "macro": "wall_span",
                "x": 5, "y": 4, "w": 3,
                "left": "ci_wall_plaster1f_mA",
                "mids": ["ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
            {"part": "ci_win_green_1w", "x": 6, "y": 4},
            {"part": "mc_addon_ivy_wall_1x2", "x": 7, "y": 4},
            *_patio_tiles(5, 6, 3, 1),
            {"part": "c29_addon_beehives_2x1", "x": 5, "y": 6},

            # Forward Left 5w Golden-Thatch Honey & Wax Cottage (`x=0..4, y=0..6`, baseline `y=6`)
            {
                "macro": "ridge_span",
                "x": 0, "y": 1, "w": 5,
                "left": "tg_roof_l",
                "mids": ["tg_roof_mA"],
                "right": "tg_roof_r",
            },
            {"part": "c43_dormer_moss_thatch_2x2", "x": 1, "y": 1},
            {"part": "c01_chimney_brick_cottage_1x2", "x": 3, "y": 0},
            {
                "macro": "band_span",
                "x": 0, "y": 4, "w": 5,
                "left": "nr_band_oak_l",
                "mids": ["nr_band_oak_m"],
                "right": "nr_band_oak_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 5,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "c29_sign_honey_bee_1x1", "x": 0, "y": 5},
            {"part": "cavity_single_1x2", "x": 1, "y": 5},
            {"part": "c01_win_curtain_cottage_2w", "x": 2, "y": 5},
            {"part": "c29_sign_candle_1x1", "x": 4, "y": 5},
            {"part": "c01_addon_flowerbed_2x1", "x": 2, "y": 6},
        ],
        "doorEvents": [_single_oak_door(1, 5)],
    })

    # =========================================================================
    # 11. `c60_hop_oast_brick_brewery` — 쌍가마 홉 건조 오스트 양조장 (12x9, large)
    #     Hop-Drying Brick Oast Brewery: Dramatic TWIN Stepped Brick Oast Kiln
    #     Towers (`x=0..2` at baseline `y=8`, `x=3..5` recessed at baseline `y=7`)
    #     both crowned with white pivoting wind-cowls (`c38_roof_oast_kiln_cowl_3x4`)
    #     + Forward Right 6w 2F Brick & Timber Brewhouse (`x=6..11`, baseline `y=8`)!
    # =========================================================================
    buildings.append({
        "id": "c60_hop_oast_brick_brewery",
        "name": "쌍가마 홉 건조 오스트 양조장",
        "enName": "Hop-Drying Brick Oast Brewery",
        "description": "하얀 회전식 풍향 고깔(윈드카울)을 얹은 두 기의 적벽돌 홉 건조 가마탑이 전후 단차로 솟아오르고, 오른편에 도르래 다락문과 숙성 맥주통이 갖춰진 2층 벽돌 양조 본채가 결합된 시골 홉 에일 양조장.",
        "cat": "town",
        "interior": ["brewery", "workshop"],
        "tags": _tags(
            "오스트하우스", "홉건조장", "쌍가마", "벽돌양조장", "맥주공방", "에일양조장",
            "oast-house", "twin-kiln", "hop-brewery", "brick-brewery", "alehouse",
        ),
        "width": 12,
        "height": 9,
        "stamps": [
            {"part": "tc2_wall_brick1f_mA", "x": 2, "y": 4},
            {"part": "tc2_wall_brick1f_mA", "x": 2, "y": 6},
            {"part": "tc2_wall_brick1f_mA", "x": 6, "y": 4},
            {"part": "tc2_wall_brick1f_mA", "x": 6, "y": 6},

            # Center-Left Recessed Second Brick Oast Kiln (`x=3..5, y=0..7`, baseline `y=7` — 1 tile north!)
            {"part": "c38_roof_oast_kiln_cowl_3x4", "x": 3, "y": 0},
            {
                "macro": "wall_span",
                "x": 3, "y": 4, "w": 3,
                "left": "bg_wall_brick2f_mA",
                "mids": ["bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_mA",
            },
            {"part": "tw_win_arrow_slit_1w", "x": 4, "y": 4},
            {
                "macro": "wall_span",
                "x": 3, "y": 6, "w": 3,
                "left": "tc2_wall_brick1f_mA",
                "mids": ["tc2_wall_brick1f_mB"],
                "right": "tc2_wall_brick1f_mA",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 5},
            *_patio_tiles(3, 8, 3, 1),
            {"part": "c03_addon_keg_rack_2x1", "x": 3, "y": 8},

            # Far-Left +1-Forward Primary Brick Oast Kiln (`x=0..2, y=0..8`, baseline `y=8`)
            {"part": "c38_roof_oast_kiln_cowl_3x4", "x": 0, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 4, "w": 3,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 4},
            {
                "macro": "band_span",
                "x": 0, "y": 6, "w": 3,
                "left": "bg_band_l",
                "mids": ["bg_band_m"],
                "right": "bg_band_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 7, "w": 3,
                "left": "tc2_wall_brick1f_l",
                "mids": ["tc2_wall_brick1f_mA"],
                "right": "tc2_wall_brick1f_r",
            },
            {"part": "tc_win_amber_lit", "x": 1, "y": 7},

            # Forward Right 6w 2-Story Brick & Timber Hop-Malt Brewhouse (`x=6..11, y=1..8`, baseline `y=8`)
            {
                "macro": "ridge_span",
                "x": 6, "y": 1, "w": 6,
                "left": "ci_roof_hip_l",
                "mids": ["ci_roof_hip_mA", "ci_roof_hip_mB"],
                "right": "ci_roof_hip_r",
            },
            {"part": "c04_chimney_smokestack_2x2", "x": 9, "y": 0},
            {
                "macro": "wall_span",
                "x": 6, "y": 4, "w": 6,
                "left": "tc_wall_timber2f_l",
                "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
                "right": "tc_wall_timber2f_r",
            },
            {"part": "c38_win_hayloft_hoist_2x2", "x": 7, "y": 4},
            {"part": "tc_win_leaded_tavern_2w", "x": 9, "y": 4},
            {
                "macro": "band_span",
                "x": 6, "y": 6, "w": 6,
                "left": "bg_band_l",
                "mids": ["bg_band_m"],
                "right": "bg_band_r",
            },
            {
                "macro": "wall_span",
                "x": 6, "y": 7, "w": 6,
                "left": "tc2_wall_brick1f_l",
                "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"],
                "right": "tc2_wall_brick1f_r",
            },
            {"part": "c04_sign_brewery_1x1", "x": 6, "y": 7},
            {"part": "addon_lantern_lit", "x": 7, "y": 7},
            {"part": "cavity_double_2x2", "x": 8, "y": 7},
            {"part": "c38_addon_cask_barrel_shelter_2x2", "x": 10, "y": 7},
        ],
        "doorEvents": [_double_barn_door(8, 7)],
    })

    # =========================================================================
    # 12. `c60_horse_breeder_long_stable` — 종마 육성 3마방 장방형 마구간 (13x8, large)
    #     Horse-Breeder's 3-Stall Long Stable: Recessed Left 9w 3-Stall Stable
    #     Range (`x=0..8`, baseline `y=6`) crowned by `c60_crown_red_barn_cupola_2x2`
    #     with fenced paddock apron + Forward Right 4w 2F Wood-Gable Tack House (`x=9..12`)!
    # =========================================================================
    buildings.append({
        "id": "c60_horse_breeder_long_stable",
        "name": "종마 육성 3마방 장방형 마구간",
        "enName": "Horse-Breeder's 3-Stall Long Stable",
        "description": "붉은 환기탑 아래 3연속 개방형 마방 칸막이와 목장 울타리·물통·건초더미 앞마당이 시원하게 펼쳐진 장방형 마구간 동 오른편에, 2층 목조 앞박공 마구실·마부 숙소가 1칸 앞으로 돌출된 13×8 종마 목장.",
        "cat": "town",
        "interior": ["stable", "storeroom"],
        "tags": _tags(
            "종마목장", "마구간", "3마방", "장방형마구간", "말목장", "마구실", "승마장",
            "horse-stable", "three-stall", "long-stable", "stud-farm", "tack-room", "paddock",
        ),
        "width": 13,
        "height": 8,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 9, "y": 3},
            {"part": "bg_wall_slate1f_mA", "x": 9, "y": 5},

            # Recessed Left 9w 3-Stall Horse Stable Wing (`x=0..8, y=0..6`, baseline `y=6` — 1 tile north!)
            *_flat_parapet_deck(0, 1, 9, 2, shingle_slabs, west_parapet=True, east_parapet=False, south_parapet=False),
            {"part": "c60_crown_red_barn_cupola_2x2", "x": 3, "y": 0},
            *_alpine_eave_span(0, 4, 9),
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 9,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_mA",
            },
            {"part": "c10_addon_open_stall_bay_3x2", "x": 0, "y": 5},
            {"part": "c10_addon_open_stall_bay_3x2", "x": 3, "y": 5},
            {"part": "c10_addon_open_stall_bay_3x2", "x": 6, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 4},
            # Sunny fenced paddock yard (`x=0..8, y=7`)!
            *_patio_tiles(0, 7, 9, 1),
            {"part": "c60_addon_farm_gate_fence_2x1", "x": 0, "y": 7},
            {"part": "c10_addon_water_trough_2x1", "x": 3, "y": 7},
            {"part": "c10_addon_hay_bales_2x1", "x": 6, "y": 7},

            # Forward Right 4w 2-Story Wood-Gable Tack-Room & Groom's House (`x=9..12, y=0..7`, baseline `y=7`)
            {"part": "nr_gable_cap_wood_4w", "x": 9, "y": 0},
            {"part": "nr_gable_slope_wood_4w", "x": 9, "y": 2},
            {"part": "nr_gable_front_wood_4w", "x": 9, "y": 3},
            {
                "macro": "wall_span",
                "x": 9, "y": 6, "w": 4,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "c31_sign_antler_1x1", "x": 9, "y": 6},
            {"part": "cavity_double_2x2", "x": 10, "y": 6},
            {"part": "c01_addon_water_barrel_1x2", "x": 12, "y": 6},
        ],
        "doorEvents": [_double_barn_door(10, 6)],
    })

    # =========================================================================
    # 13. `c60_pumpkin_vegetable_market_farm` — 호박·채소 수확 직거래 농가 (10x8, large)
    #     Pumpkin & Vegetable Market Farmhouse: Recessed Left 4w Root-Packing
    #     Shed (`x=0..3`, baseline `y=6`) fronted by produce stall & pumpkin stand
    #     + Forward Right 6w 2F Harvest Farmhouse (`x=4..9`, baseline `y=7`)!
    # =========================================================================
    buildings.append({
        "id": "c60_pumpkin_vegetable_market_farm",
        "name": "호박·채소 수확 직거래 농가",
        "enName": "Pumpkin & Vegetable Market Farmhouse",
        "description": "갓 수확한 큼직한 주황 호박·양배추·옥수수 나무상자 가판대와 청과물 천막이 마당 가득 펼쳐진 2층 수확 농가로, 따뜻한 벽난로 굴뚝 살림채와 좌측 단차 채소 선별 헛간이 정겹게 어우러진다.",
        "cat": "town",
        "interior": ["shop", "house"],
        "tags": _tags(
            "호박농장", "채소농장", "직거래장터", "수확농가", "청과상", "텃밭농원", "가을수확",
            "pumpkin-patch", "vegetable-farm", "farm-stand", "harvest-market", "produce-farm",
        ),
        "width": 10,
        "height": 8,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 3},
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},

            # Recessed Left 4w Vegetable Washing & Packing Shed (`x=0..3, y=2..6`, baseline `y=6`)
            *_flat_parapet_deck(0, 2, 4, 1, plaster_slabs, terracotta_parapet=True, west_parapet=True, east_parapet=False, south_parapet=False),
            *_terra_eave_span(0, 4, 4, right_cap=False),
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 4,
                "left": "tg_wall_farm1f_l",
                "mids": ["tg_wall_farm1f_mA", "tg_wall_farm1f_mB"],
                "right": "tg_wall_farm1f_mA",
            },
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
            *_patio_tiles(0, 7, 4, 1),
            {"part": "c02_addon_produce_stall_2x2", "x": 0, "y": 6},
            {"part": "c60_addon_pumpkin_harvest_stand_2x1", "x": 2, "y": 7},

            # Forward Right 6w 2-Story Warm Plaster & Shingle Farmhouse (`x=4..9, y=0..7`, baseline `y=7`)
            {
                "macro": "ridge_span",
                "x": 4, "y": 0, "w": 6,
                "left": "ci_roof_hip_l",
                "mids": ["ci_roof_hip_mA", "ci_roof_hip_mB"],
                "right": "ci_roof_hip_r",
            },
            {"part": "ci_chimney_hearth_2x2", "x": 5, "y": 0},
            {"part": "ci_dormer_terracotta_2x2", "x": 7, "y": 0},
            {
                "macro": "wall_span",
                "x": 4, "y": 3, "w": 6,
                "left": "ci_wall_plaster2f_l",
                "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
                "right": "ci_wall_plaster2f_r",
            },
            {"part": "ci_win_green_shutter_2w", "x": 5, "y": 3},
            {"part": "ci_win_green_flowerbox_2w", "x": 7, "y": 3},
            {
                "macro": "band_span",
                "x": 4, "y": 5, "w": 6,
                "left": "nr_band_oak_l",
                "mids": ["nr_band_oak_m"],
                "right": "nr_band_oak_r",
            },
            {"part": "c39_addon_awning_emerald_2x1", "x": 4, "y": 5},
            {
                "macro": "wall_span",
                "x": 4, "y": 6, "w": 6,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "c02_sign_grocer_1x1", "x": 4, "y": 6},
            {"part": "addon_lantern_lit", "x": 5, "y": 6},
            {"part": "cavity_double_2x2", "x": 6, "y": 6},
            {"part": "ci_win_green_1w", "x": 8, "y": 6},
            {"part": "c01_addon_water_barrel_1x2", "x": 9, "y": 6},
            {"part": "c60_addon_pumpkin_harvest_stand_2x1", "x": 4, "y": 7},
        ],
        "doorEvents": [_double_barn_door(6, 6)],
    })

    # =========================================================================
    # 14. `c60_dovecote_pigeon_loft_farmstead` — 비둘기 탑 다락 시골 농원 (10x8, large)
    #     Dovecote & Pigeon-Loft Farmstead: Forward Left 4w 2F Whitewashed
    #     Dovecote Tower (`x=0..3, y=0..7`, baseline `y=7`) crowned with
    #     `c38_roof_dovecote_dormer_2x2` + Recessed Right 6w Sunny Farmstead
    #     Cottage (`x=4..9`, baseline `y=6`) with stone wellhead & chicken hutch!
    # =========================================================================
    buildings.append({
        "id": "c60_dovecote_pigeon_loft_farmstead",
        "name": "비둘기 탑 다락 시골 농원",
        "enName": "Dovecote & Pigeon-Loft Farmstead",
        "description": "하얀 비둘기들이 둥지를 튼 도브코트 망루 탑이 좌측 전방에 솟아 있고, 1칸 뒤로 물러선 아늑한 농가 본채 앞마당에 이끼 낀 돌우물과 목조 닭장이 평화롭게 놓인 전서구·가금류 시골 농원.",
        "cat": "town",
        "interior": ["house", "stable"],
        "tags": _tags(
            "비둘기집", "비둘기탑", "도브코트", "전서구", "시골농원", "돌우물", "닭장농가",
            "dovecote", "pigeon-loft", "columbarium-tower", "farmstead", "country-house",
        ),
        "width": 10,
        "height": 8,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 3, "y": 3},
            {"part": "bg_wall_slate1f_mA", "x": 3, "y": 5},

            # Recessed Right 6w Farmstead Cottage (`x=4..9, y=1..6`, baseline `y=6` — 1 tile north!)
            *_flat_parapet_deck(4, 1, 6, 2, plaster_slabs, terracotta_parapet=True, west_parapet=False, south_parapet=False),
            {"part": "c01_chimney_brick_cottage_1x2", "x": 5, "y": 0},
            {"part": "c28_roof_pigeon_coop_2x2", "x": 7, "y": 1},
            *_terra_eave_span(4, 4, 6),
            {
                "macro": "wall_span",
                "x": 4, "y": 5, "w": 6,
                "left": "ci_wall_plaster1f_mA",
                "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
            {"part": "ci_win_green_flowerbox_2w", "x": 6, "y": 5},
            {"part": "c28_sign_adventurer_crest_1x1", "x": 8, "y": 5},
            # Sunny south farmyard (`x=4..9, y=7`) with unobstructed stone wellhead & chicken-coop hutch!
            *_patio_tiles(4, 7, 6, 1),
            {"part": "c38_addon_stone_wellhead_2x2", "x": 4, "y": 6},
            {"part": "c60_addon_chicken_coop_hutch_2x2", "x": 8, "y": 6},

            # Forward Left 4w 2-Story Whitewashed Dovecote Tower (`x=0..3, y=0..7`, baseline `y=7`)
            {"part": "ci_roof_hip_l", "x": 0, "y": 0},
            {"part": "ci_roof_hip_r", "x": 2, "y": 0},
            {"part": "c38_roof_dovecote_dormer_2x2", "x": 1, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 4,
                "left": "ci_wall_plaster2f_l",
                "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
                "right": "ci_wall_plaster2f_r",
            },
            {"part": "c01_win_round_attic_1w", "x": 1, "y": 3},
            {"part": "c01_sign_home_wreath_1x1", "x": 2, "y": 3},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 4,
                "left": "ge_band_stone_l",
                "mids": ["ge_band_stone_m"],
                "right": "ge_band_stone_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 4,
                "left": "ge_wall_plinth_l",
                "mids": ["ge_wall_plinth_m"],
                "right": "ge_wall_plinth_r",
            },
            {"part": "addon_lantern_lit", "x": 0, "y": 6},
            {"part": "cavity_arch_2x2", "x": 1, "y": 6},
            {"part": "c07_sign_post_horn_1x1", "x": 3, "y": 6},
        ],
        "doorEvents": [_arch_iron_door(1, 6)],
    })

    # =========================================================================
    # 15. `c60_grain_drying_flatroof_barn` — 평지붕 곡물 건조 테라스 헛간 (11x8, large)
    #     Village Grain-Drying Flat-Roof Barn (`026` Flagship Lineage!):
    #     Forward Left 7w Stone-Parapet Flat-Roof Granary (`x=0..6, y=1..7`)
    #     with twin grain-drying mats & grounded roof ladder + Stepped Rear-Right
    #     Taller Winnowing Loft (`x=7..10, y=0..6`) fronted by hay-cart shelter!
    # =========================================================================
    buildings.append({
        "id": "c60_grain_drying_flatroof_barn",
        "name": "평지붕 곡물 건조 테라스 헛간",
        "enName": "Village Grain-Drying Flat-Roof Barn",
        "description": "햇볕 좋은 넓은 석재 난간 평지붕 위에 황금 낟알 건조 멍석 두 벌과 옥상 사다리·출입 해치가 정돈된 026 양식 단차 곡물 헛간으로, 우측 상부 풍구 다락방 앞에 건초 수레 차양이 자리한다.",
        "cat": "town",
        "interior": ["warehouse", "mill"],
        "tags": _tags(
            "평지붕헛간", "곡물건조장", "건조테라스", "타작헛간", "026양식", "단차헛간",
            "flatroof-barn", "grain-drying", "threshing-barn", "stepped-mass", "granary-terrace",
        ),
        "width": 11,
        "height": 8,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 6, "y": 3},
            {"part": "bg_wall_slate1f_mA", "x": 6, "y": 5},

            # Stepped Rear-Right 4w Taller Winnowing Loft (`x=7..10, y=0..6`, baseline `y=6` — 1 tile north & 1 tile taller!)
            *_flat_parapet_deck(7, 0, 4, 2, stone_slabs, west_parapet=True, east_parapet=True),
            {"part": "c12_roof_cargo_hoist_2x2", "x": 8, "y": 0},
            {
                "macro": "wall_span",
                "x": 7, "y": 3, "w": 4,
                "left": "nr_wall_plank2f_l",
                "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
                "right": "nr_wall_plank2f_r",
            },
            {"part": "tc_win_shutter_louver_2w", "x": 8, "y": 3},
            {
                "macro": "wall_span",
                "x": 7, "y": 5, "w": 4,
                "left": "ge_wall_stone_mA",
                "mids": ["ge_wall_stone_mB", "ge_wall_stone_mA"],
                "right": "ge_wall_stone_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 5},
            *_patio_tiles(7, 7, 4, 1),
            {"part": "c60_addon_hay_cart_shelter_3x2", "x": 7, "y": 6},
            {"part": "c01_addon_water_barrel_1x2", "x": 10, "y": 5},

            # Forward Left 7w `026` Stone-Parapet Grain-Drying Flat-Roof Barn (`x=0..6, y=1..7`, baseline `y=7`)
            *_flat_parapet_deck(0, 1, 7, 2, stone_slabs),
            {"part": "c22_roof_grain_drying_2x1", "x": 1, "y": 2},
            {"part": "c22_roof_grain_drying_2x1", "x": 3, "y": 2},
            {"part": "c11_roof_hatch_1x1", "x": 5, "y": 2},
            *_slate_eave_span(0, 4, 7),
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 7,
                "left": "ge_wall_stone_l",
                "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"],
                "right": "ge_wall_stone_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 7,
                "left": "ge_wall_plinth_l",
                "mids": ["ge_wall_plinth_m"],
                "right": "ge_wall_plinth_r",
            },
            # Grounded wooden roof-access ladder (`y=4..7` -> lands squarely on ground row `y=7`!)
            {"part": "ci_addon_roof_ladder_1x4", "x": 0, "y": 4},
            {"part": "tc_win_casement_lit_1w", "x": 1, "y": 5},
            {"part": "addon_lantern_lit", "x": 2, "y": 6},
            {"part": "cavity_double_2x2", "x": 3, "y": 6},
            {"part": "c04_addon_grain_sacks_2x1", "x": 5, "y": 7},
        ],
        "doorEvents": [_double_barn_door(3, 6)],
    })

    # =========================================================================
    # 16. `c60_stone_smokehouse_curing_barn` — 석조 훈제장·햄 숙성 헛간 (9x7, medium)
    #     Stone Smokehouse & Ham-Curing Barn: Forward Left 4w Heavy Cobble &
    #     Twin-Chimney Smokehouse (`x=0..3, y=0..6`, baseline `y=6`) + Recessed
    #     Right 5w Timber Salt-Curing & Hickory-Log Barn (`x=4..8`, baseline `y=5`)!
    # =========================================================================
    buildings.append({
        "id": "c60_stone_smokehouse_curing_barn",
        "name": "석조 훈제장·햄 숙성 헛간",
        "enName": "Stone Smokehouse & Ham-Curing Barn",
        "description": "구수한 참나무 연기를 피워 올리는 쌍굴뚝 두꺼운 강돌 훈제 가마동 왼편과, 장작 헛간·염장 소금통이 갖춰진 우측 단차 햄·베이컨 숙성 창고가 맞물린 시골 육가공 훈제장.",
        "cat": "town",
        "interior": ["workshop", "storeroom"],
        "tags": _tags(
            "훈제장", "석조훈제소", "햄숙성고", "베이컨", "육가공", "염장창고", "정육공방",
            "smokehouse", "curing-barn", "ham-curing", "charcuterie", "butcher-barn",
        ),
        "width": 9,
        "height": 7,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 3, "y": 4},

            # Recessed Right 5w Timber Salt-Curing & Hickory-Woodshed Barn (`x=4..8, y=1..5`, baseline `y=5`)
            *_flat_parapet_deck(4, 1, 5, 1, shingle_slabs, west_parapet=False, east_parapet=True, south_parapet=False),
            {"part": "c15_roof_steam_vent_1x2", "x": 6, "y": 0},
            *_alpine_eave_span(4, 3, 5),
            {
                "macro": "wall_span",
                "x": 4, "y": 4, "w": 5,
                "left": "wt_wall_clap2f_mA",
                "mids": ["wt_wall_clap2f_mB", "wt_wall_clap2f_mA"],
                "right": "wt_wall_clap2f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 2},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
            {"part": "wt_win_net_shutter_2w", "x": 6, "y": 4},
            *_patio_tiles(4, 6, 5, 1),
            {"part": "c43_addon_woodshed_leanto_2x2", "x": 4, "y": 5},
            {"part": "c18_addon_salt_barrels_2x1", "x": 6, "y": 6},

            # Forward Left 4w Heavy Brick-and-Cobble Smokehouse Kiln (`x=0..3, y=0..6`, baseline `y=6`)
            *_flat_parapet_deck(0, 1, 4, 2, stone_slabs),
            {"part": "c04_chimney_smokestack_2x2", "x": 0, "y": 0},
            {"part": "wt_chimney_stone_2x2", "x": 2, "y": 0},
            {
                "macro": "band_span",
                "x": 0, "y": 4, "w": 4,
                "left": "bg_band_l",
                "mids": ["bg_band_m"],
                "right": "bg_band_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 4,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "c29_sign_butcher_cleaver_1x1", "x": 0, "y": 5},
            {"part": "cavity_arch_2x2", "x": 1, "y": 5},
            {"part": "c46_sign_roast_hearth_1x1", "x": 3, "y": 5},
        ],
        "doorEvents": [_arch_iron_door(1, 5)],
    })

    # =========================================================================
    # 17. `c60_timber_pigsty_root_cellar` — 참나무 돼지우리·반지하 구근 저장고 (10x7, medium)
    #     Timber Pigsty & Root-Cellar Farm: Forward Left 5w Rustic Timber &
    #     Cobble Cottage (`x=0..4`, baseline `y=6`) with pumpkin/turnip stand +
    #     Recessed Right 5w Turf-Roof Root-Cellar & Open Pigsty Pen (`x=5..9`)!
    # =========================================================================
    buildings.append({
        "id": "c60_timber_pigsty_root_cellar",
        "name": "참나무 돼지우리·반지하 구근 저장고",
        "enName": "Timber Pigsty & Root-Cellar Farm",
        "description": "통나무 굴뚝과 호박·순무 수확 상자가 놓인 소박한 목조 농가 오른편에, 서늘한 풀지붕 반지하 구근 저장고 해치와 참나무 돼지우리·여물통·목책 대문이 단차로 자리한 양돈·뿌리채소 농장.",
        "cat": "town",
        "interior": ["stable", "storeroom"],
        "tags": _tags(
            "돼지우리", "양돈장", "구근저장고", "감자창고", "반지하저장고", "축사농가",
            "pigsty", "root-cellar", "hog-pen", "turnip-cellar", "swine-farm",
        ),
        "width": 10,
        "height": 7,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 4, "y": 4},

            # Recessed Right 5w Earth-Sheltered Turf Root-Cellar & Pigsty (`x=5..9, y=1..5`, baseline `y=5`)
            *_flat_parapet_deck(5, 1, 5, 1, turf_slabs, west_parapet=False, east_parapet=True, south_parapet=False),
            *_turf_log_eave_span(5, 3, 5),
            {
                "macro": "wall_span",
                "x": 5, "y": 4, "w": 5,
                "left": "mc_wall_field1f_mA",
                "mids": ["mc_wall_field1f_mB", "tg_wall_farm1f_mA", "tg_wall_farm1f_mB"],
                "right": "tg_wall_farm1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
            {"part": "mc_win_cellar_grate_1w", "x": 5, "y": 4},
            {"part": "c10_addon_open_stall_bay_3x2", "x": 7, "y": 4},
            # Root-cellar storm hatch + fenced pigsty feeding yard (`x=5..9, y=6`)!
            *_patio_tiles(5, 6, 5, 1),
            {"part": "c37_addon_cellar_hatch_2x1", "x": 5, "y": 6},
            {"part": "c10_addon_water_trough_2x1", "x": 7, "y": 6},

            # Forward Left 5w Rustic Timber & Cobble Farmstead (`x=0..4, y=0..6`, baseline `y=6`)
            {
                "macro": "ridge_span",
                "x": 0, "y": 1, "w": 5,
                "left": "wt_roof_l",
                "mids": ["wt_roof_mA"],
                "right": "wt_roof_r",
            },
            {"part": "c43_chimney_rustic_log_1x2", "x": 1, "y": 0},
            {
                "macro": "band_span",
                "x": 0, "y": 4, "w": 5,
                "left": "wt_band_l",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
            {"part": "c43_hood_carved_log_2x1", "x": 1, "y": 4},
            {
                "macro": "wall_span",
                "x": 0, "y": 5, "w": 5,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "addon_lantern_lit", "x": 0, "y": 5},
            {"part": "cavity_single_1x2", "x": 1, "y": 5},
            {"part": "tc_win_casement_lit_1w", "x": 2, "y": 5},
            {"part": "c02_sign_grocer_1x1", "x": 3, "y": 5},
            {"part": "c60_addon_pumpkin_harvest_stand_2x1", "x": 3, "y": 6},
        ],
        "doorEvents": [_single_oak_door(1, 5)],
    })

    # =========================================================================
    # 18. `c60_country_wheelwright_plow_barn` — 시골 수레바퀴·쟁기 제작 헛간 (11x8, large)
    #     Country Wheelwright & Plow Barn: `038` Asymmetric Craft Barn! Forward
    #     Left 7w 2F Timber & Stone Wheelwright Barn (`x=0..6`, baseline `y=7`)
    #     with spoked wheel rack, forge/smithy sign & pulley loft + Recessed
    #     Right 4w Cart-Repair Shed (`x=7..10`) with `c60_addon_hay_cart_shelter_3x2`!
    # =========================================================================
    buildings.append({
        "id": "c60_country_wheelwright_plow_barn",
        "name": "시골 수레바퀴·쟁기 제작 헛간",
        "enName": "Country Wheelwright & Plow Barn",
        "description": "살대 수레바퀴 거치대와 무쇠 테 장식·다락 인양문이 갖춰진 2층 목조 수레·쟁기 제작 공방 본채 오른편에, 수리 중인 농장 건초 수레가 들어선 개방형 수레 차양과 목재 더미가 결합된 농기구 공방 헛간.",
        "cat": "town",
        "interior": ["workshop", "warehouse"],
        "tags": _tags(
            "수레바퀴공방", "쟁기공방", "농기구수리", "마차수리소", "목공헛간", "시골대장간",
            "wheelwright", "plow-barn", "wainwright", "cart-maker", "farm-workshop",
        ),
        "width": 11,
        "height": 8,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 6, "y": 3},
            {"part": "bg_wall_slate1f_mA", "x": 6, "y": 5},

            # Recessed Right 4w Open Cart-Repair Annex (`x=7..10, y=2..6`, baseline `y=6` — 1 tile north!)
            *_flat_parapet_deck(7, 2, 4, 1, timber_slabs, west_parapet=False, east_parapet=True, south_parapet=False),
            *_alpine_eave_span(7, 4, 4),
            {
                "macro": "wall_span",
                "x": 7, "y": 5, "w": 4,
                "left": "wt_wall_cobble1f_mA",
                "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 5},
            {"part": "wt_win_porthole_1w", "x": 8, "y": 5},
            {"part": "c01_addon_water_barrel_1x2", "x": 10, "y": 5},
            *_patio_tiles(7, 7, 4, 1),
            {"part": "c60_addon_hay_cart_shelter_3x2", "x": 7, "y": 6},

            # Forward Left 7w 2-Story Weathered-Timber Wheelwright & Plow Barn (`x=0..6, y=0..7`, baseline `y=7`)
            {
                "macro": "ridge_span",
                "x": 0, "y": 0, "w": 7,
                "left": "wt_roof_l",
                "mids": ["wt_roof_mA", "wt_roof_mB", "wt_roof_mA"],
                "right": "wt_roof_r",
            },
            {"part": "wt_chimney_stone_2x2", "x": 1, "y": 0},
            {"part": "ci_crown_weathervane_2x2", "x": 4, "y": 0},
            {
                "macro": "wall_span",
                "x": 0, "y": 3, "w": 7,
                "left": "wt_wall_clap2f_l",
                "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
                "right": "wt_wall_clap2f_r",
            },
            {"part": "wt_win_timber_lit_2w", "x": 1, "y": 3},
            {"part": "c38_win_hayloft_hoist_2x2", "x": 4, "y": 3},
            {
                "macro": "band_span",
                "x": 0, "y": 5, "w": 7,
                "left": "wt_band_l",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
            {
                "macro": "wall_span",
                "x": 0, "y": 6, "w": 7,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_r",
            },
            {"part": "c47_addon_wheel_rack_2x2", "x": 0, "y": 6},
            {"part": "c04_sign_smithy_1x1", "x": 2, "y": 6},
            {"part": "cavity_double_2x2", "x": 3, "y": 6},
            {"part": "c16_addon_wagon_wheel_2x1", "x": 5, "y": 7},
        ],
        "doorEvents": [_double_barn_door(3, 6)],
    })

    # =========================================================================
    # 19. `c60_squire_courtyard_manor_farm` — 시골 지주의 U자 중정 장원 농가 (14x10, large)
    #     U-Courtyard Squire's Manor Farm (`050` U-Courtyard Lineage!):
    #     Recessed Central 6w 2F Half-Timber Terracotta-Gable Manor (`x=4..9`,
    #     baseline `y=7`) + Two +2-Tile Forward Flanking Farm Wings (`x=0..3`
    #     Poultry/Granary Wing & `x=10..13` Stable/Harvest Wing, baseline `y=9`)!
    # =========================================================================
    buildings.append({
        "id": "c60_squire_courtyard_manor_farm",
        "name": "시골 지주의 U자 중정 장원 농가",
        "enName": "U-Courtyard Squire's Manor Farm",
        "description": "붉은 환기탑과 포도넝쿨 파골라를 갖춘 2층 반목조 지주 본관 양옆으로 가금류·곡창 익랑과 마방 익랑이 2칸 남쪽으로 전진해 포석 중정을 감싸고, 중정에 돌우물과 가을 호박 수확대가 놓인 14×10 장원 농가.",
        "cat": "town",
        "interior": ["house", "storeroom"],
        "tags": _tags(
            "장원농가", "지주저택", "U자중정", "시골영주", "중정농원", "대농가",
            "squire-manor", "courtyard-farm", "manor-farm", "u-courtyard", "gentry-estate",
        ),
        "width": 14,
        "height": 10,
        "stamps": [
            # Recessed Central 6w 2-Story Half-Timber & Stone Squire's Hall (`x=4..9, y=0..7`, baseline `y=7`)
            {
                "macro": "ridge_span",
                "x": 4, "y": 0, "w": 6,
                "left": "tc_roof_hip_l",
                "mids": ["tc_roof_hip_mA", "tc_roof_hip_mB"],
                "right": "tc_roof_hip_r",
            },
            {"part": "c60_crown_red_barn_cupola_2x2", "x": 6, "y": 0},
            {
                "macro": "wall_span",
                "x": 4, "y": 3, "w": 6,
                "left": "tc_wall_timber2f_l",
                "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
                "right": "tc_wall_timber2f_r",
            },
            {"part": "tc_win_twin_post_lit_2w", "x": 4, "y": 3},
            {"part": "tc_win_oriel_bay_2w", "x": 6, "y": 3},
            {"part": "tc_win_twin_post_lit_2w", "x": 8, "y": 3},
            {
                "macro": "band_span",
                "x": 4, "y": 5, "w": 6,
                "left": "tc_band_oak_l",
                "mids": ["tc_band_oak_m"],
                "right": "tc_band_oak_r",
            },
            {"part": "c38_addon_vine_pergola_3x1", "x": 5, "y": 5},
            {
                "macro": "wall_span",
                "x": 4, "y": 6, "w": 6,
                "left": "tc_wall_stone1f_l",
                "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
                "right": "tc_wall_stone1f_r",
            },
            {"part": "addon_lantern_lit", "x": 5, "y": 6},
            {"part": "cavity_arch_2x2", "x": 6, "y": 6},
            {"part": "addon_lantern_lit", "x": 8, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 5},

            # Sunny U-Courtyard (`x=4..9, y=8..9`, keeping `x=6..7, y=8..9` clear walkable avenue to manor door!)
            *_patio_tiles(4, 8, 6, 2),
            {"part": "c43_addon_cobble_wellhead_2x2", "x": 4, "y": 8},
            {"part": "c60_addon_pumpkin_harvest_stand_2x1", "x": 8, "y": 9},

            # Forward Left 4w +2-Tile South Granary & Poultry Wing (`x=0..3, y=4..9`, baseline `y=9`)
            *_flat_parapet_deck(0, 4, 4, 2, plaster_slabs, terracotta_parapet=True),
            {"part": "c01_chimney_brick_cottage_1x2", "x": 1, "y": 3},
            *_terra_eave_span(0, 7, 4),
            {
                "macro": "wall_span",
                "x": 0, "y": 8, "w": 4,
                "left": "tc_wall_stone1f_l",
                "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
                "right": "tc_wall_stone1f_r",
            },
            {"part": "tc_win_flowerbox_lit_2w", "x": 0, "y": 8},
            {"part": "c60_addon_chicken_coop_hutch_2x2", "x": 2, "y": 8},

            # Forward Right 4w +2-Tile South Stable & Tack Wing (`x=10..13, y=4..9`, baseline `y=9`)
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
        ],
        "doorEvents": [_arch_iron_door(6, 6)],
    })

    # =========================================================================
    # 20. `c60_grand_harvest_estate_complex` — 대수확제 종합 영농 대농장 단지 (16x10, xlarge)
    #     Grand Harvest-Estate Agricultural Complex (`16×10`, area=160 `xlarge`!):
    #     4-Mass Stepped Agricultural Crown Jewel:
    #     - Mass A (`x=0..2`, baseline `y=9`): Forward Cylindrical Stone Grain Silo!
    #     - Mass B (`x=3..9`, baseline `y=8`): 2F Grand Tithe Barn with Red Cupola,
    #       Dovecote Dormer, Hayloft Hoist, Grapevine Pergola, Pumpkin & Orchard Stands!
    #     - Mass C (`x=10..12`, baseline `y=7`): Stepped `026` Grain-Drying Terrace &
    #       Cider/Grape Screw-Press Vat Courtyard!
    #     - Mass D (`x=13..15`, baseline `y=9`): Forward Wagon Wing & Hay-Cart Shelter!
    # =========================================================================
    buildings.append({
        "id": "c60_grand_harvest_estate_complex",
        "name": "대수확제 종합 영농 대농장 단지",
        "enName": "Grand Harvest-Estate Agricultural Complex",
        "description": "원통 석조 사일로, 붉은 환기탑·비둘기 도머·건초 도르래·포도 파골라를 갖춘 2층 대십일조 본관 헛간, 평지붕 곡물 건조 테라스와 사과주 압착 마당, 건초 수레 차양 익랑까지 4개의 단차 매스가 웅장하게 결합된 16×10 종합 영농 대농장.",
        "cat": "town",
        "interior": ["warehouse", "mill", "brewery"],
        "tags": _tags(
            "대농장", "종합농원", "대수확제", "영농단지", "십일조헛간", "초대형농장", "플래그십농원",
            "grand-estate", "agricultural-complex", "tithe-barn", "harvest-estate", "flagship-farm",
        ),
        "width": 16,
        "height": 10,
        "stamps": [
            {"part": "bg_wall_slate1f_mA", "x": 2, "y": 5},
            {"part": "bg_wall_slate1f_mA", "x": 2, "y": 7},
            {"part": "bg_wall_slate1f_mA", "x": 9, "y": 4},
            {"part": "bg_wall_slate1f_mA", "x": 9, "y": 6},
            {"part": "bg_wall_slate1f_mA", "x": 13, "y": 5},
            {"part": "bg_wall_slate1f_mA", "x": 13, "y": 6},

            # Mass C (Deepest Recessed `x=10..12, y=2..7`, baseline `y=7` — 2 tiles north!):
            # `026` Shingle-Deck Grain-Drying Terrace + Cider/Wine Screw-Press Courtyard (`y=8..9`)
            *_flat_parapet_deck(10, 2, 3, 2, shingle_slabs, west_parapet=False, east_parapet=False, south_parapet=False),
            {"part": "c22_roof_grain_drying_2x1", "x": 10, "y": 3},
            *_alpine_eave_span(10, 5, 3),
            {
                "macro": "wall_span",
                "x": 10, "y": 6, "w": 3,
                "left": "ge_wall_stone_mA",
                "mids": ["ge_wall_stone_mB"],
                "right": "ge_wall_stone_mA",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 12, "y": 5},
            *_patio_tiles(10, 8, 3, 2),
            {"part": "c60_addon_cider_press_vat_2x2", "x": 10, "y": 8},

            # Mass B (Center-West 2-Story Grand Harvest Tithe Barn `x=2..9`, visible `x=3..9`, baseline `y=8`)
            {
                "macro": "ridge_span",
                "x": 2, "y": 1, "w": 8,
                "left": "wt_roof_l",
                "mids": ["wt_roof_mA", "wt_roof_mB", "wt_roof_mA", "wt_roof_mB"],
                "right": "wt_roof_r",
            },
            {"part": "c60_crown_red_barn_cupola_2x2", "x": 4, "y": 0},
            {"part": "c38_roof_dovecote_dormer_2x2", "x": 7, "y": 1},
            {
                "macro": "wall_span",
                "x": 2, "y": 4, "w": 8,
                "left": "tc_wall_timber2f_l",
                "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
                "right": "tc_wall_timber2f_r",
            },
            {"part": "tc_win_twin_post_lit_2w", "x": 3, "y": 4},
            {"part": "c38_win_hayloft_hoist_2x2", "x": 5, "y": 4},
            {"part": "tc_win_twin_post_lit_2w", "x": 7, "y": 4},
            {
                "macro": "band_span",
                "x": 2, "y": 6, "w": 8,
                "left": "wt_band_l",
                "mids": ["wt_band_m"],
                "right": "wt_band_r",
            },
            {"part": "c38_addon_vine_pergola_3x1", "x": 5, "y": 6},
            {
                "macro": "wall_span",
                "x": 2, "y": 7, "w": 8,
                "left": "ge_wall_plinth_l",
                "mids": ["ge_wall_plinth_m"],
                "right": "ge_wall_plinth_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 7},
            {"part": "addon_lantern_lit", "x": 4, "y": 7},
            {"part": "cavity_double_2x2", "x": 5, "y": 7},
            {"part": "addon_lantern_lit", "x": 7, "y": 7},
            {"part": "c07_sign_guild_crest_1x1", "x": 8, "y": 7},
            # Harvest festival forecourt (`x=3..9, y=9`, keeping `x=5..6, y=9` open walk to Tithe Barn door!)
            *_patio_tiles(3, 9, 7, 1),
            {"part": "c60_addon_pumpkin_harvest_stand_2x1", "x": 3, "y": 9},
            {"part": "c38_addon_orchard_stand_2x1", "x": 7, "y": 9},

            # Mass A (Far-West +1-Forward Cylindrical Stone Grain Silo `x=0..2, y=2..9`, baseline `y=9`)
            {"part": "c38_silo_stone_top_3x3", "x": 0, "y": 2},
            {"part": "c38_silo_stone_body_3x5", "x": 0, "y": 5},

            # Mass D (Far-East +2-Forward Shingle Wagon Wing & Hay-Cart Shelter `x=13..15, y=4..9`, baseline `y=9`)
            *_flat_parapet_deck(13, 4, 3, 2, shingle_slabs),
            *_alpine_eave_span(13, 7, 3),
            {
                "macro": "wall_span",
                "x": 13, "y": 8, "w": 3,
                "left": "tg_wall_farm1f_l",
                "mids": ["tg_wall_farm1f_mA"],
                "right": "tg_wall_farm1f_r",
            },
            {"part": "c60_addon_hay_cart_shelter_3x2", "x": 13, "y": 8},
        ],
        "doorEvents": [_double_barn_door(5, 7)],
    })

    # Strict contract & schema assertions
    assert len(buildings) == 20, f"Expected 20 buildings, got {len(buildings)}"
    seen_ids: set[str] = set()
    for b in buildings:
        bid = b["id"]
        assert bid.startswith("c60_") and bid not in seen_ids, f"Invalid/duplicate id: {bid}"
        seen_ids.add(bid)
        assert b["cat"] == "town", f"{bid}: cat must be 'town'"
        ints = set(b["interior"])
        assert ints and ints.issubset(ALLOWED_INTERIORS), f"{bid}: invalid interior {b['interior']}"

    return buildings


def main() -> None:
    new_parts = author_c60_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_20_rural_farms_mills()
    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=3,  # 04. Timber Windmill & Miller's Cottage
    )
    print(
        f"[{PACK_SLUG}] OK: newParts={len(new_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}"
    )
    for idx, b in enumerate(pack_doc["buildings"], start=1):
        print(
            f"  {idx:02d}. {b['id']:36s} {b['width']:2d}x{b['height']:<2d} "
            f"tier={b['tier']:6s} dual={b['dualCells']:2d} diff={b['pixelDiff']}"
        )


if __name__ == "__main__":
    main()
