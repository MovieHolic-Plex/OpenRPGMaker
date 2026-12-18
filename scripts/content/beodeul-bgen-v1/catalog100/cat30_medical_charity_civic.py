#!/usr/bin/env python3
"""Category 30 (`cat30_medical_charity_civic` — 병원·약국·고아원·학교·기숙사·목욕탕 10종) Builder.

Wave 1 of the 210 -> 400 `building-gen-v2` expansion.
Built strictly to the 2-Layer Modular Architecture & Spatial Depth Laws (SD1~SD5):
  - SD1: Mandatory ±1~2 tile mass baseline depth offsets across all 10 buildings + vertical AO seams.
  - SD2: Unified roof palette cohesion & horizontal/vertical window grid alignment (`C_NO_OPENING_OVERLAP == 0`).
  - SD3: True 3/4 orthographic volume on the wooden-and-slate school bell cupola, glass conservatory & flat roofs.
  - SD4: Crisp architectural flat roofs (sunlit limestone, sober dark-slate, cream plaster, mossy stone,
         seasoned timber planks) paired with purposeful civic/medical/school landmarks.
  - SD5: True 2-layer separation (`pv=0`, `pixelDiff=0`), hero-scale `24x32` animated doors, and rich
         Korean+English assistant tags (`cat: "town"`).
"""
from __future__ import annotations

import json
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

PACK_SLUG = "cat30_medical_charity_civic"
PACK_TITLE = "병원·학교·고아원·기숙사·목욕탕 10종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-color Beodeul City Palette Tokens (`beodeul-city.json`, #000000=0px)
# =============================================================================

# Deep Iron / Slate / Stone neutrals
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
C_PATINA_DK = pal_color("#374243")
C_PATINA_MD = pal_color("#5b6667")
C_GREY_SH = pal_color("#777579")
C_SLATE_LT = pal_color("#797a84")
C_STONE_MID = pal_color("#929391")
C_MORTAR = pal_color("#929491")
C_STONE_LT = pal_color("#a8aaa7")
C_ASHLAR_A = pal_color("#c4c6c3")
C_LIMESTONE = pal_color("#d9d2be")
C_ALABASTER = pal_color("#dee0dd")
C_WHITE = pal_color("#f7fdff")

# Sunlit Plaster / Cream / Marble ramp
C_PL_SHD = pal_color("#867972")
C_PL_WARM_SH = pal_color("#9a8c81")
C_PL_MID = pal_color("#ad9d94")
C_PL_WARM = pal_color("#c8b5a8")
C_MARBLE_A = pal_color("#e5d4c3")
C_MARBLE_B = pal_color("#ebd5c5")
C_MARBLE_LT = pal_color("#f0d9c9")
C_MARBLE_HI = pal_color("#f4ddcc")

# Gold / Brass / Seasoned Oak / Terracotta ramp
C_GOLD_HI = pal_color("#f0df97")
C_GOLD = pal_color("#fbc10d")
C_BRASS = pal_color("#c69250")
C_AMBER = pal_color("#c97a33")
C_OCHRE = pal_color("#ae6930")
C_BRONZE = pal_color("#ad793e")
C_BRONZE_SH = pal_color("#885a26")
C_CLAY = pal_color("#b85530")
C_WOOD0 = pal_color("#1e150a")
C_WOOD1 = pal_color("#22150c")
C_WOOD2 = pal_color("#312210")
C_WOOD3 = pal_color("#452a17")
C_WOOD4 = pal_color("#653f23")
C_WOOD5 = pal_color("#744c2a")

# Burgundy / Crimson accents
C_RED_DK = pal_color("#502120")
C_RED_MD = pal_color("#793130")
C_RED_LT = pal_color("#923b3a")
C_CRIMSON = pal_color("#a40100")

# Emerald / Herbal Greens
C_GRN0 = pal_color("#3f723e")
C_GRN1 = pal_color("#618c3b")
C_GRN2 = pal_color("#6e9943")
C_GRN3 = pal_color("#729c44")
C_GRN4 = pal_color("#84ab52")
C_GRN_HI = pal_color("#8bb14e")
C_TEAL_HI = pal_color("#3fa2ae")

COMMON_CARE_CIVIC_TAGS = [
    "버들항",
    "평지붕",
    "단차",
    "파라펫",
    "공동체",
    "공공시설",
    "복지",
    "beodeul",
    "flatroof",
    "flat-roof",
    "stepped-roof",
    "parapet",
    "civic",
    "community",
    "town",
]


class PixelCanvas:
    """Deterministic 16px-grid RGBA pixel canvas with strict 2-layer overlay verification."""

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
                    f"Overlay sub-cell ({tx},{ty}) is 100% opaque; must keep transparent pixels for 2-layer upper"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 7 NEW CIVIC / MEDICAL / SCHOOL 16px PARTS (`c30_*`)
# =============================================================================


def make_c30_sign_clinic_cross_1x1() -> Image.Image:
    """`c30_sign_clinic_cross_1x1` (`1x1`): hanging emerald/gold apothecary healing-cross clinic sign."""
    cv = PixelCanvas(1, 1)

    # Forged dark-iron wall bracket (`x=1, y=1..6`) + horizontal arm (`y=1..2, x=1..14`)
    cv.vline(1, 1, 6, C_IRON0)
    cv.hline(1, 13, 1, C_IRON0)
    cv.hline(2, 12, 2, C_IRON2)
    cv.px(14, 1, C_GOLD_HI)
    cv.px(14, 2, C_GOLD)
    cv.px(5, 3, C_IRON1)
    cv.px(11, 3, C_IRON1)

    # Gilded brass shield plaque (`x=3..13, y=4..14`) with warm ivory enamel face
    cv.rect(3, 4, 13, 12, C_GOLD)
    cv.hline(4, 12, 13, C_BRASS)
    cv.hline(6, 10, 14, C_BRONZE_SH)
    cv.hline(3, 12, 4, C_GOLD_HI)
    cv.vline(3, 4, 11, C_GOLD_HI)
    cv.vline(13, 5, 12, C_BRONZE_SH)
    cv.vline(14, 5, 12, C_IRON0)  # crisp right drop shadow

    # Clean sunlit ivory clinic enamel center (`x=4..12, y=5..12`)
    cv.rect(4, 5, 12, 12, C_WHITE)
    cv.rect(5, 6, 11, 11, C_MARBLE_HI)
    cv.hline(5, 11, 12, C_LIMESTONE)

    # Bold Emerald Apothecary Healing Cross (`x=5..11, y=6..12`) + golden healing star center
    cv.rect(7, 6, 9, 11, C_GRN1)
    cv.rect(5, 8, 11, 10, C_GRN1)
    # Sunlit top-left emerald bevels
    cv.hline(7, 8, 6, C_GRN_HI)
    cv.vline(7, 6, 8, C_GRN4)
    cv.hline(5, 7, 8, C_GRN_HI)
    cv.px(5, 9, C_GRN4)
    # Deep emerald lower-right shade
    cv.vline(9, 7, 11, C_GRN0)
    cv.hline(8, 11, 10, C_GRN0)
    cv.hline(7, 9, 11, C_GRN0)
    # Golden healing star / chalice heart at cross intersection (`x=7..9, y=8..9`)
    cv.px(8, 8, C_GOLD_HI)
    cv.px(7, 9, C_GOLD_HI)
    cv.px(8, 9, C_GOLD)
    cv.px(9, 9, C_BRASS)

    return cv.to_overlay_image()


def make_c30_sign_school_slate_1x1() -> Image.Image:
    """`c30_sign_school_slate_1x1` (`1x1`): hanging schoolhouse chalkboard slate & bronze bell sign."""
    cv = PixelCanvas(1, 1)

    # Wrought-iron hanging arm (`y=1..2, x=1..14`) + suspension rings
    cv.vline(1, 1, 6, C_IRON0)
    cv.hline(1, 13, 1, C_IRON0)
    cv.hline(2, 12, 2, C_IRON2)
    cv.px(14, 2, C_GOLD)
    cv.px(4, 3, C_IRON1)
    cv.px(11, 3, C_IRON1)

    # Honey-oak framed school chalkboard (`x=2..13, y=4..13`)
    cv.rect(2, 4, 13, 13, C_BRASS)
    cv.hline(2, 12, 4, C_GOLD_HI)
    cv.vline(2, 4, 12, C_GOLD_HI)
    cv.hline(2, 13, 13, C_WOOD3)
    cv.vline(13, 4, 13, C_WOOD3)
    cv.vline(14, 5, 13, C_IRON0)

    # Deep blue-slate chalkboard face (`x=3..12, y=5..12`)
    cv.rect(3, 5, 12, 12, C_SLATE_DK)
    cv.rect(4, 6, 11, 11, C_NAVY0)

    # Crisp white chalk lesson marks on left half (`x=4..7, y=6..10`)
    cv.hline(4, 6, 6, C_WHITE)
    cv.px(4, 7, C_ALABASTER)
    cv.px(6, 7, C_ALABASTER)
    cv.hline(4, 6, 8, C_WHITE)
    cv.hline(4, 7, 10, C_ASHLAR_A)
    cv.px(5, 11, C_WHITE)  # chalk stick on sill

    # Gleaming golden school handbell emblem on lower-right (`x=8..13, y=7..14`)
    cv.px(10, 6, C_WOOD4)     # turned wooden handle
    cv.px(10, 7, C_GOLD_HI)   # bell crown
    cv.rect(9, 8, 11, 10, C_GOLD)
    cv.vline(9, 8, 10, C_GOLD_HI)
    cv.vline(11, 8, 10, C_BRONZE_SH)
    # Flared bronze bell rim (`x=8..12, y=11..12`) + gleaming clapper
    cv.hline(8, 12, 11, C_GOLD_HI)
    cv.px(11, 11, C_GOLD)
    cv.px(12, 11, C_BRONZE_SH)
    cv.hline(8, 12, 12, C_BRASS)
    cv.px(10, 13, C_WHITE)
    cv.px(11, 13, C_GOLD)
    cv.hline(9, 12, 14, C_IRON0)

    return cv.to_overlay_image()


def make_c30_sign_paw_healer_1x1() -> Image.Image:
    """`c30_sign_paw_healer_1x1` (`1x1`): hanging veterinarian paw-print & healing leaf sign."""
    cv = PixelCanvas(1, 1)

    # Forged iron bracket (`y=1..2, x=1..14`) + hanging chains
    cv.vline(1, 1, 6, C_IRON0)
    cv.hline(1, 13, 1, C_IRON0)
    cv.hline(2, 12, 2, C_IRON2)
    cv.px(14, 2, C_GOLD_HI)
    cv.px(5, 3, C_IRON1)
    cv.px(11, 3, C_IRON1)

    # Warm oak & brass veterinarian shield (`x=3..13, y=4..14`)
    cv.rect(3, 4, 13, 12, C_BRASS)
    cv.hline(4, 12, 13, C_WOOD4)
    cv.hline(6, 10, 14, C_WOOD2)
    cv.hline(3, 12, 4, C_GOLD_HI)
    cv.vline(3, 4, 11, C_GOLD_HI)
    cv.vline(13, 5, 12, C_WOOD3)
    cv.vline(14, 5, 12, C_IRON0)

    # Deep forest-sage interior field (`x=4..12, y=5..12`)
    cv.rect(4, 5, 12, 12, C_PATINA_DK)
    cv.rect(4, 5, 11, 11, C_GRN0)

    # Three distinct cream-gold animal toe pads (`y=6..8`)
    # Left toe `(5, 7..8)`, Center-left `(7, 5..6)`, Center-right `(9, 5..6)`, Right toe `(11, 7..8)`
    for tx, ty in ((5, 7), (7, 6), (9, 6), (11, 7)):
        cv.px(tx, ty, C_WHITE)
        cv.px(tx, ty + 1, C_GOLD_HI)

    # Rounded central metacarpal paw pad (`x=6..10, y=9..11`)
    cv.hline(7, 9, 9, C_WHITE)
    cv.hline(6, 10, 10, C_MARBLE_HI)
    cv.hline(6, 10, 11, C_GOLD_HI)
    cv.px(8, 11, C_PATINA_DK)  # cute paw pad indent notch

    # Bright emerald healing herb leaf tucked at bottom-right (`x=9..12, y=11..13`)
    cv.px(10, 11, C_GRN_HI)
    cv.px(11, 11, C_GRN_HI)
    cv.px(9, 12, C_GRN4)
    cv.px(10, 12, C_GRN3)
    cv.px(11, 12, C_GRN1)

    return cv.to_overlay_image()


def make_c30_sign_soup_cauldron_1x1() -> Image.Image:
    """`c30_sign_soup_cauldron_1x1` (`1x1`): hanging charity soup kitchen steaming cauldron & ladle sign."""
    cv = PixelCanvas(1, 1)

    # Forged iron bracket (`y=1..2, x=1..14`)
    cv.vline(1, 1, 6, C_IRON0)
    cv.hline(1, 13, 1, C_IRON0)
    cv.hline(2, 12, 2, C_IRON2)
    cv.px(14, 2, C_GOLD)
    cv.px(5, 3, C_IRON1)
    cv.px(11, 3, C_IRON1)

    # Warm burgundy & brass-rimmed charity plaque (`x=3..13, y=4..14`)
    cv.rect(3, 4, 13, 13, C_BRASS)
    cv.hline(3, 12, 4, C_GOLD_HI)
    cv.vline(3, 4, 12, C_GOLD_HI)
    cv.vline(13, 5, 13, C_WOOD3)
    cv.hline(4, 12, 14, C_WOOD2)
    cv.vline(14, 5, 13, C_IRON0)

    cv.rect(4, 5, 12, 13, C_RED_DK)
    cv.rect(4, 5, 11, 12, C_RED_MD)

    # Rising white steam curl (`y=5..7`) + angled wooden ladle handle (`(11, 5) -> (9, 7)`)
    cv.px(6, 5, C_WHITE)
    cv.px(7, 6, C_ALABASTER)
    cv.px(6, 7, C_WHITE)
    cv.px(11, 5, C_GOLD_HI)
    cv.px(10, 6, C_BRASS)
    cv.px(9, 7, C_AMBER)

    # Round iron & brass soup cauldron brimming with golden broth (`x=5..11, y=8..12`)
    cv.hline(5, 11, 8, C_GOLD_HI)
    cv.hline(6, 10, 8, C_GOLD)      # hot golden soup surface
    cv.hline(5, 11, 9, C_BRASS)     # rolled brass rim
    cv.rect(5, 10, 11, 11, C_IRON1)
    cv.vline(5, 10, 11, C_SLATE_LT) # sunlit iron belly highlight
    cv.vline(6, 10, 11, C_IRON2)
    cv.vline(11, 10, 11, C_IRON0)
    cv.hline(6, 10, 12, C_IRON0)
    cv.px(6, 13, C_IRON1)           # left cauldron foot
    cv.px(10, 13, C_IRON0)          # right cauldron foot

    return cv.to_overlay_image()


def make_c30_addon_wash_tubs_2x1() -> Image.Image:
    """`c30_addon_wash_tubs_2x1` (`2x1`): wooden public laundry washtubs, suds & ribbed washboard."""
    cv = PixelCanvas(2, 1)

    # Ground contact shadow (`y=15`)
    cv.hline(2, 15, 15, C_IRON0)
    cv.hline(17, 30, 15, C_IRON0)

    # --- 1) Left Large Coopered Oak Washtub (`x=1..15, y=6..14`) + Ribbed Washboard (`x=9..14, y=2..8`) ---
    # Angled wooden-framed zinc washboard rising from tub (`x=9..14, y=2..8`)
    for wy in range(2, 9):
        sh = (8 - wy) // 3
        lx = 9 + sh
        rx = 14 + (1 if wy < 5 else 0)
        cv.px(lx, wy, C_GOLD_HI)
        cv.px(rx, wy, C_WOOD3)
        for wx in range(lx + 1, rx):
            cv.px(wx, wy, C_WHITE if wy % 2 == 0 else C_SLATE_LT)
    cv.hline(10, 14, 2, C_BRASS)

    # Top elliptical wooden rim & soapy periwinkle-blue water + white foam (`x=1..15, y=6..9`)
    cv.hline(3, 13, 6, C_GOLD_HI)
    cv.hline(2, 14, 7, C_BLUE_LIT)
    cv.hline(2, 14, 8, C_LAVENDER)
    # Fluffy white soap suds mounds (`y=6..8`)
    for sx, sy, sc in (
        (4, 7, C_WHITE), (5, 6, C_WHITE), (5, 7, C_WHITE), (6, 7, C_ALABASTER),
        (7, 8, C_WHITE), (8, 7, C_WHITE), (9, 8, C_WHITE), (12, 8, C_ALABASTER),
    ):
        cv.px(sx, sy, sc)
    cv.px(1, 7, C_BRASS)
    cv.px(15, 7, C_WOOD3)
    cv.px(1, 8, C_GOLD_HI)
    cv.px(15, 8, C_WOOD2)
    cv.hline(2, 14, 9, C_BRASS)

    # Coopered oak tub staves (`x=2..14, y=10..14`) + twin iron hoops (`y=10`, `y=13`)
    stave_ramp = [C_WOOD3, C_BRASS, C_GOLD_HI, C_BRASS, C_OCHRE, C_AMBER, C_BRONZE_SH, C_WOOD5, C_WOOD4, C_WOOD3, C_WOOD2, C_WOOD1, C_WOOD0]
    for idx, tx in enumerate(range(2, 15)):
        cv.vline(tx, 10, 14, stave_ramp[idx])
    for hy in (10, 13):
        cv.hline(2, 14, hy, C_IRON2)
        cv.px(4, hy, C_ASHLAR_A)
        cv.px(5, hy, C_WHITE)
        cv.px(13, hy, C_IRON0)
    cv.hline(3, 13, 14, C_WOOD1)

    # --- 2) Right Rinsing Tub (`x=17..25, y=7..14`) + Folded Clean Linen Stack (`x=26..30, y=5..14`) ---
    cv.hline(18, 24, 7, C_GOLD_HI)
    cv.hline(17, 25, 8, C_BLUE_HI)
    cv.hline(18, 24, 9, C_LAVENDER)
    cv.px(19, 8, C_WHITE)
    cv.px(20, 8, C_LAVENDER)
    cv.px(17, 8, C_BRASS)
    cv.px(25, 8, C_WOOD3)
    cv.hline(17, 25, 9, C_BRASS)
    for idx, tx in enumerate(range(17, 26)):
        col = C_GOLD_HI if idx in (1, 2) else (C_BRASS if idx in (3, 4) else (C_WOOD4 if idx < 7 else C_WOOD2))
        cv.vline(tx, 10, 14, col)
    cv.hline(17, 25, 11, C_IRON2)
    cv.px(19, 11, C_WHITE)
    cv.hline(18, 24, 14, C_WOOD1)
    # Wet white/lavender cloth draped over front edge of rinse tub (`x=20..22, y=9..12`)
    cv.rect(20, 9, 22, 12, C_WHITE)
    cv.vline(22, 9, 12, C_LAVENDER)
    cv.hline(20, 22, 12, C_ASHLAR_A)

    # Wooden laundry bench/stool (`x=26..30, y=10..14`) + folded crisp linen towels (`y=5..9`)
    cv.hline(26, 30, 10, C_BRASS)
    cv.hline(26, 30, 11, C_WOOD3)
    cv.vline(26, 12, 14, C_OCHRE)
    cv.vline(30, 12, 14, C_WOOD2)
    # Folded white & sky-blue towels stacked neatly on top (`y=5..9`)
    cv.hline(26, 29, 5, C_WHITE)
    cv.hline(26, 30, 6, C_ALABASTER)
    cv.hline(26, 30, 7, C_LAVENDER)
    cv.hline(26, 30, 8, C_WHITE)
    cv.hline(26, 30, 9, C_MARBLE_B)
    cv.px(30, 6, C_STONE_MID)
    cv.px(30, 8, C_PL_MID)

    return cv.to_overlay_image()


def make_c30_addon_playground_bench_2x1() -> Image.Image:
    """`c30_addon_playground_bench_2x1` (`2x1`): oak schoolyard bench & carved wooden rocking horse."""
    cv = PixelCanvas(2, 1)

    # Ground contact shadow (`y=15`)
    cv.hline(2, 17, 15, C_IRON0)
    cv.hline(19, 30, 15, C_IRON0)

    # --- 1) Left Sunlit Oak Schoolyard / Courtyard Park Bench (`x=1..17, y=5..14`) ---
    # Vertical oak back posts (`x=2, 9, 16`, `y=5..14`)
    for bx in (2, 9, 16):
        cv.vline(bx, 5, 14, C_BRASS if bx < 16 else C_WOOD4)
        cv.px(bx, 5, C_GOLD_HI)
    # Twin horizontal backrest slats (`y=5..6` and `y=7..8`)
    cv.hline(2, 16, 5, C_GOLD_HI)
    cv.hline(2, 16, 6, C_OCHRE)
    cv.hline(2, 16, 7, C_BRASS)
    cv.hline(2, 16, 8, C_WOOD3)

    # 3/4 slatted wooden seat (`x=1..17, y=9..11`) + wrought-iron armrests (`x=1, 17, y=7..9`)
    cv.vline(1, 7, 10, C_IRON1)
    cv.vline(17, 7, 10, C_IRON0)
    cv.hline(1, 17, 9, C_GOLD_HI)
    cv.hline(1, 17, 10, C_BRASS)
    cv.hline(1, 17, 11, C_WOOD3)
    # Front iron/oak legs (`x=2..3`, `x=15..16`, `y=12..14`) + stretcher bar (`y=13`)
    cv.vline(2, 12, 14, C_IRON2)
    cv.vline(3, 12, 14, C_WOOD2)
    cv.vline(15, 12, 14, C_IRON1)
    cv.vline(16, 12, 14, C_IRON0)
    cv.hline(4, 14, 13, C_WOOD3)

    # --- 2) Right Hand-Carved Wooden Toy Rocking Horse (`x=19..30, y=3..14`) ---
    # Curved crimson & oak crescent rocker rails (`x=19..30, y=12..14`)
    cv.px(19, 12, C_GOLD_HI)
    cv.px(30, 12, C_BRASS)
    cv.px(20, 13, C_RED_LT)
    cv.px(29, 13, C_RED_MD)
    cv.hline(21, 28, 14, C_RED_LT)
    cv.hline(22, 27, 13, C_BRASS)

    # Splayed carved wooden horse legs (`x=21..22` front, `x=27..28` hind, `y=10..12`)
    cv.vline(21, 10, 12, C_MARBLE_HI)
    cv.vline(22, 10, 12, C_PL_WARM)
    cv.vline(27, 10, 12, C_MARBLE_B)
    cv.vline(28, 10, 12, C_WOOD4)

    # Carved cream-wood horse barrel (`x=21..28, y=7..9`) + painted crimson saddle (`x=24..26, y=7..9`)
    cv.rect(21, 7, 28, 9, C_MARBLE_HI)
    cv.hline(21, 28, 9, C_PL_WARM)
    cv.rect(24, 7, 26, 8, C_CRIMSON)
    cv.px(24, 7, C_RED_LT)
    cv.px(25, 8, C_GOLD)  # brass stirrup dot

    # Arched wooden horse neck & head facing left (`x=19..23, y=3..7`) + golden yarn mane & tail!
    cv.px(21, 3, C_MARBLE_HI)   # perky wooden ear
    cv.rect(20, 4, 22, 6, C_WHITE)
    cv.px(19, 5, C_MARBLE_HI)   # muzzle
    cv.px(19, 6, C_PL_WARM)
    cv.px(21, 4, C_IRON0)       # painted eye
    cv.px(20, 6, C_CRIMSON)     # red bridle strap
    # Golden yarn mane (`x=23, y=4..6`) + flowing golden yarn tail (`x=29..30, y=7..10`)
    cv.vline(23, 4, 6, C_GOLD)
    cv.px(23, 4, C_GOLD_HI)
    cv.vline(29, 7, 9, C_GOLD)
    cv.px(29, 7, C_GOLD_HI)
    cv.px(30, 9, C_BRASS)
    cv.px(30, 10, C_OCHRE)

    return cv.to_overlay_image()


def make_c30_roof_school_belfry_2x2() -> Image.Image:
    """`c30_roof_school_belfry_2x2` (`2x2`): neat wooden-and-slate flat-roof school bell cupola (transparent edges!)."""
    cv = PixelCanvas(2, 2)
    # Outer columns `x=0..2` and `x=29..31` + rows `y=0`, `y=30..31` stay 100% transparent!

    # 1. Crisp rooftop curb cast shadow (`x=5..28, y=29` + `x=28, y=25..29`)
    cv.hline(5, 28, 29, C_IRON0)
    cv.vline(28, 25, 29, C_IRON0)

    # 2. Molded dressed-stone & oak louver base curb (`x=4..27, y=23..28`)
    cv.rect(4, 26, 27, 28, C_LIMESTONE)
    cv.hline(4, 27, 26, C_WHITE)
    cv.hline(4, 26, 27, C_MARBLE_HI)
    cv.hline(4, 27, 28, C_IRON2)
    # Warm seasoned-oak baluster rail (`x=5..26, y=23..25`)
    cv.hline(5, 26, 23, C_GOLD_HI)
    cv.rect(5, 24, 26, 25, C_WOOD3)
    for bx in range(6, 26, 3):
        cv.vline(bx, 24, 25, C_BRASS)

    # 3. Four-post open timber belfry frame (`x=5..8` left, `x=23..26` right, `y=12..22`)
    #    Center (`x=9..22`) remains genuinely transparent around the swinging bronze bell!
    for px0, is_right in ((5, False), (23, True)):
        cv.vline(px0, 12, 22, C_GOLD_HI if not is_right else C_BRASS)
        cv.vline(px0 + 1, 12, 22, C_BRASS if not is_right else C_OCHRE)
        cv.vline(px0 + 2, 12, 22, C_WOOD4 if not is_right else C_WOOD3)
        cv.vline(px0 + 3, 12, 22, C_WOOD2 if not is_right else C_IRON0)
    # Curved oak timber arch knee-braces (`y=12..15`)
    cv.hline(9, 22, 12, C_WOOD2)
    cv.hline(9, 11, 13, C_BRASS)
    cv.hline(20, 22, 13, C_WOOD4)
    cv.px(9, 14, C_BRASS)
    cv.px(10, 14, C_WOOD3)
    cv.px(21, 14, C_WOOD3)
    cv.px(22, 14, C_WOOD1)
    cv.px(9, 15, C_WOOD3)
    cv.px(22, 15, C_WOOD1)

    # 4. Wrought-iron bell yoke (`x=11..20, y=13..14`) + gleaming bronze school bell (`y=15..21`)
    cv.hline(11, 20, 13, C_IRON0)
    cv.rect(14, 13, 17, 14, C_IRON2)
    cv.px(15, 13, C_GOLD_HI)
    # Bell body (`x=13..18, y=15..18`) + flared sound-bow (`x=11..20, y=19..20`)
    cv.hline(14, 17, 15, C_BRASS)
    cv.rect(13, 16, 18, 18, C_GOLD)
    cv.vline(13, 16, 18, C_GOLD_HI)
    cv.vline(14, 16, 18, C_WHITE)
    cv.vline(17, 16, 18, C_BRASS)
    cv.vline(18, 16, 18, C_BRONZE_SH)
    cv.rect(12, 19, 19, 19, C_GOLD)
    cv.px(12, 19, C_GOLD_HI)
    cv.px(19, 19, C_BRONZE_SH)
    cv.hline(11, 20, 20, C_GOLD_HI)
    cv.hline(16, 20, 20, C_BRASS)
    cv.px(20, 20, C_WOOD2)
    # Swinging bronze clapper (`x=15..16, y=21..22`)
    cv.px(15, 21, C_WHITE)
    cv.px(16, 21, C_GOLD)
    cv.px(15, 22, C_IRON1)

    # 5. Neat 3/4 Blue-Slate & Oak-Trimmed Flat-Topped Cupola Roof (`x=3..28, y=1..11`)
    # Brass finial spirelet (`x=15..16, y=1..3`)
    cv.px(15, 1, C_WHITE)
    cv.px(16, 1, C_GOLD)
    cv.hline(15, 16, 2, C_GOLD_HI)
    cv.hline(14, 17, 3, C_BRASS)

    # Flat copper/slate top deck cap (`x=6..25, y=4..5`) + gentle 3/4 standing-seam blue-slate skirt (`y=6..9`)
    cv.hline(6, 25, 4, C_ASHLAR_A)
    cv.hline(6, 25, 5, C_SLATE_LT)
    for ry, x0, x1 in ((6, 5, 26), (7, 4, 27), (8, 3, 28), (9, 3, 28)):
        for rx in range(x0, x1 + 1):
            if rx == x0:
                col = C_IRON1
            elif rx == x1:
                col = C_IRON0
            elif (rx - 5) % 4 == 0:
                col = C_SLATE_DK  # standing-seam slate rib
            elif (rx - 5) % 4 == 1 and rx < 20:
                col = C_ASHLAR_A if ry <= 7 else C_SLATE_LT
            else:
                col = C_SLATE_LT if rx < 16 else C_SLATE_MD
            cv.px(rx, ry, col)

    # Warm oak eave fascia (`y=10`) + crisp soffit shadow (`y=11`)
    cv.hline(3, 28, 10, C_GOLD_HI)
    cv.hline(16, 28, 10, C_BRASS)
    cv.px(28, 10, C_WOOD3)
    cv.hline(4, 27, 11, C_IRON0)

    return cv.to_overlay_image()


def author_c30_parts() -> list[Path]:
    """Author and verify all 7 `c30_*` civic, medical & school 16px modular parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    for stale in PARTS_DIR.glob("*.png"):
        stale.unlink()

    specs: list[tuple[str, Image.Image]] = [
        ("c30_sign_clinic_cross_1x1.png", make_c30_sign_clinic_cross_1x1()),
        ("c30_sign_school_slate_1x1.png", make_c30_sign_school_slate_1x1()),
        ("c30_sign_paw_healer_1x1.png", make_c30_sign_paw_healer_1x1()),
        ("c30_sign_soup_cauldron_1x1.png", make_c30_sign_soup_cauldron_1x1()),
        ("c30_addon_wash_tubs_2x1.png", make_c30_addon_wash_tubs_2x1()),
        ("c30_addon_playground_bench_2x1.png", make_c30_addon_playground_bench_2x1()),
        ("c30_roof_school_belfry_2x2.png", make_c30_roof_school_belfry_2x2()),
    ]
    saved: list[Path] = []
    for fname, im in specs:
        saved.append(save_verified_part(im, PARTS_DIR / fname))
    return saved


# =============================================================================
# PART B — FLAT-ROOF HELPERS & 10 MEDICAL / SCHOOL / COMMUNITY BUILDINGS
# =============================================================================


def _stone_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    deck_variants: list[str],
    *,
    terracotta_parapet: bool = False,
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a stone or terracotta-coping flat-roof volume (`x0..x0+w-1`, `y_north..y_north+deck_rows`)."""
    assert w >= 3 and deck_rows >= 1
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    n_mid = "c13_parapet_terracotta_n" if terracotta_parapet else "rd_parapet_north_m_1x1"
    s_mid = "c13_parapet_terracotta_s" if terracotta_parapet else "rd_parapet_south_m_1x1"

    stamps: list[dict[str, Any]] = [
        {"part": "rd_parapet_north_nw_1x1" if west_parapet else n_mid, "x": x0, "y": y_north},
        *[{"part": n_mid, "x": cx, "y": y_north} for cx in range(x0 + 1, x1)],
        {"part": "rd_parapet_north_ne_1x1" if east_parapet else n_mid, "x": x1, "y": y_north},
    ]

    n_var = len(deck_variants)
    for cy in range(y_north + 1, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": deck_variants[(cx * 3 + cy) % n_var], "x": cx, "y": cy})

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
    """Stamp a bright classical limestone/marble parapet flat roof."""
    assert w >= 3 and deck_rows >= 1
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    stamps: list[dict[str, Any]] = [
        *[{"part": "c19_parapet_marble_n", "x": cx, "y": y_north} for cx in range(x0, x1 + 1)],
        *[
            {"part": deck_variants[(cx * 3 + cy) % len(deck_variants)], "x": cx, "y": cy}
            for cy in range(y_north + 1, y_south + 1)
            for cx in range(x0, x1 + 1)
        ],
    ]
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


def _terra_eave_span(x0: int, y: int, w: int, *, right_cap: bool = True) -> list[dict[str, Any]]:
    end_mid = x0 + w - 1 if right_cap else x0 + w
    out = [
        {"part": "rd_skirt_eave_mA" if (cx - x0) % 2 == 0 else "rd_skirt_eave_mB", "x": cx, "y": y}
        for cx in range(x0, end_mid)
    ]
    if right_cap:
        out.append({"part": "rd_skirt_eave_r", "x": x0 + w - 1, "y": y})
    return out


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


def build_10_medical_charity_civic_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    stone_slabs = ["c11_slab_stone_a", "c11_slab_stone_b"]
    limestone_slabs = ["c19_slab_marble_coffer_1x1", "c11_slab_stone_a"]
    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]
    basalt_slabs = ["c21_slab_basalt_flat_a", "c21_slab_basalt_flat_b"]
    plaster_slabs = ["c13_slab_plaster_a", "c13_slab_plaster_b"]
    moss_slabs = ["c13_slab_moss_a", "c13_slab_moss_b"]
    timber_slabs = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]

    # =========================================================================
    # 1. `c30_town_herbal_infirmary` — 시립 약초 의원·진료소 (11x9, large)
    #    Bright sunlit limestone 2F flat-roof clinic (`x=0..10, y=0..7`, baseline `y=7`)
    #    + Forward-projecting (+1 tile south! `x=3..7, y=5..8`, baseline `y=8`)
    #      5w Clinic Reception Entry with `c30_sign_clinic_cross_1x1` & herb planters!
    # =========================================================================
    st_01: list[dict[str, Any]] = [
        # Recessed 11w 2-Story Sunlit Limestone Infirmary Ward (`x=0..10, y=0..7`, baseline `y=7`)
        *_marble_parapet_deck(0, 0, 11, 2, limestone_slabs),
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 1},
        {"part": "c13_roof_potted_herbs_2x1", "x": 4, "y": 1},
        {"part": "c11_roof_skylight_2x1", "x": 7, "y": 1},
        {"part": "c11_roof_chimney_flat_1x2", "x": 9, "y": 0},
        # 2F Bright Limestone Ward (`y=3..4`) — symmetric windows fully above forward entry roof!
        {
            "macro": "wall_span",
            "x": 0, "y": 3, "w": 11,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rm_win_pediment_day_2w", "x": 1, "y": 3},
        {"part": "sl_win_balustrade_1w", "x": 5, "y": 3},
        {"part": "rm_win_pediment_day_2w", "x": 8, "y": 3},
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 11,
            "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        # Dark backing behind forward portico quoins (`x=3, 7, y=6..7`)
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 6},
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 6},
        # 1F Limestone Base (`y=6..7`) + Herb Planters on recessed front apron (`y=8`)
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 11,
            "left": "ge_wall_plinth_l", "mids": ["ge_wall_plinth_m"], "right": "ge_wall_plinth_r",
        },
        {"part": "sl_win_ashlar_day_2w", "x": 0, "y": 6},
        {"part": "sl_win_ashlar_day_2w", "x": 9, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
        {"part": "c05_addon_herb_planters_2x1", "x": 0, "y": 8},
        {"part": "c05_addon_herb_planters_2x1", "x": 9, "y": 8},

        # Forward-Projecting (+1 tile SOUTH! `x=3..7, y=5..8`, baseline `y=8`) 5w Clinic Entry
        *_marble_parapet_deck(3, 5, 5, 1, limestone_slabs),
        {
            "macro": "wall_span",
            "x": 3, "y": 7, "w": 5,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "c30_sign_clinic_cross_1x1", "x": 3, "y": 7},
        {"part": "cavity_arch_2x2", "x": 4, "y": 7},
        {"part": "ci_win_green_1w", "x": 6, "y": 7},
        {"part": "addon_lantern_lit", "x": 7, "y": 7},
    ]
    buildings.append({
        "id": "c30_town_herbal_infirmary",
        "name": "시립 약초 의원·진료소",
        "enName": "Town Sunlit Herbal Infirmary & Clinic",
        "description": "화사한 석회암 평지붕과 유리 천창 아래 한 칸 전진한 진료소 현관에 에메랄드 치유 십자 간판을 내걸고, 양익 아래 약초 화단을 가꾼 시립 약초 의원·진료소.",
        "cat": "town",
        "interior": ["apothecary", "waiting_room"],
        "tags": [
            *COMMON_CARE_CIVIC_TAGS,
            "병원", "의원", "진료소", "약초의원", "시립병원", "약국", "치유소", "십자간판",
            "clinic", "infirmary", "hospital", "herbal-clinic", "apothecary", "healer",
        ],
        "width": 11,
        "height": 9,
        "stamps": st_01,
        "doorEvents": [_arch_iron_door(4, 7)],
    })

    # =========================================================================
    # 2. `c30_quarantine_apothecary` — 역병 의사 격리 진료소 (9x8, medium/large)
    #    Sober dark-slate & basalt 2F apothecary (`x=0..5, y=0..7`, baseline `y=7`)
    #    with heavy shutters, twin alchemist flue vents & potion sign +
    #    Recessed Right 3w Sealed Isolation Cellar (`x=6..8, y=2..6`, baseline `y=6`)!
    # =========================================================================
    st_02: list[dict[str, Any]] = [
        # Dark backing behind forward left wing's right quoin (`x=5, y=5..6`)
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 5},

        # Recessed Right 3w Sealed Quarantine Cellar Wing (`x=6..8, y=2..6`, baseline `y=6`)
        *_stone_parapet_deck(5, 2, 4, 1, slate_slabs, west_parapet=False),
        *_slate_eave_span(6, 4, 3, right_cap=True),
        {
            "macro": "wall_span",
            "x": 5, "y": 5, "w": 4,
            "left": "cf_wall_basalt_pmA",
            "mids": ["cf_wall_basalt_pmB", "cf_wall_basalt_pmA"],
            "right": "cf_wall_basalt_pr",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
        {"part": "c10_addon_boarded_x_2x2", "x": 6, "y": 5},
        {"part": "mc_win_cellar_grate_1w", "x": 8, "y": 5},

        # Forward Left 6w Sober Dark-Slate & Basalt Apothecary (`x=0..5, y=0..7`, baseline `y=7`)
        *_stone_parapet_deck(0, 1, 6, 2, slate_slabs),
        # Twin distillation flue vents (`cg_chimney_alchemist_flue` has 2 paired flue pipes!) + roof hatch
        {"part": "cg_chimney_alchemist_flue", "x": 2, "y": 0},
        {"part": "c11_roof_hatch_1x1", "x": 4, "y": 2},
        # 2F Basalt Isolation Laboratory (`y=4..5`) with heavy closed & louvered shutters
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 6,
            "left": "cf_wall_basalt_l",
            "mids": ["cf_wall_basalt_mA", "cf_wall_basalt_mB"],
            "right": "cf_wall_basalt_r",
        },
        {"part": "win_shutter_closed", "x": 1, "y": 4},
        {"part": "tc_win_shutter_louver_2w", "x": 3, "y": 4},
        # 1F Dark-Slate Dispensary Base (`y=6..7`, baseline `y=7`) — sober louvered shutters + potion sign!
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 6,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "addon_lantern_lit", "x": 0, "y": 6},
        {"part": "tc_win_shutter_louver_2w", "x": 1, "y": 6},
        {"part": "c05_sign_potion_1x1", "x": 3, "y": 6},
        {"part": "cavity_single_1x2", "x": 4, "y": 6},
    ]
    buildings.append({
        "id": "c30_quarantine_apothecary",
        "name": "역병 의사 격리 진료소",
        "enName": "Plague Doctor's Quarantine Apothecary",
        "description": "침착한 진회색 슬레이트·현무암 평지붕 위로 쌍둥이 훈증 환기 연통이 솟아 있고, 두꺼운 덧창과 봉인 격리창·비약 포션 간판이 역병 방역소의 긴장감을 전하는 격리 진료소.",
        "cat": "town",
        "interior": ["apothecary", "cellar"],
        "tags": [
            *COMMON_CARE_CIVIC_TAGS,
            "병원", "의원", "약국", "격리진료소", "역병의사", "방역소", "연금약국", "포션",
            "clinic", "apothecary", "quarantine", "plague-doctor", "pharmacy", "dispensary",
        ],
        "width": 9,
        "height": 8,
        "stamps": st_02,
        "doorEvents": [_single_oak_door(4, 6)],
    })

    # =========================================================================
    # 3. `c30_sunlit_grammar_school` — 평지붕 마을 초등 학교 (12x9, large)
    #    Featured GIF index = 2!
    #    Cheerful sunlit cream-plaster & terracotta-parapet 2F schoolhouse
    #    (`x=0..11, y=1..7`, baseline `y=7`) crowned by `c30_roof_school_belfry_2x2`
    #    + Forward (+1 tile south! `x=4..7, y=5..8`, baseline `y=8`) School Entry
    #    with `c30_sign_school_slate_1x1` & schoolyard bench/rocking horse!
    # =========================================================================
    st_03: list[dict[str, Any]] = [
        # Recessed 12w 2-Story Sunlit Cream-Plaster Schoolhouse (`x=0..11, y=1..7`, baseline `y=7`)
        *_stone_parapet_deck(0, 1, 12, 2, plaster_slabs, terracotta_parapet=True),
        {"part": "c11_roof_skylight_2x1", "x": 2, "y": 2},
        {"part": "c30_roof_school_belfry_2x2", "x": 5, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 8, "y": 2},
        # 2F Sunny Upper Classrooms (`y=4..5`)
        {
            "macro": "wall_span",
            "x": 0, "y": 4, "w": 12,
            "left": "ci_wall_plaster2f_l",
            "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
            "right": "ci_wall_plaster2f_r",
        },
        {"part": "tc_win_twin_post_day_2w", "x": 1, "y": 4},
        {"part": "tc_win_twin_post_day_2w", "x": 9, "y": 4},
        # Dark backing behind forward vestibule quoins (`x=4, 7, y=6..7`)
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 6},
        {"part": "bg_wall_slate1f_mA", "x": 7, "y": 6},
        # 1F Main Classroom Wings (`y=6..7`) + Sunny Schoolyard Props (`y=8`)
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 12,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "ci_win_green_flowerbox_2w", "x": 1, "y": 6},
        {"part": "ci_win_green_flowerbox_2w", "x": 9, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
        {"part": "c30_addon_playground_bench_2x1", "x": 1, "y": 8},
        {"part": "c07_addon_notice_board_2x1", "x": 9, "y": 8},

        # Forward-Projecting (+1 tile SOUTH! `x=4..7, y=5..8`, baseline `y=8`) Schoolhouse Porch
        *_stone_parapet_deck(4, 5, 4, 1, plaster_slabs, terracotta_parapet=True),
        {
            "macro": "wall_span",
            "x": 4, "y": 7, "w": 4,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "c30_sign_school_slate_1x1", "x": 4, "y": 7},
        {"part": "cavity_double_2x2", "x": 5, "y": 7},
        {"part": "addon_lantern_lit", "x": 7, "y": 7},
    ]
    buildings.append({
        "id": "c30_sunlit_grammar_school",
        "name": "평지붕 마을 초등 학교",
        "enName": "Sunlit Flat-Roof Town Grammar Schoolhouse",
        "description": "따스한 크림 회반죽 평지붕 중앙에 목조·청석 수업 종루 큐폴라를 얹고, 칠판 종 간판이 걸린 돌출 현관 옆 앞마당에 벤치와 목마 놀이기구를 둔 정겨운 마을 초등 학교.",
        "cat": "town",
        "interior": ["classroom"],
        "tags": [
            *COMMON_CARE_CIVIC_TAGS,
            "학교", "초등학교", "서당", "교실", "학원", "마을학교", "수업종", "종루",
            "school", "grammar-school", "schoolhouse", "classroom", "belfry", "academy",
        ],
        "width": 12,
        "height": 9,
        "stamps": st_03,
        "doorEvents": [_double_oak_door(5, 7)],
    })

    # =========================================================================
    # 4. `c30_academy_dormitory` — 학원 평지붕 학생 기숙사 (13x10, large)
    #    Symmetrical 2-tier brick & dark-slate flat-roof student dormitory:
    #      - Recessed Taller Central Study-Dorm Core (`x=4..8, y=0..7`, baseline `y=7`)
    #      - Forward Twin Student Entry Pavilions (`x=0..3` & `x=9..12`, `y=2..9`,
    #        baseline `y=9` = +2 tiles south!) with twin arched entrances & 3 skylights!
    # =========================================================================
    st_04: list[dict[str, Any]] = [
        # --- Tier 2 Recessed Taller Central Brick Study-Dormitory Core (`x=3..9, y=0..7`, baseline `y=7`) ---
        *_stone_parapet_deck(3, 0, 7, 2, slate_slabs),
        {"part": "c01_chimney_brick_cottage_1x2", "x": 3, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 5, "y": 1},
        {"part": "c01_chimney_brick_cottage_1x2", "x": 9, "y": 0},
        {
            "macro": "wall_span",
            "x": 3, "y": 3, "w": 7,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "bg_win_merchant_1w", "x": 4, "y": 3},
        {"part": "bg_win_merchant_1w", "x": 6, "y": 3},
        {"part": "bg_win_merchant_1w", "x": 8, "y": 3},
        {
            "macro": "band_span",
            "x": 3, "y": 5, "w": 7,
            "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
        },
        {
            "macro": "wall_span",
            "x": 3, "y": 6, "w": 7,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "bg_win_merchant_1w", "x": 4, "y": 6},
        {"part": "bg_win_merchant_1w", "x": 6, "y": 6},
        {"part": "bg_win_merchant_1w", "x": 8, "y": 6},
        # Paved student forecourt (`x=4..8, y=8..9`) + campus bulletin board & lamp post
        *[
            {"part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": cy}
            for cy in (8, 9) for cx in range(4, 9)
        ],
        {"part": "c07_addon_notice_board_2x1", "x": 5, "y": 8},
        {"part": "c03_addon_lantern_post_1x2", "x": 8, "y": 8},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 5},

        # --- Tier 1 Forward West Dormitory Wing (`x=0..3, y=2..9`, baseline `y=9`, Twin Door #1) ---
        *_stone_parapet_deck(0, 2, 4, 2, slate_slabs),
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 3},
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 4,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "bg_win_arch_lit_2w", "x": 1, "y": 5},
        {
            "macro": "band_span",
            "x": 0, "y": 7, "w": 4,
            "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 4,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "c17_sign_owl_book_1x1", "x": 0, "y": 8},
        {"part": "cavity_arch_2x2", "x": 1, "y": 8},
        {"part": "door_arch_iron_f0", "x": 1, "y": 8},
        {"part": "addon_lantern_lit", "x": 3, "y": 8},

        # --- Tier 1 Forward East Dormitory Wing (`x=9..12, y=2..9`, baseline `y=9`, Twin Door #2 active) ---
        *_stone_parapet_deck(9, 2, 4, 2, slate_slabs),
        {"part": "c11_roof_skylight_2x1", "x": 10, "y": 3},
        {
            "macro": "wall_span",
            "x": 9, "y": 5, "w": 4,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "bg_win_arch_lit_2w", "x": 10, "y": 5},
        {
            "macro": "band_span",
            "x": 9, "y": 7, "w": 4,
            "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
        },
        {
            "macro": "wall_span",
            "x": 9, "y": 8, "w": 4,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mB", "bg_wall_slate1f_mA"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "addon_lantern_lit", "x": 9, "y": 8},
        {"part": "cavity_arch_2x2", "x": 10, "y": 8},
        {"part": "c17_sign_owl_book_1x1", "x": 12, "y": 8},
    ]
    buildings.append({
        "id": "c30_academy_dormitory",
        "name": "학원 평지붕 학생 기숙사",
        "enName": "Symmetrical Two-Tier Academy Student Dormitory",
        "description": "세 개의 채광 천창을 얹은 2단 적벽돌·청석 평지붕 매스가 대칭 단차를 이루며, 좌우 익랑의 쌍둥이 아치 현관과 부엉이 학업 문장이 정돈된 학원 학생 기숙사.",
        "cat": "town",
        "interior": ["house", "classroom"],
        "tags": [
            *COMMON_CARE_CIVIC_TAGS,
            "기숙사", "학생기숙사", "학교", "아카데미", "학원", "사감실", "합숙소", "천창",
            "dormitory", "student-dorm", "school", "academy", "boarding-house", "skylight",
        ],
        "width": 13,
        "height": 10,
        "stamps": st_04,
        "doorEvents": [_arch_iron_door(10, 8)],
    })

    # =========================================================================
    # 5. `c30_charity_soup_kitchen` — 구호 무료 급식소·구빈관 (10x8, large)
    #    Forward Left 7w Warm Timber-Deck & Stone Charity Dining Hall (`x=0..6, y=2..7`,
    #    baseline `y=7`) with `c30_sign_soup_cauldron_1x1` + Recessed Right 3w Smoking
    #    Broth-Kitchen Hearth Wing (`x=7..9, y=0..6`, baseline `y=6`) & outdoor benches!
    # =========================================================================
    st_05: list[dict[str, Any]] = [
        # Dark backing behind forward hall's right quoin (`x=6, y=5..6`)
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 5},

        # Recessed Right 3w Smoking Broth-Kitchen & Cauldron Hearth Wing (`x=7..9, y=0..6`, baseline `y=6`)
        # Exact 3-tile roof (`x=7..9`) matching the 3-tile wall (`x=7..9`) with full west & east parapet end-caps!
        *_stone_parapet_deck(7, 1, 3, 1, timber_slabs, west_parapet=True, east_parapet=True),
        {"part": "ci_chimney_hearth_2x2", "x": 7, "y": 0},
        {
            "macro": "wall_span",
            "x": 6, "y": 3, "w": 4,
            "left": "tc_wall_timber2f_mA",
            "mids": ["tc_wall_timber2f_mB", "tc_wall_timber2f_mA"],
            "right": "tc_wall_timber2f_r",
        },
        {
            "macro": "wall_span",
            "x": 6, "y": 5, "w": 4,
            "left": "tc_wall_stone1f_mA",
            "mids": ["tc_wall_stone1f_mB", "tc_wall_stone1f_mA"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 5},
        {"part": "tc_win_casement_lit_1w", "x": 8, "y": 3},
        {"part": "c03_win_warm_hearth_2w", "x": 7, "y": 5},
        # Outdoor charity soup benches & table on front apron (`x=7..8, y=7`) + water barrel (`x=9`)
        {"part": "c03_addon_tavern_table_2x1", "x": 7, "y": 7},
        {"part": "c01_addon_water_barrel_1x2", "x": 9, "y": 5},

        # Forward Left 7w Warm Stone & Timber Flat-Roof Charity Hall (`x=0..6, y=2..7`, baseline `y=7`)
        *_stone_parapet_deck(0, 2, 7, 2, timber_slabs),
        {"part": "c11_roof_skylight_2x1", "x": 2, "y": 3},
        {"part": "c13_roof_water_tank_1x2", "x": 5, "y": 2},
        *_terra_eave_span(0, 5, 7, right_cap=True),
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 7,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "addon_lantern_lit", "x": 0, "y": 6},
        {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 6},
        {"part": "c30_sign_soup_cauldron_1x1", "x": 3, "y": 6},
        {"part": "cavity_double_2x2", "x": 4, "y": 6},
        {"part": "c03_addon_menu_board_1x1", "x": 6, "y": 6},
    ]
    buildings.append({
        "id": "c30_charity_soup_kitchen",
        "name": "구호 무료 급식소·구빈관",
        "enName": "Warm Charity Soup Kitchen & Almshouse",
        "description": "김이 모락모락 피어오르는 대형 화덕 굴뚝이 달린 후퇴 조리동과 가마솥 국자 간판·야외 급식 벤치가 놓인 참나무 평지붕 구호 식당이 맞물린 무료 급식소·구빈관.",
        "cat": "town",
        "interior": ["tavern", "waiting_room"],
        "tags": [
            *COMMON_CARE_CIVIC_TAGS,
            "구빈관", "무료급식소", "급식소", "구호소", "자선식당", "쉼터", "가마솥",
            "soup-kitchen", "almshouse", "charity-hall", "shelter", "welfare", "refectory",
        ],
        "width": 10,
        "height": 8,
        "stamps": st_05,
        "doorEvents": [_double_oak_door(4, 6)],
    })

    # =========================================================================
    # 6. `c30_courtyard_orphanage` — 중정 평지붕 보육원·고아원 (13x10, large)
    #    Welcoming U-plan sunlit cream-plaster & terracotta-parapet orphanage:
    #      - North 2F Dormitory & Nursery Hall (`x=2..10, y=0..7`, door baseline `y=7`)
    #      - Sunny Paved Courtyard (`x=4..8, y=8..9`) with `c30_addon_playground_bench_2x1`
    #      - Twin Forward (+2 tiles south! `x=0..3` & `x=9..12`, baseline `y=9`) Wings & Flowerbeds!
    # =========================================================================
    st_06: list[dict[str, Any]] = [
        # --- North Central 2-Story Sunny Dormitory & Refectory (`x=2..10, y=0..7`, baseline `y=7`) ---
        *_stone_parapet_deck(2, 0, 9, 2, plaster_slabs, terracotta_parapet=True),
        {"part": "c01_chimney_brick_cottage_1x2", "x": 3, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 5, "y": 1},
        {"part": "c13_roof_laundry_2x1", "x": 8, "y": 1},
        {
            "macro": "wall_span",
            "x": 2, "y": 3, "w": 9,
            "left": "ci_wall_plaster2f_l",
            "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
            "right": "ci_wall_plaster2f_r",
        },
        {"part": "ci_win_green_shutter_2w", "x": 4, "y": 3},
        {"part": "c19_sign_hearth_cross_1x1", "x": 6, "y": 3},
        {"part": "ci_win_green_shutter_2w", "x": 7, "y": 3},
        {
            "macro": "band_span",
            "x": 3, "y": 5, "w": 7,
            "left": "nr_band_oak_m", "mids": ["nr_band_oak_m"], "right": "nr_band_oak_m",
        },
        {
            "macro": "wall_span",
            "x": 3, "y": 6, "w": 7,
            "left": "ci_wall_plaster1f_mA",
            "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"],
            "right": "ci_wall_plaster1f_mB",
        },
        {"part": "ci_win_green_1w", "x": 4, "y": 6},
        {"part": "c01_sign_home_wreath_1x1", "x": 5, "y": 6},
        {"part": "cavity_arch_2x2", "x": 6, "y": 6},
        {"part": "ci_win_green_1w", "x": 8, "y": 6},

        # Sunny Paved Courtyard (`x=4..8, y=8..9`) — clear approach lane `x=6..7` + play bench/horse at `x=4..5`!
        *[
            {"part": "tc2_courtyard_floor_mB" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mA", "x": cx, "y": cy}
            for cy in (8, 9) for cx in range(4, 9)
        ],
        {"part": "c30_addon_playground_bench_2x1", "x": 4, "y": 8},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 8},
        {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 6},

        # --- Forward (+2 tiles SOUTH! `x=0..3` & `x=9..12`, `y=3..9`, baseline `y=9`) U-Plan Nursery Wings ---
        *_stone_parapet_deck(0, 3, 4, 3, plaster_slabs, terracotta_parapet=True),
        {"part": "c13_roof_potted_herbs_2x1", "x": 1, "y": 4},
        *_terra_eave_span(0, 7, 4, right_cap=True),
        {
            "macro": "wall_span",
            "x": 0, "y": 8, "w": 4,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "c01_win_curtain_cottage_2w", "x": 1, "y": 8},
        {"part": "c01_addon_flowerbed_2x1", "x": 1, "y": 9},

        *_stone_parapet_deck(9, 3, 4, 3, plaster_slabs, terracotta_parapet=True),
        {"part": "c11_roof_skylight_2x1", "x": 10, "y": 4},
        *_terra_eave_span(9, 7, 4, right_cap=True),
        {
            "macro": "wall_span",
            "x": 9, "y": 8, "w": 4,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "c01_win_curtain_cottage_2w", "x": 10, "y": 8},
        {"part": "c01_addon_flowerbed_2x1", "x": 10, "y": 9},
    ]
    buildings.append({
        "id": "c30_courtyard_orphanage",
        "name": "중정 평지붕 보육원·고아원",
        "enName": "Sunny U-Courtyard Flat-Roof Orphanage",
        "description": "양쪽으로 따뜻하게 팔을 벌린 U자형 크림 회반죽·테라코타 난간 평지붕 익랑이 햇살 가득한 포석 중정을 감싸고, 마당 벤치와 목마·야생화 화단이 아이들을 반기는 보육원·고아원.",
        "cat": "town",
        "interior": ["house", "classroom"],
        "tags": [
            *COMMON_CARE_CIVIC_TAGS,
            "고아원", "보육원", "육아원", "어린이집", "학교", "중정", "화단", "목마",
            "orphanage", "children-home", "nursery", "foster-home", "courtyard", "school",
        ],
        "width": 13,
        "height": 10,
        "stamps": st_06,
        "doorEvents": [_arch_iron_door(6, 6)],
    })

    # =========================================================================
    # 7. `c30_public_washhouse` — 시립 공동 빨래터·세탁소 (10x7, medium)
    #    Forward Left 6w Stone & Timber Boiling/Wash Hall (`x=0..5, y=0..6`, baseline `y=6`)
    #    with twin rooftop laundry lines & steam vent + Recessed Right 4w Scrubbing Wing
    #    (`x=6..9, y=1..5`, baseline `y=5`) fronted by `c30_addon_wash_tubs_2x1`!
    # =========================================================================
    st_07: list[dict[str, Any]] = [
        # Dark backing behind forward hall's right quoin (`x=5, y=4..5`)
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 4},

        # Recessed Right 4w Cistern & Rinsing Annex (`x=6..9, y=1..5`, baseline `y=5`)
        *_stone_parapet_deck(5, 1, 5, 1, stone_slabs, west_parapet=False),
        {"part": "c13_roof_water_tank_1x2", "x": 8, "y": 0},
        *_slate_eave_span(6, 3, 4, right_cap=True),
        {
            "macro": "wall_span",
            "x": 5, "y": 4, "w": 5,
            "left": "wt_wall_cobble1f_mA",
            "mids": ["wt_wall_cobble1f_mB", "wt_wall_cobble1f_mA"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 2},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
        {"part": "wt_win_net_shutter_2w", "x": 7, "y": 4},
        # Outdoor wooden washtubs, washboards & linen crates on front washing yard (`y=6`)
        {"part": "c30_addon_wash_tubs_2x1", "x": 6, "y": 6},
        {"part": "c02_addon_goods_crates_2x1", "x": 8, "y": 6},

        # Forward Left 6w Stone Flat-Roof Washhouse (`x=0..5, y=0..6`, baseline `y=6`)
        *_stone_parapet_deck(0, 0, 6, 3, stone_slabs),
        {"part": "c15_roof_steam_vent_1x2", "x": 4, "y": 0},
        {"part": "c13_roof_laundry_2x1", "x": 1, "y": 1},
        {"part": "c13_roof_laundry_2x1", "x": 3, "y": 2},
        *_slate_eave_span(0, 4, 6, right_cap=True),
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 6,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "c01_addon_water_barrel_1x2", "x": 0, "y": 5},
        {"part": "tc_win_ajar_laundry_2w", "x": 1, "y": 5},
        {"part": "cavity_double_2x2", "x": 3, "y": 5},
        {"part": "addon_lantern_lit", "x": 5, "y": 5},
    ]
    buildings.append({
        "id": "c30_public_washhouse",
        "name": "시립 공동 빨래터·세탁소",
        "enName": "Municipal Flat-Roof Public Laundry Washhouse",
        "description": "석재 평지붕 위에 바람에 나부끼는 빨랫줄 두 줄과 삶는 솥 증기 환기구·빗물 저장통을 올리고, 앞마당에 비누 거품 가득한 나무 빨래통과 빨래판을 갖춘 시립 공동 세탁소.",
        "cat": "town",
        "interior": ["workshop", "waiting_room"],
        "tags": [
            *COMMON_CARE_CIVIC_TAGS,
            "세탁소", "빨래터", "공동빨래터", "세탁공방", "염색세탁", "빨랫줄", "빨래통",
            "washhouse", "laundry", "laundromat", "public-laundry", "washtubs",
        ],
        "width": 10,
        "height": 7,
        "stamps": st_07,
        "doorEvents": [_double_oak_door(3, 5)],
    })

    # =========================================================================
    # 8. `c30_neighborhood_sauna_bath` — 동네 평지붕 증기 사우나·목욕탕 (10x8, large)
    #    Reverse-L Cozy Weathered-Timber & River-Cobble Neighborhood Bathhouse:
    #      - Recessed Lower Left 4w Boiler & Stove Annex (`x=0..3, y=1..6`, baseline `y=6`) + firewood stack
    #      - Forward Taller Right 6w Timber-Deck Sauna & Bath Hall (`x=4..9, y=0..7`, baseline `y=7`)
    #        with brass steam vents & `c15_sign_bath_wave_1x1`!
    # =========================================================================
    st_08: list[dict[str, Any]] = [
        # Dark backing behind forward right wing's left quoin (`x=4, y=5..6`)
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},

        # Recessed Lower Left 4w Stone Stove-Room & Boiler Annex (`x=0..3, y=1..6`, baseline `y=6`)
        *_stone_parapet_deck(0, 2, 5, 1, timber_slabs, east_parapet=False),
        {"part": "wt_chimney_stone_2x2", "x": 1, "y": 1},
        *_terra_eave_span(0, 4, 4, right_cap=False),
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 5,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_mA",
        },
        {"part": "mc_win_cellar_grate_1w", "x": 1, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
        # Stacked sauna stove firewood logs on recessed front apron (`x=1..2, y=7`)!
        {"part": "c01_addon_firewood_2x1", "x": 1, "y": 7},

        # Forward Taller Right 6w Cozy Timber-Deck Sauna & Steam Bath (`x=4..9, y=0..7`, baseline `y=7`)
        *_stone_parapet_deck(4, 1, 6, 1, timber_slabs),
        {"part": "c15_roof_steam_vent_1x2", "x": 5, "y": 0},
        {"part": "c15_roof_steam_vent_1x2", "x": 8, "y": 0},
        {
            "macro": "wall_span",
            "x": 4, "y": 3, "w": 6,
            "left": "wt_wall_clap2f_l",
            "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
            "right": "wt_wall_clap2f_r",
        },
        {"part": "wt_win_timber_lit_2w", "x": 5, "y": 3},
        {"part": "wt_win_porthole_1w", "x": 8, "y": 3},
        {
            "macro": "band_span",
            "x": 4, "y": 5, "w": 6,
            "left": "wt_band_l", "mids": ["wt_band_m"], "right": "wt_band_r",
        },
        {"part": "c15_addon_lantern_string_2x1", "x": 5, "y": 5},
        {
            "macro": "wall_span",
            "x": 4, "y": 6, "w": 6,
            "left": "wt_wall_cobble1f_l",
            "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
            "right": "wt_wall_cobble1f_r",
        },
        {"part": "c15_sign_bath_wave_1x1", "x": 4, "y": 6},
        {"part": "cavity_double_2x2", "x": 5, "y": 6},
        {"part": "wt_win_timber_lit_2w", "x": 7, "y": 6},
        {"part": "addon_lantern_lit", "x": 9, "y": 6},
    ]
    buildings.append({
        "id": "c30_neighborhood_sauna_bath",
        "name": "동네 평지붕 증기 사우나·목욕탕",
        "enName": "Neighborhood Flat-Roof Steam Sauna & Bathhouse",
        "description": "장작더미와 돌 굴뚝이 놓인 후퇴 화실 옆으로 황동 증기 환기구 두 기와 목욕탕 물결 간판·연등 줄이 정겹게 빛나는 동네 목조·강돌 평지붕 증기 사우나·목욕탕.",
        "cat": "town",
        "interior": ["waiting_room"],
        "tags": [
            *COMMON_CARE_CIVIC_TAGS,
            "사우나", "목욕탕", "동네목욕탕", "증기탕", "한증막", "대중탕", "온천", "장작",
            "bath", "sauna", "bathhouse", "steam-bath", "public-bath", "spa",
        ],
        "width": 10,
        "height": 8,
        "stamps": st_08,
        "doorEvents": [_double_oak_door(5, 6)],
    })

    # =========================================================================
    # 9. `c30_veterinarian_cottage` — 동물 의원·수의사 오두막 (9x7, medium)
    #    Friendly stone & timber flat-roof vet cottage (`x=0..5, y=0..6`, baseline `y=6`)
    #    with `c30_sign_paw_healer_1x1` + Recessed Right 3w Open Animal Recovery Stall
    #    (`x=6..8, y=1..5`, baseline `y=5`) & outdoor horse water trough!
    # =========================================================================
    st_09: list[dict[str, Any]] = [
        # Dark backing behind forward cottage's right quoin (`x=5, y=4..5`)
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 4},

        # Recessed Right 3w Open Animal Care Stall Bay (`x=6..8, y=1..5`, baseline `y=5`)
        *_stone_parapet_deck(5, 1, 4, 1, timber_slabs, west_parapet=False),
        *_terra_eave_span(6, 3, 3, right_cap=True),
        {
            "macro": "wall_span",
            "x": 5, "y": 4, "w": 4,
            "left": "tg_wall_farm1f_mA",
            "mids": ["tg_wall_farm1f_mB", "tg_wall_farm1f_mA"],
            "right": "tg_wall_farm1f_r",
        },
        {"part": "c10_addon_open_stall_bay_3x2", "x": 6, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 2},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
        # Outdoor oak drinking trough & bucket right in front of animal stall (`x=7..8, y=6`)!
        {"part": "c10_addon_water_trough_2x1", "x": 7, "y": 6},

        # Forward Left 6w Friendly Stone & Timber Vet Cottage (`x=0..5, y=0..6`, baseline `y=6`)
        *_stone_parapet_deck(0, 1, 6, 2, timber_slabs, terracotta_parapet=True),
        {"part": "c01_chimney_brick_cottage_1x2", "x": 1, "y": 0},
        {"part": "c13_roof_potted_herbs_2x1", "x": 3, "y": 2},
        *_terra_eave_span(0, 4, 6, right_cap=True),
        {
            "macro": "wall_span",
            "x": 0, "y": 5, "w": 6,
            "left": "tg_wall_farm1f_l",
            "mids": ["tg_wall_farm1f_mA", "tg_wall_farm1f_mB"],
            "right": "tg_wall_farm1f_r",
        },
        {"part": "addon_lantern_lit", "x": 0, "y": 5},
        {"part": "tg_win_cottage_shutter_2w", "x": 1, "y": 5},
        {"part": "c30_sign_paw_healer_1x1", "x": 3, "y": 5},
        {"part": "cavity_single_1x2", "x": 4, "y": 5},
    ]
    buildings.append({
        "id": "c30_veterinarian_cottage",
        "name": "동물 의원·수의사 오두막",
        "enName": "Friendly Flat-Roof Veterinarian Cottage & Stall",
        "description": "발바닥·약초 문장 간판이 걸린 아늑한 석조·목조 평지붕 진료 오두막 옆으로, 여물통과 물구유를 갖춘 후퇴형 동물 회복 마구간 칸이 나란히 붙은 수의사 오두막.",
        "cat": "town",
        "interior": ["apothecary", "stable"],
        "tags": [
            *COMMON_CARE_CIVIC_TAGS,
            "수의사", "동물의원", "동물병원", "마의원", "가축진료소", "의원", "병원", "물구유",
            "veterinarian", "vet-clinic", "animal-healer", "clinic", "stable-clinic", "paw-sign",
        ],
        "width": 9,
        "height": 7,
        "stamps": st_09,
        "doorEvents": [_single_oak_door(4, 5)],
    })

    # =========================================================================
    # 10. `c30_midwife_garden_home` — 산파·치유사 화원 주택 (9x8, medium/large)
    #     Serene mossy-parapet 2F healer home (`x=0..4, y=0..7`, baseline `y=7`)
    #     with flowerboxes & climbing ivy + Recessed Right 4w Sunlit Botanical
    #     Glass Conservatory Bay (`x=5..8, y=2..6`, baseline `y=6`) & garden beds!
    # =========================================================================
    st_10: list[dict[str, Any]] = [
        # Dark backing behind forward left cottage's right quoin (`x=4, y=5..6`)
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},

        # Recessed Right 4w Sunlit Glass Conservatory Bay (`x=5..8, y=2..6`, baseline `y=6`)
        {"part": "c05_greenhouse_roof_l", "x": 5, "y": 2},
        {"part": "c05_greenhouse_roof_r", "x": 7, "y": 2},
        {"part": "c05_greenhouse_wall_2w", "x": 5, "y": 5},
        {"part": "c05_greenhouse_wall_2w", "x": 7, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        # Sunny garden flowerbed & medicinal herb planters on front conservatory apron (`y=7`)!
        {"part": "c01_addon_flowerbed_2x1", "x": 5, "y": 7},
        {"part": "c05_addon_herb_planters_2x1", "x": 7, "y": 7},

        # Forward Left 5w 2-Story Mossy-Parapet Healer Home (`x=0..4, y=0..7`, baseline `y=7`)
        *_stone_parapet_deck(0, 0, 5, 2, moss_slabs),
        {"part": "mc_chimney_1x2", "x": 1, "y": 0},
        {"part": "c13_roof_potted_herbs_2x1", "x": 2, "y": 1},
        {
            "macro": "wall_span",
            "x": 0, "y": 3, "w": 5,
            "left": "mc_wall_stucco2f_l",
            "mids": ["mc_wall_stucco2f_mA", "mc_wall_stucco2f_mB"],
            "right": "mc_wall_stucco2f_r",
        },
        {"part": "ci_win_green_flowerbox_2w", "x": 1, "y": 3},
        {"part": "ci_win_green_1w", "x": 3, "y": 3},
        {"part": "tc2_vine_climb_1x2", "x": 4, "y": 3},
        {
            "macro": "band_span",
            "x": 0, "y": 5, "w": 5,
            "left": "mc_band_l", "mids": ["mc_band_m"], "right": "mc_band_r",
        },
        {
            "macro": "wall_span",
            "x": 0, "y": 6, "w": 5,
            "left": "mc_wall_field1f_l",
            "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
            "right": "mc_wall_field1f_r",
        },
        {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 6},
        {"part": "tc_win_flowerbox_lit_2w", "x": 1, "y": 6},
        {"part": "cavity_single_1x2", "x": 3, "y": 6},
        {"part": "c14_sign_florist_1x1", "x": 4, "y": 6},
    ]
    buildings.append({
        "id": "c30_midwife_garden_home",
        "name": "산파·치유사 화원 주택",
        "enName": "Midwife & Herbal Healer's Conservatory Home",
        "description": "이끼 낀 판석 평지붕과 꽃상자 창문·담쟁이덩굴이 어우러진 온화한 2층 치유사 살림집 옆으로, 햇살 가득한 유리 약초 온실 별채와 화원이 이어진 산파·치유사 주택.",
        "cat": "town",
        "interior": ["house", "apothecary"],
        "tags": [
            *COMMON_CARE_CIVIC_TAGS,
            "산파", "치유사", "조산원", "약초사", "의원", "화원주택", "유리온실", "이끼난간",
            "midwife", "healer-home", "herbalist", "clinic", "conservatory", "garden-home",
        ],
        "width": 9,
        "height": 8,
        "stamps": st_10,
        "doorEvents": [_single_oak_door(3, 6)],
    })

    return buildings


def main() -> None:
    saved_parts = author_c30_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_medical_charity_civic_buildings()

    required_tags = {
        "병원", "의원", "학교", "기숙사", "고아원", "세탁소", "사우나", "수의사", "평지붕",
        "clinic", "school", "dormitory", "orphanage", "bath", "flatroof",
    }
    present_tags = {t for b in buildings for t in b["tags"]}
    missing = required_tags - present_tags
    assert not missing, f"Missing required category tags: {missing}"

    doc = emit_pack_outputs(
        "cat30_medical_charity_civic",
        "병원·학교·고아원·기숙사·목욕탕 10종",
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=2,
    )
    print(json.dumps({
        "status": "ok",
        "packSlug": doc["packSlug"],
        "newPartsCount": doc["newPartsCount"],
        "typesCount": doc["typesCount"],
        "unique2LayerTiles": doc["unique2LayerTiles"],
        "pvErrors": doc["pvErrors"],
        "overlapErrors": doc["overlapErrors"],
        "tiers": {b["id"]: b["tier"] for b in doc["buildings"]},
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
