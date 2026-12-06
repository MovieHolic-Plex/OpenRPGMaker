#!/usr/bin/env python3
"""Category 03 (`cat03_inns_taverns` — 여관·주점·숙박 10종) Builder for 100-Type Modular Beodeul Catalog.

Authors 8 new 16px-grid hospitality/tavern modular overlay parts (`c03_*`) locked to the
91-color `beodeul-city.json` palette (`pv=0`, `av=0`, `#000000=0px`), then assembles 10
genuinely distinct 2-layer RPG Maker inn, tavern, hostel, beer-garden, lodge & hotel buildings.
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

OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100/cat03_inns_taverns"
PARTS_DIR = OUT_DIR / "parts"

TR = (0, 0, 0, 0)

# Locked 91-color Beodeul City palette tokens (verified via `pal_color`)
C_OUT_WARM = pal_color("#130d06")
C_OUT_DARK = pal_color("#1e150a")
C_IRON_0 = pal_color("#262729")
C_IRON_1 = pal_color("#37383c")
C_IRON_2 = pal_color("#4b4b52")
C_IRON_3 = pal_color("#5a5b62")
C_IRON_HI = pal_color("#777579")
C_STEEL_HI = pal_color("#929391")

C_WOOD_0 = pal_color("#22150c")
C_WOOD_1 = pal_color("#312210")
C_WOOD_2 = pal_color("#452a17")
C_WOOD_3 = pal_color("#573921")
C_WOOD_4 = pal_color("#653f23")
C_WOOD_5 = pal_color("#744c2a")
C_WOOD_6 = pal_color("#885a26")
C_WOOD_7 = pal_color("#9b5d2b")
C_WOOD_8 = pal_color("#ae6930")
C_WOOD_HI = pal_color("#c69250")

C_AMBER_DEEP = pal_color("#ba7033")
C_AMBER_MID = pal_color("#c97a33")
C_GOLD = pal_color("#fbc10d")
C_GOLD_SOFT = pal_color("#f0df97")
C_WHITE = pal_color("#f7fdff")
C_CREAM = pal_color("#dee0dd")
C_FOAM_SHD = pal_color("#d9d2be")
C_PLASTER_LT = pal_color("#ebd5c5")
C_PLASTER_MD = pal_color("#c8b5a8")
C_STONE_LT = pal_color("#c4c6c3")
C_STONE_MD = pal_color("#a8aaa7")

C_NAVY_0 = pal_color("#071528")
C_NAVY_1 = pal_color("#201e45")
C_NAVY_2 = pal_color("#212d42")
C_INDIGO = pal_color("#2e2b66")
C_VIOLET = pal_color("#524cb1")
C_LILAC = pal_color("#cbc6e5")

C_WINE_0 = pal_color("#341826")
C_WINE_1 = pal_color("#4d2338")
C_WINE_2 = pal_color("#5f2b45")
C_WINE_3 = pal_color("#6b3356")
C_RED_DK = pal_color("#6b2c2b")
C_RED_MD = pal_color("#7f3433")
C_RED_HI = pal_color("#923b3a")

C_GREEN_0 = pal_color("#3f723e")
C_GREEN_1 = pal_color("#618c3b")
C_GREEN_2 = pal_color("#729c44")
C_GREEN_HI = pal_color("#8bb14e")


class PixelCanvas:
    """Tiny deterministic RGBA pixel helper on 16px modular grids."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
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
        # Ensure every 16x16 sub-cell retains transparent margin pixels so 2-layer compiler keeps it on `upper`
        for ty in range(self.h // 16):
            for tx in range(self.w // 16):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), f"Cell ({tx},{ty}) is 100% opaque; overlay must have transparent pixels"
        return Image.fromarray(self.arr, mode="RGBA")


def _paint_hanging_bracket(cv: PixelCanvas, *, gold_tip: bool = False, leaf_accent: bool = False) -> None:
    """Shared wrought-iron wall-mount tavern sign bracket along top of a 16x16 cell."""
    # Left wall mounting plate (x=1..2, y=1..6) + horizontal iron arm (x=2..13, y=2)
    cv.vline(1, 1, 6, C_IRON_0)
    cv.vline(2, 2, 5, C_IRON_2)
    cv.hline(2, 13, 2, C_IRON_1)
    cv.hline(3, 12, 1, C_IRON_3)
    # Decorative scroll curl + finial tip
    cv.px(3, 3, C_IRON_2)
    cv.px(4, 3, C_IRON_0)
    cv.px(13, 1, C_IRON_2)
    cv.px(14, 2, C_GOLD if gold_tip else C_IRON_HI)
    cv.px(13, 3, C_IRON_0)
    if leaf_accent:
        cv.px(7, 1, C_GREEN_1)
        cv.px(8, 1, C_GREEN_HI)
    # Twin short iron chains at x=5 and x=10 (y=3)
    cv.px(5, 3, C_STEEL_HI)
    cv.px(10, 3, C_STEEL_HI)


def make_sign_mug_1x1() -> Image.Image:
    """`c03_sign_mug_1x1`: Hanging oak tavern sign with frothy golden-amber beer mug (`1x1`)."""
    cv = PixelCanvas(1, 1)
    _paint_hanging_bracket(cv, gold_tip=True)

    # Beveled oak signboard frame (x=2..13, y=4..13) + 1px drop shadow
    cv.rect(2, 4, 13, 13, C_NAVY_1)
    cv.hline(2, 13, 4, C_WOOD_7)
    cv.hline(2, 13, 13, C_WOOD_2)
    cv.vline(2, 4, 13, C_WOOD_6)
    cv.vline(13, 4, 13, C_WOOD_2)
    cv.px(2, 4, C_WOOD_1)
    cv.px(13, 4, C_WOOD_1)
    cv.px(2, 13, C_WOOD_1)
    cv.px(13, 13, C_WOOD_1)
    # Inner navy background shading
    cv.hline(3, 12, 5, C_NAVY_0)
    cv.hline(3, 12, 12, C_NAVY_2)

    # Frothy beer mug: body x=5..9, y=7..12; mug handle x=10..11, y=8..11; foam head x=4..10, y=5..7
    cv.rect(5, 8, 9, 11, C_GOLD)
    cv.vline(5, 8, 11, C_GOLD_SOFT)
    cv.vline(8, 8, 11, C_AMBER_MID)
    cv.vline(9, 8, 11, C_WOOD_7)
    cv.hline(5, 9, 12, C_WOOD_4)
    # Handle
    cv.px(10, 8, C_GOLD_SOFT)
    cv.px(11, 9, C_GOLD)
    cv.px(11, 10, C_AMBER_MID)
    cv.px(10, 11, C_WOOD_6)
    # Creamy overflowing beer foam
    cv.hline(5, 9, 6, C_WHITE)
    cv.hline(4, 9, 7, C_CREAM)
    cv.px(6, 5, C_WHITE)
    cv.px(7, 5, C_WHITE)
    cv.px(8, 5, C_FOAM_SHD)
    cv.px(4, 8, C_WHITE)  # drip of foam down left rim

    # Crisp 1px wall drop shadow
    cv.hline(3, 14, 14, C_OUT_DARK)
    cv.vline(14, 5, 14, C_OUT_DARK)
    return cv.to_image()


def make_sign_inn_bed_1x1() -> Image.Image:
    """`c03_sign_inn_bed_1x1`: Hanging midnight-blue inn shield sign with golden crescent moon & cozy bed (`1x1`)."""
    cv = PixelCanvas(1, 1)
    _paint_hanging_bracket(cv, gold_tip=True)

    # Shield-cut gilded signboard (x=2..13, y=4..13, tapered bottom corners)
    cv.rect(2, 4, 13, 12, C_NAVY_0)
    cv.hline(3, 12, 13, C_NAVY_0)
    # Warm brass/oak border
    cv.hline(2, 13, 4, C_WOOD_HI)
    cv.vline(2, 5, 11, C_WOOD_8)
    cv.vline(13, 5, 11, C_WOOD_5)
    cv.px(3, 12, C_WOOD_8)
    cv.px(12, 12, C_WOOD_5)
    cv.hline(4, 11, 13, C_WOOD_4)
    # Inner indigo night sky gradient
    cv.rect(3, 5, 12, 9, C_NAVY_1)
    cv.hline(3, 12, 8, C_INDIGO)

    # Golden crescent moon (x=4..7, y=5..9) + twinkling star (x=10, y=6)
    for mx, my, mc in (
        (5, 5, C_GOLD_SOFT), (6, 5, C_GOLD),
        (4, 6, C_WHITE), (5, 6, C_GOLD_SOFT),
        (4, 7, C_GOLD_SOFT), (5, 7, C_GOLD),
        (5, 8, C_GOLD), (6, 8, C_AMBER_MID),
    ):
        cv.px(mx, my, mc)
    cv.px(10, 6, C_WHITE)
    cv.px(9, 6, C_GOLD_SOFT)
    cv.px(10, 7, C_GOLD)

    # Cozy miniature wooden bed emblem at bottom (x=4..11, y=9..12)
    cv.vline(4, 9, 11, C_WOOD_HI)   # headboard
    cv.vline(11, 10, 11, C_WOOD_7)  # footboard
    cv.px(5, 10, C_WHITE)           # fluffy white pillow
    cv.px(6, 10, C_CREAM)
    cv.hline(7, 10, 10, C_RED_HI)   # warm red inn quilt
    cv.hline(5, 10, 11, C_RED_MD)

    # Drop shadow
    cv.vline(14, 5, 12, C_OUT_DARK)
    cv.hline(4, 12, 14, C_OUT_DARK)
    return cv.to_image()


def make_sign_wine_cask_1x1() -> Image.Image:
    """`c03_sign_wine_cask_1x1`: Hanging wine tavern sign with purple grape cluster & oak cask (`1x1`)."""
    cv = PixelCanvas(1, 1)
    _paint_hanging_bracket(cv, gold_tip=False, leaf_accent=True)

    # Cream parchment & dark-oak tavern signboard (x=2..13, y=4..13)
    cv.rect(2, 4, 13, 13, C_PLASTER_LT)
    cv.hline(3, 12, 12, C_PLASTER_MD)
    cv.hline(2, 13, 4, C_WOOD_5)
    cv.hline(2, 13, 13, C_WOOD_2)
    cv.vline(2, 4, 13, C_WOOD_4)
    cv.vline(13, 4, 13, C_WOOD_1)

    # Green vine leaves at top-left (x=4..7, y=5..6)
    cv.px(5, 5, C_GREEN_0)
    cv.px(6, 5, C_GREEN_2)
    cv.px(4, 6, C_GREEN_1)
    cv.px(7, 6, C_GREEN_HI)

    # Rich burgundy/violet grape cluster (x=4..8, y=7..11)
    grape_pts = [
        (4, 7, C_WINE_2), (5, 7, C_VIOLET), (6, 7, C_LILAC), (7, 7, C_WINE_3),
        (4, 8, C_WINE_1), (5, 8, C_WINE_3), (6, 8, C_WINE_2), (7, 8, C_WINE_0),
        (5, 9, C_VIOLET), (6, 9, C_WINE_3), (7, 9, C_WINE_1),
        (5, 10, C_WINE_2), (6, 10, C_WINE_0),
        (6, 11, C_WINE_0),
    ]
    for gx, gy, gc in grape_pts:
        cv.px(gx, gy, gc)

    # Mini oak wine cask on right (x=9..11, y=7..11)
    cv.rect(9, 7, 11, 11, C_WOOD_7)
    cv.vline(9, 7, 11, C_WOOD_HI)
    cv.vline(11, 7, 11, C_WOOD_4)
    cv.hline(9, 11, 8, C_IRON_2)
    cv.hline(9, 11, 10, C_IRON_2)
    cv.px(10, 9, C_RED_HI)

    # Drop shadow
    cv.hline(3, 14, 14, C_OUT_DARK)
    cv.vline(14, 5, 14, C_OUT_DARK)
    return cv.to_image()


def make_addon_tavern_table_2x1() -> Image.Image:
    """`c03_addon_tavern_table_2x1`: 3/4 top-down outdoor oak tavern table with 2 frothy mugs & flanking benches (`2x1`)."""
    cv = PixelCanvas(2, 1)

    # Ground contact shadow underneath benches & central oak table
    cv.hline(2, 29, 14, C_IRON_0)
    cv.hline(6, 25, 13, C_OUT_DARK)

    # Left bench (x=2..6, y=6..13) — clear 3/4 top seat plane (y=6..9) + legs (y=10..13)
    cv.rect(2, 6, 6, 9, C_WOOD_7)
    cv.hline(2, 6, 6, C_WOOD_HI)
    cv.hline(2, 6, 9, C_WOOD_4)
    cv.vline(2, 6, 9, C_WOOD_5)
    cv.rect(2, 10, 6, 11, C_WOOD_2)
    cv.vline(2, 11, 13, C_WOOD_1)
    cv.vline(5, 11, 13, C_WOOD_1)

    # Right bench (x=25..29, y=6..13)
    cv.rect(25, 6, 29, 9, C_WOOD_7)
    cv.hline(25, 29, 6, C_WOOD_HI)
    cv.hline(25, 29, 9, C_WOOD_4)
    cv.vline(29, 6, 9, C_WOOD_3)
    cv.rect(25, 10, 29, 11, C_WOOD_2)
    cv.vline(26, 11, 13, C_WOOD_1)
    cv.vline(29, 11, 13, C_WOOD_1)

    # Central 3/4 oak plank tabletop (x=8..23, y=3..9) + apron & trestle legs (y=10..13)
    cv.rect(8, 3, 23, 9, C_WOOD_8)
    cv.hline(8, 23, 3, C_WOOD_HI)
    cv.hline(8, 23, 5, C_WOOD_6)  # horizontal plank seam
    cv.hline(8, 23, 7, C_WOOD_6)  # horizontal plank seam
    cv.hline(8, 23, 9, C_WOOD_4)
    cv.vline(8, 3, 9, C_WOOD_HI)
    cv.vline(23, 3, 9, C_WOOD_4)
    # Front thick edge & sturdy oak legs
    cv.hline(8, 23, 10, C_WOOD_3)
    cv.hline(9, 22, 11, C_WOOD_2)
    cv.rect(9, 11, 10, 13, C_WOOD_1)
    cv.rect(21, 11, 22, 13, C_WOOD_1)

    # Mug #1 (left-center, x=10..13, y=1..6)
    cv.rect(10, 3, 12, 6, C_GOLD)
    cv.vline(10, 3, 6, C_GOLD_SOFT)
    cv.vline(12, 3, 6, C_AMBER_DEEP)
    cv.px(13, 4, C_GOLD)
    cv.px(13, 5, C_WOOD_6)
    cv.hline(10, 12, 2, C_WHITE)
    cv.px(11, 1, C_WHITE)
    cv.hline(10, 12, 6, C_WOOD_3)

    # Warm bread/cheese platter in middle (x=15..17, y=5..7)
    cv.rect(15, 5, 17, 7, C_PLASTER_LT)
    cv.px(16, 5, C_AMBER_MID)
    cv.px(16, 6, C_GOLD_SOFT)

    # Mug #2 (right-center, x=19..22, y=2..7)
    cv.rect(19, 4, 21, 7, C_GOLD)
    cv.vline(19, 4, 7, C_GOLD_SOFT)
    cv.vline(21, 4, 7, C_AMBER_DEEP)
    cv.px(22, 5, C_GOLD)
    cv.px(22, 6, C_WOOD_6)
    cv.hline(19, 21, 3, C_WHITE)
    cv.px(20, 2, C_WHITE)
    cv.hline(19, 21, 7, C_WOOD_3)

    return cv.to_image()


def _draw_34_keg(cv: PixelCanvas, x0: int, y0: int, *, w: int = 11, h: int = 7, wax_seal: bool = False) -> None:
    """Draw one 3/4 horizontal oak ale barrel with iron hoops, curved top staves & front head."""
    # Outline & base shadow
    cv.rect(x0, y0 + 1, x0 + w - 1, y0 + h - 2, C_WOOD_6)
    cv.hline(x0 + 1, x0 + w - 2, y0, C_WOOD_HI)
    cv.hline(x0 + 1, x0 + w - 2, y0 + 1, C_WOOD_8)
    cv.hline(x0 + 1, x0 + w - 2, y0 + 2, C_WOOD_7)
    cv.hline(x0 + 1, x0 + w - 2, y0 + h - 2, C_WOOD_3)
    cv.hline(x0 + 1, x0 + w - 2, y0 + h - 1, C_WOOD_1)

    # Wrought-iron barrel hoops
    for hx in (x0 + 2, x0 + w - 4):
        cv.vline(hx, y0, y0 + h - 1, C_IRON_1)
        cv.px(hx, y0 + 1, C_STEEL_HI)
        cv.px(hx, y0 + 2, C_IRON_HI)

    # Front circular head on right end (`x0 + w - 3 .. x0 + w - 1`) with brass tap spigot
    cv.rect(x0 + w - 3, y0 + 1, x0 + w - 2, y0 + h - 2, C_FOAM_SHD)
    cv.vline(x0 + w - 1, y0 + 1, y0 + h - 2, C_WOOD_2)
    cv.px(x0 + w - 2, y0 + h - 3, C_GOLD)  # brass tap spigot
    if wax_seal:
        cv.px(x0 + w // 2, y0 + 2, C_RED_HI)
        cv.px(x0 + w // 2, y0 + 3, C_RED_MD)


def make_addon_keg_rack_2x1() -> Image.Image:
    """`c03_addon_keg_rack_2x1`: Pyramid stack of 3 oak ale kegs on timber chock skids (`2x1`)."""
    cv = PixelCanvas(2, 1)

    # Heavy timber cradle skids & ground shadow (y=12..14)
    cv.hline(2, 29, 14, C_OUT_DARK)
    cv.rect(3, 12, 28, 13, C_WOOD_2)
    cv.px(5, 13, C_WOOD_5)
    cv.px(14, 13, C_WOOD_5)
    cv.px(17, 13, C_WOOD_5)
    cv.px(26, 13, C_WOOD_5)

    # Bottom-left & bottom-right ale barrels
    _draw_34_keg(cv, 3, 6, w=12, h=7, wax_seal=False)
    _draw_34_keg(cv, 16, 6, w=12, h=7, wax_seal=False)

    # Top pyramid barrel nestled centered above with red brewer's wax bung seal
    _draw_34_keg(cv, 9, 1, w=13, h=7, wax_seal=True)

    return cv.to_image()


def make_addon_lantern_post_1x2() -> Image.Image:
    """`c03_addon_lantern_post_1x2`: Freestanding wrought-iron street/inn warm amber lantern post (`1x2`)."""
    cv = PixelCanvas(1, 2)

    # Octagonal stone & iron base plinth (x=4..10, y=25..30)
    cv.hline(3, 11, 30, C_OUT_DARK)
    cv.rect(4, 27, 10, 29, C_IRON_1)
    cv.hline(4, 10, 27, C_IRON_HI)
    cv.rect(5, 25, 9, 26, C_STONE_MD)
    cv.hline(5, 9, 25, C_STONE_LT)

    # Vertical fluted wrought-iron post (x=6..7, y=4..24)
    cv.vline(6, 4, 24, C_IRON_3)
    cv.vline(7, 4, 24, C_IRON_0)
    # Decorative iron collar & cross-bar at y=16 (cell boundary accent)
    cv.hline(4, 9, 16, C_IRON_2)
    cv.px(4, 16, C_GOLD)
    cv.px(9, 16, C_GOLD)

    # Shepherd's scroll arm curving right (x=6..13, y=2..6) + finial
    cv.px(6, 2, C_GOLD)
    cv.hline(7, 11, 2, C_IRON_2)
    cv.hline(8, 12, 3, C_IRON_0)
    cv.px(12, 4, C_IRON_1)
    cv.px(8, 4, C_IRON_2)
    cv.px(9, 5, C_IRON_0)

    # Hanging brass-and-glass warm amber lantern (x=9..14, y=5..13)
    cv.hline(10, 13, 5, C_IRON_1)
    cv.hline(9, 14, 6, C_WOOD_HI)  # brass cap
    cv.rect(10, 7, 13, 11, C_GOLD)
    cv.rect(11, 8, 12, 10, C_WHITE)  # blazing candle core
    cv.px(10, 7, C_GOLD_SOFT)
    cv.px(13, 11, C_AMBER_MID)
    cv.hline(9, 14, 12, C_IRON_1)
    cv.hline(10, 13, 13, C_IRON_0)
    cv.px(11, 14, C_OUT_DARK)

    return cv.to_image()


def make_win_warm_hearth_2w() -> Image.Image:
    """`c03_win_warm_hearth_2w`: Rich golden candlelit 2w tavern hearth window with oak muntins & garland sill (`2x2`)."""
    cv = PixelCanvas(2, 2)

    # Molded cut-stone & timber lintel architrave (x=4..27, y=3..6)
    cv.hline(4, 27, 3, C_STONE_LT)
    cv.hline(3, 28, 4, C_STONE_MD)
    cv.hline(4, 27, 5, C_WOOD_6)
    cv.hline(4, 27, 6, C_WOOD_2)

    # Outer stone/timber jambs (x=4..5 & x=26..27, y=6..23)
    cv.rect(4, 6, 5, 23, C_STONE_MD)
    cv.vline(4, 6, 23, C_STONE_LT)
    cv.rect(26, 6, 27, 23, C_IRON_3)
    cv.vline(28, 5, 24, C_OUT_DARK)  # crisp 1px right wall shadow

    # Twin warm candlelit tavern glass casements (x=6..14 & x=17..25, y=7..23)
    for pane_x0, pane_x1 in ((6, 14), (17, 25)):
        cx_mid = (pane_x0 + pane_x1) / 2.0
        for y in range(7, 24):
            for x in range(pane_x0, pane_x1 + 1):
                # Radial warm hearth glow centered around lower candle/firelight (cx_mid, 18.5)
                dist = (((x - cx_mid) / 4.6) ** 2 + ((y - 18.0) / 8.5) ** 2) ** 0.5
                if dist < 0.36:
                    col = C_WHITE
                elif dist < 0.62:
                    col = C_GOLD_SOFT
                elif dist < 0.88:
                    col = C_GOLD
                elif dist < 1.12:
                    col = C_AMBER_MID
                else:
                    col = C_WOOD_7
                cv.px(x, y, col)

        # Tiny glowing candle & holder silhouette at bottom center of each casement
        mid_i = (pane_x0 + pane_x1) // 2
        cv.px(mid_i, 19, C_WHITE)
        cv.vline(mid_i, 20, 22, C_CREAM)
        cv.hline(mid_i - 1, mid_i + 1, 23, C_WOOD_2)

        # Fine dark-oak wooden muntin bars (cross-lattice)
        cv.vline(pane_x0, 7, 23, C_WOOD_1)
        cv.vline(pane_x1, 7, 23, C_WOOD_1)
        cv.hline(pane_x0, pane_x1, 7, C_WOOD_1)
        cv.hline(pane_x0, pane_x1, 12, C_WOOD_3)
        cv.hline(pane_x0, pane_x1, 17, C_WOOD_3)
        cv.hline(pane_x0, pane_x1, 23, C_WOOD_1)

    # Heavy central oak mullion post (x=15..16, y=6..23)
    cv.vline(15, 6, 23, C_WOOD_5)
    cv.vline(16, 6, 23, C_WOOD_1)

    # Projecting stone sill + timber corbels + festive evergreen/berry garland (x=3..28, y=24..28)
    cv.hline(3, 28, 24, C_CREAM)
    cv.hline(3, 28, 25, C_STONE_MD)
    cv.hline(4, 27, 26, C_IRON_2)
    # Cozy pine bough & red tavern berries along sill
    for gx in range(6, 26):
        if gx % 3 != 0:
            cv.px(gx, 25, C_GREEN_1 if gx % 2 == 0 else C_GREEN_2)
    for bx in (8, 13, 18, 23):
        cv.px(bx, 25, C_RED_HI)
    # Corbel brackets & bottom drop shadow
    cv.rect(5, 27, 7, 28, C_WOOD_2)
    cv.rect(24, 27, 26, 28, C_WOOD_2)
    cv.hline(4, 28, 28, C_OUT_DARK)

    return cv.to_image()


def make_addon_menu_board_1x1() -> Image.Image:
    """`c03_addon_menu_board_1x1`: Standing A-frame oak chalkboard menu & stoneware ale jug (`1x1`)."""
    cv = PixelCanvas(1, 1)

    # Ground shadow
    cv.hline(2, 13, 14, C_OUT_DARK)

    # Oak A-frame menu board (x=2..10, y=2..13)
    cv.rect(3, 3, 9, 11, C_IRON_0)
    cv.rect(4, 4, 8, 10, C_IRON_1)
    cv.hline(3, 9, 2, C_WOOD_HI)
    cv.hline(3, 9, 3, C_WOOD_7)
    cv.vline(3, 3, 13, C_WOOD_8)
    cv.vline(9, 3, 13, C_WOOD_4)
    cv.hline(4, 8, 11, C_WOOD_5)
    # Chalk lettering & tiny gold mug icon
    cv.hline(5, 7, 5, C_GOLD)
    cv.hline(5, 7, 7, C_CREAM)
    cv.hline(5, 6, 9, C_CREAM)

    # Stoneware ale jug beside board (x=11..13, y=9..13)
    cv.rect(11, 10, 13, 13, C_WOOD_7)
    cv.vline(11, 10, 13, C_AMBER_MID)
    cv.px(12, 9, C_CREAM)
    cv.px(13, 11, C_WOOD_4)

    return cv.to_image()


def _slate_shingle_px(x: int, y: int, *, is_left: bool) -> tuple[int, int, int, int]:
    """Authentic Beodeul scalloped blue-slate roof tile texture matching `tc2_roof_main_mA`."""
    c_violet_hi = pal_color("#5650b5")
    c_slate_md = pal_color("#5b6667")
    c_slate_lt = pal_color("#797a84")
    row_idx = y // 4
    ry = y % 4
    tx = (x + (row_idx % 2) * 3) % 6
    if ry == 0:
        return C_NAVY_1 if is_left else C_NAVY_0
    if ry == 1:
        if tx in (0, 5):
            return C_NAVY_2 if is_left else C_NAVY_1
        return c_slate_lt if (is_left and tx == 2) else (c_violet_hi if is_left else C_INDIGO)
    if ry == 2:
        if tx == 0:
            return C_NAVY_2 if is_left else C_NAVY_1
        return C_VIOLET if is_left else C_NAVY_2
    if tx in (0, 5):
        return C_NAVY_1
    return C_INDIGO if is_left else c_slate_md


def make_dormer_slate_oak_2x2() -> Image.Image:
    """`c03_dormer_slate_oak_2x2`: Blue-slate & dark-oak attic dormer with glowing tavern window (`2x2`)."""
    cv = PixelCanvas(2, 2)
    mid_x = 15.5

    # Receding 3/4 blue-slate dormer roof (`y=3..20`)
    for y in range(3, 21):
        half_w = min(13.5, 1.5 + (y - 3) * (12.0 / 12.0))
        xa = max(2, int(round(mid_x - half_w)))
        xb = min(29, int(round(mid_x + half_w)))
        for x in range(xa, xb + 1):
            is_left = x < mid_x
            if abs(x - mid_x) <= 1.0:
                col = C_LILAC if (y % 3 == 0) else C_VIOLET
            else:
                col = _slate_shingle_px(x, y, is_left=is_left)
            cv.px(x, y, col)
        cv.px(xa, y, C_WOOD_1)
        cv.px(xb, y, C_OUT_DARK)

    # Overhanging dark-oak bargeboards (`y=9..21`) + half-timbered dormer cheeks & warm window (`y=13..29`)
    for y in range(9, 22):
        half_span = min(13.5, 1.5 + (y - 9) * (12.0 / 11.0))
        lx = max(2, int(round(mid_x - half_span)))
        rx = min(29, int(round(mid_x + half_span)))
        for x in range(lx, rx + 1):
            d_edge = min(x - lx, rx - x)
            if d_edge == 0:
                cv.px(x, y, C_WOOD_1)
            elif d_edge == 1:
                cv.px(x, y, C_WOOD_HI if x < mid_x else C_WOOD_7)
            elif d_edge == 2:
                cv.px(x, y, C_WOOD_4)

    # Framed dormer casement (`x=6..25, y=15..28`)
    cv.rect(6, 15, 25, 27, C_WOOD_3)
    cv.vline(6, 15, 27, C_WOOD_6)
    cv.vline(25, 15, 27, C_WOOD_1)
    for px0, px1 in ((8, 14), (17, 23)):
        cv.rect(px0, 16, px1, 26, C_AMBER_MID)
        cv.rect(px0 + 1, 17, px1 - 1, 25, C_GOLD)
        cv.rect(px0 + 2, 19, px1 - 2, 24, C_GOLD_SOFT)
        cv.hline(px0, px1, 21, C_WOOD_2)
    cv.vline(15, 15, 27, C_WOOD_5)
    cv.vline(16, 15, 27, C_WOOD_1)
    # Stone/oak sill + shadow (`y=28..30`)
    cv.hline(5, 26, 28, C_STONE_LT)
    cv.hline(5, 26, 29, C_WOOD_2)
    cv.hline(6, 27, 30, C_OUT_DARK)
    return cv.to_image()


def make_gable_slate_grand_6x4() -> Image.Image:
    """`c03_gable_slate_grand_6x4`: Unified 6w blue-slate 3/4 cross-gable with half-timbered rose tympanum (`6x4`)."""
    w, h = 96, 64
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    mid_x = 47.5
    c_plaster_hi = pal_color("#f4ddcc")

    def spx(x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < w and 0 <= y < h:
            arr[y, x] = col

    # 1. True 3/4 Receding Blue-Slate Roof Valley & Slopes (`y=3..46`)
    for y in range(3, 47):
        half_w = min(47.5, 2.5 + (y - 3) * (45.0 / 26.0))
        xa = max(0, int(round(mid_x - half_w)))
        xb = min(95, int(round(mid_x + half_w)))
        for x in range(xa, xb + 1):
            is_left = x < mid_x
            dist = abs(x - mid_x)
            if dist <= 1.5:
                col = C_LILAC if (y % 4 == 0) else (C_VIOLET if is_left else C_INDIGO)
            else:
                col = _slate_shingle_px(x, y, is_left=is_left)
            spx(x, y, col)
        # Valley lead flashing where cross-gable meets `tc2_roof_main` (`y <= 29`)
        if y <= 29:
            spx(xa, y, C_STEEL_HI if xa < mid_x else C_IRON_HI)
            spx(xb, y, C_IRON_2)
        else:
            spx(xa, y, C_WOOD_1)
            spx(xb, y, C_OUT_DARK)

    # 2. Overhanging Carved Dark-Oak Bargeboards & Rich Half-Timbered Gable Tympanum (`y=16..63`)
    for y in range(16, 64):
        half_span = min(47.5, 2.0 + (y - 16) * (45.5 / 32.0))
        lx = max(0, int(round(mid_x - half_span)))
        rx = min(95, int(round(mid_x + half_span)))
        barge_w = 5 if y <= 50 else 3
        for x in range(lx, rx + 1):
            d_edge = min(x - lx, rx - x)
            if y <= 51 and d_edge < barge_w:
                if d_edge == 0:
                    spx(x, y, C_WOOD_1)
                elif d_edge == 1:
                    spx(x, y, C_WOOD_HI if x < mid_x else C_WOOD_8)
                elif d_edge == 2:
                    spx(x, y, C_WOOD_6 if x < mid_x else C_WOOD_4)
                elif d_edge == 3:
                    spx(x, y, C_WOOD_2)
                else:
                    spx(x, y, C_OUT_DARK)
            else:
                if x < 2 or x > 93:
                    # Seal row-4 (`y >= 48`) 2px party-wall edges (`x=0..1, 94..95`) where adjacent wings meet!
                    if y >= 48:
                        spx(x, y, C_WOOD_2 if x < 2 else C_OUT_DARK)
                    continue
                if x in (2, 93):
                    spx(x, y, C_WOOD_1)
                elif x in (3, 4):
                    spx(x, y, C_WOOD_6 if x == 3 else C_WOOD_3)
                elif x in (91, 92):
                    spx(x, y, C_WOOD_5 if x == 91 else C_WOOD_2)
                elif y in (33, 34):
                    spx(x, y, C_WOOD_6 if y == 33 else C_WOOD_2)
                elif y == 35:
                    spx(x, y, C_PLASTER_MD)
                elif y in (61, 62, 63):
                    spx(x, y, C_WOOD_7 if y == 61 else (C_WOOD_4 if y == 62 else C_WOOD_1))
                elif x in (16, 17, 32, 33, 62, 63, 78, 79):
                    is_hi = x in (16, 32, 62, 78)
                    spx(x, y, C_WOOD_6 if is_hi else C_WOOD_2)
                elif x in (47, 48) and y < 33:
                    spx(x, y, C_WOOD_6 if x == 47 else C_WOOD_2)
                else:
                    brace = False
                    if 18 <= x <= 31 and 36 <= y <= 60 and abs((x - 18) - int((60 - y) * 13 / 24)) <= 1:
                        brace = True
                    elif 64 <= x <= 77 and 36 <= y <= 60 and abs((x - 64) - int((y - 36) * 13 / 24)) <= 1:
                        brace = True
                    elif 5 <= x <= 15 and 46 <= y <= 60 and abs((x - 5) - int((60 - y) * 10 / 14)) <= 1:
                        brace = True
                    elif 80 <= x <= 90 and 46 <= y <= 60 and abs((x - 80) - int((y - 46) * 10 / 14)) <= 1:
                        brace = True
                    if brace:
                        spx(x, y, C_WOOD_4)
                    else:
                        grain = (x * 7 + y * 11) % 11
                        spx(x, y, c_plaster_hi if grain < 3 else (C_PLASTER_LT if grain < 8 else C_PLASTER_MD))

    # Central Guild Sunburst Rose Window (`x=38..57, y=38..57`, `r=9.5`)
    rcx, rcy = 47.5, 47.5
    for y in range(37, 59):
        for x in range(37, 59):
            d2 = (x - rcx) ** 2 + (y - rcy) ** 2
            if d2 <= 90.0:
                if d2 >= 62.0:
                    spx(x, y, C_STONE_LT if (x + y < 95) else C_IRON_2)
                elif d2 >= 44.0:
                    spx(x, y, C_WOOD_2)
                elif d2 <= 8.5:
                    spx(x, y, C_WHITE)
                elif d2 <= 22.0:
                    spx(x, y, C_GOLD_SOFT)
                else:
                    spx(x, y, C_GOLD if ((x + y) % 2 == 0) else C_AMBER_MID)
    for i in range(40, 56):
        spx(i, 47, C_WOOD_2)
        spx(47, i, C_WOOD_2)
    spx(47, 47, C_GOLD_SOFT)
    spx(48, 47, C_GOLD)
    return Image.fromarray(arr, mode="RGBA")


def make_balcony_oak_3x2() -> Image.Image:
    """`c03_balcony_oak_3x2`: Cantilevered carved-oak 2F wing balcony with flowerboxes & corbels (`3x2`)."""
    cv = PixelCanvas(3, 2)
    # Upper rail (`y=5..6, x=2..45`) + brass corner finials
    cv.hline(2, 45, 5, C_WOOD_HI)
    cv.hline(2, 45, 6, C_WOOD_7)
    cv.rect(2, 3, 4, 6, C_WOOD_8)
    cv.px(3, 3, C_GOLD)
    cv.rect(43, 3, 45, 6, C_WOOD_6)
    cv.px(44, 3, C_GOLD)

    # Turned oak balusters (`y=7..13`) — open spaces let 2F window candlelight glow through!
    cv.vline(2, 6, 14, C_WOOD_6)
    cv.vline(3, 6, 14, C_WOOD_2)
    cv.vline(44, 6, 14, C_WOOD_5)
    cv.vline(45, 6, 14, C_WOOD_1)
    for bx in range(6, 43, 3):
        cv.vline(bx, 7, 13, C_WOOD_7)
        cv.vline(bx + 1, 7, 13, C_WOOD_2)

    # Twin festive scarlet-bloom & herb wooden flowerboxes (`x=6..18` & `x=29..41`, `y=9..13`)
    for fx0, fx1 in ((6, 18), (29, 41)):
        cv.rect(fx0, 10, fx1, 13, C_WOOD_4)
        cv.hline(fx0, fx1, 10, C_WOOD_8)
        cv.hline(fx0, fx1, 13, C_WOOD_1)
        for gx in range(fx0 + 1, fx1):
            cv.px(gx, 8 if gx % 2 == 0 else 9, C_GREEN_2 if gx % 3 != 0 else C_GREEN_HI)
            cv.px(gx, 9, C_GREEN_1)
        for rx_b in (fx0 + 2, fx0 + 6, fx0 + 10):
            cv.px(rx_b, 8, C_RED_HI)
        cv.px(fx0 + 4, 8, C_GOLD)
        cv.px(fx0 + 8, 8, C_GOLD_SOFT)

    # Heavy cantilevered oak deck slab (`y=14..16, x=2..45`)
    cv.hline(2, 45, 14, C_WOOD_HI)
    cv.hline(2, 45, 15, C_WOOD_5)
    cv.hline(2, 45, 16, C_WOOD_1)

    # Underside shadow + 4 heavy curved oak corbel brackets (`y=17..26`) over `tc_band_oak`
    cv.rect(3, 17, 44, 19, C_OUT_DARK)
    for cx0 in (4, 16, 29, 41):
        cv.rect(cx0, 17, cx0 + 2, 24, C_WOOD_4)
        cv.vline(cx0, 17, 23, C_WOOD_7)
        cv.vline(cx0 + 2, 17, 24, C_WOOD_1)
        cv.hline(cx0, cx0 + 1, 25, C_WOOD_2)
        cv.px(cx0 + 2, 25, C_OUT_DARK)
    return cv.to_image()


def make_balcony_oak_4x1() -> Image.Image:
    """`c03_balcony_oak_4x1`: Central 2F Juliette carved-oak balustrade & flowerboxes (`4x1`)."""
    cv = PixelCanvas(4, 1)
    cv.hline(2, 61, 4, C_WOOD_HI)
    cv.hline(2, 61, 5, C_WOOD_7)
    cv.px(3, 3, C_GOLD)
    cv.px(60, 3, C_GOLD)
    cv.vline(2, 4, 13, C_WOOD_6)
    cv.vline(3, 4, 13, C_WOOD_2)
    cv.vline(60, 4, 13, C_WOOD_5)
    cv.vline(61, 4, 13, C_WOOD_1)
    for bx in range(6, 59, 3):
        cv.vline(bx, 6, 12, C_WOOD_7)
        cv.vline(bx + 1, 6, 12, C_WOOD_2)
    for fx0, fx1 in ((9, 24), (39, 54)):
        cv.rect(fx0, 9, fx1, 12, C_WOOD_4)
        cv.hline(fx0, fx1, 9, C_WOOD_8)
        for gx in range(fx0 + 1, fx1):
            cv.px(gx, 8, C_GREEN_2 if gx % 2 == 0 else C_GREEN_1)
        for rx_b in (fx0 + 3, fx0 + 8, fx0 + 12):
            cv.px(rx_b, 7, C_RED_HI)
        cv.px(fx0 + 5, 7, C_GOLD)
    cv.hline(2, 61, 13, C_WOOD_6)
    cv.hline(2, 61, 14, C_OUT_DARK)
    return cv.to_image()


def make_porch_slate_4x3() -> Image.Image:
    """`c03_porch_slate_4x3`: Cleanly projecting 4w blue-slate & heavy-oak central entrance porch (`4x3`)."""
    cv = PixelCanvas(4, 3)
    # 1. Sloped 3/4 Blue-Slate Porch Canopy (`y=1..15, x=2..61`) — matches main roof palette 100%!
    cv.hline(4, 59, 1, C_STEEL_HI)     # lead wall flashing
    for y in range(2, 12):
        inset = max(0, (10 - y) // 3)
        xa, xb = 2 + inset, 61 - inset
        for x in range(xa, xb + 1):
            cv.px(x, y, _slate_shingle_px(x, y, is_left=(x < 32)))
        cv.px(xa, y, C_WOOD_1)
        cv.px(xb, y, C_OUT_DARK)
    # Carved oak fascia lintel (`y=12..15, x=2..61`)
    cv.hline(2, 61, 12, C_WOOD_HI)
    cv.hline(2, 61, 13, C_WOOD_6)
    cv.hline(2, 61, 14, C_WOOD_2)
    cv.hline(3, 60, 15, C_OUT_DARK)

    # 2. Sturdy Oak Porch Columns + Knee Braces + Grounded Cut-Stone Plinths (`y=16..46`, leaving `x=16..47` clear for double door!)
    for col_x0, is_left_col in ((4, True), (55, False)):
        # Oak shaft (`y=16..39`, width=5px)
        cv.rect(col_x0, 16, col_x0 + 4, 39, C_WOOD_5)
        cv.vline(col_x0, 16, 39, C_WOOD_HI)
        cv.vline(col_x0 + 1, 16, 39, C_WOOD_7)
        cv.vline(col_x0 + 4, 16, 39, C_WOOD_1)
        # Diagonal oak knee-brace (`y=16..21`)
        for d in range(6):
            bx = (col_x0 + 5 + d) if is_left_col else (col_x0 - 1 - d)
            cv.px(bx, 21 - d, C_WOOD_7)
            cv.px(bx, 22 - d, C_WOOD_2)
        # Cut-stone column plinth (`y=40..46`, grounded cleanly at bottom of row 9!)
        cv.rect(col_x0 - 1, 40, col_x0 + 5, 45, C_STONE_MD)
        cv.hline(col_x0 - 1, col_x0 + 5, 40, C_STONE_LT)
        cv.vline(col_x0 + 5, 40, 45, C_IRON_2)
        cv.hline(col_x0 - 1, col_x0 + 5, 46, C_IRON_0)

    # Twin warm brass porch lanterns under porch beam (`x=11..14` and `x=49..52`, `y=17..24`)
    for lx in (11, 49):
        cv.hline(lx + 1, lx + 2, 16, C_IRON_1)
        cv.hline(lx, lx + 3, 17, C_WOOD_HI)
        cv.rect(lx, 18, lx + 3, 22, C_GOLD)
        cv.rect(lx + 1, 19, lx + 2, 21, C_WHITE)
        cv.hline(lx, lx + 3, 23, C_IRON_1)
        cv.px(lx + 1, 24, C_OUT_DARK)
    return cv.to_image()


def make_pavilion_seam_fill_l_1x4() -> Image.Image:
    """`c03_pavilion_seam_l_1x4`: Bridges 2px left margin (`x=0..1`) of forward pavilion (`x=5, y=5..8`)."""
    arr = np.zeros((64, 16, 4), dtype=np.uint8)
    for y in range(64):
        arr[y, 0] = C_WOOD_2 if y < 48 else C_IRON_2
        arr[y, 1] = C_WOOD_1 if y < 48 else C_IRON_1
    return Image.fromarray(arr, mode="RGBA")


def make_ao_pavilion_r_2x5() -> Image.Image:
    """`c03_ao_pavilion_r_2x5`: Bridges 2px right margin (`x=14..15` of col 10, `y=5..8`) + 3/4 east shadow on col 11 (`y=4..8`)."""
    arr = np.zeros((80, 32, 4), dtype=np.uint8)
    # Col 10 (`x=0..15`), rows 5..8 (`y=16..79`): seal 2px right margin against recessed right wing
    for y in range(16, 80):
        arr[y, 14] = C_OUT_DARK
        arr[y, 15] = C_OUT_DARK
    # Col 11 (`x=16..31`), rows 4..8 (`y=0..79`): 3/4 east cast shadow onto recessed right wing
    for y in range(0, 80):
        arr[y, 16] = C_OUT_DARK
        arr[y, 17] = C_WOOD_0
        if y >= 12:
            arr[y, 18] = C_WOOD_0
    return Image.fromarray(arr, mode="RGBA")


def author_c03_parts() -> list[Path]:
    """Generate and strictly verify Category 03 signature & grand-balcony tavern parts."""
    specs: list[tuple[str, Image.Image, bool]] = [
        ("c03_sign_mug_1x1.png", make_sign_mug_1x1(), True),
        ("c03_sign_inn_bed_1x1.png", make_sign_inn_bed_1x1(), True),
        ("c03_sign_wine_cask_1x1.png", make_sign_wine_cask_1x1(), True),
        ("c03_addon_tavern_table_2x1.png", make_addon_tavern_table_2x1(), True),
        ("c03_addon_keg_rack_2x1.png", make_addon_keg_rack_2x1(), True),
        ("c03_addon_lantern_post_1x2.png", make_addon_lantern_post_1x2(), True),
        ("c03_win_warm_hearth_2w.png", make_win_warm_hearth_2w(), True),
        ("c03_addon_menu_board_1x1.png", make_addon_menu_board_1x1(), True),
        ("c03_dormer_slate_oak_2x2.png", make_dormer_slate_oak_2x2(), True),
        ("c03_gable_slate_grand_6x4.png", make_gable_slate_grand_6x4(), True),
        ("c03_balcony_oak_3x2.png", make_balcony_oak_3x2(), True),
        ("c03_balcony_oak_4x1.png", make_balcony_oak_4x1(), True),
        ("c03_porch_slate_4x3.png", make_porch_slate_4x3(), True),
        ("c03_pavilion_seam_l_1x4.png", make_pavilion_seam_fill_l_1x4(), False),
        ("c03_ao_pavilion_r_2x5.png", make_ao_pavilion_r_2x5(), False),
    ]
    saved: list[Path] = []
    for fname, im, chk_dark in specs:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=chk_dark))
    return saved


COMMON_TAGS = [
    "building-gen",
    "cat03_inns_taverns",
    "여관",
    "주점",
    "선술집",
    "숙소",
    "호텔",
    "tavern",
    "inn",
    "pub",
    "lodging",
]


def build_10_inn_tavern_buildings() -> list[dict[str, Any]]:
    """Assemble 10 unmistakably distinct Inn, Tavern, Hostel, Beer-Garden, Lodge & Hotel buildings."""
    buildings: list[dict[str, Any]] = []

    # =========================================================================
    # 1. `c03_storybook_country_inn` — 동화풍 대형 앞박공 여관 (16x9, 2 doors -> large)
    # =========================================================================
    b1_stamps: list[dict[str, Any]] = [
        # Continuous 16w terracotta hip roof + twin dormers
        {
            "macro": "ridge_span",
            "x": 0, "y": 1, "w": 16,
            "left": "ci_roof_hip_l",
            "mids": ["ci_roof_hip_mA", "ci_roof_hip_mB"] * 6,
            "right": "ci_roof_hip_r",
        },
        {"part": "ci_dormer_terracotta_2x2", "x": 2, "y": 1},
        {"part": "ci_dormer_terracotta_2x2", "x": 12, "y": 1},

        # Left Wing 2F + 1F sunlit plaster walls (x=0..5, y=4..7) + stone patio apron (y=8)
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 6,
            "left": "ci_wall_plaster2f_l",
            "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB", "ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
            "right": "ci_wall_plaster2f_mA",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 6,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_mA",
        },
        {"part": "tc2_courtyard_floor_mA", "x": 1, "y": 8},
        {"part": "tc2_courtyard_floor_mB", "x": 2, "y": 8},
        {"part": "tc2_courtyard_floor_mA", "x": 3, "y": 8},
        {"part": "ci_win_green_flowerbox_2w", "x": 1, "y": 4},
        {"part": "ci_win_green_1w", "x": 3, "y": 4},
        {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 6},
        {"part": "c03_sign_inn_bed_1x1", "x": 4, "y": 6},
        {"part": "c03_addon_tavern_table_2x1", "x": 1, "y": 8},

        # Right Wing 2F + 1F walls (x=10..15, y=4..7) + roof ladder + side guest oak door + keg rack
        {
            "macro": "wall_span",
            "x": 10, "y": 4, "w": 6,
            "left": "ci_wall_plaster2f_mA",
            "mids": ["ci_wall_plaster2f_mB", "ci_wall_plaster2f_mB", "ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
            "right": "ci_wall_plaster2f_r",
        },
        {
            "macro": "wall_span",
            "x": 10, "y": 6, "w": 6,
            "left": "ci_wall_plaster1f_mA",
            "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "ci_win_green_1w", "x": 11, "y": 4},
        {"part": "ci_addon_roof_ladder_1x4", "x": 12, "y": 4},
        {"part": "ci_win_green_shutter_2w", "x": 13, "y": 4},
        {"part": "addon_lantern_lit", "x": 13, "y": 6},
        {"part": "cavity_single_1x2", "x": 14, "y": 6},
        {"part": "tc2_courtyard_floor_mB", "x": 11, "y": 8},
        {"part": "tc2_courtyard_floor_mA", "x": 12, "y": 8},
        {"part": "c03_addon_keg_rack_2x1", "x": 11, "y": 8},

        # Broad 6w Forward-Stepping Sunlit Central Gable (x=5..10, y=0..8)
        {"part": "ci_chimney_hearth_2x2", "x": 5, "y": 0},
        {"part": "ci_gable_valley_6w", "x": 5, "y": 1},
        {"part": "ci_crown_weathervane_2x2", "x": 7, "y": 0},
        {"part": "ci_gable_front_6w", "x": 5, "y": 2},
        {
            "macro": "wall_span",
            "x": 5, "y": 5, "w": 6,
            "left": "ci_wall_plaster2f_l",
            "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB", "ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
            "right": "ci_wall_plaster2f_r",
        },
        {"part": "ci_win_green_flowerbox_2w", "x": 5, "y": 5},
        {"part": "ci_win_green_flowerbox_2w", "x": 7, "y": 5},
        {"part": "ci_win_green_flowerbox_2w", "x": 9, "y": 5},
        {
            "macro": "wall_span",
            "x": 5, "y": 7, "w": 6,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "ci_win_green_1w", "x": 5, "y": 7},
        {"part": "ci_addon_twin_lamp_1w", "x": 6, "y": 7},
        {"part": "cavity_double_2x2", "x": 7, "y": 7},
        {"part": "c03_sign_mug_1x1", "x": 9, "y": 7},
        {"part": "c03_addon_lantern_post_1x2", "x": 10, "y": 7},
    ]
    buildings.append({
        "id": "c03_storybook_country_inn",
        "name": "동화풍 대형 앞박공 여관",
        "enName": "Storybook Country Inn",
        "description": "풍향계와 벽난로 굴뚝이 솟은 넓은 6칸 햇살 앞박공 본관 양옆으로 다락창·사다리 날개채와 야외 맥주 테이블이 펼쳐진 동화풍 전원 대여관.",
        "cat": "town",
        "interior": ["tavern"],
        "tags": [*COMMON_TAGS, "전원여관", "앞박공", "풍향계", "country-inn", "storybook", "weathervane"],
        "width": 16,
        "height": 9,
        "stamps": b1_stamps,
        "doorEvents": [
            {
                "x": 7, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
            {
                "x": 14, "y": 6, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 2. `c03_brick_awning_inn` — 적벽돌 차양 2층 여관 (8x8, 1 door -> medium)
    # =========================================================================
    b2_stamps: list[dict[str, Any]] = [
        {
            "macro": "ridge_span",
            "x": 0, "y": 0, "w": 8,
            "left": "bg_roof_l",
            "mids": ["bg_roof_mA", "bg_roof_mB", "bg_roof_mB", "bg_roof_mA"],
            "right": "bg_roof_r",
        },
        {"part": "bg_stepped_gable_4w", "x": 2, "y": 0},
        {
            "macro": "wall_span",
            "x": 0, "y": 3, "w": 8,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB", "bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "tc_win_oriel_bay_2w", "x": 1, "y": 3},
        {"part": "bg_win_arch_lit_2w", "x": 3, "y": 3},
        {"part": "tc_win_oriel_bay_2w", "x": 5, "y": 3},
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 8,
            "left": "bg_band_l",
            "mids": ["bg_band_m"],
            "right": "bg_band_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 8,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB", "bg_wall_slate1f_mB", "bg_wall_slate1f_mA"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "tc_win_shop_awning_2w", "x": 1, "y": 6},
        {"part": "cavity_double_2x2", "x": 3, "y": 6},
        {"part": "tc_win_shop_awning_2w", "x": 5, "y": 6},
        {"part": "c03_sign_inn_bed_1x1", "x": 0, "y": 6},
        {"part": "c03_sign_mug_1x1", "x": 7, "y": 6},
        {"part": "c03_addon_menu_board_1x1", "x": 0, "y": 7},
    ]
    buildings.append({
        "id": "c03_brick_awning_inn",
        "name": "적벽돌 차양 2층 여관",
        "enName": "Brick Stepped-Gable Awning Inn",
        "description": "플랑드르풍 계단박공 적벽돌 2층 돌출창 아래 줄무늬 상점 차양과 양개 주점문·메뉴 칠판을 갖춘 도심 상인 거리 여관.",
        "cat": "town",
        "interior": ["tavern"],
        "tags": [*COMMON_TAGS, "적벽돌", "계단박공", "차양", "brick-inn", "stepped-gable", "awning"],
        "width": 8,
        "height": 8,
        "stamps": b2_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 6, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 3. `c03_sailor_porch_hostel` — 선원 포치 하숙집 (10x9, 2 doors -> medium)
    # =========================================================================
    b3_stamps: list[dict[str, Any]] = [
        # Right stepped 1F sailor bunkhouse annex (x=6..9, roof y=4..6 tucked cleanly behind x=0..7 main hall!)
        {
            "macro": "ridge_span",
            "x": 6, "y": 4, "w": 4,
            "left": "wt_roof_l",
            "mids": [],
            "right": "wt_roof_r",
        },
        {"part": "wt_wall_cobble1f_mA", "x": 8, "y": 7},
        {"part": "wt_wall_cobble1f_r", "x": 9, "y": 7},
        {"part": "cavity_single_1x2", "x": 8, "y": 7},
        {"part": "c03_addon_lantern_post_1x2", "x": 9, "y": 7},

        # Main 8w 2-story weathered-timber harbourside boarding house (x=0..7, y=0..8)
        {"part": "wt_chimney_stone_2x2", "x": 1, "y": 0},
        {
            "macro": "ridge_span",
            "x": 0, "y": 1, "w": 8,
            "left": "wt_roof_l",
            "mids": ["wt_roof_mA", "wt_roof_mB", "wt_roof_mA", "wt_roof_mB"],
            "right": "wt_roof_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 8,
            "left": "wt_wall_clap2f_l",
            "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
            "right": "wt_wall_clap2f_r",
        },
        {"part": "wt_win_net_shutter_2w", "x": 1, "y": 4},
        {"part": "tc_win_ajar_laundry_2w", "x": 3, "y": 4},
        {"part": "wt_win_timber_lit_2w", "x": 5, "y": 4},
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 8,
            "left": "wt_band_l",
            "mids": ["wt_band_m"],
            "right": "wt_band_m",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 8,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_mB",
        },
        {"part": "wt_win_porthole_1w", "x": 1, "y": 7},
        {"part": "cavity_double_2x2", "x": 3, "y": 7},
        {"part": "wt_porch_roof_4w", "x": 2, "y": 7},
        {"part": "wt_win_porthole_1w", "x": 6, "y": 7},
        {"part": "c03_sign_inn_bed_1x1", "x": 0, "y": 7},
        {"part": "c03_sign_mug_1x1", "x": 7, "y": 7},
    ]
    buildings.append({
        "id": "c03_sailor_porch_hostel",
        "name": "선원 포치 하숙집",
        "enName": "Sailor's Porch Harbour Hostel",
        "description": "바닷바람에 풍화된 비늘판자 2층과 조약돌 1층 앞으로 목조 포치 지붕과 연철 가로등 기둥이 선원들을 맞이하는 부두 하숙집.",
        "cat": "town",
        "interior": ["tavern"],
        "tags": [*COMMON_TAGS, "하숙집", "선원여관", "포치", "항구숙소", "hostel", "boarding-house", "sailor", "porch"],
        "width": 10,
        "height": 9,
        "stamps": b3_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 7, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
            {
                "x": 8, "y": 7, "w": 1, "h": 2,
                "cavity": "cavity_single_1x2",
                "doorClosed": "door_oak_single_f0",
                "doorStrip": "door_oak_single_strip",
            },
        ],
    })

    # =========================================================================
    # 4. `c03_coaching_courtyard_inn` — U자 중정 마차 여관 (16x12, 1 door -> xlarge)
    # =========================================================================
    b4_stamps: list[dict[str, Any]] = [
        {"part": "tc_addon_chimney_pair", "x": 4, "y": 0},
        {"part": "tc_addon_chimney_pair", "x": 10, "y": 0},
        {
            "macro": "ridge_span",
            "x": 0, "y": 1, "w": 16,
            "left": "tc_roof_hip_l",
            "mids": ["tc_roof_hip_mA", "tc_roof_hip_mB"],
            "right": "tc_roof_hip_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 16,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tc_win_flowerbox_lit_2w", "x": 4, "y": 4},
        {"part": "c03_win_warm_hearth_2w", "x": 7, "y": 4},
        {"part": "tc_win_flowerbox_lit_2w", "x": 10, "y": 4},
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 16,
            "left": "tc_band_oak_l",
            "mids": ["tc_band_oak_m"],
            "right": "tc_band_oak_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 16,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "tc_win_amber_lit", "x": 4, "y": 7},
        {"part": "tc_win_amber_lit", "x": 11, "y": 7},

        # Walkable cobblestone coaching courtyard (x=4..11, y=9..11) + Carriage Canopy + Keg Racks
        *[
            {"part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": cy}
            for cy in range(9, 12)
            for cx in range(4, 12)
        ],
        {"part": "tc_portal_carriage_canopy", "x": 5, "y": 7},
        {"part": "c03_addon_keg_rack_2x1", "x": 10, "y": 9},
        {"part": "c03_addon_keg_rack_2x1", "x": 10, "y": 11},
        {"part": "c03_addon_tavern_table_2x1", "x": 5, "y": 11},
        {"part": "c03_addon_lantern_post_1x2", "x": 4, "y": 10},

        # West Forward-Projecting 4w Cross-Gable Wing (x=0..3, y=2..11)
        {
            "macro": "gable_wing",
            "x": 0, "y": 2,
            "valley": "tc_gable_valley_4w",
            "slope": "tc_gable_slope_4w",
            "slopeRows": 1,
            "front": "tc_gable_front_4w",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 4,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tc_win_twin_post_lit_2w", "x": 1, "y": 7},
        {
            "macro": "band_span",
            "x": 0, "y": 9, "w": 4,
            "left": "tc_band_oak_l",
            "mids": ["tc_band_oak_m"],
            "right": "tc_band_oak_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 10, "w": 4,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "cavity_double_2x2", "x": 1, "y": 10},
        {"part": "c03_sign_inn_bed_1x1", "x": 3, "y": 10},

        # East Forward-Projecting 4w Cross-Gable Wing (x=12..15, y=2..11)
        {
            "macro": "gable_wing",
            "x": 12, "y": 2,
            "valley": "tc_gable_valley_4w",
            "slope": "tc_gable_slope_4w",
            "slopeRows": 1,
            "front": "tc_gable_front_4w",
        },
        {
            "macro": "wall_span",
            "x": 12, "y": 7, "w": 4,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mB", "tc_wall_timber2f_mA"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tc_win_twin_post_lit_2w", "x": 13, "y": 7},
        {
            "macro": "band_span",
            "x": 12, "y": 9, "w": 4,
            "left": "tc_band_oak_l",
            "mids": ["tc_band_oak_m"],
            "right": "tc_band_oak_r",
        },
        {
            "macro": "wall_span",
            "x": 12, "y": 10, "w": 4,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mB", "tc_wall_stone1f_mA"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "tc_win_leaded_tavern_2w", "x": 13, "y": 10},
        {"part": "c03_sign_mug_1x1", "x": 12, "y": 10},
    ]
    buildings.append({
        "id": "c03_coaching_courtyard_inn",
        "name": "U자 중정 마차 여관",
        "enName": "Grand U-Courtyard Coaching Inn",
        "description": "쌍둥이 박공 익랑이 감싸는 넓은 포석 U자 중정 안에 돌출 마차 캐노피 대문과 오크 맥주통 선반·야외 주점석을 갖춘 가도 역참 대여관.",
        "cat": "town",
        "interior": ["tavern"],
        "tags": [*COMMON_TAGS, "마차여관", "역참", "중정여관", "오크통", "coaching-inn", "courtyard", "carriage-inn"],
        "width": 16,
        "height": 12,
        "stamps": b4_stamps,
        "doorEvents": [
            {
                "x": 1, "y": 10, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 5. `c03_alley_alehouse` — 납유리창 골목 선술집 (6x6, 1 door -> small)
    # =========================================================================
    b5_stamps: list[dict[str, Any]] = [
        {
            "macro": "ridge_span",
            "x": 0, "y": 0, "w": 6,
            "left": "mc_roof_l",
            "mids": ["mc_roof_mA", "mc_roof_mB"],
            "right": "mc_roof_r",
        },
        {"part": "mc_chimney_1x2", "x": 1, "y": 0},
        {"part": "ci_dormer_terracotta_1w", "x": 3, "y": 0},
        {
            "macro": "wall_span",
            "x": 0, "y": 3, "w": 6,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB", "mc_wall_field1f_mA", "mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "nr_hood_wood_2w", "x": 3, "y": 2},
        {"part": "tc_win_leaded_tavern_2w", "x": 1, "y": 3},
        {"part": "cavity_double_2x2", "x": 3, "y": 3},
        {"part": "c03_sign_mug_1x1", "x": 0, "y": 3},
        {"part": "addon_lantern_lit", "x": 5, "y": 3},
        {"part": "tc2_courtyard_floor_mA", "x": 0, "y": 5},
        {"part": "tc2_courtyard_floor_mB", "x": 1, "y": 5},
        {"part": "tc2_courtyard_floor_mA", "x": 2, "y": 5},
        {"part": "c03_addon_menu_board_1x1", "x": 0, "y": 5},
        {"part": "c03_addon_tavern_table_2x1", "x": 1, "y": 5},
    ]
    buildings.append({
        "id": "c03_alley_alehouse",
        "name": "납유리창 골목 선술집",
        "enName": "Leaded-Window Alley Alehouse",
        "description": "호박빛 다이아몬드 납유리창과 거품 맥주잔 간판 아래 오크통 생맥주 야외 테이블이 놓인 아늑한 뒷골목 선술집.",
        "cat": "town",
        "interior": ["tavern"],
        "tags": [*COMMON_TAGS, "골목술집", "맥주집", "납유리창", "alehouse", "alley-pub", "taproom"],
        "width": 6,
        "height": 6,
        "stamps": b5_stamps,
        "doorEvents": [
            {
                "x": 3, "y": 3, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 6. `c03_rooftop_beer_garden` — 옥상 테라스 루프탑 주점 (12x9, 1 door -> large)
    # =========================================================================
    cobble_variants = ["rd_cobble_deck_mA", "rd_cobble_deck_mC", "rd_cobble_deck_mB", "rd_cobble_deck_mD"]
    b6_stamps: list[dict[str, Any]] = [
        {"part": "rd_deck_west_hip_1x5", "x": 0, "y": 2},
        # North parapet row across x=1..6, y=2
        {"part": "rd_parapet_north_nw_1x1", "x": 1, "y": 2},
        *[{"part": "rd_parapet_north_m_1x1", "x": cx, "y": 2} for cx in range(2, 6)],
        {"part": "rd_parapet_north_ne_1x1", "x": 6, "y": 2},
        # Intact lower cobblestone rooftop floor across x=1..6, y=3..5
        *[
            {"part": cobble_variants[(cx * 3 + cy) % 4], "x": cx, "y": cy}
            for cy in range(3, 6)
            for cx in range(1, 7)
        ],
        # Upper stone parapets framing the rooftop beer garden (100% clean perimeter!)
        {"part": "rd_parapet_west_1x1", "x": 1, "y": 3},
        {"part": "rd_parapet_west_1x1", "x": 1, "y": 4},
        {"part": "rd_parapet_east_1x1", "x": 6, "y": 3},
        {"part": "rd_parapet_east_1x1", "x": 6, "y": 4},
        {"part": "rd_parapet_south_sw_1x1", "x": 1, "y": 5},
        *[{"part": "rd_parapet_south_m_1x1", "x": cx, "y": 5} for cx in range(2, 6)],
        {"part": "rd_parapet_south_se_1x1", "x": 6, "y": 5},
        # Rooftop beer garden outdoor tables, kegs & specials menu inside x=2..5, y=3..4!
        {"part": "c03_addon_tavern_table_2x1", "x": 2, "y": 3},
        {"part": "c03_addon_tavern_table_2x1", "x": 4, "y": 3},
        {"part": "c03_addon_keg_rack_2x1", "x": 2, "y": 4},
        {"part": "c03_addon_menu_board_1x1", "x": 5, "y": 4},

        # Front terracotta eave skirt under terrace (x=1..7, y=6)
        *[{"part": "rd_skirt_eave_mA" if cx % 2 == 1 else "rd_skirt_eave_mB", "x": cx, "y": 6} for cx in range(1, 7)],
        {"part": "rd_skirt_eave_r", "x": 7, "y": 6},

        # Right elevated 2F cross-gable taproom penthouse (x=7..10, y=0..4) + East hip slope (x=11, y=2..5)
        {"part": "rd_gable_cap_4x2", "x": 7, "y": 0},
        {"part": "rd_penthouse_back_l_1x1", "x": 7, "y": 3},
        {"part": "rd_penthouse_back_r_1x1", "x": 10, "y": 3},
        {"part": "tc_gable_front_4w", "x": 7, "y": 2},
        {"part": "rd_penthouse_wall_4x1", "x": 7, "y": 4},
        {"part": "rd_wing_east_hip_1x4", "x": 11, "y": 2},
        {"part": "rd_l_valley_step_1x1", "x": 7, "y": 5},
        {"part": "rd_skirt_eave_mA", "x": 8, "y": 5},
        {"part": "rd_skirt_eave_mB", "x": 9, "y": 5},
        {"part": "rd_skirt_eave_mA", "x": 10, "y": 5},

        # Forward Left-Wing 1F Stone Wall (x=0..7, y=7..8)
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 8,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "c03_addon_lantern_post_1x2", "x": 0, "y": 7},
        {"part": "tc_win_leaded_tavern_2w", "x": 1, "y": 7},
        {"part": "c03_sign_wine_cask_1x1", "x": 3, "y": 7},
        {"part": "cavity_double_2x2", "x": 4, "y": 7},
        {"part": "c03_sign_mug_1x1", "x": 6, "y": 7},
        {"part": "c03_addon_menu_board_1x1", "x": 7, "y": 8},

        # Recessed Right-Wing 1F Stone Wall (x=8..11, y=6..7)
        {
            "macro": "wall_span",
            "x": 8, "y": 6, "w": 4,
            "left": "tc_wall_stone1f_mA",
            "mids": ["tc_wall_stone1f_mB", "tc_wall_stone1f_mA"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
        {"part": "c03_win_warm_hearth_2w", "x": 9, "y": 6},
    ]
    buildings.append({
        "id": "c03_rooftop_beer_garden",
        "name": "옥상 테라스 루프탑 주점",
        "enName": "Rooftop Terrace Beer Garden",
        "description": "석조 난간으로 둘러싸인 2층 조약돌 옥상 테라스에 야외 맥주 테이블과 오크통이 펼쳐지고 포도주·맥주 간판이 내걸린 루프탑 와인·비어가든 주점.",
        "cat": "town",
        "interior": ["tavern"],
        "tags": [*COMMON_TAGS, "루프탑", "옥상주점", "비어가든", "와인바", "beer-garden", "rooftop-tavern", "wine-tavern"],
        "width": 12,
        "height": 9,
        "stamps": b6_stamps,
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
    # 7. `c03_riverside_twin_gable_inn` — 쌍박공 강변 여관 (12x10, 1 door -> large)
    # =========================================================================
    b7_stamps: list[dict[str, Any]] = [
        # Recessed central connecting hall (x=3..8 backing, visible x=4..7, y=2..8)
        {"part": "tc_addon_chimney_pair", "x": 5, "y": 2},
        {"part": "tc_roof_hip_mA", "x": 3, "y": 3},
        {"part": "tc_roof_hip_mB", "x": 4, "y": 3},
        {"part": "tc_roof_hip_mA", "x": 5, "y": 3},
        {"part": "tc_roof_hip_mA", "x": 6, "y": 3},
        {"part": "tc_roof_hip_mB", "x": 7, "y": 3},
        {"part": "tc_roof_hip_mA", "x": 8, "y": 3},
        {"part": "tg_courtyard_roof_shadow_l_2x3", "x": 3, "y": 3},
        {"part": "tg_courtyard_roof_shadow_l_2x3", "x": 4, "y": 3},
        {"part": "tg_band_stone_shaded_m", "x": 3, "y": 6},
        *[{"part": "tg_band_stone_m", "x": cx, "y": 6} for cx in range(4, 8)],
        {"part": "tg_band_stone_shaded_m", "x": 8, "y": 6},
        {"part": "tg_wall_stone1f_shaded_m", "x": 3, "y": 7},
        {"part": "tc_wall_stone1f_mB", "x": 4, "y": 7},
        {"part": "tc_wall_stone1f_mA", "x": 5, "y": 7},
        {"part": "tc_wall_stone1f_mA", "x": 6, "y": 7},
        {"part": "tc_wall_stone1f_mB", "x": 7, "y": 7},
        {"part": "tg_wall_stone1f_shaded_m", "x": 8, "y": 7},
        {"part": "tg_courtyard_wall_shadow_l_1x3", "x": 4, "y": 6},
        {"part": "c03_sign_inn_bed_1x1", "x": 4, "y": 7},
        {"part": "cavity_double_2x2", "x": 5, "y": 7},
        {"part": "addon_lantern_lit", "x": 7, "y": 7},
        {"part": "tc2_courtyard_floor_mA", "x": 4, "y": 9},
        {"part": "tc2_courtyard_floor_mB", "x": 5, "y": 9},
        {"part": "tc2_courtyard_floor_mA", "x": 6, "y": 9},
        {"part": "tc2_courtyard_floor_mB", "x": 7, "y": 9},
        {"part": "c03_addon_lantern_post_1x2", "x": 4, "y": 8},

        # West 4w Vertical Half-Timber & Stone Gable Wing (x=0..3, y=0..9)
        {"part": "tg_gable4_north_cap_4x2", "x": 0, "y": 0},
        {"part": "tc_gable_slope_4w", "x": 0, "y": 2},
        {"part": "tc_gable_front_4w", "x": 0, "y": 3},
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 4,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 5},
        {
            "macro": "band_span",
            "x": 0, "y": 7, "w": 4,
            "left": "tc_band_oak_l",
            "mids": ["tc_band_oak_m"],
            "right": "tc_band_oak_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 4,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 8},
        {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 8},

        # East 4w Vertical Half-Timber & Stone Gable Wing (x=8..11, y=0..9)
        {"part": "tg_gable4_north_cap_4x2", "x": 8, "y": 0},
        {"part": "tc_gable_slope_4w", "x": 8, "y": 2},
        {"part": "tc_gable_front_4w", "x": 8, "y": 3},
        {
            "macro": "wall_span",
            "x": 8, "y": 5, "w": 4,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mB", "tc_wall_timber2f_mA"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "c03_win_warm_hearth_2w", "x": 9, "y": 5},
        {
            "macro": "band_span",
            "x": 8, "y": 7, "w": 4,
            "left": "tc_band_oak_l",
            "mids": ["tc_band_oak_m"],
            "right": "tc_band_oak_r",
        },
        {
            "macro": "wall_span",
            "x": 8, "y": 8, "w": 4,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mB", "tc_wall_stone1f_mA"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "tc_win_flowerbox_lit_2w", "x": 9, "y": 8},
        {"part": "mc_addon_ivy_wall_1x2", "x": 11, "y": 8},
    ]
    buildings.append({
        "id": "c03_riverside_twin_gable_inn",
        "name": "쌍박공 강변 여관",
        "enName": "Riverside Twin-Gable Inn",
        "description": "담쟁이 낀 석축과 하프팀버 쌍둥이 수직박공 양익 사이 아늑한 강변 전정에 황금빛 벽난로 불빛 창문이 빛나는 수변 여관.",
        "cat": "town",
        "interior": ["tavern"],
        "tags": [*COMMON_TAGS, "강변여관", "쌍박공", "수변숙소", "riverside-inn", "twin-gable", "waterfront-inn"],
        "width": 12,
        "height": 10,
        "stamps": b7_stamps,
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
    # 8. `c03_hunters_timber_lodge` — 통나무 사냥꾼 산장 여관 (10x7, 1 door -> medium)
    # =========================================================================
    b8_stamps: list[dict[str, Any]] = [
        {"part": "ci_chimney_hearth_2x2", "x": 2, "y": 0},
        {
            "macro": "ridge_span",
            "x": 0, "y": 1, "w": 10,
            "left": "tg_roof_l",
            "mids": ["tg_roof_mA", "tg_roof_mB", "tg_roof_mA", "tg_roof_mB", "tg_roof_mA", "tg_roof_mB"],
            "right": "tg_roof_r",
        },
        {"part": "tg_dormer_thatch_2w", "x": 6, "y": 2},
        {
            "macro": "band_span",
            "x": 0, "y": 4, "w": 10,
            "left": "wt_band_l",
            "mids": ["wt_band_m"],
            "right": "wt_band_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 10,
            "left": "tg_wall_farm1f_l",
            "mids": [
                "tg_wall_farm1f_mA", "tg_wall_farm1f_mB", "tg_wall_farm1f_mA", "tg_wall_farm1f_mA",
                "tg_wall_farm1f_mB", "tg_wall_farm1f_mA", "tg_wall_farm1f_mB", "tg_wall_farm1f_mA",
            ],
            "right": "tg_wall_farm1f_r",
        },
        {"part": "c03_sign_mug_1x1", "x": 0, "y": 5},
        {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 5},
        {"part": "cavity_double_2x2", "x": 4, "y": 5},
        {"part": "tg_entry_hood_4x3", "x": 3, "y": 4},
        {"part": "tg_alcove_barrel_3x2", "x": 7, "y": 5},
    ]
    buildings.append({
        "id": "c03_hunters_timber_lodge",
        "name": "통나무 사냥꾼 산장 여관",
        "enName": "Hunter's Thatch & Timber Lodge",
        "description": "두터운 황금 초가지붕과 연기 피어오르는 화덕 굴뚝 아래 장작더미·오크통 벽감과 따뜻한 난로 창문이 반기는 숲속 사냥꾼 산장 여관.",
        "cat": "town",
        "interior": ["tavern"],
        "tags": [*COMMON_TAGS, "산장", "사냥꾼여관", "통나무집", "초가여관", "lodge", "hunting-lodge", "cabin-inn"],
        "width": 10,
        "height": 7,
        "stamps": b8_stamps,
        "doorEvents": [
            {
                "x": 4, "y": 5, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    # =========================================================================
    # 9. `c03_noble_boutique_hotel` — 귀족 부티크 호텔 (12x10, 1 door -> large)
    # =========================================================================
    b9_stamps: list[dict[str, Any]] = [
        {
            "macro": "ridge_span",
            "x": 0, "y": 1, "w": 12,
            "left": "rm_roof_l",
            "mids": [
                "rm_roof_mA", "rm_roof_mB", "rm_roof_mA", "rm_roof_mA",
                "rm_roof_mA", "rm_roof_mA", "rm_roof_mB", "rm_roof_mA",
            ],
            "right": "rm_roof_r",
        },
        {"part": "sl_crown_royal_dome", "x": 4, "y": 0},
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 12,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rm_win_juliette_lit_2w", "x": 1, "y": 4},
        {"part": "rm_win_juliette_lit_2w", "x": 9, "y": 4},
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 12,
            "left": "rm_band_l",
            "mids": ["rm_band_m"],
            "right": "rm_band_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 12,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 9, "y": 7},
        # Paved hotel forecourt aprons + twin bistro tables + twin lantern posts
        *[{"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 9} for cx in (1, 2, 3, 8, 9, 10)],
        {"part": "c03_addon_tavern_table_2x1", "x": 1, "y": 9},
        {"part": "c03_addon_tavern_table_2x1", "x": 9, "y": 9},
        {"part": "c03_addon_lantern_post_1x2", "x": 3, "y": 8},
        {"part": "c03_addon_lantern_post_1x2", "x": 8, "y": 8},

        # Forward-stepping (+1 tile south) 4w Classical Marble Pediment Hotel Portico (x=4..7, y=3..9)
        {"part": "rm_pediment_4w", "x": 4, "y": 3},
        {
            "macro": "wall_span",
            "x": 4, "y": 5, "w": 4,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rm_win_juliette_lit_2w", "x": 5, "y": 5},
        {
            "macro": "band_span",
            "x": 4, "y": 7, "w": 4,
            "left": "rm_band_l",
            "mids": ["rm_band_m"],
            "right": "rm_band_r",
        },
        {
            "macro": "wall_span",
            "x": 4, "y": 8, "w": 4,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c03_sign_wine_cask_1x1", "x": 4, "y": 8},
        {"part": "rm_cavity_marble_2x2", "x": 5, "y": 8},
        {"part": "c03_sign_inn_bed_1x1", "x": 7, "y": 8},
    ]
    buildings.append({
        "id": "c03_noble_boutique_hotel",
        "name": "귀족 부티크 호텔",
        "enName": "Royal Marble Boutique Hotel",
        "description": "망사르드 지붕 위 왕실 돔과 백대리석 고전 페디먼트 현관, 연철 줄리에트 발코니 객실창을 갖춘 상류층 귀족 부티크 호텔.",
        "cat": "town",
        "interior": ["tavern"],
        "tags": [*COMMON_TAGS, "부티크호텔", "귀족호텔", "대리석호텔", "영빈관", "hotel", "boutique-hotel", "grand-hotel", "noble-inn"],
        "width": 12,
        "height": 10,
        "stamps": b9_stamps,
        "doorEvents": [
            {
                "x": 5, "y": 8, "w": 2, "h": 2,
                "cavity": "rm_cavity_marble_2x2",
                "doorClosed": "door_arch_iron_f0",
                "doorStrip": "door_arch_iron_strip",
            },
        ],
    })

    # =========================================================================
    # 10. `c03_balcony_grand_tavern` — 2층 발코니 대여관 (16x10, xlarge)
    #     Unified 2-story royal blue-slate & half-timber balcony guild tavern:
    #     ONE cohesive blue-slate roof system + twin cantilevered carved-oak 2F
    #     wing balconies + consistent cut-stone 1F plinth + projecting central porch!
    # =========================================================================
    b10_stamps: list[dict[str, Any]] = [
        # 1) Continuous 16w Steep Blue-Slate Main Roof (`x=0..15, y=1..3`) + Twin Chimneys & Slate Dormers
        {"part": "tc2_chimney_stone_2x2", "x": 1, "y": 0},
        {"part": "tc2_chimney_stone_2x2", "x": 13, "y": 0},
        {
            "macro": "ridge_span",
            "x": 0, "y": 1, "w": 16,
            "left": "tc2_roof_main_l",
            "mids": ["tc2_roof_main_mA", "tc2_roof_main_mB"] * 6,
            "right": "tc2_roof_main_r",
        },
        {"part": "c03_dormer_slate_oak_2x2", "x": 2, "y": 1},
        {"part": "c03_dormer_slate_oak_2x2", "x": 12, "y": 1},

        # 2) Left Wing (`x=0..4, y=4..8`): 2F Half-Timber Balcony Gallery + Consistent Cut-Stone 1F Plinth
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 5,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB", "tc_wall_timber2f_mA"],
            "right": "tc_wall_timber2f_mB",
        },
        {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 4},
        {"part": "tc_win_casement_lit_1w", "x": 3, "y": 4},
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 5,
            "left": "tc_band_oak_l",
            "mids": ["tc_band_oak_m"],
            "right": "tc_band_oak_m",
        },
        {"part": "c03_balcony_oak_3x2", "x": 1, "y": 5},
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 5,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB", "tc_wall_stone1f_mA"],
            "right": "tc_wall_stone1f_mB",
        },
        {"part": "addon_lantern_lit", "x": 0, "y": 7},
        {"part": "tc_win_leaded_tavern_2w", "x": 2, "y": 7},
        {"part": "c03_sign_inn_bed_1x1", "x": 4, "y": 7},
        # Paved West Beer-Garden Forecourt Apron (`x=1..4, y=9`)
        *[{"part": "tc2_courtyard_floor_mA" if cx % 2 == 1 else "tc2_courtyard_floor_mB", "x": cx, "y": 9} for cx in range(1, 5)],
        {"part": "c03_addon_lantern_post_1x2", "x": 1, "y": 8},
        {"part": "c03_addon_tavern_table_2x1", "x": 2, "y": 9},

        # 3) Right Wing (`x=11..15, y=4..8`): Mirror-Symmetric 2F Balcony Gallery + Cut-Stone 1F Plinth
        {
            "macro": "wall_span",
            "x": 11, "y": 4, "w": 5,
            "left": "tc_wall_timber2f_mA",
            "mids": ["tc_wall_timber2f_mB", "tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tc_win_casement_lit_1w", "x": 12, "y": 4},
        {"part": "c03_win_warm_hearth_2w", "x": 13, "y": 4},
        {
            "macro": "band_span",
            "x": 11, "y": 6, "w": 5,
            "left": "tc_band_oak_m",
            "mids": ["tc_band_oak_m"],
            "right": "tc_band_oak_r",
        },
        {"part": "c03_balcony_oak_3x2", "x": 12, "y": 5},
        {
            "macro": "wall_span",
            "x": 11, "y": 7, "w": 5,
            "left": "tc_wall_stone1f_mA",
            "mids": ["tc_wall_stone1f_mB", "tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "c03_sign_wine_cask_1x1", "x": 11, "y": 7},
        {"part": "tc_win_leaded_tavern_2w", "x": 12, "y": 7},
        {"part": "addon_lantern_lit", "x": 15, "y": 7},
        # Paved East Beer-Garden Forecourt Apron (`x=11..14, y=9`)
        *[{"part": "tc2_courtyard_floor_mB" if cx % 2 == 1 else "tc2_courtyard_floor_mA", "x": cx, "y": 9} for cx in range(11, 15)],
        {"part": "c03_addon_keg_rack_2x1", "x": 12, "y": 9},
        {"part": "c03_addon_lantern_post_1x2", "x": 14, "y": 8},

        # 4) Central 6w Forward-Stepping Grand Pavilion (`x=5..10, y=0..9`, +1 tile south!)
        {"part": "c03_pavilion_seam_l_1x4", "x": 5, "y": 5},
        {"part": "ci_crown_weathervane_2x2", "x": 7, "y": 0},
        {"part": "c03_gable_slate_grand_6x4", "x": 5, "y": 1},
        {
            "macro": "wall_span",
            "x": 5, "y": 5, "w": 6,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB", "tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tc2_banner_guild_1x2", "x": 5, "y": 5},
        {"part": "c03_win_warm_hearth_2w", "x": 6, "y": 5},
        {"part": "c03_win_warm_hearth_2w", "x": 8, "y": 5},
        {"part": "c03_balcony_oak_4x1", "x": 6, "y": 6},
        {"part": "tc2_banner_guild_1x2", "x": 10, "y": 5},
        {
            "macro": "band_span",
            "x": 5, "y": 7, "w": 6,
            "left": "tc_band_oak_l",
            "mids": ["tc_band_oak_m"],
            "right": "tc_band_oak_r",
        },
        {
            "macro": "wall_span",
            "x": 5, "y": 8, "w": 6,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB", "tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "c03_ao_pavilion_r_2x5", "x": 10, "y": 4},
        {"part": "c03_sign_mug_1x1", "x": 5, "y": 8},
        {"part": "cavity_double_2x2", "x": 7, "y": 8},
        {"part": "c03_porch_slate_4x3", "x": 6, "y": 7},
        {"part": "c03_addon_menu_board_1x1", "x": 10, "y": 9},
    ]
    buildings.append({
        "id": "c03_balcony_grand_tavern",
        "name": "2층 발코니 대여관",
        "enName": "Twin-Balcony Grand Guild Tavern",
        "description": "통일된 청슬레이트 지붕과 좌우 대칭 2층 참나무 발코니, 1층 석조 기단과 중앙 돌출 포치 입구, 전정 야외 맥주석을 갖춘 초대형 길드 대여관.",
        "cat": "town",
        "interior": ["tavern"],
        "tags": [*COMMON_TAGS, "대여관", "발코니여관", "길드주점", "연회장", "grand-tavern", "balcony-inn", "guild-tavern"],
        "width": 16,
        "height": 10,
        "stamps": b10_stamps,
        "doorEvents": [
            {
                "x": 7, "y": 8, "w": 2, "h": 2,
                "cavity": "cavity_double_2x2",
                "doorClosed": "door_tavern_double_f0",
                "doorStrip": "door_tavern_double_strip",
            },
        ],
    })

    return buildings


def main() -> None:
    new_parts = author_c03_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_inn_tavern_buildings()
    pack_doc = emit_pack_outputs(
        "cat03_inns_taverns",
        "여관·주점·숙박 10종",
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=0,
    )
    tiers = [f"{b['id']}={b['tier']}({b['width']}x{b['height']})" for b in pack_doc["buildings"]]
    print(
        f"[cat03_inns_taverns] OK: new_parts={len(new_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}\n  "
        + "\n  ".join(tiers)
    )


if __name__ == "__main__":
    main()
