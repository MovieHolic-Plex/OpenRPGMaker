#!/usr/bin/env python3
"""Category 46 (`cat46_inns_taverns_cafes_20` — 여관·주점·비어가든·루프탑카페·호스텔 20종) Builder.

Part of the `beodeul_city` 1,000-type 2-Layer Modular Building Catalog (`building-gen-v2`).
Strictly enforces Spatial Depth Laws (`SD1`–`SD5`), the `#026` flat-roof & stepped-mass
benchmark, and Anti-Prosecutor Zero-Defect Rules:

- Authors 6 brand-new crisp 16px-grid hospitality signature parts (`c46_*`) locked to the
  91-color `beodeul-city.json` palette (`pv=0`, `av=0`, `#000000=0px`):
    1. `c46_addon_lantern_arch_2x2`    — Wrought-iron & carved-oak tavern lantern arch with hops garland
    2. `c46_addon_bistro_umbrella_2x2` — Outdoor café striped umbrella, round marble bistro table & chairs
    3. `c46_addon_cellar_kegs_2x2`     — Sloped stone wine-cellar bulkhead doors & stacked oak/burgundy kegs
    4. `c46_sign_roast_hearth_1x1`     — Hanging wrought-iron hearth fire & golden spit-roast boar tavern sign
    5. `c46_addon_veranda_lights_3x1`  — Seasoned-oak veranda balustrade railing with warm festival string lights
    6. `c46_roof_barrel_pergola_3x2`   — 3/4 oak rafter rooftop pergola shading tapped beer barrels & steins

- Assembles EXACTLY 20 genuinely diverse Inns, Taverns, Beer Gardens, Rooftop Cafes & Hostels
  spanning `6x9` & `7x7` cozy spots up to `15x11` flagship coaching inns (`cat: "town"` or `"harbour"`).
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
    verify_part_png,
)

OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100/cat46_inns_taverns_cafes_20"
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-color Beodeul City Palette Tokens (`beodeul-city.json`, zero #000000)
# =============================================================================
C_OUT_WARM = pal_color("#130d06")
C_OUT_DARK = pal_color("#1e150a")
C_NAVY_0 = pal_color("#071528")
C_NAVY_1 = pal_color("#201e45")
C_SLATE_DK = pal_color("#212d42")
C_INDIGO = pal_color("#2e2b66")
C_BLUE_MD = pal_color("#524cb1")
C_BLUE_HI = pal_color("#5650b5")
C_GLASS_LT = pal_color("#cbc6e5")
C_WHITE = pal_color("#f7fdff")

C_IRON_0 = pal_color("#262729")
C_IRON_1 = pal_color("#37383c")
C_IRON_2 = pal_color("#4b4b52")
C_SLATE_2 = pal_color("#5a5b62")
C_GREY_MD = pal_color("#777579")
C_SLATE_LT = pal_color("#797a84")
C_ASHLAR_SHD = pal_color("#929391")
C_STONE_MD = pal_color("#a8aaa7")
C_ASHLAR_A = pal_color("#c4c6c3")
C_LIMESTONE = pal_color("#d9d2be")
C_CREAM = pal_color("#dee0dd")

C_SAND_DK = pal_color("#867972")
C_SAND_SHD = pal_color("#9a8c81")
C_SAND_MD = pal_color("#b1a094")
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
C_GRN_4 = pal_color("#7aa34b")
C_GRN_HI = pal_color("#8bb14e")

C_WINE_0 = pal_color("#341826")
C_WINE_1 = pal_color("#4d2338")
C_WINE_2 = pal_color("#5f2b45")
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

COMMON_CAT46_TAGS = [
    "building-gen",
    "modular-100",
    "layered-2l",
    "검수 통과",
    "버들항",
    "cat46_inns_taverns_cafes_20",
    "공간감",
    "beodeul",
    "hospitality",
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

    def to_overlay_image(self) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"Overlay cell ({tx},{ty}) is 100% opaque; must keep transparent pixels for 2-layer upper"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 6 SIGNATURE HOSPITALITY PARTS (`c46_*`)
# =============================================================================


def _paint_mini_lantern(cv: GridCanvas, cx: int, top_y: int) -> None:
    """Paint a glowing brass & amber tavern lantern (`4px` wide, `7px` tall)."""
    cv.px(cx, top_y, C_IRON_1)
    cv.hline(cx - 1, cx + 2, top_y + 1, C_BRZ_HI)
    cv.rect(cx - 1, top_y + 2, cx + 2, top_y + 4, C_GOLD)
    cv.rect(cx, top_y + 2, cx + 1, top_y + 3, C_WHITE)
    cv.px(cx + 1, top_y + 4, C_GOLD_SOFT)
    cv.hline(cx - 1, cx + 2, top_y + 5, C_IRON_1)
    cv.px(cx, top_y + 6, C_OUT_DARK)


def _make_addon_lantern_arch_2x2() -> Image.Image:
    """`c46_addon_lantern_arch_2x2`: Wrought-iron & oak glowing tavern lantern arch (`2x2`, overlay).

    Frames a `2x2` entrance or walkway cleanly: side pier brackets at `x=1..4` and `x=27..30`,
    overhead hops-and-oak arch spanning `y=1..10`, leaving `x=5..26, y=12..31` completely open
    so animated double/arch doors underneath are 100% unobstructed!
    """
    cv = GridCanvas(2, 2)  # 32x32

    # 1. Left & Right Carved-Oak & Iron Pier Jamb Brackets (`x=1..4` & `x=27..30`, `y=7..30`)
    for px0, is_left in ((1, True), (27, False)):
        cv.rect(px0, 8, px0 + 2, 27, C_WOOD_4)
        cv.vline(px0, 8, 27, C_OAK_SUN if is_left else C_WOOD_5)
        cv.vline(px0 + 2, 8, 27, C_WOOD_1)
        if not is_left:
            cv.vline(px0 + 3, 9, 29, C_OUT_DARK)
        # Molded dressed-stone pier plinth shoes (`y=27..30`)
        cv.rect(px0, 27, px0 + 3, 29, C_LIMESTONE if is_left else C_STONE_MD)
        cv.hline(px0, px0 + 3, 27, C_WHITE if is_left else C_CREAM)
        cv.hline(px0, px0 + 3, 30, C_IRON_0)

    # 2. Curved Wrought-Iron & Timber Arch Beam (`x=2..29, y=1..9`)
    for x in range(2, 30):
        dx = (x - 15.5) / 14.0
        ay = int(round(2.0 + 5.2 * (dx * dx)))
        cv.px(x, ay, C_GOLD_SOFT if x < 20 else C_OAK_SUN)
        cv.px(x, ay + 1, C_BRZ_HI)
        cv.px(x, ay + 2, C_WOOD_2)
        cv.px(x, ay + 3, C_IRON_0)
        # Lush hops & vine garland woven along arch top
        if 4 <= x <= 27 and x % 2 == 0:
            cv.px(x, max(1, ay - 1), C_GRN_HI if x % 4 == 0 else C_GRN_2)
            cv.px(x + 1, ay, C_GRN_0)
        if x in (8, 15, 23):
            cv.px(x, ay + 1, C_GOLD)  # golden hop cones

    # 3. Three Warm Glowing Hanging Tavern Lanterns: Center Apex + Left/Right Sconces
    _paint_mini_lantern(cv, 15, 5)
    _paint_mini_lantern(cv, 5, 11)
    _paint_mini_lantern(cv, 25, 11)
    # Iron scroll brackets holding side lanterns
    cv.hline(3, 6, 10, C_IRON_1)
    cv.hline(25, 28, 10, C_IRON_1)

    return cv.to_overlay_image()


def _make_addon_bistro_umbrella_2x2() -> Image.Image:
    """`c46_addon_bistro_umbrella_2x2`: Outdoor café striped umbrella, bistro table & chairs (`2x2`, overlay)."""
    cv = GridCanvas(2, 2)  # 32x32
    cx = 15.5

    # 1. Ground Contact Shadow (`y=29..30, x=3..29`)
    cv.hline(4, 28, 30, C_OUT_DARK)
    cv.hline(3, 29, 29, C_IRON_0)

    # 2. Left & Right Wrought-Iron Café Bistro Chairs (`x=2..7` & `x=24..29`, `y=19..29`)
    # Left chair
    cv.vline(2, 19, 28, C_IRON_1)
    cv.vline(3, 19, 24, C_OAK_SUN)
    cv.rect(3, 24, 7, 25, C_RED_HI)  # velvet seat cushion
    cv.hline(3, 7, 24, C_SAND_SUN)
    cv.vline(6, 26, 29, C_IRON_1)
    # Right chair
    cv.vline(29, 19, 28, C_IRON_0)
    cv.vline(28, 19, 24, C_WOOD_5)
    cv.rect(24, 24, 28, 25, C_RED_3)
    cv.hline(24, 28, 24, C_IVORY)
    cv.vline(25, 26, 29, C_IRON_1)

    # 3. Round Marble-Top Bistro Table & Pedestal (`x=9..22, y=19..29`)
    cv.vline(15, 23, 29, C_IRON_1)
    cv.vline(16, 23, 29, C_IRON_0)
    cv.hline(13, 18, 29, C_IRON_1)
    # Crisp 3/4 oval cream-marble tabletop (`y=19..22`) with brass rim
    cv.hline(11, 20, 19, C_WHITE)
    cv.rect(9, 20, 22, 21, C_PEARL)
    cv.hline(10, 21, 22, C_BRZ_HI)
    # Two porcelain coffee cups + golden croissant plate
    cv.px(11, 20, C_WHITE)
    cv.px(12, 20, C_WOOD_3)
    cv.px(19, 20, C_WHITE)
    cv.px(20, 20, C_TEAL_HI)
    cv.px(14, 21, C_GOLD)
    cv.px(15, 21, C_GOLD_SOFT)

    # 4. Seasoned-Oak Umbrella Pole (`x=15..16, y=13..20`)
    cv.vline(15, 13, 20, C_OAK_SUN)
    cv.vline(16, 13, 20, C_WOOD_2)

    # 5. Sunlit 3/4 Octagonal Burgundy-and-Ivory Striped Parasol Canopy (`x=2..29, y=2..14`)
    cy = 8.0
    rx, ry = 13.0, 5.6
    for y in range(2, 15):
        for x in range(2, 30):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d = dx * dx + dy * dy
            if d <= 1.0:
                ang = math.atan2(dy, dx)
                sector = int(math.floor((ang + math.pi) / (math.pi / 4.0))) % 2
                sun = (dx + dy) < 0.18
                if sector == 0:
                    col = C_RED_HI if sun else C_RED_2
                else:
                    col = C_WHITE if sun else C_PEARL
                if d > 0.84 and dy > 0.2:
                    col = C_GOLD if sector == 0 else C_SAND_LT
                cv.px(x, y, col)
    # Scalloped valance & brass apex finial
    for x in range(5, 27):
        if cv.arr[13, x, 3] == 255 or cv.arr[12, x, 3] == 255:
            cv.px(x, 14, C_RED_1 if x % 2 == 0 else C_WOOD_2)
    cv.px(15, 1, C_WHITE)
    cv.px(16, 1, C_GOLD)
    cv.hline(14, 17, 2, C_GOLD)

    return cv.to_overlay_image()


def _paint_oak_keg_3d(cv: GridCanvas, x0: int, y0: int, *, burgundy_head: bool = False) -> None:
    """Paint a crisp 3/4 horizontal oak/wine barrel (`9x7` px) with iron hoops & brass tap."""
    # Barrel body (`x0..x0+8, y0..y0+6`)
    for dy in range(7):
        ins = 1 if dy in (0, 6) else 0
        for dx in range(ins, 9 - ins):
            if dx in (2, 6):
                c = C_IRON_2 if dy < 3 else C_IRON_0
            elif dy == 0:
                c = C_GOLD_SOFT if dx < 5 else C_OAK_SUN
            elif dy <= 2:
                c = C_OAK_SUN if dx < 6 else C_BRZ_HI
            elif dy <= 4:
                c = C_BRZ_HI if dx < 6 else C_WOOD_4
            else:
                c = C_WOOD_3 if dx < 6 else C_WOOD_1
            cv.px(x0 + dx, y0 + dy, c)
    # Recessed 3/4 circular front barrel head (`x0..x0+2, y0+1..y0+5`)
    for hy in range(y0 + 1, y0 + 6):
        cv.px(x0 + 1, hy, C_WINE_2 if burgundy_head else C_WOOD_5)
        cv.px(x0, hy, C_OAK_SUN if hy <= y0 + 3 else C_WOOD_3)
    cv.px(x0 + 1, y0 + 3, C_GOLD)  # brass spigot bung!


def _make_addon_cellar_kegs_2x2() -> Image.Image:
    """`c46_addon_cellar_kegs_2x2`: Sloped stone cellar bulkhead entrance & stacked wine kegs (`2x2`, overlay)."""
    cv = GridCanvas(2, 2)  # 32x32

    # Ground contact shadows (`y=29..30`)
    cv.hline(2, 30, 30, C_OUT_DARK)
    cv.hline(2, 29, 29, C_IRON_0)

    # 1. Left Side (`x=2..17, y=10..29`): Sloped Stone Bulkhead Curb + Open Cellar Steps & Iron-Hinged Doors
    # Raised dressed-stone cellar curb (`x=2..17, y=12..29`)
    cv.rect(2, 12, 17, 28, C_STONE_MD)
    cv.hline(2, 17, 12, C_WHITE)
    cv.vline(2, 12, 28, C_CREAM)
    cv.vline(17, 13, 28, C_IRON_1)
    # Dark stone stair descent into glowing amber wine cellar (`x=5..14, y=14..27`)
    cv.rect(5, 14, 14, 27, C_OUT_WARM)
    for step_i, sy in enumerate((15, 18, 21, 24)):
        s_col = C_ASHLAR_A if step_i == 0 else (C_STONE_MD if step_i == 1 else (C_GREY_MD if step_i == 2 else C_IRON_2))
        cv.hline(5, 14, sy, s_col)
        cv.hline(5, 14, sy + 1, C_IRON_1)
    # Warm subterranean lantern glow rising from cellar bottom (`x=8..12, y=25..27`)
    cv.hline(8, 11, 26, C_AMBER)
    cv.hline(9, 10, 27, C_GOLD)
    # Angled open oak cellar leaf propped on left (`x=2..5, y=8..24`) with iron strap hinges
    for y in range(9, 25):
        cv.px(2, y, C_OAK_SUN)
        cv.px(3, y, C_BRZ_HI)
        cv.px(4, y, C_WOOD_3)
    cv.hline(2, 4, 12, C_IRON_1)
    cv.hline(2, 4, 20, C_IRON_1)

    # 2. Right Side (`x=18..30, y=12..29`): Timber Chock Trestle + Pyramid of 3 Oak & Burgundy Wine Kegs
    cv.rect(18, 27, 29, 28, C_WOOD_2)
    cv.hline(18, 29, 27, C_WOOD_5)
    # Bottom two kegs (`x=18..26` and `x=21..29`, `y=20..26`)
    _paint_oak_keg_3d(cv, 21, 20, burgundy_head=True)
    _paint_oak_keg_3d(cv, 17, 21, burgundy_head=False)
    # Top vintage reserve keg (`x=19..27, y=13..19`) + purple grape sprig on top (`y=10..12`)
    _paint_oak_keg_3d(cv, 19, 13, burgundy_head=True)
    cv.px(22, 11, C_GRN_HI)
    cv.px(23, 11, C_GRN_1)
    cv.px(23, 12, C_WINE_2)
    cv.px(24, 12, C_BLUE_MD)

    return cv.to_overlay_image()


def _make_sign_roast_hearth_1x1() -> Image.Image:
    """`c46_sign_roast_hearth_1x1`: Hanging wrought-iron hearth fire & golden roast-boar sign (`1x1`, overlay)."""
    cv = GridCanvas(1, 1)  # 16x16

    # 1. Wrought-iron wall bracket (`x=1..14, y=1..3`) + chains
    cv.vline(1, 1, 6, C_IRON_0)
    cv.vline(2, 2, 5, C_IRON_2)
    cv.hline(2, 13, 2, C_IRON_1)
    cv.hline(3, 12, 1, C_SLATE_2)
    cv.px(14, 2, C_GOLD)
    cv.px(5, 3, C_ASHLAR_SHD)
    cv.px(11, 3, C_ASHLAR_SHD)

    # 2. Shield-cut dark-burgundy & seasoned-oak tavern crest (`x=2..13, y=4..13`) + drop shadow (`y=14`)
    cv.hline(4, 13, 14, C_OUT_DARK)
    cv.vline(14, 5, 13, C_OUT_DARK)
    cv.rect(2, 4, 13, 12, C_WINE_0)
    cv.hline(3, 12, 13, C_WINE_0)
    # Beveled brass-and-oak border
    cv.hline(2, 13, 4, C_OAK_SUN)
    cv.vline(2, 5, 11, C_BRZ_HI)
    cv.vline(13, 5, 11, C_WOOD_3)
    cv.px(3, 12, C_BRZ_HI)
    cv.px(12, 12, C_WOOD_3)
    cv.hline(4, 11, 13, C_WOOD_2)

    # 3. Blazing Hearth Flames at Bottom (`x=4..11, y=10..12`) + Golden Spit-Roast Boar Silhouette (`y=6..9`)
    cv.hline(4, 11, 12, C_RUBY)
    for fx, fc in ((5, C_GOLD), (6, C_WHITE), (7, C_GOLD_SOFT), (8, C_GOLD), (9, C_WHITE), (10, C_AMBER)):
        cv.px(fx, 11, fc)
    cv.px(6, 10, C_GOLD)
    cv.px(9, 10, C_GOLD)
    # Iron spit rod (`y=8`) + golden-glazed roast boar with ivory tusk (`x=4..11, y=6..9`)
    cv.hline(3, 12, 8, C_ASHLAR_SHD)
    cv.rect(5, 6, 10, 8, C_BRZ_HI)
    cv.hline(6, 9, 6, C_GOLD_SOFT)
    cv.px(4, 7, C_OAK_SUN)  # snout
    cv.px(4, 6, C_WHITE)    # gleaming boar tusk!
    cv.px(5, 9, C_WOOD_5)
    cv.px(10, 9, C_WOOD_5)

    return cv.to_overlay_image()


def _make_addon_veranda_lights_3x1() -> Image.Image:
    """`c46_addon_veranda_lights_3x1`: Oak veranda railing with flower planters & string lights (`3x1`, overlay)."""
    cv = GridCanvas(3, 1)  # 48x16

    # 1. Overhead Warm Festival String-Light Garland Swags (`x=2..45, y=1..5`)
    for x in range(2, 46):
        seg = (x - 2) % 14
        sag = int(round(2.4 * math.sin((seg / 14.0) * math.pi)))
        wy = 1 + sag
        cv.px(x, wy, C_IRON_1)
        if seg in (3, 7, 11):
            cv.px(x, wy + 1, C_WHITE)
            cv.px(x, wy + 2, C_GOLD)
            if x + 1 < 46:
                cv.px(x + 1, wy + 1, C_GOLD_SOFT)

    # 2. Cantilevered 3/4 Seasoned-Oak Veranda Handrail (`y=7..8`) + Deck Ledge (`y=12..14`) + Corbels
    cv.hline(2, 45, 7, C_GOLD_SOFT)
    cv.hline(2, 45, 8, C_BRZ_HI)
    for nx in (2, 16, 31, 44):
        cv.rect(nx, 5, nx + 1, 12, C_OAK_SUN)
        cv.vline(nx + 1, 6, 12, C_WOOD_3)
        cv.px(nx, 5, C_GOLD)
    # Turned oak balusters (`y=9..11`) leaving open slots so warm window light shines through
    for bx in range(5, 44, 3):
        if bx not in (16, 17, 31, 32):
            cv.vline(bx, 9, 11, C_OAK_SUN)
            cv.vline(bx + 1, 9, 11, C_WOOD_2)

    # Lush herb & scarlet blossom boxes (`x=6..13` and `x=34..41`, `y=9..11`)
    for fx0 in (6, 34):
        cv.rect(fx0, 10, fx0 + 7, 11, C_TERRA_HI)
        for dx in range(8):
            cv.px(fx0 + dx, 9, C_GRN_HI if dx % 2 == 0 else C_GRN_1)
        cv.px(fx0 + 2, 8, C_RUBY)
        cv.px(fx0 + 5, 8, C_GOLD)

    # Heavy oak floor fascia (`y=12..13`) + cast shadow (`y=14..15`)
    cv.hline(2, 45, 12, C_OAK_SUN)
    cv.hline(2, 45, 13, C_WOOD_3)
    cv.hline(3, 45, 14, C_OUT_DARK)
    for kx in (4, 16, 31, 43):
        cv.rect(kx, 13, kx + 1, 15, C_WOOD_4)
        cv.px(kx, 13, C_BRZ_HI)

    return cv.to_overlay_image()


def _make_roof_barrel_pergola_3x2() -> Image.Image:
    """`c46_roof_barrel_pergola_3x2`: 3/4 oak rafter rooftop beer-barrel & steins pergola (`3x2`, overlay)."""
    cv = GridCanvas(3, 2)  # 48x32

    # 1. Slatted Seasoned-Oak Rooftop Deck (`x=4..43, y=19..29`) + Drop Shadow (`y=30`)
    cv.hline(5, 44, 30, C_IRON_0)
    cv.vline(44, 19, 30, C_IRON_0)
    for y in range(19, 30):
        col = C_OAK_SUN if y % 3 == 0 else (C_BRZ_HI if y % 3 == 1 else C_WOOD_4)
        cv.hline(4, 43, y, col)
    cv.hline(4, 43, 19, C_GOLD_SOFT)
    cv.hline(4, 43, 29, C_WOOD_2)
    # Rafter shadow stripes on deck
    cv.hline(6, 41, 22, C_WOOD_3)
    cv.hline(6, 41, 26, C_WOOD_3)

    # 2. Rear & Front Sturdy Oak Pergola Posts on Stone Shoes
    for px0 in (6, 23, 40):
        cv.vline(px0, 5, 19, C_BRZ_MD)
        cv.vline(px0 + 1, 5, 19, C_WOOD_2)
    for px0 in (5, 22, 40):
        cv.vline(px0, 9, 27, C_OAK_SUN)
        cv.vline(px0 + 1, 9, 27, C_WOOD_3)
        cv.rect(px0 - 1, 27, px0 + 2, 28, C_CREAM)

    # 3. Tapped Rooftop Beer Barrels on Left (`x=8..19, y=17..26`) + High Counter & Frothy Steins on Right (`x=26..38`)
    _paint_oak_keg_3d(cv, 8, 19, burgundy_head=False)
    _paint_oak_keg_3d(cv, 13, 16, burgundy_head=True)
    # High oak beer-tasting bar counter (`x=26..38, y=19..26`)
    cv.rect(26, 21, 38, 26, C_WOOD_3)
    cv.hline(25, 39, 19, C_GOLD_SOFT)
    cv.hline(25, 39, 20, C_OAK_SUN)
    cv.hline(26, 38, 26, C_WOOD_1)
    # Two frothy golden beer steins on rooftop bar (`x=28..30` & `x=34..36`, `y=16..19`)
    for mx in (28, 34):
        cv.rect(mx, 17, mx + 1, 19, C_GOLD)
        cv.hline(mx, mx + 1, 16, C_WHITE)
        cv.px(mx + 2, 18, C_OAK_SUN)

    # 4. Overhead 3/4 Oak Pergola Tie-Beams, Rafters & Golden Hops Vines (`x=2..45, y=2..11`)
    cv.hline(3, 44, 4, C_OAK_SUN)
    cv.hline(3, 44, 5, C_WOOD_3)
    for rx in range(4, 44, 4):
        cv.px(rx + 1, 3, C_GOLD_SOFT)
        cv.vline(rx + 1, 4, 6, C_OAK_SUN)
        cv.vline(rx, 7, 10, C_OAK_SUN)
        cv.vline(rx + 1, 7, 10, C_WOOD_2)
    cv.hline(2, 45, 9, C_GOLD_SOFT)
    cv.hline(2, 45, 10, C_BRZ_HI)
    cv.hline(3, 44, 11, C_WOOD_1)

    # Lush green hops vines & golden hop cones + hanging festival lanterns under beam
    for vx in range(6, 42):
        if vx % 3 != 0:
            cv.px(vx, 3 if vx % 2 == 0 else 4, C_GRN_HI if vx % 4 == 1 else C_GRN_2)
            cv.px(vx, 8, C_GRN_1 if vx % 2 == 0 else C_GRN_0)
        if vx in (10, 18, 28, 36):
            cv.px(vx, 9, C_GOLD)
            cv.px(vx, 10, C_GOLD_SOFT)
    # Two warm hanging lanterns under pergola bays (`x=14, 32`, `y=11..14`)
    for lx in (14, 32):
        cv.rect(lx, 11, lx + 1, 13, C_GOLD)
        cv.px(lx, 12, C_WHITE)
        cv.px(lx, 14, C_IRON_1)

    return cv.to_overlay_image()


def author_c46_parts() -> list[Path]:
    """Author and strictly validate all 6 `c46_*` signature hospitality parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, Image.Image, bool]] = [
        ("c46_addon_lantern_arch_2x2.png", _make_addon_lantern_arch_2x2(), False),
        ("c46_addon_bistro_umbrella_2x2.png", _make_addon_bistro_umbrella_2x2(), False),
        ("c46_addon_cellar_kegs_2x2.png", _make_addon_cellar_kegs_2x2(), False),
        ("c46_sign_roast_hearth_1x1.png", _make_sign_roast_hearth_1x1(), False),
        ("c46_addon_veranda_lights_3x1.png", _make_addon_veranda_lights_3x1(), False),
        ("c46_roof_barrel_pergola_3x2.png", _make_roof_barrel_pergola_3x2(), False),
    ]
    saved: list[Path] = []
    for fname, im, chk_dark in specs:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=chk_dark))
    return saved


# =============================================================================
# PART B — STRUCTURAL HELPERS (Enforcing >=24px Shaded 3/4 Flat-Roof Decks!)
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
    terracotta_parapet: bool = False,
    marble_parapet: bool = False,
    brick_parapet: bool = False,
) -> list[dict[str, Any]]:
    """Stamp a stone/marble/terracotta/brick parapet flat-roof volume.

    Always called with `deck_rows >= 2` so `>=24px` (`16px` full mid-row + `8px` above south parapet)
    of shaded 3/4 roof deck is cleanly visible behind the front parapet!
    """
    assert w >= 2 and deck_rows >= 2, f"Flat roof must have deck_rows>=2 (>=24px visible deck), got {deck_rows}"
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    if marble_parapet:
        n_mid, s_mid = "c19_parapet_marble_n", "c19_parapet_marble_s"
    elif terracotta_parapet:
        n_mid, s_mid = "c13_parapet_terracotta_n", "c13_parapet_terracotta_s"
    elif brick_parapet:
        n_mid, s_mid = "c25_brick_parapet_n", "c25_brick_parapet_s"
    else:
        n_mid, s_mid = "rd_parapet_north_m_1x1", "rd_parapet_south_m_1x1"

    stamps: list[dict[str, Any]] = [
        {"part": "rd_parapet_north_nw_1x1" if west_parapet else n_mid, "x": x0, "y": y_north},
        *[{"part": n_mid, "x": cx, "y": y_north} for cx in range(x0 + 1, x1)],
        {"part": "rd_parapet_north_ne_1x1" if east_parapet else n_mid, "x": x1, "y": y_north},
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
    stamps.append({"part": "rd_parapet_south_sw_1x1" if west_parapet else s_mid, "x": x0, "y": y_south})
    for cx in range(x0 + 1, x1):
        stamps.append({"part": s_mid, "x": cx, "y": y_south})
    stamps.append({"part": "rd_parapet_south_se_1x1" if east_parapet else s_mid, "x": x1, "y": y_south})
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


def _sandstone_cornice_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c41_sandstone_cornice_1x1", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _marble_eave_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c20_marble_eave_1x1", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _alpine_eave_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c31_alpine_eave_beam_m", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _mansard_crown(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slab_variants: list[str],
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
    left_cap: bool = True,
    right_cap: bool = True,
) -> list[dict[str, Any]]:
    """Flat-topped Mansard roof volume (`deck_rows >= 2` -> `>=24px` top deck + `2`-row steep zinc skirt)."""
    stamps = _flat_parapet_deck(
        x0, y_north, w, deck_rows, slab_variants, west_parapet=west_parapet, east_parapet=east_parapet
    )
    ey = y_north + deck_rows + 1
    for i in range(w):
        cx = x0 + i
        pid = (
            "c24_mansard_eave_l"
            if (i == 0 and left_cap)
            else ("c24_mansard_eave_r" if (i == w - 1 and right_cap) else "c24_mansard_eave_m")
        )
        stamps.append({"part": pid, "x": cx, "y": ey})
    return stamps


def _door_double(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x, "y": y, "w": 2, "h": 2,
        "cavity": "cavity_double_2x2",
        "doorClosed": "door_tavern_double_f0",
        "doorStrip": "door_tavern_double_strip",
    }


def _door_arch(x: int, y: int, *, cavity: str = "cavity_arch_2x2") -> dict[str, Any]:
    return {
        "x": x, "y": y, "w": 2, "h": 2,
        "cavity": cavity,
        "doorClosed": "door_arch_iron_f0",
        "doorStrip": "door_arch_iron_strip",
    }


def _door_single(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x, "y": y, "w": 1, "h": 2,
        "cavity": "cavity_single_1x2",
        "doorClosed": "door_oak_single_f0",
        "doorStrip": "door_oak_single_strip",
    }


def _tags(cat: str, style: str, interiors: list[str], *extra: str) -> list[str]:
    out = [
        *COMMON_CAT46_TAGS,
        f"cat:{cat}",
        f"style:{style}",
        *[f"interior:{ik}" for ik in interiors],
    ]
    for t in extra:
        if t not in out:
            out.append(t)
    return out


# =============================================================================
# PART C — ASSEMBLE EXACTLY 20 DISTINCT INNS, TAVERNS, CAFES & HOSTELS
# =============================================================================


def build_20_hospitality_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    stone_slabs = ["c11_slab_stone_a", "c11_slab_stone_b"]
    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]
    copper_slabs = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    timber_slabs = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]
    sandstone_slabs = ["c41_slab_sandstone_1x1", "c11_slab_stone_a"]
    whitewash_slabs = ["c18_slab_whitewash_a", "c18_slab_whitewash_b"]
    moss_slabs = ["c13_slab_moss_a", "c13_slab_moss_b"]
    cobble_slabs = ["rd_cobble_deck_mA", "rd_cobble_deck_mC", "rd_cobble_deck_mB", "rd_cobble_deck_mD"]
    flemish_slabs = ["c23_slab_flemish_brick_a", "c23_slab_flemish_brick_b"]
    shingle_slabs = ["c31_roof_stone_shingle_a", "c31_roof_stone_shingle_b"]

    # =========================================================================
    # 01. `c46_coaching_inn_stables` — 역참 마차 대여관과 마구간
    #     Roadside Coaching Inn & Stables (15x9, 1 main door + open stalls -> large, cat="town")
    # =========================================================================
    b01_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 8, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 8, "y": 6},
        # Recessed Right 6w Stables Wing (`x=8..14` backing, visible `x=9..14`, baseline `y=7`, -1 tile north!)
        {
            "macro": "ridge_span",
            "x": 8, "y": 2, "w": 7,
            "left": "wt_roof_l",
            "mids": ["wt_roof_mA", "wt_roof_mB", "wt_roof_mA"],
            "right": "wt_roof_r",
        },
        {
            "macro": "band_span",
            "x": 8, "y": 5, "w": 7,
            "left": "wt_band_m",
            "mids": ["wt_band_m"],
            "right": "wt_band_r",
        },
        {
            "macro": "wall_span",
            "x": 8, "y": 6, "w": 7,
            "left": "wt_wall_cobble1f_mA",
            "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},
        {"part": "c10_addon_open_stall_bay_3x2", "x": 9, "y": 6},
        {"part": "wt_win_timber_lit_2w", "x": 12, "y": 6},
        {"part": "addon_lantern_lit", "x": 14, "y": 6},
        # Paved coaching yard apron (`x=9..13, y=8`) with water trough & hay bales
        *[{"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 8} for cx in (9, 10, 11, 12, 13)],
        {"part": "c10_addon_water_trough_2x1", "x": 9, "y": 8},
        {"part": "c10_addon_hay_bales_2x1", "x": 12, "y": 8},

        # Forward Left 9w 2-Story Half-Timber & Terracotta Coaching Inn (`x=0..8, y=0..8`, baseline `y=8`)
        {"part": "ci_chimney_hearth_2x2", "x": 1, "y": 0},
        {
            "macro": "ridge_span",
            "x": 0, "y": 1, "w": 9,
            "left": "tc_roof_hip_l",
            "mids": ["tc_roof_hip_mA", "tc_roof_hip_mB", "tc_roof_hip_mA", "tc_roof_hip_mB", "tc_roof_hip_mA"],
            "right": "tc_roof_hip_r",
        },
        {"part": "ci_dormer_terracotta_2x2", "x": 3, "y": 1},
        {"part": "ci_dormer_terracotta_2x2", "x": 6, "y": 1},
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 9,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tc_win_flowerbox_lit_2w", "x": 1, "y": 4},
        {"part": "c03_win_warm_hearth_2w", "x": 4, "y": 4},
        {"part": "tc_win_flowerbox_lit_2w", "x": 6, "y": 4},
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 9,
            "left": "tc_band_oak_l",
            "mids": ["tc_band_oak_m"],
            "right": "tc_band_oak_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 9,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "c07_sign_post_horn_1x1", "x": 0, "y": 7},
        {"part": "tc_win_leaded_tavern_2w", "x": 1, "y": 7},
        {"part": "cavity_double_2x2", "x": 4, "y": 7},
        {"part": "c46_addon_lantern_arch_2x2", "x": 4, "y": 7},
        {"part": "c03_win_warm_hearth_2w", "x": 6, "y": 7},
        {"part": "c46_sign_roast_hearth_1x1", "x": 8, "y": 7},
    ]
    buildings.append({
        "id": "c46_coaching_inn_stables",
        "name": "역참 마차 대여관과 마구간",
        "enName": "Roadside Coaching Inn & Stables",
        "description": "나팔 역참 간판과 등불 아치가 걸린 반목조·테라코타 지붕 대여관 본채 옆으로, 한 칸 물러난 개방형 마구간 칸막이와 여물통·건초 마당이 이어진 가도 역참 대여관.",
        "cat": "town",
        "interior": ["inn", "stable", "tavern"],
        "tags": _tags(
            "town", "halftimber", ["inn", "stable", "tavern"],
            "여관", "역참", "마차여관", "마구간", "가도여관", "주점",
            "coaching-inn", "stables", "roadside-inn", "post-inn", "tavern",
        ),
        "width": 15,
        "height": 9,
        "stamps": b01_stamps,
        "doorEvents": [_door_double(4, 7)],
    })

    # =========================================================================
    # 02. `c46_rooftop_umbrella_beergarden` — 026 루프탑 파라솔 비어가든
    #     Rooftop Umbrella Beer Garden (12x9, 1 door -> large, cat="town")
    # =========================================================================
    b02_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 6},
        # Recessed Right 4w 2F Slate-Parapet Taproom Loft (`x=7..11` backing, visible `x=8..11`, baseline `y=7`)
        *_flat_parapet_deck(7, 0, 5, 2, slate_slabs, west_parapet=False, east_parapet=True),
        {"part": "c11_roof_chimney_flat_1x2", "x": 10, "y": 0},
        *_slate_eave_span(7, 3, 5, right_cap=True),
        {
            "macro": "wall_span",
            "x": 7, "y": 4, "w": 5,
            "left": "tc_wall_timber2f_mA",
            "mids": ["tc_wall_timber2f_mB", "tc_wall_timber2f_mA"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tc_win_casement_lit_2w", "x": 9, "y": 4},
        {
            "macro": "wall_span",
            "x": 7, "y": 6, "w": 5,
            "left": "tc_wall_stone1f_mA",
            "mids": ["tc_wall_stone1f_mB", "tc_wall_stone1f_mA"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
        {"part": "c03_win_warm_hearth_2w", "x": 9, "y": 6},
        # Sunny patio table under umbrella on recessed right forecourt (`x=9..10, y=7..8`)
        {"part": "tc2_courtyard_floor_mA", "x": 9, "y": 8},
        {"part": "tc2_courtyard_floor_mB", "x": 10, "y": 8},
        {"part": "c46_addon_bistro_umbrella_2x2", "x": 9, "y": 7},

        # Forward Left 8w 026-Style Cobble Flat-Roof Beer Garden (`x=0..7, y=1..8`, deck_rows=2, baseline `y=8`)
        *_flat_parapet_deck(0, 1, 8, 2, cobble_slabs),
        {"part": "c46_roof_barrel_pergola_3x2", "x": 1, "y": 1},
        {"part": "c41_roof_cafe_umbrellas_3x2", "x": 4, "y": 1},
        *_terra_eave_span(0, 4, 8, right_cap=True),
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 8,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tc_win_twin_post_lit_2w", "x": 1, "y": 5},
        {"part": "tc_win_twin_post_lit_2w", "x": 5, "y": 5},
        {"part": "c46_addon_veranda_lights_3x1", "x": 1, "y": 6},
        {"part": "c46_addon_veranda_lights_3x1", "x": 4, "y": 6},
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 8,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "c03_addon_lantern_post_1x2", "x": 0, "y": 7},
        {"part": "tc_win_leaded_tavern_2w", "x": 1, "y": 7},
        {"part": "cavity_double_2x2", "x": 3, "y": 7},
        {"part": "c03_win_warm_hearth_2w", "x": 5, "y": 7},
        {"part": "c03_sign_mug_1x1", "x": 7, "y": 7},
    ]
    buildings.append({
        "id": "c46_rooftop_umbrella_beergarden",
        "name": "026 루프탑 파라솔 비어가든",
        "enName": "Rooftop Umbrella Beer Garden",
        "description": "오크 맥주통 페르골라와 줄무늬 카페 파라솔이 펼쳐진 조약돌 평지붕 테라스 아래 전구 난간과 석조 탭룸, 단차 후퇴 객실동이 맞물린 026 계보 루프탑 비어가든.",
        "cat": "town",
        "interior": ["tavern", "brewery"],
        "tags": _tags(
            "town", "halftimber", ["tavern", "brewery"],
            "비어가든", "루프탑주점", "옥상맥주집", "파라솔", "주점", "맥주집", "026", "평지붕",
            "beer-garden", "rooftop-tavern", "umbrella-terrace", "flatroof", "pub",
        ),
        "width": 12,
        "height": 9,
        "stamps": b02_stamps,
        "doorEvents": [_door_double(3, 7)],
    })

    # =========================================================================
    # 03. `c46_wine_cellar_bistro` — 지하 와인셀러 비스트로
    #     Subterranean Wine-Cellar Bistro (10x9, 1 door -> large, cat="town")
    # =========================================================================
    b03_stamps: list[dict[str, Any]] = [
        # Recessed Right 4w Vaulted Wine-Vault Wing (`x=5..9` backing, visible `x=6..9`, baseline `y=7`)
        *_flat_parapet_deck(5, 2, 5, 2, sandstone_slabs, west_parapet=False, east_parapet=True, terracotta_parapet=True),
        {"part": "c13_roof_potted_herbs_2x1", "x": 7, "y": 3},
        *_sandstone_cornice_span(5, 5, 5),
        {
            "macro": "wall_span",
            "x": 5, "y": 6, "w": 5,
            "left": "cf_wall_sandstone_pmA",
            "mids": ["cf_wall_sandstone_pmB", "cf_wall_sandstone_pmA"],
            "right": "cf_wall_sandstone_pr",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        {"part": "cf_win_sandstone_2w", "x": 6, "y": 6},
        # Paved cellar forecourt (`x=6..9, y=8`) + sloped stone cellar stairs & stacked wine kegs (`x=8..9, y=7..8`)
        *[{"part": "c41_slab_sandstone_1x1", "x": cx, "y": 8} for cx in range(6, 10)],
        {"part": "c46_addon_cellar_kegs_2x2", "x": 8, "y": 7},

        # Forward Left 6w 2F Honey-Sandstone & Plaster Wine Bistro (`x=0..5, y=0..8`, baseline `y=8`)
        *_flat_parapet_deck(0, 0, 6, 2, sandstone_slabs, terracotta_parapet=True),
        {"part": "c20_roof_vine_arbor_3x1", "x": 1, "y": 1},
        *_sandstone_cornice_span(0, 3, 6),
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 6,
            "left": "cf_wall_sandstone_l",
            "mids": ["cf_wall_sandstone_mA", "cf_wall_sandstone_mB"],
            "right": "cf_wall_sandstone_r",
        },
        {"part": "c41_win_corner_balcony_2w", "x": 1, "y": 4},
        {"part": "cf_win_sandstone_2w", "x": 3, "y": 4},
        *_sandstone_cornice_span(0, 6, 6),
        {"part": "c15_addon_bistro_awning_2x1", "x": 1, "y": 6},
        {"part": "c41_addon_stained_transom_2x1", "x": 3, "y": 6},
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 6,
            "left": "cf_wall_sandstone_pl",
            "mids": ["cf_wall_sandstone_pmA", "cf_wall_sandstone_pmB"],
            "right": "cf_wall_sandstone_pr",
        },
        {"part": "c03_sign_wine_cask_1x1", "x": 0, "y": 7},
        {"part": "tc_win_leaded_tavern_2w", "x": 1, "y": 7},
        {"part": "cavity_arch_2x2", "x": 3, "y": 7},
        {"part": "c26_sign_olive_wine_1x1", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c46_wine_cellar_bistro",
        "name": "지하 와인셀러 비스트로",
        "enName": "Subterranean Wine-Cellar Bistro",
        "description": "포도 덩굴 아치와 버건디 차양이 우아한 사암 2층 비스트로 옆으로, 지하 와인 저장고로 내려가는 석조 계단 문과 오크 와인통 더미가 놓인 와인셀러 주점.",
        "cat": "town",
        "interior": ["tavern", "brewery"],
        "tags": _tags(
            "town", "harbourstone", ["tavern", "brewery"],
            "와인바", "비스트로", "와인셀러", "지하저장고", "포도주점", "주점", "양조장",
            "wine-cellar", "bistro", "winery-tavern", "subterranean", "wine-bar",
        ),
        "width": 10,
        "height": 9,
        "stamps": b03_stamps,
        "doorEvents": [_door_arch(3, 7)],
    })

    # =========================================================================
    # 04. `c46_bards_stage_cabaret` — 음유시인 무대 카바레 주점
    #     Bard's Stage Cabaret Tavern (13x10, 1 door -> large, cat="town")
    # =========================================================================
    b04_stamps: list[dict[str, Any]] = [
        # Recessed 13w Twin Crimson-Velvet & Copper Stage Wings (`x=0..12, y=1..8`, deck_rows=2, baseline `y=8`)
        *_flat_parapet_deck(0, 1, 13, 2, copper_slabs),
        {"part": "c27_roof_stage_skylight_3x1", "x": 1, "y": 2},
        {"part": "c27_roof_stage_skylight_3x1", "x": 9, "y": 2},
        *_slate_eave_span(0, 4, 13, right_cap=True),
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 13,
            "left": "cf_wall_crimson_l",
            "mids": ["cf_wall_crimson_mA", "cf_wall_crimson_mB"],
            "right": "cf_wall_crimson_r",
        },
        {"part": "cf_win_crimson_2w", "x": 1, "y": 5},
        {"part": "cf_win_crimson_2w", "x": 10, "y": 5},
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 13,
            "left": "cf_wall_crimson_pl",
            "mids": ["cf_wall_crimson_pmA", "cf_wall_crimson_pmB"],
            "right": "cf_wall_crimson_pr",
        },
        {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 7},
        {"part": "c15_sign_music_note_1x1", "x": 3, "y": 7},
        {"part": "c27_sign_theater_masks_1x1", "x": 9, "y": 7},
        {"part": "c03_win_warm_hearth_2w", "x": 10, "y": 7},
        {"part": "c27_addon_poster_board_2x1", "x": 1, "y": 8},
        # Vertical AO shadow seams cast by forward 5w stage foyer (`x=4..8`)
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 7},

        # Forward-Projecting (+1 tile south to `y=9`!) 5w Central Golden-Lyre Marquee Foyer (`x=4..8, y=0..9`)
        *_flat_parapet_deck(4, 1, 5, 2, copper_slabs, marble_parapet=True),
        {"part": "c27_roof_golden_lyre_2x2", "x": 5, "y": 0},
        *_marble_eave_span(4, 4, 5),
        {
            "macro": "wall_span",
            "x": 4, "y": 5, "w": 5,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "c27_banner_crimson_gold_1x2", "x": 4, "y": 5},
        {"part": "rm_win_juliette_lit_2w", "x": 5, "y": 5},
        {"part": "c27_banner_crimson_gold_1x2", "x": 8, "y": 5},
        {
            "macro": "band_span",
            "x": 4, "y": 7, "w": 5,
            "left": "rm_band_l",
            "mids": ["rm_band_m"],
            "right": "rm_band_r",
        },
        {"part": "c24_crest_lyre_2x1", "x": 5, "y": 7},
        {
            "macro": "wall_span",
            "x": 4, "y": 8, "w": 5,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c27_marquee_canopy_4x2", "x": 4, "y": 7},
        {"part": "cavity_double_2x2", "x": 5, "y": 8},
        {"part": "addon_lantern_lit", "x": 8, "y": 8},
    ]
    buildings.append({
        "id": "c46_bards_stage_cabaret",
        "name": "음유시인 무대 카바레 주점",
        "enName": "Bard's Stage Cabaret Tavern",
        "description": "황금 리라 조각상과 극장 차양 마키가 돌출한 백대리석 중앙 로비 양옆으로 무대 채광창과 진홍 외벽·공연 포스터판이 펼쳐진 음유시인 카바레 주점.",
        "cat": "town",
        "interior": ["tavern", "inn"],
        "tags": _tags(
            "town", "violetslate", ["tavern", "inn"],
            "음유시인", "카바레", "공연주점", "무대주점", "살롱", "연주회장", "주점",
            "cabaret", "bard-tavern", "music-hall", "stage-tavern", "lyre",
        ),
        "width": 13,
        "height": 10,
        "stamps": b04_stamps,
        "doorEvents": [_door_double(5, 8)],
    })

    # =========================================================================
    # 05. `c46_sunlit_corner_cafe` — 햇살 대로변 코너 카페
    #     Sunlit Boulevard Corner Cafe (9x8, 1 door -> large, cat="town")
    # =========================================================================
    b05_stamps: list[dict[str, Any]] = [
        # Recessed Right 3w Roastery & Sidewalk Patio Wing (`x=5..8` backing, visible `x=6..8`, baseline `y=6`)
        *_flat_parapet_deck(5, 1, 4, 2, stone_slabs, west_parapet=False, east_parapet=True, terracotta_parapet=True),
        {"part": "c15_roof_steam_vent_1x2", "x": 7, "y": 0},
        *_sandstone_cornice_span(5, 4, 4),
        {
            "macro": "wall_span",
            "x": 5, "y": 5, "w": 4,
            "left": "ge_wall_stone_mA",
            "mids": ["ge_wall_stone_mB", "ge_wall_stone_mA"],
            "right": "ge_wall_stone_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
        {"part": "tc_win_casement_lit_2w", "x": 7, "y": 5},
        # Sunny corner boulevard sidewalk terrace (`x=6..8, y=7`) with striped bistro umbrella!
        *[{"part": "c41_slab_sandstone_1x1", "x": cx, "y": 7} for cx in (6, 7, 8)],
        {"part": "c46_addon_bistro_umbrella_2x2", "x": 6, "y": 6},

        # Forward Left 6w 2F Sunlit Corner Cafe (`x=0..5, y=0..7`, deck_rows=2, baseline `y=7`)
        *_flat_parapet_deck(0, 0, 6, 2, sandstone_slabs, terracotta_parapet=True),
        {"part": "c11_roof_skylight_2x1", "x": 2, "y": 1},
        *_sandstone_cornice_span(0, 3, 6),
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 6,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"],
            "right": "ge_wall_stone_r",
        },
        {"part": "c41_win_corner_balcony_2w", "x": 1, "y": 4},
        {"part": "c39_sign_corner_clock_1x2", "x": 5, "y": 4},
        {"part": "c14_addon_striped_awning_3x1", "x": 0, "y": 5},
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 6,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "c02_win_bakery_display_2w", "x": 0, "y": 6},
        {"part": "c14_sign_coffee_1x1", "x": 2, "y": 6},
        {"part": "cavity_double_2x2", "x": 3, "y": 6},
        {"part": "c03_addon_menu_board_1x1", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c46_sunlit_corner_cafe",
        "name": "햇살 대로변 코너 카페",
        "enName": "Sunlit Boulevard Corner Cafe",
        "description": "코너 시계와 꽃 발코니·줄무늬 어닝 아래 구운 빵 진열창과 커피잔 간판이 반기고, 모퉁이 보도에 파라솔 야외 테이블이 놓인 햇살 대로변 코너 카페.",
        "cat": "town",
        "interior": ["tavern", "shop"],
        "tags": _tags(
            "town", "harbourstone", ["tavern", "shop"],
            "카페", "코너카페", "베이커리카페", "커피숍", "노천카페", "디저트", "찻집",
            "cafe", "corner-cafe", "boulevard-cafe", "coffee-shop", "patisserie",
        ),
        "width": 9,
        "height": 8,
        "stamps": b05_stamps,
        "doorEvents": [_door_double(3, 6)],
    })

    # =========================================================================
    # 06. `c46_tranquil_courtyard_teahouse` — 고요한 중정 다원 찻집
    #     Tranquil Courtyard Tea-House (7x7, 1 door -> medium, cat="town")
    # =========================================================================
    b06_stamps: list[dict[str, Any]] = [
        # Recessed 7w Serene Tea Sanctuary (`x=0..6, y=0..5`, deck_rows=2, baseline `y=5`)
        *_flat_parapet_deck(0, 0, 7, 2, moss_slabs),
        {"part": "c15_roof_steam_vent_1x2", "x": 5, "y": 0},
        {"part": "c13_roof_potted_herbs_2x1", "x": 1, "y": 1},
        {
            "macro": "band_span",
            "x": 0, "y": 3, "w": 7,
            "left": "wt_band_l",
            "mids": ["wt_band_m"],
            "right": "wt_band_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 7,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
        {"part": "ci_win_green_flowerbox_2w", "x": 5, "y": 4},
        # Tranquil Pocket Tea Courtyard on East (`x=4..6, y=6`)
        *[{"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 6} for cx in (4, 5, 6)],
        {"part": "c01_addon_flowerbed_2x1", "x": 5, "y": 6},

        # Forward Left 4w (+1 tile south to `y=6`!) Timber Tea-Bar Pavilion (`x=0..3, y=2..6`, deck_rows=2)
        *_flat_parapet_deck(0, 2, 4, 2, timber_slabs, terracotta_parapet=True),
        {"part": "c15_addon_lantern_string_2x1", "x": 1, "y": 4},
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 4,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "ci_win_green_1w", "x": 0, "y": 5},
        {"part": "c15_sign_teacup_1x1", "x": 1, "y": 5},
        {"part": "cavity_single_1x2", "x": 2, "y": 5},
        {"part": "c14_sign_tea_spice_1x1", "x": 3, "y": 5},
    ]
    buildings.append({
        "id": "c46_tranquil_courtyard_teahouse",
        "name": "고요한 중정 다원 찻집",
        "enName": "Tranquil Courtyard Tea-House",
        "description": "이끼 낀 평지붕과 주전자 수증기 환기구·약초 화분이 어우러진 7x7 아담한 다실 앞으로 참나무 차 카운터와 작은 꽃밭 정원이 자리한 고요한 중정 찻집.",
        "cat": "town",
        "interior": ["tavern", "shop"],
        "tags": _tags(
            "town", "log", ["tavern", "shop"],
            "찻집", "다원", "중정찻집", "티하우스", "소형카페", "약초차", "다실",
            "teahouse", "tea-bar", "courtyard-tea", "cozy-cafe", "compact",
        ),
        "width": 7,
        "height": 7,
        "stamps": b06_stamps,
        "doorEvents": [_door_single(2, 5)],
    })

    # =========================================================================
    # 07. `c46_dockside_anchor_pub` — 부두 닻과 에일 선술집
    #     Dockside Anchor & Ale Pub (10x9, 1 door -> large, cat="harbour")
    # =========================================================================
    b07_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 6},
        # Recessed Right 4w Seawall Rum-Cask Annex (`x=5..9` backing, visible `x=6..9`, baseline `y=7`)
        *_flat_parapet_deck(5, 2, 5, 2, timber_slabs, west_parapet=False, east_parapet=True),
        {"part": "c12_roof_cargo_hoist_2x2", "x": 7, "y": 2},
        {
            "macro": "band_span",
            "x": 5, "y": 5, "w": 5,
            "left": "wt_band_m",
            "mids": ["wt_band_m"],
            "right": "wt_band_r",
        },
        {
            "macro": "wall_span",
            "x": 5, "y": 6, "w": 5,
            "left": "wt_wall_cobble1f_mA",
            "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        {"part": "c06_win_porthole_1w", "x": 7, "y": 6},
        {"part": "c35_sign_smuggler_wheel_1x1", "x": 8, "y": 6},
        # Granite quay apron (`x=6..9, y=8`) with anchor chains & salt barrels
        *[{"part": "c35_slab_seawall_granite_a", "x": cx, "y": 8} for cx in range(6, 10)],
        {"part": "c06_addon_anchor_ropes_2x1", "x": 6, "y": 8},
        {"part": "c18_addon_salt_barrels_2x1", "x": 8, "y": 8},

        # Forward Left 6w 2-Story Weathered-Clapboard Harbour Pub (`x=0..5, y=0..8`, baseline `y=8`)
        {"part": "wt_chimney_stone_2x2", "x": 1, "y": 0},
        {
            "macro": "ridge_span",
            "x": 0, "y": 1, "w": 6,
            "left": "wt_roof_l",
            "mids": ["wt_roof_mA", "wt_roof_mB"],
            "right": "wt_roof_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 6,
            "left": "wt_wall_clap2f_l",
            "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
            "right": "wt_wall_clap2f_r",
        },
        {"part": "wt_win_net_shutter_2w", "x": 1, "y": 4},
        {"part": "wt_win_timber_lit_2w", "x": 3, "y": 4},
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 6,
            "left": "wt_band_l",
            "mids": ["wt_band_m"],
            "right": "wt_band_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 6,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "c06_sign_anchor_1x1", "x": 0, "y": 7},
        {"part": "c06_win_porthole_1w", "x": 1, "y": 7},
        {"part": "cavity_double_2x2", "x": 2, "y": 7},
        {"part": "c46_addon_lantern_arch_2x2", "x": 2, "y": 7},
        {"part": "c03_sign_mug_1x1", "x": 4, "y": 7},
        {"part": "c18_addon_buoy_ropes_1x2", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c46_dockside_anchor_pub",
        "name": "부두 닻과 에일 선술집",
        "enName": "Dockside Anchor & Ale Pub",
        "description": "바닷바람에 그을린 하견판 2층과 선창 둥근창·닻 간판·등불 아치 아래 뱃사람들의 에일잔이 부딪히고, 옆 부두에 럼주 인양기와 닻줄이 놓인 항구 선술집.",
        "cat": "harbour",
        "interior": ["tavern", "inn"],
        "tags": _tags(
            "harbour", "log", ["tavern", "inn"],
            "항구주점", "부두선술집", "선원주점", "닻간판", "에일펍", "주점", "항구",
            "dockside-pub", "harbour-tavern", "anchor-ale", "sailor-pub", "maritime",
        ),
        "width": 10,
        "height": 9,
        "stamps": b07_stamps,
        "doorEvents": [_door_double(2, 7)],
    })

    # =========================================================================
    # 08. `c46_backpackers_timber_hostel` — 배낭여행자 목조 호스텔
    #     Backpackers' Timber Hostel (11x9, 1 door -> large, cat="town")
    # =========================================================================
    b08_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 6},
        # Recessed Left 3w Gear & Boot Locker Wing (`x=0..3` backing, visible `x=0..2`, baseline `y=7`)
        *_flat_parapet_deck(0, 2, 4, 2, timber_slabs, west_parapet=True, east_parapet=False),
        {"part": "c13_roof_laundry_2x1", "x": 1, "y": 3},
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 4,
            "left": "nr_band_oak_l",
            "mids": ["nr_band_oak_m"],
            "right": "nr_band_oak_m",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 4,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_mA",
        },
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},
        {"part": "tc_win_casement_lit_1w", "x": 1, "y": 6},
        # Sunny backpacker rest bench on left forecourt (`x=0..2, y=8`)
        *[{"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 8} for cx in (0, 1, 2)],
        {"part": "c30_addon_playground_bench_2x1", "x": 0, "y": 8},

        # Forward Right 8w 2-Story Shingle-Roof Timber Hostel (`x=3..10, y=0..8`, baseline `y=8`)
        {"part": "lf_chimney_stone_2x2", "x": 9, "y": 0},
        {
            "macro": "ridge_span",
            "x": 3, "y": 1, "w": 8,
            "left": "lf_roof_shingle_l",
            "mids": ["lf_roof_shingle_mA", "lf_roof_shingle_mB", "lf_roof_shingle_mA", "lf_roof_shingle_mB"],
            "right": "lf_roof_shingle_r",
        },
        {"part": "lf_dormer_pointed_2w", "x": 4, "y": 1},
        {"part": "lf_dormer_pointed_2w", "x": 7, "y": 1},
        {
            "macro": "wall_span",
            "x": 3, "y": 4, "w": 8,
            "left": "nr_wall_plank2f_l",
            "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
            "right": "nr_wall_plank2f_r",
        },
        {"part": "tc_win_ajar_laundry_2w", "x": 4, "y": 4},
        {"part": "tc_win_casement_lit_2w", "x": 7, "y": 4},
        {
            "macro": "band_span",
            "x": 3, "y": 6, "w": 8,
            "left": "nr_band_oak_l",
            "mids": ["nr_band_oak_m"],
            "right": "nr_band_oak_r",
        },
        {"part": "c46_addon_veranda_lights_3x1", "x": 5, "y": 6},
        {
            "macro": "wall_span",
            "x": 3, "y": 7, "w": 8,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "c28_sign_adventurer_crest_1x1", "x": 3, "y": 7},
        {"part": "c07_addon_notice_board_2x1", "x": 4, "y": 8},
        {"part": "cavity_double_2x2", "x": 6, "y": 7},
        {"part": "c03_win_warm_hearth_2w", "x": 8, "y": 7},
        {"part": "c03_sign_inn_bed_1x1", "x": 10, "y": 7},
    ]
    buildings.append({
        "id": "c46_backpackers_timber_hostel",
        "name": "배낭여행자 목조 호스텔",
        "enName": "Backpackers' Timber Hostel",
        "description": "뾰족 다락창이 솟은 너와지붕과 전구 베란다 난간·모험가 알림판·빨래 건조대가 정겨운 활기를 띠는 배낭여행자 합숙 목조 호스텔.",
        "cat": "town",
        "interior": ["inn", "house"],
        "tags": _tags(
            "town", "log", ["inn", "house"],
            "호스텔", "배낭여행자", "게스트하우스", "합숙소", "모험가숙소", "여관",
            "backpackers", "hostel", "timber-hostel", "bunkhouse", "travelers-inn",
        ),
        "width": 11,
        "height": 9,
        "stamps": b08_stamps,
        "doorEvents": [_door_double(6, 7)],
    })

    # =========================================================================
    # 09. `c46_alpine_mountain_guesthouse` — 알프스 고원 산장 게스트하우스
    #     Alpine Mountain Guesthouse (11x9, 1 door -> large, cat="town")
    # =========================================================================
    b09_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 6},
        # Recessed Right 4w Ski & Firewood Annex (`x=6..10` backing, visible `x=7..10`, baseline `y=7`)
        *_flat_parapet_deck(6, 2, 5, 2, shingle_slabs, west_parapet=False, east_parapet=True),
        *_alpine_eave_span(6, 5, 5),
        {
            "macro": "wall_span",
            "x": 6, "y": 6, "w": 5,
            "left": "mc_wall_field1f_mA",
            "mids": ["mc_wall_field1f_mB", "mc_wall_field1f_mA"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
        {"part": "tc_win_flowerbox_lit_2w", "x": 8, "y": 6},
        {"part": "c31_addon_sled_skis_2x1", "x": 8, "y": 8},

        # Forward Left 7w 2F Boulder-Weighted Shingle Alpine Guesthouse (`x=0..6, y=0..8`, baseline `y=8`)
        *_flat_parapet_deck(0, 1, 7, 2, shingle_slabs),
        {"part": "ci_chimney_hearth_2x2", "x": 1, "y": 0},
        {"part": "c11_roof_hatch_1x1", "x": 5, "y": 2},
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 7,
            "left": "nr_wall_plank2f_l",
            "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
            "right": "nr_wall_plank2f_r",
        },
        {"part": "tc_win_casement_lit_2w", "x": 1, "y": 4},
        {"part": "c31_sign_antler_1x1", "x": 3, "y": 4},
        {"part": "tc_win_casement_lit_2w", "x": 4, "y": 4},
        *_alpine_eave_span(0, 6, 7),
        {"part": "c31_balcony_carved_2x1", "x": 1, "y": 6},
        {"part": "c31_balcony_carved_2x1", "x": 4, "y": 6},
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 7,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "c46_sign_roast_hearth_1x1", "x": 0, "y": 7},
        {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 7},
        {"part": "addon_lantern_lit", "x": 3, "y": 7},
        {"part": "cavity_arch_2x2", "x": 4, "y": 7},
    ]
    buildings.append({
        "id": "c46_alpine_mountain_guesthouse",
        "name": "알프스 고원 산장 게스트하우스",
        "enName": "Alpine Mountain Guesthouse",
        "description": "강돌을 얹은 낙엽송 너와 평지붕과 붉은 제라늄 조각 발코니, 사슴뿔·화로 구이 간판과 구조 썰매·스키가 놓인 고원 산악 게스트하우스.",
        "cat": "town",
        "interior": ["inn", "tavern"],
        "tags": _tags(
            "town", "log", ["inn", "tavern"],
            "산장", "알프스산장", "게스트하우스", "샬레여관", "고원숙소", "여관",
            "alpine-guesthouse", "mountain-lodge", "chalet-inn", "ski-lodge",
        ),
        "width": 11,
        "height": 9,
        "stamps": b09_stamps,
        "doorEvents": [_door_arch(4, 7)],
    })

    # =========================================================================
    # 10. `c46_ucourtyard_garden_pension` — U자 정원 중정 펜션
    #     U-Courtyard Garden Pension (12x10, 1 door -> large, cat="town")
    # =========================================================================
    b10_stamps: list[dict[str, Any]] = [
        # Recessed Central 6w 2F Sunlit Garden Lodge (`x=2..9` backing, visible `x=3..8`, baseline `y=7`)
        *_flat_parapet_deck(2, 0, 8, 2, sandstone_slabs, terracotta_parapet=True),
        {"part": "c41_roof_pergola_vines_3x2", "x": 4, "y": 0},
        *_sandstone_cornice_span(2, 3, 8),
        {
            "macro": "wall_span",
            "x": 2, "y": 4, "w": 8,
            "left": "ci_wall_plaster2f_mA",
            "mids": ["ci_wall_plaster2f_mB", "ci_wall_plaster2f_mA"],
            "right": "ci_wall_plaster2f_mB",
        },
        {"part": "ci_win_green_flowerbox_2w", "x": 4, "y": 4},
        {"part": "ci_win_green_flowerbox_2w", "x": 6, "y": 4},
        {"part": "c46_addon_veranda_lights_3x1", "x": 4, "y": 5},
        {
            "macro": "wall_span",
            "x": 2, "y": 6, "w": 8,
            "left": "ci_wall_plaster1f_mA",
            "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"],
            "right": "ci_wall_plaster1f_mB",
        },
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
        {"part": "c03_sign_inn_bed_1x1", "x": 4, "y": 6},
        {"part": "cavity_double_2x2", "x": 5, "y": 6},
        {"part": "addon_lantern_lit", "x": 7, "y": 6},

        # Walkable Paved Garden U-Courtyard (`x=3..8, y=8..9`, central `x=5..6` clear!)
        *[
            {"part": "c41_slab_sandstone_1x1" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mA", "x": cx, "y": cy}
            for cy in (8, 9)
            for cx in range(3, 9)
        ],
        {"part": "c46_addon_bistro_umbrella_2x2", "x": 3, "y": 8},
        {"part": "c08_addon_topiary_urn_1x2", "x": 8, "y": 8},

        # Forward West 3w Garden Suite Wing (`x=0..2, y=4..9`, deck_rows=2, baseline `y=9`!)
        *_flat_parapet_deck(0, 4, 3, 2, sandstone_slabs, terracotta_parapet=True),
        {"part": "c20_roof_cypress_urn_1x2", "x": 1, "y": 4},
        *_sandstone_cornice_span(0, 7, 3),
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 3,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "ci_win_green_flowerbox_2w", "x": 0, "y": 8},

        # Forward East 3w Garden Suite Wing (`x=9..11, y=4..9`, deck_rows=2, baseline `y=9`!)
        *_flat_parapet_deck(9, 4, 3, 2, sandstone_slabs, terracotta_parapet=True),
        {"part": "c20_roof_cypress_urn_1x2", "x": 10, "y": 4},
        *_sandstone_cornice_span(9, 7, 3),
        {
            "macro": "wall_span",
            "x": 9, "y": 8, "w": 3,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "ci_win_green_flowerbox_2w", "x": 10, "y": 8},
    ]
    buildings.append({
        "id": "c46_ucourtyard_garden_pension",
        "name": "U자 정원 중정 펜션",
        "enName": "U-Courtyard Garden Pension",
        "description": "덩굴 페르골라가 얹힌 2층 본채와 좌우 대칭 별채 스위트룸이 U자 정원 중정과 야외 파라솔 티테이블을 포근히 감싸 안는 휴양 정원 펜션.",
        "cat": "town",
        "interior": ["inn", "house"],
        "tags": _tags(
            "town", "harbourstone", ["inn", "house"],
            "펜션", "정원펜션", "중정여관", "휴양숙소", "민박", "별장여관", "U자중정",
            "pension", "garden-inn", "courtyard-pension", "guesthouse", "u-courtyard",
        ),
        "width": 12,
        "height": 10,
        "stamps": b10_stamps,
        "doorEvents": [_door_double(5, 6)],
    })

    # =========================================================================
    # 11. `c46_halftimber_crossroads_inn` — 하프팀버 사거리 여관
    #     Half-Timbered Crossroads Inn (12x9, 1 door -> large, cat="town")
    # =========================================================================
    b11_stamps: list[dict[str, Any]] = [
        {"part": "tc_wall_stone1f_mA", "x": 5, "y": 5},
        {"part": "tc_wall_stone1f_mA", "x": 5, "y": 7},
        # Continuous 12w Terracotta Hip Roof (`x=0..11, y=1..3`) + Recessed East Wing (`x=6..11`, baseline `y=7`)
        {"part": "tc_addon_chimney_pair", "x": 9, "y": 0},
        {
            "macro": "ridge_span",
            "x": 0, "y": 1, "w": 12,
            "left": "ci_roof_hip_l",
            "mids": ["ci_roof_hip_mA", "ci_roof_hip_mB"] * 4,
            "right": "ci_roof_hip_r",
        },
        {"part": "ci_dormer_terracotta_2x2", "x": 8, "y": 1},
        {
            "macro": "wall_span",
            "x": 5, "y": 4, "w": 7,
            "left": "tc_wall_timber2f_mA",
            "mids": ["tc_wall_timber2f_mB", "tc_wall_timber2f_mA"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tc_win_flowerbox_lit_2w", "x": 7, "y": 4},
        {"part": "tc_win_casement_lit_1w", "x": 10, "y": 4},
        {
            "macro": "wall_span",
            "x": 5, "y": 6, "w": 7,
            "left": "tc_wall_stone1f_mA",
            "mids": ["tc_wall_stone1f_mB", "tc_wall_stone1f_mA"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        {"part": "c03_win_warm_hearth_2w", "x": 7, "y": 6},
        {"part": "c03_sign_mug_1x1", "x": 10, "y": 6},
        # Paved Crossroads Tavern Patio (`x=7..10, y=8`)
        *[{"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 8} for cx in range(7, 11)],
        {"part": "c03_addon_tavern_table_2x1", "x": 8, "y": 8},

        # Forward-Stepping (+1 tile south to `y=8`!) Left 6w Front-Gable Half-Timber Wing (`x=0..5, y=0..8`)
        {"part": "ci_crown_weathervane_2x2", "x": 2, "y": 0},
        {"part": "ci_gable_valley_6w", "x": 0, "y": 1},
        {"part": "ci_gable_front_6w", "x": 0, "y": 2},
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 6,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tc_win_flowerbox_lit_2w", "x": 1, "y": 5},
        {"part": "tc_win_flowerbox_lit_2w", "x": 3, "y": 5},
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 6,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "c03_sign_inn_bed_1x1", "x": 0, "y": 7},
        {"part": "tc_win_casement_lit_1w", "x": 1, "y": 7},
        {"part": "cavity_double_2x2", "x": 2, "y": 7},
        {"part": "c46_addon_lantern_arch_2x2", "x": 2, "y": 7},
        {"part": "c46_sign_roast_hearth_1x1", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c46_halftimber_crossroads_inn",
        "name": "하프팀버 사거리 여관",
        "enName": "Half-Timbered Crossroads Inn",
        "description": "풍향계 솟은 넓은 6칸 백회·반목조 앞박공 본동과 한 칸 물러난 테라코타 지붕 객실동·야외 맥주 테이블이 만나는 정통 사거리 길목 여관.",
        "cat": "town",
        "interior": ["inn", "tavern"],
        "tags": _tags(
            "town", "halftimber", ["inn", "tavern"],
            "사거리여관", "하프팀버", "반목조여관", "길목주점", "여관", "선술집",
            "crossroads-inn", "half-timbered", "medieval-inn", "tavern",
        ),
        "width": 12,
        "height": 9,
        "stamps": b11_stamps,
        "doorEvents": [_door_double(2, 7)],
    })

    # =========================================================================
    # 12. `c46_brick_brewpub_taproom` — 적벽돌 브루펍·탭룸 양조주점
    #     Brick Brewpub & Taproom (11x9, 1 door -> large, cat="town")
    # =========================================================================
    b12_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 6},
        # Recessed Right 4w Copper Mash-Kettle Brewhouse (`x=6..10` backing, visible `x=7..10`, baseline `y=7`)
        *_flat_parapet_deck(6, 1, 5, 2, copper_slabs, west_parapet=False, east_parapet=True, brick_parapet=True),
        {"part": "c04_chimney_smokestack_2x2", "x": 9, "y": 0},
        {"part": "c16_roof_gear_vent_2x2", "x": 7, "y": 1},
        {
            "macro": "wall_span",
            "x": 6, "y": 4, "w": 5,
            "left": "bg_wall_brick2f_mA",
            "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "c25_win_dutch_cross_2w", "x": 8, "y": 4},
        {
            "macro": "wall_span",
            "x": 6, "y": 6, "w": 5,
            "left": "bg_wall_slate1f_mA",
            "mids": ["bg_wall_slate1f_mB", "bg_wall_slate1f_mA"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
        # Brewhouse cellar bulkhead & keg loading apron (`x=7..10, y=8`)
        *[{"part": "c23_slab_flemish_brick_a" if cx % 2 == 0 else "c23_slab_flemish_brick_b", "x": cx, "y": 8} for cx in range(7, 11)],
        {"part": "c46_addon_cellar_kegs_2x2", "x": 8, "y": 7},

        # Forward Left 7w Flemish Red-Brick Taproom & Barrel-Pergola Roof (`x=0..6, y=1..8`, baseline `y=8`)
        *_flat_parapet_deck(0, 1, 7, 2, slate_slabs, brick_parapet=True),
        {"part": "c46_roof_barrel_pergola_3x2", "x": 2, "y": 1},
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 7,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "bg_win_arch_lit_2w", "x": 1, "y": 4},
        {"part": "bg_win_arch_lit_2w", "x": 4, "y": 4},
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 7,
            "left": "bg_band_l",
            "mids": ["bg_band_m"],
            "right": "bg_band_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 7,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "c04_sign_brewery_1x1", "x": 0, "y": 7},
        {"part": "tc_win_leaded_tavern_2w", "x": 1, "y": 7},
        {"part": "cavity_double_2x2", "x": 3, "y": 7},
        {"part": "c03_sign_mug_1x1", "x": 5, "y": 7},
        {"part": "c03_addon_keg_rack_2x1", "x": 5, "y": 8},
    ]
    buildings.append({
        "id": "c46_brick_brewpub_taproom",
        "name": "적벽돌 브루펍·탭룸 양조주점",
        "enName": "Brick Brewpub & Taproom",
        "description": "옥상 오크통 페르골라를 얹은 적벽돌 2층 탭룸 옆으로 증기 굴뚝과 환기 기어가 도는 동판 양조실·지하 케그 반입구가 결합된 수제 맥주 양조주점.",
        "cat": "town",
        "interior": ["brewery", "tavern"],
        "tags": _tags(
            "town", "halftimber", ["brewery", "tavern"],
            "브루펍", "양조장", "탭룸", "수제맥주", "적벽돌주점", "맥주양조장", "주점",
            "brewpub", "taproom", "brewery", "craft-beer", "brick-tavern",
        ),
        "width": 11,
        "height": 9,
        "stamps": b12_stamps,
        "doorEvents": [_door_double(3, 7)],
    })

    # =========================================================================
    # 13. `c46_night_lantern_noodle_bar` — 야간 등불 국수·심야식당 주점
    #     Night-Lantern Ramen/Noodle Counter Tavern (8x8, 1 door -> medium, cat="town")
    # =========================================================================
    b13_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 4},
        # Recessed Right 3w Broth-Kitchen Pantry (`x=4..7` backing, visible `x=5..7`, baseline `y=6`)
        *_flat_parapet_deck(4, 1, 4, 2, slate_slabs, west_parapet=False, east_parapet=True),
        {"part": "c15_roof_steam_vent_1x2", "x": 6, "y": 0},
        *_slate_eave_span(4, 4, 4, right_cap=True),
        {
            "macro": "wall_span",
            "x": 4, "y": 5, "w": 4,
            "left": "tc_wall_stone1f_mA",
            "mids": ["tc_wall_stone1f_mB", "tc_wall_stone1f_mA"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        {"part": "c03_win_warm_hearth_2w", "x": 5, "y": 5},
        # Late-night outdoor counter bench (`x=5..7, y=7`)
        *[{"part": "tc2_courtyard_floor_mA", "x": cx, "y": 7} for cx in (5, 6, 7)],
        {"part": "c03_addon_tavern_table_2x1", "x": 5, "y": 7},

        # Forward Left 5w Night-Lantern Counter Tavern (`x=0..4, y=1..7`, deck_rows=2, baseline `y=7`)
        *_flat_parapet_deck(0, 1, 5, 2, timber_slabs, terracotta_parapet=True),
        {"part": "c14_roof_signboard_2x1", "x": 1, "y": 1},
        {
            "macro": "band_span",
            "x": 0, "y": 4, "w": 5,
            "left": "tc_band_oak_l",
            "mids": ["tc_band_oak_m"],
            "right": "tc_band_oak_r",
        },
        {"part": "c46_addon_veranda_lights_3x1", "x": 1, "y": 4},
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 5,
            "left": "wt_band_l",
            "mids": ["wt_band_m"],
            "right": "wt_band_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 5,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "c29_sign_soup_pot_1x1", "x": 0, "y": 6},
        {"part": "tc_win_casement_lit_1w", "x": 1, "y": 6},
        {"part": "cavity_double_2x2", "x": 2, "y": 6},
        {"part": "c46_addon_lantern_arch_2x2", "x": 2, "y": 6},
        {"part": "c03_addon_lantern_post_1x2", "x": 4, "y": 6},
    ]
    buildings.append({
        "id": "c46_night_lantern_noodle_bar",
        "name": "야간 등불 국수·심야식당 주점",
        "enName": "Night-Lantern Ramen & Noodle Counter Tavern",
        "description": "모락모락 육수 김이 피어오르는 주방 굴뚝과 따뜻한 전구 처마·등불 아치·국수 냄비 간판이 밤거리를 밝히는 심야 국수 카운터 선술집.",
        "cat": "town",
        "interior": ["tavern", "shop"],
        "tags": _tags(
            "town", "log", ["tavern", "shop"],
            "국수집", "심야식당", "라멘집", "야간주점", "포차", "카운터주점", "선술집",
            "noodle-bar", "ramen-tavern", "night-lantern", "izakaya", "counter-pub",
        ),
        "width": 8,
        "height": 8,
        "stamps": b13_stamps,
        "doorEvents": [_door_double(2, 6)],
    })

    # =========================================================================
    # 14. `c46_caravan_merchant_resthouse` — 대상 카라반 사막풍 여행숙소
    #     Merchant Caravan Rest-House (14x10, 2 doors -> large, cat="town")
    # =========================================================================
    b14_stamps: list[dict[str, Any]] = [
        # Recessed Right 5w Pack-Animal & Spice-Cargo Wing (`x=8..13` backing, visible `x=9..13`, baseline `y=8`)
        *_flat_parapet_deck(8, 3, 6, 2, sandstone_slabs, west_parapet=False, east_parapet=True, terracotta_parapet=True),
        {"part": "c20_roof_vine_arbor_3x1", "x": 10, "y": 4},
        *_sandstone_cornice_span(8, 6, 6),
        {
            "macro": "wall_span",
            "x": 8, "y": 7, "w": 6,
            "left": "cf_wall_sandstone_pmA",
            "mids": ["cf_wall_sandstone_pmB", "cf_wall_sandstone_pmA"],
            "right": "cf_wall_sandstone_pr",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 7},
        {"part": "cf_win_sandstone_2w", "x": 9, "y": 7},
        {"part": "cavity_single_1x2", "x": 12, "y": 7},
        {"part": "addon_lantern_lit", "x": 13, "y": 7},
        # Caravan cargo & trough apron (`x=9..12, y=9`, keeping `x=12` door approach paved & clear!)
        *[{"part": "c41_slab_sandstone_1x1", "x": cx, "y": 9} for cx in (9, 10, 11, 12)],
        {"part": "c02_addon_goods_crates_2x1", "x": 9, "y": 9},

        # Forward Left 9w 2F Terracotta-Domed Sandstone Caravanserai (`x=0..8, y=0..9`, baseline `y=9`)
        *_flat_parapet_deck(0, 1, 9, 2, sandstone_slabs, terracotta_parapet=True),
        {"part": "c26_roof_terracotta_dome_3x2", "x": 3, "y": 0},
        {"part": "c20_roof_cypress_urn_1x2", "x": 1, "y": 1},
        {"part": "c20_roof_cypress_urn_1x2", "x": 7, "y": 1},
        *_sandstone_cornice_span(0, 4, 9),
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 9,
            "left": "cf_wall_sandstone_l",
            "mids": ["cf_wall_sandstone_mA", "cf_wall_sandstone_mB"],
            "right": "cf_wall_sandstone_r",
        },
        {"part": "cf_win_sandstone_2w", "x": 1, "y": 5},
        {"part": "c41_win_corner_balcony_2w", "x": 4, "y": 5},
        {"part": "cf_win_sandstone_2w", "x": 6, "y": 5},
        *_sandstone_cornice_span(0, 7, 9),
        {"part": "c41_addon_stained_transom_2x1", "x": 4, "y": 7},
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 9,
            "left": "cf_wall_sandstone_pl",
            "mids": ["cf_wall_sandstone_pmA", "cf_wall_sandstone_pmB"],
            "right": "cf_wall_sandstone_pr",
        },
        {"part": "c17_sign_compass_map_1x1", "x": 0, "y": 8},
        {"part": "c26_loggia_arch_2x2", "x": 1, "y": 8},
        {"part": "c14_sign_tea_spice_1x1", "x": 3, "y": 8},
        {"part": "cavity_arch_2x2", "x": 4, "y": 8},
        {"part": "c26_loggia_arch_2x2", "x": 6, "y": 8},
        {"part": "c03_sign_inn_bed_1x1", "x": 8, "y": 8},
    ]
    buildings.append({
        "id": "c46_caravan_merchant_resthouse",
        "name": "대상 카라반 사막풍 여행숙소",
        "enName": "Merchant Caravan Rest-House",
        "description": "따뜻한 테라코타 돔과 아치 회랑·향신료 간판이 이국적인 2층 사암 카라반세라이 본관 옆으로 짐마차 화물 상자와 숙박 별채가 이어진 대상 여행숙소.",
        "cat": "town",
        "interior": ["inn", "stable", "shop"],
        "tags": _tags(
            "town", "harbourstone", ["inn", "stable", "shop"],
            "카라반세라이", "대상숙소", "상인여관", "사암여관", "교역숙소", "여관",
            "caravanserai", "merchant-resthouse", "caravan-inn", "oasis-inn",
        ),
        "width": 14,
        "height": 10,
        "stamps": b14_stamps,
        "doorEvents": [_door_arch(4, 8), _door_single(12, 7)],
    })

    # =========================================================================
    # 15. `c46_riverside_cider_tavern` — 강변 테라스 사과주 주점
    #     Riverside Terrace Cider Tavern (11x9, 1 door -> large, cat="harbour")
    # =========================================================================
    b15_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 6},
        # Recessed Left 4w Barrel-Pergola Cider-Press Wing (`x=0..4` backing, visible `x=0..3`, baseline `y=7`)
        *_flat_parapet_deck(0, 2, 5, 2, moss_slabs, west_parapet=True, east_parapet=False),
        {"part": "c46_roof_barrel_pergola_3x2", "x": 0, "y": 2},
        *_terra_eave_span(0, 5, 5, right_cap=False),
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 5,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_mA",
        },
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
        {"part": "mc_win_ivy_lit_2w", "x": 1, "y": 6},
        # Waterfront cider-press & mooring post quay apron (`x=0..3, y=8`)
        *[{"part": "c35_slab_seawall_granite_a", "x": cx, "y": 8} for cx in range(0, 4)],
        {"part": "c29_addon_cider_press_2x1", "x": 0, "y": 8},
        {"part": "c23_addon_mooring_posts_2x1", "x": 2, "y": 8},

        # Forward Right 7w 2F Mossy-Slate & Stucco Waterfront Cider Tavern (`x=4..10, y=0..8`, baseline `y=8`)
        {"part": "mc_chimney_1x2", "x": 9, "y": 0},
        {
            "macro": "ridge_span",
            "x": 4, "y": 1, "w": 7,
            "left": "mc_roof_l",
            "mids": ["mc_roof_mA", "mc_roof_mB", "mc_roof_mA"],
            "right": "mc_roof_r",
        },
        {
            "macro": "wall_span",
            "x": 4, "y": 4, "w": 7,
            "left": "mc_wall_stucco2f_l",
            "mids": ["mc_wall_stucco2f_mA", "mc_wall_stucco2f_mB"],
            "right": "mc_wall_stucco2f_r",
        },
        {"part": "c23_win_canal_balcony_2w", "x": 5, "y": 4},
        {"part": "mc_win_ivy_lit_2w", "x": 8, "y": 4},
        {
            "macro": "band_span",
            "x": 4, "y": 6, "w": 7,
            "left": "mc_band_l",
            "mids": ["mc_band_m"],
            "right": "mc_band_r",
        },
        {"part": "c46_addon_veranda_lights_3x1", "x": 5, "y": 6},
        {
            "macro": "wall_span",
            "x": 4, "y": 7, "w": 7,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "c29_sign_honey_bee_1x1", "x": 4, "y": 7},
        {"part": "tc_win_casement_lit_1w", "x": 5, "y": 7},
        {"part": "cavity_double_2x2", "x": 6, "y": 7},
        {"part": "c03_win_warm_hearth_2w", "x": 8, "y": 7},
        {"part": "c03_sign_wine_cask_1x1", "x": 10, "y": 7},
    ]
    buildings.append({
        "id": "c46_riverside_cider_tavern",
        "name": "강변 테라스 사과주 주점",
        "enName": "Riverside Terrace Cider Tavern",
        "description": "이끼 낀 청석 지붕과 전구 베란다를 갖춘 강변 회벽 본채 옆으로 사과 착즙기와 계류 말뚝·옥상 오크통 페르골라 테라스가 펼쳐진 수변 사이더 주점.",
        "cat": "harbour",
        "interior": ["tavern", "brewery"],
        "tags": _tags(
            "harbour", "halftimber", ["tavern", "brewery"],
            "사과주점", "사이더주점", "강변주점", "수변테라스", "양조주점", "주점",
            "cider-tavern", "riverside-pub", "waterfront-terrace", "cider-mill",
        ),
        "width": 11,
        "height": 9,
        "stamps": b15_stamps,
        "doorEvents": [_door_double(6, 7)],
    })

    # =========================================================================
    # 16. `c46_alley_speakeasy_pub` — 뒷골목 6×9 밀주 선술집
    #     Narrow 6x9 Alleyway Speakeasy Pub (6x9, 1 door -> medium, cat="town")
    # =========================================================================
    b16_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 5},
        # Recessed Right 2w Smuggler Keg-Vault Bay (`x=3..5` backing, visible `x=4..5`, baseline `y=7`)
        *_flat_parapet_deck(3, 2, 3, 2, slate_slabs, west_parapet=False, east_parapet=True),
        {"part": "c37_chimney_stovepipe_1x2", "x": 5, "y": 1},
        *_slate_eave_span(3, 5, 3, right_cap=True),
        {
            "macro": "wall_span",
            "x": 3, "y": 6, "w": 3,
            "left": "bg_wall_slate1f_mA",
            "mids": ["bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
        {"part": "tw_win_arrow_slit_1w", "x": 5, "y": 6},
        # Hidden alley cellar stairs & stacked smuggler kegs (`x=4..5, y=7..8`)
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 7},
        {"part": "tc2_courtyard_floor_mB", "x": 4, "y": 8},
        {"part": "tc2_courtyard_floor_mA", "x": 5, "y": 8},
        {"part": "c46_addon_cellar_kegs_2x2", "x": 4, "y": 7},

        # Forward Left 4w Tall Narrow Slate-Gable Alley Speakeasy (`x=0..3, y=0..8`, baseline `y=8`)
        {"part": "nr_gable_cap_slate_4w", "x": 0, "y": 0},
        {"part": "nr_gable_front_slate_4w", "x": 0, "y": 2},
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 4,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "c39_win_fire_escape_2w", "x": 1, "y": 5},
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 4,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "c28_sign_dagger_hood_1x1", "x": 0, "y": 7},
        {"part": "win_single_dark", "x": 1, "y": 7},
        {"part": "cavity_single_1x2", "x": 2, "y": 7},
        {"part": "addon_lantern_lit", "x": 3, "y": 7},
    ]
    buildings.append({
        "id": "c46_alley_speakeasy_pub",
        "name": "뒷골목 6×9 밀주 선술집",
        "enName": "Narrow 6x9 Alleyway Speakeasy Pub",
        "description": "가파른 청슬레이트 좁은 박공과 비상계단 창문 아래 단검 후드 암호 간판·외등 하나만 켜진 6x9 협소 뒷골목 밀주 선술집과 지하 술통 반입구.",
        "cat": "town",
        "interior": ["tavern"],
        "tags": _tags(
            "town", "violetslate", ["tavern"],
            "밀주점", "스피크이지", "뒷골목주점", "협소주점", "은밀한술집", "선술집", "6x9",
            "speakeasy", "alley-pub", "narrow-pub", "smuggler-tavern", "back-alley",
        ),
        "width": 6,
        "height": 9,
        "stamps": b16_stamps,
        "doorEvents": [_door_single(2, 7)],
    })

    # =========================================================================
    # 17. `c46_mansard_boutique_hotel` — 망사르드 그랜드 부티크 호텔
    #     Mansard-Roof Grand Boutique Hotel (13x10, 1 door -> large, cat="town")
    # =========================================================================
    b17_stamps: list[dict[str, Any]] = [
        # Recessed 13w Haussmannian Mansard Wings (`x=0..12, y=1..8`, deck_rows=2, baseline `y=8`)
        *_mansard_crown(0, 1, 13, 2, slate_slabs),
        {"part": "c24_iron_cresting_2x1", "x": 1, "y": 1},
        {"part": "c24_iron_cresting_2x1", "x": 10, "y": 1},
        {"part": "c24_mansard_dormer_2x2", "x": 1, "y": 4},
        {"part": "c24_mansard_dormer_2x2", "x": 10, "y": 4},
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 13,
            "left": "sl_band_cornice_l",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 13,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 10, "y": 7},
        # Sidewalk bistro umbrella terraces flanking central pavilion (`x=1..2` & `x=10..11`, `y=9`)
        *[{"part": "c15_slab_marble_1x1", "x": cx, "y": 9} for cx in (1, 2, 10, 11)],
        {"part": "c46_addon_bistro_umbrella_2x2", "x": 1, "y": 8},
        {"part": "c46_addon_bistro_umbrella_2x2", "x": 10, "y": 8},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 7},

        # Forward-Projecting (+1 tile south to `y=9`!) 5w Central Grand Hotel Pavilion (`x=4..8, y=0..9`)
        *_mansard_crown(4, 0, 5, 2, copper_slabs),
        {"part": "c41_crown_copper_lantern_3x2", "x": 5, "y": 0},
        {
            "macro": "wall_span",
            "x": 4, "y": 5, "w": 5,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "c08_win_french_balcony_2w", "x": 5, "y": 5},
        {"part": "c39_addon_lamp_bracket_1x2", "x": 7, "y": 5},
        {
            "macro": "band_span",
            "x": 4, "y": 7, "w": 5,
            "left": "rm_band_l",
            "mids": ["rm_band_m"],
            "right": "rm_band_r",
        },
        {
            "macro": "wall_span",
            "x": 4, "y": 8, "w": 5,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c24_sign_brasserie_1x1", "x": 4, "y": 8},
        {"part": "rm_cavity_marble_2x2", "x": 5, "y": 8},
        {"part": "c46_addon_lantern_arch_2x2", "x": 5, "y": 8},
        {"part": "c03_sign_inn_bed_1x1", "x": 8, "y": 8},
    ]
    buildings.append({
        "id": "c46_mansard_boutique_hotel",
        "name": "망사르드 그랜드 부티크 호텔",
        "enName": "Mansard-Roof Grand Boutique Hotel",
        "description": "연철 크레스팅을 두른 파리지앵 망사르드 지붕과 청동 채광 큐폴라, 프렌치 발코니·등불 아치 현관과 노천 브라세리 파라솔석을 갖춘 그랜드 부티크 호텔.",
        "cat": "town",
        "interior": ["inn", "tavern"],
        "tags": _tags(
            "town", "violetslate", ["inn", "tavern"],
            "부티크호텔", "망사르드호텔", "그랜드호텔", "브라세리", "귀족호텔", "숙소",
            "mansard-hotel", "boutique-hotel", "grand-hotel", "brasserie", "haussmann",
        ),
        "width": 13,
        "height": 10,
        "stamps": b17_stamps,
        "doorEvents": [_door_arch(5, 8, cavity="rm_cavity_marble_2x2")],
    })

    # =========================================================================
    # 18. `c46_terracotta_coastal_taverna` — 테라코타 지붕 해안 타베르나
    #     Terracotta-Roof Coastal Taverna (11x9, 1 door -> large, cat="harbour")
    # =========================================================================
    b18_stamps: list[dict[str, Any]] = [
        # Recessed Right 4w Whitewash Vine-Pergola Sea Terrace (`x=6..10` backing, visible `x=7..10`, baseline `y=7`)
        *_flat_parapet_deck(6, 2, 5, 2, whitewash_slabs, west_parapet=False, east_parapet=True, terracotta_parapet=True),
        {"part": "c41_roof_pergola_vines_3x2", "x": 7, "y": 2},
        *_terra_eave_span(6, 5, 5, right_cap=True),
        {
            "macro": "wall_span",
            "x": 6, "y": 6, "w": 5,
            "left": "c26_wall_stucco_m",
            "mids": ["c26_wall_stucco_m"],
            "right": "c26_wall_stucco_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
        {"part": "c26_win_blue_shutter_2w", "x": 8, "y": 6},
        # Coastal citrus & amphora patio (`x=7..10, y=8`)
        *[{"part": "c18_slab_whitewash_a" if cx % 2 == 0 else "c18_slab_whitewash_b", "x": cx, "y": 8} for cx in range(7, 11)],
        {"part": "c26_addon_amphora_citrus_2x1", "x": 8, "y": 8},

        # Forward Left 7w 2F Terracotta-Roof & Blue-Shutter Coastal Taverna (`x=0..6, y=0..8`, baseline `y=8`)
        {"part": "ci_chimney_hearth_2x2", "x": 1, "y": 0},
        {
            "macro": "ridge_span",
            "x": 0, "y": 1, "w": 7,
            "left": "ci_roof_hip_l",
            "mids": ["ci_roof_hip_mA", "ci_roof_hip_mB", "ci_roof_hip_mA"],
            "right": "ci_roof_hip_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 7,
            "left": "c26_wall_stucco_l",
            "mids": ["c26_wall_stucco_m"],
            "right": "c26_wall_stucco_r",
        },
        {"part": "c26_win_blue_shutter_2w", "x": 1, "y": 4},
        {"part": "c26_win_blue_shutter_2w", "x": 4, "y": 4},
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 7,
            "left": "tc2_frieze_plaster_l",
            "mids": ["tc2_frieze_plaster_mA", "tc2_frieze_plaster_mB"],
            "right": "tc2_frieze_plaster_r",
        },
        {"part": "c46_addon_veranda_lights_3x1", "x": 2, "y": 6},
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 7,
            "left": "c26_wall_stucco_l",
            "mids": ["c26_wall_stucco_m"],
            "right": "c26_wall_stucco_r",
        },
        {"part": "c06_sign_fish_1x1", "x": 0, "y": 7},
        {"part": "c18_win_blue_shutter_2w", "x": 1, "y": 7},
        {"part": "cavity_arch_2x2", "x": 3, "y": 7},
        {"part": "c26_sign_olive_wine_1x1", "x": 5, "y": 7},
        {"part": "addon_lantern_lit", "x": 6, "y": 7},
    ]
    buildings.append({
        "id": "c46_terracotta_coastal_taverna",
        "name": "테라코타 지붕 해안 타베르나",
        "enName": "Terracotta-Roof Coastal Taverna",
        "description": "주황 테라코타 지붕과 눈부신 백회 벽체·코발트 덧문·전구 발코니 아래 올리브 와인·해산물 간판과 레몬 암포라 테라스가 어우러진 지중해풍 해안 타베르나.",
        "cat": "harbour",
        "interior": ["tavern", "inn"],
        "tags": _tags(
            "harbour", "harbourstone", ["tavern", "inn"],
            "타베르나", "해안주점", "지중해주점", "테라코타지붕", "해산물식당", "백회벽", "항구",
            "taverna", "coastal-taverna", "mediterranean", "terracotta-roof", "seaside-inn",
        ),
        "width": 11,
        "height": 9,
        "stamps": b18_stamps,
        "doorEvents": [_door_arch(3, 7)],
    })

    # =========================================================================
    # 19. `c46_twingable_hunters_tavern` — 쌍박공 사냥꾼 대선술집
    #     Twin-Gable Hunter's Tavern (12x10, 1 door -> large, cat="town")
    # =========================================================================
    b19_stamps: list[dict[str, Any]] = [
        # Recessed Central 4w Hearth Hall (`x=3..8` backing, visible `x=4..7`, `y=2..8`)
        {"part": "ci_chimney_hearth_2x2", "x": 5, "y": 1},
        {
            "macro": "ridge_span",
            "x": 2, "y": 2, "w": 8,
            "left": "wt_roof_l",
            "mids": ["wt_roof_mA", "wt_roof_mB", "wt_roof_mA", "wt_roof_mB"],
            "right": "wt_roof_r",
        },
        {"part": "tg_courtyard_roof_shadow_l_2x3", "x": 3, "y": 2},
        {
            "macro": "wall_span",
            "x": 3, "y": 5, "w": 6,
            "left": "nr_wall_plank2f_mA",
            "mids": ["nr_wall_plank2f_mB", "nr_wall_plank2f_mA"],
            "right": "nr_wall_plank2f_mB",
        },
        {"part": "c03_win_warm_hearth_2w", "x": 5, "y": 5},
        {"part": "c03_balcony_oak_4x1", "x": 4, "y": 6},
        {
            "macro": "wall_span",
            "x": 3, "y": 7, "w": 6,
            "left": "wt_wall_cobble1f_mA",
            "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"],
            "right": "wt_wall_cobble1f_mB",
        },
        {"part": "tg_courtyard_wall_shadow_l_1x3", "x": 4, "y": 6},
        {"part": "c46_sign_roast_hearth_1x1", "x": 4, "y": 7},
        {"part": "cavity_double_2x2", "x": 5, "y": 7},
        {"part": "c31_sign_antler_1x1", "x": 7, "y": 7},
        # Walkable Paved Hunter's Forecourt (`x=4..7, y=9`, central `x=5..6` clear!)
        *[{"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 9} for cx in range(4, 8)],
        {"part": "c03_addon_lantern_post_1x2", "x": 4, "y": 8},
        {"part": "c03_addon_lantern_post_1x2", "x": 7, "y": 8},

        # Forward West 4w Timber-Gable Trophy Wing (`x=0..3, y=0..9`, baseline `y=9`)
        {"part": "nr_gable_cap_wood_4w", "x": 0, "y": 0},
        {"part": "nr_gable_slope_wood_4w", "x": 0, "y": 2},
        {"part": "nr_gable_front_wood_4w", "x": 0, "y": 3},
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 4,
            "left": "nr_wall_plank2f_l",
            "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
            "right": "nr_wall_plank2f_r",
        },
        {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 6},
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 4,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "wt_win_timber_lit_2w", "x": 1, "y": 8},

        # Forward East 4w Timber-Gable Trophy Wing (`x=8..11, y=0..9`, baseline `y=9`)
        {"part": "nr_gable_cap_wood_4w", "x": 8, "y": 0},
        {"part": "nr_gable_slope_wood_4w", "x": 8, "y": 2},
        {"part": "nr_gable_front_wood_4w", "x": 8, "y": 3},
        {
            "macro": "wall_span",
            "x": 8, "y": 6, "w": 4,
            "left": "nr_wall_plank2f_l",
            "mids": ["nr_wall_plank2f_mB", "nr_wall_plank2f_mA"],
            "right": "nr_wall_plank2f_r",
        },
        {"part": "c03_win_warm_hearth_2w", "x": 9, "y": 6},
        {
            "macro": "wall_span",
            "x": 8, "y": 8, "w": 4,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "wt_win_timber_lit_2w", "x": 9, "y": 8},
        {"part": "c31_addon_wood_chop_2x1", "x": 9, "y": 9},
    ]
    buildings.append({
        "id": "c46_twingable_hunters_tavern",
        "name": "쌍박공 사냥꾼 대선술집",
        "enName": "Twin-Gable Hunter's Tavern",
        "description": "중후한 쌍둥이 목조 박공 날개채 사이 화덕 굴뚝과 멧돼지 통구이·사슴뿔 간판, 장작 패는 그루터기가 어우러진 027 계보 사냥꾼 대선술집.",
        "cat": "town",
        "interior": ["tavern", "inn"],
        "tags": _tags(
            "town", "log", ["tavern", "inn"],
            "사냥꾼주점", "쌍박공", "통구이주점", "수렵선술집", "산림여관", "주점", "027",
            "hunters-tavern", "twin-gable", "boar-roast", "lodge-tavern",
        ),
        "width": 12,
        "height": 10,
        "stamps": b19_stamps,
        "doorEvents": [_door_double(5, 7)],
    })

    # =========================================================================
    # 20. `c46_royal_postroad_flagship_inn` — 왕립 역참대로 플래그십 대여관
    #     Grand Royal Post-Road Flagship Inn (15x11, 1 door -> xlarge, cat="town")
    #     Featured Animated GIF (`featured_gif_index=19`)!
    # =========================================================================
    b20_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 9, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 9},
        {"part": "bg_wall_slate1f_mA", "x": 9, "y": 9},

        # Recessed 15w 2-Story Royal Slate & Half-Timber Grand Wings (`x=0..14, y=2..9`, deck_rows=2, baseline `y=9`)
        *_flat_parapet_deck(0, 2, 15, 2, slate_slabs),
        {"part": "c11_roof_chimney_flat_1x2", "x": 0, "y": 1},
        {"part": "c11_roof_chimney_flat_1x2", "x": 14, "y": 1},
        {"part": "c41_roof_cafe_umbrellas_3x2", "x": 1, "y": 2},
        {"part": "c46_roof_barrel_pergola_3x2", "x": 11, "y": 2},
        *_slate_eave_span(0, 5, 15, right_cap=True),
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 15,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 6},
        {"part": "c03_balcony_oak_3x2", "x": 1, "y": 6},
        {"part": "c03_win_warm_hearth_2w", "x": 11, "y": 6},
        {"part": "c03_balcony_oak_3x2", "x": 11, "y": 6},
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 15,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "tc_win_leaded_tavern_2w", "x": 1, "y": 8},
        {"part": "c07_sign_post_horn_1x1", "x": 3, "y": 8},
        {"part": "c46_sign_roast_hearth_1x1", "x": 10, "y": 8},
        {"part": "tc_win_leaded_tavern_2w", "x": 12, "y": 8},
        # Paved West Bistro Patio (`x=1..3, y=10`) & East Royal Wine-Vault Forecourt (`x=10..13, y=10`)
        *[{"part": "c41_slab_sandstone_1x1", "x": cx, "y": 10} for cx in (1, 2, 3, 10, 11, 12, 13)],
        {"part": "c46_addon_bistro_umbrella_2x2", "x": 1, "y": 9},
        {"part": "c46_addon_cellar_kegs_2x2", "x": 11, "y": 9},
        # Vertical AO shadow seams cast by forward 6w central flagship pavilion (`x=4..9`)
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 8},

        # Forward-Projecting (+1 tile south to `y=10`!) 6w 3-Story Central Flagship Pavilion (`x=4..9, y=0..10`)
        *_flat_parapet_deck(4, 0, 6, 2, copper_slabs, marble_parapet=True),
        {"part": "c41_crown_copper_lantern_3x2", "x": 5, "y": 0},
        *_sandstone_cornice_span(4, 3, 6),
        {
            "macro": "wall_span",
            "x": 4, "y": 4, "w": 6,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"],
            "right": "ge_wall_stone_r",
        },
        {"part": "c33_banner_velvet_gold_1x2", "x": 4, "y": 4},
        {"part": "cg_win_civic_council_2w", "x": 6, "y": 4},
        {"part": "c33_banner_velvet_gold_1x2", "x": 9, "y": 4},
        {
            "macro": "wall_span",
            "x": 4, "y": 6, "w": 6,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tc_win_flowerbox_lit_2w", "x": 5, "y": 6},
        {"part": "tc_win_flowerbox_lit_2w", "x": 7, "y": 6},
        {"part": "c46_addon_veranda_lights_3x1", "x": 5, "y": 7},
        {
            "macro": "band_span",
            "x": 4, "y": 8, "w": 6,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {"part": "c33_crest_crown_2x1", "x": 6, "y": 8},
        {
            "macro": "wall_span",
            "x": 4, "y": 9, "w": 6,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "c03_sign_inn_bed_1x1", "x": 4, "y": 9},
        {"part": "ge_portico_col_1x2", "x": 5, "y": 9},
        {"part": "cavity_double_2x2", "x": 6, "y": 9},
        {"part": "c46_addon_lantern_arch_2x2", "x": 6, "y": 9},
        {"part": "ge_portico_col_1x2", "x": 8, "y": 9},
        {"part": "c03_sign_mug_1x1", "x": 9, "y": 9},
    ]
    buildings.append({
        "id": "c46_royal_postroad_flagship_inn",
        "name": "왕립 역참대로 플래그십 대여관",
        "enName": "Grand Royal Post-Road Flagship Inn",
        "description": "청동 채광 큐폴라와 왕관 문장·등불 아치 열주 현관이 당당히 전진한 3층 중앙 본관 양옆으로 참나무 발코니 객실익, 노천 파라솔석과 오크통 페르골라가 총망라된 15x11 왕립 플래그십 대여관.",
        "cat": "town",
        "interior": ["inn", "tavern", "stable"],
        "tags": _tags(
            "town", "halftimber", ["inn", "tavern", "stable"],
            "왕립대여관", "플래그십여관", "특급호텔", "역참대여관", "그랜드인", "대여관", "주점",
            "flagship-inn", "royal-inn", "post-road-inn", "grand-inn", "xlarge-inn",
        ),
        "width": 15,
        "height": 11,
        "stamps": b20_stamps,
        "doorEvents": [_door_double(6, 9)],
    })

    return buildings


def _run_anti_prosecutor_audit(buildings: list[dict[str, Any]], lib: UnifiedPartLibrary) -> None:
    """Strict Anti-Prosecutor Zero-Defect Structural Audit across all 20 buildings."""
    assert len(buildings) == 20, f"Expected EXACTLY 20 buildings, got {len(buildings)}"
    allowed_cats = {"town", "harbour"}
    allowed_interiors = {"inn", "tavern", "brewery", "shop", "stable", "house"}
    seen_ids: set[str] = set()

    for b in buildings:
        bid = b["id"]
        assert bid.startswith("c46_") and bid not in seen_ids, f"Invalid/duplicate id: {bid}"
        seen_ids.add(bid)
        assert b["cat"] in allowed_cats, f"{bid}: invalid cat {b['cat']}"
        assert set(b["interior"]).issubset(allowed_interiors) and len(b["interior"]) >= 1, (
            f"{bid}: invalid interiors {b['interior']}"
        )
        tw, th = int(b["width"]), int(b["height"])
        doors = b.get("doorEvents") or []
        assert len(doors) >= 1, f"{bid}: must have at least 1 door"

        # Check stamp bounds & verify every column with roof/wall reaches a grounded baseline without mid-column holes
        from building_gen.assemble import _expand_macro
        col_struct_rows: list[set[int]] = [set() for _ in range(tw)]
        col_any_rows: list[set[int]] = [set() for _ in range(tw)]
        for op in b["stamps"]:
            for st in _expand_macro(op):
                pid = st["part"]
                im = lib.part_images[pid]
                role = lib.part_roles[pid]
                pw, ph = im.width // 16, im.height // 16
                sx, sy = int(st["x"]), int(st["y"])
                assert 0 <= sx and sx + pw <= tw and 0 <= sy and sy + ph <= th, (
                    f"{bid}: stamp {pid}@({sx},{sy}) {pw}x{ph} out of {tw}x{th} bounds!"
                )
                for dy, row_cells in enumerate(lib.part_cells[pid]):
                    for dx, entry in enumerate(row_cells):
                        if entry is not None:
                            col_any_rows[sx + dx].add(sy + dy)
                            if entry[1] or role == "structural":
                                col_struct_rows[sx + dx].add(sy + dy)

        for cx in range(tw):
            assert col_struct_rows[cx], f"{bid}: column {cx} has no structural cells!"
            ymin, ymax = min(col_struct_rows[cx]), max(col_struct_rows[cx])
            # Ensure no vertical empty holes inside the structural column span
            missing = set(range(ymin, ymax + 1)) - col_any_rows[cx]
            assert not missing, f"{bid}: column {cx} has internal structural gap at rows {sorted(missing)}"
            # Grounded check: every structural column bottom reaches at least th-2 (recessed wing) or th-1
            assert ymax >= th - 2, f"{bid}: floating column {cx} ends at y={ymax} in {tw}x{th}"

        for d in doors:
            dx, dy, dw, dh = int(d["x"]), int(d["y"]), int(d["w"]), int(d["h"])
            door_bot = dy + dh - 1
            assert door_bot >= th - 4, f"{bid}: floating door at ({dx},{dy})"
            for sy_step in range(door_bot + 1, th):
                for k in range(dw):
                    assert sy_step in col_any_rows[dx + k], (
                        f"{bid}: recessed door ({dx},{dy}) missing paved approach cell at ({dx+k},{sy_step})"
                    )


def main() -> None:
    new_parts = author_c46_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_20_hospitality_buildings()
    _run_anti_prosecutor_audit(buildings, lib)
    pack_doc = emit_pack_outputs(
        "cat46_inns_taverns_cafes_20",
        "여관·주점·비어가든·루프탑카페·호스텔 20종",
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=19,
    )
    for b in pack_doc["buildings"]:
        prev_fp = OUT_DIR / b["preview"]
        assert prev_fp.is_file(), f"Missing preview {prev_fp}"
    tiers = [f"{i+1:02d}. {b['id']} ({b['width']}x{b['height']}, {b['tier']}, {b['cat']})" for i, b in enumerate(pack_doc["buildings"])]
    print(
        f"[cat46_inns_taverns_cafes_20] OK: new_parts={len(new_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}\n  "
        + "\n  ".join(tiers)
    )


if __name__ == "__main__":
    main()
