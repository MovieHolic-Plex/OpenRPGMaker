#!/usr/bin/env python3
"""Category 64 (`cat64_corner_mixed_20` — 도심 코너블록·다문 연립상가·복합거리 20종) Builder.

Authors 6 crisp 16px signature modular urban corner & mixed-use parts (`c64_*`, strictly
locked to the 91-color `beodeul-city.json` palette with `pv=0`, `av=0`, `#000000=0px`,
and non-opaque overlay sub-cells) and assembles 20 genuinely diverse Urban Corner Blocks,
Multi-Door Rowhouses & Mixed-Use City Streets obeying `building-gen-v2` SD1–SD5:

 1. `c64_corner_turret_bakery_flats`     — 코너 시계탑 베이커리·연립아파트 (11x10, 2 doors)
 2. `c64_twin_stepped_brick_timber_row`  — 적벽돌·반목조 단차 2연 타운하우스 (10x11, 2 doors)
 3. `c64_triple_awning_highstreet_parade`— 3색 차양 하이스트리트 부티크 퍼레이드 (13x10, 3 doors)
 4. `c64_alley_arch_bookshop_apartments` — 열쇠문장 골목아치 서점·연립아파트 (11x10, 2 doors)
 5. `c64_covered_stone_shopping_gallery` — 석조 주랑 아케이드 쇼핑 갤러리 (14x9, 3 doors)
 6. `c64_corner_apothecary_physician`    — 코너 약초방·의원 연립주택 (11x10, 2 doors)
 7. `c64_ucourt_urban_apartment_block`   — U자 중정 도심 다세대 아파트 블록 (13x10, 2 doors)
 8. `c64_mansard_flat_hybrid_block`      — 망사르드·026평지붕 하이브리드 블록 (11x10, 2 doors)
 9. `c64_corner_cafe_music_studio_pair`  — 코너 노천카페·음악아틀리에 블록 (11x9, 2 doors)
10. `c64_narrow_alley_passage_townhouse` — 5×10 협소 골목통로 4층 타운하우스 (5x10, 1 door)
11. `c64_dutch_gable_limestone_pair`     — 네덜란드 종박공·석회암 상인 2연 저택 (11x10, 2 doors)
12. `c64_tailor_florist_tea_row`         — 양장점·화원·다원 3연 가로수길 상가 (13x9, 3 doors)
13. `c64_corner_watchmaker_bank_block`   — 코너 시계방·상업은행 석조 블록 (12x10, 2 doors)
14. `c64_courtyard_printshop_tenement`   — 벽돌 중정 인쇄공방·연립주택 (12x10, 2 doors)
15. `c64_harbour_street_chandlery_flats` — 항구거리 선구점·선원아파트 단차 블록 (11x10, 2 doors)
16. `c64_double_balcony_boulevard_corner`— 더블발코니 대로변 코너 주상복합 (12x10, 2 doors)
17. `c64_triple_roof_artisan_terrace`    — 3종 지붕 장인 길드 연립 테라스 (13x10, 3 doors)
18. `c64_corner_tavern_pawnshop_block`   — 코너 선술집·전당포 뒷골목 복합블록 (11x10, 2 doors)
19. `c64_grand_market_square_arcade`     — 중앙시장 광장 3문 그랜드 아케이드 블록 (14x10, 3 doors, featured GIF)
20. `c64_monumental_four_unit_street`    — 15×10 4연속 도심 주상복합 대가 블록 (15x10, 3 doors)
"""
from __future__ import annotations

from collections import deque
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

PACK_SLUG = "cat64_corner_mixed_20"
PACK_TITLE = "도심 코너블록·다문 연립상가·복합거리 20종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

CANONICAL_INTERIORS = frozenset({
    "shop",
    "house",
    "tavern",
    "bakery",
    "inn",
    "library",
    "apothecary",
    "workshop",
    "study",
})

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
S_LIME = pal_color("#d9d2be")
S_CREAM = pal_color("#dee0dd")
S_WHITE = pal_color("#f7fdff")

# Sunlit Plaster / Sandstone / Cream Ramp
P0 = pal_color("#867972")
P1 = pal_color("#9a8c81")
P2 = pal_color("#ad9d94")
P3 = pal_color("#c8b5a8")
P4 = pal_color("#e5d4c3")
P5 = pal_color("#f4ddcc")

# Seasoned Oak / Brass / Amber Lantern Glow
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
TC_CLAY = pal_color("#b85530")
TC_HI = pal_color("#c87937")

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

COMMON_CORNER_MIXED_TAGS = [
    "버들항",
    "코너블록",
    "주상복합",
    "연립상가",
    "다문상가",
    "타운하우스",
    "도심거리",
    "단차지붕",
    "평지붕",
    "아케이드",
    "beodeul",
    "corner-block",
    "mixed-use",
    "rowhouse",
    "multi-door",
    "urban-street",
    "stepped-roof",
    "townhouse",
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
# PART A — AUTHOR 6 SIGNATURE `c64_*` 16PX URBAN CORNER & MIXED-USE PARTS
# =============================================================================


def _build_win_turret_clock_bay_2w() -> Image.Image:
    """`2x2` (`32x32`) Projecting octagonal corner turret oriel bay window crowned with a
    verdigris-copper hood, gilded street clock dial, triple warm-lit chamfered sashes &
    carved limestone corbel brackets (`role = window`).
    """
    cv = OverlayCanvas(2, 2)

    # 1. Verdigris-Copper Beveled Mini-Hood & Brass Finial (`x=5..26, y=1..5`)
    cv.hline(15, 16, 1, GLD3)
    cv.hline(10, 21, 2, TEAL_HI)
    cv.hline(7, 24, 3, TEAL_HI)
    cv.hline(5, 26, 4, TEAL_DK)
    cv.hline(4, 27, 5, I0)  # crisp drip shadow

    # 2. Octagonal Limestone Clock-Frieze Drum (`x=4..27, y=6..13`)
    cv.rect(4, 6, 27, 13, S_LIME)
    cv.vline(4, 6, 13, S_WHITE)
    cv.vline(5, 6, 13, P5)
    cv.vline(26, 6, 13, P2)
    cv.vline(27, 6, 13, I1)
    cv.hline(4, 27, 6, S_WHITE)
    cv.hline(4, 27, 13, P2)
    # Gilded Brass & White-Enamel Turret Clock Dial (`x=11..20, y=6..13`)
    cv.rect(11, 6, 20, 13, GLD2)
    cv.hline(12, 19, 6, GLD3)
    cv.vline(11, 7, 12, GLD3)
    cv.vline(20, 7, 12, GLD0)
    cv.rect(12, 7, 19, 12, S_WHITE)
    cv.vline(19, 7, 12, S_CREAM)
    # Clock ticks & 10:10 iron hands
    cv.px(15, 7, I2)
    cv.px(15, 12, I2)
    cv.px(12, 9, I2)
    cv.px(19, 9, I2)
    cv.px(15, 9, I0)
    cv.px(14, 8, I0)
    cv.px(16, 9, I0)
    cv.px(17, 8, I1)

    # 3. Triple-Faceted Chamfered Corner Bay Sashes (`x=3..28, y=14..25`)
    cv.rect(3, 14, 28, 25, P4)
    cv.hline(3, 28, 14, S_WHITE)
    cv.vline(3, 14, 25, S_WHITE)
    cv.vline(28, 14, 25, I0)
    # Left angled sash (`x=5..9`), center wide sash (`x=12..19`), right angled sash (`x=22..26`)
    for sx0, sx1, is_shd in ((5, 9, False), (12, 19, False), (22, 26, True)):
        cv.rect(sx0, 15, sx1, 24, W1)
        # Upper twilight indigo glass (`y=15..18`)
        cv.rect(sx0 + 1, 15, sx1 - 1, 18, B2 if not is_shd else B1)
        cv.px(sx0 + 1, 16, S_WHITE if not is_shd else B5)
        # Sash meeting rail (`y=19`)
        cv.hline(sx0, sx1, 19, S_CREAM if not is_shd else S_LT)
        # Lower warm candlelit parlour glow (`y=20..23`)
        cv.rect(sx0 + 1, 20, sx1 - 1, 23, GLD2 if not is_shd else GLD1)
        if sx1 - sx0 >= 6:
            cv.rect(sx0 + 2, 20, sx1 - 2, 22, GLD3)
            cv.vline((sx0 + sx1) // 2, 15, 23, W2)

    # 4. Molded Apron Sill & Carved Corbel Brackets (`x=4..27, y=26..30`)
    cv.hline(3, 28, 26, S_WHITE)
    cv.hline(4, 27, 27, P3)
    cv.hline(6, 25, 28, I1)
    for kx in (6, 15, 23):
        cv.rect(kx, 28, kx + 2, 29, P4 if kx < 20 else P2)
        cv.px(kx + 2, 29, I0)
        cv.px(kx + 1, 30, SHD_WARM)

    return cv.to_overlay_image("c64_win_turret_clock_bay_2w")


def _build_addon_awning_emerald_gold_3x1() -> Image.Image:
    """`3x1` (`48x16`) Sloped 3/4 emerald-and-gold striped merchant double canopy awning
    with gilded scalloped valance tassels, oak wall ledger & iron side stays (`role = prop_addon`).
    """
    cv = OverlayCanvas(3, 1)
    x_end = 45

    # Seasoned-oak wall ledger & brass curtain rod (`y=1..3`)
    cv.hline(2, x_end, 1, W2)
    cv.hline(3, x_end - 1, 2, GLD3)
    cv.hline(2, x_end, 3, W3)

    for x in range(2, x_end + 1):
        stripe = ((x - 2) // 4) % 2 == 0
        c_hi = G4 if stripe else GLD3
        c_md = G2 if stripe else GLD2
        c_lo = G0 if stripe else GLD0
        cv.rect(x, 4, x, 6, c_hi)
        cv.rect(x, 7, x, 9, c_md)
        cv.px(x, 10, c_lo)
        # Scalloped valance with gilded drop tassels (`y=11..13`)
        in_s = (x - 2) % 4
        if in_s in (0, 1, 2):
            cv.px(x, 11, c_md)
            cv.px(x, 12, GLD2 if in_s == 1 else c_lo)
            cv.px(x, 13, DK_UMBER)
        else:
            cv.px(x, 11, DK_UMBER)
            cv.px(x, 12, SHD_WARM)

    # Wrought-iron side spear stays & brass finials
    cv.vline(2, 9, 14, I1)
    cv.px(2, 8, GLD3)
    cv.px(3, 13, I4)
    cv.vline(x_end, 9, 14, I0)
    cv.px(x_end, 8, GLD2)
    cv.px(x_end - 1, 13, I2)

    return cv.to_overlay_image("c64_addon_awning_emerald_gold_3x1")


def _build_addon_bollard_postbox_2x1() -> Image.Image:
    """`2x1` (`32x16`) Urban street-corner fluted cast-iron bollard linked by heavy curb chain
    to a royal-crimson & brass-horn pillar postbox (`role = prop_addon`).
    """
    cv = OverlayCanvas(2, 1)

    # 1. Cast-Iron Fluted Wheel-Guard Bollard (`x=3..8, y=4..14`)
    cv.hline(5, 6, 4, GLD3)
    cv.hline(4, 7, 5, I4)
    cv.rect(4, 6, 7, 12, I2)
    cv.vline(4, 6, 12, S_LT)
    cv.vline(5, 6, 12, I4)
    cv.vline(7, 6, 12, I0)
    cv.hline(3, 8, 8, GLD2)   # brass collar ring
    cv.rect(3, 13, 8, 14, I1)
    cv.hline(3, 7, 13, S_MD)
    cv.hline(4, 9, 14, DK_UMBER)

    # 2. Sagging Wrought-Iron Curb Chain (`x=8..18, y=9..12`)
    chain_pts = [(9, 9), (10, 10), (11, 11), (12, 11), (13, 12), (14, 12), (15, 11), (16, 11), (17, 10), (18, 9)]
    for cx, cy in chain_pts:
        cv.px(cx, cy, I4 if cx % 2 == 0 else I1)
        cv.px(cx, cy + 1, SHD_WARM)

    # 3. Royal-Crimson Cast-Iron Pillar Postbox (`x=19..28, y=1..14`)
    # Domed crimson cap & brass finial (`y=1..4`)
    cv.hline(23, 24, 1, GLD3)
    cv.hline(20, 27, 2, R5)
    cv.hline(19, 28, 3, I0)  # projecting rain visor
    # Cylindrical crimson body (`x=20..27, y=4..12`)
    for y in range(4, 13):
        for x in range(20, 28):
            if x == 20:
                c = R5
            elif x in (21, 22):
                c = TC_CLAY if y == 4 else R5
            elif x in (23, 24):
                c = R4
            elif x in (25, 26):
                c = R2
            else:
                c = R0
            cv.px(x, y, c)
    # Brass mail-slot plate (`x=21..25, y=5..6`) + white collection card (`y=8`) + gold post-horn (`y=9..10`)
    cv.hline(21, 25, 5, GLD3)
    cv.hline(22, 24, 6, DK_UMBER)
    cv.rect(22, 7, 24, 8, S_WHITE)
    cv.hline(21, 25, 10, GLD2)
    cv.px(22, 9, GLD3)
    cv.px(25, 9, GLD2)
    # Granite & iron base (`x=19..28, y=13..14`)
    cv.hline(19, 28, 13, I3)
    cv.px(19, 13, S_LT)
    cv.hline(19, 29, 14, DK_UMBER)

    return cv.to_overlay_image("c64_addon_bollard_postbox_2x1")


def _build_arcade_alley_medallion_2x2() -> Image.Image:
    """`2x2` (`32x32`) Dressed-limestone & Flemish-brick vaulted alleyway passage arch crowned
    by a gilded city-key medallion cartouche, hanging amber lantern & cobbled passage (`role = arcade_bay`).
    """
    cv = OverlayCanvas(2, 2)

    # 1. Sculpted Limestone Keystone Cartouche with Gilded Crossed City Keys (`x=11..20, y=0..6`)
    cv.rect(12, 0, 19, 5, S_WHITE)
    cv.rect(11, 1, 20, 5, S_LIME)
    cv.vline(11, 1, 5, S_WHITE)
    cv.vline(20, 1, 5, I2)
    cv.rect(13, 1, 18, 4, B1)
    # Crossed golden keys emblem inside medallion (`x=13..18, y=1..4`)
    cv.px(13, 1, GLD3)
    cv.px(18, 1, GLD2)
    cv.px(14, 2, GLD3)
    cv.px(17, 2, GLD2)
    cv.hline(15, 16, 2, GLD3)
    cv.hline(15, 16, 3, GLD2)
    cv.px(13, 4, GLD2)
    cv.px(18, 4, GLD1)

    # 2. Radial Limestone & Brick Voussoir Arch (`y=2..10`, leaving `x=0, 31` transparent!)
    arch_outer = {
        2: (8, 23),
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
        6: (11, 20),
        7: (9, 22),
        8: (7, 24),
        9: (6, 25),
        10: (5, 26),
    }
    for y, (xo0, xo1) in arch_outer.items():
        xi0, xi1 = arch_inner.get(y, (99, -1))
        for x in range(xo0, xo1 + 1):
            if y <= 5 and 11 <= x <= 20:
                continue  # preserve central key medallion
            if xi0 <= x <= xi1:
                c = DK_UMBER if y <= 8 else B0
            elif x == xo0 or y == 2:
                c = S_WHITE
            elif x == xo1:
                c = I1
            elif ((x + y) // 2) % 2 == 0:
                c = P5 if x < 16 else S_LIME
            else:
                c = R4 if x < 16 else R2  # alternating brick-and-limestone voussoirs!
            cv.px(x, y, c)

    # 3. Rusticated Quoin Jambs (`x=1..5` & `x=26..30`, `y=11..30`) + Recessed Vaulted Alley (`x=6..25`)
    for y in range(11, 31):
        quoin = ((y - 11) // 4) % 2 == 0
        for x in range(1, 6):
            if x == 1:
                c = S_WHITE if quoin else R4
            elif x == 5:
                c = I0
            else:
                c = (P5 if x <= 3 else S_LIME) if quoin else (R4 if x <= 3 else R3)
            cv.px(x, y, c)
        for x in range(26, 31):
            if x == 26:
                c = I1
            elif x == 30:
                c = I0
            else:
                c = (S_LIME if x <= 27 else P2) if quoin else (R3 if x <= 27 else R1)
            cv.px(x, y, c)

        for x in range(6, 26):
            if y <= 23:
                if x in (6, 7) or y <= 13:
                    c = DK_UMBER
                elif (x + y * 2) % 6 == 0:
                    c = R1
                else:
                    c = DK_ESP if y < 19 else W1
            else:
                # Dappled cobblestone passage mouth (`y=24..30`)
                joint = ((x + (y % 2) * 2) % 4 == 0) or (y % 2 == 0 and x % 3 == 0)
                if y <= 25:
                    c = I1 if joint else I2
                elif y <= 28:
                    c = I2 if joint else I4
                else:
                    c = I3 if joint else S_SHD
            cv.px(x, y, c)

    # Suspended brass alley lantern (`x=14..17, y=8..15`)
    cv.vline(15, 8, 10, I3)
    cv.hline(14, 17, 10, TEAL_HI)
    cv.rect(14, 11, 17, 14, GLD1)
    cv.rect(15, 11, 16, 13, GLD3)
    cv.px(15, 12, S_WHITE)
    cv.hline(15, 16, 15, W3)

    # Bottom curb threshold (`y=31`, `x=0, 31` transparent)
    cv.hline(1, 5, 31, I0)
    cv.hline(26, 30, 31, I0)
    cv.hline(6, 25, 31, I2)

    return cv.to_overlay_image("c64_arcade_alley_medallion_2x2")


def _build_crown_skylight_laundry_3x2() -> Image.Image:
    """`3x2` (`48x32`) True-3/4 beveled brass-and-sky-glass studio skylight (`x=3..22`) paired
    with an urban timber-post laundry drying line (`x=24..45`) & terracotta herb pots (`role = crown`).
    """
    cv = OverlayCanvas(3, 2)

    # 1. Left True-3/4 Beveled Studio Skylight (`x=3..22, y=4..18`, SD3 wide horizontal ridge!)
    cv.hline(3, 23, 18, I0)  # cast shadow on flat roof deck
    cv.rect(3, 15, 22, 17, S_LT)
    cv.hline(3, 22, 15, S_WHITE)
    cv.hline(3, 22, 17, I2)
    for y in range(5, 15):
        inset = max(0, 8 - y)  # 3, 2, 1, 0... -> 14px horizontal brass ridge!
        xl, xr = 3 + inset, 22 - inset
        for x in range(xl, xr + 1):
            if y == 5:
                c = GLD3 if x < 15 else GLD2
            elif y == 6:
                c = TEAL_HI if (x - xl) % 4 != 0 else I3
            elif y == 14:
                c = S_CREAM if x < 16 else S_MD
            elif x in (xl, xr):
                c = S_CREAM if x == xl else I1
            elif (x - 4) % 5 == 0:
                c = I2  # iron glazing bars
            else:
                diag = (x + y) % 6
                if diag == 0 and x < 18:
                    c = S_WHITE
                elif diag == 1:
                    c = B5
                elif y <= 9:
                    c = B4
                else:
                    c = TEAL_HI if (x + y) % 3 == 0 else B2
            cv.px(x, y, c)

    # Terracotta herb & geranium pots beside skylight (`x=5..19, y=21..27`)
    for px0, flower_c in ((5, R5), (12, GLD2)):
        cv.rect(px0, 24, px0 + 5, 26, TC_CLAY)
        cv.hline(px0, px0 + 5, 24, TC_HI)
        cv.hline(px0 + 1, px0 + 6, 27, DK_UMBER)
        cv.rect(px0, 22, px0 + 5, 23, G2)
        cv.px(px0 + 1, 21, flower_c)
        cv.px(px0 + 4, 21, flower_c)
        cv.px(px0 + 2, 22, G4)

    # 2. Right Urban Timber-Post Laundry Line (`x=25..45, y=4..27`)
    for post_x in (25, 44):
        cv.rect(post_x, 5, post_x + 1, 25, W5)
        cv.vline(post_x, 5, 25, W7)
        cv.hline(post_x - 1, post_x + 2, 6, W6)
        cv.px(post_x, 4, GLD3)
        cv.hline(post_x - 1, post_x + 2, 26, I1)
        cv.hline(post_x, post_x + 2, 27, DK_UMBER)

    # Rope line (`x=27..43, y=8..9`)
    for rx in range(27, 44):
        ry = 8 if rx in (27, 28, 42, 43) else 9
        cv.px(rx, ry, P4)

    # Fluttering Linen Sheet #1 (`x=28..32, y=9..19` — crisp sunlit white & sky shadow)
    cv.rect(28, 10, 32, 18, S_WHITE)
    cv.vline(32, 10, 18, B5)
    cv.hline(28, 31, 18, S_CREAM)
    cv.px(29, 9, W6)  # wooden clothespin
    cv.px(31, 9, W6)

    # Fluttering Apron #2 (`x=34..37, y=9..17` — warm saffron/terracotta stripe)
    cv.rect(34, 10, 37, 16, TC_HI)
    cv.vline(34, 10, 16, GLD3)
    cv.vline(37, 10, 16, R4)
    cv.hline(34, 37, 14, GLD2)
    cv.px(35, 9, W6)

    # Fluttering Tunic/Towel #3 (`x=39..42, y=9..18` — lavender/periwinkle cotton)
    cv.rect(39, 10, 42, 17, B5)
    cv.vline(39, 10, 17, S_WHITE)
    cv.vline(42, 10, 17, B4)
    cv.px(40, 9, W6)
    # Soft laundry drop-shadow dashes on deck (`y=24`)
    cv.hline(28, 42, 24, I3)

    # Woven laundry basket beside right post (`x=37..42, y=21..26`)
    cv.rect(37, 22, 42, 25, W6)
    cv.hline(37, 42, 21, S_WHITE)  # folded linen peeking out
    cv.hline(37, 42, 22, W7)
    cv.hline(37, 42, 24, W4)
    cv.hline(38, 43, 26, DK_UMBER)

    return cv.to_overlay_image("c64_crown_skylight_laundry_3x2")


def _build_recessed_apt_cavity_2x2() -> Image.Image:
    """`2x2` (`32x32`) Twin-pilaster dressed-limestone recessed urban apartment lobby entry
    portal with carved cornice, brass number plaque, intercom bell-plate & dark arched cavity
    pixel-locked to `door_arch_iron_f0` & `door_arch_iron_strip` (`role = door_cavity`).
    """
    cv = OverlayCanvas(2, 2)

    # 1. Projecting Carved Limestone Entablature Hood (`x=2..29, y=0..4`, `x=0..1,30..31` transparent!)
    cv.hline(3, 28, 0, S_WHITE)
    cv.hline(2, 29, 1, P5)
    cv.hline(2, 29, 2, S_LIME)
    cv.hline(3, 28, 3, I1)  # deep cornice soffit shadow
    # Central gilded apartment crest tablet (`x=12..19, y=0..3`)
    cv.rect(12, 0, 19, 3, S_WHITE)
    cv.rect(13, 1, 18, 2, B0)
    cv.px(14, 1, GLD3)
    cv.px(15, 2, GLD2)
    cv.px(17, 1, GLD3)
    cv.px(17, 2, GLD2)

    # 2. Fluted Twin Limestone Pilasters (`x=2..6` & `x=25..29`, `y=4..28`)
    for y in range(4, 29):
        for x in range(2, 7):
            if x == 2:
                c = I2
            elif x == 3:
                c = S_WHITE if y % 6 != 0 else P3
            elif x == 5:
                c = P2  # vertical flute
            else:
                c = P5 if y % 6 != 0 else P3
            cv.px(x, y, c)
        for x in range(25, 30):
            if x == 25:
                c = I1
            elif x == 27:
                c = P1  # vertical flute
            elif x == 29:
                c = I0
            else:
                c = S_LIME if x == 26 else P2
            cv.px(x, y, c)

    # Brass intercom bell-panel on left pilaster (`x=3..5, y=13..17`)
    cv.rect(3, 13, 5, 17, GLD2)
    cv.vline(3, 13, 17, GLD3)
    cv.px(4, 14, DK_UMBER)
    cv.px(4, 16, DK_UMBER)

    # Molded arch spandrels (`x=7..24, y=4..6`) framing `door_arch_iron_f0` (`x=7..24, y=4..28`)
    cv.rect(7, 4, 24, 6, S_LIME)
    cv.hline(9, 22, 3, S_WHITE)

    # 3. Exact Dark Door Cavity (`DK_UMBER` / `I0`) matching `door_arch_iron_f0` (`y=4..28, x=7..24`)
    cv.hline(10, 21, 4, DK_UMBER)
    cv.hline(8, 23, 5, DK_UMBER)
    for y in range(6, 29):
        cv.hline(7, 24, y, DK_UMBER if y < 27 else I0)

    # 4. Wide Stepped Granite & Limestone Stoop Threshold (`x=1..30, y=29..31`)
    cv.hline(2, 29, 29, S_WHITE)
    cv.hline(1, 30, 30, S_LT)
    cv.hline(1, 30, 31, I0)

    return cv.to_overlay_image("c64_recessed_apt_cavity_2x2")


def author_c64_parts() -> list[Path]:
    """Generate and strictly verify all 6 signature `c64_*` urban corner & mixed-use parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders: list[tuple[str, Image.Image]] = [
        ("c64_win_turret_clock_bay_2w.png", _build_win_turret_clock_bay_2w()),
        ("c64_addon_awning_emerald_gold_3x1.png", _build_addon_awning_emerald_gold_3x1()),
        ("c64_addon_bollard_postbox_2x1.png", _build_addon_bollard_postbox_2x1()),
        ("c64_arcade_alley_medallion_2x2.png", _build_arcade_alley_medallion_2x2()),
        ("c64_crown_skylight_laundry_3x2.png", _build_crown_skylight_laundry_3x2()),
        ("c64_recessed_apt_cavity_2x2.png", _build_recessed_apt_cavity_2x2()),
    ]
    saved: list[Path] = []
    for fname, im in builders:
        saved.append(save_verified_part(im, PARTS_DIR / fname))
    return saved


# =============================================================================
# PART B — ASSEMBLE 20 URBAN CORNER BLOCKS, ROWHOUSES & MIXED-USE STREETS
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
    """Stamp a stone/brick/terracotta/marble-parapet flat-roof volume (`deck_rows >= 2` -> >=22px 3/4 deck!)."""
    assert w >= 3 and deck_rows >= 2, f"Flat roof must have w>=3 and deck_rows>=2 (got w={w}, deck_rows={deck_rows})"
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
    assert w >= 3 and deck_rows >= 1
    x1 = x0 + w - 1
    y_south = y_north + deck_rows
    nw_p = "rd_parapet_north_nw_1x1" if west_parapet else "rd_parapet_north_m_1x1"
    ne_p = "rd_parapet_north_ne_1x1" if east_parapet else "rd_parapet_north_m_1x1"
    sw_p = "rd_parapet_south_sw_1x1" if west_parapet else "rd_parapet_south_m_1x1"
    se_p = "rd_parapet_south_se_1x1" if east_parapet else "rd_parapet_south_m_1x1"

    stamps: list[dict[str, Any]] = [
        {"part": nw_p, "x": x0, "y": y_north},
        *[{"part": "rd_parapet_north_m_1x1", "x": cx, "y": y_north} for cx in range(x0 + 1, x1)],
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
        stamps.append({"part": "rd_parapet_south_m_1x1", "x": cx, "y": y_south})
    stamps.append({"part": se_p, "x": x1, "y": y_south})

    ey = y_north + deck_rows + 1
    for i in range(w):
        cx = x0 + i
        if i == 0 and left_cap:
            pid = "c24_mansard_eave_l"
        elif i == w - 1 and right_cap:
            pid = "c24_mansard_eave_r"
        else:
            pid = "c24_mansard_eave_m"
        stamps.append({"part": pid, "x": cx, "y": ey})
    return stamps


def _hip_roof_span(x0: int, y0: int, w: int, prefix: str) -> list[dict[str, Any]]:
    """Stamp a `w >= 4`, `3`-tile tall 3/4 hipped roof (`<prefix>_l` 2w, `<prefix>_mA/B` 1w, `<prefix>_r` 2w)."""
    assert w >= 4
    stamps: list[dict[str, Any]] = [{"part": f"{prefix}_l", "x": x0, "y": y0}]
    for i, cx in enumerate(range(x0 + 2, x0 + w - 2)):
        stamps.append({"part": f"{prefix}_mA" if i % 2 == 0 else f"{prefix}_mB", "x": cx, "y": y0})
    stamps.append({"part": f"{prefix}_r", "x": x0 + w - 2, "y": y0})
    return stamps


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


def _tags(*extra: str) -> list[str]:
    return list(dict.fromkeys([*COMMON_CORNER_MIXED_TAGS, *extra]))


def build_20_corner_mixed_blocks() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    stone_slabs = ["c11_slab_stone_a", "c11_slab_stone_b"]
    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]
    copper_slabs = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]
    sand_slabs = ["c41_slab_sandstone_1x1", "c11_slab_stone_a"]
    marble_slabs = ["c17_slab_marble_a", "c17_slab_marble_b"]
    whitewash_slabs = ["c18_slab_whitewash_a", "c18_slab_whitewash_b"]
    iron_slabs = ["c16_slab_foundry_iron_a", "c11_slab_slate_b"]
    plank_slabs = ["c37_slab_patched_plank_a", "c37_slab_patched_plank_b"]

    # =========================================================================
    # 1. `c64_corner_turret_bakery_flats` — 코너 시계탑 베이커리·연립아파트 (11x10, 2 doors)
    # =========================================================================
    buildings.append({
        "id": "c64_corner_turret_bakery_flats",
        "name": "코너 시계탑 베이커리·연립아파트",
        "enName": "Corner Turret Bakery & Upper Flats",
        "description": "큐폴라와 시계 퇴창(Clock-Face Bay)을 얹은 3층 망사르드 코너 베이커리 옆으로, 천창·옥상 빨래터와 필라스터 매립 현관문을 갖춘 동판 평지붕 적벽돌 연립아파트 동이 한 칸 후퇴해 맞물린 2문 코너 블록.",
        "cat": "town",
        "interior": ["bakery", "shop", "house"],
        "tags": _tags(
            "코너베이커리", "빵집", "시계탑상가", "연립아파트", "옥상빨래", "2문상가",
            "corner-bakery", "turret-bay", "bakery-flats", "apartments", "two-door",
        ),
        "width": 11,
        "height": 10,
        "stamps": [
            # Plane 2: Recessed East 7w Copper-Flat Brick Apartment Wing (x=3..10 backing, visible x=4..10, y=0..8)
            *_flat_parapet_deck(3, 1, 8, 2, copper_slabs, west_parapet=False, east_parapet=True),
            {"part": "c04_chimney_smokestack_2x2", "x": 4, "y": 0},
            {"part": "c64_crown_skylight_laundry_3x2", "x": 7, "y": 1},
            {
                "macro": "wall_span", "x": 3, "y": 4, "w": 8,
                "left": "bg_wall_brick2f_mA",
                "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
            {"part": "c39_win_fire_escape_2w", "x": 5, "y": 4},
            {"part": "c25_win_dutch_cross_2w", "x": 8, "y": 4},
            {
                "macro": "band_span", "x": 3, "y": 6, "w": 8,
                "left": "bg_band_m", "mids": ["bg_band_m"], "right": "bg_band_r",
            },
            {
                "macro": "wall_span", "x": 3, "y": 7, "w": 8,
                "left": "bg_wall_slate1f_mA",
                "mids": ["bg_wall_slate1f_mB", "bg_wall_slate1f_mA"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
            {"part": "c39_sign_brass_plaque_1x1", "x": 4, "y": 7},
            {"part": "c64_recessed_apt_cavity_2x2", "x": 5, "y": 7},
            {"part": "sl_win_ashlar_day_2w", "x": 8, "y": 7},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 10, "y": 7},
            *_paved_walk(3, 10, 9, 9),
            {"part": "c44_addon_stoop_stairs_2x1", "x": 5, "y": 9},
            {"part": "c64_addon_bollard_postbox_2x1", "x": 8, "y": 9},

            # Plane 1: Forward West 4w Corner Turret Bakery Pavilion (x=0..3, y=0..9, baseline y=9)
            *_mansard_crown(0, 1, 4, 1, slate_slabs),
            {"part": "c08_crown_estate_cupola_2x2", "x": 1, "y": 0},
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 4,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "c64_win_turret_clock_bay_2w", "x": 1, "y": 5},
            {
                "macro": "band_span", "x": 0, "y": 7, "w": 4,
                "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r",
            },
            {"part": "c64_addon_awning_emerald_gold_3x1", "x": 1, "y": 7},
            {
                "macro": "wall_span", "x": 0, "y": 8, "w": 4,
                "left": "sl_wall_plinth_l",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_r",
            },
            {"part": "c02_sign_bakery_1x1", "x": 0, "y": 8},
            {"part": "cavity_single_1x2", "x": 1, "y": 8},
            {"part": "c02_win_bakery_display_2w", "x": 2, "y": 8},
        ],
        "doorEvents": [
            _single_oak_door(1, 8),
            _arch_iron_door(5, 7, cavity="c64_recessed_apt_cavity_2x2"),
        ],
    })

    # =========================================================================
    # 2. `c64_twin_stepped_brick_timber_row` — 적벽돌·반목조 단차 2연 타운하우스 (10x11, 2 doors)
    # =========================================================================
    buildings.append({
        "id": "c64_twin_stepped_brick_timber_row",
        "name": "적벽돌·반목조 단차 2연 타운하우스",
        "enName": "Twin-Stepped Brick & Timber Rowhouses",
        "description": "플랑드르식 계단박공 적벽돌 3층 저택과 한 칸 북쪽으로 물러선 우진각 기와·반목조 2층 주택이 맞벽으로 이어진 2문 연립 타운하우스. 이질적인 지붕선과 재료 대비가 골목의 역사적 층위를 보여준다.",
        "cat": "town",
        "interior": ["house", "study"],
        "tags": _tags(
            "2연주택", "적벽돌주택", "반목조주택", "계단박공", "맞벽연립", "민가", "서재",
            "brick-and-timber", "twin-rowhouses", "stepped-gable", "duplex", "two-door",
        ),
        "width": 10,
        "height": 11,
        "stamps": [
            # Plane 2: Recessed East 5w Half-Timber Hipped-Roof Rowhouse (x=4..9 backing, visible x=5..9, y=1..9)
            {"part": "tc_addon_chimney_pair", "x": 8, "y": 1},
            *_hip_roof_span(4, 2, 6, "tc_roof_hip"),
            {"part": "c03_dormer_slate_oak_2x2", "x": 6, "y": 2},
            {
                "macro": "wall_span", "x": 4, "y": 5, "w": 6,
                "left": "tc_wall_timber2f_mA",
                "mids": ["tc_wall_timber2f_mB", "tc_wall_timber2f_mA"],
                "right": "tc_wall_timber2f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
            {"part": "ge_win_timber_pair_3x2", "x": 6, "y": 5},
            {
                "macro": "band_span", "x": 4, "y": 7, "w": 6,
                "left": "tc_band_oak_m", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
            },
            {"part": "c39_addon_awning_emerald_2x1", "x": 7, "y": 7},
            {
                "macro": "wall_span", "x": 4, "y": 8, "w": 6,
                "left": "tc_wall_stone1f_mA",
                "mids": ["tc_wall_stone1f_mB", "tc_wall_stone1f_mA"],
                "right": "tc_wall_stone1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 7},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 8},
            {"part": "c01_sign_home_wreath_1x1", "x": 5, "y": 8},
            {"part": "cavity_single_1x2", "x": 6, "y": 8},
            {"part": "tc_win_flowerbox_day_2w", "x": 7, "y": 8},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 9, "y": 8},
            *_paved_walk(4, 9, 10, 10),
            {"part": "c01_addon_flowerbed_2x1", "x": 8, "y": 10},

            # Plane 1: Forward West 5w Crowstep Red-Brick 3F Rowhouse (x=0..4, y=0..10, baseline y=10)
            {"part": "eu_flemish_crowstep_gable_5w", "x": 0, "y": 0},
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 5,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c52_win_green_sash_2w", "x": 1, "y": 5},
            {"part": "bg_win_merchant_1w", "x": 3, "y": 5},
            {
                "macro": "wall_span", "x": 0, "y": 7, "w": 5,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c44_win_iron_bay_planter_2w", "x": 1, "y": 7},
            {"part": "bg_win_merchant_1w", "x": 3, "y": 7},
            {
                "macro": "wall_span", "x": 0, "y": 9, "w": 5,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "c39_sign_brass_plaque_1x1", "x": 0, "y": 9},
            {"part": "cavity_single_1x2", "x": 1, "y": 9},
            {"part": "tc_win_flowerbox_lit_2w", "x": 2, "y": 9},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 4, "y": 9},
        ],
        "doorEvents": [
            _single_oak_door(1, 9),
            _single_oak_door(6, 8),
        ],
    })

    # =========================================================================
    # 3. `c64_triple_awning_highstreet_parade` — 3색 차양 하이스트리트 부티크 퍼레이드 (13x10, 3 doors)
    # =========================================================================
    buildings.append({
        "id": "c64_triple_awning_highstreet_parade",
        "name": "3색 차양 하이스트리트 부티크 퍼레이드",
        "enName": "Triple-Awning High-Street Boutique Parade",
        "description": "코발트 차양 향수점(청석 평지붕), 에메랄드·골드 차양 중앙 백화상회(동판 클리어스토리 3층 전진동), 비스트로 차양 모자·완구점(네덜란드 목박공)이 3단 지붕선으로 결합된 번화가 3문 상가 퍼레이드.",
        "cat": "town",
        "interior": ["shop", "house"],
        "tags": _tags(
            "하이스트리트", "3연부티크", "번화가상가", "향수점", "백화점", "완구점", "3문상가",
            "high-street", "boutique-parade", "triple-awning", "emporium", "three-door",
        ),
        "width": 13,
        "height": 10,
        "stamps": [
            # Plane 2W: Recessed West 4w Slate-Flat Perfumery (x=0..4 backing, visible x=0..3, y=1..8)
            *_flat_parapet_deck(0, 1, 5, 2, slate_slabs, west_parapet=True, east_parapet=False),
            {"part": "c24_iron_cresting_2x1", "x": 1, "y": 1},
            {
                "macro": "wall_span", "x": 0, "y": 4, "w": 5,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
                "right": "sl_wall_ashlar_mA",
            },
            {"part": "c08_win_french_balcony_2w", "x": 1, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
            {
                "macro": "band_span", "x": 0, "y": 6, "w": 5,
                "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_m",
            },
            {"part": "c39_addon_awning_cobalt_3x1", "x": 1, "y": 6},
            {
                "macro": "wall_span", "x": 0, "y": 7, "w": 5,
                "left": "sl_wall_plinth_l",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_m",
            },
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 6},
            {"part": "c45_sign_spectacles_1x1", "x": 0, "y": 7},
            {"part": "cavity_single_1x2", "x": 1, "y": 7},
            {"part": "c45_win_perfume_display_2w", "x": 2, "y": 7},
            *_paved_walk(0, 4, 9, 9),

            # Plane 2E: Recessed East 4w Dutch Neck-Gable Toy & Hat Boutique (x=8..12 backing, visible x=9..12, y=1..8)
            *_hip_roof_span(8, 1, 5, "bg_roof"),
            {"part": "c25_dutch_neck_gable_4x3", "x": 9, "y": 1},
            {
                "macro": "wall_span", "x": 8, "y": 4, "w": 5,
                "left": "ci_wall_plaster2f_mA",
                "mids": ["ci_wall_plaster2f_mB", "ci_wall_plaster2f_mA"],
                "right": "ci_wall_plaster2f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 4},
            {"part": "ci_win_green_flowerbox_2w", "x": 10, "y": 4},
            {
                "macro": "band_span", "x": 8, "y": 6, "w": 5,
                "left": "tc_band_oak_m", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
            },
            {"part": "c15_addon_bistro_awning_2x1", "x": 10, "y": 6},
            {
                "macro": "wall_span", "x": 8, "y": 7, "w": 5,
                "left": "ci_wall_plaster1f_mA",
                "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 7},
            {"part": "c24_sign_hatter_1x1", "x": 9, "y": 7},
            {"part": "nr_win_narrow_shop_1w", "x": 10, "y": 7},
            {"part": "cavity_single_1x2", "x": 11, "y": 7},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 12, "y": 7},
            *_paved_walk(8, 12, 9, 9),
            {"part": "c64_addon_bollard_postbox_2x1", "x": 9, "y": 9},

            # Plane 1: Forward Center 5w 3F Grand Marble Emporium (x=4..8, y=0..9, baseline y=9)
            *_flat_parapet_deck(4, 0, 5, 2, stone_slabs),
            {"part": "c50_crown_copper_clerestory_4x2", "x": 4, "y": 0},
            {"part": "dw_chimney_limestone_1x2", "x": 8, "y": 0},
            {
                "macro": "wall_span", "x": 4, "y": 3, "w": 5,
                "left": "rm_wall_marble2f_l",
                "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
                "right": "rm_wall_marble2f_r",
            },
            {"part": "rm_win_pediment_day_2w", "x": 5, "y": 3},
            {"part": "sl_win_balustrade_1w", "x": 7, "y": 3},
            {
                "macro": "wall_span", "x": 4, "y": 5, "w": 5,
                "left": "rm_wall_marble2f_l",
                "mids": ["rm_wall_marble2f_mB", "rm_wall_marble2f_mA"],
                "right": "rm_wall_marble2f_r",
            },
            {"part": "c51_win_french_double_balcony_3x2", "x": 5, "y": 5},
            {
                "macro": "band_span", "x": 4, "y": 7, "w": 5,
                "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
            },
            {"part": "c64_addon_awning_emerald_gold_3x1", "x": 5, "y": 7},
            {
                "macro": "wall_span", "x": 4, "y": 8, "w": 5,
                "left": "rm_wall_rustic1f_l",
                "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
                "right": "rm_wall_rustic1f_r",
            },
            {"part": "c39_sign_brass_plaque_1x1", "x": 4, "y": 8},
            {"part": "cavity_double_2x2", "x": 5, "y": 8},
            {"part": "nr_win_narrow_shop_1w", "x": 7, "y": 8},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 8, "y": 8},
        ],
        "doorEvents": [
            _single_oak_door(1, 7),
            _double_oak_door(5, 8),
            _single_oak_door(11, 7),
        ],
    })

    # =========================================================================
    # 4. `c64_alley_arch_bookshop_apartments` — 열쇠문장 골목아치 서점·연립아파트 (11x10, 2 doors)
    # =========================================================================
    buildings.append({
        "id": "c64_alley_arch_bookshop_apartments",
        "name": "열쇠문장 골목아치 서점·연립아파트",
        "enName": "Alley-Arch Bookshop & Stepped Apartments",
        "description": "동판 평지붕 3층 고서점과 청석 평지붕 석회암 아파트 동 사이를 황금 열쇠 문장 궁륭 골목 아치(`c64_arcade_alley_medallion_2x2`)와 2층 건늠방이 연결하는 2문 복합 가구.",
        "cat": "town",
        "interior": ["library", "shop", "house"],
        "tags": _tags(
            "골목아치", "고서점", "책방", "연립아파트", "열쇠문장", "도서관", "2문상가",
            "alley-arch", "bookshop", "apartments", "key-medallion", "passageway", "two-door",
        ),
        "width": 11,
        "height": 10,
        "stamps": [
            # Plane 2: Recessed Center 2w Over-Alley Bridge & Key-Medallion Archway (x=4..7 backing, visible x=5..6, y=2..8)
            *_flat_parapet_deck(4, 2, 4, 2, stone_slabs, west_parapet=False, east_parapet=False),
            {"part": "c13_roof_potted_herbs_2x1", "x": 5, "y": 3},
            {
                "macro": "wall_span", "x": 4, "y": 5, "w": 4,
                "left": "ci_wall_plaster2f_mA",
                "mids": ["ci_wall_plaster2f_mB", "ci_wall_plaster2f_mA"],
                "right": "ci_wall_plaster2f_mB",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 6, "y": 5},
            {"part": "tc_win_oriel_bay_2w", "x": 5, "y": 5},
            {
                "macro": "wall_span", "x": 4, "y": 7, "w": 4,
                "left": "ge_wall_plinth_m",
                "mids": ["ge_wall_plinth_m"],
                "right": "ge_wall_plinth_m",
            },
            {"part": "c64_arcade_alley_medallion_2x2", "x": 5, "y": 7},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 7},
            *_paved_walk(4, 7, 9, 9),

            # Plane 1W: Forward West 5w 3F Copper-Flat Antiquarian Bookshop (x=0..4, y=0..9)
            *_flat_parapet_deck(0, 0, 5, 2, copper_slabs),
            {"part": "c39_crown_skylight_rail_3x1", "x": 1, "y": 1},
            {
                "macro": "wall_span", "x": 0, "y": 3, "w": 5,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c25_win_dutch_cross_2w", "x": 1, "y": 3},
            {"part": "bg_win_merchant_1w", "x": 3, "y": 3},
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 5,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "tc_win_oriel_bay_2w", "x": 1, "y": 5},
            {"part": "bg_win_merchant_1w", "x": 3, "y": 5},
            {
                "macro": "band_span", "x": 0, "y": 7, "w": 5,
                "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
            },
            {"part": "c64_addon_awning_emerald_gold_3x1", "x": 1, "y": 7},
            {
                "macro": "wall_span", "x": 0, "y": 8, "w": 5,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "c02_sign_bookshop_1x1", "x": 0, "y": 8},
            {"part": "c02_win_book_display_2w", "x": 1, "y": 8},
            {"part": "cavity_single_1x2", "x": 3, "y": 8},
            {"part": "c17_sign_owl_book_1x1", "x": 4, "y": 8},

            # Plane 1E: Forward East 4w Stepped Slate-Flat Limestone Apartments (x=7..10, y=1..9)
            *_flat_parapet_deck(7, 1, 4, 2, slate_slabs),
            {"part": "c11_roof_chimney_flat_1x2", "x": 10, "y": 0},
            {"part": "c13_roof_laundry_2x1", "x": 8, "y": 2},
            {
                "macro": "wall_span", "x": 7, "y": 4, "w": 4,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "sl_win_ashlar_day_2w", "x": 8, "y": 4},
            {
                "macro": "wall_span", "x": 7, "y": 6, "w": 4,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "c39_win_fire_escape_2w", "x": 8, "y": 6},
            {
                "macro": "wall_span", "x": 7, "y": 8, "w": 4,
                "left": "sl_wall_plinth_l",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_r",
            },
            {"part": "c39_sign_brass_plaque_1x1", "x": 7, "y": 8},
            {"part": "c64_recessed_apt_cavity_2x2", "x": 8, "y": 8},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 10, "y": 8},
        ],
        "doorEvents": [
            _single_oak_door(3, 8),
            _arch_iron_door(8, 8, cavity="c64_recessed_apt_cavity_2x2"),
        ],
    })

    # =========================================================================
    # 5. `c64_covered_stone_shopping_gallery` — 석조 주랑 아케이드 쇼핑 갤러리 (14x9, 3 doors)
    # =========================================================================
    buildings.append({
        "id": "c64_covered_stone_shopping_gallery",
        "name": "석조 주랑 아케이드 쇼핑 갤러리",
        "enName": "Covered Stone Colonnade Shopping Gallery",
        "description": "다듬돌 아케이드 기둥열이 지붕 덮인 상점 회랑을 이루고, 좌·중·우 세 구역이 동판 천창 지붕·전진 대리석 클리어스토리 파빌리온·유리 랜턴 청석 평지붕으로 비대칭 단차를 이루는 3문 쇼핑 갤러리.",
        "cat": "town",
        "interior": ["shop", "bakery", "library"],
        "tags": _tags(
            "쇼핑갤러리", "석조아케이드", "주랑상가", "회랑상점", "보석상", "3문상가",
            "shopping-gallery", "covered-arcade", "stone-colonnade", "retail-row", "three-door",
        ),
        "width": 14,
        "height": 9,
        "stamps": [
            # Plane 2W: Recessed West 4w Copper-Skylight Colonnade Wing (x=0..4 backing, visible x=0..3, y=1..7)
            *_flat_parapet_deck(0, 1, 5, 2, copper_slabs, west_parapet=True, east_parapet=False),
            {"part": "c39_crown_skylight_rail_3x1", "x": 1, "y": 2},
            {
                "macro": "wall_span", "x": 0, "y": 4, "w": 5,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
                "right": "sl_wall_ashlar_mA",
            },
            {"part": "tc2_win_guild_arch_2w", "x": 1, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
            {
                "macro": "wall_span", "x": 0, "y": 6, "w": 5,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_mA",
            },
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 5},
            {"part": "c39_arcade_stone_pier_1x2", "x": 0, "y": 6},
            {"part": "cavity_single_1x2", "x": 1, "y": 6},
            {"part": "nr_win_narrow_shop_1w", "x": 2, "y": 6},
            {"part": "c39_arcade_stone_pier_1x2", "x": 3, "y": 6},
            *_paved_walk(0, 4, 8, 8),

            # Plane 2E: Recessed East 5w Glass-Lantern Colonnade Wing (x=8..13 backing, visible x=9..13, y=2..7)
            *_flat_parapet_deck(8, 2, 6, 2, slate_slabs, west_parapet=False, east_parapet=True),
            {"part": "c17_roof_glass_lantern_3x2", "x": 10, "y": 2},
            {
                "macro": "band_span", "x": 8, "y": 5, "w": 6,
                "left": "rm_band_m", "mids": ["rm_band_m"], "right": "rm_band_r",
            },
            {"part": "c39_addon_awning_emerald_2x1", "x": 10, "y": 5},
            {
                "macro": "wall_span", "x": 8, "y": 6, "w": 6,
                "left": "bg_wall_slate1f_mA",
                "mids": ["bg_wall_slate1f_mB", "bg_wall_slate1f_mA"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},
            {"part": "c39_arcade_stone_pier_1x2", "x": 9, "y": 6},
            {"part": "c02_win_jeweler_display_2w", "x": 10, "y": 6},
            {"part": "cavity_single_1x2", "x": 12, "y": 6},
            {"part": "c39_arcade_stone_pier_1x2", "x": 13, "y": 6},
            *_paved_walk(8, 13, 8, 8),

            # Plane 1: Forward Center 5w Stepped Marble Gallery Pavilion (x=4..8, y=0..8)
            *_flat_parapet_deck(4, 0, 5, 3, stone_slabs),
            {"part": "c50_crown_copper_clerestory_4x2", "x": 4, "y": 0},
            {"part": "dw_chimney_limestone_1x2", "x": 8, "y": 0},
            {
                "macro": "wall_span", "x": 4, "y": 4, "w": 5,
                "left": "rm_wall_marble2f_l",
                "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
                "right": "rm_wall_marble2f_r",
            },
            {"part": "c51_win_french_double_balcony_3x2", "x": 5, "y": 4},
            {
                "macro": "band_span", "x": 4, "y": 6, "w": 5,
                "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
            },
            {"part": "c64_addon_awning_emerald_gold_3x1", "x": 5, "y": 6},
            {
                "macro": "wall_span", "x": 4, "y": 7, "w": 5,
                "left": "rm_wall_rustic1f_l",
                "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
                "right": "rm_wall_rustic1f_r",
            },
            {"part": "c39_arcade_stone_pier_1x2", "x": 4, "y": 7},
            {"part": "cavity_arch_2x2", "x": 5, "y": 7},
            {"part": "nr_win_narrow_shop_1w", "x": 7, "y": 7},
            {"part": "c39_arcade_stone_pier_1x2", "x": 8, "y": 7},
        ],
        "doorEvents": [
            _single_oak_door(1, 6),
            _arch_iron_door(5, 7),
            _single_oak_door(12, 6),
        ],
    })

    # =========================================================================
    # 6. `c64_corner_apothecary_physician` — 코너 약초방·의원 연립주택 (11x10, 2 doors)
    # =========================================================================
    buildings.append({
        "id": "c64_corner_apothecary_physician",
        "name": "코너 약초방·의원 연립주택",
        "enName": "Corner Apothecary & Physician Flats",
        "description": "증류기 굴뚝·식물 천창·시계 퇴창을 갖춘 3층 석회암 코너 약초방 옆으로, 약초 건조대와 적십자 의원 현관문을 둔 2층 회벽 진료·주거동이 단차지게 이어진 의료·연금 복합 블록.",
        "cat": "town",
        "interior": ["apothecary", "study", "house"],
        "tags": _tags(
            "약초방", "약국", "의원", "진료소", "코너약국", "의사주택", "2문상가",
            "apothecary", "physician-flats", "clinic", "herbalist", "corner-shop", "two-door",
        ),
        "width": 11,
        "height": 10,
        "stamps": [
            # Plane 2: Recessed East 5w Physician Clinic & Flats (x=5..10 backing, visible x=6..10, y=2..8)
            *_flat_parapet_deck(5, 2, 6, 2, stone_slabs, west_parapet=False, east_parapet=True),
            {"part": "c17_roof_herb_drying_2x1", "x": 7, "y": 3},
            {"part": "c11_roof_hatch_1x1", "x": 9, "y": 3},
            {
                "macro": "wall_span", "x": 5, "y": 5, "w": 6,
                "left": "ci_wall_plaster2f_mA",
                "mids": ["ci_wall_plaster2f_mB", "ci_wall_plaster2f_mA"],
                "right": "ci_wall_plaster2f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
            {"part": "ci_win_green_shutter_2w", "x": 7, "y": 5},
            {"part": "ci_win_green_1w", "x": 9, "y": 5},
            {
                "macro": "wall_span", "x": 5, "y": 7, "w": 6,
                "left": "ci_wall_plaster1f_mA",
                "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 7},
            {"part": "c30_sign_clinic_cross_1x1", "x": 6, "y": 7},
            {"part": "c64_recessed_apt_cavity_2x2", "x": 7, "y": 7},
            {"part": "c56_banner_redcross_clinic_1x2", "x": 9, "y": 7},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 10, "y": 7},
            *_paved_walk(5, 10, 9, 9),
            {"part": "c05_addon_herb_planters_2x1", "x": 9, "y": 9},

            # Plane 1: Forward West 6w 3F Corner Apothecary (x=0..5, y=0..9)
            *_flat_parapet_deck(0, 0, 6, 3, slate_slabs),
            {"part": "c36_chimney_alembic_hood_2x2", "x": 1, "y": 0},
            {"part": "c14_roof_green_skylight_2x2", "x": 3, "y": 1},
            {
                "macro": "wall_span", "x": 0, "y": 4, "w": 6,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "c57_win_alchemical_retort_2w", "x": 1, "y": 4},
            {"part": "sl_win_ashlar_lit_2w", "x": 3, "y": 4},
            {
                "macro": "wall_span", "x": 0, "y": 6, "w": 6,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "c64_win_turret_clock_bay_2w", "x": 0, "y": 6},
            {"part": "c05_win_arcane_stained_2w", "x": 3, "y": 6},
            {
                "macro": "wall_span", "x": 0, "y": 8, "w": 6,
                "left": "sl_wall_plinth_l",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_r",
            },
            {"part": "c05_sign_potion_1x1", "x": 0, "y": 8},
            {"part": "sl_win_ashlar_day_2w", "x": 1, "y": 8},
            {"part": "cavity_double_2x2", "x": 3, "y": 8},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 5, "y": 8},
        ],
        "doorEvents": [
            _double_oak_door(3, 8),
            _arch_iron_door(7, 7, cavity="c64_recessed_apt_cavity_2x2"),
        ],
    })

    # =========================================================================
    # 7. `c64_ucourt_urban_apartment_block` — U자 중정 도심 다세대 아파트 블록 (13x10, 2 doors)
    # =========================================================================
    buildings.append({
        "id": "c64_ucourt_urban_apartment_block",
        "name": "U자 중정 도심 다세대 아파트 블록",
        "enName": "U-Courtyard Urban Apartment & Corner Shop Block",
        "description": "천창 빨래터가 놓인 중앙 3층 계단실 로비동(포석 분수 중정 현관) 앞으로 테라코타 난간 적벽돌 상가동과 동판 망사르드 주거동이 비대칭 2칸 전진 배치된 U자형 다세대 아파트 블록.",
        "cat": "town",
        "interior": ["house", "shop"],
        "tags": _tags(
            "U자중정", "다세대아파트", "중정아파트", "분수중정", "연립주택", "민가", "2문상가",
            "u-courtyard", "apartment-block", "tenement", "courtyard-fountain", "two-door",
        ),
        "width": 13,
        "height": 10,
        "stamps": [
            # Plane 2: Central Recessed 3F Lobby Hall (x=3..9 backing, visible x=4..8, y=0..7, courtyard y=8..9)
            *_flat_parapet_deck(3, 0, 7, 2, slate_slabs),
            {"part": "c64_crown_skylight_laundry_3x2", "x": 5, "y": 0},
            {
                "macro": "wall_span", "x": 3, "y": 3, "w": 7,
                "left": "tc2_wall_plaster2f_mA",
                "mids": ["tc2_wall_plaster2f_mB", "tc2_wall_plaster2f_mA"],
                "right": "tc2_wall_plaster2f_mA",
            },
            {"part": "c39_win_fire_escape_2w", "x": 5, "y": 3},
            {"part": "tc_win_casement_lit_1w", "x": 7, "y": 3},
            {
                "macro": "band_span", "x": 3, "y": 5, "w": 7,
                "left": "tc2_frieze_brick_mA",
                "mids": ["tc2_frieze_brick_mB", "tc2_frieze_brick_mA"],
                "right": "tc2_frieze_brick_mA",
            },
            {
                "macro": "wall_span", "x": 3, "y": 6, "w": 7,
                "left": "tc2_wall_brick1f_mA",
                "mids": ["tc2_wall_brick1f_mB", "tc2_wall_brick1f_mA"],
                "right": "tc2_wall_brick1f_mA",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 5},
            {"part": "c39_sign_brass_plaque_1x1", "x": 4, "y": 6},
            {"part": "c64_recessed_apt_cavity_2x2", "x": 5, "y": 6},
            {"part": "tc_win_casement_day_1w", "x": 7, "y": 6},
            *_paved_walk(3, 9, 8, 9),
            {"part": "c41_addon_courtyard_fountain_2x2", "x": 7, "y": 8},

            # Plane 1W: Forward (+2 tiles south!) West 4w Terracotta-Parapet Shop-Flat Wing (x=0..3, y=1..9)
            *_flat_parapet_deck(
                0, 2, 4, 2, stone_slabs,
                north_mid="c13_parapet_terracotta_n",
                south_mid="c13_parapet_terracotta_s",
            ),
            {"part": "c11_roof_chimney_flat_1x2", "x": 0, "y": 1},
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 4,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c44_win_iron_bay_planter_2w", "x": 1, "y": 5},
            {
                "macro": "band_span", "x": 0, "y": 7, "w": 4,
                "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
            },
            {"part": "c39_addon_awning_emerald_2x1", "x": 1, "y": 7},
            {
                "macro": "wall_span", "x": 0, "y": 8, "w": 4,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "c39_sign_brass_plaque_1x1", "x": 0, "y": 8},
            {"part": "cavity_single_1x2", "x": 1, "y": 8},
            {"part": "c02_win_bakery_display_2w", "x": 2, "y": 8},

            # Plane 1E: Forward (+2 tiles south!) East 4w Mansard Apartment Wing (x=9..12, y=1..9)
            *_mansard_crown(9, 1, 4, 1, copper_slabs),
            {"part": "c24_mansard_dormer_2x2", "x": 10, "y": 2},
            {
                "macro": "wall_span", "x": 9, "y": 5, "w": 4,
                "left": "tc2_wall_plaster2f_l",
                "mids": ["tc2_wall_plaster2f_mA", "tc2_wall_plaster2f_mB"],
                "right": "tc2_wall_plaster2f_r",
            },
            {"part": "c39_win_fire_escape_2w", "x": 10, "y": 5},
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
            {"part": "tc_win_flowerbox_lit_2w", "x": 10, "y": 8},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 12, "y": 8},
        ],
        "doorEvents": [
            _arch_iron_door(5, 6, cavity="c64_recessed_apt_cavity_2x2"),
            _single_oak_door(1, 8),
        ],
    })

    # =========================================================================
    # 8. `c64_mansard_flat_hybrid_block` — 망사르드·026평지붕 하이브리드 블록 (11x10, 2 doors)
    # =========================================================================
    buildings.append({
        "id": "c64_mansard_flat_hybrid_block",
        "name": "망사르드·026평지붕 하이브리드 블록",
        "enName": "Twin-Door Mansard & 026 Flat-Roof Hybrid Block",
        "description": "파리풍 동판 원형 도머 망사르드 3층 대리석 저택과 026 계보 사암 평지붕 허브 퍼골라 갤러리 상가가 단차를 두고 맞물린 도심 하이브리드 2문 복합건물.",
        "cat": "town",
        "interior": ["house", "shop", "study"],
        "tags": _tags(
            "망사르드", "026평지붕", "하이브리드블록", "화랑상가", "사암테라스", "2문상가",
            "mansard-hybrid", "flat-roof-026", "parisian", "art-gallery", "two-door",
        ),
        "width": 11,
        "height": 10,
        "stamps": [
            # Plane 2: Recessed East 6w 026-Style Sandstone Flat-Roof Gallery (x=4..10 backing, visible x=5..10, y=1..8)
            *_flat_parapet_deck(4, 1, 7, 2, sand_slabs, west_parapet=False, east_parapet=True),
            {"part": "c50_roof_herb_pergola_trellis_3x2", "x": 6, "y": 1},
            {"part": "c50_finial_slate_parapet_urn_1x2", "x": 10, "y": 0},
            {
                "macro": "wall_span", "x": 4, "y": 4, "w": 7,
                "left": "sl_wall_ashlar_mA",
                "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
            {"part": "c50_win_sandstone_corner_balcony_2w", "x": 6, "y": 4},
            {"part": "sl_win_ashlar_lit_2w", "x": 8, "y": 4},
            {
                "macro": "band_span", "x": 4, "y": 6, "w": 7,
                "left": "c41_sandstone_cornice_1x1",
                "mids": ["c41_sandstone_cornice_1x1"],
                "right": "c41_sandstone_cornice_1x1",
            },
            {"part": "c64_addon_awning_emerald_gold_3x1", "x": 6, "y": 6},
            {
                "macro": "wall_span", "x": 4, "y": 7, "w": 7,
                "left": "sl_wall_plinth_m",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 7},
            {"part": "c27_sign_palette_brush_1x1", "x": 5, "y": 7},
            {"part": "cavity_single_1x2", "x": 6, "y": 7},
            {"part": "sl_win_ashlar_day_2w", "x": 7, "y": 7},
            {"part": "c39_sign_brass_plaque_1x1", "x": 9, "y": 7},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 10, "y": 7},
            *_paved_walk(4, 10, 9, 9),
            {"part": "c64_addon_bollard_postbox_2x1", "x": 8, "y": 9},

            # Plane 1: Forward West 5w Parisian Mansard Residence (x=0..4, y=0..9)
            *_mansard_crown(0, 0, 5, 1, slate_slabs),
            {"part": "c24_iron_cresting_2x1", "x": 1, "y": 0},
            {"part": "c51_dormer_copper_bullseye_2x2", "x": 1, "y": 2},
            {"part": "c24_mansard_oculus_1x2", "x": 3, "y": 2},
            {
                "macro": "wall_span", "x": 0, "y": 4, "w": 5,
                "left": "rm_wall_marble2f_l",
                "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
                "right": "rm_wall_marble2f_r",
            },
            {"part": "c08_win_french_balcony_2w", "x": 1, "y": 4},
            {"part": "sl_win_balustrade_1w", "x": 3, "y": 4},
            {
                "macro": "wall_span", "x": 0, "y": 6, "w": 5,
                "left": "rm_wall_marble2f_l",
                "mids": ["rm_wall_marble2f_mB", "rm_wall_marble2f_mA"],
                "right": "rm_wall_marble2f_r",
            },
            {"part": "c51_win_french_double_balcony_3x2", "x": 1, "y": 6},
            {
                "macro": "wall_span", "x": 0, "y": 8, "w": 5,
                "left": "rm_wall_rustic1f_l",
                "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
                "right": "rm_wall_rustic1f_r",
            },
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 0, "y": 8},
            {"part": "c64_recessed_apt_cavity_2x2", "x": 1, "y": 8},
            {"part": "nr_win_narrow_shop_1w", "x": 3, "y": 8},
            {"part": "c51_addon_parisian_lamp_1x2", "x": 4, "y": 8},
        ],
        "doorEvents": [
            _arch_iron_door(1, 8, cavity="c64_recessed_apt_cavity_2x2"),
            _single_oak_door(6, 7),
        ],
    })

    # =========================================================================
    # 9. `c64_corner_cafe_music_studio_pair` — 코너 노천카페·음악아틀리에 블록 (11x9, 2 doors)
    # =========================================================================
    buildings.append({
        "id": "c64_corner_cafe_music_studio_pair",
        "name": "코너 노천카페·음악아틀리에 블록",
        "enName": "Corner Bistro Cafe & Music Studio Pair",
        "description": "옥상 파라솔 테라스와 초록 캐노피를 갖춘 2층 회벽 코너 카페 옆으로, 황금 하프 장식과 스테인드글라스 3연창이 빛나는 적벽돌 음악 아틀리에가 솟아오른 예술거리 2문 코너 블록.",
        "cat": "town",
        "interior": ["tavern", "shop", "study"],
        "tags": _tags(
            "코너카페", "노천카페", "브라세리", "음악학원", "음악아틀리에", "바이올린", "2문상가",
            "corner-cafe", "bistro", "music-studio", "conservatory", "arts-block", "two-door",
        ),
        "width": 11,
        "height": 9,
        "stamps": [
            # Plane 2: Taller Recessed East 5w Brick Music Studio (x=5..10 backing, visible x=6..10, y=0..7)
            *_flat_parapet_deck(5, 0, 6, 2, slate_slabs, west_parapet=False, east_parapet=True),
            {"part": "c27_roof_golden_lyre_2x2", "x": 6, "y": 0},
            {"part": "c27_roof_stage_skylight_3x1", "x": 8, "y": 1},
            {
                "macro": "wall_span", "x": 5, "y": 3, "w": 6,
                "left": "bg_wall_brick2f_mA",
                "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 3},
            {"part": "c55_win_stained_triptych_3w", "x": 7, "y": 3},
            {
                "macro": "band_span", "x": 5, "y": 5, "w": 6,
                "left": "bg_band_m", "mids": ["bg_band_m"], "right": "bg_band_r",
            },
            {"part": "c15_addon_bistro_awning_2x1", "x": 8, "y": 5},
            {
                "macro": "wall_span", "x": 5, "y": 6, "w": 6,
                "left": "bg_wall_slate1f_mA",
                "mids": ["bg_wall_slate1f_mB", "bg_wall_slate1f_mA"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
            {"part": "c45_sign_violin_bow_1x1", "x": 6, "y": 6},
            {"part": "cavity_single_1x2", "x": 7, "y": 6},
            {"part": "bg_win_arch_lit_2w", "x": 8, "y": 6},
            {"part": "c15_sign_music_note_1x1", "x": 10, "y": 6},
            *_paved_walk(5, 10, 8, 8),
            {"part": "c03_addon_tavern_table_2x1", "x": 9, "y": 8},

            # Plane 1: Forward West 6w Corner Bistro Cafe (x=0..5, y=1..8)
            *_flat_parapet_deck(0, 1, 6, 2, copper_slabs),
            {"part": "c41_roof_cafe_umbrellas_3x2", "x": 1, "y": 1},
            {"part": "c15_roof_steam_vent_1x2", "x": 4, "y": 1},
            {
                "macro": "wall_span", "x": 0, "y": 4, "w": 6,
                "left": "ci_wall_plaster2f_l",
                "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
                "right": "ci_wall_plaster2f_r",
            },
            {"part": "c41_win_corner_balcony_2w", "x": 0, "y": 4},
            {"part": "ci_win_green_flowerbox_2w", "x": 3, "y": 4},
            {
                "macro": "band_span", "x": 0, "y": 6, "w": 6,
                "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
            },
            {"part": "c51_canopy_kiosk_green_3x1", "x": 1, "y": 6},
            {"part": "c51_sign_gilded_brasserie_2x1", "x": 4, "y": 6},
            {
                "macro": "wall_span", "x": 0, "y": 7, "w": 6,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "c14_sign_coffee_1x1", "x": 0, "y": 7},
            {"part": "cavity_double_2x2", "x": 1, "y": 7},
            {"part": "c02_win_bakery_display_2w", "x": 3, "y": 7},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 5, "y": 7},
        ],
        "doorEvents": [
            _double_oak_door(1, 7),
            _single_oak_door(7, 6),
        ],
    })

    # =========================================================================
    # 10. `c64_narrow_alley_passage_townhouse` — 5×10 협소 골목통로 4층 타운하우스 (5x10, 1 door)
    # =========================================================================
    buildings.append({
        "id": "c64_narrow_alley_passage_townhouse",
        "name": "5×10 협소 골목통로 4층 타운하우스",
        "enName": "Narrow 5x10 Alley-Passage Townhouse",
        "description": "좁은 3칸 정면에 적벽돌과 반목조 다락층을 수직으로 쌓아 올린 협소 타운하우스 옆으로, 열쇠 문장 골목 아치(`c64_arcade_alley_medallion_2x2`)와 2층 돌출 퇴창 건늠방이 결합된 5×10 골목 통로 주택.",
        "cat": "town",
        "interior": ["house", "study"],
        "tags": _tags(
            "협소주택", "5x10주택", "골목통로", "아치통로", "4층타운하우스", "민가",
            "narrow-townhouse", "alley-passage", "slim-house", "key-arch", "one-door",
        ),
        "width": 5,
        "height": 10,
        "stamps": [
            # Plane 2: Recessed East 2w Over-Alley Oriel Room & Key-Medallion Arch (x=2..4 backing, visible x=3..4, y=2..8)
            *_flat_parapet_deck(2, 2, 3, 2, stone_slabs, west_parapet=False, east_parapet=True),
            {"part": "c13_roof_potted_herbs_2x1", "x": 3, "y": 3},
            {
                "macro": "wall_span", "x": 2, "y": 5, "w": 3,
                "left": "ci_wall_plaster2f_mA",
                "mids": ["ci_wall_plaster2f_mB"],
                "right": "ci_wall_plaster2f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 5},
            {"part": "tc_win_oriel_bay_2w", "x": 3, "y": 5},
            {
                "macro": "wall_span", "x": 2, "y": 7, "w": 3,
                "left": "ge_wall_plinth_m",
                "mids": ["ge_wall_plinth_m"],
                "right": "ge_wall_plinth_r",
            },
            {"part": "c64_arcade_alley_medallion_2x2", "x": 3, "y": 7},
            {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 7},
            *_paved_walk(2, 4, 9, 9),

            # Plane 1: Forward West 3w Tall Brick & Timber Townhouse (x=0..2, y=0..9)
            *_flat_parapet_deck(0, 0, 3, 2, slate_slabs),
            {"part": "c01_chimney_brick_cottage_1x2", "x": 0, "y": 0},
            {
                "macro": "wall_span", "x": 0, "y": 3, "w": 3,
                "left": "nr_wall_timber2f_l",
                "mids": ["nr_wall_timber2f_mA"],
                "right": "nr_wall_timber2f_r",
            },
            {"part": "tc_win_casement_lit_1w", "x": 1, "y": 3},
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 3,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "sl_win_balustrade_1w", "x": 1, "y": 5},
            {
                "macro": "band_span", "x": 0, "y": 7, "w": 3,
                "left": "ge_band_stone_l", "mids": ["ge_band_stone_m"], "right": "ge_band_stone_r",
            },
            {"part": "nr_hood_slate_2w", "x": 0, "y": 7},
            {
                "macro": "wall_span", "x": 0, "y": 8, "w": 3,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "c39_sign_brass_plaque_1x1", "x": 0, "y": 8},
            {"part": "cavity_single_1x2", "x": 1, "y": 8},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 2, "y": 8},
        ],
        "doorEvents": [
            _single_oak_door(1, 8),
        ],
    })

    # =========================================================================
    # 11. `c64_dutch_gable_limestone_pair` — 네덜란드 종박공·석회암 상인 2연 저택 (11x10, 2 doors)
    # =========================================================================
    buildings.append({
        "id": "c64_dutch_gable_limestone_pair",
        "name": "네덜란드 종박공·석회암 상인 2연 저택",
        "enName": "Dutch-Gable & Limestone Merchant Pair",
        "description": "도르래 화물창과 녹색 덧창을 단 네덜란드 종박공(Klokgevel) 적벽돌 상인 가옥과 대리석 난간·채광창 평지붕 석회암 저택이 단차를 이루며 나란히 선 북해풍 2문 상인 연립저택.",
        "cat": "town",
        "interior": ["shop", "house", "study"],
        "tags": _tags(
            "네덜란드박공", "종박공", "한자상인", "석회암저택", "상인연립", "2문상가",
            "dutch-gable", "hanseatic-merchant", "limestone-townhouse", "merchant-pair", "two-door",
        ),
        "width": 11,
        "height": 10,
        "stamps": [
            # Plane 2: Recessed East 6w Dressed-Limestone Merchant Residence (x=4..10 backing, visible x=5..10, y=0..8)
            *_flat_parapet_deck(
                4, 1, 7, 2, stone_slabs,
                west_parapet=False, east_parapet=True,
                north_mid="c19_parapet_marble_n",
                south_mid="c19_parapet_marble_s",
            ),
            {"part": "dw_chimney_limestone_1x2", "x": 10, "y": 0},
            {"part": "c39_crown_skylight_rail_3x1", "x": 6, "y": 2},
            {
                "macro": "wall_span", "x": 4, "y": 4, "w": 7,
                "left": "sl_wall_ashlar_mA",
                "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
            {"part": "c08_win_french_balcony_2w", "x": 6, "y": 4},
            {"part": "sl_win_ashlar_day_2w", "x": 8, "y": 4},
            {
                "macro": "band_span", "x": 4, "y": 6, "w": 7,
                "left": "sl_band_cornice_m", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r",
            },
            {"part": "c44_addon_fanlight_transom_2x1", "x": 6, "y": 6},
            {
                "macro": "wall_span", "x": 4, "y": 7, "w": 7,
                "left": "sl_wall_plinth_m",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 7},
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 5, "y": 7},
            {"part": "c64_recessed_apt_cavity_2x2", "x": 6, "y": 7},
            {"part": "sl_win_ashlar_lit_2w", "x": 8, "y": 7},
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 10, "y": 7},
            *_paved_walk(4, 10, 9, 9),
            {"part": "c44_addon_stoop_stairs_2x1", "x": 6, "y": 9},
            {"part": "c08_addon_marble_balustrade_2x1", "x": 8, "y": 9},

            # Plane 1: Forward West 5w Dutch Bell-Gable Hanseatic Merchant House (x=0..4, y=0..9)
            {"part": "c52_bell_slate_gable_5x3", "x": 0, "y": 0},
            {"part": "c52_hoist_pulley_sack_1x2", "x": 2, "y": 1},
            {
                "macro": "wall_span", "x": 0, "y": 3, "w": 5,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c52_win_hatch_doors_2w", "x": 1, "y": 3},
            {"part": "bg_win_merchant_1w", "x": 3, "y": 3},
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 5,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c52_win_green_sash_2w", "x": 1, "y": 5},
            {"part": "bg_win_merchant_1w", "x": 3, "y": 5},
            {
                "macro": "band_span", "x": 0, "y": 7, "w": 5,
                "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
            },
            {"part": "c52_sign_hanse_crest_2x1", "x": 0, "y": 7},
            {"part": "c39_addon_awning_emerald_2x1", "x": 2, "y": 7},
            {
                "macro": "wall_span", "x": 0, "y": 8, "w": 5,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "c25_sign_tulip_guild_1x1", "x": 0, "y": 8},
            {"part": "cavity_single_1x2", "x": 1, "y": 8},
            {"part": "c02_win_tailor_display_2w", "x": 2, "y": 8},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 4, "y": 8},
        ],
        "doorEvents": [
            _single_oak_door(1, 8),
            _arch_iron_door(6, 7, cavity="c64_recessed_apt_cavity_2x2"),
        ],
    })

    # =========================================================================
    # 12. `c64_tailor_florist_tea_row` — 양장점·화원·다원 3연 가로수길 상가 (13x9, 3 doors)
    # =========================================================================
    buildings.append({
        "id": "c64_tailor_florist_tea_row",
        "name": "양장점·화원·다원 3연 가로수길 상가",
        "enName": "Ground-Floor Tailor, Florist & Tea-Room Row",
        "description": "청석 평지붕 양장점, 식물 천창과 포도 덩굴이 우거진 동판 평지붕 화원, 테라코타 우진각 지붕 다원이 각기 다른 지붕선과 차양으로 맞물린 3문 산책로 상가 블록.",
        "cat": "town",
        "interior": ["shop", "tavern", "house"],
        "tags": _tags(
            "양장점", "옷가게", "화원", "꽃집", "다원", "찻집", "가로수길상가", "3문상가",
            "tailor-shop", "florist", "tea-row", "promenade-shops", "three-door",
        ),
        "width": 13,
        "height": 9,
        "stamps": [
            # Plane 2: Recessed Center 5w Botanical Florist Shop (x=3..9 backing, visible x=4..8, y=0..7)
            *_flat_parapet_deck(3, 0, 7, 2, copper_slabs, west_parapet=False, east_parapet=False),
            {"part": "c14_roof_green_skylight_2x2", "x": 4, "y": 0},
            {"part": "c20_roof_vine_arbor_3x1", "x": 6, "y": 1},
            {
                "macro": "wall_span", "x": 3, "y": 3, "w": 7,
                "left": "ci_wall_plaster2f_mA",
                "mids": ["ci_wall_plaster2f_mB", "ci_wall_plaster2f_mA"],
                "right": "ci_wall_plaster2f_mA",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
            {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 3},
            {"part": "lf_win_bay_flower_3w", "x": 5, "y": 3},
            {
                "macro": "band_span", "x": 3, "y": 5, "w": 7,
                "left": "tc_band_oak_m", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_m",
            },
            {"part": "c64_addon_awning_emerald_gold_3x1", "x": 5, "y": 5},
            {
                "macro": "wall_span", "x": 3, "y": 6, "w": 7,
                "left": "ci_wall_plaster1f_mA",
                "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"],
                "right": "ci_wall_plaster1f_mA",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 5},
            {"part": "c14_sign_florist_1x1", "x": 4, "y": 6},
            {"part": "cavity_single_1x2", "x": 5, "y": 6},
            {"part": "ci_win_green_flowerbox_2w", "x": 6, "y": 6},
            {"part": "tc2_vine_climb_1x2", "x": 8, "y": 6},
            *_paved_walk(3, 9, 8, 8),
            {"part": "c14_addon_flower_stall_2x1", "x": 6, "y": 8},

            # Plane 1W: Forward West 4w Slate-Flat Tailor Shop (x=0..3, y=0..8)
            *_flat_parapet_deck(0, 1, 4, 2, slate_slabs),
            {"part": "c11_roof_chimney_flat_1x2", "x": 0, "y": 0},
            {"part": "c24_iron_cresting_2x1", "x": 1, "y": 1},
            {
                "macro": "wall_span", "x": 0, "y": 4, "w": 4,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "c44_win_iron_bay_planter_2w", "x": 1, "y": 4},
            {
                "macro": "band_span", "x": 0, "y": 6, "w": 4,
                "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r",
            },
            {"part": "c39_addon_awning_cobalt_3x1", "x": 1, "y": 6},
            {
                "macro": "wall_span", "x": 0, "y": 7, "w": 4,
                "left": "sl_wall_plinth_l",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_r",
            },
            {"part": "c02_sign_tailor_1x1", "x": 0, "y": 7},
            {"part": "cavity_single_1x2", "x": 1, "y": 7},
            {"part": "c02_win_tailor_display_2w", "x": 2, "y": 7},

            # Plane 1E: Forward East 4w Terracotta-Hipped Tea Salon (x=9..12, y=1..8)
            *_hip_roof_span(9, 1, 4, "ci_roof_hip"),
            {"part": "ci_dormer_terracotta_2x2", "x": 10, "y": 1},
            {
                "macro": "wall_span", "x": 9, "y": 4, "w": 4,
                "left": "c26_wall_stucco_l",
                "mids": ["c26_wall_stucco_m"],
                "right": "c26_wall_stucco_r",
            },
            {"part": "c26_win_blue_shutter_2w", "x": 10, "y": 4},
            {
                "macro": "band_span", "x": 9, "y": 6, "w": 4,
                "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
            },
            {"part": "c15_addon_bistro_awning_2x1", "x": 10, "y": 6},
            {
                "macro": "wall_span", "x": 9, "y": 7, "w": 4,
                "left": "tc_wall_stone1f_l",
                "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
                "right": "tc_wall_stone1f_r",
            },
            {"part": "c15_sign_teacup_1x1", "x": 9, "y": 7},
            {"part": "nr_win_narrow_shop_1w", "x": 10, "y": 7},
            {"part": "cavity_single_1x2", "x": 11, "y": 7},
            {"part": "c14_sign_tea_spice_1x1", "x": 12, "y": 7},
        ],
        "doorEvents": [
            _single_oak_door(1, 7),
            _single_oak_door(5, 6),
            _single_oak_door(11, 7),
        ],
    })

    # =========================================================================
    # 13. `c64_corner_watchmaker_bank_block` — 코너 시계방·상업은행 석조 블록 (12x10, 2 doors)
    # =========================================================================
    buildings.append({
        "id": "c64_corner_watchmaker_bank_block",
        "name": "코너 시계방·상업은행 석조 블록",
        "enName": "Corner Watchmaker & Marble Bank Block",
        "description": "옥상 시계탑·코너 시계 퇴창·양면 시계 브래킷을 갖춘 3층 정밀시계 공방 옆으로, 주화 박공장식과 열주 금고창이 위엄 있는 대리석 상업은행 본관이 결합된 2문 금융·장인 코너 블록.",
        "cat": "town",
        "interior": ["workshop", "shop", "study"],
        "tags": _tags(
            "시계방", "시계공방", "상업은행", "금고", "금융가", "코너빌딩", "2문상가",
            "watchmaker", "clockmaker", "bank-block", "vault", "corner-building", "two-door",
        ),
        "width": 12,
        "height": 10,
        "stamps": [
            # Plane 2: Recessed East 7w Classical Marble Commercial Bank (x=4..11 backing, visible x=5..11, y=0..8)
            *_flat_parapet_deck(
                4, 1, 8, 2, marble_slabs,
                west_parapet=False, east_parapet=True,
                north_mid="c19_parapet_marble_n",
                south_mid="c19_parapet_marble_s",
            ),
            {"part": "dw_chimney_limestone_1x2", "x": 10, "y": 0},
            {"part": "c56_crown_coin_mint_pediment_4x2", "x": 6, "y": 2},
            {
                "macro": "wall_span", "x": 4, "y": 4, "w": 8,
                "left": "rm_wall_marble2f_mA",
                "mids": ["rm_wall_marble2f_mB", "rm_wall_marble2f_mA"],
                "right": "rm_wall_marble2f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
            {"part": "c56_win_bank_vault_arch_2w", "x": 6, "y": 4},
            {"part": "c56_win_bank_vault_arch_2w", "x": 9, "y": 4},
            {
                "macro": "band_span", "x": 4, "y": 6, "w": 8,
                "left": "rm_band_m", "mids": ["rm_band_m"], "right": "rm_band_r",
            },
            {"part": "c08_crest_pediment_2x1", "x": 7, "y": 6},
            {
                "macro": "wall_span", "x": 4, "y": 7, "w": 8,
                "left": "rm_wall_rustic1f_mA",
                "mids": ["rm_wall_rustic1f_mB", "rm_wall_rustic1f_mA"],
                "right": "rm_wall_rustic1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 7},
            {"part": "c07_sign_bank_coins_1x1", "x": 5, "y": 7},
            {"part": "tc2_portico_pier_1x2", "x": 6, "y": 7},
            {"part": "cavity_arch_2x2", "x": 7, "y": 7},
            {"part": "tc2_portico_pier_1x2", "x": 9, "y": 7},
            {"part": "sl_win_balustrade_1w", "x": 10, "y": 7},
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 11, "y": 7},
            *_paved_walk(4, 11, 9, 9),
            {"part": "c44_addon_stoop_stairs_2x1", "x": 7, "y": 9},
            {"part": "c64_addon_bollard_postbox_2x1", "x": 10, "y": 9},

            # Plane 1: Forward West 5w Corner Watchmaker Mansard Block (x=0..4, y=0..9)
            *_mansard_crown(0, 0, 5, 1, copper_slabs),
            {"part": "c19_roof_civic_clock_2x2", "x": 1, "y": 0},
            {"part": "c24_mansard_oculus_1x2", "x": 3, "y": 2},
            {
                "macro": "wall_span", "x": 0, "y": 4, "w": 5,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c25_win_dutch_cross_2w", "x": 1, "y": 4},
            {"part": "bg_win_merchant_1w", "x": 3, "y": 4},
            {
                "macro": "wall_span", "x": 0, "y": 6, "w": 5,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c64_win_turret_clock_bay_2w", "x": 0, "y": 6},
            {"part": "tc_win_casement_lit_2w", "x": 2, "y": 6},
            {
                "macro": "wall_span", "x": 0, "y": 8, "w": 5,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "c39_sign_corner_clock_1x2", "x": 0, "y": 8},
            {"part": "cavity_single_1x2", "x": 1, "y": 8},
            {"part": "c02_win_jeweler_display_2w", "x": 2, "y": 8},
            {"part": "c16_sign_gear_1x1", "x": 4, "y": 8},
        ],
        "doorEvents": [
            _single_oak_door(1, 8),
            _arch_iron_door(7, 7),
        ],
    })

    # =========================================================================
    # 14. `c64_courtyard_printshop_tenement` — 벽돌 중정 인쇄공방·연립주택 (12x10, 2 doors)
    # =========================================================================
    buildings.append({
        "id": "c64_courtyard_printshop_tenement",
        "name": "벽돌 중정 인쇄공방·연립주택",
        "enName": "Brick Courtyard Print-Shop & Tenement",
        "description": "천창 빨래터와 비상계단을 갖춘 3층 연립아파트 동 옆으로, 톱니형 공장 채광창(Sawtooth Skylight)을 얹은 인쇄소·제본공방이 2칸 안쪽 작업 마당 뒤로 후퇴 배치된 L자형 도심 공방·주거 블록.",
        "cat": "town",
        "interior": ["workshop", "library", "house"],
        "tags": _tags(
            "인쇄소", "인쇄공방", "신문사", "제본소", "연립주택", "작업마당", "2문상가",
            "print-shop", "printing-press", "tenement", "l-courtyard", "workshop-block", "two-door",
        ),
        "width": 12,
        "height": 10,
        "stamps": [
            # Plane 2: Recessed (-2 tiles!) East 7w Sawtooth-Roof Print-Shop (x=4..11 backing, visible x=5..11, y=1..7)
            *_flat_parapet_deck(4, 2, 8, 2, iron_slabs, west_parapet=False, east_parapet=True),
            {"part": "c47_chimney_press_cowl_1x2", "x": 10, "y": 1},
            {"part": "c16_roof_sawtooth_2x1", "x": 5, "y": 3},
            {"part": "c16_roof_sawtooth_2x1", "x": 8, "y": 3},
            {
                "macro": "band_span", "x": 4, "y": 5, "w": 8,
                "left": "bg_band_m", "mids": ["bg_band_m"], "right": "bg_band_r",
            },
            {"part": "c39_addon_awning_cobalt_3x1", "x": 6, "y": 5},
            {
                "macro": "wall_span", "x": 4, "y": 6, "w": 8,
                "left": "bg_wall_slate1f_mA",
                "mids": ["bg_wall_slate1f_mB", "bg_wall_slate1f_mA"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 6},
            {"part": "c16_sign_press_1x1", "x": 5, "y": 6},
            {"part": "cavity_double_2x2", "x": 6, "y": 6},
            {"part": "c02_win_book_display_2w", "x": 8, "y": 6},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 10, "y": 6},
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 11, "y": 6},
            *_paved_walk(4, 11, 8, 9),
            {"part": "c02_addon_goods_crates_2x1", "x": 9, "y": 8},
            {"part": "c64_addon_bollard_postbox_2x1", "x": 9, "y": 9},

            # Plane 1: Forward West 5w 3F Plaster-and-Brick Tenement (x=0..4, y=0..9)
            *_flat_parapet_deck(0, 0, 5, 2, stone_slabs),
            {"part": "c64_crown_skylight_laundry_3x2", "x": 1, "y": 0},
            {
                "macro": "wall_span", "x": 0, "y": 3, "w": 5,
                "left": "tc2_wall_plaster2f_l",
                "mids": ["tc2_wall_plaster2f_mA", "tc2_wall_plaster2f_mB"],
                "right": "tc2_wall_plaster2f_r",
            },
            {"part": "c39_win_fire_escape_2w", "x": 1, "y": 3},
            {"part": "tc_win_casement_day_1w", "x": 3, "y": 3},
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 5,
                "left": "tc2_wall_plaster2f_l",
                "mids": ["tc2_wall_plaster2f_mB", "tc2_wall_plaster2f_mA"],
                "right": "tc2_wall_plaster2f_r",
            },
            {"part": "tc_win_ajar_laundry_2w", "x": 1, "y": 5},
            {"part": "tc_win_casement_lit_1w", "x": 3, "y": 5},
            {
                "macro": "band_span", "x": 0, "y": 7, "w": 5,
                "left": "tc2_frieze_brick_l",
                "mids": ["tc2_frieze_brick_mA", "tc2_frieze_brick_mB"],
                "right": "tc2_frieze_brick_r",
            },
            {
                "macro": "wall_span", "x": 0, "y": 8, "w": 5,
                "left": "tc2_wall_brick1f_l",
                "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"],
                "right": "tc2_wall_brick1f_r",
            },
            {"part": "c39_sign_brass_plaque_1x1", "x": 0, "y": 8},
            {"part": "c64_recessed_apt_cavity_2x2", "x": 1, "y": 8},
            {"part": "tc_win_flowerbox_lit_2w", "x": 3, "y": 8},
        ],
        "doorEvents": [
            _arch_iron_door(1, 8, cavity="c64_recessed_apt_cavity_2x2"),
            _double_oak_door(6, 6),
        ],
    })

    # =========================================================================
    # 15. `c64_harbour_street_chandlery_flats` — 항구거리 선구점·선원아파트 단차 블록 (11x10, 2 doors)
    # =========================================================================
    buildings.append({
        "id": "c64_harbour_street_chandlery_flats",
        "name": "항구거리 선구점·선원아파트 단차 블록",
        "enName": "Stepped Harbour-Street Chandlery & Mariner Flats",
        "description": "옥상 화물 도르래와 돛천 채광창을 단 2층 백회·하견판 선구점 옆으로, 항해 등대 큐폴라와 운하 발코니가 있는 3층 적벽돌 선원 연립아파트가 전진 배치된 항구 배후 상가 블록.",
        "cat": "town",
        "interior": ["shop", "house", "inn"],
        "tags": _tags(
            "항구거리", "선구점", "항해용품", "선원아파트", "선원숙소", "단차블록", "2문상가",
            "harbour-street", "ship-chandlery", "mariner-flats", "port-rowhouse", "two-door",
        ),
        "width": 11,
        "height": 10,
        "stamps": [
            # Plane 2: Recessed West 5w Whitewash & Clapboard Ship-Chandlery (x=0..5 backing, visible x=0..4, y=2..8)
            *_flat_parapet_deck(0, 2, 6, 2, whitewash_slabs, west_parapet=True, east_parapet=False),
            {"part": "c12_roof_cargo_hoist_2x2", "x": 0, "y": 2},
            {"part": "c18_roof_sail_skylight_3x1", "x": 2, "y": 3},
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 6,
                "left": "wt_wall_clap2f_l",
                "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
                "right": "wt_wall_clap2f_mA",
            },
            {"part": "c18_win_blue_shutter_2w", "x": 1, "y": 5},
            {"part": "wt_win_porthole_1w", "x": 3, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 5},
            {
                "macro": "wall_span", "x": 0, "y": 7, "w": 6,
                "left": "wt_wall_cobble1f_l",
                "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                "right": "wt_wall_cobble1f_mA",
            },
            {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 6},
            {"part": "c06_sign_anchor_1x1", "x": 0, "y": 7},
            {"part": "cavity_single_1x2", "x": 1, "y": 7},
            {"part": "wt_win_net_shutter_2w", "x": 2, "y": 7},
            {"part": "c18_sign_helm_1x1", "x": 4, "y": 7},
            *_paved_walk(0, 5, 9, 9),
            {"part": "c06_addon_anchor_ropes_2x1", "x": 2, "y": 9},

            # Plane 1: Forward East 6w 3F Slate-Flat Mariner Apartments (x=5..10, y=0..9)
            *_flat_parapet_deck(5, 0, 6, 3, slate_slabs),
            {"part": "c11_roof_chimney_flat_1x2", "x": 5, "y": 0},
            {"part": "c48_cupola_marine_beacon_2x2", "x": 8, "y": 0},
            {
                "macro": "wall_span", "x": 5, "y": 4, "w": 6,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c23_win_canal_balcony_2w", "x": 6, "y": 4},
            {"part": "c06_win_porthole_1w", "x": 9, "y": 4},
            {
                "macro": "wall_span", "x": 5, "y": 6, "w": 6,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c39_win_fire_escape_2w", "x": 6, "y": 6},
            {"part": "bg_win_merchant_1w", "x": 9, "y": 6},
            {
                "macro": "wall_span", "x": 5, "y": 8, "w": 6,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "c39_sign_brass_plaque_1x1", "x": 5, "y": 8},
            {"part": "c64_recessed_apt_cavity_2x2", "x": 6, "y": 8},
            {"part": "tc_win_twin_post_lit_2w", "x": 8, "y": 8},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 10, "y": 8},
        ],
        "doorEvents": [
            _single_oak_door(1, 7),
            _arch_iron_door(6, 8, cavity="c64_recessed_apt_cavity_2x2"),
        ],
    })

    # =========================================================================
    # 16. `c64_double_balcony_boulevard_corner` — 더블발코니 대로변 코너 주상복합 (12x10, 2 doors)
    # =========================================================================
    buildings.append({
        "id": "c64_double_balcony_boulevard_corner",
        "name": "더블발코니 대로변 코너 주상복합",
        "enName": "Double-Balcony Boulevard Corner Block",
        "description": "2·3층 연속 주철 프렌치 더블 발코니와 우측 코너 시계 퇴창·큐폴라 망사르드 지붕이 화려한 대로변 코너 백화·부티크 동 옆으로, 포도 퍼골라 사암 테라스 레지던스가 한 칸 물러선 2문 대로변 블록.",
        "cat": "town",
        "interior": ["shop", "house", "inn"],
        "tags": _tags(
            "더블발코니", "대로변코너", "불바르", "주상복합", "레지던스", "2문상가",
            "double-balcony", "boulevard-corner", "mansard-corner", "luxury-block", "two-door",
        ),
        "width": 12,
        "height": 10,
        "stamps": [
            # Plane 2: Recessed West 6w Sandstone Pergola Residence Wing (x=0..6 backing, visible x=0..5, y=1..8)
            *_flat_parapet_deck(0, 1, 7, 3, sand_slabs, west_parapet=True, east_parapet=False),
            {"part": "c41_roof_pergola_vines_3x2", "x": 1, "y": 2},
            {"part": "c41_roof_brass_sundial_2x2", "x": 4, "y": 2},
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 7,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
                "right": "sl_wall_ashlar_mA",
            },
            {"part": "c08_win_french_balcony_2w", "x": 1, "y": 5},
            {"part": "c08_win_french_balcony_2w", "x": 3, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 5},
            {
                "macro": "wall_span", "x": 0, "y": 7, "w": 7,
                "left": "sl_wall_plinth_l",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_m",
            },
            {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 6},
            {"part": "c39_sign_brass_plaque_1x1", "x": 0, "y": 7},
            {"part": "c64_recessed_apt_cavity_2x2", "x": 1, "y": 7},
            {"part": "sl_win_ashlar_day_2w", "x": 3, "y": 7},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 5, "y": 7},
            *_paved_walk(0, 6, 9, 9),
            {"part": "c44_addon_stoop_stairs_2x1", "x": 1, "y": 9},
            {"part": "c64_addon_bollard_postbox_2x1", "x": 3, "y": 9},

            # Plane 1: Forward East 6w Double-Balcony Mansard Boulevard Corner (x=6..11, y=0..9)
            *_mansard_crown(6, 0, 6, 1, slate_slabs),
            {"part": "c08_crown_estate_cupola_2x2", "x": 9, "y": 0},
            {"part": "c24_mansard_dormer_2x2", "x": 7, "y": 2},
            {"part": "c24_mansard_oculus_1x2", "x": 10, "y": 2},
            {
                "macro": "wall_span", "x": 6, "y": 4, "w": 6,
                "left": "rm_wall_marble2f_l",
                "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
                "right": "rm_wall_marble2f_r",
            },
            {"part": "c51_win_french_double_balcony_3x2", "x": 7, "y": 4},
            {"part": "c64_win_turret_clock_bay_2w", "x": 10, "y": 4},
            {
                "macro": "wall_span", "x": 6, "y": 6, "w": 6,
                "left": "rm_wall_marble2f_l",
                "mids": ["rm_wall_marble2f_mB", "rm_wall_marble2f_mA"],
                "right": "rm_wall_marble2f_r",
            },
            {"part": "c51_win_french_double_balcony_3x2", "x": 7, "y": 6},
            {"part": "sl_win_balustrade_1w", "x": 10, "y": 6},
            {
                "macro": "wall_span", "x": 6, "y": 8, "w": 6,
                "left": "rm_wall_rustic1f_l",
                "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
                "right": "rm_wall_rustic1f_r",
            },
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 6, "y": 8},
            {"part": "cavity_double_2x2", "x": 7, "y": 8},
            {"part": "c45_win_perfume_display_2w", "x": 9, "y": 8},
            {"part": "c51_addon_parisian_lamp_1x2", "x": 11, "y": 8},
        ],
        "doorEvents": [
            _arch_iron_door(1, 7, cavity="c64_recessed_apt_cavity_2x2"),
            _double_oak_door(7, 8),
        ],
    })

    # =========================================================================
    # 17. `c64_triple_roof_artisan_terrace` — 3종 지붕 장인 길드 연립 테라스 (13x10, 3 doors)
    # =========================================================================
    buildings.append({
        "id": "c64_triple_roof_artisan_terrace",
        "name": "3종 지붕 장인 길드 연립 테라스",
        "enName": "Triple-Roof Artisan Guild Terrace",
        "description": "계단박공 유리·금속공방, 종탑 도르래를 올린 동판 평지붕 목공 길드관, 도머 청석 우진각 직조공방 세 채가 각기 다른 지붕 조형과 전후 단차로 엮인 3문 장인 길드 테라스.",
        "cat": "town",
        "interior": ["workshop", "shop", "house"],
        "tags": _tags(
            "장인테라스", "길드거리", "유리공방", "목공소", "직조공방", "3종지붕", "3문상가",
            "artisan-terrace", "guild-row", "triple-roof", "craft-street", "three-door",
        ),
        "width": 13,
        "height": 10,
        "stamps": [
            # Plane 2: Recessed Center 5w Copper-Flat Master Carpenter Guild (x=3..9 backing, visible x=4..8, y=2..8)
            *_flat_parapet_deck(3, 2, 7, 2, copper_slabs, west_parapet=False, east_parapet=False),
            {"part": "c47_crown_bell_hoist_2x2", "x": 4, "y": 2},
            {"part": "c11_roof_skylight_2x1", "x": 6, "y": 3},
            {
                "macro": "wall_span", "x": 3, "y": 5, "w": 7,
                "left": "tc_wall_timber2f_mA",
                "mids": ["tc_wall_timber2f_mB", "tc_wall_timber2f_mA"],
                "right": "tc_wall_timber2f_mA",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 5},
            {"part": "ge_win_timber_pair_3x2", "x": 5, "y": 5},
            {
                "macro": "wall_span", "x": 3, "y": 7, "w": 7,
                "left": "tc_wall_stone1f_mA",
                "mids": ["tc_wall_stone1f_mB", "tc_wall_stone1f_mA"],
                "right": "tc_wall_stone1f_mA",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 8, "y": 6},
            {"part": "c07_sign_guild_crest_1x1", "x": 4, "y": 7},
            {"part": "cavity_double_2x2", "x": 5, "y": 7},
            {"part": "nr_win_narrow_shop_1w", "x": 7, "y": 7},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 8, "y": 7},
            *_paved_walk(3, 9, 9, 9),
            {"part": "c04_addon_lumber_logs_2x1", "x": 7, "y": 9},

            # Plane 1W: Forward West 4w Stepped-Gable Glassblower & Smithy House (x=0..3, y=0..9)
            {"part": "c01_chimney_brick_cottage_1x2", "x": 0, "y": 0},
            *_hip_roof_span(0, 1, 4, "bg_roof"),
            {"part": "bg_stepped_gable_4w", "x": 0, "y": 1},
            {
                "macro": "wall_span", "x": 0, "y": 4, "w": 4,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c47_win_glass_furnace_2w", "x": 1, "y": 4},
            {
                "macro": "wall_span", "x": 0, "y": 6, "w": 4,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c25_win_dutch_cross_2w", "x": 1, "y": 6},
            {
                "macro": "wall_span", "x": 0, "y": 8, "w": 4,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "c04_sign_smithy_1x1", "x": 0, "y": 8},
            {"part": "cavity_single_1x2", "x": 1, "y": 8},
            {"part": "tc_win_shop_awning_2w", "x": 2, "y": 8},

            # Plane 1E: Forward East 4w Hipped-Slate Weaver & Dyer House (x=9..12, y=1..9)
            *_hip_roof_span(9, 1, 4, "sl_roof_hip"),
            {"part": "c03_dormer_slate_oak_2x2", "x": 10, "y": 1},
            {
                "macro": "wall_span", "x": 9, "y": 4, "w": 4,
                "left": "nr_wall_plank2f_l",
                "mids": ["nr_wall_plank2f_mA", "nr_wall_plank2f_mB"],
                "right": "nr_wall_plank2f_r",
            },
            {"part": "wt_win_timber_lit_2w", "x": 10, "y": 4},
            {
                "macro": "wall_span", "x": 9, "y": 6, "w": 4,
                "left": "ci_wall_plaster2f_l",
                "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
                "right": "ci_wall_plaster2f_r",
            },
            {"part": "tc_win_ajar_laundry_2w", "x": 10, "y": 6},
            {
                "macro": "wall_span", "x": 9, "y": 8, "w": 4,
                "left": "ci_wall_plaster1f_l",
                "mids": ["ci_wall_plaster1f_mA", "ci_wall_plaster1f_mB"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "c39_sign_brass_plaque_1x1", "x": 9, "y": 8},
            {"part": "nr_win_narrow_shop_1w", "x": 10, "y": 8},
            {"part": "cavity_single_1x2", "x": 11, "y": 8},
            {"part": "c28_sign_crown_ledger_1x1", "x": 12, "y": 8},
        ],
        "doorEvents": [
            _single_oak_door(1, 8),
            _double_oak_door(5, 7),
            _single_oak_door(11, 8),
        ],
    })

    # =========================================================================
    # 18. `c64_corner_tavern_pawnshop_block` — 코너 선술집·전당포 뒷골목 복합블록 (11x10, 2 doors)
    # =========================================================================
    buildings.append({
        "id": "c64_corner_tavern_pawnshop_block",
        "name": "코너 선술집·전당포 뒷골목 복합블록",
        "enName": "Corner Tavern & Back-Alley Pawnshop Block",
        "description": "따스한 벽난로 불빛이 새어 나오는 6칸 대형 종박공 반목조 코너 선술집·여관 옆으로, 함석 연통과 쇠창살 창구·삼구 간판을 단 널빤지 평지붕 전당포가 낮게 물러선 서민가 2문 블록.",
        "cat": "town",
        "interior": ["tavern", "inn", "shop"],
        "tags": _tags(
            "코너선술집", "주점", "여관", "전당포", "뒷골목상가", "서민거리", "2문상가",
            "corner-tavern", "pawnshop", "inn", "back-alley", "mixed-block", "two-door",
        ),
        "width": 11,
        "height": 10,
        "stamps": [
            # Plane 2: Recessed East 5w Patched-Plank Flat-Roof Pawnshop (x=5..10 backing, visible x=6..10, y=1..8)
            *_flat_parapet_deck(5, 2, 6, 2, plank_slabs, west_parapet=False, east_parapet=True),
            {"part": "c37_chimney_stovepipe_1x2", "x": 9, "y": 1},
            {"part": "c37_roof_pigeon_wire_2x1", "x": 6, "y": 3},
            {
                "macro": "wall_span", "x": 5, "y": 5, "w": 6,
                "left": "mc_wall_stucco2f_mA",
                "mids": ["mc_wall_stucco2f_mB", "mc_wall_stucco2f_mA"],
                "right": "mc_wall_stucco2f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 5},
            {"part": "c37_win_mismatched_shutter_2w", "x": 7, "y": 5},
            {"part": "mc_win_arch_chapel_1w", "x": 9, "y": 5},
            {
                "macro": "wall_span", "x": 5, "y": 7, "w": 6,
                "left": "mc_wall_field1f_mA",
                "mids": ["mc_wall_field1f_mB", "mc_wall_field1f_mA"],
                "right": "mc_wall_field1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 7},
            {"part": "c37_sign_pawn_balls_1x1", "x": 6, "y": 7},
            {"part": "cavity_single_1x2", "x": 7, "y": 7},
            {"part": "c61_win_barred_counter_2w", "x": 8, "y": 7},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 10, "y": 7},
            *_paved_walk(5, 10, 9, 9),
            {"part": "c03_addon_keg_rack_2x1", "x": 9, "y": 9},

            # Plane 1: Forward West 6w Bell-Gable Half-Timber Corner Tavern (x=0..5, y=0..9)
            {"part": "eu_dutch_bell_gable_6w", "x": 0, "y": 0},
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 6,
                "left": "tc_wall_timber2f_l",
                "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
                "right": "tc_wall_timber2f_r",
            },
            {"part": "c03_win_warm_hearth_2w", "x": 1, "y": 5},
            {"part": "tc_win_leaded_tavern_2w", "x": 3, "y": 5},
            {
                "macro": "band_span", "x": 0, "y": 7, "w": 6,
                "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
            },
            {"part": "c46_addon_veranda_lights_3x1", "x": 1, "y": 7},
            {"part": "c46_sign_roast_hearth_1x1", "x": 5, "y": 7},
            {
                "macro": "wall_span", "x": 0, "y": 8, "w": 6,
                "left": "tc_wall_stone1f_l",
                "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
                "right": "tc_wall_stone1f_r",
            },
            {"part": "c03_sign_mug_1x1", "x": 0, "y": 8},
            {"part": "cavity_double_2x2", "x": 1, "y": 8},
            {"part": "tc_win_leaded_tavern_2w", "x": 3, "y": 8},
            {"part": "c03_sign_wine_cask_1x1", "x": 5, "y": 8},
        ],
        "doorEvents": [
            _double_oak_door(1, 8),
            _single_oak_door(7, 7),
        ],
    })

    # =========================================================================
    # 19. `c64_grand_market_square_arcade` — 중앙시장 광장 3문 그랜드 아케이드 블록 (14x10, 3 doors, featured GIF)
    # =========================================================================
    buildings.append({
        "id": "c64_grand_market_square_arcade",
        "name": "중앙시장 광장 3문 그랜드 아케이드 블록",
        "enName": "Grand Market-Square Arcade & Mixed Block",
        "description": "시계탑·시계 퇴창·에메랄드 골드 차양의 서측 길드 아케이드, 천창 빨래터가 놓인 동판 평지붕 중앙 식료품 회랑, 망사르드 지붕 동측 잡화 부티크가 맞물린 14×10 중앙광장 대표 3문 주상복합 블록.",
        "cat": "town",
        "interior": ["shop", "bakery", "inn", "house"],
        "tags": _tags(
            "중앙시장", "광장아케이드", "그랜드블록", "식료품점", "주상복합", "3문상가",
            "market-square", "grand-arcade", "civic-block", "mixed-use-row", "three-door",
        ),
        "width": 14,
        "height": 10,
        "stamps": [
            # Plane 2: Recessed Center 5w Copper-Flat Market Colonnade (x=4..10 backing, visible x=5..9, y=2..8)
            *_flat_parapet_deck(4, 2, 7, 2, copper_slabs, west_parapet=False, east_parapet=False),
            {"part": "c64_crown_skylight_laundry_3x2", "x": 6, "y": 2},
            {
                "macro": "wall_span", "x": 4, "y": 5, "w": 7,
                "left": "bg_wall_brick2f_mA",
                "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
                "right": "bg_wall_brick2f_mA",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 5},
            {"part": "c25_win_spice_shutter_2w", "x": 6, "y": 5},
            {"part": "bg_win_merchant_1w", "x": 8, "y": 5},
            {
                "macro": "wall_span", "x": 4, "y": 7, "w": 7,
                "left": "bg_wall_slate1f_mA",
                "mids": ["bg_wall_slate1f_mB", "bg_wall_slate1f_mA"],
                "right": "bg_wall_slate1f_mA",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 9, "y": 6},
            {"part": "c39_arcade_stone_pier_1x2", "x": 5, "y": 7},
            {"part": "cavity_double_2x2", "x": 6, "y": 7},
            {"part": "nr_win_narrow_shop_1w", "x": 8, "y": 7},
            {"part": "c39_arcade_stone_pier_1x2", "x": 9, "y": 7},
            *_paved_walk(4, 10, 9, 9),
            {"part": "c02_addon_goods_crates_2x1", "x": 8, "y": 9},

            # Plane 1W: Forward West 5w 3F Clock-Bay Ashlar Guild & Bakery Arcade (x=0..4, y=0..9)
            *_flat_parapet_deck(0, 0, 5, 2, slate_slabs),
            {"part": "c19_roof_civic_clock_2x2", "x": 1, "y": 0},
            {"part": "c11_roof_chimney_flat_1x2", "x": 4, "y": 0},
            {
                "macro": "wall_span", "x": 0, "y": 3, "w": 5,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "tc2_win_guild_arch_2w", "x": 1, "y": 3},
            {"part": "tc2_win_guild_arch_1w", "x": 3, "y": 3},
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 5,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "c64_win_turret_clock_bay_2w", "x": 0, "y": 5},
            {"part": "sl_win_ashlar_lit_2w", "x": 2, "y": 5},
            {
                "macro": "band_span", "x": 0, "y": 7, "w": 5,
                "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r",
            },
            {"part": "c64_addon_awning_emerald_gold_3x1", "x": 1, "y": 7},
            {
                "macro": "wall_span", "x": 0, "y": 8, "w": 5,
                "left": "sl_wall_plinth_l",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_r",
            },
            {"part": "c39_arcade_stone_pier_1x2", "x": 0, "y": 8},
            {"part": "cavity_arch_2x2", "x": 1, "y": 8},
            {"part": "nr_win_narrow_shop_1w", "x": 3, "y": 8},
            {"part": "c39_arcade_stone_pier_1x2", "x": 4, "y": 8},

            # Plane 1E: Forward East 4w Mansard Grocer & Flats (x=10..13, y=1..9)
            *_mansard_crown(10, 1, 4, 1, stone_slabs),
            {"part": "c24_mansard_dormer_2x2", "x": 11, "y": 2},
            {
                "macro": "wall_span", "x": 10, "y": 5, "w": 4,
                "left": "rm_wall_marble2f_l",
                "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
                "right": "rm_wall_marble2f_r",
            },
            {"part": "c08_win_french_balcony_2w", "x": 11, "y": 5},
            {
                "macro": "band_span", "x": 10, "y": 7, "w": 4,
                "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
            },
            {"part": "c15_addon_bistro_awning_2x1", "x": 11, "y": 7},
            {
                "macro": "wall_span", "x": 10, "y": 8, "w": 4,
                "left": "rm_wall_rustic1f_l",
                "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
                "right": "rm_wall_rustic1f_r",
            },
            {"part": "c02_sign_grocer_1x1", "x": 10, "y": 8},
            {"part": "cavity_single_1x2", "x": 11, "y": 8},
            {"part": "nr_win_narrow_shop_1w", "x": 12, "y": 8},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 13, "y": 8},
        ],
        "doorEvents": [
            _arch_iron_door(1, 8),
            _double_oak_door(6, 7),
            _single_oak_door(11, 8),
        ],
    })

    # =========================================================================
    # 20. `c64_monumental_four_unit_street` — 15×10 4연속 도심 주상복합 대가 블록 (15x10, 3 doors)
    # =========================================================================
    buildings.append({
        "id": "c64_monumental_four_unit_street",
        "name": "15×10 4연속 도심 주상복합 대가 블록",
        "enName": "Monumental 15x10 Four-Unit City Street Block",
        "description": "네덜란드 종박공 적벽돌 서점, 사암 평지붕 아파트 현관동, 큐폴라·시계 퇴창과 열쇠문장 골목 아치를 품은 4층 중앙 탑동, 파리풍 망사르드 코너 비스트로까지 네 채의 건물이 교차 단차로 이어진 15×10 도심 대가(大街) 3문 랜드마크 블록.",
        "cat": "town",
        "interior": ["shop", "tavern", "library", "house"],
        "tags": _tags(
            "4연속블록", "15x10블록", "도심대가", "랜드마크상가", "골목아치", "시계탑", "3문상가",
            "four-unit-block", "city-street-block", "monumental-row", "urban-streetscape", "three-door",
        ),
        "width": 15,
        "height": 10,
        "stamps": [
            # Unit 2 (Recessed, x=4..7, y=2..8): 4w Sandstone 026 Flat-Roof Apartment Lobby (Door #2)
            *_flat_parapet_deck(3, 2, 6, 2, sand_slabs, west_parapet=False, east_parapet=False),
            {"part": "c39_crown_skylight_rail_3x1", "x": 4, "y": 3},
            {
                "macro": "wall_span", "x": 3, "y": 5, "w": 6,
                "left": "sl_wall_ashlar_mA",
                "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
                "right": "sl_wall_ashlar_mA",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 5},
            {"part": "c08_win_french_balcony_2w", "x": 5, "y": 5},
            {
                "macro": "wall_span", "x": 3, "y": 7, "w": 6,
                "left": "sl_wall_plinth_m",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_m",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
            {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 6},
            {"part": "c39_sign_brass_plaque_1x1", "x": 4, "y": 7},
            {"part": "c64_recessed_apt_cavity_2x2", "x": 5, "y": 7},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 7, "y": 7},
            *_paved_walk(3, 8, 9, 9),
            {"part": "c44_addon_stoop_stairs_2x1", "x": 5, "y": 9},

            # Unit 4 (Recessed, x=11..14, y=1..8): 4w Parisian Mansard Corner Bistro (Door #3)
            *_mansard_crown(10, 1, 5, 1, slate_slabs, west_parapet=False, left_cap=False),
            {"part": "c51_dormer_copper_bullseye_2x2", "x": 12, "y": 2},
            {
                "macro": "wall_span", "x": 10, "y": 5, "w": 5,
                "left": "ci_wall_plaster2f_mA",
                "mids": ["ci_wall_plaster2f_mB", "ci_wall_plaster2f_mA"],
                "right": "ci_wall_plaster2f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 11, "y": 5},
            {"part": "ci_win_green_flowerbox_2w", "x": 12, "y": 5},
            {
                "macro": "wall_span", "x": 10, "y": 7, "w": 5,
                "left": "ci_wall_plaster1f_mA",
                "mids": ["ci_wall_plaster1f_mB", "ci_wall_plaster1f_mA"],
                "right": "ci_wall_plaster1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 11, "y": 7},
            {"part": "cavity_double_2x2", "x": 11, "y": 7},
            {"part": "nr_win_narrow_shop_1w", "x": 13, "y": 7},
            {"part": "c51_addon_parisian_lamp_1x2", "x": 14, "y": 7},
            *_paved_walk(10, 14, 9, 9),
            {"part": "c64_addon_bollard_postbox_2x1", "x": 13, "y": 9},

            # Unit 1 (Forward, x=0..3, y=0..9): 4w Dutch Bell-Gable Brick Bookshop (Door #1)
            {"part": "c01_chimney_brick_cottage_1x2", "x": 0, "y": 0},
            *_hip_roof_span(0, 1, 4, "bg_roof"),
            {"part": "c25_dutch_bell_gable_4x3", "x": 0, "y": 1},
            {
                "macro": "wall_span", "x": 0, "y": 4, "w": 4,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c52_win_green_sash_2w", "x": 1, "y": 4},
            {
                "macro": "wall_span", "x": 0, "y": 6, "w": 4,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "tc_win_oriel_bay_2w", "x": 1, "y": 6},
            {
                "macro": "wall_span", "x": 0, "y": 8, "w": 4,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "c02_sign_bookshop_1x1", "x": 0, "y": 8},
            {"part": "cavity_single_1x2", "x": 1, "y": 8},
            {"part": "c02_win_book_display_2w", "x": 2, "y": 8},

            # Unit 3 (Forward, x=8..10, y=0..9): 3w 4F Copper-Beacon Tower & Key-Medallion Alley Bridge
            *_flat_parapet_deck(8, 0, 3, 2, copper_slabs),
            {"part": "c48_cupola_marine_beacon_2x2", "x": 8, "y": 0},
            {
                "macro": "wall_span", "x": 8, "y": 3, "w": 3,
                "left": "rm_wall_marble2f_l",
                "mids": ["rm_wall_marble2f_mA"],
                "right": "rm_wall_marble2f_r",
            },
            {"part": "sl_win_balustrade_1w", "x": 9, "y": 3},
            {
                "macro": "wall_span", "x": 8, "y": 5, "w": 3,
                "left": "rm_wall_marble2f_l",
                "mids": ["rm_wall_marble2f_mB"],
                "right": "rm_wall_marble2f_r",
            },
            {"part": "c64_win_turret_clock_bay_2w", "x": 8, "y": 5},
            {
                "macro": "band_span", "x": 8, "y": 7, "w": 3,
                "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
            },
            {
                "macro": "wall_span", "x": 8, "y": 8, "w": 3,
                "left": "rm_wall_rustic1f_l",
                "mids": ["rm_wall_rustic1f_mA"],
                "right": "rm_wall_rustic1f_r",
            },
            {"part": "c64_arcade_alley_medallion_2x2", "x": 8, "y": 8},
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 10, "y": 8},
        ],
        "doorEvents": [
            _single_oak_door(1, 8),
            _arch_iron_door(5, 7, cavity="c64_recessed_apt_cavity_2x2"),
            _double_oak_door(11, 7),
        ],
    })

    # Strict pre-compilation contract validation across all 20 recipes
    assert len(buildings) == 20, f"Expected 20 buildings, got {len(buildings)}"
    seen_ids: set[str] = set()
    for b in buildings:
        bid = b["id"]
        assert bid.startswith("c64_") and bid not in seen_ids, f"Duplicate or invalid id: {bid}"
        seen_ids.add(bid)
        assert b["cat"] == "town", f"{bid}: cat must be 'town'"
        bad_int = set(b["interior"]) - CANONICAL_INTERIORS
        assert not bad_int, f"{bid}: non-canonical interiors {bad_int}"
        assert len(b["doorEvents"]) >= 1, f"{bid}: missing doorEvents"

    return buildings


def _audit_zero_defects(buildings: list[dict[str, Any]], lib: UnifiedPartLibrary) -> None:
    """Anti-Prosecutor pixel & reachability audit across all 20 rendered buildings:
    - Zero trapped interior transparent pinholes
    - Zero bottom-row transparent slits
    - Zero overhanging columns floating over empty air
    - Every doorway cleanly grounded (`dy+1 == th-1` or paved south walk down to `th-1`)
    """
    atlas = LayeredTileAtlas()
    for b in buildings:
        res = lib.compile_building(b, atlas, render_images=True)
        arr = np.asarray(res["closedImage"])
        alpha = arr[:, :, 3] > 0
        h, w = alpha.shape
        tw, th = int(b["width"]), int(b["height"])

        # 1. Flood-fill exterior sky from image borders -> zero trapped pinholes
        visited = np.zeros_like(alpha, dtype=bool)
        q: deque[tuple[int, int]] = deque()
        for x in range(w):
            for y in (0, h - 1):
                if not alpha[y, x] and not visited[y, x]:
                    visited[y, x] = True
                    q.append((y, x))
        for y in range(h):
            for x in (0, w - 1):
                if not alpha[y, x] and not visited[y, x]:
                    visited[y, x] = True
                    q.append((y, x))
        while q:
            cy, cx = q.popleft()
            for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < h and 0 <= nx < w and not alpha[ny, nx] and not visited[ny, nx]:
                    visited[ny, nx] = True
                    q.append((ny, nx))

        trapped_holes = int((~alpha & ~visited).sum())
        assert trapped_holes == 0, f"{b['id']}: found {trapped_holes} trapped transparent pinhole pixels!"

        # 2. Check bottom baseline row for zero transparent slits
        bot_row = alpha[h - 1, :]
        xs = np.where(bot_row)[0]
        assert len(xs) > 0, f"{b['id']}: empty bottom row!"
        bot_gaps = np.where(~bot_row[int(xs[0]) : int(xs[-1]) + 1])[0]
        assert len(bot_gaps) == 0, f"{b['id']}: bottom-row transparent slit pixels detected: {len(bot_gaps)}"

        # 3. Every tile column `tx` must connect solidly to ground at `ty = th - 1`
        for tx in range(tw):
            sub_bot = alpha[(th - 1) * 16 : th * 16, tx * 16 : (tx + 1) * 16]
            if 0 < tx < tw - 1:
                assert bool(sub_bot.all()), f"{b['id']}: interior column tx={tx} is not 100% grounded!"
            else:
                assert int(sub_bot.sum()) >= 220, f"{b['id']}: outer column tx={tx} is floating!"

        # 4. Every door must neither float nor be blocked from south
        for d in b["doorEvents"]:
            dx, dy, dw, dh = int(d["x"]), int(d["y"]), int(d["w"]), int(d["h"])
            assert dy + dh <= th, f"{b['id']}: door out of bounds {d}"
            for sy in range(dy + dh, th):
                for sx in range(dx, dx + dw):
                    cell_alpha = alpha[sy * 16 : (sy + 1) * 16, sx * 16 : (sx + 1) * 16]
                    assert bool(cell_alpha.all()), (
                        f"{b['id']}: floating doorway or missing south paved walk at ({sx},{sy})"
                    )


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)

    saved_parts = author_c64_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_20_corner_mixed_blocks()
    _audit_zero_defects(buildings, lib)

    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=18,  # #19 Grand Market-Square 3-Door Arcade Block!
    )
    summary_lines = [
        f"{i+1:02d}. {b['id']} ({b['width']}x{b['height']}, doors={len(b['doorEvents'])}, tier={b['tier']}, diff={b['pixelDiff']})"
        for i, b in enumerate(pack_doc["buildings"])
    ]
    print(
        f"[{PACK_SLUG}] OK: new_parts={len(saved_parts)}, "
        f"types={pack_doc['typesCount']}, unique2LayerTiles={pack_doc['unique2LayerTiles']}, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}\n  "
        + "\n  ".join(summary_lines)
    )


if __name__ == "__main__":
    main()
