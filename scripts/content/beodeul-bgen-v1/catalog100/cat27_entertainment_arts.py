#!/usr/bin/env python3
"""Category 27 (`cat27_entertainment_arts` — 극장·공연장·투기장·미술관·음악당 10종) Builder.

Wave 1 of the `building-gen-v2` 210→400 catalog expansion.
Authors 8 signature theatrical, fine-arts, musical & arena modular parts (`c27_*`) locked
strictly to the 91-color `beodeul-city.json` palette (`pv=0`, `av=0`, `#000000=0px`),
then assembles 10 dramatically diverse RPG cultural & entertainment venues obeying
Spatial Depth Laws `SD1`–`SD5`:

  1. `c27_grand_playhouse_theater` — 대극장·연극회관 (14×11, xlarge)
  2. `c27_puppet_show_pavilion`    — 인형극·거리공연 파빌리온 (9×8, large)
  3. `c27_marble_symphony_hall`    — 왕립 교향악·음악당 (15×11, xlarge)
  4. `c27_skylight_art_gallery`    — 천창 평지붕 시립 미술관 (13×9, large)
  5. `c27_arena_gladiator_gate`    — 결투장·투기장 정문관 (14×10, large)
  6. `c27_bardic_conservatory`     — 음유시인 예술학교 (12×10, large)
  7. `c27_masquerade_ballroom`     — 가면무도회·연회 살롱 (14×10, large)
  8. `c27_curiosity_oddities_hall` — 진기품·박물 전시관 (10×9, large)
  9. `c27_festival_guild_stage`    — 축제 광장 공연·집회소 (12×9, large)
 10. `c27_chamber_recital_house`   — 소극장·실내악 연주관 (9×9, large)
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

PACK_SLUG = "cat27_entertainment_arts"
PACK_TITLE = "극장·공연장·투기장·미술관 10종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# LOCKED 91-COLOR BEODEUL PALETTE TOKENS (`beodeul-city.json`, ZERO `#000000`)
# =============================================================================
C_NAVY0 = pal_color("#071528")
C_INDIGO_DK = pal_color("#201e45")
C_SLATE_DK = pal_color("#212d42")
C_INDIGO_MD = pal_color("#2e2b66")
C_COBALT = pal_color("#524cb1")
C_AZURE = pal_color("#5650b5")
C_LAVENDER = pal_color("#cbc6e5")
C_GLASS_LT = pal_color("#ccc7e6")
C_TEAL_DK = pal_color("#374243")
C_TEAL_HI = pal_color("#3fa2ae")

C_IRON0 = pal_color("#262729")
C_IRON1 = pal_color("#37383c")
C_IRON2 = pal_color("#4b4b52")
C_SLATE_MD = pal_color("#5a5b62")
C_PATINA_MD = pal_color("#5b6667")
C_GREY_SH = pal_color("#777579")
C_SLATE_LT = pal_color("#797a84")
C_STONE_MD = pal_color("#929391")
C_MORTAR = pal_color("#929491")
C_STONE_LT = pal_color("#a8aaa7")
C_ASHLAR_A = pal_color("#c4c6c3")
C_ASHLAR_B = pal_color("#c5c7c4")
C_LIMESTONE = pal_color("#d9d2be")
C_ALABASTER = pal_color("#dee0dd")
C_WHITE = pal_color("#f7fdff")

C_PL_SHD = pal_color("#867972")
C_PL_MID = pal_color("#ad9d94")
C_PL_WARM = pal_color("#c8b5a8")
C_IVORY_A = pal_color("#e5d4c3")
C_IVORY_B = pal_color("#ebd5c5")
C_IVORY_HI = pal_color("#f4ddcc")

C_GOLD_HI = pal_color("#f0df97")
C_GOLD = pal_color("#fbc10d")
C_BRASS = pal_color("#c69250")
C_AMBER = pal_color("#c97a33")
C_BRONZE = pal_color("#ad793e")
C_BRONZE_SH = pal_color("#885a26")

C_WOOD0 = pal_color("#1e150a")
C_WOOD1 = pal_color("#22150c")
C_WOOD2 = pal_color("#312210")
C_WOOD3 = pal_color("#452a17")
C_WOOD4 = pal_color("#653f23")
C_WOOD5 = pal_color("#744c2a")
C_TERRA_HI = pal_color("#b85530")

C_VELVET_0 = pal_color("#341826")
C_VELVET_1 = pal_color("#502120")
C_PLUM_DK = pal_color("#4d2338")
C_BURGUNDY = pal_color("#5f2b45")
C_WINE = pal_color("#6b3356")
C_RED_SH = pal_color("#6b2c2b")
C_RED_MD = pal_color("#793130")
C_RED_LT = pal_color("#8a3837")
C_RED_HI = pal_color("#923b3a")
C_CRIMSON = pal_color("#a40100")

C_GRN_DK = pal_color("#3f723e")
C_GRN_MD = pal_color("#618c3b")
C_GRN_LT = pal_color("#729c44")
C_GRN_HI = pal_color("#8bb14e")

COMMON_ENTERTAINMENT_TAGS = [
    "버들항",
    "극장",
    "음악당",
    "미술관",
    "투기장",
    "공연장",
    "평지붕",
    "단차",
    "문화시설",
    "파라펫",
    "theater",
    "concert",
    "gallery",
    "arena",
    "flatroof",
    "flat-roof",
    "stepped-roof",
    "entertainment",
    "arts",
    "beodeul",
    "town",
]


class PixelCanvas:
    """Deterministic 16px-grid RGBA pixel canvas with strict 2-layer alpha checks."""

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

    def to_overlay_image(self, name: str = "overlay") -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"{name}: sub-cell ({tx},{ty}) is 100% opaque; must keep transparent pixels for 2-layer upper"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 8 SIGNATURE THEATER / ARTS / ARENA PARTS (`c27_*`)
# =============================================================================


def make_c27_marquee_canopy_4x2() -> Image.Image:
    """`c27_marquee_canopy_4x2` (`64x32`): grand crimson-and-gold theater marquee canopy with glowing brass bulbs."""
    cv = PixelCanvas(4, 2)
    # Note: y=0 and y=30..31 stay transparent across x=0..63, and x=0..1 / x=62..63 stay transparent,
    # guaranteeing crisp transparent edges and true 2-layer upper-tile overlay behavior on all 8 cells!

    # 1. Forged wrought-iron diagonal suspension tie-rods & brass wall rosettes (`y=2..6`)
    for rx in (7, 56):
        cv.rect(rx - 1, 2, rx + 1, 4, C_IRON0)
        cv.px(rx, 3, C_GOLD)
    for step in range(6):
        # Left tie-rod (8,3) -> (13,8)
        cv.px(8 + step, 3 + (step * 4) // 5, C_IRON0)
        cv.px(8 + step, 2 + (step * 4) // 5, C_IRON2)
        # Right tie-rod (55,3) -> (50,8)
        cv.px(55 - step, 3 + (step * 4) // 5, C_IRON0)
        cv.px(55 - step, 2 + (step * 4) // 5, C_IRON2)

    # 2. Central Gilded Royal Playhouse Crest Medallion (`x=24..39, y=1..7`)
    cv.hline(29, 34, 1, C_IRON0)
    cv.hline(27, 36, 2, C_GOLD_HI)
    cv.rect(25, 3, 38, 6, C_GOLD)
    cv.hline(25, 38, 3, C_GOLD_HI)
    cv.vline(24, 4, 6, C_IRON0)
    cv.vline(39, 4, 6, C_IRON0)
    # Crimson velvet heart inside medallion + golden star/lyre spark
    cv.rect(27, 4, 36, 6, C_CRIMSON)
    cv.hline(30, 33, 4, C_WHITE)
    cv.hline(29, 34, 5, C_GOLD_HI)
    cv.px(31, 6, C_GOLD)
    cv.px(32, 6, C_GOLD)

    # 3. Sloped 3/4 Ribbed Crimson-Enamel & Burnished Brass Canopy Deck (`y=6..12, x=3..60`)
    for y in range(6, 13):
        t = y - 6  # 0..6 outward flare in 3/4 view
        x0 = 6 - (t // 2)  # 6 -> 3
        x1 = 57 + (t // 2)  # 57 -> 60
        cv.px(x0 - 1, y, C_IRON0)
        cv.px(x1 + 1, y, C_IRON0)
        for x in range(x0, x1 + 1):
            # Re-preserve central crest medallion at y=6
            if y == 6 and 24 <= x <= 39:
                continue
            rel = x - x0
            if x in (x0, x1):
                col = C_GOLD_HI if x == x0 else C_BRONZE_SH
            elif rel % 7 == 0:
                # Raised brass standing-seam canopy rib
                col = C_GOLD_HI if y <= 8 else (C_GOLD if x < 34 else C_BRASS)
            elif rel % 7 == 1:
                col = C_VELVET_1
            else:
                # Rich sloped crimson roof panels with top-left sheen
                if y == 6:
                    col = C_RED_HI
                elif y <= 9:
                    col = C_CRIMSON if x < 42 else C_RED_LT
                else:
                    col = C_RED_MD if x < 44 else C_VELVET_1
            cv.px(x, y, col)

    # 4. Upper Gilded Marquee Fascia & Top Row of Glowing Brass Bulbs (`y=13..15, x=2..61`)
    cv.hline(2, 61, 13, C_IRON0)
    cv.hline(3, 60, 13, C_GOLD_HI)
    cv.rect(2, 14, 61, 15, C_BRONZE_SH)
    cv.vline(2, 14, 24, C_IRON0)
    cv.vline(61, 14, 24, C_IRON0)
    for bx in range(4, 60, 3):
        cv.px(bx, 14, C_WHITE)
        cv.px(bx + 1, 14, C_GOLD_HI)
        cv.px(bx, 15, C_GOLD)
        cv.px(bx + 1, 15, C_BRASS)

    # 5. Deep Illuminated Marquee Sign-Box (`y=16..22, x=3..60`)
    cv.rect(3, 16, 60, 22, C_VELVET_0)
    cv.rect(4, 16, 59, 22, C_VELVET_1)
    cv.rect(5, 17, 58, 21, C_RED_MD)
    # Left & right glowing star medallions inside sign-box (`x=7..11` and `x=52..56`)
    for sx in (9, 54):
        cv.hline(sx - 1, sx + 1, 19, C_GOLD_HI)
        cv.vline(sx, 18, 20, C_GOLD_HI)
        cv.px(sx, 19, C_WHITE)
        cv.px(sx - 2, 19, C_CRIMSON)
        cv.px(sx + 2, 19, C_CRIMSON)

    # Stylized glowing ivory-and-gold marquee title calligraphy (`x=14..49, y=18..20`)
    # Crisp pixel-art ornamental glyphs reading like classic playhouse marquee lettering
    glyph_cols = [15, 16, 18, 20, 21, 23, 25, 26, 28, 30, 31, 33, 35, 36, 38, 40, 41, 43, 45, 46, 48]
    for gx in glyph_cols:
        cv.px(gx, 18, C_WHITE if gx % 2 == 0 else C_GOLD_HI)
        cv.px(gx, 19, C_IVORY_HI if gx % 3 != 0 else C_GOLD)
        if gx % 2 == 0:
            cv.px(gx, 20, C_GOLD)
    # Framing inner gold pinstripe
    cv.hline(5, 58, 16, C_BRASS)
    cv.hline(5, 58, 22, C_BRASS)

    # 6. Lower Row of Glowing Brass Marquee Bulbs (`y=23..24, x=3..60`)
    cv.rect(3, 23, 60, 24, C_BRONZE_SH)
    for bx in range(4, 60, 3):
        cv.px(bx, 23, C_WHITE)
        cv.px(bx + 1, 23, C_GOLD_HI)
        cv.px(bx, 24, C_GOLD)
    cv.hline(2, 61, 25, C_IRON0)

    # 7. Scalloped Crimson Velvet Valance Fringe & Golden Tassels (`y=25..29`, `y=30..31` transparent!)
    for x in range(3, 61):
        phase = (x - 3) % 6
        if phase in (0, 5):
            # Scallop notch with hanging gold tassel
            cv.px(x, 25, C_CRIMSON)
            cv.px(x, 26, C_GOLD_HI)
            cv.px(x, 27, C_GOLD)
            cv.px(x, 28, C_IRON0)
        else:
            # Rounded velvet scallop lobe
            cv.px(x, 25, C_CRIMSON)
            cv.px(x, 26, C_CRIMSON if x < 42 else C_RED_LT)
            cv.px(x, 27, C_RED_MD)
            cv.px(x, 28, C_GOLD if phase in (2, 3) else C_BRONZE)
            cv.px(x, 29, C_IRON0)

    return cv.to_overlay_image("c27_marquee_canopy_4x2")


def make_c27_sign_theater_masks_1x1() -> Image.Image:
    """`c27_sign_theater_masks_1x1` (`16x16`): hanging comedy & tragedy golden theater masks sign."""
    cv = PixelCanvas(1, 1)

    # Wrought-iron bracket (`x=1..14, y=1..3`) + brass finial
    cv.vline(1, 1, 6, C_IRON0)
    cv.hline(1, 13, 1, C_IRON0)
    cv.hline(2, 12, 2, C_IRON2)
    cv.px(14, 1, C_GOLD_HI)
    cv.px(14, 2, C_GOLD)
    cv.px(5, 3, C_IRON1)
    cv.px(11, 3, C_IRON1)

    # Royal burgundy-velvet shield backing (`x=2..14, y=4..14`)
    cv.rect(3, 4, 13, 13, C_PLUM_DK)
    cv.hline(3, 13, 4, C_BURGUNDY)
    cv.vline(2, 5, 12, C_IRON0)
    cv.vline(14, 5, 12, C_IRON0)
    cv.hline(4, 12, 14, C_IRON0)

    # Left Higher Mask: Joyful Golden Comedy Mask (`x=3..8, y=5..11`)
    cv.rect(4, 5, 7, 10, C_GOLD)
    cv.vline(3, 6, 9, C_GOLD_HI)
    cv.vline(8, 6, 9, C_BRASS)
    cv.hline(4, 7, 5, C_WHITE)
    cv.hline(4, 7, 11, C_BRONZE_SH)
    # Happy arched eyes (`y=7`) + broad upturned smile (`y=9..10`)
    cv.px(4, 7, C_VELVET_0)
    cv.px(7, 7, C_VELVET_0)
    cv.px(4, 9, C_VELVET_0)
    cv.px(5, 10, C_VELVET_0)
    cv.px(6, 10, C_VELVET_0)
    cv.px(7, 9, C_VELVET_0)

    # Right Lower Overlapping Mask: Sorrowful Alabaster/Silver Tragedy Mask (`x=8..13, y=7..13`)
    cv.vline(7, 7, 12, C_IRON0)  # Crisp overlap contour separating the two masks
    cv.rect(9, 7, 12, 12, C_ALABASTER)
    cv.vline(8, 8, 11, C_WHITE)
    cv.vline(13, 8, 11, C_STONE_MD)
    cv.hline(9, 12, 7, C_WHITE)
    cv.hline(9, 12, 13, C_GREY_SH)
    # Slanted tragic eyes (`y=9`) + downturned sorrowful mouth (`y=11..12`)
    cv.px(9, 9, C_NAVY0)
    cv.px(12, 9, C_NAVY0)
    cv.px(10, 11, C_NAVY0)
    cv.px(11, 11, C_NAVY0)
    cv.px(9, 12, C_NAVY0)
    cv.px(12, 12, C_NAVY0)

    return cv.to_overlay_image("c27_sign_theater_masks_1x1")


def make_c27_sign_palette_brush_1x1() -> Image.Image:
    """`c27_sign_palette_brush_1x1` (`16x16`): hanging fine-arts painter's palette & brush sign."""
    cv = PixelCanvas(1, 1)

    # Wrought-iron gallery sign bracket (`x=1..14, y=1..3`)
    cv.vline(1, 1, 6, C_IRON0)
    cv.hline(1, 13, 1, C_IRON0)
    cv.hline(2, 12, 2, C_IRON2)
    cv.px(14, 1, C_GOLD_HI)
    cv.px(5, 3, C_IRON1)
    cv.px(11, 3, C_IRON1)

    # Kidney-curved oiled oak & birch artist's palette (`x=2..13, y=5..14`)
    row_spans = {
        5: (5, 11),
        6: (3, 12),
        7: (2, 13),
        8: (2, 13),
        9: (2, 13),
        10: (3, 13),
        11: (3, 13),
        12: (4, 12),
        13: (5, 11),
        14: (6, 10),
    }
    for y, (x0, x1) in row_spans.items():
        cv.px(x0 - 1, y, C_IRON0)
        cv.px(x1 + 1, y, C_IRON0)
        for x in range(x0, x1 + 1):
            if y == 5 or x == x0:
                col = C_IVORY_HI
            elif y >= 13 or x == x1:
                col = C_BRONZE_SH
            else:
                col = C_IVORY_A if (x + y) < 18 else C_BRASS
            cv.px(x, y, col)
    cv.hline(5, 11, 4, C_IRON0)
    cv.hline(6, 10, 15, C_IRON0)

    # Palette thumb-hole cutout (`x=9..10, y=11..12`)
    cv.rect(9, 11, 10, 12, C_IRON0)
    cv.px(9, 11, C_WOOD2)

    # Vivid oil-paint dabs around the palette curve (Crimson, Cobalt, Emerald, Gold)
    cv.rect(5, 6, 6, 7, C_CRIMSON)
    cv.px(5, 6, C_RED_HI)
    cv.rect(3, 8, 4, 9, C_GOLD)
    cv.px(3, 8, C_GOLD_HI)
    cv.rect(4, 11, 5, 12, C_AZURE)
    cv.px(4, 11, C_LAVENDER)
    cv.rect(6, 12, 7, 13, C_GRN_LT)
    cv.px(6, 12, C_GRN_HI)

    # Diagonal master paintbrush crossing from bottom-left `(3,14)` to crimson bristle tip `(14,4)`
    for step in range(9):
        bx = 4 + step
        by = 13 - step
        if step < 6:
            cv.px(bx, by, C_WOOD3)
            cv.px(bx + 1, by, C_WOOD1)
        elif step == 6:
            # Silver-white metal ferrule
            cv.px(bx, by, C_WHITE)
            cv.px(bx + 1, by, C_STONE_MD)
        else:
            # Paint-loaded crimson & gold bristle tip (`x=11..14, y=4..6`)
            cv.px(bx, by, C_CRIMSON)
            cv.px(bx + 1, by, C_GOLD_HI)
    cv.px(13, 4, C_CRIMSON)
    cv.px(14, 4, C_GOLD_HI)

    return cv.to_overlay_image("c27_sign_palette_brush_1x1")


def make_c27_sign_crossed_glaives_1x1() -> Image.Image:
    """`c27_sign_crossed_glaives_1x1` (`16x16`): hanging arena dueling crest sign with crossed glaives."""
    cv = PixelCanvas(1, 1)

    # Heavy forged iron arena bracket (`x=1..14, y=1..3`)
    cv.vline(1, 1, 6, C_IRON0)
    cv.hline(1, 13, 1, C_IRON0)
    cv.hline(2, 12, 2, C_IRON2)
    cv.px(14, 1, C_AMBER)
    cv.px(5, 3, C_IRON0)
    cv.px(11, 3, C_IRON0)

    # Octagonal dark-basalt & crimson dueling shield (`x=3..13, y=4..14`)
    for y in range(4, 15):
        inset = 2 if y in (4, 14) else (1 if y in (5, 13) else 0)
        x0, x1 = 3 + inset, 13 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (4, 14):
                col = C_IRON0 if (x == x1 or y == 14) else C_BRONZE
            elif x in (x0 + 1, x1 - 1) or y in (5, 13):
                col = C_CRIMSON if (x + y) < 18 else C_RED_MD
            else:
                col = C_IRON1 if (x + y) % 2 == 0 else C_VELVET_0
            cv.px(x, y, col)

    # Crossed Steel Polearm Glaives (`(3,4)->(13,14)` and `(13,4)->(3,14)`)
    for i in range(9):
        # Shafts in lower half, gleaming curved glaive blades in upper corners!
        y = 5 + i
        lx = 4 + i
        rx = 12 - i
        if i <= 3:
            # Gleaming broad curved steel glaive blades at top-left & top-right
            cv.px(lx, y, C_WHITE)
            cv.px(lx + 1, y, C_ASHLAR_A)
            cv.px(rx, y, C_WHITE)
            cv.px(rx - 1, y, C_SLATE_LT)
        else:
            # Ash-wood & bronze polearm hafts below crossguard
            cv.px(lx, y, C_BRASS)
            cv.px(rx, y, C_BRONZE_SH)

    # Central Golden Champion Boss (`x=7..9, y=8..10`)
    cv.rect(7, 8, 9, 10, C_GOLD)
    cv.px(7, 8, C_WHITE)
    cv.px(8, 9, C_CRIMSON)
    cv.px(9, 10, C_BRONZE_SH)

    return cv.to_overlay_image("c27_sign_crossed_glaives_1x1")


def make_c27_banner_crimson_gold_1x2() -> Image.Image:
    """`c27_banner_crimson_gold_1x2` (`16x32`): festive crimson & gold vertical velvet theater banner."""
    cv = PixelCanvas(1, 2)

    # Gilded brass horizontal banner rod (`x=2..13, y=2..3`) with golden finials & wall bracket
    cv.hline(2, 13, 2, C_GOLD_HI)
    cv.hline(2, 13, 3, C_BRONZE_SH)
    cv.rect(1, 2, 2, 3, C_GOLD)
    cv.px(1, 2, C_WHITE)
    cv.rect(13, 2, 14, 3, C_GOLD)
    cv.px(7, 1, C_IRON0)
    cv.px(8, 1, C_IRON2)

    # Rich vertical crimson velvet drape (`x=4..11, y=4..26`) + 1px right cast shadow (`x=12`)
    cv.vline(12, 4, 27, C_IRON0)
    for y in range(4, 25):
        for x in range(4, 12):
            if x == 4:
                col = C_GOLD_HI if y % 2 == 0 else C_GOLD
            elif x == 11:
                col = C_GOLD if y % 2 == 0 else C_BRASS
            elif x in (5, 6):
                col = C_CRIMSON if (y % 5 != 0) else C_RED_HI
            elif x in (7, 8):
                col = C_RED_LT if y < 18 else C_RED_MD
            elif x == 9:
                col = C_RED_MD
            else:
                col = C_VELVET_1
            cv.px(x, y, col)

    # Embroidered Golden Lyre-Star Diamond Emblem (`x=5..10, y=9..18`)
    cv.hline(7, 8, 9, C_WHITE)
    cv.hline(6, 9, 10, C_GOLD_HI)
    cv.vline(6, 11, 15, C_GOLD_HI)
    cv.vline(9, 11, 15, C_GOLD)
    cv.vline(7, 11, 15, C_IVORY_HI)  # gleaming harp strings
    cv.vline(8, 11, 15, C_BRASS)
    cv.hline(6, 9, 16, C_GOLD)
    cv.hline(7, 8, 17, C_GOLD_HI)
    cv.hline(5, 10, 21, C_GOLD)  # lower horizontal gold brocade stripe

    # Swallowtail twin-pointed velvet bottom hem (`y=25..28`) + hanging gold tassels (`y=29..30`)
    for dy, (l_sp, r_sp) in enumerate(((4, 6), (4, 6), (4, 5), (5, 5))):
        y = 25 + dy
        for x in range(l_sp, 6 + 1 if dy < 2 else l_sp + 1):
            cv.px(x, y, C_GOLD if x in (4, l_sp) else C_CRIMSON)
        rx0 = 9 if dy < 2 else (10 if dy == 2 else 10)
        for x in range(rx0, 12 if dy < 3 else 11):
            cv.px(x, y, C_BRASS if x == 11 else C_RED_MD)
    # Golden tassels at tips `(5, 29..30)` and `(10, 29..30)`
    cv.px(5, 29, C_GOLD_HI)
    cv.px(5, 30, C_GOLD)
    cv.px(10, 29, C_GOLD)
    cv.px(10, 30, C_BRASS)

    return cv.to_overlay_image("c27_banner_crimson_gold_1x2")


def make_c27_addon_poster_board_2x1() -> Image.Image:
    """`c27_addon_poster_board_2x1` (`32x16`): wooden playbill / concert poster kiosk stand."""
    cv = PixelCanvas(2, 1)

    # Peaked brass-trimmed oak weather hood (`x=3..28, y=1..3`)
    cv.hline(4, 27, 1, C_IRON0)
    cv.hline(3, 28, 2, C_BRASS)
    cv.hline(4, 18, 2, C_GOLD_HI)
    cv.hline(3, 28, 3, C_WOOD1)

    # Stout carved oak kiosk frame (`x=4..27, y=4..12`) + legs (`y=13..14`) + ground shadow (`y=15`)
    cv.rect(4, 4, 27, 12, C_WOOD2)
    cv.vline(4, 4, 14, C_WOOD4)
    cv.vline(5, 4, 14, C_WOOD2)
    cv.vline(15, 4, 12, C_WOOD3)
    cv.vline(16, 4, 12, C_WOOD1)
    cv.vline(26, 4, 14, C_WOOD3)
    cv.vline(27, 4, 14, C_IRON0)
    cv.hline(4, 27, 12, C_WOOD1)
    # Ground shadow at legs (`y=14..15`, keeping x=0..2 and x=29..31 transparent)
    cv.hline(3, 7, 15, C_IRON0)
    cv.hline(25, 29, 15, C_IRON0)
    cv.vline(28, 3, 14, C_IRON0)

    # Left Poster (`x=6..14, y=4..11`): Ivory Playbill with Crimson Header & Golden Theater Mask!
    cv.rect(6, 4, 14, 11, C_IVORY_HI)
    cv.hline(6, 14, 4, C_CRIMSON)
    cv.hline(6, 14, 5, C_RED_MD)
    # Miniature golden drama mask emblem (`x=8..11, y=6..8`)
    cv.rect(9, 6, 11, 8, C_GOLD)
    cv.px(9, 6, C_WHITE)
    cv.px(9, 7, C_VELVET_0)
    cv.px(11, 7, C_VELVET_0)
    # Playbill text lines (`y=9..10`)
    cv.hline(7, 13, 9, C_PL_SHD)
    cv.hline(7, 11, 10, C_RED_LT)

    # Right Poster (`x=17..25, y=4..11`): Royal Indigo Symphony/Arena Poster with Golden Star & Crest!
    cv.rect(17, 4, 25, 11, C_INDIGO_MD)
    cv.hline(17, 25, 4, C_GOLD)
    cv.hline(18, 24, 5, C_AZURE)
    # Glowing golden star/lyre centerpiece (`x=20..22, y=6..8`)
    cv.hline(20, 22, 7, C_GOLD_HI)
    cv.vline(21, 6, 8, C_GOLD_HI)
    cv.px(21, 7, C_WHITE)
    # Ivory bill text lines (`y=9..10`)
    cv.hline(18, 24, 9, C_LAVENDER)
    cv.hline(19, 23, 10, C_GOLD)

    return cv.to_overlay_image("c27_addon_poster_board_2x1")


def make_c27_roof_stage_skylight_3x1() -> Image.Image:
    """`c27_roof_stage_skylight_3x1` (`48x16`): wide angled gallery/stage flat-roof glass skylight monitor."""
    cv = PixelCanvas(3, 1)
    # Transparent margins: y=0..1, y=15, x=0..1, x=46..47 -> clean 2-layer upper overlay across all 3 cells!

    # 1. Rooftop cast shadow strictly on the flat deck (`x=4..45, y=14` + `x=45, y=5..14`)
    cv.hline(4, 45, 14, C_IRON0)
    cv.vline(45, 5, 14, C_IRON0)

    # 2. Molded stone & lead flashing curb (`x=2..44, y=12..13`)
    cv.hline(2, 44, 12, C_WHITE)
    cv.hline(30, 44, 12, C_ASHLAR_A)
    cv.hline(2, 44, 13, C_IRON2)
    cv.px(2, 13, C_STONE_LT)

    # 3. Capped bronze ventilator ridge beam (`x=4..43, y=2..3`)
    cv.hline(4, 43, 2, C_IRON0)
    cv.hline(5, 42, 3, C_GOLD_HI)
    for rx in range(6, 42, 7):
        cv.px(rx, 3, C_WHITE)
        cv.px(rx + 3, 3, C_BRASS)

    # 4. Sloped 6-bay bronze-mullioned north-light glass skylight (`x=3..44, y=4..11`)
    for y in range(4, 12):
        # Gentle 3/4 bevel at top two rows (`y=4..5`)
        x0 = 4 if y == 4 else (3 if y == 5 else 2)
        x1 = 43 if y == 4 else (44 if y >= 5 else 43)
        cv.px(x0, y, C_IRON0)
        cv.px(x1, y, C_IRON0)
        for x in range(x0 + 1, x1):
            bay_x = (x - 3) % 7
            if bay_x == 0:
                # Structural iron & brass skylight mullion bar
                col = C_BRASS if y <= 7 else C_IRON1
            elif bay_x == 1:
                col = C_NAVY0
            else:
                # Angled luminous gallery skylight glass with crisp diagonal sky-white specular streaks
                diag = (x + y) % 9
                if diag in (0, 1):
                    col = C_WHITE if y <= 7 else C_LAVENDER
                elif diag == 2:
                    col = C_TEAL_HI if y <= 8 else C_AZURE
                elif y <= 6:
                    col = C_AZURE
                elif y <= 9:
                    col = C_INDIGO_MD
                else:
                    col = C_SLATE_DK
            cv.px(x, y, col)

    return cv.to_overlay_image("c27_roof_stage_skylight_3x1")


def make_c27_roof_golden_lyre_2x2() -> Image.Image:
    """`c27_roof_golden_lyre_2x2` (`32x32`): classical white-marble pedestal & golden symphony lyre monument."""
    cv = PixelCanvas(2, 2)

    # 1. Rooftop deck drop shadow (`x=8..25, y=29` + `x=25, y=24..29`, `y=30..31` transparent!)
    cv.hline(8, 25, 29, C_IRON0)
    cv.vline(25, 24, 29, C_IRON0)

    # 2. Fluted White-Marble Rooftop Acroterion Pedestal (`x=7..24, y=22..28`)
    cv.hline(7, 24, 22, C_WHITE)
    cv.hline(18, 24, 22, C_ASHLAR_A)
    cv.rect(8, 23, 23, 26, C_ALABASTER)
    cv.vline(7, 22, 28, C_IRON1)
    cv.vline(8, 23, 27, C_WHITE)
    cv.vline(23, 23, 27, C_STONE_MD)
    cv.vline(24, 22, 28, C_IRON0)
    # Gilded frieze & stepped base (`y=27..28`)
    cv.hline(11, 20, 25, C_GOLD)
    cv.hline(7, 24, 27, C_WHITE)
    cv.hline(7, 24, 28, C_IRON2)

    # 3. Carved Golden Apollo Soundbox (`x=10..21, y=17..21`)
    cv.rect(10, 17, 21, 21, C_GOLD)
    cv.hline(10, 21, 17, C_GOLD_HI)
    cv.vline(9, 17, 21, C_IRON0)
    cv.vline(22, 17, 21, C_IRON0)
    cv.rect(12, 18, 19, 20, C_BRASS)
    cv.rect(14, 18, 17, 19, C_CRIMSON)
    cv.px(15, 18, C_WHITE)

    # 4. Twin Sweeping S-Curved Gilded Swan-Neck Lyre Arms (`y=4..16, x=7..24`)
    arm_offsets = {
        4: (9, 11, 20, 22),
        5: (8, 10, 21, 23),
        6: (7, 9, 22, 24),
        7: (7, 9, 22, 24),
        8: (7, 9, 22, 24),
        9: (8, 10, 21, 23),
        10: (8, 10, 21, 23),
        11: (9, 11, 20, 22),
        12: (9, 11, 20, 22),
        13: (10, 12, 19, 21),
        14: (10, 12, 19, 21),
        15: (11, 12, 19, 20),
        16: (11, 13, 18, 20),
    }
    for y, (lx0, lx1, rx0, rx1) in arm_offsets.items():
        cv.px(lx0 - 1, y, C_IRON0)
        for x in range(lx0, lx1 + 1):
            cv.px(x, y, C_WHITE if (x == lx0 and y <= 9) else (C_GOLD_HI if x == lx0 else C_GOLD))
        cv.px(lx1 + 1, y, C_IRON0)

        cv.px(rx0 - 1, y, C_IRON0)
        for x in range(rx0, rx1 + 1):
            cv.px(x, y, C_GOLD_HI if x == rx0 else (C_GOLD if x < rx1 else C_BRONZE_SH))
        cv.px(rx1 + 1, y, C_IRON0)

    # Top Gilded Yoke Crossbar (`x=9..22, y=6..7`) + 4 Gleaming Silver-White Harp Strings (`y=8..16`)
    cv.hline(9, 22, 6, C_GOLD_HI)
    cv.hline(9, 22, 7, C_BRONZE_SH)
    for sx in (13, 15, 16, 18):
        cv.vline(sx, 8, 16, C_WHITE if sx in (13, 15) else C_GOLD_HI)

    return cv.to_overlay_image("c27_roof_golden_lyre_2x2")


def author_c27_parts() -> list[Path]:
    """Author and verify all 8 `c27_*` parts under locked Beodeul 91-color rules."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    for stale in PARTS_DIR.glob("*.png"):
        stale.unlink()

    specs: list[tuple[str, Image.Image]] = [
        ("c27_marquee_canopy_4x2.png", make_c27_marquee_canopy_4x2()),
        ("c27_sign_theater_masks_1x1.png", make_c27_sign_theater_masks_1x1()),
        ("c27_sign_palette_brush_1x1.png", make_c27_sign_palette_brush_1x1()),
        ("c27_sign_crossed_glaives_1x1.png", make_c27_sign_crossed_glaives_1x1()),
        ("c27_banner_crimson_gold_1x2.png", make_c27_banner_crimson_gold_1x2()),
        ("c27_addon_poster_board_2x1.png", make_c27_addon_poster_board_2x1()),
        ("c27_roof_stage_skylight_3x1.png", make_c27_roof_stage_skylight_3x1()),
        ("c27_roof_golden_lyre_2x2.png", make_c27_roof_golden_lyre_2x2()),
    ]
    saved: list[Path] = []
    for fname, im in specs:
        saved.append(save_verified_part(im, PARTS_DIR / fname))
    return saved


# =============================================================================
# PART B — FLAT-ROOF DECK & EAVE HELPERS + 10 CULTURAL & ENTERTAINMENT VENUES
# =============================================================================


def _tags(*extra: str) -> list[str]:
    return list(dict.fromkeys([*COMMON_ENTERTAINMENT_TAGS, *extra]))


def _stone_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slab_variants: list[str],
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a stone-parapet flat roof (`x0 .. x0+w-1`, `y_north .. y_north+deck_rows`)."""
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


def _marble_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slab_variants: list[str],
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a classical white-marble balustrade/parapet flat roof."""
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    stamps: list[dict[str, Any]] = [
        {"part": "c19_parapet_marble_n", "x": cx, "y": y_north}
        for cx in range(x0, x1 + 1)
    ]
    n_var = len(slab_variants)
    for cy in range(y_north + 1, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": slab_variants[(cx * 3 + cy) % n_var], "x": cx, "y": cy})
    for cy in range(y_north + 1, y_south + 1):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})
    for cx in range(x0, x1 + 1):
        stamps.append({"part": "c19_parapet_marble_s", "x": cx, "y": y_south})
    return stamps


def _terracotta_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slab_variants: list[str],
    *,
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a warm terracotta-coping flat roof deck."""
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    n_var = len(slab_variants)
    stamps: list[dict[str, Any]] = []
    for cy in range(y_north, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": slab_variants[(cx * 3 + cy) % n_var], "x": cx, "y": cy})
    for cx in range(x0, x1 + 1):
        stamps.append({"part": "c13_parapet_terracotta_n", "x": cx, "y": y_north})
    for cy in range(y_north + 1, y_south):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})
    for cx in range(x0, x1 + 1):
        stamps.append({"part": "c13_parapet_terracotta_s", "x": cx, "y": y_south})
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


def _marble_eave_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c20_marble_eave_1x1", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def build_10_entertainment_arts_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    marble_slabs = ["c20_slab_marble_a", "c20_slab_marble_b"]
    coffer_marble_slabs = ["c19_slab_marble_coffer_1x1", "c20_slab_marble_a"]
    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]
    stone_slabs = ["c11_slab_stone_a", "c11_slab_stone_b"]
    copper_slabs = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    timber_slabs = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]
    basalt_slabs = ["c21_slab_basalt_flat_a", "c21_slab_basalt_flat_b"]
    fort_slabs = ["c21_slab_fort_stone_a", "c21_slab_fort_stone_b"]

    # =========================================================================
    # 1. `c27_grand_playhouse_theater` — 대극장·연극회관 (14×11, xlarge)
    #    Iconic 3-plane Two-Height Grand Playhouse:
    #      - Tall Rear Flat-Roof Stage Fly-Tower (`x=2..11, y=0..5`) with stage skylight & hoist
    #      - Recessed Left/Right Dressing Wings (`x=0..2` & `x=11..13`, baseline `y=9`)
    #      - Forward-Stepped (+1 tile SOUTH, baseline `y=10`) Grand Marquee Lobby (`x=3..10, y=5..10`)
    # =========================================================================
    st_01: list[dict[str, Any]] = [
        # --- Recessed Left & Right Dressing-Room Wings (`x=0..3` & `x=10..13`, `y=4..9`, baseline `y=9`) ---
        *_stone_parapet_deck(0, 4, 4, 1, slate_slabs, east_parapet=False),
        *_slate_eave_span(0, 6, 4, right_cap=False),
        {"macro": "band_span", "x": 0, "y": 7, "w": 4, "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_m"},
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 4,
            "left": "bg_wall_slate1f_l", "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"], "right": "bg_wall_slate1f_mA",
        },
        {"part": "bg_win_arch_lit_2w", "x": 0, "y": 8},

        *_stone_parapet_deck(10, 4, 4, 1, slate_slabs, west_parapet=False),
        *_slate_eave_span(10, 6, 4, right_cap=True),
        {"macro": "band_span", "x": 10, "y": 7, "w": 4, "left": "bg_band_m", "mids": ["bg_band_m"], "right": "bg_band_r"},
        {
            "macro": "wall_span",
            "x": 10, "y": 8, "w": 4,
            "left": "bg_wall_slate1f_mB", "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"], "right": "bg_wall_slate1f_r",
        },
        {"part": "bg_win_arch_lit_2w", "x": 12, "y": 8},

        # --- Tall Rear Stage Fly-Tower (`x=2..11, y=0..5`) rising cleanly behind the lobby ---
        *_stone_parapet_deck(2, 0, 10, 2, slate_slabs),
        {"part": "c27_roof_stage_skylight_3x1", "x": 3, "y": 1},
        {"part": "c12_roof_cargo_hoist_2x2", "x": 8, "y": 0},
        *_slate_eave_span(2, 3, 10, right_cap=True),
        {
            "macro": "wall_span",
            "x": 2, "y": 4, "w": 10,
            "left": "cf_wall_crimson_l",
            "mids": ["cf_wall_crimson_mA", "cf_wall_crimson_mB"],
            "right": "cf_wall_crimson_r",
        },
        {"part": "c27_banner_crimson_gold_1x2", "x": 3, "y": 4},
        {"part": "rm_win_rose_oculus_2w", "x": 6, "y": 4},
        {"part": "c27_banner_crimson_gold_1x2", "x": 10, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 12, "y": 4},

        # Crisp AO cast shadows flanking the +1-tile forward lobby (`x=2` and `x=11`)
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 11, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 11, "y": 8},
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 8},
        {"part": "bg_wall_slate1f_mA", "x": 10, "y": 8},

        # --- Forward-Stepped (+1 tile SOUTH! `x=3..10, y=5..10`, baseline `y=10`) Grand Playhouse Lobby ---
        *_marble_parapet_deck(3, 5, 8, 1, slate_slabs),
        {"part": "c19_roof_temple_brazier_1x2", "x": 3, "y": 4},
        {"part": "c19_roof_temple_brazier_1x2", "x": 10, "y": 4},
        {
            "macro": "wall_span",
            "x": 3, "y": 7, "w": 8,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "c27_banner_crimson_gold_1x2", "x": 3, "y": 7},
        {"part": "c27_banner_crimson_gold_1x2", "x": 4, "y": 7},
        {"part": "c27_marquee_canopy_4x2", "x": 5, "y": 7},
        {"part": "c27_banner_crimson_gold_1x2", "x": 9, "y": 7},
        {"part": "c27_banner_crimson_gold_1x2", "x": 10, "y": 7},
        {
            "macro": "wall_span",
            "x": 3, "y": 9, "w": 8,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c27_addon_poster_board_2x1", "x": 3, "y": 10},
        {"part": "c27_sign_theater_masks_1x1", "x": 4, "y": 9},
        {"part": "addon_lantern_lit", "x": 5, "y": 9},
        {"part": "cavity_double_2x2", "x": 6, "y": 9},
        {"part": "addon_lantern_lit", "x": 8, "y": 9},
        {"part": "c27_sign_theater_masks_1x1", "x": 9, "y": 9},
        {"part": "c08_addon_topiary_urn_1x2", "x": 10, "y": 9},
    ]
    buildings.append({
        "id": "c27_grand_playhouse_theater",
        "name": "대극장·연극회관",
        "enName": "Grand Royal Playhouse Theater",
        "description": "무대 배경막 권양기와 대형 유리 천창을 얹은 높은 평지붕 후면 무대타워(Fly-Tower) 앞으로, 황금 전구가 빛나는 진홍 마키 캐노피와 희비극 가면 현판을 단 전방 로비가 1칸 돌출한 왕도 대극장.",
        "cat": "town",
        "interior": ["great_hall"],
        "tags": _tags(
            "대극장", "연극회관", "오페라하우스", "연극장", "마키", "가면현판", "무대타워",
            "playhouse", "opera-house", "drama", "stage", "marquee", "xlarge",
        ),
        "width": 14,
        "height": 11,
        "stamps": st_01,
        "doorEvents": [{
            "x": 6, "y": 9, "w": 2, "h": 2,
            "cavity": "cavity_double_2x2",
            "doorClosed": "door_tavern_double_f0",
            "doorStrip": "door_tavern_double_strip",
        }],
    })

    # =========================================================================
    # 2. `c27_puppet_show_pavilion` — 인형극·거리공연 파빌리온 (9×8, large)
    #    Colorful Stepped Timber & Plaster Street-Puppet Pavilion:
    #      - Forward Left 6w Puppet Stage & Ticket Booth (`x=0..5, y=0..7`, baseline `y=7`)
    #      - Recessed Right 3w Marionette Workshop Wing (`x=6..8, y=1..6`, baseline `y=6` = 1 tile north!)
    # =========================================================================
    st_02: list[dict[str, Any]] = [
        # Dark backing under right edge of forward stage pavilion
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 5},

        # --- Recessed Right 3w Marionette Prop Annex (`x=6..8, y=1..6`, baseline `y=6`) ---
        *_terracotta_parapet_deck(6, 1, 3, 2, timber_slabs, west_parapet=False),
        *_terracotta_eave_span(6, 4, 3, right_cap=True),
        {
            "macro": "wall_span",
            "x": 6, "y": 5, "w": 3,
            "left": "ci_wall_plaster1f_mA", "mids": ["ci_wall_plaster1f_mB"], "right": "ci_wall_plaster1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
        {"part": "c14_sign_lute_1x1", "x": 7, "y": 5},
        {"part": "c27_addon_poster_board_2x1", "x": 7, "y": 6},

        # --- Forward Left 6w Colorful Timber & Plaster Puppet Pavilion (`x=0..5, y=0..7`, baseline `y=7`) ---
        *_terracotta_parapet_deck(0, 0, 6, 2, timber_slabs),
        {"part": "c14_roof_signboard_2x1", "x": 2, "y": 0},
        *_terracotta_eave_span(0, 3, 6, right_cap=True),
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 6,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "c27_banner_crimson_gold_1x2", "x": 0, "y": 4},
        {"part": "c15_addon_lantern_string_2x1", "x": 1, "y": 4},
        {"part": "c27_sign_theater_masks_1x1", "x": 3, "y": 4},
        {"part": "c27_banner_crimson_gold_1x2", "x": 5, "y": 4},
        {"part": "c14_addon_striped_awning_3x1", "x": 0, "y": 5},
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 6,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "tc_win_shop_awning_2w", "x": 1, "y": 6},
        {"part": "cavity_double_2x2", "x": 3, "y": 6},
        {"part": "addon_lantern_lit", "x": 5, "y": 6},
    ]
    buildings.append({
        "id": "c27_puppet_show_pavilion",
        "name": "인형극·거리공연 파빌리온",
        "enName": "Street Puppet Show & Marionette Pavilion",
        "description": "줄무늬 차양과 연등 줄·진홍 벨벳 배너로 단장한 반목조 인형극 무대동 옆에 공연 포스터 가판대를 세운 소품 공방 별채가 1칸 단차로 맞물린 거리공연 파빌리온.",
        "cat": "town",
        "interior": ["great_hall", "tavern"],
        "tags": _tags(
            "인형극장", "인형극", "거리공연", "파빌리온", "유랑극단", "광대", "포스터",
            "puppet-show", "marionette", "pavilion", "busker", "fairground",
        ),
        "width": 9,
        "height": 8,
        "stamps": st_02,
        "doorEvents": [{
            "x": 3, "y": 6, "w": 2, "h": 2,
            "cavity": "cavity_double_2x2",
            "doorClosed": "door_tavern_double_f0",
            "doorStrip": "door_tavern_double_strip",
        }],
    })

    # =========================================================================
    # 3. `c27_marble_symphony_hall` — 왕립 교향악·음악당 (15×11, xlarge)
    #    Monumental 3-Plane White-Marble Flat-Balustrade Royal Symphony Concert Hall:
    #      - Recessed Outer Acoustic Galleries (`x=0..3` & `x=10..14`, baseline `y=8`)
    #      - Elevated Central Clerestory & Glass Lantern Cupola (`x=3..11, y=0..5`)
    #      - Middle Stepped Foyer (`x=2..12`, baseline `y=9`)
    #      - Forward-Projecting (+2 tiles SOUTH, baseline `y=10`) Golden-Lyre Colonnade Portico (`x=4..9`)
    # =========================================================================
    st_03: list[dict[str, Any]] = [
        # --- Outer Acoustic Concert Wings (`x=0..14, y=3..8`, baseline `y=8`) ---
        *_marble_parapet_deck(0, 3, 15, 1, coffer_marble_slabs),
        {"part": "c20_roof_cypress_urn_1x2", "x": 1, "y": 2},
        {"part": "c20_roof_cypress_urn_1x2", "x": 13, "y": 2},
        *_marble_eave_span(0, 5, 15),
        {"macro": "band_span", "x": 0, "y": 6, "w": 15, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 15,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rm_win_pediment_day_2w", "x": 0, "y": 7},
        {"part": "rm_win_pediment_day_2w", "x": 13, "y": 7},

        # --- Elevated Central Symphony Auditorium & Glass Lantern Cupola (`x=3..11, y=0..5`) ---
        *_marble_parapet_deck(3, 1, 9, 1, copper_slabs),
        {"part": "c19_roof_temple_brazier_1x2", "x": 4, "y": 0},
        {"part": "c17_roof_glass_lantern_3x2", "x": 6, "y": 0},
        {"part": "c19_roof_temple_brazier_1x2", "x": 10, "y": 0},
        {
            "macro": "wall_span",
            "x": 3, "y": 3, "w": 9,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rm_win_juliette_lit_2w", "x": 4, "y": 3},
        {"part": "rm_win_juliette_lit_2w", "x": 9, "y": 3},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 2},
        {"part": "rd_ao_seam_right_1x2", "x": 12, "y": 3},

        # --- Middle Stepped Grand Foyer (`x=2..12, y=5..9`, baseline `y=9` = +1 tile south!) ---
        {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 13, "y": 7},
        {"part": "bg_wall_slate1f_mA", "x": 2, "y": 7},
        {"part": "bg_wall_slate1f_mA", "x": 12, "y": 7},
        *_marble_parapet_deck(2, 5, 11, 1, marble_slabs),
        *_marble_eave_span(2, 7, 11),
        {
            "macro": "wall_span",
            "x": 2, "y": 8, "w": 11,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c27_banner_crimson_gold_1x2", "x": 2, "y": 8},
        {"part": "c15_sign_music_note_1x1", "x": 3, "y": 8},
        {"part": "c27_addon_poster_board_2x1", "x": 10, "y": 9},
        {"part": "c14_sign_lute_1x1", "x": 11, "y": 8},
        {"part": "c27_banner_crimson_gold_1x2", "x": 12, "y": 8},

        # --- Forward-Projecting (+2 tiles SOUTH! `x=4..9, y=5..10`, baseline `y=10`) Golden-Lyre Portico ---
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 7},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 8},
        {"part": "bg_wall_slate1f_mA", "x": 9, "y": 8},
        *_marble_parapet_deck(4, 6, 6, 1, coffer_marble_slabs),
        {"part": "c27_roof_golden_lyre_2x2", "x": 6, "y": 5},
        {"macro": "band_span", "x": 4, "y": 8, "w": 6, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {
            "macro": "wall_span",
            "x": 4, "y": 9, "w": 6,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "ge_portico_col_1x2", "x": 4, "y": 9},
        {"part": "ge_portico_col_1x2", "x": 5, "y": 9},
        {"part": "cavity_arch_2x2", "x": 6, "y": 9},
        {"part": "ge_portico_col_1x2", "x": 8, "y": 9},
        {"part": "ge_portico_col_1x2", "x": 9, "y": 9},
    ]
    buildings.append({
        "id": "c27_marble_symphony_hall",
        "name": "왕립 교향악·음악당",
        "enName": "Royal White-Marble Symphony Concert Hall",
        "description": "유리 채광 돔을 이고 솟은 백대리석 중앙 콘서트홀 아래로 2단 계단식 포이어와 황금 리라(Lyre) 조각상을 얹은 사주 열주 포티코가 전방 돌출한 왕립 교향악·음악당.",
        "cat": "town",
        "interior": ["great_hall"],
        "tags": _tags(
            "교향악단", "왕립음악당", "콘서트홀", "오케스트라", "리라", "백대리석", "열주",
            "symphony", "concert-hall", "philharmonic", "orchestra", "lyre", "marble", "xlarge",
        ),
        "width": 15,
        "height": 11,
        "stamps": st_03,
        "doorEvents": [{
            "x": 6, "y": 9, "w": 2, "h": 2,
            "cavity": "cavity_arch_2x2",
            "doorClosed": "door_arch_iron_f0",
            "doorStrip": "door_arch_iron_strip",
        }],
    })

    # =========================================================================
    # 4. `c27_skylight_art_gallery` — 천창 평지붕 시립 미술관 (13×9, large)
    #    Serene Ashlar & Marble North-Light Fine-Arts Museum:
    #      - Twin Symmetric 4w Exhibition Galleries (`x=0..3` & `x=9..12`, baseline `y=7`)
    #        each crowned by `c27_roof_stage_skylight_3x1` and exterior marble statues!
    #      - Forward-Projecting (+1 tile SOUTH, baseline `y=8`) Central 5w Sculpture Vestibule (`x=4..8`)
    # =========================================================================
    st_04: list[dict[str, Any]] = [
        # --- Main 13w North-Light Exhibition Galleries (`x=0..12, y=1..7`, baseline `y=7`) ---
        *_marble_parapet_deck(0, 1, 13, 3, stone_slabs),
        {"part": "c27_roof_stage_skylight_3x1", "x": 1, "y": 2},
        {"part": "c27_roof_stage_skylight_3x1", "x": 9, "y": 2},
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 13,
            "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 13,
            "left": "sl_wall_ashlar_l",
            "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "c17_addon_marble_statue_1x2", "x": 0, "y": 6},
        {"part": "sl_win_ashlar_day_2w", "x": 1, "y": 6},
        {"part": "sl_win_ashlar_day_2w", "x": 10, "y": 6},
        {"part": "c17_addon_marble_statue_1x2", "x": 12, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 6},
        {"part": "bg_wall_slate1f_mA", "x": 8, "y": 6},

        # --- Forward-Projecting (+1 tile SOUTH! `x=4..8, y=2..8`, baseline `y=8`) Sculpture Rotunda Entry ---
        *_marble_parapet_deck(4, 3, 5, 2, coffer_marble_slabs),
        {"part": "c17_roof_glass_lantern_3x2", "x": 5, "y": 2},
        *_marble_eave_span(4, 6, 5),
        {
            "macro": "wall_span",
            "x": 4, "y": 7, "w": 5,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c27_sign_palette_brush_1x1", "x": 4, "y": 7},
        {"part": "cavity_arch_2x2", "x": 5, "y": 7},
        {"part": "c27_addon_poster_board_2x1", "x": 7, "y": 8},
        {"part": "c27_sign_palette_brush_1x1", "x": 8, "y": 7},
    ]
    buildings.append({
        "id": "c27_skylight_art_gallery",
        "name": "천창 평지붕 시립 미술관",
        "enName": "Skylight Flat-Roof Fine-Arts Gallery",
        "description": "자연광을 끌어들이는 쌍둥이 3칸 광폭 유리 천창과 대리석 뮤즈 조각상이 좌우 전시실을 장식하고, 팔레트 화구 현판과 전시 포스터 보드를 갖춘 중앙 현관이 1칸 돌출한 시립 미술관.",
        "cat": "town",
        "interior": ["study", "great_hall"],
        "tags": _tags(
            "시립미술관", "화랑", "갤러리", "조각공원", "전시관", "천창", "팔레트", "대리석조각",
            "art-gallery", "fine-arts", "museum", "exhibition", "skylight", "sculpture",
        ),
        "width": 13,
        "height": 9,
        "stamps": st_04,
        "doorEvents": [{
            "x": 5, "y": 7, "w": 2, "h": 2,
            "cavity": "cavity_arch_2x2",
            "doorClosed": "door_arch_iron_f0",
            "doorStrip": "door_arch_iron_strip",
        }],
    })

    # =========================================================================
    # 5. `c27_arena_gladiator_gate` — 결투장·투기장 정문관 (14×10, large)
    #    Imposing Basalt & Granite Gladiator Arena Gatehouse:
    #      - Recessed Central Champion Arch Gallery (`x=4..9, y=2..8`, baseline `y=8`)
    #        with walkable paved approach at `y=9`!
    #      - Twin Forward-Stepped (+1 tile SOUTH, baseline `y=9`) Flat-Parapet Gate Towers (`x=0..3` & `x=10..13`)
    # =========================================================================
    st_05: list[dict[str, Any]] = [
        # Paved arena forecourt approach (`x=4..9, y=9`)
        *[
            {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 9}
            for cx in range(4, 10)
        ],

        # --- Recessed Central Champion Gate Gallery (`x=4..9, y=1..8`, baseline `y=8`) ---
        *_stone_parapet_deck(4, 2, 6, 1, fort_slabs, west_parapet=False, east_parapet=False),
        {"part": "c18_roof_beacon_brazier_2x2", "x": 6, "y": 1},
        *_slate_eave_span(4, 4, 6, right_cap=False),
        {
            "macro": "wall_span",
            "x": 4, "y": 5, "w": 6,
            "left": "cf_wall_granite_mA",
            "mids": ["cf_wall_granite_mB", "cf_wall_granite_mA"],
            "right": "cf_wall_granite_mB",
        },
        {"part": "c27_banner_crimson_gold_1x2", "x": 4, "y": 5},
        {"part": "cf_win_granite_2w", "x": 6, "y": 5},
        {"part": "c27_banner_crimson_gold_1x2", "x": 9, "y": 5},
        {
            "macro": "wall_span",
            "x": 4, "y": 7, "w": 6,
            "left": "cf_wall_granite_pmA",
            "mids": ["cf_wall_granite_pmB", "cf_wall_granite_pmA"],
            "right": "cf_wall_granite_pmB",
        },
        {"part": "c27_sign_crossed_glaives_1x1", "x": 5, "y": 7},
        {"part": "cavity_arch_2x2", "x": 6, "y": 7},
        {"part": "c27_sign_crossed_glaives_1x1", "x": 8, "y": 7},
        # Vertical AO shadows cast onto recessed gate by the twin forward towers (`x=4` & `x=9`)
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 6},

        # --- Left Forward-Stepped (+1 tile SOUTH! `x=0..3, y=0..9`, baseline `y=9`) Arena Bastion Tower ---
        *_stone_parapet_deck(0, 1, 4, 1, basalt_slabs),
        {"part": "c21_roof_watch_brazier_1x1", "x": 1, "y": 1},
        {"part": "c21_roof_flagpole_1x2", "x": 2, "y": 0},
        *_slate_eave_span(0, 3, 4, right_cap=True),
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 4,
            "left": "cf_wall_basalt_l", "mids": ["cf_wall_basalt_mA"], "right": "cf_wall_basalt_r",
        },
        {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 4},
        {"part": "tw_win_arrow_slit_1w", "x": 2, "y": 4},
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 4,
            "left": "cf_wall_granite_l", "mids": ["cf_wall_granite_mA"], "right": "cf_wall_granite_r",
        },
        {"part": "c27_banner_crimson_gold_1x2", "x": 1, "y": 6},
        {"part": "c27_banner_crimson_gold_1x2", "x": 2, "y": 6},
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 4,
            "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmA"], "right": "cf_wall_basalt_pr",
        },
        {"part": "c09_addon_brazier_2x1", "x": 1, "y": 9},

        # --- Right Forward-Stepped (+1 tile SOUTH! `x=10..13, y=0..9`, baseline `y=9`) Arena Bastion Tower ---
        *_stone_parapet_deck(10, 1, 4, 1, basalt_slabs),
        {"part": "c21_roof_flagpole_1x2", "x": 11, "y": 0},
        {"part": "c21_roof_watch_brazier_1x1", "x": 12, "y": 1},
        *_slate_eave_span(10, 3, 4, right_cap=True),
        {
            "macro": "wall_span",
            "x": 10, "y": 4, "w": 4,
            "left": "cf_wall_basalt_l", "mids": ["cf_wall_basalt_mB"], "right": "cf_wall_basalt_r",
        },
        {"part": "tw_win_arrow_slit_1w", "x": 11, "y": 4},
        {"part": "tw_win_arrow_slit_1w", "x": 12, "y": 4},
        {
            "macro": "wall_span",
            "x": 10, "y": 6, "w": 4,
            "left": "cf_wall_granite_l", "mids": ["cf_wall_granite_mB"], "right": "cf_wall_granite_r",
        },
        {"part": "c27_banner_crimson_gold_1x2", "x": 11, "y": 6},
        {"part": "c27_banner_crimson_gold_1x2", "x": 12, "y": 6},
        {
            "macro": "wall_span",
            "x": 10, "y": 8, "w": 4,
            "left": "cf_wall_basalt_pl", "mids": ["cf_wall_basalt_pmB"], "right": "cf_wall_basalt_pr",
        },
        {"part": "c09_addon_weapon_rack_2x1", "x": 11, "y": 9},
    ]
    buildings.append({
        "id": "c27_arena_gladiator_gate",
        "name": "결투장·투기장 정문관",
        "enName": "Colosseum Gladiator Arena Gatehouse",
        "description": "횃불 화로와 군기가 휘날리는 현무암 쌍둥이 평지붕 망루가 좌우 전방으로 돌출하고, 중앙 후퇴 아치 관문에 교차 창검 결투 문장과 대형 봉화대가 타오르는 투기장 정문관.",
        "cat": "town",
        "interior": ["great_hall", "barracks"],
        "tags": _tags(
            "결투장", "콜로세움", "검투사", "무투장", "경기장", "투기장정문", "화톳불",
            "colosseum", "gladiator", "dueling-ring", "tournament", "gatehouse",
        ),
        "width": 14,
        "height": 10,
        "stamps": st_05,
        "doorEvents": [{
            "x": 6, "y": 7, "w": 2, "h": 2,
            "cavity": "cavity_arch_2x2",
            "doorClosed": "door_arch_iron_f0",
            "doorStrip": "door_arch_iron_strip",
        }],
    })

    # =========================================================================
    # 6. `c27_bardic_conservatory` — 음유시인 예술학교 (12×10, large)
    #    Stepped L-Plan Brick, Plaster & Copper Flat-Roof Bardic Arts Conservatory:
    #      - Forward Left 7w Recital & Balcony Hall (`x=0..6, y=0..9`, baseline `y=9`)
    #      - Recessed Right 5w Choral & Rehearsal Annex (`x=7..11, y=3..8`, baseline `y=8` = 1 tile north!)
    # =========================================================================
    st_06: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 7},

        # --- Recessed Right 5w Choral & Ensemble Rehearsal Wing (`x=7..11, y=3..8`, baseline `y=8`) ---
        *_stone_parapet_deck(7, 3, 5, 1, copper_slabs, west_parapet=False),
        {"part": "c11_roof_skylight_2x1", "x": 9, "y": 4},
        *_terracotta_eave_span(7, 5, 5, right_cap=True),
        {
            "macro": "band_span",
            "x": 7, "y": 6, "w": 5,
            "left": "tc2_frieze_brick_mA", "mids": ["tc2_frieze_brick_mB"], "right": "tc2_frieze_brick_r",
        },
        {
            "macro": "wall_span",
            "x": 7, "y": 7, "w": 5,
            "left": "tc2_wall_brick1f_mA", "mids": ["tc2_wall_brick1f_mB"], "right": "tc2_wall_brick1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 7},
        {"part": "tc2_win_guild_arch_2w", "x": 8, "y": 7},
        {"part": "c15_sign_music_note_1x1", "x": 10, "y": 7},
        {"part": "c20_roof_cypress_urn_1x2", "x": 11, "y": 7},

        # --- Forward Left 7w Main Bardic Conservatory (`x=0..6, y=0..9`, baseline `y=9`) ---
        *_stone_parapet_deck(0, 1, 7, 2, copper_slabs),
        {"part": "c27_roof_golden_lyre_2x2", "x": 1, "y": 0},
        {"part": "bg_chimney_2x2", "x": 4, "y": 0},
        *_terracotta_eave_span(0, 4, 7, right_cap=True),
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 7,
            "left": "tc2_wall_plaster2f_l",
            "mids": ["tc2_wall_plaster2f_mA", "tc2_wall_plaster2f_mB"],
            "right": "tc2_wall_plaster2f_r",
        },
        {"part": "bg_win_balcony_2w", "x": 1, "y": 5},
        {"part": "bg_win_balcony_2w", "x": 4, "y": 5},
        {
            "macro": "band_span",
            "x": 0, "y": 7, "w": 7,
            "left": "tc2_frieze_brick_l",
            "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB"],
            "right": "tc2_frieze_brick_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 7,
            "left": "tc2_wall_brick1f_l",
            "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"],
            "right": "tc2_wall_brick1f_r",
        },
        {"part": "tc2_win_guild_flower_2w", "x": 1, "y": 8},
        {"part": "c14_sign_lute_1x1", "x": 3, "y": 8},
        {"part": "cavity_double_2x2", "x": 4, "y": 8},
        {"part": "addon_lantern_lit", "x": 6, "y": 8},
    ]
    buildings.append({
        "id": "c27_bardic_conservatory",
        "name": "음유시인 예술학교",
        "enName": "Bardic Music & Arts Conservatory",
        "description": "청록 동판 평지붕 위에 황금 리라 기념비를 세우고 2층 발코니와 류트 현판을 단 본관 우측 뒤로, 천창이 달린 합주 연습실 별관이 1칸 후퇴 결합된 음유시인 예술학교.",
        "cat": "town",
        "interior": ["classroom", "study"],
        "tags": _tags(
            "음유시인", "예술학교", "음악학교", "바드대학", "연습실", "류트", "합주실",
            "bard", "conservatory", "music-school", "academy", "lute",
        ),
        "width": 12,
        "height": 10,
        "stamps": st_06,
        "doorEvents": [{
            "x": 4, "y": 8, "w": 2, "h": 2,
            "cavity": "cavity_double_2x2",
            "doorClosed": "door_tavern_double_f0",
            "doorStrip": "door_tavern_double_strip",
        }],
    })

    # =========================================================================
    # 7. `c27_masquerade_ballroom` — 가면무도회·연회 살롱 (14×10, large)
    #    Gilded Marble & Blue-Slate Grand Masquerade Ballroom:
    #      - Recessed Left & Right Champagne Salon Wings (`x=0..2` & `x=11..13`, baseline `y=8`)
    #      - Forward-Stepped (+1 tile SOUTH, baseline `y=9`) 8w Chandelier Ballroom (`x=3..10`)
    #        with French Balconies, Rooftop Gazebo & Grand Crimson-Gold Marquee!
    # =========================================================================
    st_07: list[dict[str, Any]] = [
        # --- Recessed Outer Champagne & Supper Wings (`x=0..3` & `x=10..13`, `y=3..8`, baseline `y=8`) ---
        *_marble_parapet_deck(0, 3, 4, 1, slate_slabs, east_parapet=False),
        *_marble_eave_span(0, 5, 4),
        {"macro": "band_span", "x": 0, "y": 6, "w": 4, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_m"},
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 4,
            "left": "rm_wall_marble2f_l", "mids": ["rm_wall_marble2f_mA"], "right": "rm_wall_marble2f_mA",
        },
        {"part": "rm_win_juliette_lit_2w", "x": 0, "y": 7},

        *_marble_parapet_deck(10, 3, 4, 1, slate_slabs, west_parapet=False),
        *_marble_eave_span(10, 5, 4),
        {"macro": "band_span", "x": 10, "y": 6, "w": 4, "left": "rm_band_m", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {
            "macro": "wall_span",
            "x": 10, "y": 7, "w": 4,
            "left": "rm_wall_marble2f_mA", "mids": ["rm_wall_marble2f_mA"], "right": "rm_wall_marble2f_r",
        },
        {"part": "rm_win_juliette_lit_2w", "x": 12, "y": 7},

        # Crisp AO cast shadows flanking the +1-tile forward ballroom (`x=2` & `x=11`)
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 11, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 11, "y": 7},
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 7},
        {"part": "bg_wall_slate1f_mA", "x": 10, "y": 7},

        # --- Forward-Stepped (+1 tile SOUTH! `x=3..10, y=0..9`, baseline `y=9`) Grand Masquerade Ballroom ---
        *_marble_parapet_deck(3, 1, 8, 2, slate_slabs),
        {"part": "c20_roof_cypress_urn_1x2", "x": 3, "y": 0},
        {"part": "c20_roof_marble_gazebo_3x2", "x": 5, "y": 0},
        {"part": "c20_roof_cypress_urn_1x2", "x": 10, "y": 0},
        *_marble_eave_span(3, 4, 8),
        {
            "macro": "wall_span",
            "x": 3, "y": 5, "w": 8,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "c08_win_french_balcony_2w", "x": 3, "y": 5},
        {"part": "c08_crest_pediment_2x1", "x": 6, "y": 5},
        {"part": "c08_win_french_balcony_2w", "x": 9, "y": 5},
        {"macro": "band_span", "x": 3, "y": 7, "w": 8, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {"part": "c27_marquee_canopy_4x2", "x": 5, "y": 6},
        {
            "macro": "wall_span",
            "x": 3, "y": 8, "w": 8,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c27_banner_crimson_gold_1x2", "x": 3, "y": 8},
        {"part": "c27_sign_theater_masks_1x1", "x": 4, "y": 8},
        {"part": "addon_lantern_lit", "x": 5, "y": 8},
        {"part": "cavity_arch_2x2", "x": 6, "y": 8},
        {"part": "addon_lantern_lit", "x": 8, "y": 8},
        {"part": "c03_sign_wine_cask_1x1", "x": 9, "y": 8},
        {"part": "c27_banner_crimson_gold_1x2", "x": 10, "y": 8},
    ]
    buildings.append({
        "id": "c27_masquerade_ballroom",
        "name": "가면무도회·연회 살롱",
        "enName": "Gilded Masquerade Ballroom & Banquet Salon",
        "description": "옥상 대리석 가제보와 프렌치 발코니·따스한 샹들리에 불빛이 새어 나오는 백대리석 연회장 정면에 진홍 황금 마키 캐노피와 가면 현판이 빛나는 가면무도회·사교 살롱.",
        "cat": "town",
        "interior": ["great_hall", "tavern"],
        "tags": _tags(
            "가면무도회", "무도회장", "연회장", "사교살롱", "볼룸", "샹들리에", "발코니",
            "masquerade", "ballroom", "banquet-hall", "salon", "cabaret",
        ),
        "width": 14,
        "height": 10,
        "stamps": st_07,
        "doorEvents": [{
            "x": 6, "y": 8, "w": 2, "h": 2,
            "cavity": "cavity_arch_2x2",
            "doorClosed": "door_arch_iron_f0",
            "doorStrip": "door_arch_iron_strip",
        }],
    })

    # =========================================================================
    # 8. `c27_curiosity_oddities_hall` — 진기품·박물 전시관 (10×9, large)
    #    Quirky Narrow Stepped Crimson-Brick & Oxidized-Copper Cabinet of Curiosities:
    #      - Forward Left 5w Tall Cabinet Tower (`x=0..4, y=0..8`, baseline `y=8`) with Rooftop Orrery
    #      - Recessed Right 5w Relic & Specimen Gallery (`x=5..9, y=2..7`, baseline `y=7` = 1 tile north!)
    # =========================================================================
    st_08: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 6},

        # --- Recessed Right 5w Relic & Specimen Gallery (`x=5..9, y=2..7`, baseline `y=7`) ---
        *_stone_parapet_deck(5, 2, 5, 1, copper_slabs, west_parapet=False),
        {"part": "c14_roof_green_skylight_2x2", "x": 7, "y": 2},
        *_slate_eave_span(5, 4, 5, right_cap=True),
        {"macro": "band_span", "x": 5, "y": 5, "w": 5, "left": "bg_band_m", "mids": ["bg_band_m"], "right": "bg_band_r"},
        {
            "macro": "wall_span",
            "x": 5, "y": 6, "w": 5,
            "left": "bg_wall_brick2f_mA", "mids": ["bg_wall_brick2f_mB"], "right": "bg_wall_brick2f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 6},
        {"part": "tc_win_oriel_bay_2w", "x": 6, "y": 6},
        {"part": "c27_addon_poster_board_2x1", "x": 8, "y": 7},

        # --- Forward Left 5w Tall Crimson-Brick Cabinet of Curiosities (`x=0..4, y=0..8`, baseline `y=8`) ---
        *_stone_parapet_deck(0, 1, 5, 1, copper_slabs),
        {"part": "c17_roof_orrery_globe_2x2", "x": 1, "y": 0},
        *_slate_eave_span(0, 3, 5, right_cap=True),
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 5,
            "left": "cf_wall_crimson_l", "mids": ["cf_wall_crimson_mA"], "right": "cf_wall_crimson_r",
        },
        {"part": "c05_win_arcane_stained_2w", "x": 1, "y": 4},
        {"part": "c17_sign_owl_book_1x1", "x": 3, "y": 4},
        {"macro": "band_span", "x": 0, "y": 6, "w": 5, "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r"},
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 5,
            "left": "bg_wall_slate1f_l", "mids": ["bg_wall_slate1f_mA"], "right": "bg_wall_slate1f_r",
        },
        {"part": "c02_win_book_display_2w", "x": 0, "y": 7},
        {"part": "cavity_single_1x2", "x": 2, "y": 7},
        {"part": "c17_sign_compass_map_1x1", "x": 3, "y": 7},
        {"part": "addon_lantern_lit", "x": 4, "y": 7},
    ]
    buildings.append({
        "id": "c27_curiosity_oddities_hall",
        "name": "진기품·박물 전시관",
        "enName": "Cabinet of Curiosities & Oddities Museum",
        "description": "황동 천구의(Orrery)가 회전하는 동판 평지붕 적벽돌 진기품 탑과 초록 온실 천창·포스터 가판대를 갖춘 표본 전시관이 단차로 이어진 기묘한 박물 전시관.",
        "cat": "town",
        "interior": ["study", "shop"],
        "tags": _tags(
            "박물관", "진기품관", "박물전시관", "골동품관", "유물전시관", "호기심의방", "천구의",
            "curiosity-shop", "oddities", "museum", "relics", "wunderkammer",
        ),
        "width": 10,
        "height": 9,
        "stamps": st_08,
        "doorEvents": [{
            "x": 2, "y": 7, "w": 1, "h": 2,
            "cavity": "cavity_single_1x2",
            "doorClosed": "door_oak_single_f0",
            "doorStrip": "door_oak_single_strip",
        }],
    })

    # =========================================================================
    # 9. `c27_festival_guild_stage` — 축제 광장 공연·집회소 (12×9, large)
    #    Festive Open-Bay Ground Stage & Timber-Deck Plaza Hall:
    #      - Recessed Left & Right Festival Storage Wings (`x=0..1` & `x=10..11`, baseline `y=7`)
    #      - Forward-Stepped (+1 tile SOUTH, baseline `y=8`) 8w Open-Bay Stage Hall (`x=2..9`)
    # =========================================================================
    st_09: list[dict[str, Any]] = [
        # --- Recessed Outer Green-Room & Keg Wings (`x=0..2` & `x=9..11`, `y=3..7`, baseline `y=7`) ---
        *_stone_parapet_deck(0, 3, 3, 1, timber_slabs, east_parapet=False),
        *_terracotta_eave_span(0, 5, 3, right_cap=False),
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 3,
            "left": "tc_wall_stone1f_l", "mids": ["tc_wall_stone1f_mA"], "right": "tc_wall_stone1f_mB",
        },
        {"part": "c03_addon_keg_rack_2x1", "x": 0, "y": 7},

        *_stone_parapet_deck(9, 3, 3, 1, timber_slabs, west_parapet=False),
        *_terracotta_eave_span(9, 5, 3, right_cap=True),
        {
            "macro": "wall_span",
            "x": 9, "y": 6, "w": 3,
            "left": "tc_wall_stone1f_mA", "mids": ["tc_wall_stone1f_mB"], "right": "tc_wall_stone1f_r",
        },
        {"part": "c27_addon_poster_board_2x1", "x": 10, "y": 7},

        # Vertical AO cast shadows flanking the +1-tile forward stage hall (`x=1` & `x=10`)
        {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 6},
        {"part": "bg_wall_slate1f_mA", "x": 2, "y": 6},
        {"part": "bg_wall_slate1f_mA", "x": 9, "y": 6},

        # --- Forward-Stepped (+1 tile SOUTH! `x=2..9, y=0..8`, baseline `y=8`) Open-Bay Stage Hall ---
        *_stone_parapet_deck(2, 1, 8, 1, timber_slabs),
        {"part": "c12_roof_pergola_2x2", "x": 3, "y": 0},
        {"part": "c12_roof_lantern_cupola_2x2", "x": 7, "y": 0},
        *_terracotta_eave_span(2, 3, 8, right_cap=True),
        {
            "macro": "wall_span",
            "x": 2, "y": 4, "w": 8,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "c27_banner_crimson_gold_1x2", "x": 2, "y": 4},
        {"part": "c15_addon_lantern_string_2x1", "x": 3, "y": 4},
        {"part": "tc_win_leaded_tavern_2w", "x": 5, "y": 4},
        {"part": "c15_addon_lantern_string_2x1", "x": 7, "y": 4},
        {"part": "c27_banner_crimson_gold_1x2", "x": 9, "y": 4},
        {"macro": "band_span", "x": 2, "y": 6, "w": 8, "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r"},
        {
            "macro": "wall_span",
            "x": 2, "y": 7, "w": 8,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "rs_arcade_quest_board", "x": 2, "y": 6},
        {"part": "c27_sign_theater_masks_1x1", "x": 6, "y": 7},
        {"part": "cavity_double_2x2", "x": 7, "y": 7},
        {"part": "addon_lantern_lit", "x": 9, "y": 7},
    ]
    buildings.append({
        "id": "c27_festival_guild_stage",
        "name": "축제 광장 공연·집회소",
        "enName": "Festival Plaza Open-Stage Assembly Hall",
        "description": "개방형 아케이드 야외 무대와 연등 줄·진홍 축제 배너가 걸린 참나무 평지붕 공연 본관 양옆으로 맥주통 창고와 포스터 안내소가 단차 결합된 축제 광장 공연·집회소.",
        "cat": "town",
        "interior": ["great_hall", "tavern"],
        "tags": _tags(
            "축제무대", "야외공연장", "집회소", "광장무대", "연등", "축제회관",
            "festival-stage", "bandstand", "assembly-hall", "plaza-stage", "carnival",
        ),
        "width": 12,
        "height": 9,
        "stamps": st_09,
        "doorEvents": [{
            "x": 7, "y": 7, "w": 2, "h": 2,
            "cavity": "cavity_double_2x2",
            "doorClosed": "door_tavern_double_f0",
            "doorStrip": "door_tavern_double_strip",
        }],
    })

    # =========================================================================
    # 10. `c27_chamber_recital_house` — 소극장·실내악 연주관 (9×9, large)
    #     Refined Compact Marble-and-Brick Flat-Roof Chamber Recital House:
    #       - Recessed 9w Acoustic Brick & Marble Salon (`x=0..8, y=0..7`, baseline `y=7`)
    #       - Forward-Projecting (+1 tile SOUTH, baseline `y=8`) 5w Marble Portico (`x=2..6`)
    # =========================================================================
    st_10: list[dict[str, Any]] = [
        # --- Recessed 9w Acoustic Brick & Marble Chamber Hall (`x=0..8, y=0..7`, baseline `y=7`) ---
        *_marble_parapet_deck(0, 1, 9, 2, slate_slabs),
        {"part": "c20_roof_cypress_urn_1x2", "x": 1, "y": 0},
        {"part": "c27_roof_stage_skylight_3x1", "x": 3, "y": 2},
        {"part": "c20_roof_cypress_urn_1x2", "x": 7, "y": 0},
        *_marble_eave_span(0, 4, 9),
        {"macro": "band_span", "x": 0, "y": 5, "w": 9, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 9,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "rm_win_pediment_day_2w", "x": 0, "y": 6},
        {"part": "c14_sign_lute_1x1", "x": 7, "y": 6},
        {"part": "c27_addon_poster_board_2x1", "x": 7, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
        {"part": "bg_wall_slate1f_mA", "x": 2, "y": 6},
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 6},

        # --- Forward-Projecting (+1 tile SOUTH! `x=2..6, y=4..8`, baseline `y=8`) 5w Marble Recital Portico ---
        *_marble_parapet_deck(2, 4, 5, 1, coffer_marble_slabs),
        {"macro": "band_span", "x": 2, "y": 6, "w": 5, "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r"},
        {
            "macro": "wall_span",
            "x": 2, "y": 7, "w": 5,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "ge_portico_col_1x2", "x": 2, "y": 7},
        {"part": "c27_sign_theater_masks_1x1", "x": 3, "y": 7},
        {"part": "cavity_arch_2x2", "x": 4, "y": 7},
        {"part": "ge_portico_col_1x2", "x": 6, "y": 7},
    ]
    buildings.append({
        "id": "c27_chamber_recital_house",
        "name": "소극장·실내악 연주관",
        "enName": "Chamber Music & Recital Playhouse",
        "description": "3칸 무대 천창을 얹은 정갈한 적벽돌·청석 평지붕 연주홀 앞으로 백대리석 열주 현관과 희비극 가면 현판·공연 포스터 보드가 조화를 이룬 소극장·실내악 연주관.",
        "cat": "town",
        "interior": ["great_hall"],
        "tags": _tags(
            "소극장", "실내악관", "연주관", "독주회장", "리사이틀홀", "챔버홀", "낭송회관",
            "recital-hall", "chamber-music", "little-theater", "auditorium",
        ),
        "width": 9,
        "height": 9,
        "stamps": st_10,
        "doorEvents": [{
            "x": 4, "y": 7, "w": 2, "h": 2,
            "cavity": "cavity_arch_2x2",
            "doorClosed": "door_arch_iron_f0",
            "doorStrip": "door_arch_iron_strip",
        }],
    })

    return buildings


def main() -> None:
    saved_parts = author_c27_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_entertainment_arts_buildings()

    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=0,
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
