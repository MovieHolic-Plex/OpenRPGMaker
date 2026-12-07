#!/usr/bin/env python3
"""Category 70 (`cat70_scholarly_campus_20` — 대학 캠퍼스·기숙사·중앙도서관·의과대학·박물관 20종) Builder.

Built strictly to the `building-gen-v2` 2-Layer Modular Architecture & Spatial Depth Laws (SD1~SD5):
  - SD1: Mandatory ±1~2 tile baseline depth offsets across all 20 campus buildings + vertical AO seams.
  - SD2: Unified roof palette cohesion & strict horizontal/vertical window grid alignment (`overlap == 0`).
  - SD3: True 3/4 orthographic volume on academic clock-belfry cupola, stepped lecture clerestory,
         pediments, domes & flat parapet roofs (zero steep 2D triangle pyramids).
  - SD4: Crisp `#026` stepped flat roofs (`deck_rows >= 2` => >= 23px visible 3/4 roof deck!) balanced with
         Oxbridge U-courtyard quads, Dutch stepped/bell gables, Parisian mansard studios, Mediterranean
         Socratic cloisters, cylindrical observatory towers & classical rotunda libraries.
  - SD5: True 2-layer separation (`pv=0`, `av=0`, `#000000=0px`, `pixelDiff=0`), hero-scale `24x32`
         animated doors, and rich Korean+English assistant tags (`cat: "town"`).

Authors 6 brand-new verified 16px signature parts (`c70_*`) via `save_verified_part`:
  1. `c70_crown_owl_scroll_pediment_4x2` — Carved owl-and-scroll academy crest marble pediment (`4x2`)
  2. `c70_win_fossil_showcase_2w`        — Museum prehistoric fossil skeleton & ammonite showcase window (`2x2`)
  3. `c70_ivy_brick_arch_cavity_2x2`     — Collegiate ivy-clad Flemish brick & limestone archway cavity (`2x2`)
  4. `c70_addon_sun_globe_statue_2x2`    — Brass campus sun-globe & armillary quad monument statue (`2x2`)
  5. `c70_crown_lecture_clerestory_4x2`  — Lecture-hall stepped copper & glass clerestory skylight (`4x2`)
  6. `c70_cupola_academic_clock_4x3`     — Academic bronze-bell cupola & university clock turret (`4x3`)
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

from building_gen.assemble import _expand_macro  # noqa: E402
from building_gen.catalog100_lib import (  # noqa: E402
    BGEN_ROOT,
    UnifiedPartLibrary,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)
from building_gen.combinator import LayeredTileAtlas  # noqa: E402

PACK_SLUG = "cat70_scholarly_campus_20"
PACK_TITLE = "Scholarly University Campus, Dormitories, Libraries, Colleges & Museums 20"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-Color Beodeul City Palette Tokens (`beodeul-city.json`, #000000=0px)
# =============================================================================

# Deep Slate / Wrought Iron / Granite Neutrals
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

# Sunlit Marble / Sandstone / Parchment / Cream Plaster Ramp
C_PL_SHD = pal_color("#867972")
C_PL_WARM_SH = pal_color("#9a8c81")
C_PL_MID = pal_color("#ad9d94")
C_PL_WARM = pal_color("#c8b5a8")
C_MARBLE_A = pal_color("#e5d4c3")
C_MARBLE_B = pal_color("#ebd5c5")
C_MARBLE_LT = pal_color("#f0d9c9")
C_MARBLE_HI = pal_color("#f4ddcc")

# Gold / Brass / Seasoned Oak / Terracotta Ramp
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

# Collegiate Brick / Burgundy / Crimson Accents
C_BRICK_OUT = pal_color("#341826")
C_PLUM_DK = pal_color("#4d2338")
C_BURGUNDY = pal_color("#5f2b45")
C_RED_DK = pal_color("#502120")
C_RED_MD = pal_color("#793130")
C_RED_BR = pal_color("#863736")
C_RED_LT = pal_color("#923b3a")
C_CRIMSON = pal_color("#a40100")

# Collegiate Ivy / Verdigris Copper / Botanical Greens
C_GRN0 = pal_color("#3f723e")
C_GRN1 = pal_color("#618c3b")
C_GRN2 = pal_color("#6e9943")
C_GRN3 = pal_color("#729c44")
C_GRN4 = pal_color("#84ab52")
C_GRN_HI = pal_color("#8bb14e")
C_TEAL_HI = pal_color("#3fa2ae")

CANONICAL_INTERIORS = {
    "classroom",
    "library",
    "study",
    "great_hall",
    "apothecary",
    "house",
    "waiting_room",
    "workshop",
    "printer",
}

COMMON_CAMPUS_TAGS = [
    "버들항",
    "대학",
    "캠퍼스",
    "아카데미",
    "학술",
    "학림원",
    "단차",
    "공간감",
    "beodeul",
    "university",
    "campus",
    "academy",
    "college",
    "scholarly",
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

    def to_overlay_image(self, label: str = "overlay") -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"{label}: sub-cell ({tx},{ty}) is 100% opaque; must keep transparent pixels for 2-layer upper"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 6 SIGNATURE SCHOLARLY CAMPUS 16px PARTS (`c70_*`)
# =============================================================================


def make_c70_crown_owl_scroll_pediment_4x2() -> Image.Image:
    """`c70_crown_owl_scroll_pediment_4x2` (`4x2`, `64x32`, role=`crown`):
    Carved Owl-and-Scroll Academy Crest Classical Marble Pediment!
    Features a true-3/4 raking white-marble & limestone cornice with flat top coping,
    corner brass scroll-urn acroteria, royal-indigo recessed tympanum, sculpted
    ivory-and-gold scholarly owl with spread wings, twin unfurled parchment scrolls
    sealed in crimson wax, and emerald laurel garlands.
    """
    cv = PixelCanvas(4, 2)

    # 1. Central Gilded Lamp-of-Knowledge Acroterion (`x=28..35, y=3..6`) + Corner Brass Urns
    cv.hline(30, 33, 3, C_WHITE)
    cv.px(31, 2, C_GOLD_HI)
    cv.px(32, 2, C_GOLD)
    cv.rect(29, 4, 34, 6, C_GOLD)
    cv.vline(29, 4, 6, C_GOLD_HI)
    cv.vline(34, 4, 6, C_BRONZE_SH)
    for ux in (4, 58):
        cv.hline(ux, ux + 1, 13, C_GOLD_HI if ux < 32 else C_GOLD)
        cv.hline(ux, ux + 1, 14, C_BRASS)
        cv.px(ux + 1, 15, C_BRONZE_SH)

    # 2. True 3/4 Classical Raking White-Marble Cornice & Recessed Indigo Tympanum (`x=2..61, y=7..25`)
    for ry in range(7, 26):
        if ry <= 16:
            span = 8 + int((ry - 7) * 2.45)  # 8 -> 30 (`x=2..61`)
        else:
            span = 30
        x0, x1 = 32 - span, 31 + span
        for rx in range(x0, x1 + 1):
            if ry <= 16 and (rx <= x0 + 2 or rx >= x1 - 2 or ry <= 9):
                if rx == x0 or ry == 7:
                    col = C_WHITE
                elif rx == x1:
                    col = C_IRON1
                elif rx < 32:
                    col = C_MARBLE_HI if ry % 2 == 0 else C_ALABASTER
                else:
                    col = C_LIMESTONE if ry % 2 == 0 else C_ASHLAR_A
            elif ry == 10 and x0 + 3 <= rx <= x1 - 3:
                col = C_IRON0  # deep raking cornice shadow
            elif rx <= x0 + 2 or rx >= x1 - 2:
                col = C_WHITE if rx == x0 else (C_IRON1 if rx == x1 else C_LIMESTONE)
            else:
                # Recessed royal indigo & slate stone tympanum field
                col = C_INDIGO_MD if (rx + ry) % 3 == 0 else C_INDIGO_DK
            cv.px(rx, ry, col)

    # 3. Sculpted Ivory & Gold Scholarly Owl with Outstretched Wings (`x=20..43, y=11..21`)
    # Owl ear tufts & head (`x=29..34, y=11..15`)
    cv.px(29, 11, C_GOLD_HI)
    cv.px(34, 11, C_GOLD)
    cv.hline(29, 34, 12, C_WHITE)
    cv.rect(29, 13, 34, 15, C_MARBLE_HI)
    # Bright golden owl eyes + bronze beak
    cv.px(30, 13, C_GOLD_HI)
    cv.px(30, 14, C_IRON0)
    cv.px(33, 13, C_GOLD)
    cv.px(33, 14, C_IRON0)
    cv.px(31, 14, C_GOLD)
    cv.px(32, 14, C_AMBER)
    cv.px(31, 15, C_BRASS)

    # Owl breast (`x=29..34, y=16..20`)
    cv.rect(29, 16, 34, 20, C_MARBLE_HI)
    cv.vline(29, 16, 19, C_WHITE)
    cv.vline(34, 16, 20, C_PL_WARM)
    for fy in (17, 19):
        cv.px(31, fy, C_BRASS)
        cv.px(32, fy, C_PL_MID)

    # Spread feathered wings (`x=21..28` left, `x=35..42` right, `y=14..19`)
    for step in range(8):
        lx = 28 - step
        rx = 35 + step
        top_y = 14 + step // 3
        bot_y = 19 - step // 2
        for wy in range(top_y, bot_y + 1):
            cv.px(lx, wy, C_WHITE if wy == top_y else (C_GOLD_HI if step % 2 == 0 else C_MARBLE_A))
            cv.px(rx, wy, C_MARBLE_HI if wy == top_y else (C_GOLD if step % 2 == 0 else C_LIMESTONE))

    # Golden talons gripping scroll bar (`y=21`)
    cv.px(30, 21, C_GOLD_HI)
    cv.px(33, 21, C_GOLD)

    # 4. Twin Unfurled Parchment Scrolls (`x=16..28` & `x=35..47, y=20..23`) + Emerald Laurel Sprigs
    cv.rect(17, 21, 28, 23, C_MARBLE_HI)
    cv.hline(17, 28, 21, C_WHITE)
    cv.vline(16, 20, 23, C_GOLD_HI)  # rolled left scroll cylinder
    cv.vline(17, 20, 23, C_BRASS)
    cv.hline(19, 26, 22, C_PL_SHD)   # inscribed Latin motto line
    cv.rect(24, 22, 25, 23, C_CRIMSON)  # crimson wax seal

    cv.rect(35, 21, 46, 23, C_MARBLE_B)
    cv.hline(35, 46, 21, C_MARBLE_HI)
    cv.vline(46, 20, 23, C_GOLD)     # rolled right scroll cylinder
    cv.vline(47, 20, 23, C_BRONZE_SH)
    cv.hline(37, 44, 22, C_PL_SHD)
    cv.rect(38, 22, 39, 23, C_CRIMSON)

    # Emerald laurel garlands in outer tympanum corners (`x=10..15` & `x=48..53, y=20..23`)
    for lx, ly in ((10, 22), (11, 21), (12, 22), (13, 21), (14, 20)):
        cv.px(lx, ly, C_GRN_HI)
        cv.px(lx, ly + 1, C_GRN1)
    for rx, ry in ((49, 20), (50, 21), (51, 22), (52, 21), (53, 22)):
        cv.px(rx, ry, C_GRN3)
        cv.px(rx, ry + 1, C_GRN0)

    # 5. Classical Dentil Entablature Base (`x=2..61, y=25..28`) + Contact Shadow (`y=28`)
    cv.hline(2, 61, 25, C_WHITE)
    for dx in range(3, 61):
        cv.px(dx, 26, C_ALABASTER if dx % 2 == 0 else C_STONE_MID)
    cv.hline(2, 61, 27, C_LIMESTONE)
    cv.hline(3, 61, 28, C_IRON0)

    return cv.to_overlay_image("c70_crown_owl_scroll_pediment_4x2")


def make_c70_win_fossil_showcase_2w() -> Image.Image:
    """`c70_win_fossil_showcase_2w` (`2x2`, `32x32`, role=`window`):
    Museum Prehistoric Fossil Skeleton & Golden Ammonite Showcase Window!
    Polished mahogany & dressed-limestone museum vitrine frame with brass plaque lintel,
    articulated ivory prehistoric skull & ribcage fossil mounted on brass armature (left bay),
    and a golden-ochre spiral ammonite & fern slab (right bay) behind specular museum glass.
    """
    cv = PixelCanvas(2, 2)

    # 1. Dressed-Limestone Museum Cornice Lintel (`x=2..29, y=1..4`) + Brass Gallery Plaque
    cv.hline(2, 29, 1, C_WHITE)
    cv.rect(2, 2, 29, 3, C_LIMESTONE)
    cv.hline(2, 16, 2, C_MARBLE_HI)
    cv.rect(11, 2, 20, 3, C_BRASS)
    cv.hline(12, 19, 2, C_GOLD_HI)
    cv.hline(3, 29, 4, C_IRON0)

    # 2. Seasoned Mahogany & Limestone Pilaster Jambs (`x=3..4` & `x=27..28, y=5..26`)
    cv.vline(3, 5, 26, C_MARBLE_HI)
    cv.vline(4, 5, 26, C_WOOD3)
    cv.vline(27, 5, 26, C_WOOD2)
    cv.vline(28, 5, 26, C_STONE_MID)
    cv.vline(29, 4, 29, C_IRON0)

    # 3. Deep Velvet-Indigo & Slate Museum Vitrine Interior (`x=5..26, y=5..25`)
    for ry in range(5, 26):
        for rx in range(5, 27):
            if rx == 18:
                col = C_BRASS if ry % 4 != 0 else C_GOLD_HI  # brass showcase divider mullion
            elif ry <= 7:
                # Warm overhead museum spotlight wash
                col = C_INDIGO_MD if (rx + ry) % 2 == 0 else C_SLATE_DK
            elif ry >= 23:
                # Red-velvet & mahogany exhibition plinth deck
                col = C_BURGUNDY if ry == 23 else C_WOOD2
            else:
                col = C_NAVY0 if rx > 11 else C_INDIGO_DK
            cv.px(rx, ry, col)

    # 4. Left Bay (`x=6..17, y=7..24`): Articulated Ivory Prehistoric Beast Skull & Ribcage Skeleton!
    # Brass mounting rod (`x=12, y=13..23`) + ivory museum label card (`x=7..9, y=24`)
    cv.vline(12, 14, 23, C_BRONZE_SH)
    cv.hline(7, 9, 24, C_WHITE)

    # Prehistoric theropod/reptile fossil skull facing left (`x=6..11, y=7..12`)
    cv.hline(7, 11, 7, C_WHITE)
    cv.rect(6, 8, 11, 10, C_MARBLE_HI)
    cv.px(6, 8, C_WHITE)        # snout bridge
    cv.rect(9, 8, 10, 9, C_NAVY0)  # hollow fossil orbit socket!
    cv.px(7, 9, C_NAVY0)        # nasal fenestra
    cv.hline(6, 10, 10, C_LIMESTONE)
    # Serrated ivory fossil teeth (`y=11`) + lower mandible (`y=12`)
    cv.px(6, 11, C_WHITE)
    cv.px(8, 11, C_WHITE)
    cv.px(10, 11, C_MARBLE_A)
    cv.hline(7, 11, 12, C_MARBLE_B)

    # Curved vertebral spine (`(11,11) -> (16,19)`) + 4 articulated fossil ribs (`y=13..20`)
    for step in range(8):
        sx = 11 + (step * 5) // 7
        sy = 12 + step
        cv.px(sx, sy, C_WHITE if step % 2 == 0 else C_MARBLE_HI)
    for rib_y, rib_x0, rib_x1 in ((13, 9, 14), (15, 8, 15), (17, 9, 16), (19, 11, 16)):
        cv.hline(rib_x0, rib_x1, rib_y, C_MARBLE_HI)
        cv.px(rib_x0, rib_y + 1, C_LIMESTONE)
    # Fossil hind leg femur/tibia rising from plinth (`x=14..15, y=19..23`)
    cv.vline(14, 19, 22, C_WHITE)
    cv.hline(13, 15, 23, C_MARBLE_A)

    # 5. Right Bay (`x=19..26, y=8..24`): Coiled Golden-Ochre Ammonite Spiral & Fossil Leaf Slab!
    # Coiled ammonite shell (`x=20..25, y=9..15`)
    cv.hline(21, 24, 9, C_GOLD_HI)
    cv.rect(20, 10, 25, 14, C_BRASS)
    cv.hline(21, 24, 15, C_OCHRE)
    cv.vline(20, 10, 14, C_GOLD_HI)
    cv.vline(25, 10, 14, C_BRONZE_SH)
    # Inner ammonite spiral suture chambers
    cv.px(22, 11, C_GOLD_HI)
    cv.px(23, 11, C_GOLD)
    cv.px(23, 12, C_WOOD3)     # spiral center umbilicus
    cv.px(22, 12, C_GOLD)
    cv.px(21, 13, C_MARBLE_HI)
    cv.px(24, 13, C_OCHRE)
    cv.vline(22, 15, 17, C_IRON2)  # brass stand stem

    # Lower stone matrix tablet with emerald/ochre fossil fern (`x=20..25, y=19..23`)
    cv.rect(20, 19, 25, 22, C_LIMESTONE)
    cv.hline(20, 24, 19, C_MARBLE_HI)
    cv.px(22, 20, C_WOOD4)
    cv.px(21, 21, C_WOOD4)
    cv.px(23, 21, C_BRONZE_SH)
    cv.px(22, 22, C_WOOD3)

    # 6. Crisp Diagonal Museum Glass Specular Glints + Stepped Limestone Sill (`y=26..30`)
    for gx, gy in ((6, 6), (7, 5), (20, 6), (21, 5), (20, 7)):
        cv.px(gx, gy, C_LAVENDER if gx > 18 else C_WHITE)

    cv.hline(2, 29, 26, C_WHITE)
    cv.hline(2, 29, 27, C_LIMESTONE)
    cv.hline(17, 29, 27, C_STONE_LT)
    cv.hline(3, 29, 28, C_IRON1)
    for cx in (5, 16, 25):
        cv.rect(cx, 28, cx + 1, 29, C_IRON0)
    cv.hline(4, 29, 29, C_IRON0)

    return cv.to_overlay_image("c70_win_fossil_showcase_2w")


def make_c70_ivy_brick_arch_cavity_2x2() -> Image.Image:
    """`c70_ivy_brick_arch_cavity_2x2` (`2x2`, `32x32`, role=`door_cavity`):
    Collegiate Ivy-Clad Flemish Red-Brick & Limestone Archway Cavity!
    Alternating warm red-brick & dressed-limestone quoin voussoirs, carved academic
    shield keystone, lush climbing emerald ivy cascading down the arch shoulders,
    and a dark recessed portal cavity (`x=7..24, y=4..30`) tailored to `door_arch_iron_f0`.
    """
    cv = PixelCanvas(2, 2)

    # 1. Semicircular Brick & Limestone Voussoir Arch Ring (`x=2..29, y=1..9`)
    for ry in range(2, 10):
        half = min(14, 8 + (ry - 2))
        x0, x1 = 16 - half, 15 + half
        for rx in range(x0, x1 + 1):
            if 13 <= rx <= 18 and ry <= 5:
                # Carved limestone collegiate shield keystone
                col = C_WHITE if rx <= 15 else C_LIMESTONE
            elif rx == x0:
                col = C_MARBLE_HI if ry % 3 == 0 else C_RED_LT
            elif rx == x1:
                col = C_BRICK_OUT
            elif ((rx - x0) // 3 + ry // 2) % 3 == 0:
                # Alternating dressed-limestone arch voussoir stone
                col = C_MARBLE_HI if rx < 16 else C_LIMESTONE
            else:
                # Warm Flemish collegiate red brick
                col = C_RED_LT if rx < 13 else (C_RED_BR if rx < 20 else C_RED_MD)
            cv.px(rx, ry, col)

    # Proud keystone crown & golden university crest pip (`x=13..18, y=1..4`)
    cv.hline(13, 18, 1, C_WHITE)
    cv.rect(15, 2, 16, 3, C_GOLD)
    cv.px(15, 2, C_GOLD_HI)
    cv.px(15, 4, C_BLUE_HI)
    cv.px(16, 4, C_INDIGO_MD)

    # 2. Flemish Red-Brick & Alternating Limestone Quoin Jambs (`x=2..6` West, `x=25..29` East, `y=10..29`)
    for ry in range(10, 30):
        course = (ry - 10) // 4
        is_mortar = (ry - 10) % 4 == 3
        is_quoin = course % 2 == 1
        # West jamb (`x=2..6`)
        for x in range(2, 7):
            if is_mortar:
                col = C_PL_MID if is_quoin else C_RED_DK
            elif is_quoin and x <= 5:
                col = C_WHITE if x == 2 else C_MARBLE_HI
            else:
                col = C_CLAY if x == 2 else (C_RED_LT if x <= 4 else C_RED_BR)
            cv.px(x, ry, col)
        # East jamb (`x=25..29`)
        for x in range(25, 30):
            if is_mortar:
                col = C_STONE_MID if is_quoin else C_BRICK_OUT
            elif is_quoin and x >= 26:
                col = C_IRON1 if x == 29 else C_LIMESTONE
            else:
                col = C_RED_BR if x <= 26 else (C_RED_MD if x <= 28 else C_RED_DK)
            cv.px(x, ry, col)
    cv.vline(30, 8, 30, C_IRON0)  # crisp east drop shadow

    # 3. Deep Recessed Portal Cavity (`x=7..24, y=4..30`) matching `door_arch_iron_f0` (`7..24, 4..28`)!
    for ry in range(4, 29):
        if ry == 4:
            cx0, cx1 = 11, 20
        elif ry == 5:
            cx0, cx1 = 9, 22
        elif ry == 6:
            cx0, cx1 = 8, 23
        else:
            cx0, cx1 = 7, 24
        for cx in range(cx0, cx1 + 1):
            if cx == cx0 or ry == 4:
                col = C_IRON0
            else:
                col = C_NAVY0 if (cx + ry) % 4 != 0 else C_INDIGO_DK
            cv.px(cx, ry, col)

    # Grounded Dressed-Stone Threshold Step (`x=2..29, y=29..30`)
    cv.hline(2, 29, 29, C_ALABASTER)
    cv.hline(17, 29, 29, C_STONE_LT)
    cv.hline(2, 30, 30, C_IRON0)

    # 4. Lush Climbing Collegiate Emerald Ivy Vines (`x=2..9, y=3..23` & `x=22..29, y=3..16`)
    ivy_left = [
        (5, 3, C_GRN_HI), (6, 3, C_GRN4), (4, 4, C_GRN_HI), (5, 4, C_GRN3), (7, 4, C_GRN1),
        (3, 5, C_GRN_HI), (4, 5, C_GRN3), (6, 5, C_GRN0), (8, 5, C_GRN4),
        (2, 6, C_GRN4), (3, 6, C_GRN2), (5, 6, C_GRN_HI), (6, 6, C_GRN1),
        (2, 7, C_GRN_HI), (4, 7, C_GRN0), (5, 7, C_GRN3), (3, 8, C_GRN_HI), (4, 8, C_GRN2),
        (2, 9, C_GRN3), (3, 9, C_GRN0), (5, 9, C_GRN4), (2, 10, C_GRN_HI), (4, 10, C_GRN1),
        (3, 11, C_GRN3), (4, 11, C_GRN0), (2, 12, C_GRN4), (3, 12, C_GRN_HI),
        (3, 13, C_GRN2), (5, 13, C_GRN4), (2, 14, C_GRN1), (4, 14, C_GRN_HI),
        (3, 15, C_GRN0), (4, 16, C_GRN3), (3, 17, C_GRN_HI), (2, 18, C_GRN2),
        (4, 18, C_GRN0), (3, 19, C_GRN4), (3, 20, C_GRN1), (4, 21, C_GRN3), (3, 22, C_GRN0),
    ]
    ivy_right = [
        (24, 3, C_GRN4), (25, 4, C_GRN_HI), (26, 4, C_GRN2), (23, 5, C_GRN3),
        (26, 5, C_GRN1), (27, 5, C_GRN0), (25, 6, C_GRN4), (27, 6, C_GRN2), (28, 6, C_GRN0),
        (26, 7, C_GRN3), (28, 7, C_GRN1), (27, 8, C_GRN_HI), (28, 8, C_GRN0),
        (26, 9, C_GRN2), (28, 9, C_GRN3), (27, 10, C_GRN1), (29, 10, C_GRN0),
        (27, 11, C_GRN4), (28, 12, C_GRN2), (27, 13, C_GRN0), (28, 14, C_GRN3), (28, 15, C_GRN0),
    ]
    for ix, iy, ic in ivy_left + ivy_right:
        cv.px(ix, iy, ic)
    # Tiny collegiate autumn berry accents on ivy
    cv.px(4, 6, C_CRIMSON)
    cv.px(3, 14, C_RED_LT)
    cv.px(27, 7, C_RED_LT)

    return cv.to_overlay_image("c70_ivy_brick_arch_cavity_2x2")


def make_c70_addon_sun_globe_statue_2x2() -> Image.Image:
    """`c70_addon_sun_globe_statue_2x2` (`2x2`, `32x32`, role=`prop_addon`):
    Brass Campus Sun-Globe & Armillary Quad Monument Statue!
    Stepped pale-limestone & granite quad pedestal with royal-indigo academic motto plaque,
    twin bronze scroll consoles, and a gleaming 3D gilded-brass & azure celestial/terrestrial
    campus globe encircled by a tilted meridian ring and crowned by a golden sun-starburst finial.
    """
    cv = PixelCanvas(2, 2)

    # 1. Stepped Limestone & Granite Quad Plinth (`x=5..26, y=20..29`) + Shadow (`y=30`)
    cv.hline(6, 27, 30, C_IRON0)
    cv.vline(27, 23, 30, C_IRON0)
    # Bottom granite step (`x=5..26, y=27..29`)
    cv.rect(5, 27, 26, 29, C_ASHLAR_A)
    cv.hline(5, 25, 27, C_WHITE)
    cv.hline(5, 26, 29, C_IRON2)
    # Sculpted limestone pedestal die (`x=8..23, y=21..26`) + cornice cap (`y=20`)
    cv.hline(7, 24, 20, C_WHITE)
    cv.px(24, 20, C_STONE_LT)
    cv.rect(8, 21, 23, 26, C_LIMESTONE)
    cv.vline(8, 21, 26, C_MARBLE_HI)
    cv.vline(23, 21, 26, C_STONE_MID)
    # Bronze scroll side consoles (`x=7, 24, y=22..25`)
    cv.vline(7, 22, 25, C_GOLD_HI)
    cv.vline(24, 22, 25, C_BRONZE_SH)
    # Engraved royal-indigo & gold university motto plaque (`x=11..20, y=22..25`)
    cv.rect(11, 22, 20, 25, C_INDIGO_DK)
    cv.hline(12, 19, 23, C_GOLD_HI)
    cv.hline(13, 18, 24, C_BRASS)

    # 2. Cast-Bronze Meridian Cradle & Turned Pedestal Neck (`x=11..20, y=17..19`)
    cv.rect(14, 18, 17, 19, C_BRASS)
    cv.vline(14, 18, 19, C_GOLD_HI)
    cv.vline(17, 18, 19, C_WOOD3)
    cv.hline(11, 20, 17, C_GOLD)
    cv.px(10, 16, C_GOLD_HI)
    cv.px(21, 16, C_BRONZE_SH)

    # 3. 3D Brass & Azure Terrestrial/Celestial Sun-Globe (`cx=15.5, cy=10.5`, `r=5.8`)
    cx, cy = 15.5, 10.5
    for py in range(5, 17):
        for px in range(9, 23):
            dx, dy = px - cx, py - cy
            dist = math.hypot(dx, dy)
            if dist <= 5.9:
                if dist >= 5.0:
                    # Crisp dark-bronze / slate sphere contour so pale globe pops on any background
                    col = C_GOLD_HI if (dx < -1.5 and dy < -1.5) else (C_WOOD2 if dx > 0 else C_BRONZE_SH)
                else:
                    # Golden-parchment continents vs azure-teal oceans!
                    continent = (
                        (-3.5 <= dx <= 1.2 and -3.2 <= dy <= 0.5)
                        or (0.8 <= dx <= 4.0 and -0.5 <= dy <= 3.2)
                        or (-2.5 <= dx <= -0.5 and 1.2 <= dy <= 3.5)
                    )
                    if dx < -1.8 and dy < -1.8:
                        col = C_WHITE if continent else C_LAVENDER
                    elif continent:
                        col = C_GOLD_HI if dx < 0.5 else (C_GOLD if dy < 1.5 else C_BRASS)
                    else:
                        col = C_TEAL_HI if dx < 0 else (C_BLUE_LIT if dy < 1.5 else C_INDIGO_MD)
                cv.px(px, py, col)

    # Tilted Gilded-Brass Equatorial & Meridian Ring (`rx=8.2, ry=3.0`, tilt `-20 deg`)
    tilt = math.radians(-20)
    for deg in range(0, 360, 5):
        rad = math.radians(deg)
        rx0, ry0 = 8.2 * math.cos(rad), 3.0 * math.sin(rad)
        gx = int(round(cx + rx0 * math.cos(tilt) - ry0 * math.sin(tilt)))
        gy = int(round(cy + rx0 * math.sin(tilt) + ry0 * math.cos(tilt)))
        if math.sin(rad) >= -0.15:  # front half of brass ring passes across globe!
            cv.px(gx, gy, C_WHITE if gx <= 12 else (C_GOLD_HI if gx <= 17 else C_GOLD))
            cv.px(gx, gy + 1, C_WOOD2)
        elif math.hypot(gx - cx, gy - cy) > 5.8:
            cv.px(gx, gy, C_BRASS)

    # Outer Right Brass Meridian Arc (`x=22..24, y=5..15`)
    for my in range(6, 16):
        mx = 23 if 8 <= my <= 13 else 22
        cv.px(mx, my, C_GOLD if my <= 10 else C_BRASS)
        cv.px(mx + 1, my, C_IRON0)

    # 4. Radiant Golden Sun-Starburst Finial at North Pole (`x=13..18, y=1..4`)
    cv.hline(15, 16, 1, C_WHITE)
    cv.hline(14, 17, 2, C_GOLD_HI)
    cv.px(13, 2, C_GOLD)
    cv.px(18, 2, C_GOLD)
    cv.hline(15, 16, 3, C_GOLD)
    cv.hline(14, 17, 4, C_BRASS)

    return cv.to_overlay_image("c70_addon_sun_globe_statue_2x2")


def make_c70_crown_lecture_clerestory_4x2() -> Image.Image:
    """`c70_crown_lecture_clerestory_4x2` (`4x2`, `64x32`, role=`crown`):
    Lecture-Hall Stepped Copper & Glass Clerestory Skylight (SD3 True 3/4 Volume)!
    Molded limestone rooftop curb, 5-bay wrought-iron mullioned clerestory window wall
    glowing with warm amber lecture-hall lamps below and sky-teal glass above, topped by
    a gentle-bevel (`6px`) standing-seam verdigris-copper & skylight roof (`9px` 3/4 deck)
    and a gilded brass ventilation ridge crest.
    """
    cv = PixelCanvas(4, 2)

    # 1. Crisp Rooftop Cast Shadow (`x=4..60, y=29` + `x=60, y=15..29`)
    cv.hline(4, 60, 29, C_IRON0)
    cv.vline(60, 15, 29, C_IRON0)

    # 2. Molded Pale-Limestone & Copper Flashing Curb (`x=3..59, y=25..28`)
    cv.rect(3, 25, 59, 28, C_LIMESTONE)
    cv.hline(3, 59, 25, C_WHITE)
    cv.hline(3, 45, 26, C_MARBLE_HI)
    cv.hline(3, 59, 28, C_IRON2)
    cv.vline(3, 25, 28, C_WHITE)
    cv.vline(59, 25, 28, C_IRON1)

    # 3. 5-Bay Vertical Wrought-Iron & Bronze Clerestory Window Box (`x=4..58, y=15..24`)
    cv.rect(4, 15, 58, 24, C_IRON1)
    cv.hline(4, 58, 15, C_IRON0)  # deep eave soffit shadow
    mullions = (4, 5, 15, 16, 26, 27, 36, 37, 47, 48, 57, 58)
    for mx in mullions:
        cv.vline(mx, 16, 24, C_SLATE_LT if mx in (4, 15, 26, 36, 47) else C_IRON0)

    bays = [(6, 14), (17, 25), (28, 35), (38, 46), (49, 56)]
    for bx0, bx1 in bays:
        for y in range(16, 25):
            for x in range(bx0, bx1 + 1):
                if y == 19:
                    col = C_BRASS if (x - bx0) % 2 == 0 else C_IRON2  # brass transom bar
                elif y >= 20:
                    # Warm golden lecture-hall chandelier glow visible through lower clerestory!
                    lx = x - bx0
                    if 2 <= lx <= (bx1 - bx0 - 2) and y in (21, 22):
                        col = C_GOLD_HI if y == 21 else C_GOLD
                    elif y == 24:
                        col = C_WOOD3
                    else:
                        col = C_AMBER if (x + y) % 2 == 0 else C_OCHRE
                else:
                    # Cool sky & lavender glass specular reflection in upper panes (`y=16..18`)
                    diag = (x - bx0) + (y - 16)
                    if diag in (2, 3):
                        col = C_WHITE if diag == 2 else C_LAVENDER
                    else:
                        col = C_TEAL_HI if x < 32 else C_BLUE_LIT
                cv.px(x, y, col)

    # 4. Gentle 3/4 Standing-Seam Copper & Skylight Roof (`y=6..14`, gentle 6px bevel `x=3..59` -> `x=9..53`, SD3!)
    for y in range(6, 15):
        inset = ((14 - y) * 6) // 8
        xl, xr = 3 + inset, 59 - inset
        for x in range(xl, xr + 1):
            if y == 14:
                col = C_GOLD_HI if x < 32 else C_BRASS  # brass eave fascia drip edge
            elif x == xl:
                col = C_ASHLAR_A
            elif x == xr:
                col = C_IRON0
            elif x in (15, 16, 26, 27, 36, 37, 47, 48):
                # Standing oxidized-copper roof seams aligned with mullions below!
                col = C_ASHLAR_A if x in (15, 26, 36, 47) else C_PATINA_DK
            elif 8 <= y <= 12 and ((inset + 5) <= x <= 13 or 18 <= x <= 24 or 29 <= x <= 34 or 39 <= x <= 45 or 50 <= x <= (xr - 3)):
                # Recessed 3/4 pitched glass roof skylights!
                shimmer = (x + y * 2) % 7
                if shimmer == 0:
                    col = C_WHITE
                elif shimmer == 1:
                    col = C_LAVENDER
                else:
                    col = C_TEAL_HI if y <= 10 else C_BLUE_LIT
            else:
                col = C_PATINA_MD if (x + y) % 3 != 0 else C_PATINA_DK
            cv.px(x, y, col)

    # 5. Horizontal Gilded-Brass Ventilation Ridge Crest & Finials (`x=9..53, y=3..5`)
    cv.hline(9, 53, 5, C_GOLD)
    cv.hline(10, 52, 4, C_GOLD_HI)
    for fx in (10, 31, 52):
        cv.px(fx, 3, C_WHITE if fx <= 31 else C_GOLD_HI)
        cv.px(fx + 1, 3, C_GOLD)

    return cv.to_overlay_image("c70_crown_lecture_clerestory_4x2")


def make_c70_cupola_academic_clock_4x3() -> Image.Image:
    """`c70_cupola_academic_clock_4x3` (`4x3`, `64x48`, role=`crown`):
    Academic Bell-Cupola & University Clock Turret!
    True 3/4 verdigris-copper & blue-slate domed cupola roof (`y=5..16`, `12px` 3/4 deck +
    brass armillary weathervane `y=1..4`), open 4-post stone-and-oak belfry (`y=17..30`)
    with swinging bronze lecture bell (keeping open-air transparency across all 4 cells of `ty=1`!),
    and a dressed-limestone clock-drum base (`y=31..45`) with circular ivory-and-gold
    university clockface (keeping `y=46..47` transparent across `ty=2`!).
    """
    cv = PixelCanvas(4, 3)

    # 1. Brass Armillary Weathervane Finial (`x=27..36, y=1..4`)
    cv.hline(31, 32, 1, C_WHITE)
    cv.hline(27, 36, 2, C_GOLD_HI)
    cv.px(36, 2, C_GOLD)
    cv.hline(30, 33, 3, C_GOLD)
    cv.hline(28, 35, 4, C_BRASS)

    # 2. True 3/4 Verdigris-Copper & Blue-Slate Cupola Roof (`x=6..57, y=5..16`, 12px 3/4 volume!)
    cv.hline(18, 45, 5, C_WHITE)
    cv.hline(16, 47, 6, C_ASHLAR_A)
    cv.hline(32, 47, 6, C_PATINA_MD)
    cv.hline(15, 48, 7, C_GOLD_HI)
    cv.hline(33, 48, 7, C_BRASS)

    for ry in range(8, 16):
        grow = int((ry - 7) * 1.15)  # 1..9 -> x0=6..57
        x0 = max(6, 15 - grow)
        x1 = min(57, 48 + grow)
        for rx in range(x0, x1 + 1):
            if rx == x0:
                col = C_ASHLAR_A if ry <= 12 else C_PATINA_MD
            elif rx == x1:
                col = C_IRON0
            elif (rx - 8) % 6 == 0:
                col = C_GOLD_HI if (rx < 32 and ry <= 11) else (C_BRASS if rx < 38 else C_PATINA_DK)
            else:
                if rx < 24:
                    col = C_TEAL_HI if (rx + ry) % 3 == 0 else C_PATINA_MD
                elif rx < 40:
                    col = C_PATINA_MD if (rx + ry) % 2 == 0 else C_PATINA_DK
                else:
                    col = C_SLATE_DK if (rx + ry) % 2 == 0 else C_IRON1
            cv.px(rx, ry, col)

    # Molded limestone & brass eave cornice (`y=16`)
    cv.hline(6, 57, 16, C_MARBLE_HI)
    cv.hline(33, 57, 16, C_LIMESTONE)
    cv.px(57, 16, C_IRON1)

    # 3. Open 4-Post Limestone & Oak Academic Belfry (`y=17..30`)
    #    West pier `x=9..14`, East pier `x=49..54`; `x=16..25` & `x=38..47` stay open sky!
    for px0, is_east in ((9, False), (49, True)):
        cv.vline(px0, 17, 30, C_WHITE if not is_east else C_LIMESTONE)
        cv.vline(px0 + 1, 17, 30, C_MARBLE_HI if not is_east else C_STONE_LT)
        cv.vline(px0 + 2, 17, 30, C_LIMESTONE if not is_east else C_STONE_MID)
        cv.vline(px0 + 3, 17, 30, C_STONE_LT if not is_east else C_IRON2)
        cv.vline(px0 + 4, 17, 30, C_WOOD3 if not is_east else C_IRON1)
        cv.vline(px0 + 5, 17, 30, C_IRON0)

    cv.hline(15, 19, 17, C_IRON0)
    cv.hline(44, 48, 17, C_IRON0)
    cv.hline(15, 17, 18, C_STONE_MID)
    cv.hline(46, 48, 18, C_IRON2)

    # Swinging Gleaming Bronze Lecture Bell Centered at `x=26..37, y=17..28`
    cv.hline(25, 38, 17, C_IRON1)
    cv.rect(30, 17, 33, 18, C_GOLD)
    cv.hline(28, 35, 19, C_BRASS)
    cv.rect(27, 20, 36, 23, C_GOLD)
    cv.vline(27, 20, 23, C_WHITE)
    cv.vline(28, 20, 23, C_GOLD_HI)
    cv.vline(35, 20, 23, C_BRASS)
    cv.vline(36, 20, 23, C_BRONZE_SH)
    cv.hline(26, 37, 24, C_GOLD_HI)
    cv.hline(32, 37, 24, C_BRASS)
    cv.hline(26, 37, 25, C_GOLD)
    cv.px(37, 25, C_WOOD2)
    cv.px(31, 26, C_WHITE)
    cv.px(32, 26, C_GOLD)
    cv.px(31, 27, C_IRON0)

    # 4. Dressed-Limestone Clock-Drum Base (`x=7..56, y=31..44`) + Centered University Clockface (`cx=31.5, cy=37.5`)!
    cv.hline(7, 56, 31, C_WHITE)
    cv.hline(33, 56, 31, C_LIMESTONE)
    cv.rect(8, 32, 55, 43, C_LIMESTONE)
    cv.rect(9, 32, 28, 43, C_MARBLE_HI)
    cv.vline(8, 32, 43, C_WHITE)
    cv.vline(14, 33, 42, C_PL_MID)
    cv.vline(49, 33, 42, C_STONE_MID)
    cv.vline(55, 32, 43, C_IRON1)
    # Flanking bronze scroll shields (`x=17..20` & `x=43..46, y=35..40`)
    cv.rect(17, 35, 20, 40, C_BRASS)
    cv.hline(17, 19, 35, C_GOLD_HI)
    cv.rect(18, 36, 19, 39, C_INDIGO_DK)
    cv.rect(43, 35, 46, 40, C_BRONZE_SH)
    cv.hline(43, 45, 35, C_GOLD)
    cv.rect(44, 36, 45, 39, C_INDIGO_DK)

    ccx, ccy = 31.5, 37.5
    for py in range(32, 44):
        for px in range(25, 39):
            dist = math.hypot(px - ccx, py - ccy)
            if dist <= 5.6:
                if dist >= 4.3:
                    col = C_GOLD_HI if (px < 32 and py < 38) else (C_GOLD if px < 34 else C_BRONZE_SH)
                else:
                    col = C_WHITE if (px + py) % 3 != 0 else C_MARBLE_HI
                cv.px(px, py, col)
    for hx, hy in ((31, 34), (32, 34), (31, 41), (28, 37), (35, 37)):
        cv.px(hx, hy, C_INDIGO_MD)
    cv.px(31, 37, C_IRON0)
    cv.px(32, 37, C_GOLD)
    cv.px(30, 36, C_IRON0)
    cv.px(29, 35, C_IRON0)
    cv.px(33, 36, C_IRON0)
    cv.px(34, 35, C_IRON0)

    cv.hline(7, 56, 44, C_IRON2)
    cv.hline(8, 57, 45, C_IRON0)
    cv.vline(57, 32, 45, C_IRON0)

    return cv.to_overlay_image("c70_cupola_academic_clock_4x3")


def author_c70_parts() -> list[Path]:
    """Author and strictly verify all 6 `c70_*` signature 16px scholarly campus parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    for stale in PARTS_DIR.glob("*.png"):
        stale.unlink()

    specs: list[tuple[str, Image.Image]] = [
        ("c70_crown_owl_scroll_pediment_4x2.png", make_c70_crown_owl_scroll_pediment_4x2()),
        ("c70_win_fossil_showcase_2w.png", make_c70_win_fossil_showcase_2w()),
        ("c70_ivy_brick_arch_cavity_2x2.png", make_c70_ivy_brick_arch_cavity_2x2()),
        ("c70_addon_sun_globe_statue_2x2.png", make_c70_addon_sun_globe_statue_2x2()),
        ("c70_crown_lecture_clerestory_4x2.png", make_c70_crown_lecture_clerestory_4x2()),
        ("c70_cupola_academic_clock_4x3.png", make_c70_cupola_academic_clock_4x3()),
    ]
    saved: list[Path] = []
    for fname, im in specs:
        saved.append(save_verified_part(im, PARTS_DIR / fname))
    return saved


# =============================================================================
# PART B — FULL-WIDTH WALL / ROOF / DOOR HELPERS (ZERO OVERHANGS, >=23px DECKS)
# =============================================================================

# Every wall style in `WALL_SETS` below is 100% full-width (`x=0..15`, `op=1.00`)
# so flat-roof parapets and gables never overhang wall edges and wing joints never leave grass slits!
WALL_SETS: dict[str, tuple[str, list[str], str]] = {
    "stone": ("ge_wall_stone_l", ["ge_wall_stone_mA", "ge_wall_stone_mB"], "ge_wall_stone_r"),
    "plinth": ("ge_wall_plinth_l", ["ge_wall_plinth_m"], "ge_wall_plinth_r"),
    "timber2f": ("ge_wall_timber_l", ["ge_wall_timber_c"], "ge_wall_timber_r"),
    "timber1f": ("ge_wall_timber1f_l", ["ge_wall_timber1f_c"], "ge_wall_timber1f_r"),
    "sandstone": ("cf_wall_sandstone_l", ["cf_wall_sandstone_mA", "cf_wall_sandstone_mB"], "cf_wall_sandstone_r"),
    "sandstone_p": ("cf_wall_sandstone_pl", ["cf_wall_sandstone_pmA", "cf_wall_sandstone_pmB"], "cf_wall_sandstone_pr"),
    "granite": ("cf_wall_granite_l", ["cf_wall_granite_mA", "cf_wall_granite_mB"], "cf_wall_granite_r"),
    "granite_p": ("cf_wall_granite_pl", ["cf_wall_granite_pmA", "cf_wall_granite_pmB"], "cf_wall_granite_pr"),
    "basalt": ("cf_wall_basalt_l", ["cf_wall_basalt_mA", "cf_wall_basalt_mB"], "cf_wall_basalt_r"),
    "basalt_p": ("cf_wall_basalt_pl", ["cf_wall_basalt_pmA", "cf_wall_basalt_pmB"], "cf_wall_basalt_pr"),
    "crimson": ("cf_wall_crimson_l", ["cf_wall_crimson_mA", "cf_wall_crimson_mB"], "cf_wall_crimson_r"),
    "crimson_p": ("cf_wall_crimson_pl", ["cf_wall_crimson_pmA", "cf_wall_crimson_pmB"], "cf_wall_crimson_pr"),
    "stucco": ("c26_wall_stucco_l", ["c26_wall_stucco_m"], "c26_wall_stucco_r"),
    "plaster2f": ("tc2_wall_plaster2f_l", ["tc2_wall_plaster2f_mA", "tc2_wall_plaster2f_mB"], "tc2_wall_plaster2f_r"),
    "brick1f": ("tc2_wall_brick1f_l", ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"], "tc2_wall_brick1f_r"),
    "ivory1f": ("cc_wall_plaster1f_l", ["cc_wall_plaster1f_mA", "cc_wall_plaster1f_mB"], "cc_wall_plaster1f_r"),
    "ivory2f": ("cc_wall_plaster2f_l", ["cc_wall_plaster2f_mA", "cc_wall_plaster2f_mB"], "cc_wall_plaster2f_r"),
    "venice": ("eu_venice_diaper_l", ["eu_venice_diaper_mA", "eu_venice_diaper_mB"], "eu_venice_diaper_r"),
    "mudejar": ("eu_mudejar_wall_l", ["eu_mudejar_wall_mA", "eu_mudejar_wall_mB"], "eu_mudejar_wall_r"),
}


def _wall(style: str, x0: int, y: int, w: int) -> dict[str, Any]:
    left, mids, right = WALL_SETS[style]
    return {"macro": "wall_span", "x": x0, "y": y, "w": w, "left": left, "mids": mids, "right": right}


def _band_stone(x0: int, y: int, w: int) -> dict[str, Any]:
    return {"macro": "band_span", "x": x0, "y": y, "w": w, "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r"}


def _band_brick(x0: int, y: int, w: int) -> dict[str, Any]:
    return {"macro": "band_span", "x": x0, "y": y, "w": w, "left": "tc2_frieze_brick_l", "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB"], "right": "tc2_frieze_brick_r"}


def _band_plaster(x0: int, y: int, w: int) -> dict[str, Any]:
    return {"macro": "band_span", "x": x0, "y": y, "w": w, "left": "tc2_frieze_plaster_l", "mids": ["tc2_frieze_plaster_mA", "tc2_frieze_plaster_mB"], "right": "tc2_frieze_plaster_r"}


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


def _marble_eave_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c20_marble_eave_1x1", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _sandstone_cornice_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c41_sandstone_cornice_1x1", "x": cx, "y": y} for cx in range(x0, x0 + w)]


def _flat_parapet_deck(
    x0: int,
    y_north: int,
    w: int,
    deck_rows: int,
    slab_variants: list[str],
    *,
    parapet_style: str = "stone",
    west_parapet: bool = True,
    east_parapet: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a 3/4 flat-roof parapet volume (`x0..x0+w-1`, `y_north..y_north+deck_rows`).
    Enforces `deck_rows >= 2` (`>=23px` visible 3/4 roof deck) per Anti-Prosecutor Rule 4!
    """
    assert w >= 2 and deck_rows >= 2, f"Flat roof must have deck_rows >= 2, got {deck_rows}"
    x1 = x0 + w - 1
    y_south = y_north + deck_rows

    if parapet_style == "marble":
        n_mid, s_mid = "c19_parapet_marble_n", "c19_parapet_marble_s"
        nw_p, ne_p = n_mid, n_mid
        sw_p, se_p = s_mid, s_mid
    elif parapet_style == "terracotta":
        n_mid, s_mid = "c13_parapet_terracotta_n", "c13_parapet_terracotta_s"
        nw_p = "rd_parapet_north_nw_1x1" if west_parapet else n_mid
        ne_p = "rd_parapet_north_ne_1x1" if east_parapet else n_mid
        sw_p = "rd_parapet_south_sw_1x1" if west_parapet else s_mid
        se_p = "rd_parapet_south_se_1x1" if east_parapet else s_mid
    elif parapet_style == "brick":
        n_mid, s_mid = "c25_brick_parapet_n", "c25_brick_parapet_s"
        nw_p, ne_p = n_mid, n_mid
        sw_p, se_p = s_mid, s_mid
    else:
        n_mid, s_mid = "rd_parapet_north_m_1x1", "rd_parapet_south_m_1x1"
        nw_p = "rd_parapet_north_nw_1x1" if west_parapet else n_mid
        ne_p = "rd_parapet_north_ne_1x1" if east_parapet else n_mid
        sw_p = "rd_parapet_south_sw_1x1" if west_parapet else s_mid
        se_p = "rd_parapet_south_se_1x1" if east_parapet else s_mid

    stamps: list[dict[str, Any]] = [
        {"part": nw_p, "x": x0, "y": y_north},
        *[{"part": n_mid, "x": cx, "y": y_north} for cx in range(x0 + 1, x1)],
        {"part": ne_p, "x": x1, "y": y_north},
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

    stamps.append({"part": sw_p, "x": x0, "y": y_south})
    for cx in range(x0 + 1, x1):
        stamps.append({"part": s_mid, "x": cx, "y": y_south})
    stamps.append({"part": se_p, "x": x1, "y": y_south})
    return stamps


def _hip_roof(style: str, x0: int, y: int, w: int) -> dict[str, Any]:
    sets: dict[str, tuple[str, list[str], str, int, int]] = {
        "slate_full": ("tc2_roof_main_l", ["tc2_roof_main_mA", "tc2_roof_main_mB"], "tc2_roof_main_r", 2, 2),
        "ge_slate": ("ge_roof_main_l", ["ge_roof_main_mA", "ge_roof_main_mB"], "ge_roof_main_r", 1, 1),
        "royal_slate": ("sl_roof_hip_l", ["sl_roof_hip_mA", "sl_roof_hip_mB"], "sl_roof_hip_r", 2, 2),
        "marble": ("rm_roof_l", ["rm_roof_mA", "rm_roof_mB"], "rm_roof_r", 2, 2),
        "brick_slate": ("bg_roof_l", ["bg_roof_mA", "bg_roof_mB"], "bg_roof_r", 2, 2),
        "terracotta": ("ci_roof_hip_l", ["ci_roof_hip_mA", "ci_roof_hip_mB"], "ci_roof_hip_r", 2, 2),
        "moss_terra": ("mc_roof_l", ["mc_roof_mA", "mc_roof_mB"], "mc_roof_r", 2, 2),
        "basalt": ("cf_basalt_roof_l", ["cf_basalt_roof_mA", "cf_basalt_roof_mB"], "cf_basalt_roof_r", 1, 1),
    }
    lp, mids, rp, lw, rw = sets[style]
    return {"macro": "ridge_span", "x": x0, "y": y, "w": w, "left": lp, "mids": mids, "right": rp, "leftW": lw, "rightW": rw}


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


def _arch_iron_door(x: int, y: int, *, cavity: str = "cavity_arch_2x2") -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 2,
        "h": 2,
        "cavity": cavity,
        "doorClosed": "door_arch_iron_f0",
        "doorStrip": "door_arch_iron_strip",
    }


def _tags(*extra: str) -> list[str]:
    out = list(COMMON_CAMPUS_TAGS)
    for t in extra:
        if t not in out:
            out.append(t)
    return out


# =============================================================================
# PART C — ASSEMBLE EXACTLY 20 DISTINCT UNIVERSITY & MUSEUM BUILDINGS
# =============================================================================


def build_20_scholarly_campus_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    stone_slabs = ["c11_slab_stone_a", "c11_slab_stone_b"]
    marble_slabs = ["c19_slab_marble_coffer_1x1", "c20_slab_marble_a"]
    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]
    copper_slabs = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    sandstone_slabs = ["c41_slab_sandstone_1x1", "c11_slab_stone_a"]
    flemish_slabs = ["c23_slab_flemish_brick_a", "c23_slab_flemish_brick_b"]
    foundry_slabs = ["c16_slab_foundry_iron_a", "c21_slab_basalt_flat_b"]
    moss_slabs = ["c13_slab_moss_a", "c13_slab_moss_b"]
    timber_slabs = ["c12_roof_timber_flat_a", "c12_roof_timber_flat_b"]

    # =========================================================================
    # 01. Collegiate Ivy Gatehouse & Porter Lodge (`8x8`, `medium`, `town`)
    #     Forward-West 5w Flemish Stepped-Gable Brick Gatehouse (`x=0..4, y=0..7`)
    #     with `c70_ivy_brick_arch_cavity_2x2` + Recessed-East 3w Porter Lodge (`x=5..7, y=2..6`)!
    # =========================================================================
    st_01: list[dict[str, Any]] = [
        # Recessed-East 3w Slate-Parapet Porter's Lodge & Mailroom (`x=5..7, y=2..6`, baseline `y=6`)
        *_flat_parapet_deck(5, 2, 3, 2, slate_slabs, parapet_style="brick", west_parapet=False),
        {"part": "c11_roof_chimney_flat_1x2", "x": 6, "y": 1},
        _wall("brick1f", 5, 5, 3),
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        {"part": "c56_sign_postal_letterbox_1x2", "x": 5, "y": 5},
        {"part": "ci_win_green_shutter_2w", "x": 6, "y": 5},

        # Forward-West 5w 2-Story Flemish Red-Brick Collegiate Gatehouse (`x=0..4, y=0..7`, baseline `y=7`!)
        {"part": "bg_chimney_2x2", "x": 0, "y": 0},
        _hip_roof("brick_slate", 0, 1, 5),
        {"part": "bg_stepped_gable_4w", "x": 0, "y": 1},
        _wall("crimson", 0, 4, 5),
        {"part": "tc2_vine_climb_1x2", "x": 0, "y": 4},
        {"part": "rm_win_rose_oculus_2w", "x": 1, "y": 4},
        {"part": "bg_win_merchant_1w", "x": 3, "y": 4},
        {"part": "tc2_vine_climb_1x2", "x": 4, "y": 4},
        _wall("crimson_p", 0, 6, 5),
        {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 6},
        {"part": "c70_ivy_brick_arch_cavity_2x2", "x": 1, "y": 6},
        {"part": "c17_sign_owl_book_1x1", "x": 3, "y": 6},
        {"part": "addon_lantern_lit", "x": 4, "y": 6},
    ]
    buildings.append({
        "id": "c70_collegiate_ivy_gatehouse",
        "name": "대학 담쟁이 정문·수위실 문루",
        "enName": "Collegiate Ivy Gatehouse & Porter Lodge",
        "description": "담쟁이덩굴이 휘감긴 적벽돌 아치 교문(`c70_ivy_brick_arch_cavity_2x2`)과 장미창·계단박공이 어우러진 정문 문루 옆으로, 학내 우체통과 공고판을 갖춘 수위실 별채가 단차로 이어진 대학 정문.",
        "cat": "town",
        "interior": ["waiting_room", "house"],
        "tags": _tags(
            "대학정문", "수위실", "교문", "문루", "담쟁이", "적벽돌", "포터롯지",
            "gatehouse", "porter-lodge", "college-gate", "ivy-arch", "campus-entrance",
        ),
        "width": 8,
        "height": 8,
        "stamps": st_01,
        "doorEvents": [_arch_iron_door(1, 6, cavity="c70_ivy_brick_arch_cavity_2x2")],
    })

    # =========================================================================
    # 02. Red-Brick Student Dormitory Quad (`12x10`, `large`, `town`)
    #     Oxbridge U-Shaped Courtyard Quad (`#050` benchmark)!
    #     Recessed 12w 2F Red-Brick & Plaster Dormitory (`x=0..11, y=0..7`, baseline `y=7`)
    #     + Twin Forward 3w Flemish-Brick Study Wings (`x=0..2` & `x=9..11, y=4..9`)
    #     + Sunny Paved Quad (`x=3..8, y=8..9`) with `c70_addon_sun_globe_statue_2x2`!
    # =========================================================================
    st_02: list[dict[str, Any]] = [
        # Recessed 12w 2F Warm Brick & Plaster Student Dormitory Range (`x=0..11, y=0..7`, baseline `y=7`)
        {"part": "bg_chimney_2x2", "x": 1, "y": 0},
        {"part": "bg_chimney_2x2", "x": 9, "y": 0},
        _hip_roof("brick_slate", 0, 1, 12),
        {"part": "c03_dormer_slate_oak_2x2", "x": 3, "y": 1},
        {"part": "c03_dormer_slate_oak_2x2", "x": 7, "y": 1},
        _wall("plaster2f", 0, 4, 12),
        # Central 2F dormitory windows (`x=3..8, y=4`) completely unclipped by outer `x=0..2, 9..11` U-wings!
        {"part": "c01_win_curtain_cottage_2w", "x": 3, "y": 4},
        {"part": "tc_win_twin_post_lit_2w", "x": 5, "y": 4},
        {"part": "c01_win_curtain_cottage_2w", "x": 7, "y": 4},
        _band_brick(3, 6, 6),
        _wall("brick1f", 3, 6, 6),
        {"part": "tc2_vine_climb_1x2", "x": 3, "y": 6},
        {"part": "c17_sign_owl_book_1x1", "x": 4, "y": 6},
        {"part": "c70_ivy_brick_arch_cavity_2x2", "x": 5, "y": 6},
        {"part": "addon_lantern_lit", "x": 7, "y": 6},
        {"part": "tc2_vine_climb_1x2", "x": 8, "y": 6},

        # Walkable Paved Campus Quad (`x=3..8, y=8..9`) + Sun-Globe Quad Monument (`x=3, y=8`) & Bench!
        *[
            {"part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": cy}
            for cy in (8, 9) for cx in range(3, 9)
        ],
        {"part": "c70_addon_sun_globe_statue_2x2", "x": 3, "y": 8},
        {"part": "c30_addon_playground_bench_2x1", "x": 7, "y": 8},
        {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 5},

        # Twin Forward-Stepped (+2 tiles south! `y=4..9`, baseline `y=9`) 3w Student Study Wings
        *_flat_parapet_deck(0, 4, 3, 2, flemish_slabs, parapet_style="brick"),
        {"part": "c13_roof_potted_herbs_2x1", "x": 0, "y": 5},
        _band_brick(0, 7, 3),
        _wall("brick1f", 0, 8, 3),
        {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 8},
        {"part": "c25_win_dutch_cross_2w", "x": 1, "y": 8},

        *_flat_parapet_deck(9, 4, 3, 2, flemish_slabs, parapet_style="brick"),
        {"part": "c11_roof_skylight_2x1", "x": 10, "y": 5},
        _band_brick(9, 7, 3),
        _wall("brick1f", 9, 8, 3),
        {"part": "c25_win_dutch_cross_2w", "x": 9, "y": 8},
        {"part": "mc_addon_ivy_wall_1x2", "x": 11, "y": 8},
    ]
    buildings.append({
        "id": "c70_redbrick_dormitory_quad",
        "name": "적벽돌 학생 기숙사 중정관",
        "enName": "Red-Brick Student Dormitory Quad",
        "description": "다락 도머창과 굴뚝이 솟은 2층 적벽돌 기숙 본관 앞으로 좌우 사생 자습동이 U자 중정 쿼드를 감싸 안고, 마당 한가운데 황동 태양지구본 기념상(`c70_addon_sun_globe_statue_2x2`)이 빛나는 학생 기숙사.",
        "cat": "town",
        "interior": ["house", "study"],
        "tags": _tags(
            "기숙사", "학생기숙사", "학사관", "생활관", "중정", "쿼드", "적벽돌",
            "dormitory", "student-dorm", "residence-hall", "college-quad", "courtyard",
        ),
        "width": 12,
        "height": 10,
        "stamps": st_02,
        "doorEvents": [_arch_iron_door(5, 6, cavity="c70_ivy_brick_arch_cavity_2x2")],
    })

    # =========================================================================
    # 03. Grand Neoclassical Central Library (`12x10`, `large`, `town`)
    #     Monumental Rotunda-Domed & Marble Parapet `#026` Library!
    #     Recessed 12w Ashlar Book-Stacks (`x=0..11, y=1..8`) + 6w Rotunda Dome (`x=3..8, y=0..3`)
    #     + Forward-Center 6w Symmetrical Owl-Scroll Pediment Portico (`x=3..8, y=3..9`)!
    # =========================================================================
    st_03: list[dict[str, Any]] = [
        # Recessed 12w White-Marble & Ashlar Reading Stacks (`x=0..11, y=1..8`, baseline `y=8`)
        *_flat_parapet_deck(0, 1, 12, 2, marble_slabs, parapet_style="marble"),
        {"part": "c17_roof_glass_lantern_3x2", "x": 0, "y": 1},
        {"part": "cg_rotunda_library_dome_6w", "x": 3, "y": 0},
        {"part": "c17_roof_glass_lantern_3x2", "x": 9, "y": 1},
        *_marble_eave_span(0, 4, 12),
        _wall("ivory2f", 0, 5, 12),
        # Outer 2F arched reading windows (`x=0..2` & `x=9..11`) 100% clear of `x=3..8` forward portico!
        {"part": "cg_win_civic_council_2w", "x": 0, "y": 5},
        {"part": "cg_win_civic_council_2w", "x": 10, "y": 5},
        _wall("plinth", 0, 7, 12),
        {"part": "c02_win_book_display_2w", "x": 0, "y": 7},
        {"part": "c02_win_book_display_2w", "x": 10, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 7},

        # Forward-Center 6w Symmetrical Owl-Scroll Pediment Portico (`x=3..8, y=3..9`, baseline `y=9`!)
        *_flat_parapet_deck(3, 3, 6, 2, marble_slabs, parapet_style="marble"),
        {"part": "c07_addon_marble_urns_1x2", "x": 3, "y": 2},
        {"part": "c70_crown_owl_scroll_pediment_4x2", "x": 4, "y": 2},
        {"part": "c07_addon_marble_urns_1x2", "x": 8, "y": 2},
        _wall("ivory2f", 3, 6, 6),
        # Rose oculus dead-center on portico 2F wall (Anti-Prosecutor Rule 2!)
        {"part": "tc2_banner_guild_1x2", "x": 3, "y": 6},
        {"part": "c17_sign_owl_book_1x1", "x": 4, "y": 6},
        {"part": "rm_win_rose_oculus_2w", "x": 5, "y": 6},
        {"part": "c02_sign_bookshop_1x1", "x": 7, "y": 6},
        {"part": "tc2_banner_guild_1x2", "x": 8, "y": 6},
        _wall("plinth", 3, 8, 6),
        {"part": "ge_portico_col_1x2", "x": 3, "y": 8},
        {"part": "c17_addon_marble_statue_1x2", "x": 4, "y": 8},
        {"part": "cavity_double_2x2", "x": 5, "y": 8},
        {"part": "c17_addon_marble_statue_1x2", "x": 7, "y": 8},
        {"part": "ge_portico_col_1x2", "x": 8, "y": 8},
    ]
    buildings.append({
        "id": "c70_neoclassical_central_library",
        "name": "신고전주의 대학 중앙 대도서관",
        "enName": "Grand Neoclassical Central Library",
        "description": "원형 로툰다 서고 돔과 쌍둥이 유리 채광창이 빛나는 백대리석 열람동 앞으로, 부엉이·두루마리 학술 문장 페디먼트(`c70_crown_owl_scroll_pediment_4x2`)와 장미창·학자 조각상을 갖춘 중앙 현관이 당당히 전진한 대학 중앙도서관.",
        "cat": "town",
        "interior": ["library", "study", "great_hall"],
        "tags": _tags(
            "중앙도서관", "대학도서관", "대도서관", "열람실", "고문서고", "신고전주의", "로툰다",
            "central-library", "university-library", "grand-library", "reading-room", "rotunda",
        ),
        "width": 12,
        "height": 10,
        "stamps": st_03,
        "doorEvents": [_double_oak_door(5, 8)],
    })

    # =========================================================================
    # 04. Natural History & Fossil Museum (`12x9`, `large`, `town`)
    #     Sandstone & Stepped Clerestory Exhibition Hall (`#026` benchmark)!
    #     Recessed 12w Exhibition Galleries (`x=0..11, y=1..7`) with twin
    #     `c70_crown_lecture_clerestory_4x2` & twin `c70_win_fossil_showcase_2w`
    #     + Forward-Center 4w Copper-Deck Museum Portal (`x=4..7, y=2..8`)!
    # =========================================================================
    st_04: list[dict[str, Any]] = [
        # Recessed 12w Sandstone Fossil & Specimen Galleries (`x=0..11, y=1..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 1, 12, 2, sandstone_slabs, parapet_style="marble"),
        {"part": "c70_crown_lecture_clerestory_4x2", "x": 0, "y": 0},
        {"part": "c70_crown_lecture_clerestory_4x2", "x": 8, "y": 0},
        _wall("sandstone", 0, 4, 12),
        # Outer 2F windows (`x=0..3` & `x=8..11`) clear of `x=4..7` forward museum pavilion!
        {"part": "cf_win_sandstone_2w", "x": 1, "y": 4},
        {"part": "cf_win_sandstone_2w", "x": 9, "y": 4},
        _wall("sandstone_p", 0, 6, 12),
        {"part": "c70_win_fossil_showcase_2w", "x": 1, "y": 6},
        {"part": "c70_win_fossil_showcase_2w", "x": 9, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},

        # Forward-Center 4w Owl-Pediment Museum Entrance Pavilion (`x=4..7, y=2..8`, baseline `y=8`!)
        *_flat_parapet_deck(4, 2, 4, 2, copper_slabs, parapet_style="marble"),
        {"part": "c70_crown_owl_scroll_pediment_4x2", "x": 4, "y": 1},
        *_sandstone_cornice_span(4, 5, 4),
        _wall("ivory2f", 4, 5, 4),
        {"part": "rm_win_rose_oculus_2w", "x": 5, "y": 5},
        _wall("sandstone_p", 4, 7, 4),
        {"part": "c17_sign_owl_book_1x1", "x": 4, "y": 7},
        {"part": "cavity_arch_2x2", "x": 5, "y": 7},
        {"part": "addon_lantern_lit", "x": 7, "y": 7},
    ]
    buildings.append({
        "id": "c70_natural_history_fossil_museum",
        "name": "대학 자연사·고생물 화석 박물관",
        "enName": "Natural History & Fossil Museum",
        "description": "동판 단차 채광창(`c70_crown_lecture_clerestory_4x2`)이 자연광을 비추는 사암 전시익 정면에 공룡 골격·암모나이트 화석 쇼케이스 창(`c70_win_fossil_showcase_2w`)이 빛나고, 부엉이 학술 페디먼트 현관이 돌출한 자연사 박물관.",
        "cat": "town",
        "interior": ["great_hall", "study", "waiting_room"],
        "tags": _tags(
            "박물관", "자연사박물관", "화석박물관", "고생물학", "공룡화석", "전시관", "표본실",
            "museum", "natural-history", "fossil-museum", "paleontology", "exhibition-hall",
        ),
        "width": 12,
        "height": 9,
        "stamps": st_04,
        "doorEvents": [_arch_iron_door(5, 7)],
    })

    # =========================================================================
    # 05. Medical & Anatomy Teaching College (`11x9`, `large`, `town`)
    #     Forward-West 7w 2F Sunlit Alabaster Surgical Amphitheater (`x=0..6, y=0..8`)
    #     crowned by `c70_crown_lecture_clerestory_4x2` + `c70_win_fossil_showcase_2w`
    #     + Recessed-East 4w Pitched-Glass Physic-Herb Conservatory (`x=7..10, y=2..7`)!
    # =========================================================================
    st_05: list[dict[str, Any]] = [
        # Recessed-East 4w Pitched-Glass Medicinal Herb & Anatomy Conservatory (`x=7..10, y=2..7`, baseline `y=7`)
        {"part": "c05_greenhouse_roof_l", "x": 7, "y": 2},
        {"part": "c05_greenhouse_roof_r", "x": 9, "y": 2},
        {"part": "c05_greenhouse_wall_2w", "x": 7, "y": 5},
        {"part": "c05_greenhouse_wall_2w", "x": 9, "y": 5},
        _wall("plinth", 7, 6, 4),
        {"part": "c05_greenhouse_wall_2w", "x": 7, "y": 6},
        {"part": "c05_greenhouse_wall_2w", "x": 9, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
        {"part": "c05_addon_herb_planters_2x1", "x": 8, "y": 7},

        # Forward-West 7w 2F Sunlit Alabaster Anatomy Theatre & Medical College (`x=0..6, y=0..8`, baseline `y=8`!)
        *_flat_parapet_deck(0, 1, 7, 2, marble_slabs, parapet_style="marble"),
        {"part": "c70_crown_lecture_clerestory_4x2", "x": 1, "y": 0},
        {"part": "c11_roof_chimney_flat_1x2", "x": 5, "y": 0},
        *_marble_eave_span(0, 4, 7),
        _wall("ivory2f", 0, 5, 7),
        {"part": "cg_win_civic_council_2w", "x": 1, "y": 5},
        {"part": "cg_win_civic_council_2w", "x": 4, "y": 5},
        _wall("ivory1f", 0, 7, 7),
        {"part": "c70_win_fossil_showcase_2w", "x": 0, "y": 7},
        {"part": "c30_sign_clinic_cross_1x1", "x": 2, "y": 7},
        {"part": "cavity_double_2x2", "x": 3, "y": 7},
        {"part": "c05_sign_potion_1x1", "x": 5, "y": 7},
        {"part": "c56_banner_redcross_clinic_1x2", "x": 6, "y": 7},
    ]
    buildings.append({
        "id": "c70_medical_anatomy_college",
        "name": "왕립 의과대학·해부학 강의원",
        "enName": "Medical & Anatomy Teaching College",
        "description": "해부학 계단강의실 채광을 위한 고창 스카이라이트와 골격 표본 진열창·적십자 의료 배너를 갖춘 백색 의학관 옆으로, 유리 약초 온실 실습동이 맞물린 의과대학.",
        "cat": "town",
        "interior": ["classroom", "apothecary", "study"],
        "tags": _tags(
            "의과대학", "의대", "해부학관", "의학부", "약학대학", "해부강의실", "약초온실",
            "medical-college", "anatomy-hall", "school-of-medicine", "surgical-theatre", "apothecary",
        ),
        "width": 11,
        "height": 9,
        "stamps": st_05,
        "doorEvents": [_double_oak_door(3, 7)],
    })

    # =========================================================================
    # 06. Cartography & Geography Institute (`10x9`, `large`, `town`)
    #     Recessed-West 5w Copper-Deck Terrestrial Survey Wing (`x=0..4, y=2..7`)
    #     with `c70_addon_sun_globe_statue_2x2` + Forward-East 5w Dutch Slate
    #     Bell-Gable Map Hall (`x=5..9, y=0..8`)!
    # =========================================================================
    st_06: list[dict[str, Any]] = [
        # Recessed-West 5w Copper-Deck Terrestrial & Maritime Survey Wing (`x=0..4, y=2..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 2, 5, 2, copper_slabs, parapet_style="stone", east_parapet=False),
        {"part": "c17_roof_orrery_globe_2x2", "x": 1, "y": 1},
        {"part": "c48_roof_semaphore_mast_2x2", "x": 3, "y": 1},
        *_slate_eave_span(0, 5, 5, right_cap=False),
        _wall("sandstone_p", 0, 6, 5),
        {"part": "c70_addon_sun_globe_statue_2x2", "x": 0, "y": 6},
        {"part": "cf_win_sandstone_2w", "x": 2, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 5},

        # Forward-East 5w 2F Dutch Bell-Gable Cartography Archive (`x=5..9, y=0..8`, baseline `y=8`!)
        _hip_roof("brick_slate", 5, 1, 5),
        {"part": "c52_bell_slate_gable_5x3", "x": 5, "y": 0},
        _wall("crimson", 5, 4, 5),
        {"part": "c25_win_dutch_cross_2w", "x": 5, "y": 4},
        {"part": "c25_win_dutch_cross_2w", "x": 8, "y": 4},
        {"part": "c17_sign_compass_map_1x1", "x": 7, "y": 4},
        _band_stone(5, 6, 5),
        _wall("plinth", 5, 7, 5),
        {"part": "c17_sign_compass_map_1x1", "x": 5, "y": 7},
        {"part": "cavity_double_2x2", "x": 6, "y": 7},
        {"part": "c18_sign_helm_1x1", "x": 8, "y": 7},
        {"part": "addon_lantern_lit", "x": 9, "y": 7},
    ]
    buildings.append({
        "id": "c70_cartography_geography_institute",
        "name": "지도학·대륙 지리 탐사 연구원",
        "enName": "Cartography & Geography Institute",
        "description": "슬레이트 종형 박공과 나침반 해도 현판이 걸린 2층 지도학 본관 옆으로, 황동 천구의와 캠퍼스 태양지구본 기념상(`c70_addon_sun_globe_statue_2x2`)이 자리한 측량·지리 연구익이 단차로 맞물린 지리 연구원.",
        "cat": "town",
        "interior": ["study", "library", "workshop"],
        "tags": _tags(
            "지도학", "지리연구원", "지리학부", "측량국", "해도실", "지구본", "탐사학회",
            "cartography", "geography-institute", "map-archive", "survey-hall", "atlas-hall",
        ),
        "width": 10,
        "height": 9,
        "stamps": st_06,
        "doorEvents": [_double_oak_door(6, 7)],
    })

    # =========================================================================
    # 07. Astronomy & Telescope Campus Hall (`11x10`, `large`, `town`)
    #     Forward-West 4w Astrolabe-Domed Observatory Tower (`x=0..3, y=0..9`, SD1!)
    #     + Recessed-East 7w Slate-Parapet Celestial Calculation Wing (`x=4..10, y=2..8`)
    #       with `c17_roof_brass_telescope_2x2` & `c70_addon_sun_globe_statue_2x2`!
    # =========================================================================
    st_07: list[dict[str, Any]] = [
        # Recessed-East 7w 2F Blue-Slate Parapet Celestial Calculation Wing (`x=4..10, y=2..8`, baseline `y=8`)
        *_flat_parapet_deck(4, 2, 7, 2, slate_slabs, west_parapet=False),
        {"part": "c17_roof_brass_telescope_2x2", "x": 5, "y": 1},
        {"part": "c41_roof_brass_sundial_2x2", "x": 8, "y": 1},
        *_slate_eave_span(4, 5, 7),
        _wall("stone", 4, 5, 7),
        {"part": "c36_win_starchart_stained_2w", "x": 5, "y": 5},
        {"part": "c36_win_starchart_stained_2w", "x": 8, "y": 5},
        _wall("plinth", 4, 7, 7),
        {"part": "rs_shadow_spire_seam_5h", "x": 4, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 5, "y": 7},
        {"part": "c70_addon_sun_globe_statue_2x2", "x": 8, "y": 7},
        {"part": "c05_sign_star_wand_1x1", "x": 10, "y": 7},

        # Forward-West 4w Tall Astrolabe-Domed Observatory Tower (`x=0..3, y=0..9`, baseline `y=9`!)
        *_flat_parapet_deck(0, 2, 4, 2, slate_slabs, parapet_style="marble"),
        {"part": "c57_dome_brass_astrolabe_4x3", "x": 0, "y": 0},
        _wall("stone", 0, 5, 4),
        {"part": "c36_win_crescent_diviner_2w", "x": 1, "y": 5},
        _band_stone(0, 7, 4),
        _wall("plinth", 0, 8, 4),
        {"part": "addon_lantern_lit", "x": 0, "y": 8},
        {"part": "c70_ivy_brick_arch_cavity_2x2", "x": 1, "y": 8},
        {"part": "c17_sign_owl_book_1x1", "x": 3, "y": 8},
    ]
    buildings.append({
        "id": "c70_astronomy_telescope_hall",
        "name": "천문학부·천체 망원경 관측관",
        "enName": "Astronomy & Telescope Campus Hall",
        "description": "황동 아스트롤라베 관측 돔(`c57_dome_brass_astrolabe_4x3`)이 솟은 3층 천문탑 옆으로, 옥상 굴절 망원경과 해시계·성도 스테인드글라스를 갖춘 천체역학 연구익이 단차로 이어진 천문학관.",
        "cat": "town",
        "interior": ["classroom", "study", "library"],
        "tags": _tags(
            "천문대", "천문학부", "천체관측관", "망원경", "천문탑", "성도실", "우주과학",
            "astronomy-hall", "observatory", "telescope-dome", "astrolabe", "planetarium",
        ),
        "width": 11,
        "height": 10,
        "stamps": st_07,
        "doorEvents": [_arch_iron_door(1, 8, cavity="c70_ivy_brick_arch_cavity_2x2")],
    })

    # =========================================================================
    # 08. Law & Rhetoric Debate Hall (`12x9`, `large`, `town`)
    #     Twin-Pediment Judicial Forecourt Lyceum (`#027`/`#050` benchmark)!
    #     Recessed 12w Blue-Slate Moot-Court Hall (`x=0..11, y=0..7`) crowned at center
    #     by `c70_crown_owl_scroll_pediment_4x2` + Twin Forward 4w Classical Pediment
    #     Chambers (`x=0..3` & `x=8..11, y=2..8`)!
    # =========================================================================
    st_08: list[dict[str, Any]] = [
        # Recessed 12w Blue-Slate Hipped Moot-Court & Rhetoric Hall (`x=0..11, y=1..7`, baseline `y=7`)
        _hip_roof("royal_slate", 0, 1, 12),
        {"part": "c70_crown_owl_scroll_pediment_4x2", "x": 4, "y": 0},
        _wall("stone", 0, 4, 12),
        # Central 2F rose oculus (`x=5..6, y=4`) cleanly framed between `x=0..3` & `x=8..11` wings!
        {"part": "rm_win_rose_oculus_2w", "x": 5, "y": 4},
        _band_stone(4, 6, 4),
        _wall("plinth", 4, 6, 4),
        {"part": "c19_sign_scales_law_1x1", "x": 4, "y": 6},
        {"part": "cavity_arch_2x2", "x": 5, "y": 6},
        {"part": "c19_sign_scales_law_1x1", "x": 7, "y": 6},
        # Walkable paved Socratic Rhetoric Forecourt (`x=4..7, y=8`)!
        *[
            {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 8}
            for cx in range(4, 8)
        ],
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 5},

        # Twin Forward 4w Classical Pediment Seminar Wings (`x=0..3` & `x=8..11, y=2..8`, baseline `y=8`!)
        {"part": "sl_gable_valley_4w", "x": 0, "y": 2},
        {"part": "rm_pediment_4w", "x": 0, "y": 3},
        _wall("stone", 0, 5, 4),
        {"part": "cg_win_civic_council_2w", "x": 1, "y": 5},
        _wall("plinth", 0, 7, 4),
        {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 7},
        {"part": "c17_addon_marble_statue_1x2", "x": 3, "y": 7},

        {"part": "sl_gable_valley_4w", "x": 8, "y": 2},
        {"part": "rm_pediment_4w", "x": 8, "y": 3},
        _wall("stone", 8, 5, 4),
        {"part": "cg_win_civic_council_2w", "x": 9, "y": 5},
        _wall("plinth", 8, 7, 4),
        {"part": "c17_addon_marble_statue_1x2", "x": 8, "y": 7},
        {"part": "sl_win_ashlar_lit_2w", "x": 9, "y": 7},
    ]
    buildings.append({
        "id": "c70_law_rhetoric_debate_hall",
        "name": "법학·수사학 모의법정 변론관",
        "enName": "Law & Rhetoric Debate Hall",
        "description": "쌍둥이 고전 페디먼트 세미나 익랑이 포석 변론 마당을 감싸고, 중앙 부엉이·두루마리 학술 페디먼트 아래 황금 천칭 문장과 수사학자 조각상이 호위하는 법학대학 모의법정관.",
        "cat": "town",
        "interior": ["classroom", "great_hall", "study"],
        "tags": _tags(
            "법학관", "법과대학", "로스쿨", "수사학", "변론관", "모의법정", "토론학당",
            "law-school", "rhetoric-hall", "debate-hall", "moot-court", "jurisprudence",
        ),
        "width": 12,
        "height": 9,
        "stamps": st_08,
        "doorEvents": [_arch_iron_door(5, 6)],
    })

    # =========================================================================
    # 09. Fine-Arts & Painting Academy (`10x9`, `large`, `town`)
    #     Parisian Mansard North-Light Atelier (`x=0..5, y=0..8`) crowned by
    #     `c70_crown_lecture_clerestory_4x2` + Recessed-East 4w Sculpture Yard (`x=6..9, y=3..7`)!
    # =========================================================================
    st_09: list[dict[str, Any]] = [
        # Recessed-East 4w Sandstone Sculpture Carving Studio & Bust Yard (`x=6..9, y=3..7`, baseline `y=7`)
        *_flat_parapet_deck(6, 3, 4, 2, sandstone_slabs, parapet_style="marble", west_parapet=False),
        {"part": "c14_roof_green_skylight_2x2", "x": 7, "y": 3},
        _wall("sandstone_p", 6, 6, 4),
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        {"part": "c47_addon_marble_bust_yard_2x2", "x": 6, "y": 6},
        {"part": "c62_addon_sculpture_pedestal_2x2", "x": 8, "y": 6},

        # Forward-West 6w 2F Parisian Mansard North-Light Painting Atelier (`x=0..5, y=0..8`, baseline `y=8`!)
        *_flat_parapet_deck(0, 1, 6, 2, slate_slabs),
        {"part": "c70_crown_lecture_clerestory_4x2", "x": 1, "y": 0},
        {"part": "c24_mansard_eave_l", "x": 0, "y": 3},
        *[{"part": "c24_mansard_eave_m", "x": cx, "y": 3} for cx in range(1, 5)],
        {"part": "c24_mansard_eave_r", "x": 5, "y": 3},
        {"part": "c51_dormer_copper_bullseye_2x2", "x": 1, "y": 3},
        {"part": "c51_dormer_copper_bullseye_2x2", "x": 3, "y": 3},
        _wall("ivory2f", 0, 5, 6),
        {"part": "c08_win_french_balcony_2w", "x": 1, "y": 5},
        {"part": "c08_win_french_balcony_2w", "x": 3, "y": 5},
        _wall("plinth", 0, 7, 6),
        {"part": "c45_win_perfume_display_2w", "x": 0, "y": 7},
        {"part": "c27_sign_palette_brush_1x1", "x": 2, "y": 7},
        {"part": "cavity_double_2x2", "x": 3, "y": 7},
        {"part": "c51_addon_parisian_lamp_1x2", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c70_fine_arts_painting_academy",
        "name": "순수미술·회화 조형 아카데미",
        "enName": "Fine-Arts & Painting Academy",
        "description": "균일한 북창 자연광을 들이는 아틀리에 고창(`c70_crown_lecture_clerestory_4x2`)과 망사르드 원형 도머·팔레트 현판을 갖춘 회화관 옆으로, 대리석 흉상 조각 실습장이 이어진 미술대학.",
        "cat": "town",
        "interior": ["classroom", "workshop", "study"],
        "tags": _tags(
            "미술대학", "미대", "회화관", "미술아카데미", "화실", "아틀리에", "조소과", "조각원",
            "fine-arts", "art-academy", "painting-studio", "atelier", "sculpture-school", "beaux-arts",
        ),
        "width": 10,
        "height": 9,
        "stamps": st_09,
        "doorEvents": [_double_oak_door(3, 7)],
    })

    # =========================================================================
    # 10. Conservatory of Chamber Music (`12x9`, `large`, `town`)
    #     Venetian Renaissance Diaper-Marble & Golden-Lyre Recital Hall!
    #     Recessed 12w Venetian Recital Chambers (`x=0..11, y=1..7`)
    #     + Forward-Center 6w Symmetrical Golden-Lyre Concert Foyer (`x=3..8, y=0..8`)!
    # =========================================================================
    st_10: list[dict[str, Any]] = [
        # Recessed 12w Venetian Diaper-Marble Practice & Ensemble Wings (`x=0..11, y=1..7`, baseline `y=7`)
        _hip_roof("marble", 0, 1, 12),
        _wall("venice", 0, 4, 12),
        # Outer trefoil windows (`x=0..2` & `x=9..11`) clear of `x=3..8` central foyer!
        {"part": "eu_venice_win_trefoil_2w", "x": 0, "y": 4},
        {"part": "eu_venice_win_trefoil_2w", "x": 10, "y": 4},
        _wall("plinth", 0, 6, 12),
        {"part": "rm_win_pediment_day_2w", "x": 0, "y": 6},
        {"part": "rm_win_pediment_day_2w", "x": 10, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},

        # Forward-Center 6w Symmetrical Golden-Lyre Recital Foyer (`x=3..8, y=1..8`, baseline `y=8`!)
        *_flat_parapet_deck(3, 1, 6, 2, marble_slabs, parapet_style="marble"),
        {"part": "c07_addon_marble_urns_1x2", "x": 3, "y": 0},
        {"part": "c27_roof_golden_lyre_2x2", "x": 5, "y": 0},
        {"part": "c07_addon_marble_urns_1x2", "x": 8, "y": 0},
        *_marble_eave_span(3, 4, 6),
        {"part": "c24_crest_lyre_2x1", "x": 5, "y": 4},
        _wall("venice", 3, 5, 6),
        {"part": "c62_banner_golden_harp_1x2", "x": 3, "y": 5},
        {"part": "c14_sign_lute_1x1", "x": 4, "y": 5},
        {"part": "rm_win_rose_oculus_2w", "x": 5, "y": 5},
        {"part": "c15_sign_music_note_1x1", "x": 7, "y": 5},
        {"part": "c62_banner_golden_harp_1x2", "x": 8, "y": 5},
        _wall("plinth", 3, 7, 6),
        {"part": "c08_addon_topiary_urn_1x2", "x": 3, "y": 7},
        {"part": "c45_sign_violin_bow_1x1", "x": 4, "y": 7},
        {"part": "cavity_arch_2x2", "x": 5, "y": 7},
        {"part": "c15_sign_music_note_1x1", "x": 7, "y": 7},
        {"part": "c08_addon_topiary_urn_1x2", "x": 8, "y": 7},
    ]
    buildings.append({
        "id": "c70_conservatory_chamber_music",
        "name": "대학 실내악원·콘서바토리 음악당",
        "enName": "Conservatory of Chamber Music",
        "description": "베네치아풍 대리석 패턴 벽면과 삼엽 아치창이 우아한 합주 연습익 앞으로, 황금 리라 옥상 조형물과 하프 배너·바이올린 현판이 장식된 리사이틀 로비가 돌출한 음악대학 콘서트홀.",
        "cat": "town",
        "interior": ["classroom", "great_hall"],
        "tags": _tags(
            "음악원", "음악대학", "음대", "실내악원", "콘서바토리", "음악당", "연주홀",
            "conservatory", "music-school", "chamber-music", "recital-hall", "music-academy",
        ),
        "width": 12,
        "height": 9,
        "stamps": st_10,
        "doorEvents": [_arch_iron_door(5, 7)],
    })

    # =========================================================================
    # 11. University Printing Press & Bindery (`8x8`, `medium`, `town`)
    #     Forward-West 5w Dutch Neck-Gable Editorial & Bookbinding House (`x=0..4, y=0..7`)
    #     + Recessed-East 3w Sawtooth-Roof Type-Foundry & Press Room (`x=5..7, y=2..6`)!
    # =========================================================================
    st_11: list[dict[str, Any]] = [
        # Recessed-East 3w Sawtooth-Skylight Letterpress & Paper Hoist Annex (`x=5..7, y=2..6`, baseline `y=6`)
        *_flat_parapet_deck(5, 2, 3, 2, foundry_slabs, parapet_style="brick", west_parapet=False),
        {"part": "c47_chimney_press_cowl_1x2", "x": 7, "y": 1},
        {"part": "c16_roof_sawtooth_2x1", "x": 5, "y": 3},
        _wall("brick1f", 5, 5, 3),
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        {"part": "c52_hoist_pulley_sack_1x2", "x": 5, "y": 5},
        {"part": "c52_win_hatch_doors_2w", "x": 6, "y": 5},

        # Forward-West 5w 2F Dutch Neck-Gable University Press & Bindery (`x=0..4, y=0..7`, baseline `y=7`!)
        _hip_roof("brick_slate", 0, 1, 5),
        {"part": "c25_dutch_neck_gable_4x3", "x": 0, "y": 0},
        _wall("timber2f", 0, 4, 5),
        {"part": "tc_win_twin_post_lit_2w", "x": 0, "y": 4},
        {"part": "c52_win_green_sash_2w", "x": 3, "y": 4},
        _wall("brick1f", 0, 6, 5),
        {"part": "c02_win_book_display_2w", "x": 0, "y": 6},
        {"part": "c16_sign_press_1x1", "x": 2, "y": 6},
        {"part": "cavity_single_1x2", "x": 3, "y": 6},
        {"part": "c17_sign_owl_book_1x1", "x": 4, "y": 6},
    ]
    buildings.append({
        "id": "c70_university_printing_press",
        "name": "대학 출판부·활판 인쇄 제본소",
        "enName": "University Printing Press & Bindery",
        "description": "네덜란드풍 넥박공과 학술서 진열창·압착기 현판이 걸린 2층 편집·제본관 옆으로, 톱니 채광창과 환기 카울·용지 인양 도르래가 가동되는 활판 인쇄실이 결합된 대학 출판부.",
        "cat": "town",
        "interior": ["printer", "workshop", "study"],
        "tags": _tags(
            "대학출판부", "인쇄소", "활판인쇄소", "제본소", "출판국", "학술지", "고서제본",
            "printing-press", "university-press", "bindery", "bookbinder", "typesetter", "printer",
        ),
        "width": 8,
        "height": 8,
        "stamps": st_11,
        "doorEvents": [_single_oak_door(3, 6)],
    })

    # =========================================================================
    # 12. Engineering & Mechanics Workshop Hall (`11x9`, `large`, `town`)
    #     Recessed-West 5w Heavy Machine & Gear-Vent Testing Bay (`x=0..4, y=2..7`)
    #     + Forward-East 6w Granite & Copper-Clerestory Engineering Hall (`x=5..10, y=0..8`)!
    # =========================================================================
    st_12: list[dict[str, Any]] = [
        # Recessed-West 5w Basalt & Iron-Slab Heavy Mechanics Testing Bay (`x=0..4, y=2..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 2, 5, 2, foundry_slabs, east_parapet=False),
        {"part": "c16_roof_gear_vent_2x2", "x": 0, "y": 1},
        {"part": "c12_roof_cargo_hoist_2x2", "x": 3, "y": 1},
        *_slate_eave_span(0, 5, 5, right_cap=False),
        _wall("granite_p", 0, 6, 5),
        {"part": "c04_waterwheel_side_2x3", "x": 0, "y": 5},
        {"part": "c47_win_glass_furnace_2w", "x": 2, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 5},

        # Forward-East 6w 2F Granite & Copper-Clerestory Drafting & Lecture Hall (`x=5..10, y=0..8`, baseline `y=8`!)
        *_flat_parapet_deck(5, 1, 6, 2, copper_slabs),
        {"part": "c70_crown_lecture_clerestory_4x2", "x": 6, "y": 0},
        *_slate_eave_span(5, 4, 6),
        _wall("granite", 5, 5, 6),
        {"part": "cf_win_granite_2w", "x": 6, "y": 5},
        {"part": "cf_win_granite_2w", "x": 8, "y": 5},
        _band_stone(5, 7, 6),
        _wall("granite_p", 5, 7, 6),
        {"part": "c16_sign_gear_1x1", "x": 5, "y": 7},
        {"part": "c39_sign_brass_plaque_1x1", "x": 6, "y": 7},
        {"part": "cavity_double_2x2", "x": 7, "y": 7},
        {"part": "c06_win_porthole_1w", "x": 9, "y": 7},
        {"part": "addon_lantern_lit", "x": 10, "y": 7},
    ]
    buildings.append({
        "id": "c70_engineering_mechanics_hall",
        "name": "공과대학·기계공학 실습관",
        "enName": "Engineering & Mechanics Workshop Hall",
        "description": "동판 고창 채광창(`c70_crown_lecture_clerestory_4x2`)과 황동 톱니 현판을 갖춘 2층 화강암 설계·역학 강의동 옆으로, 동력 수차와 기어 환기구·인양 크레인이 장착된 기계 실험장이 맞물린 공과대학.",
        "cat": "town",
        "interior": ["workshop", "classroom"],
        "tags": _tags(
            "공과대학", "공대", "기계공학관", "공학실습실", "기어공방", "역학연구소", "수차동력",
            "engineering-hall", "mechanics-workshop", "polytechnic", "machine-lab", "clockwork",
        ),
        "width": 11,
        "height": 9,
        "stamps": st_12,
        "doorEvents": [_double_oak_door(7, 7)],
    })

    # =========================================================================
    # 13. Ancient Antiquities & Relic Museum (`12x9`, `large`, `town`)
    #     Neoclassical Sandstone Obelisk & Armored Relic Gallery!
    #     Recessed 12w Sandstone Relic Vaults (`x=0..11, y=1..7`) with `c70_win_fossil_showcase_2w`
    #     + Forward-Center 6w Symmetrical Owl-Pediment Temple Portal (`x=3..8, y=2..8`)!
    # =========================================================================
    st_13: list[dict[str, Any]] = [
        # Recessed 12w Sandstone & Travertine Relic Galleries (`x=0..11, y=1..7`, baseline `y=7`)
        *_flat_parapet_deck(0, 1, 12, 2, sandstone_slabs, parapet_style="terracotta"),
        {"part": "c22_roof_crypt_obelisk_2x2", "x": 0, "y": 0},
        {"part": "c41_roof_brass_sundial_2x2", "x": 10, "y": 0},
        _wall("mudejar", 0, 4, 12),
        {"part": "cf_win_sandstone_2w", "x": 0, "y": 4},
        {"part": "cf_win_sandstone_2w", "x": 10, "y": 4},
        _wall("sandstone_p", 0, 6, 12),
        {"part": "c70_win_fossil_showcase_2w", "x": 0, "y": 6},
        {"part": "c56_win_bank_vault_arch_2w", "x": 10, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},

        # Forward-Center 6w Symmetrical Owl-Pediment Relic Sanctuary Portal (`x=3..8, y=2..8`, baseline `y=8`!)
        *_flat_parapet_deck(3, 2, 6, 2, marble_slabs, parapet_style="marble"),
        {"part": "c19_roof_temple_brazier_1x2", "x": 3, "y": 1},
        {"part": "c70_crown_owl_scroll_pediment_4x2", "x": 4, "y": 1},
        {"part": "c19_roof_temple_brazier_1x2", "x": 8, "y": 1},
        _wall("sandstone", 3, 5, 6),
        {"part": "c20_banner_royal_1x2", "x": 3, "y": 5},
        {"part": "c17_sign_owl_book_1x1", "x": 4, "y": 5},
        {"part": "rm_win_rose_oculus_2w", "x": 5, "y": 5},
        {"part": "c39_sign_brass_plaque_1x1", "x": 7, "y": 5},
        {"part": "c20_banner_royal_1x2", "x": 8, "y": 5},
        _wall("sandstone_p", 3, 7, 6),
        {"part": "c07_addon_marble_urns_1x2", "x": 3, "y": 7},
        {"part": "c17_addon_marble_statue_1x2", "x": 4, "y": 7},
        {"part": "cavity_arch_2x2", "x": 5, "y": 7},
        {"part": "c57_addon_leyline_obelisk_2x2", "x": 7, "y": 7},
    ]
    buildings.append({
        "id": "c70_ancient_antiquities_museum",
        "name": "고대 유물·비문 고고학 박물관",
        "enName": "Ancient Antiquities & Relic Museum",
        "description": "고대 오벨리스크와 철창 유물 금고창·화석 유물 쇼케이스(`c70_win_fossil_showcase_2w`)가 늘어선 사암 전시익 앞으로, 부엉이 학술 페디먼트와 성화 화로를 얹은 고전 신전형 현관이 돌출한 고고학 박물관.",
        "cat": "town",
        "interior": ["great_hall", "library", "study"],
        "tags": _tags(
            "고고학박물관", "유물박물관", "고대유물", "비문관", "오벨리스크", "역사박물관",
            "antiquities-museum", "archaeology", "relic-museum", "obelisk", "history-museum",
        ),
        "width": 12,
        "height": 9,
        "stamps": st_13,
        "doorEvents": [_arch_iron_door(5, 7)],
    })

    # =========================================================================
    # 14. Dean's Courtyard Residence (`8x8`, `medium`, `town`)
    #     Forward-West 5w 2F Ivy-Clad Collegiate Manor (`x=0..4, y=0..7`)
    #     with `c70_ivy_brick_arch_cavity_2x2` + Recessed-East 3w Vine-Pergola
    #     Study & Courtyard Fountain (`x=5..7, y=2..7`)!
    # =========================================================================
    st_14: list[dict[str, Any]] = [
        # Recessed-East 3w Vine-Pergola Private Study & Paved Fountain Patio (`x=5..7, y=2..7`, baseline `y=6` + patio `y=7`)
        *_flat_parapet_deck(5, 2, 3, 2, moss_slabs, parapet_style="marble", west_parapet=False),
        {"part": "c41_roof_pergola_vines_3x2", "x": 5, "y": 1},
        _wall("ivory1f", 5, 5, 3),
        *[
            {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 7}
            for cx in range(5, 8)
        ],
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        {"part": "c08_win_french_balcony_2w", "x": 6, "y": 5},
        {"part": "c20_addon_fountain_2x2", "x": 5, "y": 6},

        # Forward-West 5w 2F Slate-Hipped Dean's Ivy Manor (`x=0..4, y=0..7`, baseline `y=7`!)
        {"part": "c08_chimney_noble_pair_2x2", "x": 0, "y": 0},
        _hip_roof("ge_slate", 0, 1, 5),
        {"part": "c08_crown_estate_cupola_2x2", "x": 2, "y": 0},
        _wall("plaster2f", 0, 4, 5),
        {"part": "tc2_vine_climb_1x2", "x": 0, "y": 4},
        {"part": "tc_win_oriel_bay_2w", "x": 1, "y": 4},
        {"part": "sl_win_balustrade_1w", "x": 3, "y": 4},
        {"part": "tc2_vine_climb_1x2", "x": 4, "y": 4},
        _wall("plinth", 0, 6, 5),
        {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 6},
        {"part": "c08_addon_topiary_urn_1x2", "x": 1, "y": 6},
        {"part": "c70_ivy_brick_arch_cavity_2x2", "x": 2, "y": 6},
        {"part": "c17_sign_owl_book_1x1", "x": 4, "y": 6},
    ]
    buildings.append({
        "id": "c70_deans_courtyard_residence",
        "name": "대학 총장·학장 담쟁이 관저",
        "enName": "Dean's Courtyard Residence",
        "description": "귀족풍 쌍굴뚝과 오리엘 돌출창·담쟁이 적벽돌 아치 현관(`c70_ivy_brick_arch_cavity_2x2`)을 갖춘 2층 학장 사택 옆으로, 덩굴 페르골라 서재와 정원 분수가 어우러진 대학 총장 관저.",
        "cat": "town",
        "interior": ["house", "study"],
        "tags": _tags(
            "총장관저", "학장관저", "총장공관", "교수사택", "사택", "학장실", "정원분수",
            "deans-residence", "provost-house", "president-manor", "faculty-house", "rectory",
        ),
        "width": 8,
        "height": 8,
        "stamps": st_14,
        "doorEvents": [_arch_iron_door(2, 6, cavity="c70_ivy_brick_arch_cavity_2x2")],
    })

    # =========================================================================
    # 15. Scholars' Dining Refectory Hall (`12x9`, `large`, `town`)
    #     Forward-West 8w Collegiate Great-Hall Refectory (`x=0..7, y=0..8`)
    #     with Banquet Roof Lantern & Stained Triptych Windows
    #     + Recessed-East 4w Hearth Kitchen & Larder Wing (`x=8..11, y=2..7`)!
    # =========================================================================
    st_15: list[dict[str, Any]] = [
        # Recessed-East 4w Brick Hearth Kitchen & Cellar Larder (`x=8..11, y=2..7`, baseline `y=7`)
        *_flat_parapet_deck(8, 2, 4, 2, flemish_slabs, parapet_style="brick", west_parapet=False),
        {"part": "ci_chimney_hearth_2x2", "x": 9, "y": 1},
        {"part": "c15_roof_steam_vent_1x2", "x": 11, "y": 1},
        _band_brick(8, 5, 4),
        _wall("brick1f", 8, 6, 4),
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
        {"part": "c46_addon_cellar_kegs_2x2", "x": 8, "y": 6},
        {"part": "c03_win_warm_hearth_2w", "x": 10, "y": 6},
        {"part": "c30_sign_soup_cauldron_1x1", "x": 9, "y": 5},

        # Forward-West 8w Tall Blue-Slate Refectory Banquet Hall (`x=0..7, y=0..8`, baseline `y=8`!)
        _hip_roof("royal_slate", 0, 1, 8),
        {"part": "c33_roof_banquet_lantern_4x2", "x": 2, "y": 0},
        _wall("stone", 0, 4, 8),
        {"part": "c55_win_stained_triptych_3w", "x": 1, "y": 4},
        {"part": "cc_win_abbey_lit_2w", "x": 5, "y": 4},
        _band_stone(0, 6, 8),
        _wall("plinth", 0, 7, 8),
        {"part": "tc_win_leaded_tavern_2w", "x": 0, "y": 7},
        {"part": "tc2_banner_guild_1x2", "x": 2, "y": 7},
        {"part": "c70_ivy_brick_arch_cavity_2x2", "x": 3, "y": 7},
        {"part": "c03_addon_menu_board_1x1", "x": 5, "y": 7},
        {"part": "tc_win_leaded_tavern_2w", "x": 6, "y": 7},
    ]
    buildings.append({
        "id": "c70_scholars_dining_refectory",
        "name": "학림원 학생 대식당·레펙토리 홀",
        "enName": "Scholars' Dining Refectory Hall",
        "description": "연회장 지붕 랜턴과 삼연 스테인드글라스 창이 빛나는 8칸 석조 대식당 홀 옆으로, 대형 화덕 굴뚝과 수증기 환기통·식자재 통이 놓인 조리실 별채가 이어진 캠퍼스 학생회관 대식당.",
        "cat": "town",
        "interior": ["great_hall", "waiting_room"],
        "tags": _tags(
            "학생식당", "학식당", "대식당", "레펙토리", "만찬홀", "연회장", "구내식당",
            "refectory", "dining-hall", "commons-dining", "banquet-hall", "mess-hall",
        ),
        "width": 12,
        "height": 9,
        "stamps": st_15,
        "doorEvents": [_arch_iron_door(3, 7, cavity="c70_ivy_brick_arch_cavity_2x2")],
    })

    # =========================================================================
    # 16. Chemistry & Metallurgy Lab Wing (`9x8`, `large`, `town`)
    #     Forward-West 5w 2F Alembic-Hood Chemistry Assay Lab (`x=0..4, y=0..7`)
    #     + Recessed-East 4w Blast-Furnace Metallurgy Wing (`x=5..8, y=2..6`)!
    # =========================================================================
    st_16: list[dict[str, Any]] = [
        # Recessed-East 4w Basalt & Foundry-Slab Metallurgy Smelting Lab (`x=5..8, y=2..6`, baseline `y=6`)
        *_flat_parapet_deck(5, 2, 4, 2, foundry_slabs, west_parapet=False),
        {"part": "cg_chimney_blast_furnace", "x": 6, "y": 1},
        _wall("basalt_p", 5, 5, 4),
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        {"part": "c47_win_glass_furnace_2w", "x": 5, "y": 5},
        {"part": "c16_sign_mint_ingot_1x1", "x": 7, "y": 5},
        {"part": "c28_addon_ore_crates_2x1", "x": 7, "y": 6},

        # Forward-West 5w 2F Flemish-Brick & Slate Alembic Chemistry Lab (`x=0..4, y=0..7`, baseline `y=7`!)
        *_flat_parapet_deck(0, 0, 5, 2, slate_slabs, parapet_style="brick"),
        {"part": "c36_chimney_alembic_hood_2x2", "x": 0, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 2, "y": 1},
        *_slate_eave_span(0, 3, 5),
        _wall("crimson", 0, 4, 5),
        {"part": "c57_win_alchemical_retort_2w", "x": 1, "y": 4},
        {"part": "cf_win_crimson_2w", "x": 3, "y": 4},
        _wall("granite_p", 0, 6, 5),
        {"part": "c57_win_alchemical_retort_2w", "x": 0, "y": 6},
        {"part": "c05_sign_potion_1x1", "x": 2, "y": 6},
        {"part": "cavity_arch_2x2", "x": 3, "y": 6},
    ]
    buildings.append({
        "id": "c70_chemistry_metallurgy_lab",
        "name": "화학·야금 증류 실험 연구동",
        "enName": "Chemistry & Metallurgy Lab Wing",
        "description": "구리 증류기 후드 굴뚝과 플라스크 레토르트 실험창이 빛나는 2층 화학 분석실 옆으로, 고온 용광로 연통과 광석 시료 상자를 갖춘 야금 실험익이 결합된 이학부 실험동.",
        "cat": "town",
        "interior": ["apothecary", "workshop", "classroom"],
        "tags": _tags(
            "화학관", "화학실험실", "야금학", "연금술학부", "증류실험동", "이학부", "분석실",
            "chemistry-lab", "metallurgy-wing", "laboratory", "assay-lab", "alembic", "science-hall",
        ),
        "width": 9,
        "height": 8,
        "stamps": st_16,
        "doorEvents": [_arch_iron_door(3, 6)],
    })

    # =========================================================================
    # 17. Mathematics & Clockwork Tower (`7x10`, `medium`, `town`)
    #     Forward-West 4w 3-Story Limestone Clock Turret (`x=0..3, y=0..9`)
    #     crowned by `c70_cupola_academic_clock_4x3` + Recessed-East 3w
    #     Geometry & Sun-Globe Seminar Wing (`x=4..6, y=3..8`)!
    # =========================================================================
    st_17: list[dict[str, Any]] = [
        # Recessed-East 3w Copper-Deck Geometry & Sun-Globe Seminar Annex (`x=4..6, y=3..8`, baseline `y=8`)
        *_flat_parapet_deck(4, 3, 3, 2, copper_slabs, parapet_style="marble", west_parapet=False),
        {"part": "c17_roof_orrery_globe_2x2", "x": 4, "y": 2},
        *_marble_eave_span(4, 6, 3),
        _wall("ivory1f", 4, 7, 3),
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
        {"part": "c16_sign_gear_1x1", "x": 4, "y": 7},
        {"part": "c70_addon_sun_globe_statue_2x2", "x": 5, "y": 7},

        # Forward-West 4w Monumental Academic Clock & Bell-Cupola Tower (`x=0..3, y=0..9`, baseline `y=9`!)
        *_flat_parapet_deck(0, 2, 4, 2, marble_slabs, parapet_style="marble"),
        {"part": "c70_cupola_academic_clock_4x3", "x": 0, "y": 0},
        _wall("stone", 0, 5, 4),
        {"part": "rm_win_rose_oculus_2w", "x": 1, "y": 5},
        _band_stone(0, 7, 4),
        {"part": "c08_crest_pediment_2x1", "x": 1, "y": 7},
        _wall("plinth", 0, 8, 4),
        {"part": "c30_sign_school_slate_1x1", "x": 0, "y": 8},
        {"part": "cavity_arch_2x2", "x": 1, "y": 8},
        {"part": "c17_sign_compass_map_1x1", "x": 3, "y": 8},
    ]
    buildings.append({
        "id": "c70_mathematics_clockwork_tower",
        "name": "수리과학·학술 종시계 탑관",
        "enName": "Mathematics & Clockwork Tower",
        "description": "청록 동판 종루와 학술 시계판이 일체로 솟은 학술 시계탑(`c70_cupola_academic_clock_4x3`) 옆으로, 천구의와 태양지구본 기념상이 놓인 기하학·오토마톤 세미나실이 맞물린 수리과학 탑관.",
        "cat": "town",
        "interior": ["study", "classroom", "workshop"],
        "tags": _tags(
            "수학과", "수리과학관", "시계탑", "대학시계탑", "기하학", "오토마톤", "종시계탑",
            "mathematics-tower", "clock-tower", "clockwork-hall", "geometry", "bell-cupola",
        ),
        "width": 7,
        "height": 10,
        "stamps": st_17,
        "doorEvents": [_arch_iron_door(1, 8)],
    })

    # =========================================================================
    # 18. Philosophy & Socratic Cloister (`11x9`, `large`, `town`)
    #     Serene Mediterranean Terracotta & Travertine U-Cloister!
    #     Recessed 11w Domed Stoa (`x=0..10, y=0..6`, baseline `y=6`)
    #     + Twin Forward 3w Cloister Arcades (`x=0..2` & `x=8..10, y=3..8`, baseline `y=8`)
    #     + Sunny Peristyle Courtyard (`x=3..7, y=7..8`) with Sun-Globe & Scholar Statue!
    # =========================================================================
    st_18: list[dict[str, Any]] = [
        # Recessed 11w Sunlit Stucco & Terracotta-Dome Socratic Stoa (`x=0..10, y=1..6`, baseline `y=6`)
        *_flat_parapet_deck(0, 1, 11, 2, sandstone_slabs, parapet_style="terracotta"),
        {"part": "c26_roof_terracotta_dome_3x2", "x": 4, "y": 0},
        {"part": "c20_roof_cypress_urn_1x2", "x": 1, "y": 0},
        {"part": "c20_roof_cypress_urn_1x2", "x": 9, "y": 0},
        *_sandstone_cornice_span(0, 4, 11),
        _wall("stucco", 0, 5, 11),
        # Central stoa openings (`x=3..7, y=5..6`) completely unclipped by `x=0..2, 8..10` wings!
        {"part": "c17_sign_owl_book_1x1", "x": 3, "y": 5},
        {"part": "cavity_arch_2x2", "x": 4, "y": 5},
        {"part": "c55_arcade_cloister_bay_2x2", "x": 6, "y": 5},

        # Walkable Peristyle Philosophy Courtyard (`x=3..7, y=7..8`) + Sun-Globe & Marble Philosopher!
        *[
            {"part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": cy}
            for cy in (7, 8) for cx in range(3, 8)
        ],
        {"part": "c70_addon_sun_globe_statue_2x2", "x": 3, "y": 7},
        {"part": "c17_addon_marble_statue_1x2", "x": 7, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 4},

        # Twin Forward-Stepped (+2 tiles south! `y=3..8`, baseline `y=8`) 3w Cloister Walk Pavilions
        *_flat_parapet_deck(0, 3, 3, 2, marble_slabs, parapet_style="terracotta"),
        {"part": "c53_addon_terracotta_pergola_3x1", "x": 0, "y": 4},
        *_terra_eave_span(0, 6, 3),
        _wall("stucco", 0, 7, 3),
        {"part": "c55_arcade_cloister_bay_2x2", "x": 0, "y": 7},
        {"part": "c08_addon_topiary_urn_1x2", "x": 2, "y": 7},

        *_flat_parapet_deck(8, 3, 3, 2, marble_slabs, parapet_style="terracotta"),
        {"part": "c53_addon_terracotta_pergola_3x1", "x": 8, "y": 4},
        *_terra_eave_span(8, 6, 3),
        _wall("stucco", 8, 7, 3),
        {"part": "c08_addon_topiary_urn_1x2", "x": 8, "y": 7},
        {"part": "c55_arcade_cloister_bay_2x2", "x": 9, "y": 7},
    ]
    buildings.append({
        "id": "c70_philosophy_socratic_cloister",
        "name": "철학부·소크라테스 석조 회랑",
        "enName": "Philosophy & Socratic Cloister",
        "description": "테라코타 돔과 사이프러스 화분이 솟은 따뜻한 스투코 스토아 본관 앞으로 아치형 산책 회랑이 중정을 감싸고, 마당 안에 철학자 대리석상과 태양지구본이 마주 선 소크라테스 철학 회랑.",
        "cat": "town",
        "interior": ["classroom", "study", "waiting_room"],
        "tags": _tags(
            "철학과", "철학회랑", "소크라테스", "스토아", "인문대학", "문과대학", "중정회랑",
            "philosophy-cloister", "socratic-stoa", "cloister", "humanities", "liberal-arts",
        ),
        "width": 11,
        "height": 9,
        "stamps": st_18,
        "doorEvents": [_arch_iron_door(4, 5)],
    })

    # =========================================================================
    # 19. Dual-Door Campus Bookshop & Commons (`11x8`, `2 doors` -> `medium`, `town`)
    #     Forward-West 6w Dutch Bell-Gable University Bookshop (`x=0..5, y=0..7`, Door #1)
    #     + Recessed-East 5w Rooftop-Umbrella Student Cafe Commons (`x=6..10, y=1..6`, Door #2)!
    # =========================================================================
    st_19: list[dict[str, Any]] = [
        # Recessed-East 5w Timber-Deck Student Cafe & Study Commons (`x=6..10, y=1..6`, baseline `y=6`)
        *_flat_parapet_deck(6, 1, 5, 2, timber_slabs, parapet_style="terracotta", west_parapet=False),
        {"part": "c41_roof_cafe_umbrellas_3x2", "x": 7, "y": 0},
        *_terra_eave_span(6, 4, 5),
        _wall("ivory1f", 6, 5, 5),
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
        {"part": "c14_sign_coffee_1x1", "x": 6, "y": 5},
        {"part": "cavity_single_1x2", "x": 7, "y": 5},
        {"part": "c15_sign_teacup_1x1", "x": 8, "y": 5},
        {"part": "ci_win_green_flowerbox_2w", "x": 9, "y": 5},

        # Forward-West 6w 2F Dutch Bell-Gable Campus Bookshop (`x=0..5, y=0..7`, baseline `y=7`!)
        _hip_roof("brick_slate", 0, 1, 6),
        {"part": "c25_dutch_bell_gable_4x3", "x": 1, "y": 0},
        _wall("plaster2f", 0, 4, 6),
        {"part": "c52_win_green_sash_2w", "x": 1, "y": 4},
        {"part": "c52_win_green_sash_2w", "x": 3, "y": 4},
        _wall("brick1f", 0, 6, 6),
        {"part": "c39_addon_awning_emerald_2x1", "x": 0, "y": 6},
        {"part": "c02_win_book_display_2w", "x": 0, "y": 6},
        {"part": "c02_sign_bookshop_1x1", "x": 2, "y": 6},
        {"part": "cavity_double_2x2", "x": 3, "y": 6},
        {"part": "c45_sign_spectacles_1x1", "x": 5, "y": 6},
    ]
    buildings.append({
        "id": "c70_campus_bookshop_commons",
        "name": "캠퍼스 대학서점·학생 휴게 회관",
        "enName": "Dual-Door Campus Bookshop & Commons",
        "description": "에메랄드 차양과 전공서적 진열창·안경 현판을 갖춘 2층 대학 구내서점 출입구 옆으로, 옥상 파라솔 테라스와 커피 현판이 반기는 학생 휴게 라운지 출입구가 나란히 열린 2도어 복합 학생회관.",
        "cat": "town",
        "interior": ["library", "waiting_room", "study"],
        "tags": _tags(
            "대학서점", "구내서점", "캠퍼스서점", "학생회관", "학생휴게실", "북카페", "복합상가",
            "campus-bookshop", "student-commons", "college-bookstore", "student-union", "dual-door",
        ),
        "width": 11,
        "height": 8,
        "stamps": st_19,
        "doorEvents": [
            _double_oak_door(3, 6),
            _single_oak_door(7, 5),
        ],
    })

    # =========================================================================
    # 20. Grand Royal University Main Auditorium (`16x11`, `xlarge`, `town`)
    #     Monumental 3-Tier Stepped Campus Flagship (`16*11 = 176 >= 150` -> `xlarge`!):
    #       - Tier 1 Outer 3w Museum & Archive Wings (`x=0..2` & `x=13..15, y=3..8`, baseline `y=8`)
    #       - Tier 2 Middle 10w Convocation Galleries (`x=3..12, y=1..9`, baseline `y=9`, +1 south!)
    #         crowned dead-center by `c70_cupola_academic_clock_4x3` (`x=6..9, y=0..2`)!
    #       - Tier 3 Forward 6w Owl-Pediment & Ivy-Arch Grand Portico (`x=5..10, y=4..10`, baseline `y=10`!)
    #         crowned dead-center by `c70_crown_owl_scroll_pediment_4x2` (`x=6..9, y=3..4`, zero clock clipping!)
    # =========================================================================
    st_20: list[dict[str, Any]] = [
        # --- Tier 1 Outer 3w University Museum & Charter Archive Wings (`x=0..2` & `x=13..15, y=3..8`, baseline `y=8`) ---
        *_flat_parapet_deck(0, 3, 3, 2, marble_slabs, parapet_style="marble", east_parapet=False),
        {"part": "c19_roof_temple_brazier_1x2", "x": 1, "y": 2},
        *_marble_eave_span(0, 6, 3),
        _wall("plinth", 0, 7, 3),
        {"part": "c70_win_fossil_showcase_2w", "x": 0, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},

        *_flat_parapet_deck(13, 3, 3, 2, marble_slabs, parapet_style="marble", west_parapet=False),
        {"part": "c19_roof_temple_brazier_1x2", "x": 14, "y": 2},
        *_marble_eave_span(13, 6, 3),
        _wall("plinth", 13, 7, 3),
        {"part": "rd_ao_seam_right_1x2", "x": 13, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 13, "y": 7},
        {"part": "c70_win_fossil_showcase_2w", "x": 14, "y": 7},

        # --- Tier 2 Middle 10w Grand Convocation Galleries (`x=3..12, y=1..9`, baseline `y=9`!) ---
        *_flat_parapet_deck(3, 1, 10, 2, marble_slabs, parapet_style="marble"),
        {"part": "c17_roof_orrery_globe_2x2", "x": 3, "y": 0},
        {"part": "c70_cupola_academic_clock_4x3", "x": 6, "y": 0},
        {"part": "c17_roof_brass_telescope_2x2", "x": 11, "y": 0},
        *_marble_eave_span(3, 4, 10),
        _wall("stone", 3, 5, 10),
        # Outer 2F windows at `x=3..4` and `x=11..12` ONLY — 100% clear of `x=5..10` grand portico!
        {"part": "cg_win_civic_council_2w", "x": 3, "y": 5},
        {"part": "cg_win_civic_council_2w", "x": 11, "y": 5},
        _band_stone(3, 7, 10),
        _wall("plinth", 3, 8, 10),
        {"part": "c70_addon_sun_globe_statue_2x2", "x": 3, "y": 8},
        {"part": "c70_addon_sun_globe_statue_2x2", "x": 11, "y": 8},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 11, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 11, "y": 7},

        # --- Tier 3 Forward 6w Owl-Pediment & Ivy-Arch Convocation Portico (`x=5..10, y=4..10`, baseline `y=10`!) ---
        *_flat_parapet_deck(5, 4, 6, 2, copper_slabs, parapet_style="marble"),
        {"part": "c07_addon_marble_urns_1x2", "x": 5, "y": 3},
        {"part": "c70_crown_owl_scroll_pediment_4x2", "x": 6, "y": 3},
        {"part": "c07_addon_marble_urns_1x2", "x": 10, "y": 3},
        _wall("ivory2f", 5, 7, 6),
        # Rose oculus + royal banners cleanly above portico (Anti-Prosecutor Rule 2!)
        {"part": "c33_banner_velvet_gold_1x2", "x": 5, "y": 7},
        {"part": "c17_sign_owl_book_1x1", "x": 6, "y": 7},
        {"part": "rm_win_rose_oculus_2w", "x": 7, "y": 7},
        {"part": "c17_sign_compass_map_1x1", "x": 9, "y": 7},
        {"part": "c33_banner_velvet_gold_1x2", "x": 10, "y": 7},
        _wall("plinth", 5, 9, 6),
        {"part": "ge_portico_col_1x2", "x": 5, "y": 9},
        {"part": "c17_addon_marble_statue_1x2", "x": 6, "y": 9},
        {"part": "c70_ivy_brick_arch_cavity_2x2", "x": 7, "y": 9},
        {"part": "c17_addon_marble_statue_1x2", "x": 9, "y": 9},
        {"part": "ge_portico_col_1x2", "x": 10, "y": 9},
    ]
    buildings.append({
        "id": "c70_grand_royal_university_auditorium",
        "name": "왕립 종합대학 중앙 본관·대강당",
        "enName": "Grand Royal University Main Auditorium",
        "description": "화석 박물 전시익(1단), 천구의·망원경과 학술 종시계탑(`c70_cupola_academic_clock_4x3`)이 솟은 학위수여 본회의동(2단), 부엉이 학술 페디먼트와 장미창·담쟁이 대아치문이 전진한 총장 포티코(3단)로 완성된 16x11 왕립 종합대학 본관 대강당.",
        "cat": "town",
        "interior": ["great_hall", "classroom", "library"],
        "tags": _tags(
            "대학본관", "왕립대학", "종합대학", "대강당", "학위수여식장", "총장실", "3단매스",
            "royal-university", "main-auditorium", "convocation-hall", "chancellor-hall", "flagship-campus",
        ),
        "width": 16,
        "height": 11,
        "stamps": st_20,
        "doorEvents": [_arch_iron_door(7, 9, cavity="c70_ivy_brick_arch_cavity_2x2")],
    })

    return buildings


# =============================================================================
# PART D — STRICT ANTI-PROSECUTOR ZERO-DEFECT AUDIT (`Rules 1~6`)
# =============================================================================


def _run_prosecutor_audit(buildings: list[dict[str, Any]], lib: UnifiedPartLibrary) -> None:
    """Enforce zero-defect rules across all 20 campus buildings before writing outputs."""
    assert len(buildings) == 20, f"Expected EXACTLY 20 buildings, got {len(buildings)}"
    seen_ids: set[str] = set()

    for idx, b in enumerate(buildings, start=1):
        bid = b["id"]
        assert bid.startswith("c70_") and bid not in seen_ids, f"Invalid or duplicate ID: {bid}"
        seen_ids.add(bid)
        assert b["cat"] == "town", f"{bid}: expected cat='town', got {b['cat']}"
        assert b["interior"] and set(b["interior"]).issubset(CANONICAL_INTERIORS), (
            f"{bid}: invalid interior={b['interior']}"
        )
        doors = b.get("doorEvents") or []
        assert len(doors) >= 1, f"#{idx:02d} {bid}: missing doorEvents"

        # Rule 2 check: NO structural roof/wall/band/pediment/crown stamped AFTER a window/door_cavity
        # may overlap ANY tile of that window/door_cavity!
        expanded: list[dict[str, Any]] = []
        for op in b["stamps"]:
            expanded.extend(_expand_macro(op))

        active_openings: list[tuple[str, int, int, int, int]] = []
        for st in expanded:
            pid = str(st["part"])
            im = lib.part_images[pid]
            role = lib.part_roles[pid]
            sx, sy = int(st["x"]), int(st["y"])
            pw, ph = im.width // 16, im.height // 16
            if role in ("window", "door_cavity"):
                active_openings.append((pid, sx, sy, sx + pw, sy + ph))
            elif role in ("structural", "crown") and pid not in ("c05_greenhouse_wall_2w",):
                for op_id, ox0, oy0, ox1, oy1 in active_openings:
                    if not (sx + pw <= ox0 or ox1 <= sx or sy + ph <= oy0 or oy1 <= sy):
                        raise AssertionError(
                            f"Rule 2 violation in #{idx:02d} {bid}: structural/crown '{pid}' at ({sx},{sy},{pw}x{ph}) "
                            f"clips earlier opening '{op_id}' at ({ox0},{oy0}-{ox1},{oy1})!"
                        )

        # Compile & check rendered closedImage for zero overhangs, zero horizontal gaps, and grounded doors!
        res = lib.compile_building(b, LayeredTileAtlas(), render_images=True)
        alpha = np.asarray(res["closedImage"])[:, :, 3]
        h_px, _w_px = alpha.shape

        for tx in range(b["width"]):
            col_a = (alpha[:, tx * 16 + 4 : tx * 16 + 12] == 255).all(axis=1)
            ys = np.where(col_a)[0]
            assert len(ys) >= 32, f"#{idx:02d} {bid}: column tx={tx} lacks grounded wall+roof volume"
            assert ys.max() >= (b["height"] - 4) * 16 - 1, (
                f"#{idx:02d} {bid}: overhanging/floating column tx={tx}, max_y={ys.max()}/{h_px - 1}"
            )
            bot_y = int(ys[-1])
            top_contig = bot_y
            while top_contig > 0 and (alpha[top_contig - 1, tx * 16 + 4 : tx * 16 + 12] > 0).any():
                top_contig -= 1
            solid_span = bot_y - top_contig + 1
            assert solid_span >= 48, (
                f"#{idx:02d} {bid}: horizontal gap or thin mass in column tx={tx} (solid_span={solid_span}px)"
            )

        # Grounded door check: Every door bottom must sit on a grounded wing baseline!
        for d in doors:
            dx, dy, dw, dh = int(d["x"]), int(d["y"]), int(d["w"]), int(d["h"])
            assert 0 <= dx and dx + dw <= b["width"] and dy + dh <= b["height"], f"{bid}: door out of bounds"
            door_bot_px = (dy + dh) * 16 - 1
            assert (alpha[door_bot_px - 4 : door_bot_px, dx * 16 + 4 : (dx + dw) * 16 - 4] > 0).all(), (
                f"#{idx:02d} {bid}: floating or unbacked door at ({dx},{dy})"
            )


def main() -> None:
    saved_parts = author_c70_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_20_scholarly_campus_buildings()
    _run_prosecutor_audit(buildings, lib)

    doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=19,  # Grand Royal University Main Auditorium (16x11)!
    )
    print(json.dumps({
        "status": "ok",
        "packSlug": doc["packSlug"],
        "newPartsCount": doc["newPartsCount"],
        "newParts": [p.name for p in saved_parts],
        "typesCount": doc["typesCount"],
        "unique2LayerTiles": doc["unique2LayerTiles"],
        "pvErrors": doc["pvErrors"],
        "overlapErrors": doc["overlapErrors"],
        "tiers": {b["id"]: b["tier"] for b in doc["buildings"]},
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
