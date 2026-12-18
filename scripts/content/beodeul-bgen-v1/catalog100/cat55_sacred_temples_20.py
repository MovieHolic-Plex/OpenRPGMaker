#!/usr/bin/env python3
"""Category 55 (`cat55_sacred_temples_20` — 성소·예배당·수도원·회랑·종탑·대성당 20종) Builder.

Built strictly to the `building-gen-v2` 2-Layer Modular Architecture & Spatial Depth Laws (SD1–SD5)
and Anti-Prosecutor Zero-Defect Rules:
  - SD1: Mandatory ±1~2 tile baseline depth offsets across EVERY building + crisp vertical AO seams.
  - SD2: Unified roof palette cohesion per mass & strict horizontal/vertical window grid alignment (overlap=0).
  - SD3: True 3/4 orthographic volume on all spires, domes, bell-cotes, kilns, and colonnades.
  - SD4: Balanced mix of 026-lineage flat-roof sanctuaries (>=16–48px visible 3/4 slab decks),
         U-courtyard cloisters, cruciform churches, twin-tower gatehouses, and monastic abbeys.
  - SD5: True 2-layer separation (`pv=0`, `av=0`, `#000000=0px`, `pixelDiff=0`), hero-scale `24x32`
         animated doors, and rich Korean+English assistant metadata (`cat` in `{"town", "castle"}`).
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

PACK_SLUG = "cat55_sacred_temples_20"
PACK_TITLE = "성소·예배당·수도원·회랑·종탑·대성당 20종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

CANONICAL_INTERIORS = {
    "chapel",
    "library",
    "study",
    "great_hall",
    "inn",
    "apothecary",
    "house",
    "waiting_room",
}

# Locked 91-color Beodeul City palette tokens (`beodeul-city.json`, zero #000000, binary alpha)
C_NAVY0 = pal_color("#071528")
C_INDIGO_DK = pal_color("#201e45")
C_PLUM_DK = pal_color("#2b203f")
C_SLATE_DK = pal_color("#212d42")
C_INDIGO_MD = pal_color("#2e2b66")
C_BLUE_LIT = pal_color("#524cb1")
C_BLUE_HI = pal_color("#5650b5")
C_LAVENDER = pal_color("#cbc6e5")
C_LAVENDER_HI = pal_color("#ccc7e6")

C_IRON0 = pal_color("#262729")
C_IRON1 = pal_color("#37383c")
C_IRON2 = pal_color("#4b4b52")
C_SLATE_MD = pal_color("#5a5b62")
C_PATINA_MD = pal_color("#5b6667")
C_PATINA_DK = pal_color("#374243")
C_TEAL_HI = pal_color("#3fa2ae")
C_GREY_SH = pal_color("#777579")
C_SLATE_LT = pal_color("#797a84")
C_STONE_MID = pal_color("#929391")
C_MORTAR = pal_color("#929491")
C_STONE_LT = pal_color("#a8aaa7")
C_ASHLAR_A = pal_color("#c4c6c3")
C_ASHLAR_B = pal_color("#c5c7c4")
C_LIMESTONE = pal_color("#d9d2be")
C_ALABASTER = pal_color("#dee0dd")
C_WHITE = pal_color("#f7fdff")

C_PL_SHD = pal_color("#867972")
C_PL_WARM_SH = pal_color("#9a8c81")
C_PL_MID = pal_color("#ad9d94")
C_PL_TAUPE = pal_color("#b1a094")
C_PL_WARM = pal_color("#c8b5a8")
C_MARBLE_A = pal_color("#e5d4c3")
C_MARBLE_B = pal_color("#ebd5c5")
C_MARBLE_C = pal_color("#ecd6c6")
C_MARBLE_LT = pal_color("#f0d9c9")
C_MARBLE_HI = pal_color("#f4ddcc")

C_GOLD_HI = pal_color("#f0df97")
C_GOLD = pal_color("#fbc10d")
C_BRASS = pal_color("#c69250")
C_AMBER = pal_color("#c97a33")
C_FLAME_OR = pal_color("#ba7033")
C_FLAME_RD = pal_color("#b85530")
C_BRONZE = pal_color("#ad793e")
C_BRONZE_SH = pal_color("#885a26")
C_WOOD0 = pal_color("#1e150a")
C_WOOD1 = pal_color("#22150c")
C_WOOD2 = pal_color("#312210")
C_WOOD3 = pal_color("#452a17")
C_WOOD4 = pal_color("#653f23")

C_RED_DK = pal_color("#502120")
C_RED_MD = pal_color("#793130")
C_RED_LT = pal_color("#923b3a")
C_CRIMSON = pal_color("#a40100")
C_PLUM_GLASS = pal_color("#703f57")

C_GRN0 = pal_color("#3f723e")
C_GRN1 = pal_color("#618c3b")
C_GRN2 = pal_color("#729c44")
C_GRN3 = pal_color("#84ab52")
C_GRN_HI = pal_color("#8bb14e")

COMMON_SACRED_TAGS = [
    "버들항",
    "성소",
    "신전",
    "예배당",
    "수도원",
    "공간감",
    "beodeul",
    "sacred",
    "sanctuary",
    "temple",
    "chapel",
]


class PixelCanvas:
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
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.px(x, y, col)

    def to_overlay_image(self) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"Overlay sub-cell ({tx},{ty}) is 100% opaque; must retain transparent pixels for 2-layer upper"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 6 SIGNATURE SACRED & MONASTIC PARTS (`c55_*`)
# =============================================================================


def make_c55_crest_sunburst_pediment_4x2() -> Image.Image:
    """`c55_crest_sunburst_pediment_4x2` (`4x2`): gilded sunburst temple pediment crest."""
    cv = PixelCanvas(4, 2)

    # 1. Horizontal classical marble entablature & dentil cornice (`x=2..61, y=23..29`)
    cv.rect(2, 23, 61, 27, C_ALABASTER)
    cv.hline(2, 61, 23, C_WHITE)
    cv.hline(3, 60, 24, C_MARBLE_HI)
    for dx in range(4, 59, 3):
        cv.px(dx, 25, C_PL_MID)
        cv.px(dx + 1, 25, C_WHITE)
    cv.hline(2, 61, 26, C_LIMESTONE)
    cv.hline(2, 61, 27, C_IRON1)
    cv.hline(3, 61, 28, C_IRON0)
    cv.vline(61, 23, 28, C_IRON0)

    # 2. Triangular classical raking pediment + royal-indigo & gilt tympanum (`y=5..22`)
    for y in range(5, 23):
        t = (y - 5) / 17.0
        half = int(round(2 + t * 27))
        x0, x1 = 31 - half, 32 + half
        for x in range(x0, x1 + 1):
            dist_edge = min(x - x0, x1 - x)
            if dist_edge == 0:
                cv.px(x, y, C_WHITE if x < 32 else C_IRON1)
            elif dist_edge == 1:
                cv.px(x, y, C_WHITE if x < 32 else C_STONE_LT)
            elif dist_edge == 2:
                cv.px(x, y, C_MARBLE_HI if x < 32 else C_PL_MID)
            elif dist_edge == 3:
                cv.px(x, y, C_IRON1 if y < 12 else C_PL_WARM_SH)
            else:
                # Recessed lapis-indigo sacred tympanum field
                cv.px(x, y, C_INDIGO_MD if (x + y) % 3 != 0 else C_INDIGO_DK)

    # 3. Apex & corner gilded acroteria palmettes
    cv.vline(31, 1, 5, C_GOLD_HI)
    cv.vline(32, 1, 5, C_GOLD)
    cv.hline(29, 34, 3, C_GOLD_HI)
    cv.hline(30, 33, 2, C_WHITE)
    cv.px(34, 3, C_BRASS)
    for ax in (3, 59):
        cv.vline(ax, 19, 22, C_GOLD_HI if ax < 32 else C_GOLD)
        cv.px(ax + 1, 20, C_BRASS)

    # 4. Blazing 9-Ray Gilded Sunburst Medallion inside tympanum (`cx=31.5, cy=16.5`)
    rays = [
        (-9, 1), (-7, -2), (-5, -5), (-2, -7), (0, -8),
        (3, -7), (6, -5), (8, -2), (10, 1),
    ]
    for rx, ry in rays:
        for step in range(3, 9):
            px = int(round(31.5 + rx * step / 8.0))
            py = int(round(17.5 + ry * step / 8.0))
            if 7 <= py <= 22:
                cv.px(px, py, C_GOLD_HI if step < 6 else C_GOLD)
    # Solar halo & gleaming white-gold disc (`x=28..35, y=13..20`)
    for y in range(13, 21):
        for x in range(27, 37):
            d = math.hypot(x - 31.5, y - 16.8)
            if d <= 2.2:
                cv.px(x, y, C_WHITE if x <= 31 and y <= 16 else C_GOLD_HI)
            elif d <= 3.8:
                cv.px(x, y, C_GOLD if x <= 32 else C_BRASS)
            elif d <= 4.7 and y <= 21:
                cv.px(x, y, C_BRONZE_SH)

    return cv.to_overlay_image()


def make_c55_arcade_cloister_bay_2x2() -> Image.Image:
    """`c55_arcade_cloister_bay_2x2` (`2x2`): vaulted monastic cloister twin-arch column bay."""
    cv = PixelCanvas(2, 2)

    # 1. Moulded top cornice stringcourse (`x=1..30, y=1..3`) keeping `x=0,31` & `y=0` transparent
    cv.hline(1, 30, 1, C_WHITE)
    cv.hline(1, 30, 2, C_LIMESTONE)
    cv.hline(1, 30, 3, C_IRON1)

    # 2. Carved spandrel masonry block (`x=1..30, y=4..29`)
    cv.rect(1, 4, 30, 29, C_ASHLAR_A)

    # 3. Twin pointed cloister vault openings (`bx=4..13` and `bx=18..27`, `y=5..26`)
    for bx0, bx1 in ((4, 13), (18, 27)):
        bcx = (bx0 + bx1) / 2.0
        for y in range(5, 27):
            half_span = 5.2 if y >= 10 else max(1.2, (y - 4) * 0.95)
            for x in range(bx0, bx1 + 1):
                dx = abs(x - bcx)
                if dx <= half_span:
                    if y <= 11:
                        # Deep vaulted cloister ceiling shadow
                        cv.px(x, y, C_NAVY0 if y < 9 else C_INDIGO_DK)
                    elif y <= 21:
                        # Recessed sunlit rear ambulatory plaster wall
                        cv.px(x, y, C_PL_SHD if x < bcx else C_PL_MID)
                    else:
                        # Walkable cloister ambulatory stone flags
                        cv.px(x, y, C_LIMESTONE if (x + y) % 3 == 0 else C_STONE_MID)
                elif dx <= half_span + 1.1:
                    # Pointed stone arch voussoir ring
                    cv.px(x, y, C_WHITE if x < bcx else C_GREY_SH)

    # Hanging sanctuary brass oil lamp inside left cloister bay (`x=8..9, y=9..15`)
    cv.vline(8, 7, 11, C_IRON1)
    cv.hline(7, 10, 12, C_BRASS)
    cv.rect(8, 13, 9, 14, C_GOLD_HI)
    cv.px(8, 13, C_WHITE)
    cv.px(9, 15, C_GOLD)

    # 4. Outer half-piers (`x=1..3`, `x=28..30`) + central coupled marble colonnette (`x=14..17`)
    for px0, pw, shaded in ((1, 3, False), (14, 4, False), (28, 3, True)):
        for x in range(px0, px0 + pw):
            col = C_WHITE if (x == px0 and not shaded) else (C_ALABASTER if x <= px0 + 1 else C_STONE_MID)
            if x == px0 + pw - 1:
                col = C_IRON1 if shaded else C_GREY_SH
            cv.vline(x, 10, 26, col)
        # Carved foliate capital (`y=9..10`) & attic base (`y=26`)
        cv.hline(px0, px0 + pw - 1, 9, C_WHITE)
        cv.hline(px0, px0 + pw - 1, 10, C_GOLD_HI if px0 == 14 else C_MARBLE_HI)
        cv.hline(px0, px0 + pw - 1, 26, C_WHITE)

    # Gilded quatrefoil spandrel boss between twin arches (`x=15..16, y=5..6`)
    cv.rect(15, 5, 16, 6, C_GOLD)
    cv.px(15, 5, C_GOLD_HI)

    # 5. Low cloister dwarf-wall curb & stepped threshold (`x=1..30, y=27..30`)
    cv.hline(1, 30, 27, C_WHITE)
    cv.rect(1, 28, 30, 29, C_LIMESTONE)
    for kx in range(3, 29, 4):
        cv.px(kx, 28, C_PL_MID)
    cv.hline(1, 30, 30, C_IRON0)
    cv.vline(30, 2, 30, C_IRON0)

    return cv.to_overlay_image()


def make_c55_addon_incense_tripod_1x2() -> Image.Image:
    """`c55_addon_incense_tripod_1x2` (`1x2`): sacred gilded bronze incense brazier tripod."""
    cv = PixelCanvas(1, 2)

    # 1. Curling sacred frankincense smoke wisps (`y=1..9`)
    smoke_pts = [
        (8, 1, C_LAVENDER),
        (7, 2, C_WHITE), (8, 2, C_LAVENDER_HI),
        (6, 3, C_WHITE), (7, 3, C_LAVENDER),
        (7, 4, C_WHITE), (8, 4, C_LAVENDER_HI),
        (8, 5, C_WHITE), (9, 5, C_LAVENDER),
        (7, 6, C_WHITE), (8, 6, C_LAVENDER_HI),
        (6, 7, C_LAVENDER), (7, 7, C_WHITE), (8, 7, C_GOLD_HI),
    ]
    for sx, sy, sc in smoke_pts:
        cv.px(sx, sy, sc)

    # 2. Glowing ruby & golden frankincense coals (`y=8..10, x=5..10`)
    cv.hline(6, 9, 8, C_GOLD_HI)
    cv.px(7, 8, C_WHITE)
    cv.hline(5, 10, 9, C_GOLD)
    cv.px(6, 9, C_CRIMSON)
    cv.px(9, 9, C_FLAME_RD)
    cv.hline(4, 11, 10, C_AMBER)
    cv.px(5, 10, C_CRIMSON)
    cv.px(8, 10, C_GOLD_HI)

    # 3. Perforated gilded bronze censer basin & ring handles (`y=11..16, x=2..13`)
    cv.hline(3, 12, 11, C_GOLD_HI)
    cv.hline(8, 12, 11, C_GOLD)
    cv.vline(2, 12, 14, C_GOLD_HI)   # West ring handle
    cv.vline(13, 12, 14, C_BRONZE_SH)  # East ring handle
    for y, (x0, x1) in ((12, (3, 12)), (13, (3, 12)), (14, (4, 11)), (15, (5, 10))):
        for x in range(x0, x1 + 1):
            if y == 13 and x in (5, 7, 9):
                cv.px(x, y, C_CRIMSON if x == 7 else C_WHITE)  # perforated ember vents
            elif x <= 5:
                cv.px(x, y, C_GOLD_HI)
            elif x <= 8:
                cv.px(x, y, C_GOLD)
            elif x < x1:
                cv.px(x, y, C_BRASS)
            else:
                cv.px(x, y, C_WOOD2)
    cv.hline(6, 9, 16, C_BRONZE_SH)

    # 4. Three slender curved bronze tripod legs (`y=17..28`) + stretcher ring (`y=22`)
    for y in range(17, 29):
        spread = (y - 17) // 4  # 0..2
        lx = 5 - spread
        rx = 10 + spread
        # Left sunlit leg
        cv.px(lx, y, C_GOLD_HI if y < 24 else C_GOLD)
        cv.px(lx + 1, y, C_BRONZE_SH)
        # Central front leg
        cv.px(7, y, C_GOLD)
        cv.px(8, y, C_WOOD3)
        # Right shaded leg
        cv.px(rx - 1, y, C_BRASS)
        cv.px(rx, y, C_WOOD1)

    cv.hline(4, 11, 22, C_GOLD)
    cv.hline(8, 11, 22, C_BRONZE_SH)

    # 5. Carved stone plinth pads & contact shadow (`y=29..30`)
    cv.hline(2, 13, 29, C_LIMESTONE)
    cv.hline(2, 6, 29, C_WHITE)
    cv.px(13, 29, C_IRON1)
    cv.hline(3, 14, 30, C_IRON0)

    return cv.to_overlay_image()


def make_c55_win_stained_triptych_3w() -> Image.Image:
    """`c55_win_stained_triptych_3w` (`3x2`): 3-lancet stained-glass sanctuary triptych window."""
    cv = PixelCanvas(3, 2)

    # Helper to draw a pointed Gothic lancet arch + stained glass interior
    def draw_lancet(x0: int, x1: int, y_top: int, y_bot: int, is_center: bool) -> None:
        cx = (x0 + x1) / 2.0
        half_w = (x1 - x0) / 2.0
        spring_y = y_top + 6
        for y in range(y_top, y_bot + 1):
            if y < spring_y:
                t = (y - y_top) / max(1.0, float(spring_y - y_top))
                span = half_w * (0.22 + 0.78 * math.sqrt(max(0.0, t)))
            else:
                span = half_w
            for x in range(x0 - 1, x1 + 2):
                dx = abs(x - cx)
                if dx <= span - 1.0:
                    # Leaded stained-glass mosaic
                    if (y - y_top) % 6 == 0 or (is_center and abs(x - cx) < 0.6 and y > spring_y + 4):
                        col = C_IRON0  # lead came
                    elif is_center:
                        # Golden Chalice & Radiant Cross in center lancet!
                        if int(round(abs(x - cx))) == 0 and (y_top + 4 <= y <= y_bot - 4):
                            col = C_WHITE if y < spring_y + 5 else C_GOLD_HI
                        elif y in (spring_y + 2, spring_y + 3) and abs(x - cx) <= 2.6:
                            col = C_GOLD_HI if x < cx else C_GOLD
                        elif y >= y_bot - 6 and abs(x - cx) <= 2.0:
                            col = C_GOLD
                        elif (x + y) % 5 == 0:
                            col = C_CRIMSON
                        elif y < spring_y + 4:
                            col = C_BLUE_HI if x < cx else C_BLUE_LIT
                        else:
                            col = C_INDIGO_MD if (x + y) % 2 == 0 else C_PLUM_GLASS
                    else:
                        # Flanking emerald, cerulean & sapphire jewel lancets
                        if abs(x - cx) <= 1.2 and y in (spring_y + 3, spring_y + 9):
                            col = C_GOLD_HI
                        elif (y // 3 + (0 if x < cx else 1)) % 3 == 0:
                            col = C_TEAL_HI
                        elif (x + y) % 4 == 0:
                            col = C_GRN_HI if x < cx else C_GRN1
                        else:
                            col = C_BLUE_LIT if x < cx else C_INDIGO_MD
                    cv.px(x, y, col)
                elif dx <= span + 0.6:
                    # Carved limestone arch & jamb surround
                    cv.px(x, y, C_WHITE if x < cx else (C_IRON1 if x > cx + half_w - 0.5 else C_ASHLAR_A))

    # Outer limestone hood-mould spandrel backing (`x=3..44, y=6..27`)
    cv.rect(4, 8, 43, 27, C_ALABASTER)
    cv.vline(3, 8, 27, C_WHITE)
    cv.vline(44, 8, 27, C_IRON1)

    # Draw flanking lancets (`x=5..14` & `x=33..42`, `y=6..26`) + taller central lancet (`x=17..30`, `y=2..26`)
    draw_lancet(5, 14, 6, 26, False)
    draw_lancet(33, 42, 6, 26, False)
    draw_lancet(17, 30, 2, 26, True)

    # Slender carved marble mullions (`x=15..16` & `x=31..32`, `y=8..26`) with golden capitals (`y=8`)
    for mx in (15, 31):
        cv.vline(mx, 8, 26, C_WHITE)
        cv.vline(mx + 1, 8, 26, C_PL_MID)
        cv.hline(mx, mx + 1, 8, C_GOLD_HI)
    # Apex golden trefoil finial above central arch (`x=23..24, y=1`)
    cv.hline(23, 24, 1, C_GOLD_HI)

    # Projecting moulded limestone sill (`x=2..45, y=27..29`) + 3 carved corbels (`y=30`)
    cv.hline(2, 45, 27, C_WHITE)
    cv.hline(2, 45, 28, C_LIMESTONE)
    cv.hline(3, 45, 29, C_IRON0)
    for cx0 in (7, 22, 37):
        cv.rect(cx0, 29, cx0 + 3, 30, C_ASHLAR_A)
        cv.px(cx0, 29, C_WHITE)
        cv.px(cx0 + 3, 30, C_IRON0)

    return cv.to_overlay_image()


def make_c55_addon_pilgrim_fountain_2x2() -> Image.Image:
    """`c55_addon_pilgrim_fountain_2x2` (`2x2`): octagonal stone monastic pilgrim fountain basin."""
    cv = PixelCanvas(2, 2)

    # 1. Grounded octagonal stone curb step + East/South drop shadow (`y=26..30, x=2..29`)
    cv.hline(4, 29, 30, C_IRON0)
    cv.vline(29, 20, 30, C_IRON0)
    cv.rect(3, 27, 28, 29, C_STONE_LT)
    cv.hline(3, 27, 27, C_WHITE)
    cv.hline(4, 28, 29, C_IRON1)

    # 2. Octagonal carved alabaster fountain basin (`cx=15.5, cy=20.0`, 3/4 oval perspective)
    for y in range(14, 27):
        if y <= 21:
            # 3/4 elliptical basin rim & shimmering holy water surface
            dy = (y - 17.5) / 4.2
            rx = 12.5 * math.sqrt(max(0.0, 1.0 - dy * dy * 0.55))
            x0, x1 = int(round(15.5 - rx)), int(round(15.5 + rx))
            for x in range(x0, x1 + 1):
                ed = min(x - x0, x1 - x)
                if y in (14, 21) or ed <= 1:
                    cv.px(x, y, C_WHITE if (y <= 16 or x < 14) else (C_IRON2 if x == x1 else C_ALABASTER))
                else:
                    # Shimmering cerulean-teal holy water with white ripples
                    d_mid = math.hypot((x - 15.5) * 0.7, y - 17.5)
                    if 3.2 <= d_mid <= 4.1 and (x + y) % 2 == 0:
                        cv.px(x, y, C_WHITE)
                    elif y <= 16:
                        cv.px(x, y, C_PATINA_DK)
                    else:
                        cv.px(x, y, C_TEAL_HI if (x + y) % 4 != 0 else C_BLUE_LIT)
        else:
            # Sculpted octagonal stone basin dado (`y=22..26`)
            inset = 1 if y >= 25 else 0
            x0, x1 = 4 + inset, 27 - inset
            for x in range(x0, x1 + 1):
                if x <= 7:
                    col = C_WHITE
                elif x <= 14:
                    col = C_MARBLE_HI
                elif x <= 21:
                    col = C_ALABASTER
                elif x < x1:
                    col = C_STONE_MID
                else:
                    col = C_IRON1
                if x in (9, 15, 22):
                    col = C_PL_MID  # octagonal facet rib
                cv.px(x, y, col)

    # 3. Central fluted stone fountain pillar (`x=13..18, y=5..17`) + gilded pilgrim shell & water jets
    cv.rect(14, 7, 17, 17, C_ALABASTER)
    cv.vline(14, 7, 17, C_WHITE)
    cv.vline(17, 7, 17, C_GREY_SH)
    cv.hline(12, 19, 10, C_WHITE)
    cv.hline(13, 18, 11, C_PL_MID)

    # Gilded scallop-shell / cross finial (`x=14..17, y=3..6`)
    cv.vline(15, 2, 6, C_GOLD_HI)
    cv.vline(16, 2, 6, C_GOLD)
    cv.hline(13, 18, 4, C_GOLD_HI)
    cv.px(18, 4, C_BRASS)

    # Twin sparkling water arcs splashing into basin (`x=10..12` & `x=19..21`, `y=11..17`)
    for wy, wx_l, wx_r in ((11, 12, 19), (12, 11, 20), (13, 11, 20), (14, 10, 21), (15, 10, 21), (16, 10, 21)):
        cv.px(wx_l, wy, C_WHITE if wy % 2 == 1 else C_TEAL_HI)
        cv.px(wx_r, wy, C_WHITE if wy % 2 == 0 else C_TEAL_HI)

    return cv.to_overlay_image()


def make_c55_finial_gothic_cross_2x3() -> Image.Image:
    """`c55_finial_gothic_cross_2x3` (`2x3`): soaring octagonal Gothic flèche spire with gilded cross."""
    cv = PixelCanvas(2, 3)

    # 1. Radiant gilded Celtic-Gothic Cross finial at apex (`x=11..20, y=0..9`)
    # Nimbus halo ring (`x=13..18, y=2..7`)
    for hx, hy in ((13, 3), (13, 6), (18, 3), (18, 6), (14, 2), (17, 2), (14, 7), (17, 7)):
        cv.px(hx, hy, C_BRASS)
    cv.vline(15, 0, 9, C_WHITE)
    cv.vline(16, 0, 9, C_GOLD)
    cv.hline(11, 20, 4, C_GOLD_HI)
    cv.hline(12, 19, 5, C_BRASS)
    cv.rect(15, 4, 16, 5, C_WHITE)

    # 2. Steep octagonal blue-slate & copper-ribbed Gothic spire (`y=10..29`) with golden crockets
    for y in range(10, 30):
        t = (y - 10) / 19.0
        half = int(round(1.5 + t * 7.5))  # 2 -> 9 (`x=6..25`)
        x0, x1 = 15 - half, 16 + half
        for x in range(x0, x1 + 1):
            if x == x0:
                cv.px(x, y, C_GOLD_HI if y % 4 == 0 else C_LAVENDER)
            elif x == x1:
                cv.px(x, y, C_GOLD if y % 4 == 0 else C_NAVY0)
            elif x in (15, 16):
                # Central copper-gold octagonal ridge rib
                cv.px(x, y, C_GOLD_HI if x == 15 and y % 3 == 0 else (C_PATINA_MD if x == 15 else C_PATINA_DK))
            elif x < 15:
                cv.px(x, y, C_BLUE_HI if (x + y) % 4 != 0 else C_BLUE_LIT)
            else:
                cv.px(x, y, C_INDIGO_MD if y % 3 != 0 else C_INDIGO_DK)
        # Projecting Gothic crocket buds every 4px
        if y % 4 == 2 and y >= 14:
            cv.px(x0 - 1, y, C_GOLD_HI)
            cv.px(x1 + 1, y, C_BRASS)

    # 3. Moulded white-alabaster octagonal belfry lantern (`x=6..25, y=30..39`)
    cv.hline(5, 26, 30, C_WHITE)
    cv.hline(5, 26, 31, C_IRON1)
    for y in range(32, 40):
        for x in range(7, 25):
            if x in (7, 8):
                cv.px(x, y, C_WHITE)
            elif x in (23, 24):
                cv.px(x, y, C_IRON1 if x == 24 else C_GREY_SH)
            else:
                cv.px(x, y, C_ALABASTER if x < 16 else C_STONE_LT)
    # Open lancet bell louver (`x=12..19, y=32..38`) with gleaming sanctuary bell
    cv.rect(12, 33, 19, 38, C_NAVY0)
    cv.hline(13, 18, 32, C_NAVY0)
    cv.rect(14, 34, 17, 36, C_GOLD)
    cv.vline(14, 34, 37, C_GOLD_HI)
    cv.hline(13, 18, 37, C_GOLD_HI)
    cv.px(18, 37, C_BRONZE_SH)
    cv.px(15, 38, C_WHITE)

    # 4. Flared lead & dressed-stone roof-saddle base (`y=40..46, x=4..27`)
    cv.hline(6, 25, 40, C_WHITE)
    for step in range(6):
        yy = 41 + step
        lx0 = max(4, 6 - step // 2)
        rx1 = min(27, 25 + step // 2)
        cv.hline(lx0, 15, yy, C_ASHLAR_B if step < 3 else C_SLATE_LT)
        cv.px(lx0, yy, C_WHITE)
        cv.hline(16, rx1, yy, C_SLATE_MD if step < 3 else C_IRON1)
        cv.px(rx1, yy, C_IRON0)

    return cv.to_overlay_image()


def author_c55_parts() -> list[Path]:
    """Author & verify all 6 `c55_*` sacred & monastic signature parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    for stale in PARTS_DIR.glob("*.png"):
        stale.unlink()

    specs: list[tuple[str, Image.Image]] = [
        ("c55_crest_sunburst_pediment_4x2.png", make_c55_crest_sunburst_pediment_4x2()),
        ("c55_arcade_cloister_bay_2x2.png", make_c55_arcade_cloister_bay_2x2()),
        ("c55_addon_incense_tripod_1x2.png", make_c55_addon_incense_tripod_1x2()),
        ("c55_win_stained_triptych_3w.png", make_c55_win_stained_triptych_3w()),
        ("c55_addon_pilgrim_fountain_2x2.png", make_c55_addon_pilgrim_fountain_2x2()),
        ("c55_finial_gothic_cross_2x3.png", make_c55_finial_gothic_cross_2x3()),
    ]
    saved: list[Path] = []
    for fname, im in specs:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=False))
    return saved


# =============================================================================
# PART B — SHARED ROOF/WALL SPAN HELPERS
# =============================================================================


def _stone_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    deck_variants: list[str],
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a stone-parapet flat roof (`x0..x0+w-1`, `y_north..y_north+deck_rows`)."""
    stamps: list[dict[str, Any]] = []
    x1 = x0 + w - 1
    y_south = y_north + deck_rows

    stamps.append({"part": "rd_parapet_north_nw_1x1" if west_parapet else "rd_parapet_north_m_1x1", "x": x0, "y": y_north})
    for cx in range(x0 + 1, x1):
        stamps.append({"part": "rd_parapet_north_m_1x1", "x": cx, "y": y_north})
    stamps.append({"part": "rd_parapet_north_ne_1x1" if east_parapet else "rd_parapet_north_m_1x1", "x": x1, "y": y_north})

    n_var = len(deck_variants)
    for cy in range(y_north + 1, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": deck_variants[(cx * 3 + cy) % n_var], "x": cx, "y": cy})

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


def _marble_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    deck_variants: list[str],
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a classical white-marble parapet flat roof (`x0..x0+w-1`, `y_north..y_north+deck_rows`)."""
    stamps: list[dict[str, Any]] = []
    x1 = x0 + w - 1
    y_south = y_north + deck_rows

    for cx in range(x0, x1 + 1):
        stamps.append({"part": "c19_parapet_marble_n", "x": cx, "y": y_north})

    n_var = len(deck_variants)
    for cy in range(y_north + 1, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": deck_variants[(cx * 3 + cy) % n_var], "x": cx, "y": cy})

    for cy in range(y_north + 1, y_south + 1):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})

    for cx in range(x0, x1 + 1):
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


def _terracotta_eave_span(x0: int, y: int, w: int, *, right_cap: bool = True) -> list[dict[str, Any]]:
    end_mid = x0 + w - 1 if right_cap else x0 + w
    out = [
        {"part": "rd_skirt_eave_mA" if (cx - x0) % 2 == 0 else "rd_skirt_eave_mB", "x": cx, "y": y}
        for cx in range(x0, end_mid)
    ]
    if right_cap:
        out.append({"part": "rd_skirt_eave_r", "x": x0 + w - 1, "y": y})
    return out


def _arch_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x, "y": y, "w": 2, "h": 2,
        "cavity": "cavity_arch_2x2",
        "doorClosed": "door_arch_iron_f0",
        "doorStrip": "door_arch_iron_strip",
    }


def _double_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x, "y": y, "w": 2, "h": 2,
        "cavity": "cavity_double_2x2",
        "doorClosed": "door_tavern_double_f0",
        "doorStrip": "door_tavern_double_strip",
    }


def _single_door(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x, "y": y, "w": 1, "h": 2,
        "cavity": "cavity_single_1x2",
        "doorClosed": "door_oak_single_f0",
        "doorStrip": "door_oak_single_strip",
    }


# =============================================================================
# PART C — ASSEMBLE EXACTLY 20 DISTINCT SACRED & MONASTIC BUILDINGS (`c55_*`)
# =============================================================================


def build_20_sacred_temples_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    marble_slabs = ["c19_slab_marble_coffer_1x1", "c17_slab_marble_a"]
    stone_slabs = ["c11_slab_stone_a", "c11_slab_stone_b"]
    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]
    copper_slabs = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    moss_slabs = ["c13_slab_moss_a", "c13_slab_moss_b"]
    whitewash_slabs = ["c18_slab_whitewash_a", "c18_slab_whitewash_b"]
    basalt_slabs = ["c21_slab_basalt_flat_a", "c21_slab_basalt_flat_b"]
    shingle_slabs = ["c31_roof_stone_shingle_a", "c31_roof_stone_shingle_b"]

    # =========================================================================
    # 01. `c55_wayside_stone_shrine` — 길가 돌감실 작은 성소 (5x6, small)
    #     Compact 5x6 Wayside Stone Shrine:
    #     Recessed 5w Stone-Slab Cell (x=0..4, y=1..4, baseline y=4) + Cross Finial
    #     + Forward (+1 tile south, baseline y=5) 3w Marble Altar Niche (x=1..3, y=2..5)
    # =========================================================================
    st_01: list[dict[str, Any]] = [
        *_stone_parapet_deck(0, 1, 5, 1, stone_slabs),
        {"part": "c07_cross_finial_2x2", "x": 1, "y": 0},
        {
            "macro": "wall_span",
            "x": 0, "y": 3, "w": 5,
            "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r",
        },
        {"part": "tw_win_arrow_slit_1w", "x": 0, "y": 3},
        {"part": "c55_addon_incense_tripod_1x2", "x": 4, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
        # Forward (+1 tile south!) 3w Altar Niche (`x=1..3, y=2..5`, baseline `y=5`)
        *_marble_parapet_deck(1, 2, 3, 1, marble_slabs),
        {
            "macro": "wall_span",
            "x": 1, "y": 4, "w": 3,
            "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r",
        },
        {"part": "addon_lantern_lit", "x": 1, "y": 4},
        {"part": "cavity_single_1x2", "x": 2, "y": 4},
        {"part": "c19_sign_hearth_cross_1x1", "x": 3, "y": 4},
    ]
    buildings.append({
        "id": "c55_wayside_stone_shrine",
        "name": "길가 돌감실 작은 성소",
        "enName": "Compact Wayside Stone Shrine",
        "description": "십자가 피니얼이 솟은 아담한 석조 본감실 앞으로 백대리석 제단 감실이 한 칸 전진 돌출하고, 청동 향로 삼각대와 성소 등불이 나그네를 맞이하는 5x6 길가 돌감실 성소.",
        "cat": "town",
        "interior": ["chapel"],
        "tags": [*COMMON_SACRED_TAGS, "길가성소", "돌감실", "작은성소", "사당", "향로", "wayside", "shrine", "altar", "town"],
        "width": 5,
        "height": 6,
        "stamps": st_01,
        "doorEvents": [_single_door(2, 4)],
    })

    # =========================================================================
    # 02. `c55_village_timber_bell_chapel` — 마을 목조 종루 예배당 (9x9, large)
    #     Recessed Left 5w Timber-Cobble Nave (x=0..4, y=2..7, baseline y=7) + Bell Arch
    #     + Forward Right (+1 tile south, baseline y=8) 4w Stave-Spire Bell Vestibule (x=5..8, y=0..8)
    # =========================================================================
    st_02: list[dict[str, Any]] = [
        {"macro": "ridge_span", "x": 0, "y": 2, "w": 6, "left": "wt_roof_l", "mids": ["wt_roof_mA", "wt_roof_mB"], "right": "wt_roof_r"},
        {"part": "c19_roof_bell_arch_2x2", "x": 2, "y": 1},
        {"macro": "band_span", "x": 0, "y": 5, "w": 6, "left": "wt_band_l", "mids": ["wt_band_m"], "right": "wt_band_m"},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 6, "left": "wt_wall_cobble1f_l", "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"], "right": "wt_wall_cobble1f_mA"},
        {"part": "wt_win_timber_lit_2w", "x": 1, "y": 6},
        {"part": "mc_win_arch_chapel_1w", "x": 3, "y": 6},
        {"part": "c01_addon_flowerbed_2x1", "x": 1, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 5},
        # Forward Right (+1 tile south!) 4w Timber Stave Bell-Tower Vestibule (`x=5..8, y=0..8`)
        {"part": "eu_nordic_stave_spire_4w", "x": 5, "y": 0},
        {"part": "nr_gable_front_wood_4w", "x": 5, "y": 4},
        {"macro": "wall_span", "x": 5, "y": 7, "w": 4, "left": "wt_wall_cobble1f_l", "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"], "right": "wt_wall_cobble1f_r"},
        {"part": "addon_lantern_lit", "x": 5, "y": 7},
        {"part": "cavity_arch_2x2", "x": 6, "y": 7},
        {"part": "c55_addon_incense_tripod_1x2", "x": 8, "y": 7},
    ]
    buildings.append({
        "id": "c55_village_timber_bell_chapel",
        "name": "마을 목조 종루 예배당",
        "enName": "Village Timber Bell Chapel",
        "description": "따스한 목조 널지붕과 종루 아치가 얹힌 야석 본당 오른편으로 급경사 목조 첨탑 현관이 한 칸 전진 돌출한 아늑한 시골 마을 종루 예배당.",
        "cat": "town",
        "interior": ["chapel"],
        "tags": [*COMMON_SACRED_TAGS, "마을예배당", "목조교회", "종루", "시골교회", "timber", "village_chapel", "belfry", "church", "town"],
        "width": 9,
        "height": 9,
        "stamps": st_02,
        "doorEvents": [_arch_door(6, 7)],
    })

    # =========================================================================
    # 03. `c55_sunlit_colonnade_temple` — 태양열주 평지붕 대신전 (12x9, large)
    #     026-lineage Flat-Roof Classical Marble Temple:
    #     Recessed 12w Coffered-Marble Cella (x=0..11, y=1..7, 48px 3/4 deck!) + Triptych Windows
    #     + Forward (+1 tile south, baseline y=8) 6w Gilded Sunburst Pediment Colonnade (x=3..8, y=2..8)
    # =========================================================================
    st_03: list[dict[str, Any]] = [
        *_marble_parapet_deck(0, 1, 12, 3, marble_slabs),
        {"part": "c19_roof_temple_brazier_1x2", "x": 1, "y": 0},
        {"part": "c19_roof_temple_brazier_1x2", "x": 10, "y": 0},
        {"macro": "band_span", "x": 0, "y": 5, "w": 12, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 12, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"part": "c55_win_stained_triptych_3w", "x": 0, "y": 6},
        {"part": "c55_win_stained_triptych_3w", "x": 9, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},
        # Forward (+1 tile south, baseline `y=8`) 6w Sun-Pediment Colonnade Portico (`x=3..8, y=2..8`)
        *_marble_parapet_deck(3, 3, 6, 2, marble_slabs),
        {"part": "c55_crest_sunburst_pediment_4x2", "x": 4, "y": 2},
        {"macro": "band_span", "x": 3, "y": 6, "w": 6, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {"macro": "wall_span", "x": 3, "y": 7, "w": 6, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "ge_portico_col_1x2", "x": 3, "y": 7},
        {"part": "ge_portico_col_1x2", "x": 4, "y": 7},
        {"part": "cavity_arch_2x2", "x": 5, "y": 7},
        {"part": "ge_portico_col_1x2", "x": 7, "y": 7},
        {"part": "ge_portico_col_1x2", "x": 8, "y": 7},
    ]
    buildings.append({
        "id": "c55_sunlit_colonnade_temple",
        "name": "태양열주 평지붕 대신전",
        "enName": "Sunlit Flat-Roof Colonnade Temple",
        "description": "백대리석 격자 평지붕과 삼연 스테인드글라스 성소창 본전 앞으로 황금 태양 박공 문장과 사주(四柱) 열주 포티코가 당당히 돌출한 고전 태양열주 평지붕 대신전.",
        "cat": "town",
        "interior": ["chapel", "great_hall"],
        "tags": [*COMMON_SACRED_TAGS, "평지붕", "태양신전", "열주신전", "대리석신전", "flatroof", "colonnade", "sun_temple", "town"],
        "width": 12,
        "height": 9,
        "stamps": st_03,
        "doorEvents": [_arch_door(5, 7)],
    })

    # =========================================================================
    # 04. `c55_monastic_herb_sanctuary` — 수도원 약초원·치유 성소 (11x9, large)
    #     Forward Left 6w Mossy-Stucco Healing Ward (x=0..5, y=0..8, baseline y=8)
    #     + Recessed Right (-1 tile north, baseline y=7) 5w Flat-Roof Herb Solarium (x=6..10, y=2..7)
    # =========================================================================
    st_04: list[dict[str, Any]] = [
        # Recessed Right 5w Herb Conservatory & Cloister Apothecary (`x=5..10, y=2..7`, baseline `y=7`)
        *_stone_parapet_deck(5, 2, 6, 2, moss_slabs, west_parapet=False),
        {"part": "c14_roof_green_skylight_2x2", "x": 6, "y": 2},
        {"part": "c17_roof_herb_drying_2x1", "x": 8, "y": 3},
        *_terracotta_eave_span(6, 5, 5, right_cap=True),
        {"macro": "wall_span", "x": 5, "y": 6, "w": 6, "left": "mc_wall_field1f_mA", "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"], "right": "mc_wall_field1f_r"},
        {"part": "c55_arcade_cloister_bay_2x2", "x": 6, "y": 6},
        {"part": "c05_addon_herb_planters_2x1", "x": 8, "y": 7},
        {"part": "mc_addon_ivy_wall_1x2", "x": 10, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        # Forward Left (+1 tile south, baseline `y=8`) 6w Mossy-Stucco Healing Sanctuary (`x=0..5, y=0..8`)
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 6, "left": "mc_roof_l", "mids": ["mc_roof_mA", "mc_roof_mB"], "right": "mc_roof_r"},
        {"part": "c55_finial_gothic_cross_2x3", "x": 2, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 6, "left": "mc_wall_stucco2f_l", "mids": ["mc_wall_stucco2f_mA", "mc_wall_stucco2f_mB"], "right": "mc_wall_stucco2f_r"},
        {"part": "ci_win_green_shutter_2w", "x": 1, "y": 4},
        {"part": "ci_win_green_shutter_2w", "x": 3, "y": 4},
        {"macro": "band_span", "x": 0, "y": 6, "w": 6, "left": "mc_band_l", "mids": ["mc_band_m"], "right": "mc_band_r"},
        {"macro": "wall_span", "x": 0, "y": 7, "w": 6, "left": "mc_wall_field1f_l", "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"], "right": "mc_wall_field1f_r"},
        {"part": "c19_sign_hearth_cross_1x1", "x": 0, "y": 7},
        {"part": "c30_sign_clinic_cross_1x1", "x": 1, "y": 7},
        {"part": "cavity_double_2x2", "x": 2, "y": 7},
        {"part": "c05_addon_herb_planters_2x1", "x": 4, "y": 8},
    ]
    buildings.append({
        "id": "c55_monastic_herb_sanctuary",
        "name": "수도원 약초원·치유 성소",
        "enName": "Monastic Herb & Healing Sanctuary",
        "description": "고딕 십자 소첨탑이 솟은 2층 치유 성소 본채 오른편으로 천창 온실과 약초 건조대를 갖춘 평지붕 약초 회랑이 한 칸 물러서 결합된 수도원 약초·치유 성소.",
        "cat": "town",
        "interior": ["apothecary", "waiting_room", "chapel"],
        "tags": [*COMMON_SACRED_TAGS, "약초원", "치유성소", "요양원", "치료소", "수도원약국", "healing", "herb", "apothecary", "infirmary", "town"],
        "width": 11,
        "height": 9,
        "stamps": st_04,
        "doorEvents": [_double_door(2, 7)],
    })

    # =========================================================================
    # 05. `c55_gothic_rose_parish_church` — 고딕 장미창 교구 성당 (10x11, large)
    #     Recessed 10w Royal-Slate Aisled Nave (x=0..9, y=2..9, baseline y=9)
    #     + Forward (+1 tile south, baseline y=10) 4w Rose-Window Westwork (x=3..6, y=2..10)
    # =========================================================================
    st_05: list[dict[str, Any]] = [
        {"macro": "ridge_span", "x": 0, "y": 2, "w": 10, "left": "sl_roof_hip_l", "mids": ["sl_roof_hip_mA", "sl_roof_hip_mB"], "right": "sl_roof_hip_r"},
        {"part": "c55_finial_gothic_cross_2x3", "x": 4, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 10, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"part": "sl_win_lancet_stained", "x": 1, "y": 5},
        {"part": "sl_win_lancet_stained", "x": 7, "y": 5},
        {"macro": "band_span", "x": 0, "y": 7, "w": 10, "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
        {"macro": "wall_span", "x": 0, "y": 8, "w": 10, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "rs_win_stained_lancet", "x": 1, "y": 8},
        {"part": "rs_win_stained_lancet", "x": 7, "y": 8},
        {"part": "rs_buttress_sun_pinnacle_5h", "x": 0, "y": 5},
        {"part": "rs_buttress_sun_pinnacle_5h", "x": 9, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 7},
        # Forward (+1 tile south, baseline `y=10`) 4w Gothic Rose-Window Westwork (`x=3..6, y=2..10`)
        {"part": "sl_gable_valley_4w", "x": 3, "y": 2},
        {"part": "sl_gable_slope_4w", "x": 3, "y": 4},
        {"part": "rs_gable_sun_rose", "x": 3, "y": 5},
        {"macro": "wall_span", "x": 3, "y": 7, "w": 4, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"part": "rm_win_rose_oculus_2w", "x": 4, "y": 7},
        {"macro": "wall_span", "x": 3, "y": 9, "w": 4, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "rs_buttress_sun_pinnacle_5h", "x": 3, "y": 6},
        {"part": "rs_buttress_sun_pinnacle_5h", "x": 6, "y": 6},
        {"part": "cavity_arch_2x2", "x": 4, "y": 9},
    ]
    buildings.append({
        "id": "c55_gothic_rose_parish_church",
        "name": "고딕 장미창 교구 성당",
        "enName": "Gothic Rose-Window Parish Church",
        "description": "스테인드글라스 첨두창과 피나클 부벽이 정돈된 청슬레이트 신랑 앞으로 장미창 박공과 원형 오쿨루스 정면 현관이 돌출한 정통 고딕 교구 성당.",
        "cat": "town",
        "interior": ["chapel"],
        "tags": [*COMMON_SACRED_TAGS, "고딕성당", "교구성당", "장미창", "성당", "교회", "gothic", "parish_church", "rose_window", "church", "town"],
        "width": 10,
        "height": 11,
        "stamps": st_05,
        "doorEvents": [_arch_door(4, 9)],
    })

    # =========================================================================
    # 06. `c55_tall_cathedral_belfry_tower` — 대성당 종탑 성소 (6x11, medium)
    #     Tall 6x11 Cathedral Belfry Tower:
    #     Recessed 6w Granite Sacristy Base (x=0..5, y=4..9, baseline y=9)
    #     + Forward (+1 tile south, baseline y=10) Soaring 4w Campanile Spire (x=1..4, y=0..10)
    # =========================================================================
    st_06: list[dict[str, Any]] = [
        *_stone_parapet_deck(0, 4, 6, 1, slate_slabs),
        *_slate_eave_span(0, 6, 6, right_cap=True),
        {"macro": "wall_span", "x": 0, "y": 7, "w": 6, "left": "cf_wall_granite_l", "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"], "right": "cf_wall_granite_r"},
        {"macro": "wall_span", "x": 0, "y": 8, "w": 6, "left": "cf_wall_granite_pl", "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "right": "cf_wall_granite_pr"},
        {"part": "tw_win_arrow_slit_1w", "x": 0, "y": 8},
        {"part": "tw_win_arrow_slit_1w", "x": 5, "y": 8},
        {"part": "c12_ao_seam_left_1x3", "x": 0, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 7},
        # Forward (+1 tile south, baseline `y=10`) Soaring 4w Campanile Shaft (`x=1..4, y=0..10`)
        *_stone_parapet_deck(1, 2, 4, 1, slate_slabs),
        {"part": "c07_tower_clock_belfry_4x3", "x": 1, "y": 0},
        {"macro": "wall_span", "x": 1, "y": 4, "w": 4, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"part": "c07_clockface_2x2", "x": 2, "y": 4},
        {"macro": "wall_span", "x": 1, "y": 6, "w": 4, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"part": "sl_win_lancet_stained", "x": 2, "y": 6},
        {"macro": "band_span", "x": 1, "y": 8, "w": 4, "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
        {"macro": "wall_span", "x": 1, "y": 9, "w": 4, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "rs_buttress_sun_pinnacle_5h", "x": 1, "y": 5},
        {"part": "rs_buttress_sun_pinnacle_5h", "x": 4, "y": 5},
        {"part": "cavity_arch_2x2", "x": 2, "y": 9},
    ]
    buildings.append({
        "id": "c55_tall_cathedral_belfry_tower",
        "name": "대성당 종탑 성소",
        "enName": "Tall Cathedral Belfry Tower",
        "description": "양옆으로 한 칸 물러선 화강암 제의실 부벽 위로 황금 시계판과 스테인드글라스 첨두창, 청동 쌍종이 걸린 6x11 고층 캄파닐레 종탑이 하늘로 솟구친 대성당 종탑 성소.",
        "cat": "town",
        "interior": ["chapel", "study"],
        "tags": [*COMMON_SACRED_TAGS, "종탑", "시계탑", "캄파닐레", "대성당종탑", "belfry", "bell_tower", "campanile", "tower", "town"],
        "width": 6,
        "height": 11,
        "stamps": st_06,
        "doorEvents": [_arch_door(2, 9)],
    })

    # =========================================================================
    # 07. `c55_monastic_scriptorium_archive` — 수도원 필사원·채색사본 서고 (12x10, large)
    #     Forward Left 7w Skylight Flat-Roof Scriptorium (x=0..6, y=3..9, baseline y=9)
    #     + Recessed Right (-1 tile north, baseline y=8) 5w Tall Slate Archive Gable (x=7..11, y=0..8)
    # =========================================================================
    st_07: list[dict[str, Any]] = [
        # Recessed Right 5w Tall Slate-Gabled Illuminated Manuscript Archive (`x=7..11, y=0..8`, baseline `y=8`)
        {"part": "nr_gable_cap_slate_5w", "x": 7, "y": 0},
        {"part": "nr_gable_front_slate_5w", "x": 7, "y": 2},
        {"macro": "wall_span", "x": 7, "y": 5, "w": 5, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"part": "sl_win_lancet_pair_2w", "x": 8, "y": 5},
        {"part": "mc_win_arch_chapel_1w", "x": 10, "y": 5},
        {"macro": "wall_span", "x": 7, "y": 7, "w": 5, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "c36_addon_spellbook_lectern_2x1", "x": 8, "y": 8},
        {"part": "tw_win_arrow_slit_1w", "x": 10, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 7},
        # Forward Left (+1 tile south, baseline `y=9`) 7w North-Lit Skylight Scriptorium (`x=0..6, y=3..9`)
        *_stone_parapet_deck(0, 3, 7, 2, slate_slabs),
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 4},
        {"part": "c11_roof_skylight_2x1", "x": 4, "y": 4},
        *_slate_eave_span(0, 6, 7, right_cap=True),
        {"macro": "wall_span", "x": 0, "y": 7, "w": 7, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"macro": "wall_span", "x": 0, "y": 8, "w": 7, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "c55_win_stained_triptych_3w", "x": 1, "y": 7},
        {"part": "c17_sign_owl_book_1x1", "x": 4, "y": 7},
        {"part": "cavity_arch_2x2", "x": 5, "y": 8},
    ]
    buildings.append({
        "id": "c55_monastic_scriptorium_archive",
        "name": "수도원 필사원·채색사본 서고",
        "enName": "Monastic Scriptorium & Illuminated Archive",
        "description": "채광 천창 두 개와 삼연 스테인드글라스 창으로 밝힌 평지붕 필사홀 오른편으로 고문서 독서대와 세장한 아치창을 갖춘 3층 석판 박공 비전 서고동이 단차 결합된 수도원 필사원.",
        "cat": "town",
        "interior": ["library", "study"],
        "tags": [*COMMON_SACRED_TAGS, "필사원", "서고", "수도원도서관", "채색사본", "고문서", "scriptorium", "archive", "library", "monastic", "town"],
        "width": 12,
        "height": 10,
        "stamps": st_07,
        "doorEvents": [_arch_door(5, 8)],
    })

    # =========================================================================
    # 08. `c55_courtyard_meditation_cloister` — U자 중정 명상 회랑원 (14x11, xlarge)
    #     Rear 14w Hipped Abbey Hall (x=0..13, y=1..8, baseline y=8) + Walkable Cloister Garth (x=4..9, y=9..10)
    #     + Twin Forward (+2 tiles south, baseline y=10) 4w Vaulted Cloister Wings (x=0..3 & x=10..13)
    # =========================================================================
    st_08: list[dict[str, Any]] = [
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 14, "left": "ci_roof_hip_l", "mids": ["ci_roof_hip_mA", "ci_roof_hip_mB"], "right": "ci_roof_hip_r"},
        {"part": "c55_finial_gothic_cross_2x3", "x": 6, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 14, "left": "cc_wall_nave2f_l", "mids": ["cc_wall_nave2f_m"], "right": "cc_wall_nave2f_r"},
        {"part": "cc_win_abbey_twin_2w", "x": 3, "y": 4},
        {"part": "cc_win_rose_chapel_2w", "x": 6, "y": 4},
        {"part": "cc_win_abbey_twin_2w", "x": 9, "y": 4},
        {"macro": "band_span", "x": 0, "y": 6, "w": 14, "left": "tc2_frieze_plaster_l", "mids": ["tc2_frieze_plaster_mA", "tc2_frieze_plaster_mB"], "right": "tc2_frieze_plaster_r"},
        {"macro": "wall_span", "x": 0, "y": 7, "w": 14, "left": "cc_wall_nave1f_l", "mids": ["cc_wall_nave1f_m"], "right": "cc_wall_nave1f_r"},
        # Central Recessed Cloister Garth (`x=4..9, y=7..10`) with Vaulted Arcades & Pilgrim Fountain
        {"part": "c55_arcade_cloister_bay_2x2", "x": 4, "y": 7},
        {"part": "cavity_arch_2x2", "x": 6, "y": 7},
        {"part": "c55_arcade_cloister_bay_2x2", "x": 8, "y": 7},
        *[
            {"part": "tc2_courtyard_floor_mB" if (cx + cy) % 3 == 0 else "tc2_courtyard_floor_mA", "x": cx, "y": cy}
            for cy in (9, 10) for cx in range(4, 10)
        ],
        {"part": "c55_addon_pilgrim_fountain_2x2", "x": 4, "y": 9},
        {"part": "c55_addon_incense_tripod_1x2", "x": 9, "y": 9},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 8},
        # Twin Forward (+2 tiles south, baseline `y=10`) 4w U-Cloister Wings (`x=0..3` & `x=10..13, y=5..10`)
        {"part": "cc_vestibule_gable_4x2", "x": 0, "y": 5},
        {"macro": "wall_span", "x": 0, "y": 7, "w": 4, "left": "cc_wall_nave2f_l", "mids": ["cc_wall_nave2f_m"], "right": "cc_wall_nave2f_r"},
        {"part": "cc_win_quatrefoil_2w", "x": 1, "y": 6},
        {"part": "cc_win_abbey_arch_2w", "x": 1, "y": 7},
        {"macro": "wall_span", "x": 0, "y": 9, "w": 4, "left": "cc_wall_nave1f_l", "mids": ["cc_wall_nave1f_m"], "right": "cc_wall_nave1f_r"},
        {"part": "c55_arcade_cloister_bay_2x2", "x": 1, "y": 9},

        {"part": "cc_vestibule_gable_4x2", "x": 10, "y": 5},
        {"macro": "wall_span", "x": 10, "y": 7, "w": 4, "left": "cc_wall_nave2f_l", "mids": ["cc_wall_nave2f_m"], "right": "cc_wall_nave2f_r"},
        {"part": "cc_win_quatrefoil_2w", "x": 11, "y": 6},
        {"part": "cc_win_abbey_arch_2w", "x": 11, "y": 7},
        {"macro": "wall_span", "x": 10, "y": 9, "w": 4, "left": "cc_wall_nave1f_l", "mids": ["cc_wall_nave1f_m"], "right": "cc_wall_nave1f_r"},
        {"part": "c55_arcade_cloister_bay_2x2", "x": 11, "y": 9},
    ]
    buildings.append({
        "id": "c55_courtyard_meditation_cloister",
        "name": "U자 중정 명상 회랑원",
        "enName": "U-Courtyard Meditation Cloister",
        "description": "쌍열 아치 회랑이 감싸는 고요한 U자 석조 중정 안에 팔각 순례자 성수 분수대와 청동 향로가 놓여 있고, 장미창 본당이 뒤편을 지키는 대수도원 명상 회랑원.",
        "cat": "town",
        "interior": ["chapel", "study"],
        "tags": [*COMMON_SACRED_TAGS, "회랑", "명상원", "수도원중정", "성수분수", "U자중정", "cloister", "courtyard", "meditation", "monastery", "town"],
        "width": 14,
        "height": 11,
        "stamps": st_08,
        "doorEvents": [_arch_door(6, 7)],
    })

    # =========================================================================
    # 09. `c55_reliquary_sacred_treasury` — 성유물 봉안당·성보 금고 (10x9, large, castle)
    #     Recessed 10w Basalt-Marble Reliquary Vault (x=0..9, y=2..7, baseline y=7) + Royal Dome
    #     + Forward (+1 tile south, baseline y=8) 4w Sunburst Pediment Sanctum (x=3..6, y=3..8)
    # =========================================================================
    st_09: list[dict[str, Any]] = [
        *_marble_parapet_deck(0, 2, 10, 2, marble_slabs),
        {"part": "sl_crown_royal_dome", "x": 3, "y": 0},
        {"part": "c19_roof_temple_brazier_1x2", "x": 1, "y": 1},
        {"part": "c19_roof_temple_brazier_1x2", "x": 8, "y": 1},
        {"macro": "band_span", "x": 0, "y": 5, "w": 10, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 10, "left": "cf_wall_basalt_l", "mids": ["cf_wall_basalt_mA", "cf_wall_basalt_mB"], "right": "cf_wall_basalt_r"},
        {"part": "c09_win_prison_bars_1w", "x": 1, "y": 6},
        {"part": "c09_win_prison_bars_1w", "x": 8, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
        # Forward (+1 tile south, baseline `y=8`) 4w Reliquary Sanctum Portal (`x=3..6, y=3..8`)
        *_marble_parapet_deck(3, 4, 4, 1, marble_slabs),
        {"part": "c55_crest_sunburst_pediment_4x2", "x": 3, "y": 3},
        {"macro": "band_span", "x": 3, "y": 6, "w": 4, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {"macro": "wall_span", "x": 3, "y": 7, "w": 4, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "c33_banner_velvet_gold_1x2", "x": 3, "y": 7},
        {"part": "cavity_arch_2x2", "x": 4, "y": 7},
        {"part": "c33_banner_velvet_gold_1x2", "x": 6, "y": 7},
    ]
    buildings.append({
        "id": "c55_reliquary_sacred_treasury",
        "name": "성유물 봉안당·성보 금고",
        "enName": "Reliquary & Sacred Treasury Chapel",
        "description": "철창 보안 현무암 금고벽과 백대리석 평지붕 위에 왕립 청금 돔과 성화대가 솟고, 진홍 금실 배너와 황금 태양 박공 현관이 성유물을 수호하는 성보 봉안당.",
        "cat": "castle",
        "interior": ["chapel", "study"],
        "tags": [*COMMON_SACRED_TAGS, "성유물", "봉안당", "성보금고", "보물고", "성채성소", "reliquary", "treasury", "vault", "castle"],
        "width": 10,
        "height": 9,
        "stamps": st_09,
        "doorEvents": [_arch_door(4, 7)],
    })

    # =========================================================================
    # 10. `c55_pilgrims_courtyard_hostel` — 순례자 중정 여숙·구호원 (13x10, large)
    #     Recessed Left 9w 2F Terracotta Dormitory (x=0..8, y=1..8, baseline y=8) + Pilgrim Fountain
    #     + Forward Right (+1 tile south, baseline y=9) 4w Kitchen & Reception Gable (x=9..12, y=1..9)
    # =========================================================================
    st_10: list[dict[str, Any]] = [
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 10, "left": "ci_roof_hip_l", "mids": ["ci_roof_hip_mA", "ci_roof_hip_mB"], "right": "ci_roof_hip_r"},
        {"part": "ci_dormer_terracotta_2x2", "x": 2, "y": 1},
        {"part": "ci_dormer_terracotta_2x2", "x": 6, "y": 1},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 9, "left": "tc2_wall_plaster2f_l", "mids": ["tc2_wall_plaster2f_mA", "tc2_wall_plaster2f_mB"], "right": "tc2_wall_plaster2f_r"},
        {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 4},
        {"part": "c03_win_warm_hearth_2w", "x": 4, "y": 4},
        {"part": "ci_win_green_shutter_2w", "x": 6, "y": 4},
        {"macro": "band_span", "x": 0, "y": 6, "w": 9, "left": "tc2_frieze_plaster_l", "mids": ["tc2_frieze_plaster_mA", "tc2_frieze_plaster_mB"], "right": "tc2_frieze_plaster_r"},
        {"macro": "wall_span", "x": 0, "y": 7, "w": 9, "left": "tc2_wall_brick1f_l", "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"], "right": "tc2_wall_brick1f_r"},
        {"part": "c55_arcade_cloister_bay_2x2", "x": 1, "y": 7},
        {"part": "c03_sign_inn_bed_1x1", "x": 3, "y": 7},
        {"part": "cavity_double_2x2", "x": 4, "y": 7},
        {"part": "c55_addon_pilgrim_fountain_2x2", "x": 6, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 6},
        # Forward Right (+1 tile south, baseline `y=9`) 4w Pilgrim Refectory & Hearth Wing (`x=9..12, y=1..9`)
        {"part": "ci_chimney_hearth_2x2", "x": 10, "y": 0},
        {"part": "tc_gable_valley_4w", "x": 9, "y": 1},
        {"part": "tc_gable_slope_4w", "x": 9, "y": 3},
        {"part": "tc_gable_front_4w", "x": 9, "y": 4},
        {"macro": "band_span", "x": 9, "y": 6, "w": 4, "left": "tc2_frieze_brick_l", "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB"], "right": "tc2_frieze_brick_r"},
        {"macro": "wall_span", "x": 9, "y": 7, "w": 4, "left": "tc2_wall_brick1f_l", "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"], "right": "tc2_wall_brick1f_r"},
        {"macro": "wall_span", "x": 9, "y": 8, "w": 4, "left": "tc2_wall_brick1f_l", "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"], "right": "tc2_wall_brick1f_r"},
        {"part": "c19_sign_hearth_cross_1x1", "x": 9, "y": 7},
        {"part": "c03_win_warm_hearth_2w", "x": 10, "y": 7},
        {"part": "c01_addon_water_barrel_1x2", "x": 12, "y": 8},
    ]
    buildings.append({
        "id": "c55_pilgrims_courtyard_hostel",
        "name": "순례자 중정 여숙·구호원",
        "enName": "Pilgrims' Courtyard Rest-Hostel",
        "description": "성수 분수대와 회랑 아치가 놓인 순례자 숙소동 오른편으로 벽난로 굴뚝과 따스한 식당 박공동이 한 칸 전진해 먼 길 온 순례자에게 쉼터를 내어주는 구호 여숙.",
        "cat": "town",
        "interior": ["inn", "waiting_room"],
        "tags": [*COMMON_SACRED_TAGS, "순례자숙소", "여숙", "구호원", "순례자여관", "쉼터", "pilgrim", "hostel", "hospice", "inn", "town"],
        "width": 13,
        "height": 10,
        "stamps": st_10,
        "doorEvents": [_double_door(4, 7)],
    })

    # =========================================================================
    # 11. `c55_cemetery_memorial_gate_chapel` — 묘원 추모 아치문 예배당 (12x9, large)
    #     Recessed 12w Basalt Crypt & Obelisk Wings (x=0..11, y=2..7, baseline y=7)
    #     + Forward (+1 tile south, baseline y=8) 4w Gothic Lychgate Bell-Chapel (x=4..7, y=0..8)
    # =========================================================================
    st_11: list[dict[str, Any]] = [
        *_stone_parapet_deck(0, 2, 12, 2, basalt_slabs),
        {"part": "c22_roof_crypt_obelisk_2x2", "x": 1, "y": 1},
        {"part": "c22_roof_crypt_obelisk_2x2", "x": 9, "y": 1},
        *_slate_eave_span(0, 5, 12, right_cap=True),
        {"macro": "wall_span", "x": 0, "y": 6, "w": 12, "left": "cf_wall_basalt_l", "mids": ["cf_wall_basalt_mA", "cf_wall_basalt_mB"], "right": "cf_wall_basalt_r"},
        {"part": "mc_win_arch_chapel_1w", "x": 1, "y": 6},
        {"part": "c32_addon_gravestones_2x1", "x": 2, "y": 7},
        {"part": "c32_addon_gravestones_2x1", "x": 8, "y": 7},
        {"part": "mc_win_arch_chapel_1w", "x": 10, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
        # Forward (+1 tile south, baseline `y=8`) 4w Gothic Memorial Gate-Chapel (`x=4..7, y=0..8`)
        {"part": "sl_gable_valley_4w", "x": 4, "y": 2},
        {"part": "sl_gable_front_4w", "x": 4, "y": 4},
        {"part": "c55_finial_gothic_cross_2x3", "x": 5, "y": 0},
        {"macro": "band_span", "x": 4, "y": 6, "w": 4, "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
        {"macro": "wall_span", "x": 4, "y": 7, "w": 4, "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "right": "cf_wall_basalt_pr"},
        {"part": "addon_lantern_lit", "x": 4, "y": 7},
        {"part": "cavity_arch_2x2", "x": 5, "y": 7},
        {"part": "addon_lantern_lit", "x": 7, "y": 7},
    ]
    buildings.append({
        "id": "c55_cemetery_memorial_gate_chapel",
        "name": "묘원 추모 아치문 예배당",
        "enName": "Cemetery Memorial Gate-Chapel",
        "description": "추모 오벨리스크와 가고일 난간, 묘비석이 늘어선 현무암 납골 익랑 중앙으로 고딕 십자 소첨탑 문루가 돌출한 장엄한 묘원 추모 아치문 예배당.",
        "cat": "town",
        "interior": ["chapel"],
        "tags": [*COMMON_SACRED_TAGS, "묘원예배당", "납골당", "추모성소", "묘지문", "cemetery", "memorial", "ossuary", "gate_chapel", "town"],
        "width": 12,
        "height": 9,
        "stamps": st_11,
        "doorEvents": [_arch_door(5, 7)],
    })

    # =========================================================================
    # 12. `c55_seaside_sailors_votive_chapel` — 해안 선원 봉헌 등불 예배당 (10x9, large)
    #     Recessed Left 6w Whitewashed Votive Nave (x=0..5, y=2..7, baseline y=7) + Fog Bell
    #     + Forward Right (+1 tile south, baseline y=8) 4w Beacon-Brazier Sanctuary Tower (x=6..9, y=0..8)
    # =========================================================================
    st_12: list[dict[str, Any]] = [
        *_marble_parapet_deck(0, 2, 6, 2, whitewash_slabs),
        {"part": "c35_cupola_fog_bell_2x2", "x": 2, "y": 1},
        {"macro": "band_span", "x": 0, "y": 5, "w": 6, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 6, "left": "c26_wall_stucco_l", "mids": ["c26_wall_stucco_m"], "right": "c26_wall_stucco_m"},
        {"part": "c06_win_porthole_1w", "x": 1, "y": 6},
        {"part": "c55_win_stained_triptych_3w", "x": 2, "y": 6},
        {"part": "c06_addon_anchor_ropes_2x1", "x": 0, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 5},
        # Forward Right (+1 tile south, baseline `y=8`) 4w Sailors' Beacon Sanctuary Tower (`x=6..9, y=0..8`)
        *_marble_parapet_deck(6, 1, 4, 2, whitewash_slabs),
        {"part": "c18_roof_beacon_brazier_2x2", "x": 7, "y": 0},
        {"part": "c35_crown_compass_pediment_4x2", "x": 6, "y": 3},
        {"macro": "wall_span", "x": 6, "y": 5, "w": 4, "left": "c26_wall_stucco_l", "mids": ["c26_wall_stucco_m"], "right": "c26_wall_stucco_r"},
        {"part": "common_win_oculus_1w", "x": 7, "y": 5},
        {"part": "common_win_oculus_1w", "x": 8, "y": 5},
        {"macro": "wall_span", "x": 6, "y": 7, "w": 4, "left": "c26_wall_stucco_l", "mids": ["c26_wall_stucco_m"], "right": "c26_wall_stucco_r"},
        {"part": "c06_sign_anchor_1x1", "x": 6, "y": 7},
        {"part": "cavity_arch_2x2", "x": 7, "y": 7},
        {"part": "addon_lantern_lit", "x": 9, "y": 7},
    ]
    buildings.append({
        "id": "c55_seaside_sailors_votive_chapel",
        "name": "해안 선원 봉헌 등불 예배당",
        "enName": "Seaside Sailors' Votive Chapel",
        "description": "무종 큐폴라와 삼연 스테인드글라스 창을 갖춘 순백 회벽 본당 옆으로 나침반 박공과 항해 등불 화로가 타오르는 해안 성소탑이 돌출한 선원 봉헌 예배당.",
        "cat": "town",
        "interior": ["chapel"],
        "tags": [*COMMON_SACRED_TAGS, "해안예배당", "선원성소", "등불예배당", "항구교회", "seaside", "sailors", "votive_chapel", "beacon", "town"],
        "width": 10,
        "height": 9,
        "stamps": st_12,
        "doorEvents": [_arch_door(7, 7)],
    })

    # =========================================================================
    # 13. `c55_abbots_residence_chapter_house` — 수도원장 관저·참사회관 (11x10, large)
    #     Recessed Left 7w Royal-Slate Chapter Hall (x=0..6, y=1..8, baseline y=8)
    #     + Forward Right (+1 tile south, baseline y=9) 4w Abbot's Gable Residence (x=7..10, y=1..9)
    # =========================================================================
    st_13: list[dict[str, Any]] = [
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 8, "left": "sl_roof_hip_l", "mids": ["sl_roof_hip_mA", "sl_roof_hip_mB"], "right": "sl_roof_hip_r"},
        {"part": "c08_chimney_noble_pair_2x2", "x": 1, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 7, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"part": "c55_win_stained_triptych_3w", "x": 1, "y": 4},
        {"part": "sl_win_lancet_stained", "x": 4, "y": 4},
        {"macro": "band_span", "x": 0, "y": 6, "w": 7, "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
        {"macro": "wall_span", "x": 0, "y": 7, "w": 7, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "c55_arcade_cloister_bay_2x2", "x": 1, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 4, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 6, "y": 6},
        # Forward Right (+1 tile south, baseline `y=9`) 4w Abbot's Residence Pavilion (`x=7..10, y=1..9`)
        {"part": "sl_gable_valley_4w", "x": 7, "y": 1},
        {"part": "sl_gable_slope_4w", "x": 7, "y": 3},
        {"part": "sl_gable_front_4w", "x": 7, "y": 4},
        {"macro": "wall_span", "x": 7, "y": 6, "w": 4, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"part": "c08_win_french_balcony_2w", "x": 8, "y": 6},
        {"macro": "wall_span", "x": 7, "y": 8, "w": 4, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "c07_addon_marble_urns_1x2", "x": 7, "y": 8},
        {"part": "cavity_arch_2x2", "x": 8, "y": 8},
        {"part": "addon_lantern_lit", "x": 10, "y": 8},
    ]
    buildings.append({
        "id": "c55_abbots_residence_chapter_house",
        "name": "수도원장 관저·참사회관",
        "enName": "Abbot's Residence & Chapter House",
        "description": "삼연 스테인드글라스 창과 회랑 아치를 지닌 참사회관 왼편과 불란서식 발코니 박공이 돋보이는 수도원장 집무·관저동이 품격 있게 어우러진 수도원 참사회관.",
        "cat": "town",
        "interior": ["study", "great_hall", "house"],
        "tags": [*COMMON_SACRED_TAGS, "수도원장관저", "참사회관", "집무실", "사제관", "abbot", "chapter_house", "rectory", "monastery", "town"],
        "width": 11,
        "height": 10,
        "stamps": st_13,
        "doorEvents": [_arch_door(8, 8)],
    })

    # =========================================================================
    # 14. `c55_almoners_charity_soup_cloister` — 수도원 시식소·구휼 회랑 (11x9, large)
    #     Recessed Left 7w Flat-Roof Almonry Soup Cloister (x=0..6, y=2..7, baseline y=7)
    #     + Forward Right (+1 tile south, baseline y=8) 4w Stepped Brick Charity Gate (x=7..10, y=1..8)
    # =========================================================================
    st_14: list[dict[str, Any]] = [
        *_stone_parapet_deck(0, 2, 7, 2, stone_slabs),
        {"part": "bg_chimney_2x2", "x": 1, "y": 1},
        {"part": "c19_roof_bell_arch_2x2", "x": 4, "y": 1},
        *_terracotta_eave_span(0, 5, 7, right_cap=True),
        {"macro": "wall_span", "x": 0, "y": 6, "w": 7, "left": "tc2_wall_brick1f_l", "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"], "right": "tc2_wall_brick1f_r"},
        {"part": "c55_arcade_cloister_bay_2x2", "x": 1, "y": 6},
        {"part": "c30_sign_soup_cauldron_1x1", "x": 3, "y": 6},
        {"part": "c55_addon_pilgrim_fountain_2x2", "x": 4, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 6, "y": 5},
        # Forward Right (+1 tile south, baseline `y=8`) 4w Stepped Brick Almoner's Gate (`x=7..10, y=1..8`)
        {"part": "bg_roof_l", "x": 7, "y": 1},
        {"part": "bg_roof_r", "x": 9, "y": 1},
        {"part": "bg_stepped_gable_4w", "x": 7, "y": 1},
        {"macro": "wall_span", "x": 7, "y": 4, "w": 4, "left": "tc2_wall_brick1f_l", "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"], "right": "tc2_wall_brick1f_r"},
        {"part": "bg_win_arch_lit_2w", "x": 8, "y": 4},
        {"macro": "band_span", "x": 7, "y": 6, "w": 4, "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r"},
        {"macro": "wall_span", "x": 7, "y": 7, "w": 4, "left": "tc2_wall_brick1f_l", "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"], "right": "tc2_wall_brick1f_r"},
        {"part": "c19_sign_hearth_cross_1x1", "x": 7, "y": 7},
        {"part": "c52_almshouse_arch_cavity_2x2", "x": 8, "y": 7},
        {"part": "addon_lantern_lit", "x": 10, "y": 7},
    ]
    buildings.append({
        "id": "c55_almoners_charity_soup_cloister",
        "name": "수도원 시식소·구휼 회랑",
        "enName": "Almoner's Charity & Soup Cloister",
        "description": "수프 가마솥 현판과 식사 알림종, 성수 분수대가 놓인 평지붕 시식 회랑 옆으로 붉은 벽돌 계단박공 구휼 문루가 한 칸 돌출한 수도원 자선 구휼원.",
        "cat": "town",
        "interior": ["inn", "waiting_room", "chapel"],
        "tags": [*COMMON_SACRED_TAGS, "시식소", "구휼원", "무료급식소", "자선회랑", "구호소", "almonry", "charity", "soup_kitchen", "almshouse", "town"],
        "width": 11,
        "height": 9,
        "stamps": st_14,
        "doorEvents": [{
            "x": 8, "y": 7, "w": 2, "h": 2,
            "cavity": "c52_almshouse_arch_cavity_2x2",
            "doorClosed": "door_arch_iron_f0",
            "doorStrip": "door_arch_iron_strip",
        }],
    })

    # =========================================================================
    # 15. `c55_sun_temple_rotunda_sanctuary` — 태양신전 대원당 돔 성소 (12x12, large)
    #     8w Great Copper-Gold Rotunda Dome (x=2..9, y=0..5) + Flanking Brazier Terraces (x=0..1, 10..11)
    #     + Forward (+1 tile south, baseline y=11) 4w Sunburst Pediment Narthex (x=4..7, y=6..11)
    # =========================================================================
    st_15: list[dict[str, Any]] = [
        *_marble_parapet_deck(0, 5, 3, 1, marble_slabs, east_parapet=False),
        *_marble_parapet_deck(9, 5, 3, 1, marble_slabs, west_parapet=False),
        {"part": "c19_roof_temple_brazier_1x2", "x": 0, "y": 4},
        {"part": "c19_roof_temple_brazier_1x2", "x": 11, "y": 4},
        {"part": "eu_byz_great_dome_8w", "x": 2, "y": 0},
        {"macro": "wall_span", "x": 2, "y": 6, "w": 8, "left": "eu_byz_wall_l", "mids": ["eu_byz_wall_mA", "eu_byz_wall_mB"], "right": "eu_byz_wall_r"},
        {"macro": "wall_span", "x": 0, "y": 7, "w": 12, "left": "eu_byz_wall_l", "mids": ["eu_byz_wall_mA", "eu_byz_wall_mB"], "right": "eu_byz_wall_r"},
        {"macro": "wall_span", "x": 0, "y": 9, "w": 12, "left": "eu_byz_wall_l", "mids": ["eu_byz_wall_mA", "eu_byz_wall_mB"], "right": "eu_byz_wall_r"},
        {"part": "eu_byz_win_triforium_2w", "x": 0, "y": 8},
        {"part": "eu_byz_win_triforium_2w", "x": 2, "y": 8},
        {"part": "eu_byz_win_triforium_2w", "x": 8, "y": 8},
        {"part": "eu_byz_win_triforium_2w", "x": 10, "y": 8},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 8},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 9},
        # Forward (+1 tile south, baseline `y=11`) 4w Sunburst Pediment Narthex (`x=4..7, y=6..11`)
        *_marble_parapet_deck(4, 7, 4, 1, marble_slabs),
        {"part": "c55_crest_sunburst_pediment_4x2", "x": 4, "y": 6},
        {"macro": "band_span", "x": 4, "y": 9, "w": 4, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {"macro": "wall_span", "x": 4, "y": 10, "w": 4, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "c55_addon_incense_tripod_1x2", "x": 4, "y": 10},
        {"part": "cavity_arch_2x2", "x": 5, "y": 10},
        {"part": "c55_addon_incense_tripod_1x2", "x": 7, "y": 10},
    ]
    buildings.append({
        "id": "c55_sun_temple_rotunda_sanctuary",
        "name": "태양신전 대원당 돔 성소",
        "enName": "Sun-Temple Rotunda Dome Sanctuary",
        "description": "거대한 황금빛 대원당 돔과 좌우 성화 테라스 앞으로 찬란한 황금 태양 박공 문장과 쌍향로 현관이 돌출한 대원당(Rotunda) 태양신전 성소.",
        "cat": "town",
        "interior": ["chapel", "great_hall"],
        "tags": [*COMMON_SACRED_TAGS, "대원당", "로툰다", "돔신전", "태양신전", "성화", "rotunda", "dome", "pantheon", "sun_temple", "town"],
        "width": 12,
        "height": 12,
        "stamps": st_15,
        "doorEvents": [_arch_door(5, 10)],
    })

    # =========================================================================
    # 16. `c55_mountain_hermitage_bell_refuge` — 산악 은수자 종루 피난 성소 (9x9, large)
    #     Forward Left 5w Alpine Timber-Stone Refuge (x=0..4, y=1..8, baseline y=8)
    #     + Recessed Right (-1 tile north, baseline y=7) 4w Mossy Bell-Sanctuary (x=5..8, y=0..7)
    # =========================================================================
    st_16: list[dict[str, Any]] = [
        # Recessed Right 4w Stone-Shingle Bell Sanctuary (`x=4..8, y=0..7`, baseline `y=7`)
        *_stone_parapet_deck(4, 3, 5, 1, shingle_slabs, west_parapet=False),
        {"part": "mc_belltower_top_4x4", "x": 5, "y": 0},
        {"macro": "band_span", "x": 5, "y": 5, "w": 4, "left": "c31_alpine_eave_beam_m", "mids": ["c31_alpine_eave_beam_m"], "right": "c31_alpine_eave_beam_m"},
        {"macro": "wall_span", "x": 5, "y": 6, "w": 4, "left": "ge_wall_plinth_m", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "mc_win_arch_chapel_1w", "x": 6, "y": 6},
        {"part": "c55_addon_incense_tripod_1x2", "x": 8, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        # Forward Left (+1 tile south, baseline `y=8`) 5w Alpine Timber Hermitage Cabin (`x=0..4, y=1..8`)
        {"part": "nr_gable_cap_wood_5w", "x": 0, "y": 2},
        {"part": "mc_chimney_1x2", "x": 1, "y": 2},
        {"part": "nr_gable_front_wood_5w", "x": 0, "y": 4},
        {"macro": "wall_span", "x": 0, "y": 7, "w": 5, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "c31_sign_pine_ranger_1x1", "x": 0, "y": 7},
        {"part": "addon_lantern_lit", "x": 1, "y": 7},
        {"part": "cavity_single_1x2", "x": 2, "y": 7},
        {"part": "c31_addon_wood_chop_2x1", "x": 3, "y": 8},
    ]
    buildings.append({
        "id": "c55_mountain_hermitage_bell_refuge",
        "name": "산악 은수자 종루 피난 성소",
        "enName": "Mountain Hermitage Bell Refuge",
        "description": "장작더미와 석조 벽난로를 갖춘 통나무 산악 피난 오두막 뒤편으로 안개 속 길 잃은 등반객을 부르는 청동 대종 석조 종루가 결합된 산악 은수자 성소.",
        "cat": "town",
        "interior": ["chapel", "inn", "house"],
        "tags": [*COMMON_SACRED_TAGS, "산악성소", "은수자암자", "피난산장", "산악종루", "hermitage", "refuge", "mountain", "alpine", "town"],
        "width": 9,
        "height": 9,
        "stamps": st_16,
        "doorEvents": [_single_door(2, 7)],
    })

    # =========================================================================
    # 17. `c55_monastic_brewery_cellar_abbey` — 수도원 양조장·지하저장고 (12x10, large)
    #     Recessed Left 8w Brick-Plaster Brew-Abbey + Conical Oast Hop Kiln (x=0..7, y=0..8, baseline y=8)
    #     + Forward Right (+1 tile south, baseline y=9) 4w Abbey Cellar Taproom Chapel (x=8..11, y=3..9)
    # =========================================================================
    st_17: list[dict[str, Any]] = [
        {"macro": "ridge_span", "x": 0, "y": 2, "w": 9, "left": "ci_roof_hip_l", "mids": ["ci_roof_hip_mA", "ci_roof_hip_mB"], "right": "ci_roof_hip_r"},
        {"part": "c38_roof_oast_kiln_cowl_3x4", "x": 1, "y": 0},
        {"part": "c04_chimney_smokestack_2x2", "x": 5, "y": 1},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 8, "left": "tc2_wall_plaster2f_l", "mids": ["tc2_wall_plaster2f_mA", "tc2_wall_plaster2f_mB"], "right": "tc2_wall_plaster2f_r"},
        {"part": "cc_win_abbey_arch_2w", "x": 1, "y": 5},
        {"part": "cc_win_abbey_arch_2w", "x": 5, "y": 5},
        {"macro": "wall_span", "x": 0, "y": 7, "w": 8, "left": "tc2_wall_brick1f_l", "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"], "right": "tc2_wall_brick1f_r"},
        {"part": "c46_addon_cellar_kegs_2x2", "x": 1, "y": 7},
        {"part": "mc_win_cellar_grate_1w", "x": 3, "y": 7},
        {"part": "c04_sign_brewery_1x1", "x": 4, "y": 7},
        {"part": "c03_addon_keg_rack_2x1", "x": 5, "y": 8},
        {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 6},
        # Forward Right (+1 tile south, baseline `y=9`) 4w Abbey Taproom & Rose-Gable Wing (`x=8..11, y=3..9`)
        {"part": "c07_cross_finial_2x2", "x": 9, "y": 3},
        {"part": "cc_vestibule_gable_4x2", "x": 8, "y": 4},
        {"macro": "wall_span", "x": 8, "y": 6, "w": 4, "left": "cc_wall_nave2f_l", "mids": ["cc_wall_nave2f_m"], "right": "cc_wall_nave2f_r"},
        {"part": "cc_win_rose_chapel_2w", "x": 9, "y": 5},
        {"macro": "band_span", "x": 8, "y": 7, "w": 4, "left": "tc2_frieze_brick_l", "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB"], "right": "tc2_frieze_brick_r"},
        {"macro": "wall_span", "x": 8, "y": 8, "w": 4, "left": "tc2_wall_brick1f_l", "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"], "right": "tc2_wall_brick1f_r"},
        {"part": "addon_lantern_lit", "x": 8, "y": 8},
        {"part": "cavity_double_2x2", "x": 9, "y": 8},
        {"part": "c03_sign_wine_cask_1x1", "x": 11, "y": 8},
    ]
    buildings.append({
        "id": "c55_monastic_brewery_cellar_abbey",
        "name": "수도원 양조장·지하저장고",
        "enName": "Monastic Brewery & Cellar Abbey",
        "description": "원뿔형 맥아·홉 건조탑(Oast Kiln)과 오크통 지하저장고를 갖춘 양조 본동 옆으로 장미창 시음·직매 예배동이 돌출한 전통 트라피스트풍 수도원 양조장.",
        "cat": "town",
        "interior": ["inn", "apothecary", "chapel"],
        "tags": [*COMMON_SACRED_TAGS, "수도원양조장", "양조수도원", "지하저장고", "맥주수도원", "brewery", "abbey_ale", "cellar", "monastic", "town"],
        "width": 12,
        "height": 10,
        "stamps": st_17,
        "doorEvents": [_double_door(9, 8)],
    })

    # =========================================================================
    # 18. `c55_choir_sacred_music_conservatory` — 성가대·성악 파이프오르간 음악원 (12x10, large)
    #     Recessed 12w Copper Flat-Roof Choir Hall (x=0..11, y=2..8, baseline y=8) + Golden Lyre & Carillon Bells
    #     + Forward (+1 tile south, baseline y=9) 4w Music Foyer Pavilion (x=4..7, y=4..9)
    # =========================================================================
    st_18: list[dict[str, Any]] = [
        *_marble_parapet_deck(0, 2, 12, 2, copper_slabs),
        {"part": "c19_roof_bell_arch_2x2", "x": 1, "y": 1},
        {"part": "c27_roof_golden_lyre_2x2", "x": 5, "y": 1},
        {"part": "c19_roof_bell_arch_2x2", "x": 9, "y": 1},
        {"macro": "band_span", "x": 0, "y": 5, "w": 12, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 12, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"macro": "wall_span", "x": 0, "y": 7, "w": 12, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "c55_win_stained_triptych_3w", "x": 0, "y": 6},
        {"part": "c55_win_stained_triptych_3w", "x": 9, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 7},
        # Forward (+1 tile south, baseline `y=9`) 4w Choir Foyer Pavilion (`x=4..7, y=4..9`)
        *_marble_parapet_deck(4, 4, 4, 1, copper_slabs),
        {"part": "c24_crest_lyre_2x1", "x": 5, "y": 4},
        {"macro": "band_span", "x": 4, "y": 6, "w": 4, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {"macro": "wall_span", "x": 4, "y": 7, "w": 4, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"macro": "wall_span", "x": 4, "y": 8, "w": 4, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "c15_sign_music_note_1x1", "x": 4, "y": 7},
        {"part": "cavity_double_2x2", "x": 5, "y": 8},
        {"part": "c45_sign_violin_bow_1x1", "x": 7, "y": 7},
    ]
    buildings.append({
        "id": "c55_choir_sacred_music_conservatory",
        "name": "성가대·성악 파이프오르간 음악원",
        "enName": "Choir & Sacred Music Conservatory",
        "description": "청동 카리용 쌍종루와 황금 리라 문장이 빛나는 동판 평지붕 성가홀 양옆으로 대형 삼연 스테인드글라스 창이 울려 퍼지는 성가대·성악 음악원.",
        "cat": "town",
        "interior": ["chapel", "study", "great_hall"],
        "tags": [*COMMON_SACRED_TAGS, "성가대", "음악원", "파이프오르간", "찬양원", "성악학교", "choir", "conservatory", "music", "organ", "town"],
        "width": 12,
        "height": 10,
        "stamps": st_18,
        "doorEvents": [_double_door(5, 8)],
    })

    # =========================================================================
    # 19. `c55_twin_tower_abbey_gatehouse` — 쌍탑 수도원 성문관 (12x9, large, castle)
    #     Twin Forward (+1 tile south, baseline y=8) 4w Crenellated Granite Abbey Towers (x=0..3 & x=8..11)
    #     + Recessed Central (-1 tile north, baseline y=7) 4w Sunburst Gate-Chapel Bridge (x=4..7)
    # =========================================================================
    st_19: list[dict[str, Any]] = [
        # Recessed Central 4w Gate-Chapel Bridge (`x=4..7, y=1..8`, door baseline `y=7`, walkable pass `y=8`)
        *_stone_parapet_deck(4, 2, 4, 1, slate_slabs, west_parapet=False, east_parapet=False),
        {"part": "c55_crest_sunburst_pediment_4x2", "x": 4, "y": 1},
        {"macro": "wall_span", "x": 4, "y": 4, "w": 4, "left": "cf_wall_granite_mA", "mids": ["cf_wall_granite_mB", "cf_wall_granite_mA"], "right": "cf_wall_granite_mB"},
        {"part": "cc_win_rose_chapel_2w", "x": 5, "y": 4},
        {"macro": "wall_span", "x": 4, "y": 6, "w": 4, "left": "cf_wall_granite_pmA", "mids": ["cf_wall_granite_pmB", "cf_wall_granite_pmA"], "right": "cf_wall_granite_pmB"},
        {"part": "cavity_arch_2x2", "x": 5, "y": 6},
        {"part": "addon_lantern_lit", "x": 4, "y": 6},
        {"part": "addon_lantern_lit", "x": 7, "y": 6},
        *[
            {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 8}
            for cx in range(4, 8)
        ],
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 5},
        # Twin Forward (+1 tile south, baseline `y=8`) 4w Full-Width Crenellated Granite Abbey Towers (`x=0..3` & `x=8..11`)
        {"macro": "wall_span", "x": 0, "y": 1, "w": 4, "left": "cf_parapet_granite_l", "mids": ["cf_parapet_granite_m"], "right": "cf_parapet_granite_r"},
        *_stone_parapet_deck(0, 2, 4, 1, stone_slabs),
        {"part": "c19_roof_bell_arch_2x2", "x": 1, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 4, "left": "cf_wall_granite_l", "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"], "right": "cf_wall_granite_r"},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 4, "left": "cf_wall_granite_l", "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"], "right": "cf_wall_granite_r"},
        {"part": "sl_win_lancet_stained", "x": 1, "y": 5},
        {"macro": "wall_span", "x": 0, "y": 7, "w": 4, "left": "cf_wall_granite_pl", "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "right": "cf_wall_granite_pr"},
        {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 7},
        {"part": "tw_win_arrow_slit_1w", "x": 2, "y": 7},

        {"macro": "wall_span", "x": 8, "y": 1, "w": 4, "left": "cf_parapet_granite_l", "mids": ["cf_parapet_granite_m"], "right": "cf_parapet_granite_r"},
        *_stone_parapet_deck(8, 2, 4, 1, stone_slabs),
        {"part": "c19_roof_bell_arch_2x2", "x": 9, "y": 0},
        {"macro": "wall_span", "x": 8, "y": 4, "w": 4, "left": "cf_wall_granite_l", "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"], "right": "cf_wall_granite_r"},
        {"macro": "wall_span", "x": 8, "y": 5, "w": 4, "left": "cf_wall_granite_l", "mids": ["cf_wall_granite_mA", "cf_wall_granite_mB"], "right": "cf_wall_granite_r"},
        {"part": "sl_win_lancet_stained", "x": 9, "y": 5},
        {"macro": "wall_span", "x": 8, "y": 7, "w": 4, "left": "cf_wall_granite_pl", "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "right": "cf_wall_granite_pr"},
        {"part": "tw_win_arrow_slit_1w", "x": 9, "y": 7},
        {"part": "tw_win_arrow_slit_1w", "x": 10, "y": 7},
    ]
    buildings.append({
        "id": "c55_twin_tower_abbey_gatehouse",
        "name": "쌍탑 수도원 성문관",
        "enName": "Twin-Tower Abbey Gatehouse",
        "description": "청동 종루와 총안 흉벽을 두른 쌍둥이 화강암 요새 탑 사이로 장미창과 태양 박공 문장이 새겨진 후퇴 성문 예배교가 걸린 요새형 대수도원 쌍탑 성문관.",
        "cat": "castle",
        "interior": ["chapel", "waiting_room"],
        "tags": [*COMMON_SACRED_TAGS, "쌍탑성문", "수도원성문", "요새수도원", "성문관", "gatehouse", "twin_tower", "abbey_gate", "castle"],
        "width": 12,
        "height": 9,
        "stamps": st_19,
        "doorEvents": [_arch_door(5, 6)],
    })

    # =========================================================================
    # 20. `c55_grand_metropolitan_cathedral` — 대주교좌 메트로폴리탄 대성당 (16x12, xlarge)
    #     Flagship Twin-Spire Gothic Westwork (x=0..3 & x=12..15, baseline y=10)
    #     + Recessed Cloister Aisles (x=4..5 & x=10..11, baseline y=9)
    #     + Central Crossing Flèche & Forward Rose-Window Grand Portal (x=6..9, baseline y=11)!
    # =========================================================================
    st_20: list[dict[str, Any]] = [
        # Recessed Nave & Clerestory Aisles (`x=3..12, y=3..9`, baseline `y=9`)
        {"macro": "ridge_span", "x": 3, "y": 3, "w": 10, "left": "sl_roof_hip_l", "mids": ["sl_roof_hip_mA", "sl_roof_hip_mB"], "right": "sl_roof_hip_r"},
        {"part": "c55_finial_gothic_cross_2x3", "x": 7, "y": 1},
        {"macro": "wall_span", "x": 3, "y": 6, "w": 10, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"part": "mc_win_arch_chapel_1w", "x": 4, "y": 6},
        {"part": "mc_win_arch_chapel_1w", "x": 11, "y": 6},
        {"macro": "wall_span", "x": 3, "y": 8, "w": 10, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "c55_arcade_cloister_bay_2x2", "x": 4, "y": 8},
        {"part": "c55_arcade_cloister_bay_2x2", "x": 10, "y": 8},

        # Twin Soaring Gothic Conical Spire Towers (`x=0..3` & `x=12..15`, baseline `y=10`)
        *_stone_parapet_deck(0, 3, 4, 2, slate_slabs),
        {"part": "sl_tower_conical_spire", "x": 0, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 4, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"part": "sl_win_lancet_stained", "x": 1, "y": 6},
        {"macro": "band_span", "x": 0, "y": 8, "w": 4, "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
        {"macro": "wall_span", "x": 0, "y": 9, "w": 4, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "rs_win_stained_lancet", "x": 1, "y": 9},
        {"part": "rs_buttress_sun_pinnacle_5h", "x": 0, "y": 6},
        {"part": "rs_buttress_sun_pinnacle_5h", "x": 3, "y": 6},

        *_stone_parapet_deck(12, 3, 4, 2, slate_slabs),
        {"part": "sl_tower_conical_spire", "x": 12, "y": 0},
        {"macro": "wall_span", "x": 12, "y": 6, "w": 4, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"part": "sl_win_lancet_stained", "x": 13, "y": 6},
        {"macro": "band_span", "x": 12, "y": 8, "w": 4, "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r"},
        {"macro": "wall_span", "x": 12, "y": 9, "w": 4, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "rs_win_stained_lancet", "x": 13, "y": 9},
        {"part": "rs_buttress_sun_pinnacle_5h", "x": 12, "y": 6},
        {"part": "rs_buttress_sun_pinnacle_5h", "x": 15, "y": 6},

        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 11, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 8},

        # Forward (+2 tiles south, baseline `y=11`) 4w Grand Rose-Window Metropolitan Portal (`x=6..9, y=3..11`)
        {"part": "sl_gable_valley_4w", "x": 6, "y": 3},
        {"part": "sl_gable_slope_4w", "x": 6, "y": 5},
        {"part": "rs_gable_sun_rose", "x": 6, "y": 6},
        {"macro": "wall_span", "x": 6, "y": 8, "w": 4, "left": "ge_wall_stone_l", "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"], "right": "ge_wall_stone_r"},
        {"part": "rm_win_rose_oculus_2w", "x": 7, "y": 8},
        {"macro": "wall_span", "x": 6, "y": 10, "w": 4, "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r"},
        {"part": "rs_buttress_sun_pinnacle_5h", "x": 6, "y": 7},
        {"part": "rs_buttress_sun_pinnacle_5h", "x": 9, "y": 7},
        {"part": "c55_addon_incense_tripod_1x2", "x": 6, "y": 10},
        {"part": "cavity_arch_2x2", "x": 7, "y": 10},
        {"part": "c55_addon_incense_tripod_1x2", "x": 9, "y": 10},
    ]
    buildings.append({
        "id": "c55_grand_metropolitan_cathedral",
        "name": "대주교좌 메트로폴리탄 대성당",
        "enName": "Grand Metropolitan Cathedral Nave",
        "description": "하늘을 찌르는 쌍둥이 청슬레이트 원뿔 대첨탑과 중앙 고딕 십자 소첨탑, 후퇴한 회랑 측랑과 전진 돌출한 이중 장미창 대현관이 3단 깊이감으로 완성된 대주교좌 메트로폴리탄 대성당.",
        "cat": "town",
        "interior": ["chapel", "great_hall"],
        "tags": [*COMMON_SACRED_TAGS, "대성당", "주교좌대성당", "메트로폴리탄대성당", "쌍탑대성당", "장미창", "cathedral", "metropolitan", "basilica", "nave", "town"],
        "width": 16,
        "height": 12,
        "stamps": st_20,
        "doorEvents": [_arch_door(7, 10)],
    })

    return buildings


# =============================================================================
# PART D — AUTOMATED PROSECUTOR AUDIT & PACK EMISSION
# =============================================================================


def _run_prosecutor_audit(buildings: list[dict[str, Any]], lib: UnifiedPartLibrary) -> None:
    """Strict automated anti-prosecutor check across all 20 sacred buildings."""
    expected_dims = [
        (5, 6), (9, 9), (12, 9), (11, 9), (10, 11),
        (6, 11), (12, 10), (14, 11), (10, 9), (13, 10),
        (12, 9), (10, 9), (11, 10), (11, 9), (12, 12),
        (9, 9), (12, 10), (12, 10), (12, 9), (16, 12),
    ]
    assert len(buildings) == 20, f"Expected 20 buildings, got {len(buildings)}"
    seen_ids: set[str] = set()

    for idx, (b, exp_wh) in enumerate(zip(buildings, expected_dims, strict=True), start=1):
        bid = b["id"]
        assert bid.startswith("c55_") and bid not in seen_ids, f"Invalid/duplicate id {bid}"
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
            top_contiguous = bot_y
            while top_contiguous > 0 and (alpha[top_contiguous - 1, tx * 16 + 4 : tx * 16 + 12] > 0).any():
                top_contiguous -= 1
            solid_span = bot_y - top_contiguous + 1
            min_span = 40 if b["height"] <= 6 else 48
            assert solid_span >= min_span, (
                f"{bid}: horizontal wall/roof gap or thin mass in column tx={tx} (solid_span={solid_span}px)"
            )
        # SD1: Verify genuine multi-baseline depth offset (unless courtyard paved full south row in #08/#19)
        if bid not in ("c55_courtyard_meditation_cloister", "c55_twin_tower_abbey_gatehouse"):
            assert len(col_bots) >= 2, f"{bid}: missing SD1 baseline depth offset ({col_bots})"


def main() -> None:
    saved_parts = author_c55_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_20_sacred_temples_buildings()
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
