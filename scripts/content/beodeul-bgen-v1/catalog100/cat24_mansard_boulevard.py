#!/usr/bin/env python3
"""Category 24 (`cat24_mansard_boulevard` — 맨사드·부르주아 대로 타운하우스 10종) Builder.

Authors 9 Parisian / Prague / Victorian-fantasy Mansard boulevard 16px modular parts (`c24_*`)
strictly locked to the 91-color `beodeul-city.json` palette (`pv=0`, `av=0`, `#000000=0px`),
then assembles 10 genuinely diverse flat-topped Mansard roof buildings following
`building-gen-v2` Spatial Depth Laws (`SD1`–`SD5`):

1. `c24_narrow_mansard_apt`          — 협소 3층 맨사드 대로 아파트 (6x11, medium)
2. `c24_corner_boulevard_brasserie`  — 코너 맨사드 대로 브라세리 (11x10, large, featured GIF)
3. `c24_mansard_grand_pharmacy`      — 맨사드 대로 약국·향수점 (10x9, large)
4. `c24_music_conservatory_hall`     — 맨사드 왕립 음악원 (14x11, xlarge)
5. `c24_mansard_milliner_boutique`   — 맨사드 모자·의상 살롱 (8x10, large)
6. `c24_twin_mansard_arcade`         — 쌍둥이 맨사드 아케이드 상가 (14x10, large)
7. `c24_bourgeois_mansard_villa`     — 부르주아 맨사드 도시 저택 (12x10, large)
8. `c24_boulevard_press_office`      — 맨사드 신문사·출판국 (11x10, large)
9. `c24_mansard_grand_hotel`         — 맨사드 그랜드 부티크 호텔 (15x11, xlarge)
10. `c24_mansard_notary_bank`        — 맨사드 공증·신탁 은행 (10x9, large)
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
    UnifiedPartLibrary,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)

PACK_SLUG = "cat24_mansard_boulevard"
PACK_TITLE = "맨사드·부르주아 대로 타운하우스 10종"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-city/bgen-v1/catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-color Beodeul City palette tokens (`beodeul-city.json`, zero #000000)
# =============================================================================
SL_ABYSS = pal_color("#071528")
SL_NAVY = pal_color("#201e45")
SL_PLUM_DK = pal_color("#2b203f")
SL_DEEP = pal_color("#212d42")
SL_INDIGO = pal_color("#2e2b66")
SL_COBALT = pal_color("#524cb1")
SL_AZURE = pal_color("#5650b5")
SL_MIST = pal_color("#cbc6e5")
SL_ICE = pal_color("#ccc7e6")

ZN_IRON0 = pal_color("#262729")
ZN_IRON1 = pal_color("#37383c")
ZN_CHAR = pal_color("#3c3e3c")
ZN_SLATE1 = pal_color("#4b4b52")
ZN_SLATE2 = pal_color("#5a5b62")
ZN_COPPER_SHD = pal_color("#5b6667")
ZN_GREY = pal_color("#777579")
ZN_BLUE_GREY = pal_color("#797a84")
ZN_ASH_SHD = pal_color("#929491")
ZN_SILVER = pal_color("#a8aaa7")
ZN_ASH_A = pal_color("#c4c6c3")
ZN_ASH_B = pal_color("#c5c7c4")
ZN_CREAM = pal_color("#dee0dd")
ZN_WHITE = pal_color("#f7fdff")

CP_TEAL_DK = pal_color("#374243")
CP_VERDIGRIS = pal_color("#3fa2ae")

LM_SHD = pal_color("#867972")
LM_WARM_MD = pal_color("#b1a094")
LM_TAN = pal_color("#c8b5a8")
LM_STONE = pal_color("#d9d2be")
LM_WARM = pal_color("#e5d4c3")
LM_PEARL = pal_color("#ebd5c5")
LM_IVORY = pal_color("#f4ddcc")

GD_PALE = pal_color("#f0df97")
GD_GOLD = pal_color("#fbc10d")
GD_BRONZE = pal_color("#c69250")
GD_AMBER = pal_color("#c97a33")
GD_DEEP = pal_color("#ae6930")

WD_0 = pal_color("#22150c")
WD_1 = pal_color("#312210")
WD_2 = pal_color("#452a17")
WD_3 = pal_color("#653f23")
WD_4 = pal_color("#885a26")

RD_BURG_DK = pal_color("#341826")
RD_PLUM = pal_color("#4d2338")
RD_WINE = pal_color("#6b3356")
RD_CRIMSON = pal_color("#8a3837")
RD_SCARLET = pal_color("#a40100")

GR_DK = pal_color("#3f723e")
GR_MD = pal_color("#618c3b")
GR_LT = pal_color("#7aa34b")
GR_HI = pal_color("#8bb14e")

COMMON_MANSARD_TAGS = [
    "버들항",
    "맨사드",
    "대로",
    "타운하우스",
    "평지붕",
    "단차",
    "부르주아",
    "파리풍",
    "프라하풍",
    "도머창",
    "철제난간",
    "beodeul",
    "mansard",
    "boulevard",
    "townhouse",
    "flatroof",
    "flat-roof",
    "haussmann",
    "dormer",
    "stepped-roof",
]


def _mansard_tags(*extra: str) -> list[str]:
    out = list(COMMON_MANSARD_TAGS)
    for tag in extra:
        if tag not in out:
            out.append(tag)
    return out


class PixelCanvas:
    """Deterministic RGBA pixel helper on 16px modular grids."""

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

    def to_opaque_image(self) -> Image.Image:
        assert bool((self.arr[:, :, 3] == 255).all()), "Structural tile must be 100% opaque"
        return Image.fromarray(self.arr, mode="RGBA")

    def to_overlay_image(self) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"Overlay sub-cell ({tx},{ty}) is 100% opaque; must retain transparency"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 9 SIGNATURE MANSARD BOULEVARD PARTS (`c24_*`)
# =============================================================================


def _make_mansard_eave(variant: str) -> Image.Image:
    """`1x2` (`16x32`) Crisp Parisian dark blue-slate & zinc/copper steep Mansard skirt.

    Vertical anatomy (`y=0..31`):
    - `y=0..3`: Ornate rolled-zinc & oxidized-copper *brisis* upper cornice rim
      joining cleanly beneath a flat stone/slate/copper roof deck.
    - `y=4..25`: 5 courses of staggered Parisian fish-scale dark blue-slate shingles
      with standing-seam zinc batten ribs & flared 3D corner hip moldings (`l`/`r`).
    - `y=26..31`: Haussmannian projecting limestone & modillion dentil eave cornice.
    """
    cv = PixelCanvas(1, 2)

    # 1) Upper Zinc & Copper-Glint Brisis Cornice Rim (y=0..3)
    cv.hline(0, 15, 0, SL_NAVY)
    cv.hline(0, 15, 1, ZN_CREAM)
    cv.hline(0, 15, 2, ZN_SILVER)
    cv.hline(0, 15, 3, SL_DEEP)
    for rx in (0, 8):
        cv.px(rx, 1, ZN_WHITE)
        cv.px(rx + 1, 1, CP_VERDIGRIS)
        cv.px(rx + 1, 2, ZN_COPPER_SHD)
        cv.px(rx + 7, 2, ZN_BLUE_GREY)

    # 2) Steep Dark Blue-Slate Mansard Shingle Courses (y=4..25)
    courses = [
        (4, 7, 0),
        (8, 11, 4),
        (12, 16, 0),
        (17, 20, 4),
        (21, 25, 0),
    ]
    for cy0, cy1, x_off in courses:
        # Top tuck shadow under upper shingle course
        cv.hline(0, 15, cy0, SL_NAVY)
        # Mid slate body
        for y in range(cy0 + 1, cy1):
            base = ZN_SLATE1 if (y - cy0) == 1 else SL_INDIGO
            cv.hline(0, 15, y, base)
        # Subtle sky-lit fish-scale lower shingle bevel
        cv.hline(0, 15, cy1, ZN_BLUE_GREY if cy1 < 22 else ZN_SLATE2)

        # Staggered 8px fish-scale shingle joints + blue-slate sheen accents
        for sx in range(x_off, 16, 8):
            cv.vline(sx, cy0 + 1, cy1 - 1, SL_DEEP)
            cv.px(sx, cy1, SL_NAVY)
            if sx + 2 < 16:
                cv.px(sx + 2, cy1 - 1, SL_COBALT if cy0 in (8, 17) else ZN_COPPER_SHD)
            if sx + 3 < 16 and cy0 in (4, 12):
                cv.px(sx + 3, cy0 + 1, ZN_BLUE_GREY)

    # Vertical standing-seam zinc/copper batten ribs on repeat bay (`m` and inner half of `l`/`r`)
    if variant == "m":
        # Major zinc batten rib along x=0/15 + subtle secondary standing rib at x=8
        cv.vline(0, 4, 25, ZN_SILVER)
        cv.vline(1, 4, 25, CP_TEAL_DK)
        cv.vline(15, 4, 25, SL_ABYSS)
        cv.vline(8, 4, 25, ZN_COPPER_SHD)
        cv.vline(9, 4, 25, SL_DEEP)
        for ry in (6, 14, 22):
            cv.px(0, ry, ZN_WHITE)
            cv.px(8, ry, CP_VERDIGRIS)
    elif variant == "l":
        # Inner right seam matches `m`
        cv.vline(15, 4, 25, SL_ABYSS)
        # Flared 3D Mansard left corner hip rib (arêtier): x=5 at y=4 -> x=2 at y=25
        for y in range(4, 26):
            t = (y - 4) / 21.0
            hx = int(round(5.0 - 3.0 * t))
            # Sunlit steep left side-cheek of Mansard (`x=1..hx-1`)
            for lx in range(1, hx):
                col = ZN_BLUE_GREY if (lx + y) % 3 != 0 else ZN_COPPER_SHD
                if lx == 1 and y % 4 in (1, 2):
                    col = ZN_SILVER
                cv.px(lx, y, col)
            # Crisp left outer edge shadow & zinc hip molding
            cv.px(0, y, ZN_SLATE1 if y % 4 != 0 else ZN_IRON1)
            cv.px(hx, y, ZN_WHITE if y % 3 == 0 else ZN_CREAM)
            cv.px(hx + 1, y, CP_VERDIGRIS if y % 5 == 1 else ZN_COPPER_SHD)
            cv.px(hx + 2, y, SL_NAVY)
        # Left verge cap on upper cornice (y=0..3)
        cv.vline(0, 0, 3, ZN_SLATE1)
        cv.vline(1, 1, 2, ZN_WHITE)
    elif variant == "r":
        # Inner left seam matches `m`
        cv.vline(0, 4, 25, ZN_SILVER)
        cv.vline(1, 4, 25, CP_TEAL_DK)
        # Flared 3D Mansard right corner hip rib: x=10 at y=4 -> x=13 at y=25
        for y in range(4, 26):
            t = (y - 4) / 21.0
            hx = int(round(10.0 + 3.0 * t))
            # Shaded steep right side-cheek of Mansard (`x=hx+1..14`)
            for rx in range(hx + 1, 15):
                col = SL_DEEP if (rx + y) % 2 == 0 else SL_NAVY
                cv.px(rx, y, col)
            cv.px(15, y, ZN_IRON0)
            cv.px(hx - 1, y, ZN_SILVER if y % 4 == 0 else ZN_BLUE_GREY)
            cv.px(hx, y, CP_TEAL_DK)
        cv.vline(15, 0, 3, ZN_IRON0)
        cv.vline(14, 1, 2, ZN_ASH_SHD)

    # 3) Haussmannian Limestone & Modillion Dentil Eave Entablature (y=26..31)
    cv.hline(0, 15, 26, ZN_IRON0)
    for gx in range(2, 15, 4):
        cv.px(gx, 26, CP_TEAL_DK)
    cv.hline(0, 15, 27, ZN_WHITE)
    cv.hline(0, 15, 28, LM_PEARL)
    cv.hline(0, 15, 29, ZN_SLATE1)
    # Carved limestone modillion brackets every 4px (`x=1..2, 5..6, 9..10, 13..14`)
    for mx in (1, 5, 9, 13):
        cv.px(mx, 28, ZN_WHITE)
        cv.px(mx + 1, 28, LM_STONE)
        cv.px(mx, 29, LM_PEARL)
        cv.px(mx + 1, 29, ZN_ASH_SHD)
    cv.hline(0, 15, 30, LM_STONE)
    cv.hline(0, 15, 31, ZN_IRON1)

    if variant == "l":
        cv.vline(0, 27, 31, ZN_SLATE2)
        cv.px(1, 27, ZN_WHITE)
    elif variant == "r":
        cv.vline(15, 27, 31, ZN_IRON0)
        cv.vline(14, 27, 30, ZN_ASH_SHD)

    return cv.to_opaque_image()


def _make_mansard_dormer_2x2() -> Image.Image:
    """`2x2` (`32x32`) Ornate arched zinc-and-limestone Parisian *lucarne* dormer overlay."""
    cv = PixelCanvas(2, 2)

    # 1) Central Zinc-and-Verdigris Finial Spike (x=15..16, y=1..4)
    cv.px(15, 1, ZN_WHITE)
    cv.px(16, 1, ZN_SILVER)
    cv.px(15, 2, CP_VERDIGRIS)
    cv.px(16, 2, CP_TEAL_DK)
    cv.rect(14, 3, 17, 4, ZN_CREAM)
    cv.px(17, 4, ZN_ASH_SHD)

    # 2) Curved Segmental Zinc Pediment Hood & Carved Shell Tympanum (y=4..11, x=5..26)
    arch_spans = {
        4: (11, 20),
        5: (9, 22),
        6: (7, 24),
        7: (6, 25),
        8: (5, 26),
        9: (5, 26),
        10: (4, 27),
    }
    for y, (x0, x1) in arch_spans.items():
        for x in range(x0, x1 + 1):
            if x <= x0 + 1 or y == 4:
                col = ZN_WHITE if x < 16 else ZN_CREAM
            elif x >= x1 - 1:
                col = ZN_SLATE1
            elif y <= 6:
                col = ZN_SILVER if x < 16 else ZN_BLUE_GREY
            else:
                # Recessed carved shell tympanum
                dist = abs(x - 15.5)
                if dist < 2.2:
                    col = GD_PALE if y == 8 else GD_BRONZE
                elif int(dist) % 2 == 0:
                    col = LM_PEARL if x < 16 else LM_STONE
                else:
                    col = ZN_ASH_SHD
            cv.px(x, y, col)
        # Cast shadow on right cheek onto dark mansard slate
        if x1 + 1 < 31:
            cv.px(x1 + 1, y + 1, SL_ABYSS)

    # Molded zinc cornice bar under arch pediment (y=11, x=4..27)
    cv.hline(4, 27, 11, ZN_WHITE)
    cv.hline(17, 27, 11, ZN_ASH_A)
    cv.hline(5, 26, 12, ZN_IRON1)
    cv.px(28, 11, SL_ABYSS)
    cv.px(28, 12, SL_ABYSS)

    # 3) Fluted Limestone Dormer Cheeks & Twin Lit French Casement Panes (y=13..25, x=6..25)
    cv.rect(6, 13, 25, 25, ZN_IRON0)
    # Left sunlit limestone pilaster + zinc cheek (x=5..8)
    cv.vline(5, 13, 25, ZN_BLUE_GREY)
    cv.vline(6, 13, 25, ZN_WHITE)
    cv.vline(7, 13, 25, LM_PEARL)
    cv.vline(8, 13, 25, LM_TAN)
    # Right shaded limestone pilaster + cast shadow onto slate (x=23..27)
    cv.vline(23, 13, 25, LM_STONE)
    cv.vline(24, 13, 25, ZN_ASH_SHD)
    cv.vline(25, 13, 25, ZN_SLATE1)
    cv.vline(26, 13, 26, SL_ABYSS)
    cv.vline(27, 14, 26, SL_ABYSS)

    # Central timber/stone casement mullion (x=15..16, y=13..25)
    cv.vline(15, 13, 25, LM_PEARL)
    cv.vline(16, 13, 25, WD_1)

    # Twin warm golden Parisian casement windows: left (x=9..14) & right (x=17..22)
    for px0, px1 in ((9, 14), (17, 22)):
        cv.rect(px0, 14, px1, 24, GD_GOLD)
        # Warm upper curtain / amber interior gradient
        cv.hline(px0, px1, 14, GD_AMBER)
        cv.hline(px0, px1, 15, GD_BRONZE)
        cv.rect(px0 + 1, 17, px1 - 1, 23, GD_PALE)
        cv.rect(px0 + 2, 20, px1 - 1, 23, GD_GOLD)
        # Crisp top-left sky reflection glint
        cv.px(px0, 15, ZN_WHITE)
        cv.px(px0 + 1, 14, ZN_CREAM)
        # Delicate horizontal muntin transoms at y=18 and y=22
        cv.hline(px0, px1, 18, WD_2)
        cv.hline(px0, px1, 22, WD_2)

    # 4) Projecting Limestone Sill + Mini Wrought-Iron Juliette Guard (y=24..29)
    cv.hline(8, 23, 23, ZN_IRON0)
    for bx in range(9, 23, 2):
        cv.vline(bx, 23, 25, ZN_IRON0)
    cv.rect(14, 23, 17, 24, GD_GOLD)
    cv.px(15, 23, GD_PALE)

    cv.hline(4, 27, 26, ZN_WHITE)
    cv.hline(17, 27, 26, LM_STONE)
    cv.hline(5, 26, 27, LM_TAN)
    cv.hline(6, 27, 28, ZN_IRON0)

    return cv.to_overlay_image()


def _make_mansard_oculus_1x2() -> Image.Image:
    """`1x2` (`16x32`) Sculpted Parisian *lucarne œil-de-bœuf* zinc & bronze bull's-eye dormer."""
    cv = PixelCanvas(1, 2)

    # 1) Petite Zinc Finial & Curved Dormer Hood Cap (y=5..10, x=4..11)
    cv.px(7, 5, ZN_WHITE)
    cv.px(8, 5, CP_VERDIGRIS)
    cv.hline(6, 9, 6, ZN_CREAM)
    cv.hline(5, 10, 7, ZN_SILVER)
    cv.hline(4, 11, 8, ZN_BLUE_GREY)
    cv.hline(4, 7, 8, ZN_CREAM)
    cv.px(12, 8, SL_ABYSS)
    cv.hline(3, 12, 9, SL_DEEP)
    cv.hline(4, 7, 9, ZN_SILVER)

    # 2) Compact Round-Oval Parisian Bull's-Eye Surround + Warm Lit Glass (cx=7.5, cy=16.5)
    cx, cy = 7.5, 16.5
    rx_out, ry_out = 5.6, 6.6
    rx_mid, ry_mid = 4.6, 5.5
    rx_in, ry_in = 3.5, 4.3

    for y in range(9, 25):
        for x in range(1, 15):
            dx = (x - cx) / rx_out
            dy = (y - cy) / ry_out
            d_out = dx * dx + dy * dy
            if d_out <= 1.04:
                d_mid = ((x - cx) / rx_mid) ** 2 + ((y - cy) / ry_mid) ** 2
                d_in = ((x - cx) / rx_in) ** 2 + ((y - cy) / ry_in) ** 2
                if d_in <= 1.0:
                    # Warm golden-amber Parisian bull's-eye glass + crisp dark wood crossbars
                    if y in (16, 17) and y == 16:
                        col = WD_1
                    elif x == 7 and y != 16:
                        col = WD_2
                    elif x <= 6 and y <= 14:
                        col = ZN_WHITE if (x == 5 and y == 13) else GD_PALE
                    elif y <= 15:
                        col = GD_AMBER if x >= 9 else GD_GOLD
                    else:
                        col = GD_PALE if (6 <= x <= 9 and y <= 19) else GD_GOLD
                elif d_mid <= 1.0:
                    # Sculpted limestone & zinc inner bevel ring
                    if x + (y - 10) * 0.3 < 8.3:
                        col = LM_IVORY if y > 14 else ZN_WHITE
                    elif x >= 10 or y >= 20:
                        col = ZN_ASH_SHD
                    else:
                        col = LM_STONE
                else:
                    # Crisp dark zinc-slate outer dormer casing
                    col = ZN_BLUE_GREY if (x <= 5 and y <= 15) else ZN_IRON1
                cv.px(x, y, col)
            elif 1.04 < d_out <= 1.32 and x >= 8 and y >= 11:
                cv.px(x, y, SL_ABYSS)

    # 3) Four Cardinal Gilded/Limestone Keystone Scrolls + Molded Apron Sill (y=23..27)
    cv.rect(7, 9, 8, 10, ZN_WHITE)
    cv.px(8, 10, GD_GOLD)
    cv.px(2, 16, ZN_WHITE)
    cv.px(2, 17, LM_STONE)
    cv.px(13, 16, ZN_ASH_SHD)
    cv.px(13, 17, ZN_IRON1)
    cv.px(14, 17, SL_ABYSS)

    cv.rect(7, 22, 8, 24, LM_PEARL)
    cv.px(7, 22, GD_GOLD)
    cv.hline(4, 11, 25, ZN_WHITE)
    cv.hline(8, 11, 25, LM_STONE)
    cv.hline(5, 10, 26, LM_TAN)
    cv.hline(5, 11, 27, ZN_IRON0)

    return cv.to_overlay_image()


def _make_iron_cresting_2x1() -> Image.Image:
    """`2x1` (`32x16`) Delicate wrought-iron & gilded-fleur-de-lis rooftop mansard cresting rail."""
    cv = PixelCanvas(2, 1)

    # Lower & upper horizontal wrought-iron rails (`y=12` shoe rail, `y=6` frieze bar)
    cv.hline(0, 31, 12, ZN_IRON0)
    cv.hline(0, 31, 13, SL_DEEP)
    cv.hline(0, 31, 6, ZN_IRON1)

    # Major ornate post finials at x=1, x=15, x=30 crowned with gilded spearheads (y=1..12)
    for px0 in (1, 15, 30):
        cv.vline(px0, 3, 12, ZN_IRON0)
        if px0 + 1 < 32:
            cv.vline(px0 + 1, 4, 12, ZN_SLATE2)
        cv.px(px0, 1, GD_PALE)
        cv.px(px0, 2, GD_GOLD)
        if px0 - 1 >= 0:
            cv.px(px0 - 1, 3, GD_GOLD)
        if px0 + 1 < 32:
            cv.px(px0 + 1, 3, GD_BRONZE)

    # Delicate vertical wrought-iron pickets + S-scrollwork arches between posts
    for sx in (5, 8, 11, 19, 23, 26):
        cv.vline(sx, 5, 12, ZN_IRON0)
        cv.px(sx, 4, GD_GOLD if sx in (8, 23) else ZN_SILVER)
        if sx in (8, 23):
            cv.px(sx, 3, GD_PALE)
        # Tiny iron scroll curls at y=8..10
        cv.px(sx - 1, 8, ZN_SLATE1)
        cv.px(sx + 1, 10, ZN_SLATE1)

    return cv.to_overlay_image()


def _make_sign_brasserie_1x1() -> Image.Image:
    """`1x1` (`16x16`) Hanging gilded Parisian boulevard brasserie & café bracket sign."""
    cv = PixelCanvas(1, 1)

    # Wrought-iron wall bracket & scroll curl (y=1..3, x=1..14)
    cv.vline(1, 1, 6, ZN_IRON0)
    cv.hline(1, 13, 2, ZN_IRON0)
    cv.hline(2, 12, 1, ZN_SLATE2)
    cv.px(14, 2, GD_GOLD)
    cv.px(13, 3, GD_BRONZE)
    # Twin brass hanging rings (x=5, 11 at y=3..4)
    cv.vline(5, 3, 4, GD_GOLD)
    cv.vline(11, 3, 4, GD_GOLD)

    # Gilded & Burgundy-Enamel Oval Brasserie Plaque (x=3..13, y=5..13) + 1px shadow
    cv.rect(4, 5, 12, 13, GD_GOLD)
    cv.vline(3, 6, 12, GD_PALE)
    cv.vline(13, 6, 12, GD_DEEP)
    cv.hline(4, 12, 5, GD_PALE)
    cv.hline(4, 12, 13, GD_DEEP)
    cv.hline(5, 13, 14, ZN_IRON0)
    cv.vline(14, 7, 13, ZN_IRON0)

    # Deep burgundy-wine enamel interior (x=4..12, y=6..12)
    cv.rect(4, 6, 12, 12, RD_PLUM)
    cv.rect(5, 7, 11, 11, RD_WINE)

    # Foaming Golden Brasserie Goblet / Café Stein Emblem (x=6..10, y=6..11)
    cv.hline(6, 9, 6, ZN_WHITE)
    cv.px(7, 5, ZN_WHITE)
    cv.px(10, 7, ZN_CREAM)
    cv.rect(6, 7, 9, 10, GD_GOLD)
    cv.vline(6, 7, 10, GD_PALE)
    cv.vline(9, 7, 10, GD_AMBER)
    # Cup handle on right (x=10..11, y=8..9) + stemmed foot (y=11)
    cv.px(10, 8, GD_GOLD)
    cv.px(10, 9, GD_GOLD)
    cv.hline(6, 9, 11, GD_PALE)

    return cv.to_overlay_image()


def _make_sign_hatter_1x1() -> Image.Image:
    """`1x1` (`16x16`) Hanging milliner / haute-couture boutique silk top-hat bracket sign."""
    cv = PixelCanvas(1, 1)

    # Ornate wrought-iron & brass scroll bracket (y=1..3, x=1..14)
    cv.vline(1, 1, 6, ZN_IRON0)
    cv.hline(1, 13, 2, ZN_IRON0)
    cv.hline(3, 11, 1, ZN_SLATE2)
    cv.px(14, 1, GD_PALE)
    cv.px(14, 2, GD_GOLD)
    # Suspension chains (x=5, 11 at y=3..4)
    cv.vline(5, 3, 4, GD_BRONZE)
    cv.vline(11, 3, 4, GD_BRONZE)

    # Sculpted Aristocratic Silk Top Hat (`haut-de-forme`, y=5..13, x=2..14)
    # Slightly flared tall silk crown: x=4..12 at y=5..6, tapering to x=5..11 at y=7..9
    cv.hline(4, 12, 5, ZN_BLUE_GREY)
    cv.hline(4, 8, 5, ZN_SILVER)
    for y, x0, x1 in [(6, 4, 12), (7, 5, 11), (8, 5, 11), (9, 5, 11)]:
        for x in range(x0, x1 + 1):
            if x == x0:
                col = ZN_SLATE2
            elif x == x0 + 1:
                col = SL_COBALT if y <= 7 else ZN_BLUE_GREY  # lustrous silk sheen!
            elif x <= 8:
                col = SL_INDIGO
            elif x < x1:
                col = SL_NAVY
            else:
                col = ZN_IRON0
            cv.px(x, y, col)

    # Crimson velvet hatband + gleaming gold buckle (y=10..11, x=5..11)
    cv.hline(5, 11, 10, RD_SCARLET)
    cv.hline(5, 11, 11, RD_CRIMSON)
    cv.rect(7, 10, 9, 11, GD_GOLD)
    cv.px(8, 10, GD_PALE)

    # Curled Dandy Brim (x=2..14, y=12..13) + drop shadow (y=14)
    cv.px(2, 11, ZN_CREAM)
    cv.px(14, 11, ZN_SLATE1)
    cv.hline(2, 14, 12, ZN_SILVER)
    cv.hline(8, 14, 12, ZN_BLUE_GREY)
    cv.hline(3, 13, 13, ZN_IRON0)
    cv.hline(5, 12, 14, SL_ABYSS)

    return cv.to_overlay_image()


def _make_crest_lyre_2x1() -> Image.Image:
    """`2x1` (`32x16`) Carved Parisian limestone & gilded Apollo-lyre laurel frieze crest."""
    cv = PixelCanvas(2, 1)

    # Carved limestone scroll cartouche backing (x=4..27, y=3..13) + 1px drop shadow
    cv.rect(5, 4, 26, 12, LM_PEARL)
    cv.hline(6, 25, 3, ZN_WHITE)
    cv.hline(5, 26, 13, ZN_ASH_SHD)
    cv.hline(6, 27, 14, ZN_IRON0)
    cv.vline(4, 5, 11, ZN_WHITE)
    cv.vline(27, 5, 12, ZN_SLATE2)

    # Left & Right Sculpted Laurel Garlands (x=6..10 and x=21..25, y=5..11)
    for lx, rx in [(6, 25), (7, 24), (8, 23), (9, 22), (10, 21)]:
        ly = 10 - abs(lx - 8)
        cv.px(lx, ly, GR_HI if lx <= 8 else GR_LT)
        cv.px(lx, ly + 1, GR_MD)
        cv.px(rx, ly, GR_LT)
        cv.px(rx, ly + 1, GR_DK)
    cv.px(10, 11, GD_GOLD)
    cv.px(21, 11, GD_GOLD)

    # Royal Cobalt Medallion Center (x=11..20, y=3..12)
    cv.rect(11, 3, 20, 12, SL_INDIGO)
    cv.hline(12, 19, 2, GD_PALE)
    cv.hline(12, 19, 13, GD_DEEP)
    cv.vline(11, 4, 11, GD_GOLD)
    cv.vline(20, 4, 11, GD_BRONZE)

    # Radiant Gilded Apollo Lyre + Silver Strings (x=13..18, y=3..11)
    # Sweeping golden S-horns
    for y in range(4, 10):
        cv.px(13, y, GD_PALE if y <= 6 else GD_GOLD)
        cv.px(18, y, GD_GOLD if y <= 6 else GD_BRONZE)
    cv.px(12, 4, GD_PALE)
    cv.px(19, 4, GD_GOLD)
    # Crossbar yoke (y=4) + silver harp strings (x=15..16, y=5..9) + soundbox base (y=10..11)
    cv.hline(13, 18, 4, GD_GOLD)
    cv.vline(15, 5, 9, ZN_WHITE)
    cv.vline(16, 5, 9, SL_MIST)
    cv.hline(14, 17, 10, GD_PALE)
    cv.hline(13, 18, 11, GD_GOLD)

    return cv.to_overlay_image()


def author_c24_parts() -> list[Path]:
    """Generate and strictly verify all 9 `c24_*` Mansard Boulevard 16px modular parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, Image.Image, bool]] = [
        ("c24_mansard_eave_l.png", _make_mansard_eave("l"), True),
        ("c24_mansard_eave_m.png", _make_mansard_eave("m"), True),
        ("c24_mansard_eave_r.png", _make_mansard_eave("r"), True),
        ("c24_mansard_dormer_2x2.png", _make_mansard_dormer_2x2(), False),
        ("c24_mansard_oculus_1x2.png", _make_mansard_oculus_1x2(), False),
        ("c24_iron_cresting_2x1.png", _make_iron_cresting_2x1(), False),
        ("c24_sign_brasserie_1x1.png", _make_sign_brasserie_1x1(), False),
        ("c24_sign_hatter_1x1.png", _make_sign_hatter_1x1(), False),
        ("c24_crest_lyre_2x1.png", _make_crest_lyre_2x1(), False),
    ]
    saved: list[Path] = []
    for fname, im, chk_dark in specs:
        saved.append(save_verified_part(im, PARTS_DIR / fname, check_dark0=chk_dark))
    return saved


# =============================================================================
# PART B — ASSEMBLE 10 DIVERSE MANSARD BOULEVARD BUILDINGS (`cat: "town"`)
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
) -> list[dict[str, Any]]:
    """Stamp a clean stone-parapet flat roof deck spanning `x0..x0+w-1`, `y_north..y_north+deck_rows`."""
    assert w >= 2 and deck_rows >= 1
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    stamps: list[dict[str, Any]] = []

    stamps.append(
        {"part": "rd_parapet_north_nw_1x1" if west_parapet else "rd_parapet_north_m_1x1", "x": x0, "y": y_north}
    )
    for cx in range(x0 + 1, x1):
        stamps.append({"part": "rd_parapet_north_m_1x1", "x": cx, "y": y_north})
    stamps.append(
        {"part": "rd_parapet_north_ne_1x1" if east_parapet else "rd_parapet_north_m_1x1", "x": x1, "y": y_north}
    )

    n_var = len(slab_variants)
    for cy in range(y_north + 1, y_south + 1):
        for cx in range(x0, x1 + 1):
            stamps.append({"part": slab_variants[(cx * 3 + cy) % n_var], "x": cx, "y": cy})

    for cy in range(y_north + 1, y_south):
        if west_parapet:
            stamps.append({"part": "rd_parapet_west_1x1", "x": x0, "y": cy})
        if east_parapet:
            stamps.append({"part": "rd_parapet_east_1x1", "x": x1, "y": cy})

    stamps.append(
        {"part": "rd_parapet_south_sw_1x1" if west_parapet else "rd_parapet_south_m_1x1", "x": x0, "y": y_south}
    )
    for cx in range(x0 + 1, x1):
        stamps.append({"part": "rd_parapet_south_m_1x1", "x": cx, "y": y_south})
    stamps.append(
        {"part": "rd_parapet_south_se_1x1" if east_parapet else "rd_parapet_south_m_1x1", "x": x1, "y": y_south}
    )
    return stamps


def _mansard_eave_span(
    x0: int,
    y: int,
    w: int,
    *,
    left_cap: bool = True,
    right_cap: bool = True,
) -> list[dict[str, Any]]:
    """Stamp a `2`-tile tall (`1x2`) dark-slate/zinc Mansard skirt across `x0..x0+w-1`."""
    assert w >= 2
    out: list[dict[str, Any]] = []
    for i in range(w):
        cx = x0 + i
        if i == 0 and left_cap:
            pid = "c24_mansard_eave_l"
        elif i == w - 1 and right_cap:
            pid = "c24_mansard_eave_r"
        else:
            pid = "c24_mansard_eave_m"
        out.append({"part": pid, "x": cx, "y": y})
    return out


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
    """Complete flat-topped Mansard roof volume (`deck_rows + 3` tiles tall: `y_north .. y_north+deck_rows+2`)."""
    return [
        *_flat_parapet_deck(
            x0,
            y_north,
            w,
            deck_rows,
            slab_variants,
            west_parapet=west_parapet,
            east_parapet=east_parapet,
        ),
        *_mansard_eave_span(
            x0,
            y_north + deck_rows + 1,
            w,
            left_cap=left_cap,
            right_cap=right_cap,
        ),
    ]


def build_10_mansard_buildings() -> list[dict[str, Any]]:
    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]
    copper_slabs = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    stone_slabs = ["c11_slab_stone_a", "c11_slab_stone_b"]
    marble_slabs = ["c20_slab_marble_a", "c20_slab_marble_b"]

    buildings: list[dict[str, Any]] = []

    # =========================================================================
    # 1. `c24_narrow_mansard_apt` — 협소 3층 맨사드 대로 아파트
    #    (6x11, medium, interior: ["house", "living"])
    #    Slender Parisian Haussmannian 3-story limestone apartment crowned with
    #    iron cresting, flat slate deck, twin Mansard dormers & Juliette balconies!
    # =========================================================================
    b1_stamps: list[dict[str, Any]] = [
        # Flat Slate Deck (y=0..1) + Steep Mansard Skirt (y=2..3)
        *_mansard_crown(0, 0, 6, 1, slate_slabs),
        {"part": "dw_chimney_limestone_1x2", "x": 0, "y": 0},
        {"part": "c24_iron_cresting_2x1", "x": 1, "y": 0},
        {"part": "c24_iron_cresting_2x1", "x": 3, "y": 0},
        {"part": "c11_roof_hatch_1x1", "x": 4, "y": 1},
        {"part": "c24_mansard_dormer_2x2", "x": 1, "y": 2},
        {"part": "c24_mansard_dormer_2x2", "x": 3, "y": 2},
        # 3F Upper Ashlar Apartment Floor (y=4..5)
        {
            "macro": "wall_span",
            "x": 0,
            "y": 4,
            "w": 6,
            "left": "sl_wall_ashlar_l",
            "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "c08_win_french_balcony_2w", "x": 1, "y": 4},
        {"part": "c08_win_french_balcony_2w", "x": 3, "y": 4},
        # Molded Boulevard Stringcourse (y=6)
        {
            "macro": "band_span",
            "x": 0,
            "y": 6,
            "w": 6,
            "left": "sl_band_cornice_l",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        # 2F Piano Nobile Limestone Floor with Juliette Balconies (y=7..8)
        {
            "macro": "wall_span",
            "x": 0,
            "y": 7,
            "w": 6,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rm_win_juliette_lit_2w", "x": 1, "y": 7},
        {"part": "rm_win_juliette_lit_2w", "x": 3, "y": 7},
        # 1F Rusticated Limestone Ground Floor (y=9..10; baseline y=10)
        {
            "macro": "wall_span",
            "x": 0,
            "y": 9,
            "w": 6,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "addon_lantern_lit", "x": 0, "y": 9},
        {"part": "cavity_arch_2x2", "x": 1, "y": 9},
        {"part": "sl_win_ashlar_lit_2w", "x": 3, "y": 9},
        {"part": "c08_addon_topiary_urn_1x2", "x": 5, "y": 9},
    ]
    buildings.append(
        {
            "id": "c24_narrow_mansard_apt",
            "name": "협소 3층 맨사드 대로 아파트",
            "enName": "Narrow 3-Story Mansard Boulevard Apartment",
            "description": "연철 옥상 크레스팅 난간과 거멀접기 슬레이트 평지붕, 한 쌍의 아치형 루카른 도머창을 얹은 오스만 양식 크림 석회암 3층 대로변 아파트.",
            "cat": "town",
            "interior": ["house", "living"],
            "tags": _mansard_tags(
                "아파트",
                "오스만아파트",
                "협소주택",
                "3층타운하우스",
                "줄리엣발코니",
                "연립주택",
                "apartment",
                "parisian-apt",
                "juliette-balcony",
                "limestone-townhouse",
            ),
            "width": 6,
            "height": 11,
            "stamps": b1_stamps,
            "doorEvents": [
                {
                    "x": 1,
                    "y": 9,
                    "w": 2,
                    "h": 2,
                    "cavity": "cavity_arch_2x2",
                    "doorClosed": "door_arch_iron_f0",
                    "doorStrip": "door_arch_iron_strip",
                },
            ],
        }
    )

    # =========================================================================
    # 2. `c24_corner_boulevard_brasserie` — 코너 맨사드 대로 브라세리
    #    (11x10, large, interior: ["tavern"], FEATURED GIF!)
    #    Stepped corner Parisian brasserie: Forward Left 7w Corner Brasserie (`y=1..9`)
    #    + Recessed Right 4w Mansard Side-Terrace Wing (`y=0..8`) with bistro patio!
    # =========================================================================
    b2_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 7},
        # --- Recessed Right 4w Mansard Terrace Wing (x=7..10, y=0..8; tucked at x=6, baseline y=8) ---
        *_mansard_crown(6, 0, 5, 1, slate_slabs, west_parapet=False, left_cap=False),
        {"part": "c24_iron_cresting_2x1", "x": 8, "y": 0},
        {"part": "c24_mansard_oculus_1x2", "x": 8, "y": 2},
        {
            "macro": "wall_span",
            "x": 6,
            "y": 4,
            "w": 5,
            "left": "sl_wall_ashlar_mA",
            "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "c08_win_french_balcony_2w", "x": 8, "y": 4},
        {
            "macro": "band_span",
            "x": 6,
            "y": 6,
            "w": 5,
            "left": "sl_band_cornice_m",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        {"part": "c15_addon_bistro_awning_2x1", "x": 8, "y": 6},
        {
            "macro": "wall_span",
            "x": 6,
            "y": 7,
            "w": 5,
            "left": "sl_wall_plinth_m",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },
        {"part": "tc_win_leaded_tavern_2w", "x": 8, "y": 7},
        # Vertical AO cast shadow along step seam `x=7`
        {"part": "lf_ao_wing_seam_1x3", "x": 7, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 7},
        # Sidewalk Bistro Terrace in recessed south pocket (`x=7..10, y=9`)
        *[
            {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 9}
            for cx in range(7, 11)
        ],
        {"part": "c03_addon_menu_board_1x1", "x": 7, "y": 9},
        {"part": "c03_addon_tavern_table_2x1", "x": 8, "y": 9},
        # --- Forward Left 7w Corner Boulevard Brasserie (x=0..6, y=1..9; baseline y=9) ---
        *_mansard_crown(0, 1, 7, 1, slate_slabs),
        {"part": "ci_chimney_hearth_2x2", "x": 1, "y": 0},
        {"part": "c24_iron_cresting_2x1", "x": 3, "y": 1},
        {"part": "c11_roof_skylight_2x1", "x": 4, "y": 2},
        {"part": "c24_mansard_dormer_2x2", "x": 1, "y": 3},
        {"part": "c24_mansard_dormer_2x2", "x": 4, "y": 3},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 5,
            "w": 7,
            "left": "sl_wall_ashlar_l",
            "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "rm_win_juliette_lit_2w", "x": 1, "y": 5},
        {"part": "rm_win_juliette_lit_2w", "x": 4, "y": 5},
        {
            "macro": "band_span",
            "x": 0,
            "y": 7,
            "w": 7,
            "left": "sl_band_cornice_l",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        {"part": "c15_addon_bistro_awning_2x1", "x": 1, "y": 7},
        {"part": "c15_addon_lantern_string_2x1", "x": 4, "y": 7},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 8,
            "w": 7,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "c24_sign_brasserie_1x1", "x": 0, "y": 8},
        {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 8},
        {"part": "cavity_double_2x2", "x": 3, "y": 8},
        {"part": "tc_win_casement_lit_1w", "x": 5, "y": 8},
        {"part": "addon_lantern_lit", "x": 6, "y": 8},
    ]
    buildings.append(
        {
            "id": "c24_corner_boulevard_brasserie",
            "name": "코너 맨사드 대로 브라세리",
            "enName": "Corner Mansard Boulevard Brasserie",
            "description": "줄무늬 차양과 금장 잔 간판, 따뜻한 1층 주방 창을 갖춘 전면 코너 브라세리 본관 옆으로 야외 노천 테이블이 놓인 맨사드 테라스 별관이 1칸 물러선 대로변 식당·주점.",
            "cat": "town",
            "interior": ["tavern"],
            "tags": _mansard_tags(
                "브라세리",
                "비스트로",
                "노천카페",
                "대로주점",
                "레스토랑",
                "코너상가",
                "brasserie",
                "bistro",
                "cafe",
                "tavern",
                "corner-brasserie",
            ),
            "width": 11,
            "height": 10,
            "stamps": b2_stamps,
            "doorEvents": [
                {
                    "x": 3,
                    "y": 8,
                    "w": 2,
                    "h": 2,
                    "cavity": "cavity_double_2x2",
                    "doorClosed": "door_tavern_double_f0",
                    "doorStrip": "door_tavern_double_strip",
                },
            ],
        }
    )

    # =========================================================================
    # 3. `c24_mansard_grand_pharmacy` — 맨사드 대로 약국·향수점
    #    (10x9, large, interior: ["apothecary", "pharmacy_shop"])
    #    Reverse-stepped sunlit Carrara-marble & oxidized-copper Mansard boutique:
    #    Recessed Left 4w Distillery Annex (`y=1..7`) + Forward Right 6w Boutique (`y=0..8`)!
    # =========================================================================
    b3_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 6},
        # --- Recessed Left 4w Herb-Distillery Annex (x=0..3, y=1..7; tucked to x=4, baseline y=7) ---
        *_mansard_crown(0, 1, 5, 1, copper_slabs, east_parapet=False, right_cap=False),
        {"part": "cg_chimney_alchemist_flue", "x": 1, "y": 0},
        {"part": "c24_mansard_oculus_1x2", "x": 1, "y": 3},
        {
            "macro": "band_span",
            "x": 0,
            "y": 5,
            "w": 5,
            "left": "rm_band_l",
            "mids": ["rm_band_m"],
            "right": "rm_band_m",
        },
        {
            "macro": "wall_span",
            "x": 0,
            "y": 6,
            "w": 5,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_mB",
        },
        {"part": "ci_win_green_flowerbox_2w", "x": 1, "y": 6},
        # Botanical forecourt planters in recessed pocket (`x=0..3, y=8`)
        *[
            {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 8}
            for cx in range(0, 4)
        ],
        {"part": "c05_addon_herb_planters_2x1", "x": 1, "y": 8},
        # Crisp AO seam on `x=3` cast by forward right pharmacy
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
        # --- Forward Right 6w Sunlit Marble Grand Pharmacy (x=4..9, y=0..8; baseline y=8) ---
        *_mansard_crown(4, 0, 6, 1, copper_slabs),
        {"part": "c24_iron_cresting_2x1", "x": 4, "y": 0},
        {"part": "c14_roof_green_skylight_2x2", "x": 6, "y": 0},
        {"part": "c24_mansard_oculus_1x2", "x": 5, "y": 2},
        {"part": "c24_mansard_oculus_1x2", "x": 7, "y": 2},
        {
            "macro": "wall_span",
            "x": 4,
            "y": 4,
            "w": 6,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rm_win_pediment_day_2w", "x": 5, "y": 4},
        {"part": "rm_win_juliette_lit_2w", "x": 7, "y": 4},
        {
            "macro": "band_span",
            "x": 4,
            "y": 6,
            "w": 6,
            "left": "rm_band_l",
            "mids": ["rm_band_m"],
            "right": "rm_band_r",
        },
        {
            "macro": "wall_span",
            "x": 4,
            "y": 7,
            "w": 6,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c05_sign_potion_1x1", "x": 4, "y": 7},
        {"part": "rm_cavity_marble_2x2", "x": 5, "y": 7},
        {"part": "c05_win_arcane_stained_2w", "x": 7, "y": 7},
        {"part": "addon_lantern_lit", "x": 9, "y": 7},
    ]
    buildings.append(
        {
            "id": "c24_mansard_grand_pharmacy",
            "name": "맨사드 대로 약국·향수점",
            "enName": "Mansard Boulevard Grand Pharmacy & Perfumery",
            "description": "청동빛 평지붕과 식물 온실 천창, 타원형 외이드뵈프 도머창을 올린 밝은 대리석 약국·향수 본관 좌측으로 약초 화단과 증류 굴뚝 별채가 단차를 이루는 부티크 약방.",
            "cat": "town",
            "interior": ["apothecary", "pharmacy_shop"],
            "tags": _mansard_tags(
                "약국",
                "향수점",
                "약방",
                "연금약국",
                "외이드뵈프",
                "원형도머",
                "pharmacy",
                "apothecary",
                "perfumery",
                "oculus-dormer",
            ),
            "width": 10,
            "height": 9,
            "stamps": b3_stamps,
            "doorEvents": [
                {
                    "x": 5,
                    "y": 7,
                    "w": 2,
                    "h": 2,
                    "cavity": "rm_cavity_marble_2x2",
                    "doorClosed": "door_arch_iron_f0",
                    "doorStrip": "door_arch_iron_strip",
                },
            ],
        }
    )

    # =========================================================================
    # 4. `c24_music_conservatory_hall` — 맨사드 왕립 음악원
    #    (14x11, xlarge, interior: ["classroom", "great_hall"])
    #    Symmetrical stepped Palais Conservatory: Recessed 14w Recital Wings (`y=1..9`)
    #    + Forward-Projecting (+1 tile south to `y=10`) 6w Central Portico (`x=4..9`)
    #    with lantern cupola, iron cresting, rose window & gilded Apollo lyre crest!
    # =========================================================================
    b4_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 8},
        {"part": "bg_wall_slate1f_mA", "x": 9, "y": 8},
        # --- Recessed 14w Concert Practice Wings (x=0..13, y=1..9; baseline y=9) ---
        *_mansard_crown(0, 1, 14, 1, marble_slabs),
        {"part": "c24_iron_cresting_2x1", "x": 1, "y": 1},
        {"part": "c24_iron_cresting_2x1", "x": 11, "y": 1},
        {"part": "c11_roof_skylight_2x1", "x": 1, "y": 2},
        {"part": "c11_roof_skylight_2x1", "x": 11, "y": 2},
        {"part": "c24_mansard_dormer_2x2", "x": 1, "y": 3},
        {"part": "c24_mansard_dormer_2x2", "x": 11, "y": 3},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 5,
            "w": 14,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "c08_win_french_balcony_2w", "x": 1, "y": 5},
        {"part": "c08_win_french_balcony_2w", "x": 11, "y": 5},
        {
            "macro": "band_span",
            "x": 0,
            "y": 7,
            "w": 14,
            "left": "rm_band_l",
            "mids": ["rm_band_m"],
            "right": "rm_band_r",
        },
        {
            "macro": "wall_span",
            "x": 0,
            "y": 8,
            "w": 14,
            "left": "sl_wall_plinth_l",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },
        {"part": "sl_win_lancet_pair_2w", "x": 1, "y": 8},
        {"part": "sl_win_lancet_pair_2w", "x": 11, "y": 8},
        # Vertical AO cast shadows flanking central projecting pavilion (`x=3` and `x=10`)
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 8},
        {"part": "c17_addon_marble_statue_1x2", "x": 3, "y": 8},
        {"part": "c17_addon_marble_statue_1x2", "x": 10, "y": 8},
        # --- Central Forward-Projecting (+1 tile south to y=10!) 6w Conservatory Pavilion (x=4..9, y=0..10) ---
        *_mansard_crown(4, 0, 6, 1, marble_slabs),
        {"part": "c24_iron_cresting_2x1", "x": 4, "y": 0},
        {"part": "c12_roof_lantern_cupola_2x2", "x": 6, "y": 0},
        {"part": "c24_iron_cresting_2x1", "x": 8, "y": 0},
        {"part": "c24_mansard_dormer_2x2", "x": 6, "y": 2},
        # 3F Recital Rose Loggia (y=4..5)
        {
            "macro": "wall_span",
            "x": 4,
            "y": 4,
            "w": 6,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "c20_banner_royal_1x2", "x": 4, "y": 4},
        {"part": "rm_win_rose_oculus_2w", "x": 6, "y": 4},
        {"part": "c20_banner_royal_1x2", "x": 9, "y": 4},
        # 2F Grand Concert Salon (y=6..7)
        {
            "macro": "wall_span",
            "x": 4,
            "y": 6,
            "w": 6,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rm_win_juliette_lit_2w", "x": 5, "y": 6},
        {"part": "rm_win_juliette_lit_2w", "x": 7, "y": 6},
        # Classical Marble Entablature + Gilded Apollo Lyre Crest (y=8)
        *[{"part": "c20_marble_eave_1x1", "x": cx, "y": 8} for cx in range(4, 10)],
        {"part": "c24_crest_lyre_2x1", "x": 6, "y": 8},
        # 1F Projecting Columned Portico Entrance (y=9..10; baseline y=10!)
        {
            "macro": "wall_span",
            "x": 4,
            "y": 9,
            "w": 6,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "ge_portico_col_1x2", "x": 4, "y": 9},
        {"part": "addon_lantern_lit", "x": 5, "y": 9},
        {"part": "rm_cavity_marble_2x2", "x": 6, "y": 9},
        {"part": "addon_lantern_lit", "x": 8, "y": 9},
        {"part": "ge_portico_col_1x2", "x": 9, "y": 9},
    ]
    buildings.append(
        {
            "id": "c24_music_conservatory_hall",
            "name": "맨사드 왕립 음악원",
            "enName": "Royal Mansard Music Conservatory Hall",
            "description": "황금 리라 월계 문장과 장미창·옥상 랜턴 큐폴라를 갖춘 중앙 돌출 포티코 본관 양옆으로 연주실 날개동과 조각상이 대칭 단차를 이루는 왕립 음악원·콘서트홀.",
            "cat": "town",
            "interior": ["classroom", "great_hall"],
            "tags": _mansard_tags(
                "음악원",
                "콘서트홀",
                "음악학교",
                "왕립아카데미",
                "리라문장",
                "연주회장",
                "오페라홀",
                "conservatory",
                "music-hall",
                "concert-hall",
                "academy",
                "lyre-crest",
            ),
            "width": 14,
            "height": 11,
            "stamps": b4_stamps,
            "doorEvents": [
                {
                    "x": 6,
                    "y": 9,
                    "w": 2,
                    "h": 2,
                    "cavity": "rm_cavity_marble_2x2",
                    "doorClosed": "door_tavern_double_f0",
                    "doorStrip": "door_tavern_double_strip",
                },
            ],
        }
    )

    # =========================================================================
    # 5. `c24_mansard_milliner_boutique` — 맨사드 모자·의상 살롱
    #    (8x10, large, interior: ["shop", "general_store"])
    #    Stepped Parisian crimson-brick & limestone haute-couture salon:
    #    Forward Left 5w Salon (`y=0..9`) + Recessed Right 3w Fitting Annex (`y=2..8`)!
    # =========================================================================
    b5_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 6},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 7},
        # --- Recessed Right 3w Fitting-Room Annex (x=5..7, y=2..8; tucked at x=4, baseline y=8) ---
        *_mansard_crown(4, 2, 4, 1, slate_slabs, west_parapet=False, left_cap=False),
        {"part": "c24_mansard_oculus_1x2", "x": 6, "y": 4},
        {
            "macro": "band_span",
            "x": 4,
            "y": 6,
            "w": 4,
            "left": "sl_band_cornice_m",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        {
            "macro": "wall_span",
            "x": 4,
            "y": 7,
            "w": 4,
            "left": "bg_wall_brick2f_mA",
            "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "bg_win_merchant_1w", "x": 6, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 7},
        # Flower & ribbon stand in recessed south pocket (`x=5..7, y=9`)
        *[
            {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 9}
            for cx in range(5, 8)
        ],
        {"part": "c14_addon_flower_stall_2x1", "x": 5, "y": 9},
        # --- Forward Left 5w Brick & Limestone Milliner Salon (x=0..4, y=0..9; baseline y=9) ---
        *_mansard_crown(0, 0, 5, 2, slate_slabs),
        {"part": "bg_chimney_2x2", "x": 0, "y": 0},
        {"part": "c24_iron_cresting_2x1", "x": 2, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 2, "y": 1},
        {"part": "c24_mansard_dormer_2x2", "x": 2, "y": 3},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 5,
            "w": 5,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "bg_win_merchant_1w", "x": 1, "y": 5},
        {"part": "bg_win_balcony_2w", "x": 2, "y": 5},
        {
            "macro": "band_span",
            "x": 0,
            "y": 7,
            "w": 5,
            "left": "sl_band_cornice_l",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        {"part": "c14_addon_striped_awning_3x1", "x": 1, "y": 7},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 8,
            "w": 5,
            "left": "sl_wall_plinth_l",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },
        {"part": "c24_sign_hatter_1x1", "x": 0, "y": 8},
        {"part": "cavity_single_1x2", "x": 1, "y": 8},
        {"part": "c02_win_tailor_display_2w", "x": 2, "y": 8},
        {"part": "addon_lantern_lit", "x": 4, "y": 8},
    ]
    buildings.append(
        {
            "id": "c24_mansard_milliner_boutique",
            "name": "맨사드 모자·의상 살롱",
            "enName": "Mansard Milliner & Couture Boutique",
            "description": "실크 탑햇 걸이 간판과 줄무늬 차양, 화려한 의상 쇼윈도를 갖춘 적벽돌·석회암 맨사드 양장 살롱과 피팅룸 별채가 우아하게 맞물린 대로변 부티크.",
            "cat": "town",
            "interior": ["shop", "general_store"],
            "tags": _mansard_tags(
                "모자점",
                "양장점",
                "의상실",
                "부티크",
                "패션살롱",
                "재단소",
                "탑햇간판",
                "milliner",
                "hatter",
                "couture",
                "boutique",
                "tailor-salon",
            ),
            "width": 8,
            "height": 10,
            "stamps": b5_stamps,
            "doorEvents": [
                {
                    "x": 1,
                    "y": 8,
                    "w": 1,
                    "h": 2,
                    "cavity": "cavity_single_1x2",
                    "doorClosed": "door_oak_single_f0",
                    "doorStrip": "door_oak_single_strip",
                },
            ],
        }
    )

    # =========================================================================
    # 6. `c24_twin_mansard_arcade` — 쌍둥이 맨사드 아케이드 상가
    #    (14x10, large, interior: ["shop", "general_store"])
    #    Twin Forward-Projecting 4w Mansard Wings (`x=0..3` & `x=10..13`, `y=0..9`)
    #    framing a Recessed 6w Glass-Skylit Shopping Gallery (`x=4..9, y=1..8`)!
    # =========================================================================
    b6_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 3, "y": 7},
        {"part": "bg_wall_slate1f_mA", "x": 10, "y": 5},
        {"part": "bg_wall_slate1f_mA", "x": 10, "y": 7},
        # --- Recessed Central 6w Shopping Gallery (x=4..9, y=1..8; tucked x=3..10, baseline y=8) ---
        *_mansard_crown(3, 1, 8, 1, slate_slabs, west_parapet=False, east_parapet=False, left_cap=False, right_cap=False),
        {"part": "c12_roof_lantern_cupola_2x2", "x": 6, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 4, "y": 2},
        {"part": "c11_roof_skylight_2x1", "x": 8, "y": 2},
        {"part": "c24_mansard_oculus_1x2", "x": 5, "y": 3},
        {"part": "c24_mansard_oculus_1x2", "x": 8, "y": 3},
        {
            "macro": "wall_span",
            "x": 3,
            "y": 5,
            "w": 8,
            "left": "sl_wall_ashlar_mA",
            "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
            "right": "sl_wall_ashlar_mB",
        },
        {"part": "tc2_win_guild_arch_2w", "x": 4, "y": 5},
        {"part": "c08_win_french_balcony_2w", "x": 6, "y": 5},
        {"part": "tc2_win_guild_arch_2w", "x": 8, "y": 5},
        {
            "macro": "wall_span",
            "x": 3,
            "y": 7,
            "w": 8,
            "left": "sl_wall_plinth_m",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_m",
        },
        {"part": "c02_win_book_display_2w", "x": 4, "y": 7},
        {"part": "cavity_double_2x2", "x": 6, "y": 7},
        {"part": "c02_win_bakery_display_2w", "x": 8, "y": 7},
        # Paved Arcade Promenade (`x=4..9, y=9`) with clear door approach at `x=6..7`
        *[
            {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 9}
            for cx in range(4, 10)
        ],
        {"part": "c14_addon_flower_stall_2x1", "x": 4, "y": 9},
        # Deep U-gallery AO seams along `x=4` & `x=9`
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 5},
    ]
    # Twin Forward-Projecting (+1 tile south to y=9!) West (`x=0..3`) & East (`x=10..13`) Mansard Wings
    for wx, sign_part, shop_win, lamp_x in [
        (0, "c24_sign_hatter_1x1", "c02_win_tailor_display_2w", 3),
        (10, "c14_sign_coffee_1x1", "tc_win_shop_awning_2w", 10),
    ]:
        b6_stamps.extend(
            [
                *_mansard_crown(wx, 0, 4, 1, slate_slabs),
                {"part": "c24_iron_cresting_2x1", "x": wx + 1, "y": 0},
                {"part": "c24_mansard_dormer_2x2", "x": wx + 1, "y": 2},
                {
                    "macro": "wall_span",
                    "x": wx,
                    "y": 4,
                    "w": 4,
                    "left": "sl_wall_ashlar_l",
                    "mids": ["sl_wall_ashlar_mA"],
                    "right": "sl_wall_ashlar_r",
                },
                {"part": "rm_win_juliette_lit_2w", "x": wx + 1, "y": 4},
                {
                    "macro": "band_span",
                    "x": wx,
                    "y": 6,
                    "w": 4,
                    "left": "sl_band_cornice_l",
                    "mids": ["sl_band_cornice_m"],
                    "right": "sl_band_cornice_r",
                },
                {"part": "c15_addon_bistro_awning_2x1", "x": wx + 1, "y": 6},
                {
                    "macro": "band_span",
                    "x": wx,
                    "y": 7,
                    "w": 4,
                    "left": "ge_band_stone_l",
                    "mids": ["ge_band_stone_m"],
                    "right": "ge_band_stone_r",
                },
                {"part": sign_part, "x": wx + (1 if wx == 0 else 2), "y": 7},
                {
                    "macro": "wall_span",
                    "x": wx,
                    "y": 8,
                    "w": 4,
                    "left": "sl_wall_plinth_l",
                    "mids": ["sl_wall_plinth_m"],
                    "right": "sl_wall_plinth_r",
                },
                {"part": shop_win, "x": wx + 1, "y": 8},
                {"part": "addon_lantern_lit", "x": lamp_x, "y": 8},
            ]
        )
    buildings.append(
        {
            "id": "c24_twin_mansard_arcade",
            "name": "쌍둥이 맨사드 아케이드 상가",
            "enName": "Twin Mansard Shopping Arcade Gallery",
            "description": "전방으로 1칸 돌출된 쌍둥이 맨사드 부티크 양익 사이에 유리 채광 랜턴을 얹은 아치형 쇼핑 갤러리 회랑이 자리한 파리 파사주풍 백화점 상가.",
            "cat": "town",
            "interior": ["shop", "general_store"],
            "tags": _mansard_tags(
                "아케이드상가",
                "파사주",
                "쇼핑갤러리",
                "쌍둥이상가",
                "백화점",
                "종합상점",
                "shopping-arcade",
                "passage-couvert",
                "galleria",
                "twin-mansard",
            ),
            "width": 14,
            "height": 10,
            "stamps": b6_stamps,
            "doorEvents": [
                {
                    "x": 6,
                    "y": 7,
                    "w": 2,
                    "h": 2,
                    "cavity": "cavity_double_2x2",
                    "doorClosed": "door_tavern_double_f0",
                    "doorStrip": "door_tavern_double_strip",
                },
            ],
        }
    )

    # =========================================================================
    # 7. `c24_bourgeois_mansard_villa` — 부르주아 맨사드 도시 저택
    #    (12x10, large, interior: ["house", "study"])
    #    L-stepped Parisian Hôtel Particulier: Forward Left 7w Limestone Villa (`y=0..9`)
    #    + Recessed Right 5w Carriage-Court & Orangery Wing (`y=2..8`)!
    # =========================================================================
    b7_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 6},
        {"part": "bg_wall_slate1f_mA", "x": 6, "y": 7},
        # --- Recessed Right 5w Carriage-Entry & Orangery Wing (x=7..11, y=2..8; tucked at x=6, baseline y=8) ---
        *_mansard_crown(6, 2, 6, 1, stone_slabs, west_parapet=False, left_cap=False),
        {"part": "c20_roof_cypress_urn_1x2", "x": 10, "y": 1},
        {"part": "c11_roof_skylight_2x1", "x": 8, "y": 3},
        {"part": "c24_mansard_oculus_1x2", "x": 8, "y": 4},
        {"part": "c24_mansard_oculus_1x2", "x": 10, "y": 4},
        {
            "macro": "band_span",
            "x": 6,
            "y": 6,
            "w": 6,
            "left": "ge_band_stone_m",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span",
            "x": 6,
            "y": 7,
            "w": 6,
            "left": "ge_wall_plinth_m",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "sl_win_lancet_pair_2w", "x": 8, "y": 7},
        {"part": "c08_addon_topiary_urn_1x2", "x": 10, "y": 7},
        {"part": "lf_ao_wing_seam_1x3", "x": 7, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 7},
        # Paved Carriage Forecourt (`x=7..11, y=9`)
        *[
            {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 9}
            for cx in range(7, 12)
        ],
        {"part": "c08_addon_marble_balustrade_2x1", "x": 9, "y": 9},
        # --- Forward Left 7w Bourgeois Mansard Townhouse (x=0..6, y=0..9; baseline y=9) ---
        *_mansard_crown(0, 0, 7, 2, stone_slabs),
        {"part": "c08_chimney_noble_pair_2x2", "x": 0, "y": 0},
        {"part": "c24_iron_cresting_2x1", "x": 2, "y": 0},
        {"part": "c24_iron_cresting_2x1", "x": 4, "y": 0},
        {"part": "c11_roof_skylight_2x1", "x": 2, "y": 1},
        {"part": "c11_roof_hatch_1x1", "x": 5, "y": 1},
        {"part": "c24_mansard_dormer_2x2", "x": 1, "y": 3},
        {"part": "c24_mansard_dormer_2x2", "x": 4, "y": 3},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 5,
            "w": 7,
            "left": "ge_wall_stone_l",
            "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"],
            "right": "ge_wall_stone_r",
        },
        {"part": "c08_win_french_balcony_2w", "x": 1, "y": 5},
        {"part": "c08_win_french_balcony_2w", "x": 4, "y": 5},
        {
            "macro": "band_span",
            "x": 0,
            "y": 7,
            "w": 7,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {"part": "c08_crest_pediment_2x1", "x": 2, "y": 7},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 8,
            "w": 7,
            "left": "ge_wall_plinth_l",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "c08_addon_topiary_urn_1x2", "x": 0, "y": 8},
        {"part": "addon_lantern_lit", "x": 1, "y": 8},
        {"part": "cavity_arch_2x2", "x": 2, "y": 8},
        {"part": "sl_win_noble_shutter", "x": 4, "y": 8},
        {"part": "c08_addon_topiary_urn_1x2", "x": 6, "y": 8},
    ]
    buildings.append(
        {
            "id": "c24_bourgeois_mansard_villa",
            "name": "부르주아 맨사드 도시 저택",
            "enName": "Bourgeois Mansard Town Villa",
            "description": "다듬돌 슬래브 평지붕과 유리 천창, 한 쌍의 굴뚝과 프랑스식 발코니를 갖춘 석회암 본채 우측으로 토피어리 화분과 마차 진입 정원이 1칸 물러선 부르주아 도시 저택.",
            "cat": "town",
            "interior": ["house", "study"],
            "tags": _mansard_tags(
                "도시저택",
                "부르주아저택",
                "오텔파르티큘리에",
                "귀족타운하우스",
                "마차정원",
                "토피어리",
                "town-villa",
                "hotel-particulier",
                "bourgeois-house",
                "city-mansion",
            ),
            "width": 12,
            "height": 10,
            "stamps": b7_stamps,
            "doorEvents": [
                {
                    "x": 2,
                    "y": 8,
                    "w": 2,
                    "h": 2,
                    "cavity": "cavity_arch_2x2",
                    "doorClosed": "door_arch_iron_f0",
                    "doorStrip": "door_arch_iron_strip",
                },
            ],
        }
    )

    # =========================================================================
    # 8. `c24_boulevard_press_office` — 맨사드 신문사·출판국
    #    (11x10, large, interior: ["printer", "study"])
    #    Reverse-stepped Fleet-Street/Parisian Press House:
    #    Recessed Left 4w Print Annex (`y=2..8`) + Forward Right 7w Clock-HQ (`y=0..9`)!
    # =========================================================================
    b8_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 6},
        {"part": "bg_wall_slate1f_mA", "x": 4, "y": 7},
        # --- Recessed Left 4w Steam-Press Workshop Annex (x=0..3, y=2..8; tucked to x=4, baseline y=8) ---
        *_mansard_crown(0, 2, 5, 1, slate_slabs, east_parapet=False, right_cap=False),
        {"part": "bg_chimney_2x2", "x": 1, "y": 1},
        {"part": "c16_roof_sawtooth_2x1", "x": 1, "y": 3},
        {"part": "c24_mansard_oculus_1x2", "x": 1, "y": 4},
        {
            "macro": "band_span",
            "x": 0,
            "y": 6,
            "w": 5,
            "left": "bg_band_l",
            "mids": ["bg_band_m"],
            "right": "bg_band_m",
        },
        {
            "macro": "wall_span",
            "x": 0,
            "y": 7,
            "w": 5,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_mB",
        },
        {"part": "bg_win_arch_lit_2w", "x": 1, "y": 7},
        # Headlines Bulletin Board & Paper Crates (`x=0..3, y=9`)
        *[
            {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 9}
            for cx in range(0, 4)
        ],
        {"part": "c02_addon_goods_crates_2x1", "x": 0, "y": 9},
        {"part": "c07_addon_notice_board_2x1", "x": 2, "y": 9},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 6},
        # --- Forward Right 7w Crimson-Brick & Slate Boulevard Press HQ (x=4..10, y=0..9; baseline y=9) ---
        *_mansard_crown(4, 1, 7, 1, slate_slabs),
        {"part": "c24_iron_cresting_2x1", "x": 4, "y": 1},
        {"part": "c19_roof_civic_clock_2x2", "x": 6, "y": 0},
        {"part": "c24_iron_cresting_2x1", "x": 8, "y": 1},
        {"part": "c24_mansard_dormer_2x2", "x": 5, "y": 3},
        {"part": "c24_mansard_dormer_2x2", "x": 8, "y": 3},
        {
            "macro": "wall_span",
            "x": 4,
            "y": 5,
            "w": 7,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "bg_win_balcony_2w", "x": 5, "y": 5},
        {"part": "bg_win_arch_lit_2w", "x": 8, "y": 5},
        {
            "macro": "band_span",
            "x": 4,
            "y": 7,
            "w": 7,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {"part": "c14_roof_signboard_2x1", "x": 6, "y": 7},
        {
            "macro": "wall_span",
            "x": 4,
            "y": 8,
            "w": 7,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "c16_sign_press_1x1", "x": 4, "y": 8},
        {"part": "c02_win_book_display_2w", "x": 5, "y": 8},
        {"part": "cavity_double_2x2", "x": 7, "y": 8},
        {"part": "c17_sign_owl_book_1x1", "x": 9, "y": 8},
        {"part": "addon_lantern_lit", "x": 10, "y": 8},
    ]
    buildings.append(
        {
            "id": "c24_boulevard_press_office",
            "name": "맨사드 신문사·출판국",
            "enName": "Mansard Boulevard Newspaper & Press Office",
            "description": "옥상 시계탑과 인쇄기 간판, 신간 서적 진열창을 갖춘 적벽돌·청석 편집국 본관 옆으로 톱니 채광창이 달린 윤전 인쇄 별관과 호외 게시판이 자리한 대로변 신문사.",
            "cat": "town",
            "interior": ["printer", "study"],
            "tags": _mansard_tags(
                "신문사",
                "출판국",
                "인쇄소",
                "편집국",
                "출판사",
                "호외게시판",
                "언론사",
                "press-office",
                "newspaper",
                "publishing-house",
                "printer",
                "gazette",
            ),
            "width": 11,
            "height": 10,
            "stamps": b8_stamps,
            "doorEvents": [
                {
                    "x": 7,
                    "y": 8,
                    "w": 2,
                    "h": 2,
                    "cavity": "cavity_double_2x2",
                    "doorClosed": "door_tavern_double_f0",
                    "doorStrip": "door_tavern_double_strip",
                },
            ],
        }
    )

    # =========================================================================
    # 9. `c24_mansard_grand_hotel` — 맨사드 그랜드 부티크 호텔
    #    (15x11, xlarge, interior: ["tavern", "inn_room"])
    #    Palatial 3-Bay Parisian Grand Hotel: 15w Recessed Suite Wings (`y=1..9`)
    #    + Central Forward-Projecting (+1 tile south to `y=10`) 5w Marquee Pavilion!
    # =========================================================================
    b9_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 8},
        {"part": "bg_wall_slate1f_mA", "x": 9, "y": 8},
        # --- Main 15w Copper-Topped Mansard Hotel Wings (x=0..14, y=1..9; baseline y=9) ---
        *_mansard_crown(0, 1, 15, 1, copper_slabs),
        {"part": "c08_chimney_noble_pair_2x2", "x": 1, "y": 0},
        {"part": "c24_iron_cresting_2x1", "x": 3, "y": 1},
        {"part": "c24_iron_cresting_2x1", "x": 10, "y": 1},
        {"part": "c08_chimney_noble_pair_2x2", "x": 12, "y": 0},
        {"part": "c24_mansard_dormer_2x2", "x": 1, "y": 3},
        {"part": "c24_mansard_oculus_1x2", "x": 3, "y": 3},
        {"part": "c24_mansard_oculus_1x2", "x": 11, "y": 3},
        {"part": "c24_mansard_dormer_2x2", "x": 12, "y": 3},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 5,
            "w": 15,
            "left": "sl_wall_ashlar_l",
            "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "rm_win_juliette_lit_2w", "x": 1, "y": 5},
        {"part": "tc_win_casement_lit_1w", "x": 3, "y": 5},
        {"part": "tc_win_casement_lit_1w", "x": 11, "y": 5},
        {"part": "rm_win_juliette_lit_2w", "x": 12, "y": 5},
        {
            "macro": "band_span",
            "x": 0,
            "y": 7,
            "w": 15,
            "left": "sl_band_cornice_l",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        {"part": "c15_addon_bistro_awning_2x1", "x": 1, "y": 7},
        {"part": "c15_addon_bistro_awning_2x1", "x": 12, "y": 7},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 8,
            "w": 15,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 8},
        {"part": "c08_addon_topiary_urn_1x2", "x": 3, "y": 8},
        {"part": "c08_addon_topiary_urn_1x2", "x": 11, "y": 8},
        {"part": "c03_win_warm_hearth_2w", "x": 12, "y": 8},
        # Vertical AO cast shadows flanking central marquee pavilion (`x=4` and `x=10`)
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 5},
        {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 10, "y": 8},
        # --- Central Forward-Projecting (+1 tile south to y=10!) 5w Hotel Canopy Pavilion (x=5..9, y=0..10) ---
        *_mansard_crown(5, 0, 5, 1, copper_slabs),
        {"part": "c24_iron_cresting_2x1", "x": 5, "y": 0},
        {"part": "c24_iron_cresting_2x1", "x": 8, "y": 0},
        {"part": "c21_roof_flagpole_1x2", "x": 7, "y": 0},
        {"part": "c24_mansard_oculus_1x2", "x": 6, "y": 2},
        {"part": "c24_mansard_oculus_1x2", "x": 8, "y": 2},
        # 3F Royal Suite (y=4..5)
        {
            "macro": "wall_span",
            "x": 5,
            "y": 4,
            "w": 5,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "tg_win_mullion_3x2_lit", "x": 6, "y": 4},
        # 2F Grand Salon Balcony (y=6..7)
        {
            "macro": "wall_span",
            "x": 5,
            "y": 6,
            "w": 5,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "tg_win_mullion_3x2_lit", "x": 6, "y": 6},
        # Hotel Marquee Canopy (y=8)
        *[{"part": "c20_marble_eave_1x1", "x": cx, "y": 8} for cx in range(5, 10)],
        {"part": "c14_addon_striped_awning_3x1", "x": 6, "y": 8},
        # 1F Concierge Entrance (y=9..10; baseline y=10!)
        {
            "macro": "wall_span",
            "x": 5,
            "y": 9,
            "w": 5,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "ge_portico_col_1x2", "x": 5, "y": 9},
        {"part": "cavity_double_2x2", "x": 6, "y": 9},
        {"part": "c03_sign_inn_bed_1x1", "x": 8, "y": 9},
        {"part": "ge_portico_col_1x2", "x": 9, "y": 9},
    ]
    buildings.append(
        {
            "id": "c24_mansard_grand_hotel",
            "name": "맨사드 그랜드 부티크 호텔",
            "enName": "Mansard Grand Boulevard Boutique Hotel",
            "description": "청동 평지붕과 철제 크레스팅 난간, 깃대와 돌출 캐노피 현관을 갖춘 중앙 파빌리온 양옆으로 환하게 불 밝힌 3층 객실 익랑이 펼쳐진 대로변 특급 그랜드 호텔.",
            "cat": "town",
            "interior": ["tavern", "inn_room"],
            "tags": _mansard_tags(
                "그랜드호텔",
                "부티크호텔",
                "고급여관",
                "대로호텔",
                "숙박업소",
                "오페라호텔",
                "grand-hotel",
                "boutique-hotel",
                "luxury-inn",
                "palace-hotel",
            ),
            "width": 15,
            "height": 11,
            "stamps": b9_stamps,
            "doorEvents": [
                {
                    "x": 6,
                    "y": 9,
                    "w": 2,
                    "h": 2,
                    "cavity": "cavity_double_2x2",
                    "doorClosed": "door_tavern_double_f0",
                    "doorStrip": "door_tavern_double_strip",
                },
            ],
        }
    )

    # =========================================================================
    # 10. `c24_mansard_notary_bank` — 맨사드 공증·신탁 은행
    #     (10x9, large, interior: ["waiting_room", "study"])
    #     Dignified heavy granite & ashlar Mansard trust bank:
    #     Forward Left 6w Vault Hall (`y=1..8`) + Recessed Right 4w Clock-Wing (`y=0..7`)!
    # =========================================================================
    b10_stamps: list[dict[str, Any]] = [
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 4},
        {"part": "bg_wall_slate1f_mA", "x": 5, "y": 6},
        # --- Recessed Right 4w Taller Clock & Archive Wing (x=6..9, y=0..7; tucked at x=5, baseline y=7) ---
        *_mansard_crown(5, 0, 5, 1, slate_slabs, west_parapet=False, left_cap=False),
        {"part": "c24_iron_cresting_2x1", "x": 7, "y": 0},
        {"part": "c24_mansard_oculus_1x2", "x": 7, "y": 2},
        {
            "macro": "wall_span",
            "x": 5,
            "y": 4,
            "w": 5,
            "left": "ge_wall_stone_mA",
            "mids": ["ge_wall_stone_mB", "ge_wall_stone_mA"],
            "right": "ge_wall_stone_r",
        },
        {"part": "c07_clockface_2x2", "x": 7, "y": 4},
        {
            "macro": "wall_span",
            "x": 5,
            "y": 6,
            "w": 5,
            "left": "cf_wall_granite_pmA",
            "mids": ["cf_wall_granite_pmB", "cf_wall_granite_pmA"],
            "right": "cf_wall_granite_pr",
        },
        {"part": "c09_win_prison_bars_2w", "x": 7, "y": 6},
        {"part": "lf_ao_wing_seam_1x3", "x": 6, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        # Paved recessed stone terrace (`x=6..9, y=8`)
        *[
            {"part": "tc2_courtyard_floor_mA" if cx % 2 == 0 else "tc2_courtyard_floor_mB", "x": cx, "y": 8}
            for cx in range(6, 10)
        ],
        {"part": "c08_addon_marble_balustrade_2x1", "x": 7, "y": 8},
        {"part": "c08_addon_topiary_urn_1x2", "x": 9, "y": 7},
        # --- Forward Left 6w Granite & Ashlar Banking Hall (x=0..5, y=1..8; baseline y=8) ---
        *_mansard_crown(0, 1, 6, 1, slate_slabs),
        {"part": "c24_iron_cresting_2x1", "x": 1, "y": 1},
        {"part": "c24_iron_cresting_2x1", "x": 3, "y": 1},
        {"part": "c11_roof_skylight_2x1", "x": 2, "y": 2},
        {"part": "c24_mansard_dormer_2x2", "x": 1, "y": 3},
        {"part": "c24_mansard_oculus_1x2", "x": 4, "y": 3},
        {
            "macro": "band_span",
            "x": 0,
            "y": 5,
            "w": 6,
            "left": "ge_band_stone_l",
            "mids": ["ge_band_stone_m"],
            "right": "ge_band_stone_r",
        },
        {"part": "c08_crest_pediment_2x1", "x": 1, "y": 5},
        {
            "macro": "band_span",
            "x": 0,
            "y": 6,
            "w": 6,
            "left": "sl_band_cornice_l",
            "mids": ["sl_band_cornice_m"],
            "right": "sl_band_cornice_r",
        },
        {"part": "c16_sign_mint_ingot_1x1", "x": 0, "y": 6},
        {"part": "c19_sign_scales_law_1x1", "x": 3, "y": 6},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 7,
            "w": 6,
            "left": "cf_wall_granite_pl",
            "mids": ["cf_wall_granite_pmA", "cf_wall_granite_pmB"],
            "right": "cf_wall_granite_pr",
        },
        {"part": "cavity_arch_2x2", "x": 1, "y": 7},
        {"part": "c09_win_prison_bars_2w", "x": 3, "y": 7},
        {"part": "addon_lantern_lit", "x": 5, "y": 7},
    ]
    buildings.append(
        {
            "id": "c24_mansard_notary_bank",
            "name": "맨사드 공증·신탁 은행",
            "enName": "Mansard Notary Chamber & Trust Bank",
            "description": "금화·천칭 엠블럼과 철창 금고창을 갖춘 중후한 화강암 맨사드 은행 본관 우측 뒤로 대형 시계판이 박힌 공증 기록 별관이 단차를 이루는 대로변 금융·공증 사무소.",
            "cat": "town",
            "interior": ["waiting_room", "study"],
            "tags": _mansard_tags(
                "은행",
                "공증사무소",
                "신탁은행",
                "법무사무소",
                "환전소",
                "금고",
                "금융관",
                "bank",
                "notary",
                "trust-bank",
                "counting-house",
                "vault",
            ),
            "width": 10,
            "height": 9,
            "stamps": b10_stamps,
            "doorEvents": [
                {
                    "x": 1,
                    "y": 7,
                    "w": 2,
                    "h": 2,
                    "cavity": "cavity_arch_2x2",
                    "doorClosed": "door_arch_iron_f0",
                    "doorStrip": "door_arch_iron_strip",
                },
            ],
        }
    )

    return buildings


def main() -> None:
    new_parts = author_c24_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])

    # Register strict semantic roles for C_NO_OPENING_OVERLAP & 2-layer separation
    lib.part_roles["c24_mansard_dormer_2x2"] = "window"
    lib.part_roles["c24_mansard_oculus_1x2"] = "window"
    lib.part_roles["c24_iron_cresting_2x1"] = "crown"
    lib.part_roles["c24_crest_lyre_2x1"] = "prop_addon"
    if "rm_cavity_marble_2x2" in lib.part_roles:
        lib.part_roles["rm_cavity_marble_2x2"] = "door_cavity"
    if "c07_clockface_2x2" in lib.part_roles:
        lib.part_roles["c07_clockface_2x2"] = "prop_addon"

    buildings = build_10_mansard_buildings()
    pack_doc = emit_pack_outputs(
        "cat24_mansard_boulevard",
        "맨사드·부르주아 대로 타운하우스 10종",
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=1,
    )
    tiers = [f"{b['id']}={b['tier']}({b['width']}x{b['height']})" for b in pack_doc["buildings"]]
    print(
        f"[{PACK_SLUG}] OK: new_parts={len(new_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}\n  "
        + "\n  ".join(tiers)
    )


if __name__ == "__main__":
    main()
