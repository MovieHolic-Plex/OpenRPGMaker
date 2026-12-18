#!/usr/bin/env python3
"""Category 39 (`cat39_rowhouses_urban_blocks` — 도심 연립상가·코너블록·아케이드 10종) Builder.

Authors 9 signature 16px modular urban parts (`c39_*`, strictly locked to the 91-color
`beodeul-city.json` palette with `pv=0`, `av=0`, `#000000=0px`, and non-opaque overlay
sub-cells) and assembles 10 dense urban rowhouse, corner-shop, covered-arcade, tenement,
and mixed-use city-block silhouettes obeying `building-gen-v2` SD1–SD5:

 1. `c39_twin_merchant_rowhouses`        — 쌍둥이 상인 연립 타운하우스 (9x12, 2 doors)
 2. `c39_triple_artisan_row_block`       — 3연 장인 상가주택 블록 (13x10, 3 doors)
 3. `c39_corner_clock_apothecary_flats`  — 시계간판 코너 약초방·연립아파트 (10x9, 2 doors)
 4. `c39_covered_stone_shopping_arcade`  — 석조 주랑 아케이드 상점가 (13x8, 3 doors)
 5. `c39_narrow_townhouse_alley_arch`    — 골목 아치 협소 3층 타운하우스 (5x9, 1 door)
 6. `c39_bookstore_tearoom_pair`         — 고서점·홍차방 문화 연립상가 (11x9, 2 doors)
 7. `c39_courtyard_apartment_tenement`   — 중정형 도심 연립 아파트 (13x10, 2 doors)
 8. `c39_tailor_hatmaker_florist_terrace`— 양복·모자·꽃집 3연 부티크 테라스 (12x9, 3 doors, featured GIF)
 9. `c39_boulevard_corner_bank_offices`  — 대로 코너 은행·상사 빌딩 (12x10, 2 doors)
10. `c39_grand_market_mixed_block`       — 중앙광장 복합 주상복합 블록 (14x10, 3 doors)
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
    BGEN_ROOT,
    UnifiedPartLibrary,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)

PACK_SLUG = "cat39_rowhouses_urban_blocks"
PACK_TITLE = "도심 연립상가·코너블록·아케이드 10종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# =============================================================================
# Locked 91-Color Beodeul City Palette Tokens (`beodeul-city.json`, #000000 = 0)
# =============================================================================

DK_UMBER = pal_color("#130d06")
DK_ESP = pal_color("#1e150a")
SHD_WARM = pal_color("#22150c")

# Iron / Slate / Dressed Limestone / Marble Ramp
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#5a5b62")
I4 = pal_color("#777579")
I5 = pal_color("#797a84")
S_SHD = pal_color("#929391")
S_MD = pal_color("#a8aaa7")
S_LT = pal_color("#c4c6c3")
S_CREAM = pal_color("#dee0dd")
S_LIME = pal_color("#d9d2be")
S_WHITE = pal_color("#f7fdff")

# Warm Plaster / Sandstone / Cream Ramp
P0 = pal_color("#867972")
P1 = pal_color("#9a8c81")
P2 = pal_color("#ad9d94")
P3 = pal_color("#c8b5a8")
P4 = pal_color("#e5d4c3")
P5 = pal_color("#f4ddcc")

# Seasoned Oak / Timber / Brass / Lantern Amber Ramp
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#653f23")
W5 = pal_color("#885a26")
W6 = pal_color("#ae6930")
W7 = pal_color("#c69250")
GLD0 = pal_color("#ba7033")
GLD1 = pal_color("#c97a33")
GLD2 = pal_color("#fbc10d")
GLD3 = pal_color("#f0df97")

# Brick / Crimson / Terracotta Ramp
R0 = pal_color("#341826")
R1 = pal_color("#502120")
R2 = pal_color("#6b2c2b")
R3 = pal_color("#7f3433")
R4 = pal_color("#923b3a")
R5 = pal_color("#a40100")
TC_SPICE = pal_color("#b85530")

# Cobalt / Sky Glass / Verdigris Teal Ramp
B0 = pal_color("#071528")
B1 = pal_color("#201e45")
B2 = pal_color("#212d42")
B3 = pal_color("#2e2b66")
B4 = pal_color("#524cb1")
B5 = pal_color("#cbc6e5")
TEAL_DK = pal_color("#374243")
TEAL_HI = pal_color("#3fa2ae")

# Emerald / Botanical Greens
G0 = pal_color("#3f723e")
G1 = pal_color("#618c3b")
G2 = pal_color("#729c44")
G3 = pal_color("#84ab52")
G4 = pal_color("#8bb14e")

COMMON_ROWHOUSE_URBAN_TAGS = [
    "버들항",
    "도심연립",
    "연립주택",
    "주상복합",
    "타운하우스",
    "코너상가",
    "아케이드",
    "단차",
    "평지붕",
    "상가블록",
    "beodeul",
    "rowhouse",
    "townhouse",
    "urban-block",
    "mixed-use",
    "corner-shop",
    "arcade",
    "stepped-roof",
]


class OverlayCanvas:
    """Deterministic 16px-grid RGBA overlay canvas guaranteeing non-opaque sub-cells."""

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

    def to_overlay_image(self, label: str) -> Image.Image:
        for ty in range(self.ht):
            for tx in range(self.wt):
                sub = self.arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
                assert not bool((sub == 255).all()), (
                    f"{label}: cell ({tx},{ty}) is 100% opaque; overlay must retain transparent pixels"
                )
        return Image.fromarray(self.arr, mode="RGBA")


# =============================================================================
# PART A — AUTHOR 9 NEW `c39_*` URBAN ROWHOUSE & ARCADE PARTS
# =============================================================================


def _build_sign_corner_clock_1x2() -> Image.Image:
    """`1x2` (`16x32`) Chamfered corner wrought-iron scroll bracket with gilded double-dial
    street clock and suspended emerald-glass apothecary/guild pendant (`role = prop_addon`).
    """
    cv = OverlayCanvas(1, 2)

    # Vertical iron wall mounting plate along left quoin (`x=1..2, y=3..24`)
    cv.vline(1, 3, 24, I0)
    cv.vline(2, 4, 23, I2)
    cv.px(1, 3, I4)
    cv.px(1, 24, I3)

    # Projecting upper wrought-iron scroll arm (`x=2..14, y=4..6`) + diagonal stay (`y=7..10`)
    cv.hline(2, 13, 5, I0)
    cv.hline(3, 12, 4, I3)
    cv.px(13, 4, GLD2)
    cv.px(14, 5, GLD3)  # curled brass scroll tip
    cv.px(13, 6, I1)
    cv.px(3, 7, I1)
    cv.px(4, 8, I2)
    cv.px(5, 9, I1)

    # Top brass finial spire (`x=8..9, y=6..8`)
    cv.px(8, 6, GLD3)
    cv.px(9, 6, GLD1)
    cv.hline(8, 9, 7, GLD2)

    # Octagonal Gilded Brass Turret Clock Case (`x=4..13, y=8..19`)
    cv.rect(6, 8, 11, 19, W2)
    cv.rect(4, 10, 13, 17, W2)
    cv.rect(5, 9, 12, 18, GLD2)
    cv.hline(6, 11, 8, GLD3)
    cv.vline(4, 10, 17, GLD3)
    cv.vline(13, 10, 17, GLD0)
    cv.hline(6, 11, 19, W3)

    # Crisp White Enamel Clock Dial (`x=6..11, y=10..17`) + Iron Hands at 10:10
    cv.rect(6, 10, 11, 17, S_WHITE)
    cv.hline(6, 11, 17, S_CREAM)
    cv.vline(11, 10, 17, S_LT)
    # Cardinal hour ticks
    cv.px(8, 10, I2)
    cv.px(8, 17, I2)
    cv.px(6, 13, I2)
    cv.px(11, 13, I2)
    # Clock hands (`8..9, 13..14` center arbor)
    cv.px(8, 13, I0)
    cv.px(7, 12, I0)
    cv.px(9, 12, I0)
    cv.px(10, 11, I1)
    cv.px(8, 14, GLD1)

    # Suspended Emerald-Glass Phial / Brass Mortar Pendant (`x=6..11, y=21..28`)
    cv.vline(8, 20, 21, I1)
    cv.vline(9, 20, 21, I4)
    cv.hline(7, 10, 22, GLD3)
    cv.rect(6, 23, 11, 26, TEAL_HI)
    cv.vline(6, 23, 26, S_WHITE)
    cv.px(7, 24, G4)
    cv.px(8, 25, G2)
    cv.vline(11, 23, 26, TEAL_DK)
    cv.hline(7, 10, 27, GLD2)
    cv.hline(8, 9, 28, GLD0)

    return cv.to_overlay_image("c39_sign_corner_clock_1x2")


def _build_addon_lamp_bracket_1x2() -> Image.Image:
    """`1x2` (`16x32`) Ornate wrought-iron S-scroll street-lamp bracket with copper hood
    and glowing warm amber-gold hexagonal gas lantern (`role = prop_addon`).
    """
    cv = OverlayCanvas(1, 2)

    # Carved limestone corbel & iron wall plate (`x=5..10, y=13..22`)
    cv.rect(6, 14, 9, 21, I1)
    cv.vline(6, 14, 21, I4)
    cv.hline(6, 9, 14, S_CREAM)

    # Wrought-iron gooseneck scroll arm rising to lantern (`x=5..11, y=4..14`)
    cv.hline(6, 10, 5, I1)
    cv.px(5, 6, I3)
    cv.px(11, 6, I0)
    cv.px(7, 4, GLD2)
    cv.px(8, 4, GLD3)  # brass finial
    cv.vline(5, 7, 12, I2)
    cv.px(6, 13, I1)

    # Hexagonal Copper-Hooded Street Lantern (`x=4..11, y=6..16`)
    cv.hline(5, 10, 6, TEAL_HI)
    cv.hline(4, 11, 7, TEAL_DK)
    cv.hline(3, 12, 8, I0)  # projecting lantern drip brim

    # Glowing Hexagonal Glass Cage (`x=4..11, y=9..14`)
    cv.rect(4, 9, 11, 14, GLD1)
    cv.rect(5, 9, 10, 13, GLD2)
    cv.rect(6, 10, 9, 12, GLD3)
    cv.rect(7, 10, 8, 11, S_WHITE)  # bright gas-mantle core
    cv.vline(4, 9, 14, I0)
    cv.vline(11, 9, 14, I0)
    cv.vline(7, 9, 14, W4)          # thin iron cage rib

    # Molded Brass Lantern Base & Drop Acorn (`x=5..10, y=15..18`) + wall shadow
    cv.hline(5, 10, 15, W4)
    cv.hline(6, 9, 16, GLD2)
    cv.px(7, 17, GLD3)
    cv.px(8, 17, I0)
    cv.vline(10, 16, 22, SHD_WARM)

    return cv.to_overlay_image("c39_addon_lamp_bracket_1x2")


def _build_arcade_stone_pier_1x2() -> Image.Image:
    """`1x2` (`16x32`) Continuous shopping-arcade dressed limestone pier with twin arch
    springer shoulders, fluted shaft & granite plinth (`role = arcade_bay`).
    """
    cv = OverlayCanvas(1, 2)

    # 1. Top Twin Arch Springer Shoulders (`x=0..15, y=0..8`) — flares wide to form arcade arches!
    for y in range(0, 9):
        # Taper from full 16px (`x=0..15`) at y=0..3 inward to shaft (`x=2..13`) at y=8
        inset = 0 if y <= 3 else min(2, (y - 2) // 2)
        xl, xr = inset, 15 - inset
        for x in range(xl, xr + 1):
            if y == 0:
                c = S_WHITE if x < 12 else S_CREAM
            elif y == 1:
                c = P5 if x < 11 else P3
            elif y == 6:
                c = S_WHITE  # carved abacus capital molding
            elif y == 7:
                c = P3
            elif y == 8:
                c = I1       # crisp necking shadow under capital
            elif x == xl and inset > 0:
                c = I1       # left intrados arch shadow
            elif x == xr and inset > 0:
                c = I0       # right intrados arch shadow
            else:
                c = S_LIME if x < 10 else P3
            cv.px(x, y, c)
    # Carved brass/gold rosette medallion centered in pier spandrel (`x=7..8, y=3..4`)
    cv.rect(7, 3, 8, 4, GLD2)
    cv.px(7, 3, GLD3)

    # 2. Fluted Dressed-Limestone Pier Shaft (`x=2..13, y=9..25`, `x=0..1` & `x=14..15` transparent!)
    for y in range(9, 26):
        for x in range(2, 14):
            if x == 2:
                c = I2
            elif x == 3:
                c = S_WHITE if y % 6 != 0 else P3
            elif x in (5, 8, 11):
                c = P2 if y % 6 != 0 else P1  # vertical classical flute grooves
            elif x == 12:
                c = P2
            elif x == 13:
                c = I0  # crisp east cast shadow
            elif y % 6 == 0:
                c = P3  # ashlar drum joint
            else:
                c = P5 if x < 8 else S_LIME
            cv.px(x, y, c)

    # 3. Heavy Molded Granite & Slate Wheel-Guard Plinth (`x=1..14, y=26..31`)
    cv.hline(1, 14, 26, S_WHITE)
    cv.rect(1, 27, 14, 30, I3)
    cv.vline(1, 27, 30, S_LT)
    cv.vline(2, 27, 30, I5)
    cv.vline(13, 27, 30, I1)
    cv.vline(14, 27, 31, I0)
    cv.hline(1, 14, 31, I0)

    return cv.to_overlay_image("c39_arcade_stone_pier_1x2")


def _build_crown_skylight_rail_3x1() -> Image.Image:
    """`3x1` (`48x16`) Sloped 3/4 celadon-and-sky rooftop skylight flanked by wrought-iron
    terrace safety railings & brass post finials (`role = crown`).
    """
    cv = OverlayCanvas(3, 1)

    # 1. Flanking Wrought-Iron Rooftop Terrace Rails (`x=2..12` and `x=35..45`, `y=5..13`)
    for rx0, rx1 in ((2, 12), (35, 45)):
        # Top & bottom iron rails
        cv.hline(rx0, rx1, 6, I1)
        cv.hline(rx0, rx1, 7, I4)
        cv.hline(rx0, rx1, 12, I0)
        # Vertical balusters every 2px + outer brass ball finials
        for bx in range(rx0, rx1 + 1, 2):
            cv.vline(bx, 7, 12, I1 if bx % 4 == 0 else I3)
        post_x = rx0 if rx0 == 2 else rx1
        cv.vline(post_x, 5, 13, I0)
        cv.px(post_x, 4, GLD3)
        cv.px(post_x, 5, GLD2)

    # 2. Central True-3/4 Beveled Studio Skylight Lantern (`x=12..35, y=2..14`, SD3 horizontal ridge!)
    # Cast shadow on flat roof (`x=12..36, y=14`)
    cv.hline(12, 36, 14, I0)
    # Stone & lead flashing curb (`x=12..35, y=11..13`)
    cv.rect(12, 11, 35, 13, S_LT)
    cv.hline(12, 35, 11, S_WHITE)
    cv.hline(12, 35, 13, I2)

    # Gentle 3/4 beveled glass skylight roof (`y=3..10`, max 3px bevel -> wide 18px horizontal ridge!)
    for y in range(3, 11):
        inset = max(0, 6 - y)  # 3, 2, 1, 0, 0, 0, 0, 0
        xl, xr = 12 + inset, 35 - inset
        for x in range(xl, xr + 1):
            if y == 3:
                c = GLD3 if x < 26 else GLD2  # horizontal brass ridge crest
            elif y == 4:
                c = I4 if x % 5 == 0 else TEAL_HI
            elif y == 10:
                c = S_CREAM if x < 28 else S_MD
            elif x in (xl, xr):
                c = S_CREAM if x == xl else I1
            elif (x - 13) % 5 == 0:
                c = I2  # iron skylight glazing muntins
            else:
                diag = (x + y) % 6
                if diag == 0 and x < 30:
                    c = S_WHITE
                elif diag == 1:
                    c = B5
                elif y <= 6:
                    c = B4
                else:
                    c = TEAL_HI if (x + y) % 3 == 0 else B2
            cv.px(x, y, c)

    return cv.to_overlay_image("c39_crown_skylight_rail_3x1")


def _build_striped_awning(
    w_tiles: int,
    label: str,
    col_hi: tuple[int, int, int, int],
    col_md: tuple[int, int, int, int],
    col_lo: tuple[int, int, int, int],
    alt_hi: tuple[int, int, int, int],
    alt_md: tuple[int, int, int, int],
    alt_lo: tuple[int, int, int, int],
) -> Image.Image:
    """Shared crisp 3/4 sloped merchant canopy awning generator (`2x1` or `3x1` overlay)."""
    cv = OverlayCanvas(w_tiles, 1)
    x_end = w_tiles * 16 - 3

    # Bolted seasoned-oak wall ledger bar (`y=2`)
    cv.hline(2, x_end, 2, W2)
    cv.hline(3, x_end - 1, 3, GLD2)

    for x in range(2, x_end + 1):
        stripe = ((x - 2) // 4) % 2 == 0
        c_hi = col_hi if stripe else alt_hi
        c_md = col_md if stripe else alt_md
        c_lo = col_lo if stripe else alt_lo
        cv.rect(x, 4, x, 6, c_hi)
        cv.rect(x, 7, x, 9, c_md)
        cv.px(x, 10, c_lo)
        # Scalloped valance fringe (`y=11..12`) + crisp cast shadow (`y=13`)
        if (x - 2) % 4 in (0, 1, 2):
            cv.px(x, 11, GLD2 if not stripe else c_md)
            cv.px(x, 12, c_lo)
            cv.px(x, 13, DK_UMBER)
        else:
            cv.px(x, 11, DK_UMBER)
            cv.px(x, 12, SHD_WARM)

    # Wrought-iron side spear stays
    cv.vline(2, 9, 13, I1)
    cv.px(3, 12, I4)
    cv.vline(x_end, 9, 13, I0)
    cv.px(x_end - 1, 12, I2)

    return cv.to_overlay_image(label)


def _build_sign_brass_plaque_1x1() -> Image.Image:
    """`1x1` (`16x16`) Burnished brass & indigo-enamel oval urban house-number plaque
    with wrought-iron mail-slot trim below (`role = prop_addon`).
    """
    cv = OverlayCanvas(1, 1)

    # Oval brass-rimmed house number plaque (`x=3..12, y=3..9`)
    cv.rect(4, 3, 11, 9, W2)
    cv.rect(3, 4, 12, 8, GLD2)
    cv.hline(4, 11, 3, GLD3)
    cv.vline(3, 4, 8, GLD3)
    cv.vline(12, 4, 8, GLD0)
    cv.rect(4, 4, 11, 8, B0)
    # Crisp gilded numeral "39" / twin digits (`x=5..10, y=5..7`)
    cv.px(5, 5, GLD3)
    cv.px(6, 5, GLD2)
    cv.px(6, 6, GLD3)
    cv.px(5, 7, GLD2)
    cv.px(6, 7, GLD2)
    cv.px(9, 5, GLD3)
    cv.px(10, 5, GLD2)
    cv.px(9, 6, GLD2)
    cv.px(10, 6, GLD3)
    cv.px(10, 7, GLD2)

    # Polished brass mail-slot / bell plate (`x=4..11, y=11..13`)
    cv.rect(4, 11, 11, 13, GLD1)
    cv.hline(4, 11, 11, GLD3)
    cv.hline(5, 10, 12, DK_UMBER)  # mail slot opening
    cv.hline(5, 11, 14, SHD_WARM)

    return cv.to_overlay_image("c39_sign_brass_plaque_1x1")


def _build_win_fire_escape_2w() -> Image.Image:
    """`2x2` (`32x32`) Twin warm-lit urban apartment sash windows fronted by a cantilevered
    wrought-iron fire-escape balcony, diagonal iron stair-ladder & crimson geranium pot
    (`role = window`, checked by `C_NO_OPENING_OVERLAP`).
    """
    cv = OverlayCanvas(2, 2)

    # 1. Twin Limestone-Lintelled Urban Sash Windows (`x=5..14` and `x=17..26`, `y=2..23`)
    for wx0 in (5, 17):
        # Dressed stone lintel (`y=2..3`)
        cv.hline(wx0 - 1, wx0 + 10, 2, S_WHITE)
        cv.hline(wx0 - 1, wx0 + 10, 3, P3)
        # Window casing (`x=wx0..wx0+9, y=4..22`)
        cv.rect(wx0, 4, wx0 + 9, 22, W1)
        cv.vline(wx0, 4, 22, P5)
        cv.vline(wx0 + 9, 4, 22, P1)
        # Upper cool evening sky-reflecting sash (`y=5..12`)
        cv.rect(wx0 + 1, 5, wx0 + 8, 12, B2)
        cv.px(wx0 + 2, 6, S_WHITE)
        cv.px(wx0 + 3, 7, B5)
        cv.px(wx0 + 2, 8, B4)
        # Sash meeting rail (`y=13`)
        cv.hline(wx0 + 1, wx0 + 8, 13, P5)
        # Lower warm amber-lit apartment interior (`y=14..21`)
        cv.rect(wx0 + 1, 14, wx0 + 8, 21, GLD2)
        cv.rect(wx0 + 2, 15, wx0 + 6, 19, GLD3)
        cv.vline(wx0 + 4, 5, 21, W2)  # center vertical muntin

    # 2. Cantilevered Wrought-Iron Fire-Escape Balcony Platform (`x=2..29, y=15..25`)
    # Top iron handrail with brass corner balls (`y=15`)
    cv.px(2, 14, GLD3)
    cv.px(29, 14, GLD2)
    cv.hline(2, 29, 15, I0)
    cv.hline(3, 28, 16, I4)
    # Vertical wrought-iron balusters (`y=16..23`)
    for bx in range(2, 30, 3):
        cv.vline(bx, 16, 23, I0 if bx % 2 == 0 else I2)
    # Potted crimson geranium on left balcony corner (`x=4..8, y=18..23`)
    cv.rect(5, 21, 7, 23, TC_SPICE)
    cv.rect(4, 19, 8, 20, G2)
    cv.px(5, 18, R5)
    cv.px(7, 18, R5)
    cv.px(6, 19, G4)

    # Slotted iron grate deck (`x=2..29, y=23..25`) + diagonal wall brackets & cast shadow
    cv.hline(2, 29, 23, I3)
    cv.hline(2, 29, 24, I0)
    cv.hline(3, 29, 25, SHD_WARM)
    for kx in (4, 15, 27):
        cv.px(kx, 26, I0)
        cv.px(kx, 27, I1)
        cv.px(kx + 1, 26, SHD_WARM)

    # 3. Diagonal Wrought-Iron Fire-Escape Drop Ladder on Right (`x=19..28, y=17..30`)
    for step in range(13):
        ly = 17 + step
        lx = 19 + (step * 6) // 12
        cv.px(lx, ly, I4)
        cv.px(lx + 4, ly, I0)
        if step % 3 == 1:
            cv.hline(lx + 1, lx + 3, ly, I2)

    return cv.to_overlay_image("c39_win_fire_escape_2w")


def _build_arcade_alley_arch_2x2() -> Image.Image:
    """`2x2` (`32x32`) Vaulted side-alley passage archway with dressed limestone voussoirs,
    hanging alley lantern, and cobblestone passage mouth (`role = arcade_bay`).
    """
    cv = OverlayCanvas(2, 2)

    # Keep outer top pixels (`x=0, 31`, `y=0`) transparent so neither top cell is 100% opaque,
    # and keep `x=0` at `y=18..20` transparent so bottom cells stay strict overlays too!
    # 1. Dressed Pale-Limestone Voussoir Arch & Keystone (`x=2..29, y=1..11`)
    arch_outer = {
        1: (10, 21),
        2: (7, 24),
        3: (5, 26),
        4: (3, 28),
        5: (2, 29),
        6: (2, 29),
        7: (1, 30),
        8: (1, 30),
        9: (1, 30),
        10: (1, 30),
    }
    arch_inner = {
        5: (11, 20),
        6: (9, 22),
        7: (7, 24),
        8: (6, 25),
        9: (5, 26),
        10: (5, 26),
    }
    for y, (xo0, xo1) in arch_outer.items():
        xi0, xi1 = arch_inner.get(y, (99, -1))
        for x in range(xo0, xo1 + 1):
            if xi0 <= x <= xi1:
                c = DK_UMBER if y <= 7 else B0
            elif y <= 2 and 14 <= x <= 17:
                c = S_WHITE if x <= 15 else S_LIME  # raised central keystone
            elif x == xo0 or y == 1:
                c = S_WHITE
            elif x == xo1:
                c = I1
            elif (x + y) % 5 == 0:
                c = P2  # radial voussoir stone joints
            else:
                c = P5 if x < 16 else S_LIME
            cv.px(x, y, c)

    # 2. Limestone Pier Jambs (`x=1..5` and `x=26..30`, `y=11..30`) + Deep Vaulted Alley (`x=6..25`)
    for y in range(11, 31):
        # Left sunlit jamb (`x=1..5`)
        for x in range(1, 6):
            if x == 1:
                c = S_WHITE if y % 5 != 0 else P3
            elif x == 5:
                c = I0
            elif y % 5 == 0:
                c = P2
            else:
                c = P5 if x <= 3 else S_LIME
            cv.px(x, y, c)
        # Right shaded jamb (`x=26..30`)
        for x in range(26, 31):
            if x == 26:
                c = I1
            elif x == 30:
                c = I0
            elif y % 5 == 0:
                c = P1
            else:
                c = S_LIME if x <= 27 else P2
            cv.px(x, y, c)

        # Recessed vaulted passage interior (`x=6..25`)
        for x in range(6, 26):
            if y <= 23:
                # Deep barrel-vaulted brick/stone shadow receding into city block
                if x in (6, 7) or y <= 13:
                    c = DK_UMBER
                elif (x + y * 2) % 7 == 0:
                    c = R1
                else:
                    c = DK_ESP if y < 19 else W1
            else:
                # Sunlit/dappled cobblestone alley floor (`y=24..30`)
                stone_mod = ((x + (y % 2) * 2) % 4 == 0) or (y % 2 == 0 and x % 3 == 0)
                if y <= 25:
                    c = I1 if stone_mod else I2
                elif y <= 28:
                    c = I2 if stone_mod else I4
                else:
                    c = I3 if stone_mod else S_SHD
            cv.px(x, y, c)

    # Glowing iron lantern suspended from vault crown (`x=15..16, y=8..15`)
    cv.vline(15, 8, 10, I3)
    cv.rect(14, 11, 17, 14, GLD1)
    cv.rect(15, 11, 16, 13, GLD3)
    cv.px(15, 12, S_WHITE)
    cv.hline(14, 17, 10, I1)
    cv.hline(15, 16, 15, W3)

    # Bottom stone curb shadow on jambs (`y=31`, leaving `x=0, 31` transparent)
    cv.hline(1, 5, 31, I0)
    cv.hline(26, 30, 31, I0)
    cv.hline(6, 25, 31, I2)

    return cv.to_overlay_image("c39_arcade_alley_arch_2x2")


def author_c39_parts() -> list[Path]:
    """Generate and strictly verify all 9 `c39_*` urban rowhouse & arcade parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders: list[tuple[str, Image.Image]] = [
        ("c39_sign_corner_clock_1x2.png", _build_sign_corner_clock_1x2()),
        ("c39_addon_lamp_bracket_1x2.png", _build_addon_lamp_bracket_1x2()),
        ("c39_arcade_stone_pier_1x2.png", _build_arcade_stone_pier_1x2()),
        ("c39_crown_skylight_rail_3x1.png", _build_crown_skylight_rail_3x1()),
        (
            "c39_addon_awning_emerald_2x1.png",
            _build_striped_awning(2, "c39_addon_awning_emerald_2x1", G3, G2, G0, P5, P4, P2),
        ),
        (
            "c39_addon_awning_cobalt_3x1.png",
            _build_striped_awning(3, "c39_addon_awning_cobalt_3x1", B4, B3, B1, S_WHITE, P5, P3),
        ),
        ("c39_sign_brass_plaque_1x1.png", _build_sign_brass_plaque_1x1()),
        ("c39_win_fire_escape_2w.png", _build_win_fire_escape_2w()),
        ("c39_arcade_alley_arch_2x2.png", _build_arcade_alley_arch_2x2()),
    ]
    saved: list[Path] = []
    for fname, im in builders:
        saved.append(save_verified_part(im, PARTS_DIR / fname))
    return saved


# =============================================================================
# PART B — ASSEMBLE 10 DENSE URBAN ROWHOUSE & MIXED-USE BLOCK BUILDINGS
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
    north_mid: str = "rd_parapet_north_m_1x1",
    south_mid: str = "rd_parapet_south_m_1x1",
) -> list[dict[str, Any]]:
    """Stamp a stone/brick/terracotta-parapet flat-roof volume (`x0..x0+w-1`, `y_north..y_north+deck_rows`)."""
    assert w >= 3 and deck_rows >= 1
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    use_stone_corners = north_mid == "rd_parapet_north_m_1x1"
    nw_p = "rd_parapet_north_nw_1x1" if (west_parapet and use_stone_corners) else north_mid
    ne_p = "rd_parapet_north_ne_1x1" if (east_parapet and use_stone_corners) else north_mid
    sw_p = "rd_parapet_south_sw_1x1" if (west_parapet and use_stone_corners) else south_mid
    se_p = "rd_parapet_south_se_1x1" if (east_parapet and use_stone_corners) else south_mid

    stamps: list[dict[str, Any]] = [
        {"part": nw_p, "x": x0, "y": y_north},
        *[{"part": north_mid, "x": cx, "y": y_north} for cx in range(x0 + 1, x1)],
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
        stamps.append({"part": south_mid, "x": cx, "y": y_south})
    stamps.append({"part": se_p, "x": x1, "y": y_south})
    return stamps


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
    """Flat-topped Mansard roof volume (`deck_rows + 3` tiles tall: `y_north .. y_north+deck_rows+2`)."""
    eaves: list[dict[str, Any]] = []
    ey = y_north + deck_rows + 1
    for i in range(w):
        cx = x0 + i
        if i == 0 and left_cap:
            pid = "c24_mansard_eave_l"
        elif i == w - 1 and right_cap:
            pid = "c24_mansard_eave_r"
        else:
            pid = "c24_mansard_eave_m"
        eaves.append({"part": pid, "x": cx, "y": ey})
    return [
        *_flat_parapet_deck(
            x0, y_north, w, deck_rows, slab_variants,
            west_parapet=west_parapet, east_parapet=east_parapet,
        ),
        *eaves,
    ]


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


def _paved_walk(x0: int, x1: int, y0: int, y1: int) -> list[dict[str, Any]]:
    return [
        {
            "part": "tc2_courtyard_floor_mA" if (cx + cy) % 2 == 0 else "tc2_courtyard_floor_mB",
            "x": cx,
            "y": cy,
        }
        for cy in range(y0, y1 + 1)
        for cx in range(x0, x1 + 1)
    ]


def _urban_tags(*extra: str) -> list[str]:
    return list(dict.fromkeys([*COMMON_ROWHOUSE_URBAN_TAGS, *extra]))


def build_10_urban_rowhouse_blocks() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []
    stone_slabs = ["c11_slab_stone_a", "c11_slab_stone_b"]
    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]
    copper_slabs = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]

    # =========================================================================
    # 1. `c39_twin_merchant_rowhouses` — 쌍둥이 상인 연립 타운하우스 (9x12, 2 doors)
    #    2 joined 3-story stepped townhouses:
    #    - Left Unit A (x=0..4, 5w, forward baseline y=11, top y=0): Flemish
    #      Crowstep Red-Brick 3F Merchant House + Dedicated Cornice Awning + Door #1
    #    - Right Unit B (x=5..8, 4w, recessed -1 tile baseline y=10, lower flat
    #      slate-and-iron-cresting roof y=2..3): Pale Limestone 3F Townhouse + Door #2
    # =========================================================================
    st_01: list[dict[str, Any]] = [
        # --- Recessed Right Unit B: 4w Dressed Limestone 3F Townhouse (x=4..8 backing, visible x=5..8, y=1..10) ---
        *_flat_parapet_deck(4, 2, 5, 1, slate_slabs, west_parapet=False, east_parapet=True),
        {"part": "dw_chimney_limestone_1x2", "x": 8, "y": 1},
        {"part": "c24_iron_cresting_2x1", "x": 5, "y": 2},
        {
            "macro": "wall_span", "x": 4, "y": 4, "w": 5,
            "left": "sl_wall_ashlar_mA",
            "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
        {"part": "sl_win_ashlar_day_2w", "x": 6, "y": 4},
        {
            "macro": "wall_span", "x": 4, "y": 6, "w": 5,
            "left": "sl_wall_ashlar_mB",
            "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 6},
        {"part": "c08_win_french_balcony_2w", "x": 6, "y": 6},
        {
            "macro": "band_span", "x": 4, "y": 8, "w": 5,
            "left": "sl_band_cornice_m", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r",
        },
        {
            "macro": "wall_span", "x": 4, "y": 9, "w": 5,
            "left": "sl_wall_plinth_m",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 8},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 9},
        {"part": "c39_sign_brass_plaque_1x1", "x": 5, "y": 9},
        {"part": "cavity_single_1x2", "x": 6, "y": 9},
        {"part": "sl_win_balustrade_1w", "x": 7, "y": 9},
        {"part": "c39_addon_lamp_bracket_1x2", "x": 8, "y": 9},
        # Paved stoop in front of Unit B (y=11; x=5..6 kept clear south of Door #2!)
        *_paved_walk(5, 8, 11, 11),
        {"part": "c01_addon_flowerbed_2x1", "x": 7, "y": 11},

        # --- Forward Left Unit A: 5w Crowstep Red-Brick 3F Merchant Townhouse (x=0..4, y=0..11) ---
        {"part": "eu_flemish_crowstep_gable_5w", "x": 0, "y": 0},
        {
            "macro": "wall_span", "x": 0, "y": 5, "w": 5,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "c25_win_dutch_cross_2w", "x": 1, "y": 5},
        {"part": "bg_win_merchant_1w", "x": 3, "y": 5},
        {
            "macro": "wall_span", "x": 0, "y": 7, "w": 5,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "bg_win_balcony_2w", "x": 1, "y": 7},
        {"part": "bg_win_merchant_1w", "x": 3, "y": 7},
        {
            "macro": "band_span", "x": 0, "y": 9, "w": 5,
            "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
        },
        {"part": "c39_addon_awning_emerald_2x1", "x": 2, "y": 9},
        {
            "macro": "wall_span", "x": 0, "y": 10, "w": 5,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "c39_sign_brass_plaque_1x1", "x": 0, "y": 10},
        {"part": "cavity_single_1x2", "x": 1, "y": 10},
        {"part": "c02_win_tailor_display_2w", "x": 2, "y": 10},
        {"part": "c39_addon_lamp_bracket_1x2", "x": 4, "y": 10},
    ]
    buildings.append({
        "id": "c39_twin_merchant_rowhouses",
        "name": "쌍둥이 상인 연립 타운하우스",
        "enName": "Twin-Frontage Stepped Merchant Rowhouses",
        "description": "높은 계단박공 적벽돌 3층 상인 저택과 한 칸 북쪽으로 물러선 석회암 평지붕 3층 타운하우스가 맞벽으로 결합된 연립주택. 황동 번지 명패와 두 개의 독립 현관문, 뚜렷한 지붕·바닥선 단차가 도심 가구(街區)의 깊이감을 만든다.",
        "cat": "town",
        "interior": ["house", "shop"],
        "tags": _urban_tags(
            "쌍둥이주택", "상인주택", "맞벽연립", "2연주택", "적벽돌석회암", "민가", "상점",
            "twin-rowhouse", "merchant-townhouse", "duplex", "two-door",
        ),
        "width": 9,
        "height": 12,
        "stamps": st_01,
        "doorEvents": [
            _single_oak_door(1, 10),
            _single_oak_door(6, 9),
        ],
    })

    # =========================================================================
    # 2. `c39_triple_artisan_row_block` — 3연 장인 상가주택 블록 (13x10, 3 doors)
    #    3 rhythmic connected urban shop-homes (4w + 5w + 4w = 13w):
    #    - West (x=0..3, forward y=9): Terracotta-Parapet Flat-Roof Luthier + Emerald Awning + Door #1
    #    - Center (x=4..8, recessed y=8): Copper-Flat Bakery + Smokestack + Cobalt 3w Awning + Door #2
    #    - East (x=9..12, forward y=9): Scrolled Dutch Bell-Gable Chandler/Craft + Crimson Awning + Door #3
    # =========================================================================
    st_02: list[dict[str, Any]] = [
        # --- Center Recessed Unit B: 5w Copper-Flat Artisan Bakery & Residence (x=3..9 backing, visible x=4..8, y=0..8) ---
        *_flat_parapet_deck(3, 1, 7, 2, copper_slabs, west_parapet=False, east_parapet=False),
        {"part": "c04_chimney_smokestack_2x2", "x": 4, "y": 0},
        {"part": "c14_roof_signboard_2x1", "x": 6, "y": 1},
        {
            "macro": "wall_span", "x": 3, "y": 4, "w": 7,
            "left": "bg_wall_brick2f_mA",
            "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
            "right": "bg_wall_brick2f_mA",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 4},
        {"part": "c25_win_dutch_cross_2w", "x": 5, "y": 4},
        {"part": "bg_win_merchant_1w", "x": 7, "y": 4},
        {
            "macro": "band_span", "x": 3, "y": 6, "w": 7,
            "left": "bg_band_m", "mids": ["bg_band_m"], "right": "bg_band_m",
        },
        {"part": "c39_addon_awning_cobalt_3x1", "x": 5, "y": 6},
        {
            "macro": "wall_span", "x": 3, "y": 7, "w": 7,
            "left": "bg_wall_slate1f_mA",
            "mids": ["bg_wall_slate1f_mB", "bg_wall_slate1f_mA"],
            "right": "bg_wall_slate1f_mA",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 6},
        {"part": "c29_sign_pretzel_1x1", "x": 4, "y": 7},
        {"part": "cavity_single_1x2", "x": 5, "y": 7},
        {"part": "c02_win_bakery_display_2w", "x": 6, "y": 7},
        {"part": "c39_addon_lamp_bracket_1x2", "x": 8, "y": 7},
        *_paved_walk(4, 8, 9, 9),
        {"part": "c04_addon_grain_sacks_2x1", "x": 7, "y": 9},

        # --- West Forward Unit A: 4w Terracotta-Parapet Flat-Roof Luthier & Craft Home (x=0..3, y=1..9) ---
        *_flat_parapet_deck(
            0, 2, 4, 2, stone_slabs,
            north_mid="c13_parapet_terracotta_n",
            south_mid="c13_parapet_terracotta_s",
        ),
        {"part": "c11_roof_chimney_flat_1x2", "x": 0, "y": 1},
        {
            "macro": "wall_span", "x": 0, "y": 5, "w": 4,
            "left": "ci_wall_plaster2f_l",
            "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
            "right": "ci_wall_plaster2f_r",
        },
        {"part": "ci_win_green_flowerbox_2w", "x": 1, "y": 5},
        {
            "macro": "band_span", "x": 0, "y": 7, "w": 4,
            "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
        },
        {"part": "c39_addon_awning_emerald_2x1", "x": 1, "y": 7},
        {
            "macro": "wall_span", "x": 0, "y": 8, "w": 4,
            "left": "ci_wall_plaster1f_l",
            "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "c14_sign_lute_1x1", "x": 0, "y": 8},
        {"part": "cavity_single_1x2", "x": 1, "y": 8},
        {"part": "nr_win_narrow_shop_1w", "x": 2, "y": 8},
        {"part": "c39_sign_brass_plaque_1x1", "x": 3, "y": 8},

        # --- East Forward Unit C: 4w Bell-Gable Half-Timber Chandler & Bookbinder (x=9..12, y=1..9) ---
        {"part": "c01_chimney_brick_cottage_1x2", "x": 12, "y": 1},
        {"part": "bg_roof_l", "x": 9, "y": 2},
        {"part": "bg_roof_r", "x": 11, "y": 2},
        {"part": "c25_dutch_bell_gable_4x3", "x": 9, "y": 2},
        {
            "macro": "wall_span", "x": 9, "y": 5, "w": 4,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tc_win_flowerbox_lit_2w", "x": 10, "y": 5},
        {
            "macro": "band_span", "x": 9, "y": 7, "w": 4,
            "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
        },
        {"part": "c15_addon_bistro_awning_2x1", "x": 10, "y": 7},
        {
            "macro": "wall_span", "x": 9, "y": 8, "w": 4,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "c39_addon_lamp_bracket_1x2", "x": 9, "y": 8},
        {"part": "nr_win_narrow_shop_1w", "x": 10, "y": 8},
        {"part": "cavity_single_1x2", "x": 11, "y": 8},
        {"part": "c29_sign_candle_1x1", "x": 12, "y": 8},
    ]
    buildings.append({
        "id": "c39_triple_artisan_row_block",
        "name": "3연 장인 상가주택 블록",
        "enName": "Triple-Unit Stepped Artisan Shop-House Row",
        "description": "악기공방·화덕빵집·양초공방 세 채의 장인 상가주택이 테라코타 평지붕·동판 평지붕·종박공으로 리듬감 있게 맞물린 3문 도심 상가 블록. 에메랄드·코발트·진홍 줄무늬 차양과 전후 단차가 생동감 넘치는 상점가를 연출한다.",
        "cat": "town",
        "interior": ["shop", "bakery", "house"],
        "tags": _urban_tags(
            "3연상가", "장인거리", "상가주택", "빵집", "공방거리", "다점포", "3문상가",
            "artisan-row", "triple-shop", "bakery", "shop-house", "three-door",
        ),
        "width": 13,
        "height": 10,
        "stamps": st_02,
        "doorEvents": [
            _single_oak_door(1, 8),
            _single_oak_door(5, 7),
            _single_oak_door(11, 8),
        ],
    })

    # =========================================================================
    # 3. `c39_corner_clock_apothecary_flats` — 시계간판 코너 약초방·연립아파트 (10x9, 2 doors)
    #    - Forward Left 6w Projecting Corner Apothecary with Botanical Skylight,
    #      Emerald Awning & Signature Corner Clock-Sign (x=0..5, baseline y=8)
    #    - Recessed Right 4w Brick Upper Apartment Flats Wing with Wrought-Iron
    #      Fire-Escape Balcony & Separate Apartment Door (x=6..9, baseline y=7)
    # =========================================================================
    st_03: list[dict[str, Any]] = [
        # --- Recessed Right 4w Brick Apartment Flats Wing (x=5..9 backing, visible x=6..9, y=0..7) ---
        *_flat_parapet_deck(5, 0, 5, 2, stone_slabs, west_parapet=False, east_parapet=True),
        {"part": "c13_roof_water_tank_1x2", "x": 8, "y": 0},
        {
            "macro": "wall_span", "x": 5, "y": 3, "w": 5,
            "left": "bg_wall_brick2f_mA",
            "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
        {"part": "c39_win_fire_escape_2w", "x": 7, "y": 3},
        {
            "macro": "band_span", "x": 5, "y": 5, "w": 5,
            "left": "bg_band_m", "mids": ["bg_band_m"], "right": "bg_band_r",
        },
        {
            "macro": "wall_span", "x": 5, "y": 6, "w": 5,
            "left": "bg_wall_slate1f_mA",
            "mids": ["bg_wall_slate1f_mB", "bg_wall_slate1f_mA"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        {"part": "c39_sign_brass_plaque_1x1", "x": 6, "y": 6},
        {"part": "cavity_single_1x2", "x": 7, "y": 6},
        {"part": "bg_win_merchant_1w", "x": 8, "y": 6},
        {"part": "c39_addon_lamp_bracket_1x2", "x": 9, "y": 6},
        *_paved_walk(6, 9, 8, 8),
        {"part": "c05_addon_herb_planters_2x1", "x": 8, "y": 8},

        # --- Forward Left 6w Projecting Corner Clock-Sign Apothecary (x=0..5, y=0..8) ---
        *_flat_parapet_deck(0, 1, 6, 2, slate_slabs),
        {"part": "c11_roof_chimney_flat_1x2", "x": 1, "y": 0},
        {"part": "c14_roof_green_skylight_2x2", "x": 3, "y": 1},
        {
            "macro": "wall_span", "x": 0, "y": 4, "w": 6,
            "left": "sl_wall_ashlar_l",
            "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "c05_win_arcane_stained_2w", "x": 1, "y": 4},
        {"part": "sl_win_ashlar_lit_2w", "x": 3, "y": 4},
        {
            "macro": "band_span", "x": 0, "y": 6, "w": 6,
            "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r",
        },
        {"part": "c39_addon_awning_emerald_2x1", "x": 1, "y": 6},
        {
            "macro": "wall_span", "x": 0, "y": 7, "w": 6,
            "left": "sl_wall_plinth_l",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_r",
        },
        {"part": "c39_sign_corner_clock_1x2", "x": 0, "y": 6},
        {"part": "sl_win_ashlar_day_2w", "x": 1, "y": 7},
        {"part": "cavity_double_2x2", "x": 3, "y": 7},
        {"part": "c05_sign_potion_1x1", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c39_corner_clock_apothecary_flats",
        "name": "시계간판 코너 약초방·연립아파트",
        "enName": "Corner Clock-Sign Apothecary & Upper Flats",
        "description": "황금 양면 시계·약병 브래킷 간판과 온실 천창이 돋보이는 전방 석회암 코너 약제상 뒤편으로, 철제 비상계단 발코니와 별도 입구를 갖춘 적벽돌 연립아파트 동이 한 칸 물러서 결합된 복합 코너 건물.",
        "cat": "town",
        "interior": ["apothecary", "shop", "house"],
        "tags": _urban_tags(
            "약초방", "약국", "연금술상점", "시계간판", "코너약국", "연립아파트", "비상계단",
            "apothecary", "pharmacy", "clock-sign", "corner-store", "apartments", "flats",
        ),
        "width": 10,
        "height": 9,
        "stamps": st_03,
        "doorEvents": [
            _double_oak_door(3, 7),
            _single_oak_door(7, 6),
        ],
    })

    # =========================================================================
    # 4. `c39_covered_stone_shopping_arcade` — 석조 주랑 아케이드 상점가 (13x8, 3 doors)
    #    Long 13x8 colonnaded ground-floor gallery with 6 dressed limestone arcade
    #    piers (`c39_arcade_stone_pier_1x2`), 3 distinct shop fronts, rooftop
    #    skylight rails, and a stepped central 5w forward arcade pavilion!
    # =========================================================================
    st_04: list[dict[str, Any]] = [
        # --- Recessed Colonnaded Gallery Wings (x=0..12, y=1..6, baseline y=6 + gallery walk y=7) ---
        *_flat_parapet_deck(0, 1, 13, 2, copper_slabs),
        {"part": "c39_crown_skylight_rail_3x1", "x": 1, "y": 1},
        {"part": "c39_crown_skylight_rail_3x1", "x": 9, "y": 1},
        {
            "macro": "band_span", "x": 0, "y": 4, "w": 13,
            "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        {"part": "c39_addon_awning_emerald_2x1", "x": 1, "y": 4},
        {"part": "c15_addon_bistro_awning_2x1", "x": 10, "y": 4},
        {
            "macro": "wall_span", "x": 0, "y": 5, "w": 13,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        # Continuous dressed-stone arcade piers along left & right colonnade bays
        {"part": "c39_arcade_stone_pier_1x2", "x": 0, "y": 5},
        {"part": "c39_arcade_stone_pier_1x2", "x": 3, "y": 5},
        {"part": "c39_arcade_stone_pier_1x2", "x": 9, "y": 5},
        {"part": "c39_arcade_stone_pier_1x2", "x": 12, "y": 5},
        # Left Arcade Shop #1 (Jeweler/Boutique: x=1..2, y=5..6) + Right Arcade Shop #3 (Spice/Apothecary: x=10..11, y=5..6)
        {"part": "cavity_single_1x2", "x": 1, "y": 5},
        {"part": "nr_win_narrow_shop_1w", "x": 2, "y": 5},
        {"part": "c02_sign_jeweler_1x1", "x": 0, "y": 4},
        {"part": "nr_win_narrow_shop_1w", "x": 10, "y": 5},
        {"part": "cavity_single_1x2", "x": 11, "y": 5},
        {"part": "c14_sign_tea_spice_1x1", "x": 12, "y": 4},
        # AO shadow seams flanking central forward pavilion + walkable paved colonnade apron at y=7
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
        {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 5},
        *_paved_walk(0, 3, 7, 7),
        *_paved_walk(9, 12, 7, 7),

        # --- Forward Center 5w Stepped Arcade Pavilion (x=4..8, y=0..7, baseline y=7 = +1 tile south!) ---
        *_flat_parapet_deck(4, 0, 5, 2, stone_slabs),
        {"part": "c14_roof_signboard_2x1", "x": 5, "y": 0},
        {"part": "c11_roof_hatch_1x1", "x": 7, "y": 1},
        {
            "macro": "wall_span", "x": 4, "y": 3, "w": 5,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "tc2_win_guild_arch_2w", "x": 5, "y": 3},
        {"part": "sl_win_balustrade_1w", "x": 7, "y": 3},
        {
            "macro": "band_span", "x": 4, "y": 5, "w": 5,
            "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        {"part": "c39_addon_awning_cobalt_3x1", "x": 5, "y": 5},
        {
            "macro": "wall_span", "x": 4, "y": 6, "w": 5,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c39_arcade_stone_pier_1x2", "x": 4, "y": 6},
        {"part": "cavity_arch_2x2", "x": 5, "y": 6},
        {"part": "nr_win_narrow_shop_1w", "x": 7, "y": 6},
        {"part": "c39_arcade_stone_pier_1x2", "x": 8, "y": 6},
    ]
    buildings.append({
        "id": "c39_covered_stone_shopping_arcade",
        "name": "석조 주랑 아케이드 상점가",
        "enName": "Covered Stone Colonnade Shopping Arcade",
        "description": "조각 석회암 아케이드 기둥열이 1층 보행 회랑을 이루고 옥상에 유리 채광창과 철제 난간 테라스를 얹은 13x8 장방형 주랑 상점가. 중앙 2층 아케이드 파빌리온이 한 칸 전진해 세 곳의 상점 출입구를 입체적으로 거느린다.",
        "cat": "town",
        "interior": ["shop", "bakery", "apothecary"],
        "tags": _urban_tags(
            "주랑상가", "아케이드상점가", "석조회랑", "쇼핑아케이드", "상설상가", "3문상가",
            "shopping-arcade", "colonnade", "covered-gallery", "high-street", "three-door",
        ),
        "width": 13,
        "height": 8,
        "stamps": st_04,
        "doorEvents": [
            _single_oak_door(1, 5),
            _arch_iron_door(5, 6),
            _single_oak_door(11, 5),
        ],
    })

    # =========================================================================
    # 5. `c39_narrow_townhouse_alley_arch` — 골목 아치 협소 3층 타운하우스 (5x9, 1 door)
    #    Tall compact 5x9 flat-roof townhouse (x=0..2, forward baseline y=8, y=0..8)
    #    joined to a stepped over-alley oriel room & vaulted cobblestone side
    #    passageway (`c39_arcade_alley_arch_2x2` at x=3..4, recessed baseline y=7)!
    # =========================================================================
    st_05: list[dict[str, Any]] = [
        # --- Recessed Right 2w Over-Alley Bridge Room & Vaulted Side Passage (x=2..4 backing, visible x=3..4, y=2..7) ---
        *_flat_parapet_deck(2, 2, 3, 1, stone_slabs, west_parapet=False, east_parapet=True),
        {"part": "c13_roof_potted_herbs_2x1", "x": 3, "y": 2},
        {
            "macro": "wall_span", "x": 2, "y": 4, "w": 3,
            "left": "ci_wall_plaster2f_mA",
            "mids": ["ci_wall_plaster2f_mB"],
            "right": "ci_wall_plaster2f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 4},
        {"part": "tc_win_oriel_bay_2w", "x": 3, "y": 4},
        {
            "macro": "wall_span", "x": 2, "y": 6, "w": 3,
            "left": "ge_wall_plinth_m",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_r",
        },
        {"part": "c39_arcade_alley_arch_2x2", "x": 3, "y": 6},
        {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 6},
        *_paved_walk(3, 4, 8, 8),

        # --- Forward Left 3w Tall 3-Story Brick & Slate Townhouse (x=0..2, y=0..8, baseline y=8) ---
        *_flat_parapet_deck(0, 0, 3, 1, slate_slabs),
        {"part": "c01_chimney_brick_cottage_1x2", "x": 0, "y": 0},
        {
            "macro": "wall_span", "x": 0, "y": 2, "w": 3,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "bg_win_merchant_1w", "x": 1, "y": 2},
        {
            "macro": "wall_span", "x": 0, "y": 4, "w": 3,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "sl_win_balustrade_1w", "x": 1, "y": 4},
        {
            "macro": "band_span", "x": 0, "y": 6, "w": 3,
            "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r",
        },
        {
            "macro": "wall_span", "x": 0, "y": 7, "w": 3,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "c39_sign_brass_plaque_1x1", "x": 0, "y": 7},
        {"part": "cavity_single_1x2", "x": 1, "y": 7},
        {"part": "c39_addon_lamp_bracket_1x2", "x": 2, "y": 7},
    ]
    buildings.append({
        "id": "c39_narrow_townhouse_alley_arch",
        "name": "골목 아치 협소 3층 타운하우스",
        "enName": "Narrow 5x9 Townhouse & Vaulted Alley Archway",
        "description": "좁은 필지에 수직으로 솟은 3층 적벽돌 평지붕 타운하우스 옆으로, 돌출 퇴창(Oriel Bay) 아래 등불이 켜진 석조 궁륭 골목 통로 아치가 맞물린 도심 협소 주택.",
        "cat": "town",
        "interior": ["house"],
        "tags": _urban_tags(
            "협소주택", "골목아치", "통로주택", "3층주택", "골목길", "민가",
            "narrow-townhouse", "alley-arch", "passageway", "compact-house",
        ),
        "width": 5,
        "height": 9,
        "stamps": st_05,
        "doorEvents": [
            _single_oak_door(1, 7),
        ],
    })

    # =========================================================================
    # 6. `c39_bookstore_tearoom_pair` — 고서점·홍차방 문화 연립상가 (11x9, 2 doors)
    #    Twin-door brick-and-cream cultural block:
    #    - Forward Left 6w Red-Brick Antiquarian Bookstore with Twin Oriel Bay
    #      Windows, Cobalt Awning & Studio Rooftop Skylight Rail (x=0..5, y=0..8)
    #    - Recessed Right 5w Cream-Plaster Tea-Room with 3w Flowered Bay Window,
    #      Copper Roof Pergola, Emerald Awning & Tea Patio (x=6..10, y=1..7)
    # =========================================================================
    st_06: list[dict[str, Any]] = [
        # --- Recessed Right 5w Cream-Plaster Tea-Room (x=5..10 backing, visible x=6..10, y=1..7) ---
        *_flat_parapet_deck(5, 1, 6, 1, copper_slabs, west_parapet=False, east_parapet=True),
        {"part": "c20_roof_vine_arbor_3x1", "x": 6, "y": 1},
        {"part": "c13_roof_potted_herbs_2x1", "x": 9, "y": 1},
        {
            "macro": "wall_span", "x": 5, "y": 3, "w": 6,
            "left": "ci_wall_plaster2f_mA",
            "mids": ["ci_wall_plaster2f_mB", "ci_wall_plaster2f_mA"],
            "right": "ci_wall_plaster2f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
        {"part": "lf_win_bay_flower_3w", "x": 7, "y": 3},
        {
            "macro": "band_span", "x": 5, "y": 5, "w": 6,
            "left": "tc_band_oak_m", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
        },
        {"part": "c39_addon_awning_emerald_2x1", "x": 8, "y": 5},
        {
            "macro": "wall_span", "x": 5, "y": 6, "w": 6,
            "left": "ci_wall_plaster1f_mA",
            "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
        {"part": "c15_sign_teacup_1x1", "x": 6, "y": 6},
        {"part": "cavity_single_1x2", "x": 7, "y": 6},
        {"part": "c02_win_bakery_display_2w", "x": 8, "y": 6},
        {"part": "c14_sign_tea_spice_1x1", "x": 10, "y": 6},
        *_paved_walk(6, 10, 8, 8),
        {"part": "c03_addon_tavern_table_2x1", "x": 9, "y": 8},

        # --- Forward Left 6w Red-Brick Antiquarian Bookstore (x=0..5, y=0..8, baseline y=8) ---
        *_flat_parapet_deck(0, 0, 6, 3, slate_slabs),
        {"part": "bg_chimney_2x2", "x": 4, "y": 0},
        {"part": "c39_crown_skylight_rail_3x1", "x": 1, "y": 2},
        {
            "macro": "wall_span", "x": 0, "y": 4, "w": 6,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "tc_win_oriel_bay_2w", "x": 1, "y": 4},
        {"part": "tc_win_oriel_bay_2w", "x": 3, "y": 4},
        {
            "macro": "band_span", "x": 0, "y": 6, "w": 6,
            "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
        },
        {"part": "c39_addon_awning_cobalt_3x1", "x": 1, "y": 6},
        {
            "macro": "wall_span", "x": 0, "y": 7, "w": 6,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "c02_sign_bookshop_1x1", "x": 0, "y": 7},
        {"part": "c02_win_book_display_2w", "x": 1, "y": 7},
        {"part": "cavity_single_1x2", "x": 3, "y": 7},
        {"part": "c17_sign_owl_book_1x1", "x": 4, "y": 7},
        {"part": "c39_addon_lamp_bracket_1x2", "x": 5, "y": 7},
    ]
    buildings.append({
        "id": "c39_bookstore_tearoom_pair",
        "name": "고서점·홍차방 문화 연립상가",
        "enName": "Antiquarian Bookstore & Tea-Room Cultural Block",
        "description": "2층 쌍둥이 퇴창과 옥상 아틀리에 천창을 갖춘 적벽돌 고서적상 옆으로, 꽃창과 포도 덩굴 옥상 정자를 올린 크림 회벽 홍차 살롱이 단차지게 이어진 2문 문화 연립상가.",
        "cat": "town",
        "interior": ["library", "shop", "tavern"],
        "tags": _urban_tags(
            "서점", "고서점", "책방", "홍차방", "찻집", "티룸", "문화상가", "도서관",
            "bookshop", "bookstore", "tearoom", "tea-house", "cultural-block", "library",
        ),
        "width": 11,
        "height": 9,
        "stamps": st_06,
        "doorEvents": [
            _single_oak_door(3, 7),
            _single_oak_door(7, 6),
        ],
    })

    # =========================================================================
    # 7. `c39_courtyard_apartment_tenement` — 중정형 도심 연립 아파트 (13x10, 2 doors)
    #    U-shaped middle-class urban flat complex (#050 kinship):
    #    - Central Recessed 3F Stair-Hall (x=4..8, y=0..7, Door #1 at x=5, y=6)
    #      opening onto a Paved Central Entry Courtyard (x=4..8, y=8..9)
    #    - Twin Forward (+2 tiles south to y=9!) 4w Brick-and-Plaster Tenement
    #      Wings (x=0..3 with street-front Door #2, and x=9..12) with fire escapes!
    # =========================================================================
    st_07: list[dict[str, Any]] = [
        # --- Central Recessed 3F Tenement Stair-Hall (x=3..9 backing, visible x=4..8, y=0..7) ---
        *_flat_parapet_deck(3, 0, 7, 1, slate_slabs),
        {"part": "c39_crown_skylight_rail_3x1", "x": 5, "y": 0},
        {
            "macro": "wall_span", "x": 3, "y": 2, "w": 7,
            "left": "tc2_wall_plaster2f_mA",
            "mids": ["tc2_wall_plaster2f_mB", "tc2_wall_plaster2f_mA"],
            "right": "tc2_wall_plaster2f_mA",
        },
        {"part": "c39_win_fire_escape_2w", "x": 5, "y": 2},
        {"part": "tc_win_casement_lit_1w", "x": 7, "y": 2},
        {
            "macro": "wall_span", "x": 3, "y": 4, "w": 7,
            "left": "tc2_wall_plaster2f_mB",
            "mids": ["tc2_wall_plaster2f_mA", "tc2_wall_plaster2f_mB"],
            "right": "tc2_wall_plaster2f_mB",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
        {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 3},
        {"part": "tc_win_ajar_laundry_2w", "x": 5, "y": 4},
        {"part": "tc_win_casement_day_1w", "x": 7, "y": 4},
        {
            "macro": "wall_span", "x": 3, "y": 6, "w": 7,
            "left": "tc2_wall_brick1f_mA",
            "mids": ["tc2_wall_brick1f_mB", "tc2_wall_brick1f_mA"],
            "right": "tc2_wall_brick1f_mA",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
        {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 5},
        {"part": "c39_sign_brass_plaque_1x1", "x": 4, "y": 6},
        {"part": "cavity_arch_2x2", "x": 5, "y": 6},
        {"part": "c39_addon_lamp_bracket_1x2", "x": 7, "y": 6},
        # Paved Central Entry Courtyard (x=4..8, y=8..9; x=4..6 clear south of Door #1!)
        *_paved_walk(4, 8, 8, 9),
        {"part": "c30_addon_playground_bench_2x1", "x": 7, "y": 9},

        # --- West Forward (+2 tiles south to y=9!) 4w Tenement Wing (x=0..3, y=1..9) ---
        *_flat_parapet_deck(0, 2, 4, 2, stone_slabs),
        {"part": "c11_roof_chimney_flat_1x2", "x": 0, "y": 1},
        {"part": "c13_roof_laundry_2x1", "x": 1, "y": 3},
        {
            "macro": "wall_span", "x": 0, "y": 5, "w": 4,
            "left": "tc2_wall_plaster2f_l",
            "mids": ["tc2_wall_plaster2f_mA", "tc2_wall_plaster2f_mB"],
            "right": "tc2_wall_plaster2f_r",
        },
        {"part": "c39_win_fire_escape_2w", "x": 1, "y": 5},
        {
            "macro": "band_span", "x": 0, "y": 7, "w": 4,
            "left": "tc2_frieze_brick_l",
            "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB"],
            "right": "tc2_frieze_brick_r",
        },
        {
            "macro": "wall_span", "x": 0, "y": 8, "w": 4,
            "left": "tc2_wall_brick1f_l",
            "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"],
            "right": "tc2_wall_brick1f_r",
        },
        {"part": "c39_sign_brass_plaque_1x1", "x": 0, "y": 8},
        {"part": "cavity_single_1x2", "x": 1, "y": 8},
        {"part": "tc_win_flowerbox_lit_2w", "x": 2, "y": 8},

        # --- East Forward (+2 tiles south to y=9!) 4w Tenement Wing (x=9..12, y=1..9) ---
        *_flat_parapet_deck(9, 2, 4, 2, stone_slabs),
        {"part": "c13_roof_water_tank_1x2", "x": 11, "y": 1},
        {"part": "c11_roof_hatch_1x1", "x": 10, "y": 3},
        {
            "macro": "wall_span", "x": 9, "y": 5, "w": 4,
            "left": "tc2_wall_plaster2f_l",
            "mids": ["tc2_wall_plaster2f_mA", "tc2_wall_plaster2f_mB"],
            "right": "tc2_wall_plaster2f_r",
        },
        {"part": "tc2_win_guild_flower_2w", "x": 10, "y": 5},
        {
            "macro": "band_span", "x": 9, "y": 7, "w": 4,
            "left": "tc2_frieze_brick_l",
            "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB"],
            "right": "tc2_frieze_brick_r",
        },
        {
            "macro": "wall_span", "x": 9, "y": 8, "w": 4,
            "left": "tc2_wall_brick1f_l",
            "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"],
            "right": "tc2_wall_brick1f_r",
        },
        {"part": "tc_win_flowerbox_day_2w", "x": 10, "y": 8},
        {"part": "c39_addon_lamp_bracket_1x2", "x": 12, "y": 8},
    ]
    buildings.append({
        "id": "c39_courtyard_apartment_tenement",
        "name": "중정형 도심 연립 아파트",
        "enName": "U-Courtyard Urban Apartment Tenement",
        "description": "옥상 빨래줄과 물탱크·철제 비상계단 발코니가 서민적인 도심 생활감을 자아내는 U자형 다세대 연립 아파트. 양 날개동이 2칸 남쪽으로 전진해 포석 중정 현관과 가로변 별도 출입문을 품는다.",
        "cat": "town",
        "interior": ["house"],
        "tags": _urban_tags(
            "연립아파트", "다세대주택", "중정아파트", "테너먼트", "시민아파트", "공동주택", "민가",
            "tenement", "apartment-complex", "courtyard-flats", "housing-block", "u-courtyard",
        ),
        "width": 13,
        "height": 10,
        "stamps": st_07,
        "doorEvents": [
            _arch_iron_door(5, 6),
            _single_oak_door(1, 8),
        ],
    })

    # =========================================================================
    # 8. `c39_tailor_hatmaker_florist_terrace` — 양복·모자·꽃집 3연 부티크 테라스 (12x9, 3 doors)
    #    Colorful 12x9 triple-awning high-street boutique parade (featured GIF!):
    #    - Left 4w Tailor (x=0..3, baseline y=7 + sidewalk y=8): Marble-Coping
    #      Parapet + Cobalt-Cream Awning + Door #1
    #    - Center Forward 4w Hatmaker Salon (x=4..7, baseline y=8 = +1 tile south!):
    #      Elevated Stone Parapet + Gilded Signboard + Crimson Awning + Door #2
    #    - Right 4w Florist (x=8..11, baseline y=7 + sidewalk y=8): Botanical
    #      Green Skylight + Emerald-Gold Awning + Flower Stall + Door #3
    # =========================================================================
    st_08: list[dict[str, Any]] = [
        # --- Left 4w Tailor Terrace (x=0..4 backing, visible x=0..3, y=1..7) ---
        *_flat_parapet_deck(
            0, 1, 5, 1, slate_slabs,
            west_parapet=True, east_parapet=False,
            north_mid="c19_parapet_marble_n", south_mid="c19_parapet_marble_s",
        ),
        {"part": "c24_iron_cresting_2x1", "x": 1, "y": 1},
        {
            "macro": "wall_span", "x": 0, "y": 3, "w": 5,
            "left": "sl_wall_ashlar_l",
            "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
            "right": "sl_wall_ashlar_mA",
        },
        {"part": "c08_win_french_balcony_2w", "x": 1, "y": 3},
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 3},
        {
            "macro": "band_span", "x": 0, "y": 5, "w": 5,
            "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_m",
        },
        {"part": "c39_addon_awning_cobalt_3x1", "x": 1, "y": 5},
        {
            "macro": "wall_span", "x": 0, "y": 6, "w": 5,
            "left": "sl_wall_plinth_l",
            "mids": ["sl_wall_plinth_m"],
            "right": "sl_wall_plinth_m",
        },
        {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
        {"part": "c02_sign_tailor_1x1", "x": 0, "y": 6},
        {"part": "cavity_single_1x2", "x": 1, "y": 6},
        {"part": "c02_win_tailor_display_2w", "x": 2, "y": 6},
        *_paved_walk(0, 3, 8, 8),

        # --- Right 4w Botanical Florist Terrace (x=7..11 backing, visible x=8..11, y=0..7) ---
        *_flat_parapet_deck(7, 1, 5, 1, copper_slabs, west_parapet=False, east_parapet=True),
        {"part": "c14_roof_green_skylight_2x2", "x": 9, "y": 0},
        {
            "macro": "wall_span", "x": 7, "y": 3, "w": 5,
            "left": "ci_wall_plaster2f_mA",
            "mids": ["ci_wall_plaster2f_mB", "ci_wall_plaster2f_mA"],
            "right": "ci_wall_plaster2f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 3},
        {"part": "ci_win_green_flowerbox_2w", "x": 9, "y": 3},
        {
            "macro": "band_span", "x": 7, "y": 5, "w": 5,
            "left": "sl_band_cornice_m", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r",
        },
        {"part": "c39_addon_awning_emerald_2x1", "x": 9, "y": 5},
        {
            "macro": "wall_span", "x": 7, "y": 6, "w": 5,
            "left": "ci_wall_plaster1f_mA",
            "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"],
            "right": "ci_wall_plaster1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 8, "y": 6},
        {"part": "c14_sign_florist_1x1", "x": 8, "y": 6},
        {"part": "cavity_single_1x2", "x": 9, "y": 6},
        {"part": "ci_win_green_1w", "x": 10, "y": 6},
        {"part": "c39_addon_lamp_bracket_1x2", "x": 11, "y": 6},
        *_paved_walk(8, 11, 8, 8),
        {"part": "c14_addon_flower_stall_2x1", "x": 10, "y": 8},

        # --- Center Forward (+1 tile south to y=8!) 3F Hatmaker Millinery Salon (x=4..7, y=0..8) ---
        *_flat_parapet_deck(4, 0, 4, 1, stone_slabs),
        {"part": "c14_roof_signboard_2x1", "x": 5, "y": 0},
        {
            "macro": "wall_span", "x": 4, "y": 2, "w": 4,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rm_win_pediment_day_2w", "x": 5, "y": 2},
        {
            "macro": "wall_span", "x": 4, "y": 4, "w": 4,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mB", "rm_wall_marble2f_mA"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rm_win_juliette_lit_2w", "x": 5, "y": 4},
        {
            "macro": "band_span", "x": 4, "y": 6, "w": 4,
            "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        {"part": "c15_addon_bistro_awning_2x1", "x": 5, "y": 6},
        {
            "macro": "wall_span", "x": 4, "y": 7, "w": 4,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c24_sign_hatter_1x1", "x": 4, "y": 7},
        {"part": "cavity_single_1x2", "x": 5, "y": 7},
        {"part": "sl_win_balustrade_1w", "x": 6, "y": 7},
        {"part": "c39_addon_lamp_bracket_1x2", "x": 7, "y": 7},
    ]
    buildings.append({
        "id": "c39_tailor_hatmaker_florist_terrace",
        "name": "양복·모자·꽃집 3연 부티크 테라스",
        "enName": "Tailor, Hatmaker & Florist High-Street Terrace",
        "description": "코발트 차양 양복점, 중앙에 한 칸 돌출된 진홍 차양 모자 부티크, 에메랄드 차양과 온실 천창·꽃 가판대를 갖춘 화원이 또렷한 파라펫 스카이라인으로 이어진 3문 패션 상가 테라스.",
        "cat": "town",
        "interior": ["shop"],
        "tags": _urban_tags(
            "양복점", "모자점", "꽃집", "화원", "부티크테라스", "패션거리", "상점가", "3문상가",
            "tailor", "hatmaker", "milliner", "florist", "high-street", "boutique-row",
        ),
        "width": 12,
        "height": 9,
        "stamps": st_08,
        "doorEvents": [
            _single_oak_door(1, 6),
            _single_oak_door(5, 7),
            _single_oak_door(9, 6),
        ],
    })

    # =========================================================================
    # 9. `c39_boulevard_corner_bank_offices` — 대로 코너 은행·상사 빌딩 (12x10, 2 doors)
    #    3-plane stepped limestone boulevard block:
    #    - Plane 3 (Recessed Right x=7..11, baseline y=7): Flat-Parapet Chambers & Offices + Door #2
    #    - Plane 2 (Middle Left x=0..6, baseline y=8): Stepped Mansard Banking Hall + Corner Clock Sign
    #    - Plane 1 (Projecting Front Portico x=1..4, baseline y=9): Classical Marble Pediment & Stone Piers + Door #1
    # =========================================================================
    st_09: list[dict[str, Any]] = [
        # --- Plane 3: Recessed Right 5w Flat-Parapet Chambers & Counting Offices (x=6..11 backing, visible x=7..11, y=1..7) ---
        *_flat_parapet_deck(6, 1, 6, 1, slate_slabs, west_parapet=False, east_parapet=True),
        {"part": "c39_crown_skylight_rail_3x1", "x": 8, "y": 1},
        {
            "macro": "wall_span", "x": 6, "y": 3, "w": 6,
            "left": "sl_wall_ashlar_mA",
            "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
            "right": "sl_wall_ashlar_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 3},
        {"part": "rm_win_pediment_day_2w", "x": 8, "y": 3},
        {"part": "sl_win_balustrade_1w", "x": 10, "y": 3},
        {
            "macro": "band_span", "x": 6, "y": 5, "w": 6,
            "left": "sl_band_cornice_m", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r",
        },
        {
            "macro": "wall_span", "x": 6, "y": 6, "w": 6,
            "left": "rm_wall_rustic1f_mA",
            "mids": ["rm_wall_rustic1f_mB", "rm_wall_rustic1f_mA"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 5},
        {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
        {"part": "c28_sign_crown_ledger_1x1", "x": 7, "y": 6},
        {"part": "cavity_single_1x2", "x": 8, "y": 6},
        {"part": "sl_win_ashlar_lit_2w", "x": 9, "y": 6},
        {"part": "c39_addon_lamp_bracket_1x2", "x": 11, "y": 6},
        *_paved_walk(7, 11, 8, 9),
        {"part": "c08_addon_topiary_urn_1x2", "x": 11, "y": 8},

        # --- Plane 2: 7w Haussmannian Mansard Limestone Corner Bank Hall (x=0..6, y=0..8, baseline y=8) ---
        *_mansard_crown(0, 0, 7, 1, slate_slabs),
        {"part": "dw_chimney_limestone_1x2", "x": 0, "y": 0},
        {"part": "c24_iron_cresting_2x1", "x": 2, "y": 0},
        {"part": "c24_iron_cresting_2x1", "x": 4, "y": 0},
        {"part": "c24_mansard_dormer_2x2", "x": 1, "y": 2},
        {"part": "c24_mansard_dormer_2x2", "x": 4, "y": 2},
        {
            "macro": "wall_span", "x": 0, "y": 4, "w": 7,
            "left": "rm_wall_marble2f_l",
            "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
            "right": "rm_wall_marble2f_r",
        },
        {"part": "rm_win_juliette_lit_2w", "x": 1, "y": 4},
        {"part": "rm_win_juliette_lit_2w", "x": 4, "y": 4},
        {
            "macro": "band_span", "x": 0, "y": 6, "w": 7,
            "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
        },
        {
            "macro": "wall_span", "x": 0, "y": 7, "w": 7,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c39_sign_corner_clock_1x2", "x": 0, "y": 6},
        {"part": "c09_win_prison_bars_1w", "x": 5, "y": 7},
        {"part": "c07_sign_bank_coins_1x1", "x": 6, "y": 7},
        {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 7},
        *_paved_walk(0, 0, 9, 9),
        *_paved_walk(5, 6, 9, 9),

        # --- Plane 1: Projecting (+1 tile south to y=9!) 4w Classical Bank Entrance Portico (x=1..4, y=6..9) ---
        *_flat_parapet_deck(1, 6, 4, 1, slate_slabs),
        {"part": "c08_crest_pediment_2x1", "x": 2, "y": 6},
        {
            "macro": "wall_span", "x": 1, "y": 8, "w": 4,
            "left": "rm_wall_rustic1f_l",
            "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
            "right": "rm_wall_rustic1f_r",
        },
        {"part": "c39_arcade_stone_pier_1x2", "x": 1, "y": 8},
        {"part": "cavity_arch_2x2", "x": 2, "y": 8},
        {"part": "c39_arcade_stone_pier_1x2", "x": 4, "y": 8},
    ]
    buildings.append({
        "id": "c39_boulevard_corner_bank_offices",
        "name": "대로 코너 은행·상사 빌딩",
        "enName": "Boulevard Corner Bank & Chambers Block",
        "description": "위엄 있는 맨사드 지붕과 박공 열주 현관 포티코가 전방으로 돌출된 석회암 대로 코너 은행 본관 옆으로, 평지붕 상사·회계 사무실 익랑이 3단 깊이 단차로 결합된 도심 금융 블록.",
        "cat": "town",
        "interior": ["shop", "library"],
        "tags": _urban_tags(
            "은행", "상사", "금융관", "사무실빌딩", "대로코너", "맨사드빌딩", "환전소",
            "bank", "offices", "chambers", "counting-house", "boulevard-corner", "mansard",
        ),
        "width": 12,
        "height": 10,
        "stamps": st_09,
        "doorEvents": [
            _arch_iron_door(2, 8),
            _single_oak_door(8, 6),
        ],
    })

    # =========================================================================
    # 10. `c39_grand_market_mixed_block` — 중앙광장 복합 주상복합 블록 (14x10, 3 doors)
    #     Imposing 14x10 stepped city block around the Grand Market Square:
    #     - West 6w (x=0..5, forward y=9): 3F Bell-Gable Half-Timber & Brick
    #       Tavern + Upper Inn Residences (Door #1 double door)
    #     - Center 4w (x=6..9, recessed y=8): Copper Flat-Roof & Skylight
    #       Cream-Plaster Residential Lobby (Door #2 arch door)
    #     - East 4w (x=10..13, forward y=9): 3F Brick-Parapet & Smokestack
    #       Grain-Loft Bakery (Door #3 single door)
    # =========================================================================
    st_10: list[dict[str, Any]] = [
        # --- Center Recessed 4w Copper-Flat Residential & Inn Lobby (x=5..10 backing, visible x=6..9, y=2..8) ---
        *_flat_parapet_deck(5, 2, 6, 1, copper_slabs, west_parapet=False, east_parapet=False),
        {"part": "c39_crown_skylight_rail_3x1", "x": 6, "y": 2},
        {
            "macro": "wall_span", "x": 5, "y": 4, "w": 6,
            "left": "ci_wall_plaster2f_mA",
            "mids": ["ci_wall_plaster2f_mB", "ci_wall_plaster2f_mA"],
            "right": "ci_wall_plaster2f_mA",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
        {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 4},
        {"part": "ci_win_green_shutter_2w", "x": 7, "y": 4},
        {
            "macro": "band_span", "x": 5, "y": 6, "w": 6,
            "left": "ge_band_stone_m", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_m",
        },
        {
            "macro": "wall_span", "x": 5, "y": 7, "w": 6,
            "left": "ge_wall_plinth_m",
            "mids": ["ge_wall_plinth_m"],
            "right": "ge_wall_plinth_m",
        },
        {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 7},
        {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 6},
        {"part": "c39_sign_brass_plaque_1x1", "x": 6, "y": 7},
        {"part": "cavity_arch_2x2", "x": 7, "y": 7},
        {"part": "c39_addon_lamp_bracket_1x2", "x": 9, "y": 7},
        *_paved_walk(6, 9, 9, 9),
        {"part": "c03_addon_menu_board_1x1", "x": 6, "y": 9},

        # --- West Forward 6w 3F Bell-Gable Tavern & Upper Inn Residences (x=0..5, y=0..9, baseline y=9) ---
        {
            "macro": "ridge_span", "x": 0, "y": 0, "w": 6,
            "left": "bg_roof_l",
            "mids": ["bg_roof_mA", "bg_roof_mB"],
            "right": "bg_roof_r",
        },
        {"part": "c25_dutch_bell_gable_4x3", "x": 1, "y": 0},
        {"part": "dw_chimney_limestone_1x2", "x": 5, "y": 0},
        {
            "macro": "wall_span", "x": 0, "y": 3, "w": 6,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tc_win_flowerbox_lit_2w", "x": 1, "y": 3},
        {"part": "tc_win_flowerbox_lit_2w", "x": 3, "y": 3},
        {
            "macro": "wall_span", "x": 0, "y": 5, "w": 6,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "bg_win_balcony_2w", "x": 1, "y": 5},
        {"part": "bg_win_balcony_2w", "x": 3, "y": 5},
        {
            "macro": "band_span", "x": 0, "y": 7, "w": 6,
            "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
        },
        {"part": "c15_addon_bistro_awning_2x1", "x": 1, "y": 7},
        {
            "macro": "wall_span", "x": 0, "y": 8, "w": 6,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "c03_sign_mug_1x1", "x": 0, "y": 8},
        {"part": "tc_win_leaded_tavern_2w", "x": 1, "y": 8},
        {"part": "cavity_double_2x2", "x": 3, "y": 8},
        {"part": "c03_sign_inn_bed_1x1", "x": 5, "y": 8},

        # --- East Forward 4w 3F Brick-Parapet & Smokestack Market Bakery (x=10..13, y=0..9, baseline y=9) ---
        *_flat_parapet_deck(
            10, 1, 4, 1, stone_slabs,
            north_mid="c25_brick_parapet_n", south_mid="c25_brick_parapet_s",
        ),
        {"part": "c04_chimney_smokestack_2x2", "x": 11, "y": 0},
        {
            "macro": "wall_span", "x": 10, "y": 3, "w": 4,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "c25_win_spice_shutter_2w", "x": 11, "y": 3},
        {
            "macro": "wall_span", "x": 10, "y": 5, "w": 4,
            "left": "bg_wall_brick2f_l",
            "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
            "right": "bg_wall_brick2f_r",
        },
        {"part": "c25_win_dutch_cross_2w", "x": 11, "y": 5},
        {
            "macro": "band_span", "x": 10, "y": 7, "w": 4,
            "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
        },
        {"part": "c39_addon_awning_emerald_2x1", "x": 11, "y": 7},
        {
            "macro": "wall_span", "x": 10, "y": 8, "w": 4,
            "left": "bg_wall_slate1f_l",
            "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
            "right": "bg_wall_slate1f_r",
        },
        {"part": "c29_sign_pretzel_1x1", "x": 10, "y": 8},
        {"part": "cavity_single_1x2", "x": 11, "y": 8},
        {"part": "nr_win_narrow_shop_1w", "x": 12, "y": 8},
        {"part": "c02_sign_bakery_1x1", "x": 13, "y": 8},
    ]
    buildings.append({
        "id": "c39_grand_market_mixed_block",
        "name": "중앙광장 복합 주상복합 블록",
        "enName": "Grand Market-Square Mixed-Use City Block",
        "description": "종박공 목골조 선술집·여관동, 한 칸 북쪽으로 물러선 천창 아치 주거동, 높은 굴뚝과 곡물 다락을 올린 적벽돌 화덕빵집동이 웅장한 스카이라인으로 결합된 14x10 중앙광장 대표 주상복합 블록.",
        "cat": "town",
        "interior": ["tavern", "bakery", "inn", "house"],
        "tags": _urban_tags(
            "중앙광장블록", "주상복합", "선술집", "여관", "빵집", "대형상가블록", "광장상가", "3문상가",
            "market-square-block", "mixed-use-block", "tavern", "bakery", "inn", "residences",
        ),
        "width": 14,
        "height": 10,
        "stamps": st_10,
        "doorEvents": [
            _double_oak_door(3, 8),
            _arch_iron_door(7, 7),
            _single_oak_door(11, 8),
        ],
    })

    return buildings


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)

    new_parts = author_c39_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_urban_rowhouse_blocks()
    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=7,  # #8 Tailor, Hatmaker & Florist 3-Door Terrace!
    )
    summary_lines = [
        f"{b['id']} ({b['width']}x{b['height']}, doors={len(b['doorEvents'])}, tier={b['tier']}, diff={b['pixelDiff']})"
        for b in pack_doc["buildings"]
    ]
    print(
        f"[{PACK_SLUG}] OK: new_parts={len(new_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}\n  "
        + "\n  ".join(summary_lines)
    )


if __name__ == "__main__":
    main()
