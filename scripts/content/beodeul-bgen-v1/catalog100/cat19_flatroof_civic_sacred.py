#!/usr/bin/env python3
"""Category 19 (`cat19_flatroof_civic_sacred` — 평지붕 관청·신전·길드·은행 10종) Builder.

Built strictly to the `building-gen-v2` 2-Layer Modular Architecture & Spatial Depth Laws:
  - SD1: Mandatory ±1~2 tile baseline depth offsets across EVERY building + crisp vertical AO seams.
  - SD2: Unified roof palette cohesion & strict horizontal/vertical window grid alignment (overlap=0).
  - SD3: True 3/4 orthographic volume on all rooftop cupolas, bell-cotes, clocks & colonnades.
  - SD4: Clean architectural flat roofs (marble slabs, standing-seam slate, oxidized copper, timber planks,
         dressed stone) with crisp parapets and minimal purposeful civic/sacred rooftop landmarks.
  - SD5: True 2-layer separation (`pv=0`, `pixelDiff=0`), hero-scale `24x32` animated doors, and rich
         Korean+English assistant tags (`cat: "town"`).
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

PACK_SLUG = "cat19_flatroof_civic_sacred"
PACK_TITLE = "평지붕 관청·신전·길드·은행 10종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# Locked 91-color Beodeul City palette tokens (`beodeul-city.json`, zero #000000, binary alpha)
C_NAVY0 = pal_color("#071528")
C_INDIGO_DK = pal_color("#201e45")
C_SLATE_DK = pal_color("#212d42")
C_INDIGO_MD = pal_color("#2e2b66")
C_BLUE_LIT = pal_color("#524cb1")
C_BLUE_HI = pal_color("#5650b5")
C_LAVENDER = pal_color("#cbc6e5")

C_IRON0 = pal_color("#262729")
C_IRON1 = pal_color("#37383c")
C_IRON2 = pal_color("#4b4b52")
C_SLATE_MD = pal_color("#5a5b62")
C_PATINA_MD = pal_color("#5b6667")
C_PATINA_DK = pal_color("#374243")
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

C_GRN0 = pal_color("#3f723e")
C_GRN1 = pal_color("#618c3b")
C_GRN2 = pal_color("#729c44")
C_GRN3 = pal_color("#84ab52")
C_GRN_HI = pal_color("#8bb14e")

COMMON_FLATROOF_TAGS = [
    "버들항",
    "평지붕",
    "단차",
    "파라펫",
    "옥상난간",
    "공간감",
    "beodeul",
    "flatroof",
    "flat-roof",
    "stepped-roof",
    "parapet",
    "town",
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

    def to_opaque_image(self) -> Image.Image:
        assert bool((self.arr[:, :, 3] == 255).all()), "Base slab tile must be 100% opaque"
        return Image.fromarray(self.arr, mode="RGBA")

    def to_overlay_image(self) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"Overlay sub-cell ({tx},{ty}) is 100% opaque; must retain transparent pixels for 2-layer upper"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 8 CIVIC & SACRED FLAT-ROOF PARTS (`c19_*`)
# =============================================================================


def make_c19_roof_bell_arch_2x2() -> Image.Image:
    """`c19_roof_bell_arch_2x2`: stone flat-roof bell-cote arch holding a hanging bronze bell (`2x2`)."""
    cv = PixelCanvas(2, 2)

    # 1. Rooftop cast shadow strictly on the roof deck curb (`x=4..29, y=29` + `x=29, y=26..29`, zero sky shadow!)
    cv.hline(4, 29, 29, C_IRON0)
    cv.vline(29, 26, 29, C_IRON0)

    # 2. Molded dressed-stone rooftop curb plinth (`x=3..28, y=26..28`)
    cv.rect(3, 26, 28, 28, C_PL_WARM)
    cv.hline(3, 28, 26, C_WHITE)
    cv.hline(3, 27, 27, C_MARBLE_LT)
    cv.hline(3, 28, 28, C_IRON2)
    cv.vline(28, 26, 28, C_GREY_SH)

    # 3. Twin classical stone piers (`x=4..9` and `x=22..27`, `y=6..25`)
    for px0, is_right in ((4, False), (22, True)):
        cv.rect(px0, 6, px0 + 5, 25, C_ALABASTER if not is_right else C_ASHLAR_A)
        cv.vline(px0, 6, 25, C_WHITE if not is_right else C_ALABASTER)
        cv.vline(px0 + 1, 6, 25, C_MARBLE_HI if not is_right else C_LIMESTONE)
        cv.vline(px0 + 4, 6, 25, C_PL_MID)
        cv.vline(px0 + 5, 6, 25, C_IRON1 if is_right else C_GREY_SH)
        for cy in (10, 15, 20):
            cv.hline(px0, px0 + 4, cy, C_MORTAR)
            cv.hline(px0, px0 + 3, cy + 1, C_WHITE if not is_right else C_MARBLE_LT)
        # Impost capital band at `y=11`
        cv.hline(px0 - 1 if not is_right else px0, px0 + 5, 11, C_WHITE)

    # 4. Flat classical entablature & parapet coping crown (`x=3..28, y=2..6`) + central bronze stud
    cv.rect(3, 2, 28, 5, C_ALABASTER)
    cv.hline(3, 28, 2, C_WHITE)
    cv.hline(3, 27, 3, C_MARBLE_HI)
    cv.hline(3, 28, 4, C_LIMESTONE)
    for dx in range(4, 27, 3):
        cv.px(dx, 4, C_PL_MID)  # classical dentil rhythm
    cv.hline(3, 28, 5, C_IRON1)
    cv.vline(28, 2, 5, C_IRON1)
    # Subtle bronze bell-cote finial knob (`x=15..16, y=1`)
    cv.hline(15, 16, 1, C_GOLD_HI)
    cv.px(16, 1, C_GOLD)

    # 5. Round-headed stone arch voussoirs (`x=10..21, y=6..11`) keeping center opening airy!
    for y in range(6, 12):
        span = 11 - y  # 5 down to 0
        if span > 0:
            cv.hline(10, 10 + span, y, C_MARBLE_LT if y < 8 else C_STONE_MID)
            cv.hline(21 - span, 21, y, C_GREY_SH if y < 8 else C_IRON1)
            cv.px(10 + span, y, C_IRON1)
            cv.px(21 - span, y, C_WHITE)

    # 6. Wrought-iron bell yoke (`x=10..21, y=11..12`) + gleaming hanging bronze bell (`y=13..22`)
    cv.hline(10, 21, 11, C_IRON0)
    cv.hline(12, 19, 12, C_IRON2)
    cv.rect(14, 10, 17, 12, C_IRON1)
    cv.px(15, 10, C_GOLD_HI)

    # Bell crown & body (`y=13..20`)
    cv.hline(14, 17, 13, C_BRASS)
    cv.rect(13, 14, 18, 17, C_GOLD)
    cv.vline(13, 14, 18, C_GOLD_HI)
    cv.vline(14, 14, 18, C_WHITE)
    cv.vline(17, 14, 18, C_BRASS)
    cv.vline(18, 14, 18, C_BRONZE_SH)
    # Flared bronze sound-bow (`y=18..20, x=11..20`)
    cv.rect(12, 18, 19, 19, C_GOLD)
    cv.px(12, 18, C_GOLD_HI)
    cv.px(19, 18, C_BRONZE_SH)
    cv.hline(11, 20, 20, C_GOLD_HI)
    cv.hline(16, 20, 20, C_BRASS)
    cv.px(20, 20, C_WOOD3)
    cv.hline(12, 19, 21, C_WOOD2)
    # Gleaming bell clapper (`x=15..16, y=21..22`)
    cv.px(15, 21, C_WHITE)
    cv.px(16, 21, C_GOLD)
    cv.px(15, 22, C_GOLD)
    cv.px(16, 22, C_BRONZE_SH)

    return cv.to_overlay_image()


def make_c19_roof_temple_brazier_1x2() -> Image.Image:
    """`c19_roof_temple_brazier_1x2`: classical marble pedestal fire-bowl urn (`1x2`, transparent edges)."""
    cv = PixelCanvas(1, 2)

    # 1. Sacred golden-amber temple flame (`y=2..9, x=4..11`)
    flame_rows = [
        (2, [(7, C_GOLD_HI)]),
        (3, [(7, C_WHITE), (8, C_GOLD)]),
        (4, [(6, C_GOLD_HI), (7, C_WHITE), (8, C_GOLD), (9, C_FLAME_OR)]),
        (5, [(5, C_GOLD), (6, C_GOLD_HI), (7, C_WHITE), (8, C_GOLD_HI), (9, C_FLAME_OR), (10, C_FLAME_RD)]),
        (6, [(5, C_FLAME_OR), (6, C_GOLD), (7, C_WHITE), (8, C_GOLD_HI), (9, C_GOLD), (10, C_FLAME_RD)]),
        (7, [(4, C_FLAME_RD), (5, C_FLAME_OR), (6, C_GOLD_HI), (7, C_WHITE), (8, C_GOLD), (9, C_AMBER), (10, C_FLAME_RD), (11, C_RED_LT)]),
        (8, [(4, C_RED_LT), (5, C_AMBER), (6, C_GOLD), (7, C_GOLD_HI), (8, C_GOLD), (9, C_FLAME_OR), (10, C_RED_MD), (11, C_RED_DK)]),
        (9, [(4, C_WOOD2), (5, C_FLAME_RD), (6, C_AMBER), (7, C_GOLD), (8, C_AMBER), (9, C_FLAME_RD), (10, C_RED_DK), (11, C_IRON0)]),
    ]
    for fy, pts in flame_rows:
        for fx, fc in pts:
            cv.px(fx, fy, fc)

    # 2. Gilded bronze rim & fluted white-marble krater bowl (`y=10..15, x=2..13`)
    cv.hline(3, 12, 10, C_GOLD_HI)
    cv.hline(8, 12, 10, C_GOLD)
    cv.hline(3, 12, 11, C_BRONZE_SH)
    # Classical scroll handles (`x=2` & `x=13`, `y=11..13`)
    cv.vline(2, 11, 13, C_WHITE)
    cv.vline(13, 11, 13, C_GREY_SH)
    # Gadrooned marble bowl (`y=12..15`)
    for y, (x0, x1) in ((12, (3, 12)), (13, (3, 12)), (14, (4, 11)), (15, (5, 10))):
        for x in range(x0, x1 + 1):
            col = C_WHITE if x <= 5 else (C_MARBLE_HI if x <= 7 else (C_LIMESTONE if x <= 9 else C_STONE_MID))
            if x == x1:
                col = C_IRON2
            cv.px(x, y, col)

    # 3. Marble stem & tall square fluted temple pedestal (`y=16..29, x=2..13`)
    cv.hline(6, 9, 16, C_ALABASTER)
    cv.px(6, 16, C_WHITE)
    cv.px(9, 16, C_GREY_SH)
    cv.hline(5, 10, 17, C_WHITE)
    cv.px(10, 17, C_STONE_MID)

    # Pedestal cornice (`y=18..19, x=3..12`)
    cv.hline(3, 12, 18, C_WHITE)
    cv.px(12, 18, C_STONE_LT)
    cv.hline(3, 12, 19, C_MARBLE_B)
    cv.px(12, 19, C_GREY_SH)

    # Dado shaft (`y=20..26, x=4..11`) with gilt sacred sun boss
    cv.rect(4, 20, 11, 26, C_ALABASTER)
    cv.vline(4, 20, 26, C_WHITE)
    cv.vline(5, 20, 26, C_MARBLE_HI)
    cv.vline(10, 20, 26, C_PL_MID)
    cv.vline(11, 20, 26, C_GREY_SH)
    cv.rect(6, 22, 9, 24, C_MARBLE_A)
    cv.px(7, 23, C_GOLD)
    cv.px(8, 23, C_BRASS)

    # Stepped curb base (`y=27..28, x=3..12`) + 1px drop shadow (`y=29`)
    cv.hline(3, 12, 27, C_WHITE)
    cv.px(12, 27, C_STONE_MID)
    cv.hline(3, 12, 28, C_STONE_LT)
    cv.px(12, 28, C_IRON1)
    cv.hline(4, 13, 29, C_IRON0)
    cv.vline(13, 20, 29, C_IRON0)

    return cv.to_overlay_image()


def make_c19_roof_civic_clock_2x2() -> Image.Image:
    """`c19_roof_civic_clock_2x2`: sleek flat-parapet rooftop clock-dormer box with gilded dial (`2x2`)."""
    cv = PixelCanvas(2, 2)

    # 1. Rooftop cast shadow strictly on the roof deck curb (`x=3..29, y=29` + `x=29, y=26..29`)
    cv.hline(3, 29, 29, C_IRON0)
    cv.vline(29, 26, 29, C_IRON0)

    # 2. Molded stone roof-flashing curb (`x=3..28, y=26..28`)
    cv.rect(3, 26, 28, 28, C_LIMESTONE)
    cv.hline(3, 28, 26, C_WHITE)
    cv.hline(3, 27, 27, C_MARBLE_LT)
    cv.hline(3, 28, 28, C_IRON2)

    # 3. Sleek flat-topped copper-slate & marble cornice cap (`x=2..29, y=3..7`)
    cv.hline(4, 5, 2, C_GOLD_HI)
    cv.hline(26, 27, 2, C_GOLD)
    cv.rect(2, 3, 29, 4, C_PATINA_MD)
    cv.hline(2, 28, 3, C_STONE_LT)
    cv.hline(20, 29, 4, C_PATINA_DK)
    cv.vline(29, 3, 6, C_IRON0)
    # Classical white-marble cornice fascia (`y=5..6`) + deep soffit shadow (`y=7`)
    cv.hline(2, 28, 5, C_WHITE)
    cv.hline(3, 28, 6, C_ALABASTER)
    for dx in range(4, 27, 3):
        cv.px(dx, 6, C_STONE_MID)
    cv.hline(3, 28, 7, C_IRON0)

    # 4. Dressed ashlar & marble monitor box (`x=3..28, y=8..25`) with corner pilasters
    cv.rect(3, 8, 28, 25, C_ALABASTER)
    # Left sunlit pilaster (`x=3..6`)
    cv.vline(3, 8, 25, C_IRON2)
    cv.vline(4, 8, 25, C_WHITE)
    cv.vline(5, 8, 25, C_MARBLE_HI)
    cv.vline(6, 8, 25, C_PL_MID)
    # Right shaded pilaster (`x=25..28`)
    cv.vline(25, 8, 25, C_WHITE)
    cv.vline(26, 8, 25, C_STONE_LT)
    cv.vline(27, 8, 25, C_GREY_SH)
    cv.vline(28, 8, 25, C_IRON1)
    # Subtle spandrel shadow around circular dial
    cv.rect(7, 8, 24, 25, C_LIMESTONE)

    # 5. Circular gilded bezel + enamel ivory clock dial (`cx=15.5, cy=16.5`, radius 8.2)
    cx, cy = 15.5, 16.5
    for y in range(8, 26):
        for x in range(7, 25):
            dx, dy = x - cx, y - cy
            dist = math.hypot(dx, dy)
            lit = (dx + dy) <= 0.5
            if 7.3 <= dist <= 8.6:
                cv.px(x, y, C_IRON0 if (dx > 1 and dy > 1) else (C_GOLD_HI if (dx < -1 and dy < -1) else (C_GOLD if lit else C_BRONZE_SH)))
            elif 6.2 <= dist < 7.3:
                cv.px(x, y, C_GOLD if lit else C_BRASS)
            elif dist < 6.2:
                cv.px(x, y, C_WHITE if (dx < -1 and dy < -1) else (C_MARBLE_HI if dist < 4.8 else C_LIMESTONE))

    # Cardinal Roman hour ticks (XII, III, VI, IX) & 10:10 civic hands
    cv.vline(15, 11, 12, C_NAVY0)
    cv.vline(16, 21, 22, C_NAVY0)
    cv.hline(10, 11, 16, C_NAVY0)
    cv.hline(20, 21, 17, C_NAVY0)
    # Hands (10:10)
    for hx, hy in ((14, 16), (13, 15), (12, 14), (17, 16), (18, 15), (19, 14), (19, 13)):
        cv.px(hx, hy, C_NAVY0)
    cv.rect(15, 16, 16, 17, C_GOLD)
    cv.px(15, 16, C_GOLD_HI)

    return cv.to_overlay_image()


def make_c19_sign_scales_law_1x1() -> Image.Image:
    """`c19_sign_scales_law_1x1`: hanging courthouse golden scales of justice sign (`1x1`)."""
    cv = PixelCanvas(1, 1)

    # Forged iron bracket (`y=1..2, x=1..14`) + chains
    cv.vline(1, 1, 5, C_IRON0)
    cv.hline(1, 14, 1, C_IRON0)
    cv.hline(2, 12, 2, C_IRON2)
    cv.px(14, 2, C_GOLD)
    cv.px(5, 3, C_IRON1)
    cv.px(11, 3, C_IRON1)

    # Royal indigo law shield (`x=3..13, y=4..14`) with burnished gold rim
    cv.rect(3, 4, 13, 13, C_GOLD)
    cv.hline(3, 12, 4, C_GOLD_HI)
    cv.vline(3, 4, 12, C_GOLD_HI)
    cv.vline(13, 4, 13, C_BRONZE_SH)
    cv.hline(4, 12, 14, C_WOOD3)
    cv.rect(4, 5, 12, 13, C_INDIGO_DK)
    cv.rect(4, 5, 11, 12, C_INDIGO_MD)

    # Crisp symmetric Golden Scales of Justice
    cv.vline(8, 5, 12, C_GOLD_HI)  # central pillar + sword hilt of justice
    cv.hline(6, 10, 12, C_GOLD)    # stepped pedestal base
    cv.hline(4, 12, 6, C_WHITE)    # top balance beam
    cv.px(4, 6, C_GOLD_HI)
    cv.px(12, 6, C_GOLD)
    # Left & right scale cords and golden pans
    cv.vline(5, 7, 9, C_BRASS)
    cv.vline(11, 7, 9, C_BRASS)
    cv.hline(4, 6, 10, C_GOLD_HI)
    cv.px(5, 11, C_GOLD)
    cv.hline(10, 12, 10, C_GOLD_HI)
    cv.px(11, 11, C_GOLD)

    cv.vline(14, 5, 13, C_IRON0)
    return cv.to_overlay_image()


def make_c19_sign_hearth_cross_1x1() -> Image.Image:
    """`c19_sign_hearth_cross_1x1`: hanging hospice/sanctuary lantern-cross sign (`1x1`)."""
    cv = PixelCanvas(1, 1)

    # Forged iron bracket (`y=1..2, x=1..14`) + suspension ring
    cv.vline(1, 1, 5, C_IRON0)
    cv.hline(1, 14, 1, C_IRON0)
    cv.hline(2, 12, 2, C_IRON2)
    cv.px(14, 2, C_GOLD_HI)
    cv.px(8, 3, C_IRON1)

    # Sage-emerald & ivory sanctuary lantern plaque (`x=3..13, y=4..14`)
    cv.rect(3, 4, 13, 13, C_BRASS)
    cv.hline(3, 12, 4, C_GOLD_HI)
    cv.vline(3, 4, 12, C_GOLD)
    cv.vline(13, 5, 13, C_WOOD3)
    cv.hline(4, 12, 14, C_WOOD3)

    cv.rect(4, 5, 12, 13, C_GRN0)
    cv.rect(5, 6, 11, 12, C_WHITE)
    cv.rect(6, 7, 10, 11, C_MARBLE_HI)

    # Warm crimson & gold Sanctuary Cross + glowing hearth center
    cv.vline(8, 6, 12, C_CRIMSON)
    cv.hline(5, 11, 9, C_CRIMSON)
    cv.rect(7, 8, 9, 10, C_GOLD)
    cv.px(8, 9, C_WHITE)
    # Corner herbal leaves
    cv.px(5, 6, C_GRN2)
    cv.px(11, 6, C_GRN1)
    cv.px(5, 12, C_GRN1)
    cv.px(11, 12, C_GRN0)

    cv.vline(14, 5, 13, C_IRON0)
    return cv.to_overlay_image()


def make_c19_parapet_marble_n() -> Image.Image:
    """`c19_parapet_marble_n` (`1x1`): crisp classical white marble flat-roof north parapet coping rail."""
    cv = PixelCanvas(1, 1)
    # y=0..5: transparent sky matching `rd_parapet_north_*`
    # y=6..8: sculpted white-alabaster classical coping cap
    cv.hline(0, 15, 6, C_STONE_LT)
    cv.hline(0, 15, 7, C_WHITE)
    cv.hline(0, 15, 8, C_MARBLE_HI)
    cv.px(0, 7, C_WHITE)
    cv.px(15, 7, C_ALABASTER)
    cv.px(15, 8, C_PL_MID)

    # y=9: crisp under-coping fillet shadow
    cv.hline(0, 15, 9, C_PL_MID)

    # y=10..13: classical recessed marble balustrade / metope panels (two 8px bays)
    cv.rect(0, 10, 15, 13, C_MARBLE_B)
    for bx in (0, 8):
        cv.vline(bx, 10, 13, C_WHITE)
        cv.vline(bx + 1, 10, 13, C_ALABASTER)
        cv.rect(bx + 2, 10, bx + 6, 13, C_MARBLE_A)
        cv.hline(bx + 2, bx + 6, 10, C_PL_WARM)
        cv.px(bx + 4, 11, C_GOLD_HI)  # subtle classical gilt metope boss
        cv.vline(bx + 7, 10, 13, C_PL_MID)

    # y=14..15: inner marble roof curb meeting flat slab
    cv.hline(0, 15, 14, C_ALABASTER)
    cv.hline(0, 15, 15, C_STONE_MID)
    return cv.to_overlay_image()


def make_c19_parapet_marble_s() -> Image.Image:
    """`c19_parapet_marble_s` (`1x1`): crisp classical white marble flat-roof south parapet coping rail."""
    cv = PixelCanvas(1, 1)
    # y=0..6: transparent so roof deck slab shows cleanly behind south parapet!
    # y=7..9: inner curb line + gleaming white-marble top coping
    cv.hline(0, 15, 7, C_SLATE_LT)
    cv.hline(0, 15, 8, C_WHITE)
    cv.hline(0, 15, 9, C_MARBLE_HI)
    cv.px(15, 8, C_ALABASTER)
    cv.px(15, 9, C_PL_MID)

    # y=10..13: sculpted classical triglyph & baluster frieze
    cv.rect(0, 10, 15, 13, C_MARBLE_A)
    cv.hline(0, 15, 10, C_PL_WARM)
    for tx in (0, 4, 8, 12):
        cv.vline(tx, 10, 13, C_WHITE)
        cv.vline(tx + 1, 10, 13, C_ALABASTER)
        cv.vline(tx + 3, 11, 13, C_PL_MID)
    cv.px(2, 12, C_GOLD_HI)
    cv.px(10, 12, C_GOLD_HI)

    # y=14..15: lower marble bed-molding + crisp dark drip shadow onto facade below
    cv.hline(0, 15, 14, C_ALABASTER)
    cv.px(15, 14, C_GREY_SH)
    cv.hline(0, 15, 15, C_IRON1)
    return cv.to_overlay_image()


def make_c19_slab_marble_coffer_1x1() -> Image.Image:
    """`c19_slab_marble_coffer_1x1` (`1x1`): opaque gleaming white-ivory classical marble roof slab."""
    cv = PixelCanvas(1, 1)
    cv.rect(0, 0, 15, 7, C_ALABASTER)
    cv.rect(0, 8, 15, 15, C_MARBLE_HI)
    # Staggered classical travertine/marble ashlar blocks with luminous bevels
    cv.rect(1, 1, 7, 6, C_MARBLE_HI)
    cv.rect(9, 1, 15, 6, C_MARBLE_LT)
    cv.rect(0, 9, 3, 14, C_MARBLE_B)
    cv.rect(5, 9, 14, 14, C_ALABASTER)
    cv.hline(0, 15, 0, C_WHITE)
    cv.hline(0, 15, 7, C_PL_WARM)
    cv.hline(0, 15, 8, C_WHITE)
    cv.hline(0, 15, 15, C_PL_WARM)
    cv.vline(8, 0, 7, C_PL_WARM)
    cv.vline(9, 1, 6, C_WHITE)
    cv.vline(4, 8, 15, C_PL_WARM)
    cv.vline(5, 9, 14, C_WHITE)
    return cv.to_opaque_image()


def author_c19_parts() -> list[Path]:
    """Author & verify all 8 `c19_*` civic & sacred flat-roof parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    for stale in PARTS_DIR.glob("*.png"):
        stale.unlink()

    specs: list[tuple[str, Image.Image, bool]] = [
        ("c19_roof_bell_arch_2x2.png", make_c19_roof_bell_arch_2x2(), False),
        ("c19_roof_temple_brazier_1x2.png", make_c19_roof_temple_brazier_1x2(), False),
        ("c19_roof_civic_clock_2x2.png", make_c19_roof_civic_clock_2x2(), False),
        ("c19_sign_scales_law_1x1.png", make_c19_sign_scales_law_1x1(), False),
        ("c19_sign_hearth_cross_1x1.png", make_c19_sign_hearth_cross_1x1(), False),
        ("c19_parapet_marble_n.png", make_c19_parapet_marble_n(), False),
        ("c19_parapet_marble_s.png", make_c19_parapet_marble_s(), False),
        ("c19_slab_marble_coffer_1x1.png", make_c19_slab_marble_coffer_1x1(), True),
    ]
    saved: list[Path] = []
    for fname, im, chk_dark in specs:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=chk_dark))
    return saved


# =============================================================================
# PART B — FLAT-ROOF DECK & EAVE HELPERS + 10 DIVERSE CIVIC/SACRED MONUMENTS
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
    """Stamp a classical white-marble parapet flat roof using `c19_parapet_marble_n` & `c19_parapet_marble_s`."""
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
    """Stamp a 1-tile blue-slate eave skirt across `x0 .. x0+w-1`."""
    end_mid = x0 + w - 1 if right_cap else x0 + w
    out = [
        {"part": "c11_slate_eave_mA" if (cx - x0) % 2 == 0 else "c11_slate_eave_mB", "x": cx, "y": y}
        for cx in range(x0, end_mid)
    ]
    if right_cap:
        out.append({"part": "c11_slate_eave_r", "x": x0 + w - 1, "y": y})
    return out


def _terracotta_eave_span(x0: int, y: int, w: int, *, right_cap: bool = True) -> list[dict[str, Any]]:
    """Stamp a 1-tile sunlit terracotta eave skirt across `x0 .. x0+w-1`."""
    end_mid = x0 + w - 1 if right_cap else x0 + w
    out = [
        {"part": "rd_skirt_eave_mA" if (cx - x0) % 2 == 0 else "rd_skirt_eave_mB", "x": cx, "y": y}
        for cx in range(x0, end_mid)
    ]
    if right_cap:
        out.append({"part": "rd_skirt_eave_r", "x": x0 + w - 1, "y": y})
    return out


def build_10_civic_sacred_flatroof_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    marble_slabs = ["c19_slab_marble_coffer_1x1", "c11_slab_stone_a"]
    stone_slabs = ["c11_slab_stone_a", "c11_slab_stone_b"]
    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]
    copper_slabs = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    timber_slabs = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]

    # =========================================================================
    # 1. `c19_colonnade_flat_sanctuary` — 열주 평지붕 고전 신전·성소 (12x9, large)
    #    Recessed 12w White-Marble Sanctuary Cella (x=0..11, y=1..7, baseline y=7)
    #    + Corner Sacred Fire-Urns + Central Bell-Cote Arch
    #    + Forward (+1 tile south, baseline y=8) 6w Classical Peristyle Colonnade Portico (x=3..8, y=3..8)!
    # =========================================================================
    st_01: list[dict[str, Any]] = [
        # Recessed 12w White-Marble Cella (`x=0..11, y=1..7`, baseline `y=7` = 1 tile north!)
        *_marble_parapet_deck(0, 1, 12, 3, marble_slabs),
        # Sacred corner fire-urns + central bronze sanctuary bell-cote arch!
        {"part": "c19_roof_temple_brazier_1x2", "x": 1, "y": 0},
        {"part": "c19_roof_bell_arch_2x2", "x": 5, "y": 0},
        {"part": "c19_roof_temple_brazier_1x2", "x": 10, "y": 0},
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 12,
            "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 12,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        # Stained sanctuary lancets on outer cella wings + vertical AO seams flanking forward portico!
        {"part": "rs_win_stained_lancet", "x": 1, "y": 6},
        {"part": "rs_win_stained_lancet", "x": 9, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},

        # Dark backing at `x=3, 8, y=7` so 2px quoin inset on forward portico shows crisp shadow!
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 6},
        {"part": "bg_wall_slate1f_mA", "x": 8, "y": 6},

        # Forward-Projecting (+1 tile SOUTH! `x=3..8, y=3..8`, baseline `y=8`) Classical Colonnade Portico
        *_marble_parapet_deck(3, 3, 6, 2, marble_slabs),
        {
            "macro": "band_span",
            "x": 3, "y": 6, "w": 6,
            "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        {
            "macro": "wall_span",
            "x": 3, "y": 7, "w": 6,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        # Freestanding classical portico columns (`x=3, 4, 7, 8`) framing central sanctuary arch (`x=5..6`)!
        {"part": "ge_portico_col_1x2", "x": 3, "y": 7},
        {"part": "ge_portico_col_1x2", "x": 4, "y": 7},
        {"part": "cavity_arch_2x2", "x": 5, "y": 7},
        {"part": "ge_portico_col_1x2", "x": 7, "y": 7},
        {"part": "ge_portico_col_1x2", "x": 8, "y": 7},
    ]
    buildings.append({
        "id": "c19_colonnade_flat_sanctuary",
        "name": "열주 평지붕 고전 신전·성소",
        "enName": "Classical Colonnade Flat-Roof Sanctuary",
        "description": "순백 대리석 평지붕과 고전 엔타블러처 위에 청동 종루 아치와 성화 화로 단지가 솟아 있고, 전면으로 1칸 돌출한 사주(四柱) 열주 포티코가 성스러운 공간감을 자아내는 고전 신전·성소.",
        "cat": "town",
        "interior": ["chapel"],
        "tags": [
            *COMMON_FLATROOF_TAGS,
            "신전", "성소", "예배당", "교회", "열주", "백대리석", "성화대", "종루",
            "sanctuary", "temple", "chapel", "colonnade", "sacred", "marble",
        ],
        "width": 12,
        "height": 9,
        "stamps": st_01,
        "doorEvents": [{
            "x": 5, "y": 7, "w": 2, "h": 2,
            "cavity": "cavity_arch_2x2",
            "doorClosed": "door_arch_iron_f0",
            "doorStrip": "door_arch_iron_strip",
        }],
    })

    # =========================================================================
    # 2. `c19_ziggurat_courthouse` — 3단 계단 평지붕 대법원·재판소 (14x11, xlarge)
    #    TRUE 3-TIER PURE STEPPED ZIGGURAT (ZERO pitched gables!):
    #      - Tier 1 Outer Archives (`x=0..1` & `x=12..13`, baseline `y=8`)
    #      - Tier 2 Appellate Gallery (`x=2..11`, baseline `y=9`, +1 tile south!)
    #      - Forward Entrance Portico (`x=4..9`, baseline `y=10`, +2 tiles south!)
    #      - Tier 3 Central Supreme Chamber (`x=4..9, y=0..5`) + Civic Clock!
    # =========================================================================
    st_02: list[dict[str, Any]] = [
        # --- Tier 1 Outer Recessed 1F Record Wings (`x=0..1` & `x=12..13`, `y=4..8`, baseline `y=8`) ---
        *_stone_parapet_deck(0, 4, 3, 1, slate_slabs, east_parapet=False),
        *_slate_eave_span(0, 6, 3, right_cap=False),
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 3,
            "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_m",
        },
        {"part": "tw_win_arrow_slit_1w", "x": 0, "y": 7},

        *_stone_parapet_deck(11, 4, 3, 1, slate_slabs, west_parapet=False),
        *_slate_eave_span(11, 6, 3, right_cap=True),
        {
            "macro": "wall_span",
            "x": 11, "y": 7, "w": 3,
            "left": "ge_wall_plinth_m", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r",
        },
        {"part": "tw_win_arrow_slit_1w", "x": 13, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 1, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 12, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 12, "y": 7},

        # --- Tier 2 Middle 10w Appellate Chambers (`x=2..11, y=2..9`, baseline `y=9`) ---
        *_stone_parapet_deck(2, 2, 10, 2, slate_slabs),
        *_slate_eave_span(2, 5, 10, right_cap=True),
        {
            "macro": "wall_span",
            "x": 2, "y": 6, "w": 10,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"],
            "right": "ge_wall_stone_r",
        },
        {"part": "sl_win_lancet_pair_2w", "x": 2, "y": 6},
        {"part": "sl_win_lancet_pair_2w", "x": 10, "y": 6},
        {
            "macro": "wall_span",
            "x": 2, "y": 8, "w": 10,
            "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r",
        },
        {"part": "sl_win_ashlar_lit_2w", "x": 2, "y": 8},
        {"part": "sl_win_ashlar_lit_2w", "x": 10, "y": 8},

        # --- Tier 3 Supreme Tribunal Crown (`x=4..9, y=0..5`) + Rooftop Civic Clock! ---
        *_stone_parapet_deck(4, 0, 6, 2, slate_slabs),
        {"part": "c19_roof_civic_clock_2x2", "x": 6, "y": 0},
        *_slate_eave_span(4, 3, 6, right_cap=True),
        {
            "macro": "wall_span",
            "x": 4, "y": 4, "w": 6,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"],
            "right": "ge_wall_stone_r",
        },
        {"part": "tc2_banner_crest_alt_1x2", "x": 4, "y": 4},
        {"part": "cg_win_civic_council_2w", "x": 6, "y": 4},
        {"part": "tc2_banner_crest_alt_1x2", "x": 9, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 3},

        # --- Forward-Projecting (+1 tile SOUTH! `x=4..9, y=6..10`, baseline `y=10`) Courthouse Vestibule ---
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 8},
        *_stone_parapet_deck(4, 6, 6, 1, slate_slabs),
        *_slate_eave_span(4, 8, 6, right_cap=True),
        {
            "macro": "wall_span",
            "x": 4, "y": 9, "w": 6,
            "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r",
        },
        {"part": "c07_addon_marble_urns_1x2", "x": 4, "y": 9},
        {"part": "c19_sign_scales_law_1x1", "x": 5, "y": 9},
        {"part": "cavity_arch_2x2", "x": 6, "y": 9},
        {"part": "c19_sign_scales_law_1x1", "x": 8, "y": 9},
        {"part": "c07_addon_marble_urns_1x2", "x": 9, "y": 9},
    ]
    buildings.append({
        "id": "c19_ziggurat_courthouse",
        "name": "3단 계단 평지붕 대법원·재판소",
        "enName": "Three-Tier Ziggurat Flat-Roof Courthouse",
        "description": "경사 박공을 완전히 배제한 3단 지구라트형 다듬돌·슬레이트 평지붕 매스가 좌우·전후 계단식 단차를 이루며, 정상부 평지붕 시계탑과 정문 천칭 법원 현판이 엄숙한 권위를 드러내는 대법원·재판소.",
        "cat": "town",
        "interior": ["great_hall", "waiting_room"],
        "tags": [
            *COMMON_FLATROOF_TAGS,
            "관청", "대법원", "재판소", "법원", "심판소", "지구라트", "3단평지붕", "천칭",
            "courthouse", "tribunal", "justice", "civic", "ziggurat", "three-tier",
        ],
        "width": 14,
        "height": 11,
        "stamps": st_02,
        "doorEvents": [{
            "x": 6, "y": 9, "w": 2, "h": 2,
            "cavity": "cavity_arch_2x2",
            "doorClosed": "door_arch_iron_f0",
            "doorStrip": "door_arch_iron_strip",
        }],
    })

    # =========================================================================
    # 3. `c19_marble_vault_treasury` — 평지붕 백대리석 국고·금고은행 (12x9, large)
    #    Forward Left Heavy Marble & Copper-Patina Bullion Vault (x=0..7, y=1..8, baseline y=8)
    #    + Recessed Right Armored Counting Annex (x=8..11, y=3..7, baseline y=7 = 1 tile north!)
    # =========================================================================
    st_03: list[dict[str, Any]] = [
        # Dark masonry backing at `x=7, y=4..7` so right quoin inset of forward vault casts crisp shadow!
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 6},

        # --- Recessed Right Armored Counting Annex (`x=8..11, y=3..7`, baseline `y=7` = 1 tile north!) ---
        *_marble_parapet_deck(8, 3, 4, 1, copper_slabs, west_parapet=False),
        {
            "macro": "band_span",
            "x": 8, "y": 5, "w": 4,
            "left": "rm_band_m", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        {
            "macro": "wall_span",
            "x": 8, "y": 6, "w": 4,
            "left": "rm_wall_rustic1f_mA", "mids": ["rm_wall_rustic1f_mB"], "right": "rm_wall_rustic1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
        {"part": "c09_win_prison_bars_2w", "x": 9, "y": 6},

        # --- Forward Left Heavy Marble & Oxidized-Copper Bullion Treasury (`x=0..7, y=1..8`, baseline `y=8`) ---
        *_marble_parapet_deck(0, 1, 8, 2, copper_slabs),
        {"part": "c19_roof_temple_brazier_1x2", "x": 1, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 3, "y": 2},
        {"part": "c19_roof_temple_brazier_1x2", "x": 6, "y": 0},
        # 2F Noble Ivory Marble Frieze Story (`y=4..5`)
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 8,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rm_win_pediment_day_2w", "x": 1, "y": 4},
        {"part": "c09_banner_shield_1x2", "x": 3, "y": 4},
        {"part": "c09_banner_shield_1x2", "x": 4, "y": 4},
        {"part": "rm_win_pediment_day_2w", "x": 5, "y": 4},
        # Gilded Classical Marble Band (`y=6`)
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 8,
            "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        # 1F Heavy Rusticated Vault Base (`y=7..8`) with Iron-Barred Vault Windows & Bank Coin Sign!
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 8,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c07_addon_marble_urns_1x2", "x": 0, "y": 7},
        {"part": "c09_win_prison_bars_2w", "x": 1, "y": 7},
        {"part": "c07_sign_bank_coins_1x1", "x": 3, "y": 7},
        {"part": "cavity_arch_2x2", "x": 4, "y": 7},
        {"part": "c09_win_prison_bars_1w", "x": 6, "y": 7},
        {"part": "c07_addon_marble_urns_1x2", "x": 7, "y": 7},
    ]
    buildings.append({
        "id": "c19_marble_vault_treasury",
        "name": "평지붕 백대리석 국고·금고은행",
        "enName": "Flat-Roof White Marble Treasury & Bank Vault",
        "description": "청록 동판 평지붕과 백대리석 난간·중후한 러스티케이션 금고 석벽으로 지어진 전면 국고 본관과 쇠창살 금고창이 박힌 후퇴 정산 별관이 맞물린 난공불락의 금고은행.",
        "cat": "town",
        "interior": ["waiting_room", "great_hall"],
        "tags": [
            *COMMON_FLATROOF_TAGS,
            "은행", "국고", "금고", "금고은행", "재무성", "환전소", "백대리석", "쇠창살",
            "bank", "treasury", "vault", "mint", "civic", "marble",
        ],
        "width": 12,
        "height": 9,
        "stamps": st_03,
        "doorEvents": [{
            "x": 4, "y": 7, "w": 2, "h": 2,
            "cavity": "cavity_arch_2x2",
            "doorClosed": "door_arch_iron_f0",
            "doorStrip": "door_arch_iron_strip",
        }],
    })

    # =========================================================================
    # 4. `c19_guildhall_bell_annex` — 평지붕 모험가 길드·종루별관 (13x10, large)
    #    #026 Flagship Kinship: Forward Left 9w Clean Timber-Deck Flat-Roof Guild Hall
    #    (`x=0..8, y=2..9`, baseline `y=9`) + Recessed Right 4w Taller Pitched Terracotta
    #    Bell-Gable Annex (`x=9..12, y=0..8`, baseline `y=8` = 1 tile north!)
    # =========================================================================
    st_04: list[dict[str, Any]] = [
        # --- Recessed Right 4w Taller Pitched Bell-Gable Annex (`x=9..12, y=0..8`, baseline `y=8`) ---
        {"part": "nr_gable_cap_terra_4w", "x": 9, "y": 1},
        {"part": "nr_gable_front_terra_4w", "x": 9, "y": 3},
        {"part": "c19_roof_bell_arch_2x2", "x": 10, "y": 0},
        {
            "macro": "band_span",
            "x": 8, "y": 6, "w": 5,
            "left": "tc2_frieze_brick_mA",
            "mids": ["tc2_frieze_brick_mB", "tc2_frieze_brick_mA"],
            "right": "tc2_frieze_brick_r",
        },
        {
            "macro": "wall_span",
            "x": 8, "y": 7, "w": 5,
            "left": "tc2_wall_brick1f_mA",
            "mids": ["tc2_wall_brick1f_mB", "tc2_wall_brick1f_mA"],
            "right": "tc2_wall_brick1f_r",
        },
        {"part": "lf_ao_wing_seam_1x3", "x": 9, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 7},
        {"part": "c07_addon_notice_board_2x1", "x": 10, "y": 7},
        {"part": "tc2_banner_guild_1x2", "x": 12, "y": 6},

        # --- Forward Left 9w Clean Flat-Roof Brick & Timber Adventurer Guild Hall (`x=0..8, y=2..9`, baseline `y=9`) ---
        *_stone_parapet_deck(0, 2, 9, 3, timber_slabs),
        {"part": "bg_chimney_2x2", "x": 1, "y": 1},
        {"part": "c11_roof_skylight_2x1", "x": 4, "y": 3},
        {"part": "c11_roof_hatch_1x1", "x": 7, "y": 4},
        *_terracotta_eave_span(0, 6, 9, right_cap=True),
        {
            "macro": "band_span",
            "x": 0, "y": 7, "w": 9,
            "left": "tc2_frieze_brick_l",
            "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB"],
            "right": "tc2_frieze_brick_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 9,
            "left": "tc2_wall_brick1f_l",
            "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"],
            "right": "tc2_wall_brick1f_r",
        },
        {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 8},
        {"part": "c07_sign_guild_crest_1x1", "x": 3, "y": 8},
        {"part": "cavity_double_2x2", "x": 4, "y": 8},
        {"part": "c07_addon_notice_board_2x1", "x": 6, "y": 8},
        {"part": "addon_lantern_lit", "x": 8, "y": 8},
    ]
    buildings.append({
        "id": "c19_guildhall_bell_annex",
        "name": "평지붕 모험가 길드·종루별관",
        "enName": "Flat-Roof Adventurer Guild Hall & Bell Annex",
        "description": "참나무 널판 평지붕과 테라코타 처마를 얹은 활기찬 적벽돌 모험가 길드 본관 뒤로, 의뢰 소집용 청동 종루를 인 박공 반목조 별관이 1칸 단차로 결합된 길드 회관.",
        "cat": "town",
        "interior": ["great_hall", "waiting_room"],
        "tags": [
            *COMMON_FLATROOF_TAGS,
            "길드", "모험가길드", "용병길드", "길드회관", "의뢰소", "종루별관", "게시판",
            "guild", "adventurer-guild", "guildhall", "quest-board", "bell-annex",
        ],
        "width": 13,
        "height": 10,
        "stamps": st_04,
        "doorEvents": [{
            "x": 4, "y": 8, "w": 2, "h": 2,
            "cavity": "cavity_double_2x2",
            "doorClosed": "door_tavern_double_f0",
            "doorStrip": "door_tavern_double_strip",
        }],
    })

    # =========================================================================
    # 5. `c19_brick_firewatch_station` — 적벽돌 평지붕 소방·경종서 (10x10, large)
    #    Recessed Left 6w Brick Flat-Roof Engine House (`x=0..5, y=3..8`, baseline `y=8`)
    #    with Twin Double Carriage Doors + **+1 Tile FORWARD** Offset 4w Tall Flat-Roof
    #    Brick Bell-Cote Watchtower (`x=6..9, y=0..9`, baseline `y=9`!)
    # =========================================================================
    st_05: list[dict[str, Any]] = [
        # --- Recessed Left 6w Flat-Roof Engine & Hose Carriage Bay (`x=0..5, y=3..8`, baseline `y=8`) ---
        *_stone_parapet_deck(0, 3, 6, 2, slate_slabs, east_parapet=False),
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 4},
        {"part": "c11_roof_hatch_1x1", "x": 4, "y": 4},
        *_slate_eave_span(0, 6, 6, right_cap=False),
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 6,
            "left": "cf_wall_crimson_l",
            "mids": ["cf_wall_crimson_mA", "cf_wall_crimson_mB"],
            "right": "cf_wall_crimson_mA",
        },
        # Twin side-by-side double carriage bays (left bay static closed + right bay active entrance!)
        {"part": "addon_lantern_lit", "x": 0, "y": 7},
        {"part": "cavity_double_2x2", "x": 1, "y": 7},
        {"part": "door_tavern_double_f0", "x": 1, "y": 7},
        {"part": "cavity_double_2x2", "x": 3, "y": 7},
        # Deep vertical AO cast shadow along `x=5` cast by the +1-tile forward watchtower!
        {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 3},
        {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 6},

        # --- +1 Tile FORWARD Protruding 4w Tall Flat-Roof Firewatch Bell-Tower (`x=6..9, y=0..9`, baseline `y=9`) ---
        *_stone_parapet_deck(6, 1, 4, 1, slate_slabs),
        {"part": "c19_roof_bell_arch_2x2", "x": 7, "y": 0},
        *_slate_eave_span(6, 3, 4, right_cap=True),
        # 3F Watch Gallery (`y=4..5`)
        {
            "macro": "wall_span",
            "x": 6, "y": 4, "w": 4,
            "left": "cf_wall_crimson_l", "mids": ["cf_wall_crimson_mA"], "right": "cf_wall_crimson_r",
        },
        {"part": "bg_win_arch_lit_2w", "x": 7, "y": 4},
        # 2F Bell-Ringer Shaft (`y=6..7`)
        {
            "macro": "wall_span",
            "x": 6, "y": 6, "w": 4,
            "left": "cf_wall_crimson_l", "mids": ["cf_wall_crimson_mB"], "right": "cf_wall_crimson_r",
        },
        {"part": "c09_sign_guard_crest_1x1", "x": 6, "y": 6},
        {"part": "tw_win_arrow_slit_1w", "x": 7, "y": 6},
        {"part": "tw_win_arrow_slit_1w", "x": 8, "y": 6},
        # 1F Basalt-Plinth Watchtower Base (`y=8..9`, ground baseline `y=9`!)
        {
            "macro": "wall_span",
            "x": 6, "y": 8, "w": 4,
            "left": "cf_wall_crimson_pl", "mids": ["cf_wall_crimson_pmA"], "right": "cf_wall_crimson_pr",
        },
        {"part": "addon_lantern_lit", "x": 6, "y": 8},
        {"part": "c09_addon_brazier_2x1", "x": 7, "y": 8},
    ]
    buildings.append({
        "id": "c19_brick_firewatch_station",
        "name": "적벽돌 평지붕 소방·경종서",
        "enName": "Offset-Tower Brick Flat-Roof Firewatch Station",
        "description": "쌍둥이 마차 차고문을 갖춘 평지붕 적벽돌 소방차고 우측 앞으로, 청동 경종 아치와 야간 화톳불을 갖춘 3층 평지붕 화제 감시탑이 1칸 남쪽으로 전진 돌출한 소방·경종서.",
        "cat": "town",
        "interior": ["waiting_room", "guard_room"],
        "tags": [
            *COMMON_FLATROOF_TAGS,
            "관청", "소방서", "경종서", "자경단", "화재감시탑", "전방돌출탑", "적벽돌", "경종",
            "firewatch", "fire-station", "watchtower", "bell-tower", "civic", "brick",
        ],
        "width": 10,
        "height": 10,
        "stamps": st_05,
        "doorEvents": [{
            "x": 3, "y": 7, "w": 2, "h": 2,
            "cavity": "cavity_double_2x2",
            "doorClosed": "door_tavern_double_f0",
            "doorStrip": "door_tavern_double_strip",
        }],
    })

    # =========================================================================
    # 6. `c19_tplan_magistrate_office` — T자 평지붕 치안·행정관청 (14x9, large)
    #    Symmetric T-Shaped Pure Flat Slate Roofs:
    #      - Recessed Left & Right 1F Registry Wings (`x=0..3` & `x=10..13`, baseline `y=7`)
    #      - Forward-Projecting (+1 tile south! `x=4..9`, baseline `y=8`) 2-Story Clock-Parapet Hall!
    # =========================================================================
    st_06: list[dict[str, Any]] = [
        # --- Recessed Left 1F Edict Wing (`x=0..3, y=2..7`, baseline `y=7`) ---
        *_stone_parapet_deck(0, 2, 5, 2, slate_slabs, east_parapet=False),
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 3},
        *_slate_eave_span(0, 5, 5, right_cap=False),
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 5,
            "left": "dw_wall_plaster1f_l",
            "mids": ["dw_wall_plaster1f_mA", "dw_wall_plaster1f_mB"],
            "right": "dw_wall_plaster1f_mA",
        },
        {"part": "c07_addon_notice_board_2x1", "x": 0, "y": 6},
        {"part": "tc_win_casement_lit_1w", "x": 2, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},

        # --- Recessed Right 1F Tax & Registry Wing (`x=10..13, y=2..7`, baseline `y=7`) ---
        *_stone_parapet_deck(9, 2, 5, 2, slate_slabs, west_parapet=False),
        {"part": "c11_roof_skylight_2x1", "x": 11, "y": 3},
        *_slate_eave_span(9, 5, 5, right_cap=True),
        {
            "macro": "wall_span",
            "x": 9, "y": 6, "w": 5,
            "left": "dw_wall_plaster1f_mB",
            "mids": ["dw_wall_plaster1f_mA", "dw_wall_plaster1f_mB"],
            "right": "dw_wall_plaster1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 6},
        {"part": "tc_win_casement_lit_1w", "x": 11, "y": 6},
        {"part": "c07_addon_notice_board_2x1", "x": 12, "y": 6},

        # --- Forward-Projecting (+1 tile SOUTH! `x=4..9, y=0..8`, baseline `y=8`) 2F Magistrate Clock Pavilion ---
        *_stone_parapet_deck(4, 1, 6, 2, slate_slabs),
        {"part": "c19_roof_civic_clock_2x2", "x": 6, "y": 0},
        *_slate_eave_span(4, 4, 6, right_cap=True),
        # 2F Magistrate Study (`y=5..6`)
        {
            "macro": "wall_span",
            "x": 4, "y": 5, "w": 6,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"],
            "right": "ge_wall_stone_r",
        },
        {"part": "tc_win_casement_lit_1w", "x": 4, "y": 5},
        {"part": "cg_win_civic_council_2w", "x": 6, "y": 5},
        {"part": "tc_win_casement_lit_1w", "x": 9, "y": 5},
        # 1F Civic Entry (`y=7..8`)
        {
            "macro": "wall_span",
            "x": 4, "y": 7, "w": 6,
            "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r",
        },
        {"part": "addon_lantern_lit", "x": 4, "y": 7},
        {"part": "c19_sign_scales_law_1x1", "x": 5, "y": 7},
        {"part": "cavity_double_2x2", "x": 6, "y": 7},
        {"part": "c07_addon_notice_board_2x1", "x": 8, "y": 7},
    ]
    buildings.append({
        "id": "c19_tplan_magistrate_office",
        "name": "T자 평지붕 치안·행정관청",
        "enName": "T-Plan Flat-Roof Magistrate & Civic Office",
        "description": "황금 시계 도머를 올린 2층 평지붕 중앙 집정관실이 앞으로 돌출하고, 좌우에 공고 게시판과 천창을 갖춘 1층 평지붕 민원·기록 익랑이 대칭으로 펼쳐진 T자형 치안·행정관청.",
        "cat": "town",
        "interior": ["waiting_room", "study"],
        "tags": [
            *COMMON_FLATROOF_TAGS,
            "관청", "행정관청", "치안관청", "시청", "집정관실", "동사무소", "T자건물", "시계탑",
            "magistrate", "town-office", "civic", "administration", "t-plan", "clock",
        ],
        "width": 14,
        "height": 9,
        "stamps": st_06,
        "doorEvents": [{
            "x": 6, "y": 7, "w": 2, "h": 2,
            "cavity": "cavity_double_2x2",
            "doorClosed": "door_tavern_double_f0",
            "doorStrip": "door_tavern_double_strip",
        }],
    })

    # =========================================================================
    # 7. `c19_courtyard_flat_cloister` — U자 중정 평지붕 수도원 회랑 (14x11, xlarge)
    #    Tranquil U-Shaped Stone-Slab Flat-Roof Monastic Cloister:
    #      - North Cloister & Scriptorium Range (`x=1..12, y=1..8`, courtyard door baseline `y=8`)
    #        crowned with Bell-Cote Arch & Twin Scriptorium Skylights
    #      - Paved Flagstone Cloister Garth (`x=4..9, y=9..10`)
    #      - Twin Forward-Projecting (+2 tiles south! `x=0..3` & `x=10..13`, baseline `y=10`) Lancet Wings!
    # =========================================================================
    st_07: list[dict[str, Any]] = [
        # --- North Main Cloister Sanctuary & Scriptorium (`x=1..12, y=1..8`, baseline `y=8`) ---
        *_stone_parapet_deck(1, 1, 12, 3, stone_slabs),
        {"part": "c11_roof_skylight_2x1", "x": 2, "y": 2},
        {"part": "c19_roof_bell_arch_2x2", "x": 6, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 10, "y": 2},
        *_slate_eave_span(3, 5, 8, right_cap=False),
        {
            "macro": "band_span",
            "x": 3, "y": 6, "w": 8,
            "left": "ge_band_stone_m", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_m",
        },
        {
            "macro": "wall_span",
            "x": 3, "y": 7, "w": 8,
            "left": "ge_wall_plinth_m", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_m",
        },
        # Inner cloister walk columns + stained chapel lancets + central monastery portal (`x=6..7, y=7..8`)
        {"part": "mc_win_arch_chapel_1w", "x": 4, "y": 7},
        {"part": "ge_portico_col_1x2", "x": 5, "y": 7},
        {"part": "cavity_arch_2x2", "x": 6, "y": 7},
        {"part": "ge_portico_col_1x2", "x": 8, "y": 7},
        {"part": "mc_win_arch_chapel_1w", "x": 9, "y": 7},
        # Paved Flagstone Cloister Courtyard (`x=4..9, y=9..10`) — clear central walk `x=6..7`!
        *[
            {"part": "tc2_courtyard_floor_mB" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mA", "x": cx, "y": cy}
            for cy in (9, 10) for cx in range(4, 10)
        ],
        {"part": "c05_addon_herb_planters_2x1", "x": 4, "y": 9},
        {"part": "c05_addon_herb_planters_2x1", "x": 8, "y": 9},
        # Courtyard side AO shadows cast by the two forward wings
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 9},
        {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 7},

        # --- Forward-Projecting (+2 tiles SOUTH! `x=0..3` & `x=10..13`, `y=4..10`, baseline `y=10`) U-Wings ---
        *_stone_parapet_deck(0, 4, 4, 3, stone_slabs),
        *_slate_eave_span(0, 8, 4, right_cap=True),
        {
            "macro": "wall_span",
            "x": 0, "y": 9, "w": 4,
            "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r",
        },
        {"part": "rs_win_stained_lancet", "x": 1, "y": 9},
        {"part": "c19_sign_hearth_cross_1x1", "x": 3, "y": 9},

        *_stone_parapet_deck(10, 4, 4, 3, stone_slabs),
        *_slate_eave_span(10, 8, 4, right_cap=True),
        {
            "macro": "wall_span",
            "x": 10, "y": 9, "w": 4,
            "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r",
        },
        {"part": "addon_lantern_lit", "x": 10, "y": 9},
        {"part": "rs_win_stained_lancet", "x": 11, "y": 9},
    ]
    buildings.append({
        "id": "c19_courtyard_flat_cloister",
        "name": "U자 중정 평지붕 수도원 회랑",
        "enName": "U-Courtyard Flat-Roof Monastery Cloister",
        "description": "고즈넉한 석재 슬래브 평지붕과 사경실 천창·청동 종루 아치를 얹은 수도원 본동 양옆으로 스테인드글라스 첨두창 날개동이 전진해 약초 포석 중정을 감싸 안은 수도원 회랑.",
        "cat": "town",
        "interior": ["chapel", "library"],
        "tags": [
            *COMMON_FLATROOF_TAGS,
            "신전", "수도원", "회랑", "예배당", "사경실", "도서관", "중정", "스테인드글라스",
            "monastery", "cloister", "abbey", "chapel", "library", "courtyard", "sacred",
        ],
        "width": 14,
        "height": 11,
        "stamps": st_07,
        "doorEvents": [{
            "x": 6, "y": 7, "w": 2, "h": 2,
            "cavity": "cavity_arch_2x2",
            "doorClosed": "door_arch_iron_f0",
            "doorStrip": "door_arch_iron_strip",
        }],
    })

    # =========================================================================
    # 8. `c19_royal_dispatch_depot` — 평지붕 왕립 전령·우편국 (10x8, large)
    #    Sunlit Cream-Plaster & Terracotta-Skirt Flat-Roof Royal Courier Office
    #    (`x=0..5, y=0..7`, baseline `y=7`) + Recessed Right Side Parcel Awning Bay
    #    (`x=6..9, y=2..6`, baseline `y=6` = 1 tile north!)
    # =========================================================================
    st_08: list[dict[str, Any]] = [
        # Dark backing at `x=5, y=5..6` behind `ci_wall_plaster1f_r` right quoin!
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 5},

        # --- Recessed Right 4w Parcel Sorting & Awning Bay (`x=6..9, y=2..6`, baseline `y=6`) ---
        *_stone_parapet_deck(6, 2, 4, 1, stone_slabs, west_parapet=False),
        *_terracotta_eave_span(6, 4, 4, right_cap=True),
        {
            "macro": "wall_span",
            "x": 6, "y": 5, "w": 4,
            "left": "ci_wall_plaster1f_mA",
            "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "c06_addon_market_awning_4x1", "x": 6, "y": 5},
        {"part": "c02_addon_goods_crates_2x1", "x": 7, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},

        # --- Forward Left 6w Sunlit Flat-Roof Courier Dispatch Office (`x=0..5, y=0..7`, baseline `y=7`) ---
        *_stone_parapet_deck(0, 1, 6, 3, stone_slabs),
        {"part": "c11_roof_chimney_flat_1x2", "x": 1, "y": 0},
        {"part": "c19_roof_civic_clock_2x2", "x": 3, "y": 0},
        *_terracotta_eave_span(0, 5, 6, right_cap=True),
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 6,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "tc_win_shop_awning_2w", "x": 1, "y": 6},
        {"part": "c07_sign_post_horn_1x1", "x": 3, "y": 6},
        {"part": "cavity_single_1x2", "x": 4, "y": 6},
        {"part": "addon_lantern_lit", "x": 5, "y": 6},
    ]
    buildings.append({
        "id": "c19_royal_dispatch_depot",
        "name": "평지붕 왕립 전령·우편국",
        "enName": "Flat-Roof Royal Dispatch & Post Depot",
        "description": "따스한 크림 회벽과 테라코타 처마·정각 출발 시계가 놓인 평지붕 우편 본관 옆으로, 차양과 소포 화물 상자가 정돈된 후퇴 분류 별채가 이어진 왕립 전령·우편국.",
        "cat": "town",
        "interior": ["waiting_room"],
        "tags": [
            *COMMON_FLATROOF_TAGS,
            "관청", "우체국", "우편국", "전령국", "파발소", "통신소", "뿔피리", "소포",
            "post-office", "courier", "dispatch", "mail-depot", "civic",
        ],
        "width": 10,
        "height": 8,
        "stamps": st_08,
        "doorEvents": [{
            "x": 4, "y": 6, "w": 1, "h": 2,
            "cavity": "cavity_single_1x2",
            "doorClosed": "door_oak_single_f0",
            "doorStrip": "door_oak_single_strip",
        }],
    })

    # =========================================================================
    # 9. `c19_colonnade_senate_hall` — 평지붕 원로원·시의회당 (16x10, xlarge)
    #    Grand 16w Symmetrical Palatial Marble & Copper-Slate Flat-Roof Senate:
    #      - Recessed Left & Right 2-Story Chamber Wings (`x=0..3` & `x=12..15`, baseline `y=8`)
    #      - Central Forward (+1 tile south! `x=4..11`, baseline `y=9`) Grand Senate Hall
    #        with Rooftop Clerestory Lantern Cupola, Classical Colonnade & Heraldic Banners!
    # =========================================================================
    st_09: list[dict[str, Any]] = [
        # --- Recessed Outer Senate Wings (`x=0..4` & `x=11..15`, `y=2..8`, baseline `y=8`) ---
        *_marble_parapet_deck(0, 2, 5, 1, copper_slabs, east_parapet=False),
        {"part": "c19_roof_temple_brazier_1x2", "x": 1, "y": 1},
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 5,
            "left": "rm_wall_marble2f_l", "mids": ["rm_wall_marble2f_mA"], "right": "rm_wall_marble2f_mA",
        },
        {"part": "rm_win_pediment_day_2w", "x": 1, "y": 4},
        {
            "macro": "band_span",
            "x": 0, "y": 6, "w": 5,
            "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_m",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 7, "w": 5,
            "left": "rm_wall_rustic1f_l", "mids": ["rm_wall_rustic1f_mA"], "right": "rm_wall_rustic1f_mA",
        },
        {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 6},

        *_marble_parapet_deck(11, 2, 5, 1, copper_slabs, west_parapet=False),
        {"part": "c19_roof_temple_brazier_1x2", "x": 14, "y": 1},
        {
            "macro": "wall_span",
            "x": 11, "y": 4, "w": 5,
            "left": "rm_wall_marble2f_mA", "mids": ["rm_wall_marble2f_mA"], "right": "rm_wall_marble2f_r",
        },
        {"part": "rm_win_pediment_day_2w", "x": 13, "y": 4},
        {
            "macro": "band_span",
            "x": 11, "y": 6, "w": 5,
            "left": "rm_band_m", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        {
            "macro": "wall_span",
            "x": 11, "y": 7, "w": 5,
            "left": "rm_wall_rustic1f_mA", "mids": ["rm_wall_rustic1f_mA"], "right": "rm_wall_rustic1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 12, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 12, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 12, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 13, "y": 7},

        # Dark backing at `x=4, 11, y=7..8` behind forward portico quoins!
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 7},
        {"part": "bg_wall_slate1f_mA", "x": 11, "y": 7},

        # --- Central Forward (+1 tile SOUTH! `x=4..11, y=0..9`, baseline `y=9`) 8w Grand Senate Pavilion ---
        *_marble_parapet_deck(4, 1, 8, 3, copper_slabs),
        {"part": "c11_roof_skylight_2x1", "x": 5, "y": 2},
        {"part": "c12_roof_lantern_cupola_2x2", "x": 7, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 9, "y": 2},
        # 2F Grand Senate Piano Nobile (`y=5..6`) with Heraldic Banners & Council Windows
        {
            "macro": "wall_span",
            "x": 4, "y": 5, "w": 8,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "tc2_banner_crest_alt_1x2", "x": 4, "y": 5},
        {"part": "cg_win_civic_council_2w", "x": 5, "y": 5},
        {"part": "tc2_banner_guild_1x2", "x": 7, "y": 5},
        {"part": "tc2_banner_guild_1x2", "x": 8, "y": 5},
        {"part": "cg_win_civic_council_2w", "x": 9, "y": 5},
        {"part": "tc2_banner_crest_alt_1x2", "x": 11, "y": 5},
        {
            "macro": "band_span",
            "x": 4, "y": 7, "w": 8,
            "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        # 1F Projecting Classical Colonnade Portico (`y=8..9`, baseline `y=9`)
        {
            "macro": "wall_span",
            "x": 4, "y": 8, "w": 8,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c07_addon_marble_urns_1x2", "x": 4, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 5, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 6, "y": 8},
        {"part": "cavity_double_2x2", "x": 7, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 9, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 10, "y": 8},
        {"part": "c07_addon_marble_urns_1x2", "x": 11, "y": 8},
    ]
    buildings.append({
        "id": "c19_colonnade_senate_hall",
        "name": "평지붕 원로원·시의회당",
        "enName": "Grand Colonnade Flat-Roof Senate Assembly Hall",
        "description": "중앙 채광 큐폴라와 천창·진홍 문장 배너가 장식된 백대리석·청동판 평지붕 원로원 본관이 전진 열주 포티코를 이루고 양익 의원실이 대칭 단차로 펼쳐진 시의회 의사당.",
        "cat": "town",
        "interior": ["great_hall"],
        "tags": [
            *COMMON_FLATROOF_TAGS,
            "관청", "원로원", "시의회당", "의사당", "국회의사당", "시청사", "열주", "큐폴라",
            "senate", "assembly-hall", "parliament", "council", "colonnade", "civic",
        ],
        "width": 16,
        "height": 10,
        "stamps": st_09,
        "doorEvents": [{
            "x": 7, "y": 8, "w": 2, "h": 2,
            "cavity": "cavity_double_2x2",
            "doorClosed": "door_tavern_double_f0",
            "doorStrip": "door_tavern_double_strip",
        }],
    })

    # =========================================================================
    # 10. `c19_stone_parapet_hospice` — 평지붕 석조 요양원·시립병원 (11x9, large)
    #     Reverse-L Calm Mossy Fieldstone & Stucco Municipal Hospice:
    #       - Recessed Left 2-Story Quiet Ward Wing (`x=0..4, y=0..7`, baseline `y=7`)
    #       - Forward Right (+1 tile south! `x=5..10, y=2..8`, baseline `y=8`) Sunlit
    #         Pergola-Terrace Apothecary & Reception Wing + Sanctuary Cross Sign & Herb Planters!
    # =========================================================================
    st_10: list[dict[str, Any]] = [
        # Dark backing at `x=5, y=6..7` behind `mc_wall_field1f_l` left quoin!
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 6},

        # --- Recessed Left 2F Quiet Convalescent Ward Wing (`x=0..4, y=0..7`, baseline `y=7`) ---
        *_stone_parapet_deck(0, 0, 5, 1, stone_slabs, east_parapet=False),
        {"part": "c11_roof_chimney_flat_1x2", "x": 3, "y": 0},
        *_terracotta_eave_span(0, 2, 5, right_cap=False),
        {
            "macro": "wall_span",
            "x": 0, "y": 3, "w": 5,
            "left": "mc_wall_stucco2f_l",
            "mids": ["mc_wall_stucco2f_mA", "mc_wall_stucco2f_mB"],
            "right": "mc_wall_stucco2f_mA",
        },
        {"part": "ci_win_green_shutter_2w", "x": 1, "y": 3},
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 5,
            "left": "mc_band_l", "mids": ["mc_band_m"], "right": "mc_band_m",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 5,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_mA",
        },
        {"part": "ci_win_green_flowerbox_2w", "x": 1, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 3},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 5},

        # --- Forward Right (+1 tile SOUTH! `x=5..10, y=2..8`, baseline `y=8`) Hospice Reception & Solarium ---
        *_stone_parapet_deck(5, 2, 6, 3, stone_slabs),
        {"part": "c12_roof_pergola_2x2", "x": 6, "y": 2},
        {"part": "c12_roof_planter_trim_2x1", "x": 8, "y": 4},
        *_terracotta_eave_span(5, 6, 6, right_cap=True),
        {
            "macro": "wall_span",
            "x": 5, "y": 7, "w": 6,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "c19_sign_hearth_cross_1x1", "x": 5, "y": 7},
        {"part": "cavity_double_2x2", "x": 6, "y": 7},
        {"part": "ci_win_green_1w", "x": 8, "y": 7},
        {"part": "c05_addon_herb_planters_2x1", "x": 9, "y": 8},
        {"part": "mc_addon_ivy_wall_1x2", "x": 10, "y": 7},
    ]
    buildings.append({
        "id": "c19_stone_parapet_hospice",
        "name": "평지붕 석조 요양원·시립병원",
        "enName": "Stone-Parapet Flat-Roof Municipal Hospice",
        "description": "일광욕 참나무 페르골라가 놓인 평지붕 석조 접수·약제동과 한 칸 뒤로 물러선 고요한 2층 입원 병동이 어우러지고, 구호 십자 현판과 약초 화단이 환자를 반기는 시립 요양원·병원.",
        "cat": "town",
        "interior": ["waiting_room", "apothecary"],
        "tags": [
            *COMMON_FLATROOF_TAGS,
            "관청", "신전", "요양원", "시립병원", "병원", "구호소", "치료소", "약초화단", "십자현판",
            "hospice", "hospital", "infirmary", "clinic", "sanctuary", "apothecary",
        ],
        "width": 11,
        "height": 9,
        "stamps": st_10,
        "doorEvents": [{
            "x": 6, "y": 7, "w": 2, "h": 2,
            "cavity": "cavity_double_2x2",
            "doorClosed": "door_tavern_double_f0",
            "doorStrip": "door_tavern_double_strip",
        }],
    })

    return buildings


def main() -> None:
    saved_parts = author_c19_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_civic_sacred_flatroof_buildings()

    expected_tiers = {
        "c19_colonnade_flat_sanctuary": "large",
        "c19_ziggurat_courthouse": "xlarge",
        "c19_marble_vault_treasury": "large",
        "c19_guildhall_bell_annex": "large",
        "c19_brick_firewatch_station": "large",
        "c19_tplan_magistrate_office": "large",
        "c19_courtyard_flat_cloister": "xlarge",
        "c19_royal_dispatch_depot": "large",
        "c19_colonnade_senate_hall": "xlarge",
        "c19_stone_parapet_hospice": "large",
    }

    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=0,
    )

    for b_entry in pack_doc["buildings"]:
        bid = b_entry["id"]
        assert b_entry["tier"] == expected_tiers[bid], (
            f"{bid}: tier={b_entry['tier']} != expected {expected_tiers[bid]}"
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
