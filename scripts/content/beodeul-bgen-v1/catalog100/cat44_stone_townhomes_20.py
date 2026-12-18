#!/usr/bin/env python3
"""Category 44 (`cat44_stone_townhomes_20` — 도심 석조·적벽돌 타운하우스 & 단차 가족주택 20종) Builder.

Authors 6 crisp 16px signature urban townhouse parts (`c44_*`, strictly locked to the
91-color `beodeul-city.json` palette with `pv=0`, `av=0`, `#000000=0px`, and non-opaque
overlay sub-cells) and assembles 20 genuinely diverse Urban Stone & Brick Townhomes,
Tall Narrow Residences & Stepped Family Houses obeying `building-gen-v2` SD1–SD5:

 1. `c44_skinny_brick_townhouse`      — 협소 적벽돌 3층 타운하우스 (4x10)
 2. `c44_limestone_stoop_house`       — 석회암 현관계단 3층 주택 (5x10)
 3. `c44_slate_flatroof_townhouse`    — 청석 평지붕 단차 타운하우스 (5x9)
 4. `c44_corner_bay_residence`        — 코너 퇴창 도시 저택 (6x10)
 5. `c44_brick_timber_family_house`   — 적벽돌·반목조 가족 주택 (7x8)
 6. `c44_stepped_stone_flatroof_home` — 단차 석조 평지붕 주택 (8x8)
 7. `c44_courtyard_entry_townhome`    — 아치정원문 중정 타운홈 (8x9)
 8. `c44_twin_door_duplex`            — 트윈도어 맞벽 듀플렉스 (9x8, 2 doors)
 9. `c44_lawyers_limestone_house`     — 법률가의 석회암 타운하우스 (9x9)
10. `c44_brick_terrace_laundry_home`  — 적벽돌 옥상빨래 테라스 주택 (9x8)
11. `c44_doctors_clinic_townhouse`    — 의사의 석조 타운하우스·진료동 (10x8)
12. `c44_ashlar_corner_mansionette`   — 다듬돌 코너 소저택 (10x9)
13. `c44_twin_chimney_merchant_home`  — 쌍굴뚝 상인 벽돌 저택 (10x9)
14. `c44_semidetached_stone_pair`     — 맞벽 반독립 석조 2세대 주택 (11x8, 2 doors)
15. `c44_conservatory_wing_townhouse` — 유리온실 익랑 석조 타운하우스 (11x9)
16. `c44_ucourt_brick_villa`          — U자 중정 적벽돌 가족 빌라 (11x9)
17. `c44_double_balcony_limestone`    — 더블발코니 석회암 저택 (12x9, featured GIF)
18. `c44_compact_slate_eave_cottage`  — 소형 청석처마 코티지 타운하우스 (6x8)
19. `c44_ivy_scholars_townhouse`      — 담쟁이 학자의 석조 타운하우스 (7x9)
20. `c44_grand_corner_estate`         — 그랜드 도심 코너 석조 타운하우스 대저택 (12x10)
"""
from __future__ import annotations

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

PACK_SLUG = "cat44_stone_townhomes_20"
PACK_TITLE = "도심 석조·적벽돌 타운하우스 & 단차 가족주택 20종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

CANONICAL_INTERIORS = frozenset({
    "house",
    "study",
    "library",
    "waiting_room",
    "shop",
    "storeroom",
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
S_TAUPE = pal_color("#8d8c84")
S_SHD = pal_color("#929391")
S_MD = pal_color("#a8aaa7")
S_LT = pal_color("#c4c6c3")
S_LIME = pal_color("#d9d2be")
S_CREAM = pal_color("#dee0dd")
S_WHITE = pal_color("#f7fdff")

# Sunlit Plaster / Sandstone / Cream Limestone Ramp
P0 = pal_color("#867972")
P1 = pal_color("#9a8c81")
P2 = pal_color("#ad9d94")
P3 = pal_color("#c8b5a8")
P4 = pal_color("#e5d4c3")
P5 = pal_color("#ebd5c5")
P6 = pal_color("#f4ddcc")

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

# Brick / Terracotta / Crimson Flower Accents
R0 = pal_color("#341826")
R1 = pal_color("#502120")
R2 = pal_color("#6b2c2b")
R3 = pal_color("#7f3433")
R4 = pal_color("#923b3a")
R5 = pal_color("#a40100")
TC_CLAY = pal_color("#b85530")
TC_HI = pal_color("#c87937")

# Blue Slate / Evening Glass / Verdigris Copper
B0 = pal_color("#071528")
B1 = pal_color("#201e45")
B2 = pal_color("#212d42")
B3 = pal_color("#2e2b66")
B4 = pal_color("#524cb1")
B5 = pal_color("#cbc6e5")
TEAL_DK = pal_color("#374243")
TEAL_HI = pal_color("#3fa2ae")

# Botanical Greens
G0 = pal_color("#3f723e")
G1 = pal_color("#618c3b")
G2 = pal_color("#729c44")
G3 = pal_color("#84ab52")
G4 = pal_color("#8bb14e")

COMMON_TOWNHOME_TAGS = [
    "버들항",
    "타운하우스",
    "도심주택",
    "석조주택",
    "적벽돌주택",
    "민가",
    "주택",
    "살림집",
    "단차",
    "평지붕",
    "beodeul",
    "townhouse",
    "townhome",
    "urban-house",
    "stone-house",
    "brick-house",
    "residential",
    "stepped-roof",
]


def _th_tags(*extra: str) -> list[str]:
    return list(dict.fromkeys([*COMMON_TOWNHOME_TAGS, *extra]))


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
# PART A — AUTHOR 6 SIGNATURE `c44_*` URBAN TOWNHOUSE PARTS
# =============================================================================


def _build_addon_fanlight_transom_2x1() -> Image.Image:
    """`2x1` (`32x16`) Georgian/Victorian semi-circular leaded-glass radial fanlight
    townhouse door transom framed by carved limestone voussoirs & keystone (`prop_addon`).
    """
    cv = OverlayCanvas(2, 1)

    # Outer semi-elliptical carved limestone arch (`y=2..13, x=2..29`)
    arch_outer = {
        2: (11, 20),
        3: (8, 23),
        4: (6, 25),
        5: (4, 27),
        6: (3, 28),
        7: (3, 28),
        8: (2, 29),
        9: (2, 29),
        10: (2, 29),
        11: (2, 29),
        12: (2, 29),
    }
    arch_inner = {
        5: (11, 20),
        6: (9, 22),
        7: (7, 24),
        8: (6, 25),
        9: (5, 26),
        10: (5, 26),
        11: (5, 26),
    }
    for y, (xo0, xo1) in arch_outer.items():
        xi0, xi1 = arch_inner.get(y, (99, -1))
        for x in range(xo0, xo1 + 1):
            if xi0 <= x <= xi1:
                # Radial leaded-glass fanlight interior centered at (15.5, 11.5)
                dx = x - 15.5
                dy = 11.5 - y
                dist2 = dx * dx + dy * dy
                # Central half-sunburst brass hub + 5 radial wrought-iron glazing spokes
                spoke = (
                    abs(dx) < 0.7
                    or abs(dx - dy * 1.15) < 0.65
                    or abs(dx + dy * 1.15) < 0.65
                    or abs(dx - dy * 2.4) < 0.65
                    or abs(dx + dy * 2.4) < 0.65
                )
                if dist2 <= 5.5:
                    c = S_WHITE if y >= 10 and abs(dx) < 1.2 else GLD3
                elif spoke:
                    c = I1
                elif y <= 7 and (x + y) % 4 == 0:
                    c = S_WHITE
                elif abs(dx) > 6.5 and y <= 9:
                    c = B4 if x < 16 else B3
                else:
                    c = GLD2 if y >= 9 else GLD3
            elif y <= 4 and 14 <= x <= 17:
                # Projecting carved limestone keystone
                c = S_WHITE if x <= 15 else S_LIME
            elif x <= xo0 + 1 or y == 2:
                c = S_WHITE if x < 18 else S_CREAM
            elif x == xo1:
                c = I1
            elif (x + y) % 4 == 0:
                c = P2  # radial voussoir mortar joints
            else:
                c = P6 if x < 16 else S_LIME
            cv.px(x, y, c)

    # Raised keystone cap at `y=1, x=14..17`
    cv.hline(14, 17, 1, S_WHITE)
    cv.px(17, 1, P3)

    # Molded limestone transom lintel bar (`y=12..14, x=2..29`) + crisp drip shadow (`y=15`)
    cv.hline(2, 29, 12, S_WHITE)
    cv.hline(18, 29, 12, S_CREAM)
    cv.hline(2, 29, 13, S_LIME)
    cv.hline(2, 29, 14, P1)
    cv.hline(3, 29, 15, SHD_WARM)

    return cv.to_overlay_image("c44_addon_fanlight_transom_2x1")


def _build_addon_stoop_stairs_2x1() -> Image.Image:
    """`2x1` (`32x16`) Crisp 3-tread dressed pale-limestone townhouse stoop staircase
    with scrolled wrought-iron cheek rails & brass ball finials (`prop_addon`).
    """
    cv = OverlayCanvas(2, 1)

    # 3 stepped 3/4 limestone treads widening gently toward street (`y=1..13`)
    treads = [
        (1, 4, 5, 26),   # Upper landing lip right against doorway threshold
        (5, 8, 4, 27),   # Middle tread
        (9, 12, 3, 28),  # Lower street tread
    ]
    for y0, y1, xl, xr in treads:
        # Sunlit top tread nosing
        cv.hline(xl, xr, y0, S_WHITE)
        cv.hline(xl + (xr - xl) // 2 + 2, xr, y0, S_CREAM)
        # Limestone tread deck
        cv.hline(xl, xr, y0 + 1, P6)
        cv.hline(xl, xr, y0 + 2, S_LIME)
        # Shaded riser face + mortar joints
        cv.hline(xl, xr, y1, P1)
        for jx in (10, 16, 22):
            cv.px(jx, y0 + 1, P3)
            cv.px(jx, y0 + 2, P2)

    # Crisp 3/4 ground contact shadow & east drop shadow (`y=13..14`)
    cv.hline(3, 29, 13, I0)
    cv.hline(5, 29, 14, I1)

    # Left & Right Wrought-Iron Stoop Balustrades + Newel Posts with Brass Finials
    for side_x, is_left in ((4, True), (27, False)):
        # Stepped diagonal handrail descending from `y=1` to `y=9`
        for step in range(9):
            ry = 1 + step
            rx = (side_x - step // 4) if is_left else (side_x + step // 4)
            cv.px(rx, ry, I3 if is_left else I1)
            cv.px(rx + (1 if is_left else -1), ry, I0)
        # Vertical iron balusters into cheek blocks
        for by in (3, 6):
            bx = side_x if is_left else side_x
            cv.vline(bx, by, by + 3, I1)
        # Bottom street newel post (`y=7..12`) + burnished brass ball finial (`y=5..6`)
        nx = 3 if is_left else 28
        cv.vline(nx, 7, 12, I0)
        cv.vline(nx + (1 if is_left else -1), 8, 12, I2)
        cv.px(nx, 5, GLD3)
        cv.px(nx, 6, GLD2)

    return cv.to_overlay_image("c44_addon_stoop_stairs_2x1")


def _build_win_iron_bay_planter_2w() -> Image.Image:
    """`2x2` (`32x32`) Projecting 3-facet urban limestone & wrought-iron bowed bay window
    with copper hood, warm-lit leaded panes & lush wrought-iron planter basket (`window`).
    """
    cv = OverlayCanvas(2, 2)

    # 1. Sloped Verdigris-Copper & Zinc 3-Facet Bay Roof Hood (`x=3..28, y=2..6`)
    hood_rows = {
        2: (7, 24),
        3: (5, 26),
        4: (4, 27),
        5: (3, 28),
    }
    for y, (xl, xr) in hood_rows.items():
        for x in range(xl, xr + 1):
            if y == 2:
                c = GLD3 if x < 18 else GLD1
            elif x <= xl + 1:
                c = S_WHITE if y == 3 else TEAL_HI
            elif x >= xr - 1:
                c = I0
            elif x in (9, 22):
                c = S_CREAM if x == 9 else I2  # 3-facet hip ribs
            elif (x + y) % 4 == 0:
                c = TEAL_DK
            else:
                c = TEAL_HI if x < 19 else I5
            cv.px(x, y, c)
    # Molded limestone bay cornice (`y=6..7, x=3..28`)
    cv.hline(3, 28, 6, S_WHITE)
    cv.hline(19, 28, 6, S_CREAM)
    cv.hline(3, 28, 7, I1)

    # 2. Three-Facet Mullioned Bay Window Body (`x=4..27, y=8..21`)
    cv.rect(4, 8, 27, 21, W1)
    # Limestone & iron corner/facet mullions (`x=4, 9, 22, 27`)
    cv.vline(4, 8, 21, S_WHITE)
    cv.vline(5, 8, 21, P5)
    cv.vline(9, 8, 21, S_LIME)
    cv.vline(10, 8, 21, I1)
    cv.vline(21, 8, 21, P3)
    cv.vline(22, 8, 21, I1)
    cv.vline(26, 8, 21, P1)
    cv.vline(27, 8, 21, I0)
    # East wall cast shadow of projecting bay (`x=28..29, y=7..27`)
    cv.vline(28, 7, 27, SHD_WARM)
    cv.vline(29, 9, 26, DK_UMBER)

    # Left angled facet pane (`x=6..8, y=9..20`): cool sky glint top + warm amber bottom
    cv.rect(6, 9, 8, 13, B4)
    cv.px(6, 9, S_WHITE)
    cv.hline(6, 8, 14, P5)
    cv.rect(6, 15, 8, 20, GLD2)
    cv.vline(6, 15, 19, GLD3)

    # Center wide front sash (`x=11..20, y=9..20`): twin warm-lit drawing-room casements
    cv.rect(11, 9, 20, 13, B2)
    cv.px(12, 10, S_WHITE)
    cv.px(13, 11, B5)
    cv.px(17, 10, B5)
    cv.hline(11, 20, 14, S_WHITE)
    cv.rect(11, 15, 20, 20, GLD2)
    cv.rect(12, 16, 19, 19, GLD3)
    cv.vline(15, 9, 20, W2)
    cv.vline(16, 9, 20, P5)

    # Right shaded angled facet pane (`x=23..25, y=9..20`)
    cv.rect(23, 9, 25, 13, B1)
    cv.hline(23, 25, 14, P2)
    cv.rect(23, 15, 25, 20, GLD0)
    cv.vline(23, 15, 19, GLD2)

    # 3. Wrought-Iron Basket Planter & Lush Cascading Flowers (`x=3..28, y=20..28`)
    # Lush emerald boxwood, ivy & crimson/gold geraniums (`y=19..23`)
    for fx in range(5, 27):
        cv.px(fx, 20, G3 if fx % 2 == 0 else G1)
        cv.px(fx, 21, G2 if (fx + 1) % 3 != 0 else G0)
    for bx, col in ((6, R5), (9, GLD2), (12, R5), (15, S_WHITE), (18, GLD2), (21, R5), (24, GLD3)):
        cv.px(bx, 19, col)
        cv.px(bx + 1, 20, G4)
    # Wrought-iron scroll basket cage (`y=22..25`)
    cv.hline(3, 28, 22, I0)
    cv.hline(4, 27, 23, I3)
    for rx in range(4, 28, 2):
        cv.vline(rx, 22, 25, I0 if rx % 4 == 0 else I2)
        if rx + 1 < 27:
            cv.px(rx + 1, 24, TC_CLAY)  # terracotta liner peeking behind iron bars
    cv.hline(4, 27, 25, I0)

    # Carved limestone corbel Apron under bay (`x=5..26, y=26..28`)
    cv.hline(5, 26, 26, S_LIME)
    cv.hline(6, 25, 27, P1)
    for cx in (7, 15, 23):
        cv.px(cx, 27, S_WHITE)
        cv.px(cx, 28, I1)
        cv.px(cx + 1, 28, SHD_WARM)

    return cv.to_overlay_image("c44_win_iron_bay_planter_2w")


def _build_crown_slate_dormer_2x2() -> Image.Image:
    """`2x2` (`32x32`) Crisp 3/4 top-down blue-slate rooftop dormer cap with copper finial,
    limestone cheek moldings & twin diamond-leaded lit attic casements (`crown`).
    """
    cv = OverlayCanvas(2, 2)

    # 1. Copper Ridge Finial (`x=15..16, y=1..4`)
    cv.px(15, 1, S_WHITE)
    cv.px(16, 1, GLD2)
    cv.px(15, 2, TEAL_HI)
    cv.px(16, 2, TEAL_DK)
    cv.rect(14, 3, 17, 4, GLD3)

    # 2. True 3/4 Top-Down Pitched Blue-Slate Dormer Roof Cap (`y=4..13, x=4..27`)
    for y in range(4, 14):
        inset = max(0, (12 - y) * 7 // 8)  # gentle 3/4 bevel from x=11..20 down to x=4..27
        xl, xr = 4 + inset, 27 - inset
        for x in range(xl, xr + 1):
            if y == 4:
                c = S_WHITE if x < 17 else S_LT  # horizontal ridge flashing!
            elif x == xl:
                c = S_WHITE
            elif x == xl + 1:
                c = S_CREAM if y < 10 else P5
            elif x == xr:
                c = B0
            elif x == xr - 1:
                c = I1
            elif y == 13:
                c = S_WHITE if x < 18 else S_LT  # projecting dormer eave trim
            else:
                # Staggered blue-slate dormer roof courses
                course = (y - 5) // 3
                joint = ((x + course * 3) % 5 == 0)
                if x < 16:
                    c = B2 if joint else (I5 if (x + y) % 4 == 0 else B3)
                else:
                    c = B0 if joint else B2
            cv.px(x, y, c)
        if xr + 1 < 31 and y >= 7:
            cv.px(xr + 1, y + 1, B0)

    # 3. Dressed Limestone Dormer Cheeks & Twin Lit Attic Casements (`x=6..25, y=14..26`)
    cv.hline(5, 26, 14, I0)
    cv.rect(6, 15, 25, 26, W1)
    # Left sunlit limestone pilaster (`x=6..8`) & right shaded cheek (`x=23..26`)
    cv.vline(6, 15, 26, S_WHITE)
    cv.vline(7, 15, 26, P6)
    cv.vline(8, 15, 26, P2)
    cv.vline(23, 15, 26, S_LIME)
    cv.vline(24, 15, 26, P1)
    cv.vline(25, 15, 26, I1)
    cv.vline(26, 15, 27, B0)
    cv.vline(27, 17, 27, B0)

    # Central stone mullion (`x=15..16`)
    cv.vline(15, 15, 26, P6)
    cv.vline(16, 15, 26, W2)

    # Left (`x=9..14`) & Right (`x=17..22`) warm amber attic panes (`y=16..24`)
    for px0, px1 in ((9, 14), (17, 22)):
        cv.rect(px0, 16, px1, 24, GLD2)
        cv.hline(px0, px1, 16, GLD1)
        cv.rect(px0 + 1, 18, px1 - 1, 23, GLD3)
        cv.px(px0, 17, S_WHITE)
        cv.hline(px0, px1, 20, W2)

    # Projecting Lead-Flashed Limestone Dormer Sill (`x=5..26, y=26..28`)
    cv.hline(5, 26, 26, S_WHITE)
    cv.hline(5, 26, 27, S_MD)
    cv.hline(6, 27, 28, B0)

    return cv.to_overlay_image("c44_crown_slate_dormer_2x2")


def _build_addon_pilaster_quoin_1x2() -> Image.Image:
    """`1x2` (`16x32`) Alternating long-and-short rusticated pale-limestone corner
    pilaster quoins (`x=2..13` opaque, `x=0..1` & `x=14..15` transparent — `prop_addon`).
    """
    cv = OverlayCanvas(1, 2)

    # 8 alternating long (`x=2..13`) and short (`x=2..10`) rusticated limestone quoin blocks (4px tall each)
    for blk in range(8):
        y0 = blk * 4
        y1 = y0 + 3
        is_long = (blk % 2 == 0)
        xl = 2
        xr = 12 if is_long else 9

        # Sunlit top & west chamfer bevels
        cv.rect(xl, y0, xr, y1, P6 if is_long else S_LIME)
        cv.hline(xl, xr, y0, S_WHITE)
        cv.vline(xl, y0, y1, S_WHITE)
        cv.vline(xl + 1, y0 + 1, y1 - 1, P6)
        # Subtle limestone grain & east block chamfer
        cv.vline(xr - 1, y0 + 1, y1, P2)
        cv.vline(xr, y0, y1, I2)
        cv.hline(xl, xr, y1, P1)
        # Crisp 1px east cast shadow onto brick/ashlar wall (`xr + 1`, max `x=13`)
        cv.vline(xr + 1, y0 + 1, y1, SHD_WARM)

    return cv.to_overlay_image("c44_addon_pilaster_quoin_1x2")


def _build_arcade_garden_gate_2x2() -> Image.Image:
    """`2x2` (`32x32`) Recessed rusticated-limestone garden gate with wrought-iron spear
    archway, glowing post lantern & lush pocket courtyard garden glimpse (`arcade_bay`).
    """
    cv = OverlayCanvas(2, 2)

    # Keep `x=0, 31` transparent at top/bottom rows so all 4 sub-cells remain strict overlays!
    # 1. Left (`x=1..6`) & Right (`x=25..30`) Rusticated Limestone Gate Piers (`y=4..30`)
    for px0, px1, is_left in ((1, 6, True), (25, 30, False)):
        # Molded pyramidal pier cap (`y=4..6`)
        cv.hline(px0 + 1, px1 - 1, 4, S_WHITE)
        cv.hline(px0, px1, 5, P6 if is_left else S_LIME)
        cv.hline(px0, px1, 6, I1)
        for y in range(7, 31):
            for x in range(px0, px1 + 1):
                if x == px0:
                    c = S_WHITE if is_left else I2
                elif x == px1:
                    c = I0
                elif (y - 7) % 5 == 0:
                    c = P2  # rusticated stone course joint
                else:
                    c = P6 if (is_left and x <= px0 + 3) else S_LIME
                cv.px(x, y, c)
        cv.hline(px0, px1, 31, I0)

    # Warm Brass Post Lantern perched atop Left Gate Pier (`x=2..5, y=0..4`)
    cv.hline(2, 5, 1, TEAL_DK)
    cv.rect(2, 2, 5, 3, GLD2)
    cv.rect(3, 2, 4, 3, S_WHITE)
    cv.hline(2, 5, 4, W2)

    # 2. Recessed Pocket Courtyard Background (`x=7..24, y=8..30`)
    for y in range(8, 31):
        for x in range(7, 25):
            if y <= 14:
                # Cascading garden ivy & sunlit courtyard garden wall
                if (x + y * 2) % 5 == 0 and y >= 10:
                    c = G4 if x < 16 else G2
                elif y <= 11:
                    c = G0 if (x + y) % 2 == 0 else G1
                else:
                    c = G2 if (x + y) % 3 != 0 else G0
            elif y <= 23:
                # Lush pocket garden shrubs, golden blossoms & shaded stone wall
                if (x in (9, 14, 19, 22)) and y in (16, 17):
                    c = GLD2 if x in (9, 19) else R5
                elif y <= 19:
                    c = G1 if (x + y) % 2 == 0 else G0
                else:
                    c = P2 if (x + y) % 4 != 0 else P0
            else:
                # Dappled cobblestone garden walk (`y=24..30`)
                cob = ((x + (y % 2) * 2) % 4 == 0)
                c = S_TAUPE if cob else (I4 if y < 28 else S_MD)
            cv.px(x, y, c)

    # 3. Ornate Wrought-Iron Arched Scroll Crest & Spear Gate Bars (`x=7..24, y=5..30`)
    arch_y = {
        7: 8, 8: 7, 9: 7, 10: 6, 11: 6, 12: 5, 13: 5, 14: 5,
        15: 5, 16: 5, 17: 5, 18: 5, 19: 5, 20: 6, 21: 6, 22: 7, 23: 7, 24: 8,
    }
    for x, ay in arch_y.items():
        cv.px(x, ay, I0)
        cv.px(x, ay + 1, I3)
    # Gilded iron overthrow monogram finial at gate crown (`x=15..16, y=3..4`)
    cv.px(15, 3, GLD3)
    cv.px(16, 3, GLD2)
    cv.hline(14, 17, 4, GLD1)

    # Horizontal iron lock rails (`y=11, 21, 29`) + vertical spear pickets every 3px
    cv.hline(7, 24, 11, I0)
    cv.hline(7, 24, 21, I0)
    cv.hline(7, 24, 29, I0)
    cv.hline(7, 24, 31, I1)
    for bx in (8, 11, 14, 17, 20, 23):
        cv.vline(bx, 10, 29, I0)
        cv.px(bx, 9, GLD2)  # gilded spearhead tip!
    # Central gate meeting stile & brass latch (`x=15..16`)
    cv.vline(15, 6, 30, I0)
    cv.px(16, 20, GLD3)
    cv.px(16, 21, GLD2)

    return cv.to_overlay_image("c44_arcade_garden_gate_2x2")


def author_c44_parts() -> list[Path]:
    """Generate and strictly verify all 6 `c44_*` urban stone & brick townhome parts."""
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders: list[tuple[str, Image.Image]] = [
        ("c44_addon_fanlight_transom_2x1.png", _build_addon_fanlight_transom_2x1()),
        ("c44_addon_stoop_stairs_2x1.png", _build_addon_stoop_stairs_2x1()),
        ("c44_win_iron_bay_planter_2w.png", _build_win_iron_bay_planter_2w()),
        ("c44_crown_slate_dormer_2x2.png", _build_crown_slate_dormer_2x2()),
        ("c44_addon_pilaster_quoin_1x2.png", _build_addon_pilaster_quoin_1x2()),
        ("c44_arcade_garden_gate_2x2.png", _build_arcade_garden_gate_2x2()),
    ]
    saved: list[Path] = []
    for fname, im in builders:
        saved.append(save_verified_part(im, PARTS_DIR / fname))
    return saved


# =============================================================================
# PART B — ASSEMBLE 20 URBAN STONE & BRICK TOWNHOMES (`cat: "town"`)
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
    """Stamp a stone/brick/marble-parapet flat-roof volume (`deck_rows >= 2` -> >=24px visible 3/4 deck!)."""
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
    """Flat-topped Mansard roof volume (`deck_rows >= 2` -> >=24px top deck + 32px Mansard slate slope)."""
    assert deck_rows >= 2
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


def _slate_eave_span(x0: int, y: int, w: int, *, right_cap: bool = True) -> list[dict[str, Any]]:
    end_mid = x0 + w - 1 if right_cap else x0 + w
    out = [
        {"part": "c11_slate_eave_mA" if (cx - x0) % 2 == 0 else "c11_slate_eave_mB", "x": cx, "y": y}
        for cx in range(x0, end_mid)
    ]
    if right_cap:
        out.append({"part": "c11_slate_eave_r", "x": x0 + w - 1, "y": y})
    return out


def _marble_eave_span(x0: int, y: int, w: int) -> list[dict[str, Any]]:
    return [{"part": "c20_marble_eave_1x1", "x": cx, "y": y} for cx in range(x0, x0 + w)]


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


def build_20_stone_townhomes() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    stone_slabs = ["c11_slab_stone_a", "c11_slab_stone_b"]
    slate_slabs = ["c11_slab_slate_a", "c11_slab_slate_b"]
    plaster_slabs = ["c13_slab_plaster_a", "c13_slab_plaster_b"]
    moss_slabs = ["c13_slab_moss_a", "c13_slab_moss_b"]
    copper_slabs = ["c12_roof_copper_flat_a", "c12_roof_copper_flat_b"]

    # =========================================================================
    # 01. `c44_skinny_brick_townhouse` — 협소 적벽돌 3층 타운하우스 (4x10)
    # Tall narrow 4x10 3-story Flemish red-brick urban rowhouse with Dutch
    # neck-gable, limestone corner pilaster quoins, iron bay planter & fanlight!
    # =========================================================================
    buildings.append({
        "id": "c44_skinny_brick_townhouse",
        "name": "협소 적벽돌 3층 타운하우스",
        "enName": "Skinny 3F Brick Townhouse",
        "description": "비좁은 도심 필지에 수직으로 곧게 솟은 4x10 협소 적벽돌 3층 타운하우스. 암스테르담풍 넥게이블 박공과 모서리 석회암 코인석, 2층 연철 화분 퇴창이 세련된 가로 경관을 이룬다.",
        "cat": "town",
        "interior": ["house"],
        "tags": _th_tags(
            "협소주택", "좁은집", "적벽돌타운하우스", "3층주택", "넥게이블", "골목주택",
            "skinny-townhouse", "narrow-brick", "rowhouse", "3f", "dutch-gable",
        ),
        "width": 4,
        "height": 10,
        "stamps": [
            {"part": "bg_roof_l", "x": 0, "y": 0},
            {"part": "bg_roof_r", "x": 2, "y": 0},
            {"part": "c25_dutch_neck_gable_4x3", "x": 0, "y": 0},
            {"part": "c01_chimney_brick_cottage_1x2", "x": 3, "y": 0},
            # 3F Red-Brick Bedroom Floor (y=3..4)
            {
                "macro": "wall_span", "x": 0, "y": 3, "w": 4,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 0, "y": 3},
            {"part": "c25_win_dutch_cross_2w", "x": 1, "y": 3},
            # 2F Drawing Room with Wrought-Iron Bay Planter (y=5..6)
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 4,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 0, "y": 5},
            {"part": "c44_win_iron_bay_planter_2w", "x": 1, "y": 5},
            # Stone Belt Course + Arched Fanlight Transom (y=7)
            {
                "macro": "band_span", "x": 0, "y": 7, "w": 4,
                "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
            },
            {"part": "c44_addon_fanlight_transom_2x1", "x": 1, "y": 7},
            # 1F Dressed Slate Plinth & Arched Townhouse Door (y=8..9)
            {
                "macro": "wall_span", "x": 0, "y": 8, "w": 4,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "c39_sign_brass_plaque_1x1", "x": 0, "y": 8},
            {"part": "cavity_arch_2x2", "x": 1, "y": 8},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 3, "y": 8},
        ],
        "doorEvents": [_arch_iron_door(1, 8)],
    })

    # =========================================================================
    # 02. `c44_limestone_stoop_house` — 석회암 현관계단 3층 주택 (5x10)
    # Classic 5x10 pale-limestone urban brownstone-style stoop residence with
    # marble-coped slate flat roof, arched fanlight transom & stone stoop stairs!
    # =========================================================================
    buildings.append({
        "id": "c44_limestone_stoop_house",
        "name": "석회암 현관계단 3층 주택",
        "enName": "Limestone Stoop Townhouse",
        "description": "대리석 두겁돌 난간과 24px 청석 평지붕 상판, 부채살 채광창(팬라이트) 현관과 다듬돌 현관 계단(스툽)을 갖춘 품격 있는 5x10 석회암 타운하우스.",
        "cat": "town",
        "interior": ["house", "study"],
        "tags": _th_tags(
            "석회암주택", "현관계단", "스툽하우스", "브라운스톤", "팬라이트", "서재",
            "limestone-house", "stoop-house", "brownstone", "fanlight", "urban-residence",
        ),
        "width": 5,
        "height": 10,
        "stamps": [
            *_flat_parapet_deck(
                0, 0, 5, 2, slate_slabs,
                north_mid="c19_parapet_marble_n", south_mid="c19_parapet_marble_s",
            ),
            {"part": "dw_chimney_limestone_1x2", "x": 0, "y": 0},
            {"part": "c11_roof_skylight_2x1", "x": 2, "y": 1},
            *_marble_eave_span(0, 3, 5),
            # 2F Piano Nobile Limestone Facade (y=4..5)
            {
                "macro": "wall_span", "x": 0, "y": 4, "w": 5,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 0, "y": 4},
            {"part": "c08_win_french_balcony_2w", "x": 1, "y": 4},
            {"part": "sl_win_balustrade_1w", "x": 3, "y": 4},
            # Cornice Belt + Arched Fanlight Transom (y=6)
            {
                "macro": "band_span", "x": 0, "y": 6, "w": 5,
                "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r",
            },
            {"part": "c44_addon_fanlight_transom_2x1", "x": 1, "y": 6},
            # Raised 1F Limestone Plinth (y=7..8, baseline y=8)
            {
                "macro": "wall_span", "x": 0, "y": 7, "w": 5,
                "left": "sl_wall_plinth_l",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_r",
            },
            {"part": "c39_sign_brass_plaque_1x1", "x": 0, "y": 7},
            {"part": "cavity_double_2x2", "x": 1, "y": 7},
            {"part": "sl_win_balustrade_1w", "x": 3, "y": 7},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 4, "y": 7},
            # Street Sidewalk Apron + Projecting Limestone Stoop Stairs (y=9)
            *_paved_walk(0, 4, 9, 9),
            {"part": "c44_addon_stoop_stairs_2x1", "x": 1, "y": 9},
            {"part": "c05_addon_herb_planters_2x1", "x": 3, "y": 9},
        ],
        "doorEvents": [_double_oak_door(1, 7)],
    })

    # =========================================================================
    # 03. `c44_slate_flatroof_townhouse` — 청석 평지붕 단차 타운하우스 (5x9)
    # Stepped 5x9 slate & stone urban townhome (3w forward brick/slate block +
    # 2w recessed limestone wing with AO seam & sidewalk planter)!
    # =========================================================================
    buildings.append({
        "id": "c44_slate_flatroof_townhouse",
        "name": "청석 평지붕 단차 타운하우스",
        "enName": "Slate Flat-Roof Stepped Townhouse",
        "description": "전방 3칸 적벽돌·청석 주동과 북쪽으로 한 칸 물러선 우측 2칸 석회암 보조동이 또렷한 입체 단차를 이루는 5x9 청석 평지붕 타운하우스.",
        "cat": "town",
        "interior": ["house"],
        "tags": _th_tags(
            "청석평지붕", "단차타운하우스", "협소단차주택", "청석슬래브", "소형도심주택",
            "slate-flatroof", "stepped-townhouse", "compact-urban", "parapet-roof",
        ),
        "width": 5,
        "height": 9,
        "stamps": [
            # Recessed Right 2w Limestone Wing (x=2..4 backing, visible x=3..4, y=1..7, baseline y=7)
            *_flat_parapet_deck(2, 1, 3, 2, slate_slabs, west_parapet=False, east_parapet=True),
            {"part": "c11_roof_hatch_1x1", "x": 3, "y": 2},
            {
                "macro": "wall_span", "x": 2, "y": 4, "w": 3,
                "left": "sl_wall_ashlar_mA",
                "mids": ["sl_wall_ashlar_mB"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 4},
            {"part": "sl_win_balustrade_1w", "x": 3, "y": 4},
            {
                "macro": "wall_span", "x": 2, "y": 6, "w": 3,
                "left": "sl_wall_plinth_m",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 6},
            {"part": "sl_win_balustrade_1w", "x": 3, "y": 6},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 4, "y": 6},
            *_paved_walk(2, 4, 8, 8),
            {"part": "c01_addon_flowerbed_2x1", "x": 3, "y": 8},

            # Forward Left 3w Slate-Eave Brick & Stone Block (x=0..2, y=0..8, baseline y=8)
            *_flat_parapet_deck(0, 0, 3, 2, slate_slabs),
            {"part": "c11_roof_chimney_flat_1x2", "x": 0, "y": 0},
            *_slate_eave_span(0, 3, 3, right_cap=True),
            {
                "macro": "wall_span", "x": 0, "y": 4, "w": 3,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "bg_win_merchant_1w", "x": 1, "y": 4},
            {
                "macro": "band_span", "x": 0, "y": 6, "w": 3,
                "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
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
        ],
        "doorEvents": [_single_oak_door(1, 7)],
    })

    # =========================================================================
    # 04. `c44_corner_bay_residence` — 코너 퇴창 도시 저택 (6x10)
    # Stepped 6x10 urban corner residence with Mansard slate dormer crown,
    # wrought-iron bay window planter, fanlight arch & corner balcony wing!
    # =========================================================================
    buildings.append({
        "id": "c44_corner_bay_residence",
        "name": "코너 퇴창 도시 저택",
        "enName": "Corner Bay-Window Urban Residence",
        "description": "청석 도머를 올린 맨사드 전방 코너 본동에 연철 화분 돌출 퇴창을 달고, 우측으로 한 칸 물러선 동판 평지붕 코너 발코니 날개동을 맞물린 6x10 도시 코너 저택.",
        "cat": "town",
        "interior": ["house", "study"],
        "tags": _th_tags(
            "코너저택", "퇴창주택", "베이윈도우", "맨사드타운하우스", "코너발코니",
            "corner-residence", "bay-window", "mansard-home", "dormer", "balcony",
        ),
        "width": 6,
        "height": 10,
        "stamps": [
            # Recessed Right 2w Corner Balcony Wing (x=3..5 backing, visible x=4..5, y=2..8, baseline y=8)
            *_flat_parapet_deck(3, 2, 3, 2, copper_slabs, west_parapet=False, east_parapet=True),
            {"part": "dw_chimney_limestone_1x2", "x": 5, "y": 1},
            {
                "macro": "wall_span", "x": 3, "y": 5, "w": 3,
                "left": "sl_wall_ashlar_mA",
                "mids": ["sl_wall_ashlar_mB"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
            {"part": "c41_win_corner_balcony_2w", "x": 4, "y": 5},
            {
                "macro": "wall_span", "x": 3, "y": 7, "w": 3,
                "left": "sl_wall_plinth_m",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
            {"part": "sl_win_ashlar_lit_2w", "x": 4, "y": 7},
            *_paved_walk(3, 5, 9, 9),
            {"part": "c05_addon_herb_planters_2x1", "x": 4, "y": 9},

            # Forward Left 4w Mansard & Bay-Window Corner Tower (x=0..3, y=0..9, baseline y=9)
            *_mansard_crown(0, 0, 4, 2, slate_slabs),
            {"part": "c24_iron_cresting_2x1", "x": 1, "y": 0},
            {"part": "c44_crown_slate_dormer_2x2", "x": 1, "y": 3},
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 4,
                "left": "rm_wall_marble2f_l",
                "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
                "right": "rm_wall_marble2f_r",
            },
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 0, "y": 5},
            {"part": "c44_win_iron_bay_planter_2w", "x": 1, "y": 5},
            {
                "macro": "band_span", "x": 0, "y": 7, "w": 4,
                "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
            },
            {"part": "c44_addon_fanlight_transom_2x1", "x": 1, "y": 7},
            {
                "macro": "wall_span", "x": 0, "y": 8, "w": 4,
                "left": "rm_wall_rustic1f_l",
                "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
                "right": "rm_wall_rustic1f_r",
            },
            {"part": "c39_sign_brass_plaque_1x1", "x": 0, "y": 8},
            {"part": "cavity_arch_2x2", "x": 1, "y": 8},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 3, "y": 8},
        ],
        "doorEvents": [_arch_iron_door(1, 8)],
    })

    # =========================================================================
    # 05. `c44_brick_timber_family_house` — 적벽돌·반목조 가족 주택 (7x8)
    # Warm 7x8 pitched terracotta hip roof + half-timber 2F + red-brick 1F
    # family house with forward-projecting 4w 3D gabled brick entrance vestibule!
    # =========================================================================
    buildings.append({
        "id": "c44_brick_timber_family_house",
        "name": "적벽돌·반목조 가족 주택",
        "enName": "Brick & Half-Timber Family House",
        "description": "따뜻한 적벽돌 1층과 참나무 반목조 2층 본채 앞으로 입체 박공 현관 포치가 한 칸 전진한 7x8 가족 주택. 굴뚝 연기와 다락 도머, 화단이 어우러진 정감 어린 도심 살림집이다.",
        "cat": "town",
        "interior": ["house"],
        "tags": _th_tags(
            "반목조주택", "적벽돌가족집", "하프팀버", "박공현관", "2층살림집",
            "brick-timber", "half-timber-house", "family-home", "vestibule-house",
        ),
        "width": 7,
        "height": 8,
        "stamps": [
            # Recessed Right 3w Terracotta-Dormer Kitchen Wing (x=3..6 backing, visible x=4..6, y=1..6, baseline y=6)
            {"part": "tc_roof_hip_l", "x": 3, "y": 1},
            {"part": "tc_roof_hip_r", "x": 5, "y": 1},
            {"part": "ci_dormer_terracotta_2x2", "x": 4, "y": 1},
            {
                "macro": "band_span", "x": 3, "y": 4, "w": 4,
                "left": "tc_band_oak_m", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
            },
            {
                "macro": "wall_span", "x": 3, "y": 5, "w": 4,
                "left": "tc2_wall_brick1f_mA",
                "mids": ["tc2_wall_brick1f_mB", "tc2_wall_brick1f_mA"],
                "right": "tc2_wall_brick1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
            {"part": "c01_win_curtain_cottage_2w", "x": 4, "y": 5},
            {"part": "c01_addon_water_barrel_1x2", "x": 6, "y": 5},
            *_paved_walk(3, 6, 7, 7),
            {"part": "c01_addon_flowerbed_2x1", "x": 4, "y": 7},

            # Forward Left 4w 2F Half-Timber & Red-Brick Main Block (x=0..3, y=0..7, baseline y=7)
            {"part": "tc_roof_hip_l", "x": 0, "y": 0},
            {"part": "tc_roof_hip_r", "x": 2, "y": 0},
            {"part": "bg_chimney_2x2", "x": 0, "y": 0},
            {
                "macro": "wall_span", "x": 0, "y": 3, "w": 4,
                "left": "tc_wall_timber2f_l",
                "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
                "right": "tc_wall_timber2f_r",
            },
            {"part": "tc_win_flowerbox_lit_2w", "x": 1, "y": 3},
            {
                "macro": "band_span", "x": 0, "y": 5, "w": 4,
                "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r",
            },
            {"part": "nr_hood_terra_2w", "x": 1, "y": 5},
            {
                "macro": "wall_span", "x": 0, "y": 6, "w": 4,
                "left": "tc2_wall_brick1f_l",
                "mids": ["tc2_wall_brick1f_mA", "tc2_wall_brick1f_mB"],
                "right": "tc2_wall_brick1f_r",
            },
            {"part": "c01_sign_home_wreath_1x1", "x": 0, "y": 6},
            {"part": "cavity_arch_2x2", "x": 1, "y": 6},
            {"part": "addon_lantern_lit", "x": 3, "y": 6},
        ],
        "doorEvents": [_arch_iron_door(1, 6)],
    })

    # =========================================================================
    # 06. `c44_stepped_stone_flatroof_home` — 단차 석조 평지붕 주택 (8x8)
    # Pure `026`-lineage stepped 2-tier dressed-stone flat-roof family home:
    # Recessed Left 5w 2F stone block + Forward Right 4w 1F fanlight entry wing!
    # =========================================================================
    buildings.append({
        "id": "c44_stepped_stone_flatroof_home",
        "name": "단차 석조 평지붕 주택",
        "enName": "Stepped Stone Flat-Roof Home",
        "description": "북쪽으로 한 칸 물러선 좌측 2층 다듬돌 본동과 남쪽으로 전진한 우측 1층 부채살 채광창 현관동이 정갈한 2단 석재 평지붕 볼륨을 이루는 8x8 주택.",
        "cat": "town",
        "interior": ["house"],
        "tags": _th_tags(
            "단차석조주택", "2단평지붕", "다듬돌민가", "석재슬래브", "026계보",
            "stepped-stone", "flatroof-home", "ashlar-house", "two-tier-flat",
        ),
        "width": 8,
        "height": 8,
        "stamps": [
            # Recessed Left 5w 2F Dressed-Stone Block (x=0..4, y=0..6, baseline y=6)
            *_flat_parapet_deck(0, 0, 5, 2, stone_slabs),
            {"part": "dw_chimney_limestone_1x2", "x": 0, "y": 0},
            {"part": "c11_roof_skylight_2x1", "x": 2, "y": 1},
            {
                "macro": "wall_span", "x": 0, "y": 3, "w": 5,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 0, "y": 3},
            {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 3},
            {"part": "sl_win_balustrade_1w", "x": 3, "y": 3},
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 5,
                "left": "ge_wall_plinth_l",
                "mids": ["ge_wall_plinth_m"],
                "right": "ge_wall_plinth_m",
            },
            {"part": "sl_win_ashlar_day_2w", "x": 1, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 3, "y": 4},
            *_paved_walk(0, 3, 7, 7),
            {"part": "c01_addon_flowerbed_2x1", "x": 1, "y": 7},

            # Forward Right 4w 1F Fanlight Entrance Wing (x=4..7, y=2..7, baseline y=7)
            *_flat_parapet_deck(4, 2, 4, 2, stone_slabs),
            {"part": "c13_roof_potted_herbs_2x1", "x": 5, "y": 3},
            *_slate_eave_span(4, 5, 4, right_cap=True),
            {"part": "c44_addon_fanlight_transom_2x1", "x": 5, "y": 5},
            {
                "macro": "wall_span", "x": 4, "y": 6, "w": 4,
                "left": "ge_wall_stone_l",
                "mids": ["ge_wall_stone_mA", "ge_wall_stone_mB"],
                "right": "ge_wall_stone_r",
            },
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 4, "y": 6},
            {"part": "cavity_double_2x2", "x": 5, "y": 6},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 7, "y": 6},
        ],
        "doorEvents": [_double_oak_door(5, 6)],
    })

    # =========================================================================
    # 07. `c44_courtyard_entry_townhome` — 아치정원문 중정 타운홈 (8x9)
    # L-stepped 8x9 urban townhome pairing a forward 5w limestone & bay-window
    # main residence with a recessed 3w walled pocket garden & iron garden gate!
    # =========================================================================
    buildings.append({
        "id": "c44_courtyard_entry_townhome",
        "name": "아치정원문 중정 타운홈",
        "enName": "Courtyard-Gate Entry Townhome",
        "description": "연철 화분 퇴창이 돋보이는 전방 석회암 타운하우스 옆으로, 등불 얹은 돌기둥과 창살 철문 너머 작은 정원이 들여다보이는 중정 출입 익랑이 한 칸 물러선 8x9 저택.",
        "cat": "town",
        "interior": ["house", "study"],
        "tags": _th_tags(
            "중정타운홈", "정원문주택", "철문정원", "포켓가든", "석회암타운홈",
            "courtyard-townhome", "garden-gate", "walled-garden", "pocket-courtyard",
        ),
        "width": 8,
        "height": 9,
        "stamps": [
            # Recessed Right 3w Walled Pocket-Garden Wing (x=4..7 backing, visible x=5..7, y=1..7)
            *_flat_parapet_deck(4, 1, 4, 2, stone_slabs, west_parapet=False, east_parapet=True),
            {"part": "c13_roof_potted_herbs_2x1", "x": 5, "y": 2},
            {
                "macro": "wall_span", "x": 4, "y": 4, "w": 4,
                "left": "ci_wall_plaster2f_mA",
                "mids": ["ci_wall_plaster2f_mB", "ci_wall_plaster2f_mA"],
                "right": "ci_wall_plaster2f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 4},
            {"part": "ci_win_green_flowerbox_2w", "x": 5, "y": 4},
            {
                "macro": "wall_span", "x": 4, "y": 6, "w": 4,
                "left": "ge_wall_plinth_m",
                "mids": ["ge_wall_plinth_m"],
                "right": "ge_wall_plinth_r",
            },
            {"part": "c44_arcade_garden_gate_2x2", "x": 5, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 6},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 7, "y": 6},
            *_paved_walk(4, 7, 8, 8),
            {"part": "c05_addon_herb_planters_2x1", "x": 6, "y": 8},

            # Forward Left 5w Limestone & Slate Townhouse (x=0..4, y=0..8, baseline y=8)
            *_flat_parapet_deck(0, 0, 5, 2, slate_slabs),
            {"part": "dw_chimney_limestone_1x2", "x": 0, "y": 0},
            {"part": "c11_roof_skylight_2x1", "x": 2, "y": 1},
            *_slate_eave_span(0, 3, 5, right_cap=True),
            {
                "macro": "wall_span", "x": 0, "y": 4, "w": 5,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 0, "y": 4},
            {"part": "c44_win_iron_bay_planter_2w", "x": 1, "y": 4},
            {"part": "sl_win_balustrade_1w", "x": 3, "y": 4},
            {
                "macro": "band_span", "x": 0, "y": 6, "w": 5,
                "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r",
            },
            {"part": "c44_addon_fanlight_transom_2x1", "x": 2, "y": 6},
            {
                "macro": "wall_span", "x": 0, "y": 7, "w": 5,
                "left": "sl_wall_plinth_l",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_r",
            },
            {"part": "c39_sign_brass_plaque_1x1", "x": 0, "y": 7},
            {"part": "sl_win_balustrade_1w", "x": 1, "y": 7},
            {"part": "cavity_arch_2x2", "x": 2, "y": 7},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 4, "y": 7},
        ],
        "doorEvents": [_arch_iron_door(2, 7)],
    })

    # =========================================================================
    # 08. `c44_twin_door_duplex` — 트윈도어 맞벽 듀플렉스 (9x8, 2 doors)
    # 2-family split-roof urban duplex: Forward Left 5w Brick-Parapet Flat Unit
    # (Door #1) + Recessed Right 4w Slate-Hip & Dormer Limestone Unit (Door #2)!
    # =========================================================================
    buildings.append({
        "id": "c44_twin_door_duplex",
        "name": "트윈도어 맞벽 듀플렉스",
        "enName": "Twin-Door Brick & Stone Duplex",
        "description": "전방 적벽돌 평지붕 세대와 한 칸 뒤로 물러선 청석 지붕·도머 석회암 세대가 맞벽으로 결합된 9x8 2세대 듀플렉스. 각 세대마다 독립된 현관문과 번지 명패를 갖추었다.",
        "cat": "town",
        "interior": ["house"],
        "tags": _th_tags(
            "듀플렉스", "2세대주택", "트윈도어", "맞벽주택", "땅콩주택", "연립주택",
            "duplex", "twin-door", "two-family", "two-door", "split-frontage",
        ),
        "width": 9,
        "height": 8,
        "stamps": [
            # Recessed Right 4w Slate-Dormer Limestone Unit B (x=4..8 backing, visible x=5..8, y=0..6)
            {
                "macro": "ridge_span", "x": 4, "y": 0, "w": 5,
                "left": "sl_roof_hip_l",
                "mids": ["sl_roof_hip_mA"],
                "right": "sl_roof_hip_r",
            },
            {"part": "c44_crown_slate_dormer_2x2", "x": 6, "y": 0},
            {
                "macro": "wall_span", "x": 4, "y": 3, "w": 5,
                "left": "sl_wall_ashlar_mA",
                "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 3},
            {"part": "sl_win_ashlar_lit_2w", "x": 6, "y": 3},
            {
                "macro": "wall_span", "x": 4, "y": 5, "w": 5,
                "left": "sl_wall_plinth_m",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 5},
            {"part": "c39_sign_brass_plaque_1x1", "x": 5, "y": 5},
            {"part": "cavity_arch_2x2", "x": 6, "y": 5},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 8, "y": 5},
            *_paved_walk(4, 8, 7, 7),
            {"part": "c44_addon_stoop_stairs_2x1", "x": 6, "y": 7},

            # Forward Left 5w Brick-Parapet Flat-Roof Unit A (x=0..4, y=0..7, baseline y=7)
            *_flat_parapet_deck(
                0, 0, 5, 2, plaster_slabs,
                north_mid="c25_brick_parapet_n", south_mid="c25_brick_parapet_s",
            ),
            {"part": "bg_chimney_2x2", "x": 0, "y": 0},
            {"part": "c11_roof_skylight_2x1", "x": 2, "y": 1},
            {
                "macro": "wall_span", "x": 0, "y": 3, "w": 5,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 0, "y": 3},
            {"part": "c25_win_dutch_cross_2w", "x": 1, "y": 3},
            {"part": "bg_win_merchant_1w", "x": 3, "y": 3},
            {
                "macro": "band_span", "x": 0, "y": 5, "w": 5,
                "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
            },
            {
                "macro": "wall_span", "x": 0, "y": 6, "w": 5,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "c39_sign_brass_plaque_1x1", "x": 0, "y": 6},
            {"part": "cavity_single_1x2", "x": 1, "y": 6},
            {"part": "bg_win_arch_lit_2w", "x": 2, "y": 6},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 4, "y": 6},
        ],
        "doorEvents": [
            _single_oak_door(1, 6),
            _arch_iron_door(6, 5),
        ],
    })

    # =========================================================================
    # 09. `c44_lawyers_limestone_house` — 법률가의 석회암 타운하우스 (9x9)
    # Dignified 9x9 Mansard & dressed-limestone advocate's townhouse with twin
    # slate dormers, scales-of-law plaque & projecting 4w classical portico!
    # =========================================================================
    buildings.append({
        "id": "c44_lawyers_limestone_house",
        "name": "법률가의 석회암 타운하우스",
        "enName": "Lawyer's Limestone Townhouse",
        "description": "쌍둥이 청석 도머를 품은 장중한 맨사드 지붕 아래 천칭 법무 명패와 돌기둥 포티코 현관이 전진 배치된 9x9 법률가·공증인의 석회암 저택.",
        "cat": "town",
        "interior": ["house", "study", "library"],
        "tags": _th_tags(
            "법률가저택", "변호사집", "공증인사무소", "법무관", "석회암저택", "맨사드", "서재", "도서관",
            "lawyer-house", "advocate-chambers", "notary-home", "limestone-mansard", "portico",
        ),
        "width": 9,
        "height": 9,
        "stamps": [
            # Main 9w Mansard & Limestone Chambers Block (x=0..8, y=0..7, baseline y=7)
            *_mansard_crown(0, 0, 9, 2, slate_slabs),
            {"part": "dw_chimney_limestone_1x2", "x": 0, "y": 0},
            {"part": "dw_chimney_limestone_1x2", "x": 8, "y": 0},
            {"part": "c24_iron_cresting_2x1", "x": 3, "y": 0},
            {"part": "c44_crown_slate_dormer_2x2", "x": 1, "y": 3},
            {"part": "c24_mansard_oculus_1x2", "x": 4, "y": 3},
            {"part": "c44_crown_slate_dormer_2x2", "x": 6, "y": 3},
            {
                "macro": "band_span", "x": 0, "y": 5, "w": 9,
                "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
            },
            {
                "macro": "wall_span", "x": 0, "y": 6, "w": 9,
                "left": "rm_wall_rustic1f_l",
                "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
                "right": "rm_wall_rustic1f_r",
            },
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 0, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 5, "y": 6},
            {"part": "c19_sign_scales_law_1x1", "x": 5, "y": 6},
            {"part": "rm_win_pediment_day_2w", "x": 6, "y": 6},
            *_paved_walk(0, 1, 8, 8),
            *_paved_walk(4, 8, 8, 8),
            {"part": "c08_addon_topiary_urn_1x2", "x": 8, "y": 7},

            # Forward Left-Center 4w Classical Marble Pediment Portico (x=1..4, y=5..8, baseline y=8)
            {"part": "rm_pediment_4w", "x": 1, "y": 5},
            {
                "macro": "wall_span", "x": 1, "y": 7, "w": 4,
                "left": "rm_wall_rustic1f_l",
                "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
                "right": "rm_wall_rustic1f_r",
            },
            {"part": "c39_arcade_stone_pier_1x2", "x": 1, "y": 7},
            {"part": "cavity_double_2x2", "x": 2, "y": 7},
            {"part": "c39_arcade_stone_pier_1x2", "x": 4, "y": 7},
        ],
        "doorEvents": [_double_oak_door(2, 7)],
    })

    # =========================================================================
    # 10. `c44_brick_terrace_laundry_home` — 적벽돌 옥상빨래 테라스 주택 (9x8)
    # Lively 9x8 stepped urban brick home: Forward Left 4w Stepped-Gable Brick
    # House + Recessed Right 5w Sunny Brick-Parapet Rooftop Laundry Terrace!
    # =========================================================================
    buildings.append({
        "id": "c44_brick_terrace_laundry_home",
        "name": "적벽돌 옥상빨래 테라스 주택",
        "enName": "Brick Terrace & Rooftop Laundry Home",
        "description": "전방 4칸 계단박공 적벽돌 본채 옆으로 넓은 1층 옥상 테라스동이 맞물려, 햇살 아래 나부끼는 빨랫줄과 허브 화분이 도심 서민가의 생동감을 전하는 9x8 주택.",
        "cat": "town",
        "interior": ["house"],
        "tags": _th_tags(
            "옥상빨래", "빨래줄주택", "테라스주택", "계단박공", "적벽돌살림집",
            "rooftop-laundry", "brick-terrace", "clothesline-home", "stepped-gable",
        ),
        "width": 9,
        "height": 8,
        "stamps": [
            # Recessed Right 5w Sunny Rooftop-Laundry Terrace Wing (x=3..8 backing, visible x=4..8, y=1..6)
            *_flat_parapet_deck(
                3, 1, 6, 3, plaster_slabs,
                west_parapet=False, east_parapet=True,
                north_mid="c25_brick_parapet_n", south_mid="c25_brick_parapet_s",
            ),
            {"part": "c11_roof_hatch_1x1", "x": 4, "y": 2},
            {"part": "c13_roof_laundry_2x1", "x": 5, "y": 2},
            {"part": "c13_roof_potted_herbs_2x1", "x": 6, "y": 3},
            {
                "macro": "wall_span", "x": 3, "y": 5, "w": 6,
                "left": "tc2_wall_brick1f_mA",
                "mids": ["tc2_wall_brick1f_mB", "tc2_wall_brick1f_mA"],
                "right": "tc2_wall_brick1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 3},
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
            {"part": "tc_win_ajar_laundry_2w", "x": 5, "y": 5},
            {"part": "bg_win_merchant_1w", "x": 7, "y": 5},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 8, "y": 5},
            *_paved_walk(3, 8, 7, 7),
            {"part": "c30_addon_wash_tubs_2x1", "x": 6, "y": 7},

            # Forward Left 4w Stepped-Gable Red-Brick Townhouse (x=0..3, y=0..7, baseline y=7)
            {"part": "bg_roof_l", "x": 0, "y": 0},
            {"part": "bg_roof_r", "x": 2, "y": 0},
            {"part": "bg_stepped_gable_4w", "x": 0, "y": 0},
            {
                "macro": "wall_span", "x": 0, "y": 3, "w": 4,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 0, "y": 3},
            {"part": "c44_win_iron_bay_planter_2w", "x": 1, "y": 3},
            {
                "macro": "band_span", "x": 0, "y": 5, "w": 4,
                "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r",
            },
            {"part": "c44_addon_fanlight_transom_2x1", "x": 1, "y": 5},
            {
                "macro": "wall_span", "x": 0, "y": 6, "w": 4,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "c39_sign_brass_plaque_1x1", "x": 0, "y": 6},
            {"part": "cavity_arch_2x2", "x": 1, "y": 6},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 3, "y": 6},
        ],
        "doorEvents": [_arch_iron_door(1, 6)],
    })

    # =========================================================================
    # 11. `c44_doctors_clinic_townhouse` — 의사의 석조 타운하우스·진료동 (10x8)
    # Stepped 10x8 physician's residence & street-front consultation clinic wing:
    # Recessed Left 6w 2F Limestone Home + Forward Right 5w Marble-Parapet Clinic!
    # =========================================================================
    buildings.append({
        "id": "c44_doctors_clinic_townhouse",
        "name": "의사의 석조 타운하우스·진료동",
        "enName": "Doctor's Townhouse & Clinic Wing",
        "description": "약초 온실 천창과 2층 퇴창을 갖춘 좌측 석회암 살림 본채 앞으로, 십자 진료 명패와 팬라이트 현관을 단 우측 단층 진료·대기실 익랑이 한 칸 전진한 10x8 의원 저택.",
        "cat": "town",
        "interior": ["house", "waiting_room", "study"],
        "tags": _th_tags(
            "의사저택", "의원", "진료소", "병원주택", "대기실", "진료동", "약초천창",
            "doctor-house", "clinic-wing", "physician-home", "waiting-room", "infirmary",
        ),
        "width": 10,
        "height": 8,
        "stamps": [
            # Recessed Left 6w 2F Physician's Limestone Residence (x=0..5, y=0..6, baseline y=6)
            *_flat_parapet_deck(0, 0, 6, 2, slate_slabs),
            {"part": "dw_chimney_limestone_1x2", "x": 0, "y": 0},
            {"part": "c14_roof_green_skylight_2x2", "x": 2, "y": 0},
            {
                "macro": "wall_span", "x": 0, "y": 3, "w": 6,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 0, "y": 3},
            {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 3},
            {"part": "c44_win_iron_bay_planter_2w", "x": 3, "y": 3},
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 6,
                "left": "sl_wall_plinth_l",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_m",
            },
            {"part": "sl_win_ashlar_day_2w", "x": 1, "y": 5},
            {"part": "sl_win_balustrade_1w", "x": 3, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 4, "y": 4},
            *_paved_walk(0, 5, 7, 7),
            {"part": "c05_addon_herb_planters_2x1", "x": 1, "y": 7},

            # Forward Right 5w Consultation & Waiting-Room Clinic Wing (x=5..9, y=2..7, baseline y=7)
            *_flat_parapet_deck(
                5, 2, 5, 2, stone_slabs,
                north_mid="c19_parapet_marble_n", south_mid="c19_parapet_marble_s",
            ),
            {"part": "c11_roof_skylight_2x1", "x": 6, "y": 3},
            {
                "macro": "band_span", "x": 5, "y": 5, "w": 5,
                "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r",
            },
            {"part": "c44_addon_fanlight_transom_2x1", "x": 6, "y": 5},
            {
                "macro": "wall_span", "x": 5, "y": 6, "w": 5,
                "left": "rm_wall_rustic1f_l",
                "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
                "right": "rm_wall_rustic1f_r",
            },
            {"part": "c30_sign_clinic_cross_1x1", "x": 5, "y": 6},
            {"part": "cavity_double_2x2", "x": 6, "y": 6},
            {"part": "sl_win_balustrade_1w", "x": 8, "y": 6},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 9, "y": 6},
        ],
        "doorEvents": [_double_oak_door(6, 6)],
    })

    # =========================================================================
    # 12. `c44_ashlar_corner_mansionette` — 다듬돌 코너 소저택 (10x9)
    # Aristocratic 10x9 urban corner mansionette: Forward Left 4w Cupola-Crowned
    # Slate Hip Corner Tower + Recessed Right 6w Marble-Parapet Stoop Wing!
    # =========================================================================
    buildings.append({
        "id": "c44_ashlar_corner_mansionette",
        "name": "다듬돌 코너 소저택",
        "enName": "Ashlar Corner Mansionette",
        "description": "큐폴라 첨탑을 인 청석 모임지붕 3층 코너 파빌리온과 석회암 스툽 현관계단을 갖춘 우측 본관이 조화를 이루는 10x9 도심 귀족풍 다듬돌 소저택.",
        "cat": "town",
        "interior": ["house", "study", "library"],
        "tags": _th_tags(
            "코너소저택", "다듬돌저택", "맨셔넷", "큐폴라타워", "도시귀족집",
            "ashlar-mansionette", "corner-mansion", "cupola-pavilion", "noble-townhouse",
        ),
        "width": 10,
        "height": 9,
        "stamps": [
            # Recessed Right 6w Marble-Parapet Mansionette Wing (x=3..9 backing, visible x=4..9, y=1..7)
            *_flat_parapet_deck(
                3, 1, 7, 2, slate_slabs,
                west_parapet=False, east_parapet=True,
                north_mid="c19_parapet_marble_n", south_mid="c19_parapet_marble_s",
            ),
            {"part": "dw_chimney_limestone_1x2", "x": 8, "y": 0},
            {"part": "c24_iron_cresting_2x1", "x": 5, "y": 1},
            {
                "macro": "wall_span", "x": 3, "y": 4, "w": 7,
                "left": "sl_wall_ashlar_mA",
                "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
            {"part": "rm_win_pediment_day_2w", "x": 5, "y": 4},
            {"part": "sl_win_ashlar_lit_2w", "x": 7, "y": 4},
            {
                "macro": "wall_span", "x": 3, "y": 6, "w": 7,
                "left": "sl_wall_plinth_m",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 6},
            {"part": "c39_sign_brass_plaque_1x1", "x": 4, "y": 6},
            {"part": "cavity_arch_2x2", "x": 5, "y": 6},
            {"part": "sl_win_ashlar_day_2w", "x": 7, "y": 6},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 9, "y": 6},
            *_paved_walk(4, 9, 8, 8),
            {"part": "c44_addon_stoop_stairs_2x1", "x": 5, "y": 8},
            {"part": "c08_addon_marble_balustrade_2x1", "x": 7, "y": 8},

            # Forward Left 4w 3F Cupola-Crowned Slate Corner Pavilion (x=0..3, y=0..8, baseline y=8)
            {"part": "sl_roof_hip_l", "x": 0, "y": 0},
            {"part": "sl_roof_hip_r", "x": 2, "y": 0},
            {"part": "c08_crown_estate_cupola_2x2", "x": 1, "y": 0},
            {
                "macro": "wall_span", "x": 0, "y": 3, "w": 4,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 0, "y": 3},
            {"part": "c08_win_french_balcony_2w", "x": 1, "y": 3},
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 4,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mB", "sl_wall_ashlar_mA"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 0, "y": 5},
            {"part": "c44_win_iron_bay_planter_2w", "x": 1, "y": 5},
            {
                "macro": "wall_span", "x": 0, "y": 7, "w": 4,
                "left": "ge_wall_plinth_l",
                "mids": ["ge_wall_plinth_m"],
                "right": "ge_wall_plinth_r",
            },
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 0, "y": 7},
            {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 7},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 3, "y": 7},
        ],
        "doorEvents": [_arch_iron_door(5, 6)],
    })

    # =========================================================================
    # 13. `c44_twin_chimney_merchant_home` — 쌍굴뚝 상인 벽돌 저택 (10x9)
    # Prosperous 10x9 merchant townhome: Forward Left 6w 3F Dutch Bell-Gable
    # flanked by symmetrical twin brick chimneys + Recessed Right 4w Storeroom!
    # =========================================================================
    buildings.append({
        "id": "c44_twin_chimney_merchant_home",
        "name": "쌍굴뚝 상인 벽돌 저택",
        "enName": "Twin-Chimney Merchant Brick Home",
        "description": "종박공(벨게이블) 양옆으로 대칭 솟은 한 쌍의 벽돌 굴뚝이 위풍당당한 3층 적벽돌 상인 본채와, 화물 도르래를 얹은 우측 동판 평지붕 창고 익랑이 결합된 10x9 상인 저택.",
        "cat": "town",
        "interior": ["house", "shop", "storeroom"],
        "tags": _th_tags(
            "쌍굴뚝저택", "상인저택", "벨게이블", "종박공", "화물창고익랑", "무역상집",
            "twin-chimney", "merchant-home", "bell-gable", "storeroom-wing", "cargo-hoist",
        ),
        "width": 10,
        "height": 9,
        "stamps": [
            # Recessed Right 4w Copper-Flat Counting & Storeroom Wing (x=5..9 backing, visible x=6..9, y=2..7)
            *_flat_parapet_deck(
                5, 2, 5, 2, copper_slabs,
                west_parapet=False, east_parapet=True,
                north_mid="c25_brick_parapet_n", south_mid="c25_brick_parapet_s",
            ),
            {"part": "c12_roof_cargo_hoist_2x2", "x": 7, "y": 2},
            {
                "macro": "band_span", "x": 5, "y": 5, "w": 5,
                "left": "bg_band_m", "mids": ["bg_band_m"], "right": "bg_band_r",
            },
            {
                "macro": "wall_span", "x": 5, "y": 6, "w": 5,
                "left": "bg_wall_brick2f_mA",
                "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 6, "y": 6},
            {"part": "c25_win_dutch_cross_2w", "x": 7, "y": 6},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 9, "y": 6},
            *_paved_walk(5, 9, 8, 8),
            {"part": "c02_addon_goods_crates_2x1", "x": 7, "y": 8},

            # Forward Left 6w 3F Twin-Chimney Bell-Gable Merchant House (x=0..5, y=0..8, baseline y=8)
            {
                "macro": "ridge_span", "x": 0, "y": 0, "w": 6,
                "left": "bg_roof_l",
                "mids": ["bg_roof_mA", "bg_roof_mB"],
                "right": "bg_roof_r",
            },
            {"part": "c01_chimney_brick_cottage_1x2", "x": 0, "y": 0},
            {"part": "c25_dutch_bell_gable_4x3", "x": 1, "y": 0},
            {"part": "c01_chimney_brick_cottage_1x2", "x": 5, "y": 0},
            {
                "macro": "wall_span", "x": 0, "y": 3, "w": 6,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 0, "y": 3},
            {"part": "c25_win_spice_shutter_2w", "x": 1, "y": 3},
            {"part": "c25_win_spice_shutter_2w", "x": 3, "y": 3},
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 6,
                "left": "bg_wall_brick2f_l",
                "mids": ["bg_wall_brick2f_mB", "bg_wall_brick2f_mA"],
                "right": "bg_wall_brick2f_r",
            },
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 0, "y": 5},
            {"part": "bg_win_balcony_2w", "x": 1, "y": 5},
            {"part": "bg_win_balcony_2w", "x": 3, "y": 5},
            {
                "macro": "wall_span", "x": 0, "y": 7, "w": 6,
                "left": "bg_wall_slate1f_l",
                "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                "right": "bg_wall_slate1f_r",
            },
            {"part": "c39_sign_brass_plaque_1x1", "x": 0, "y": 7},
            {"part": "bg_win_merchant_1w", "x": 1, "y": 7},
            {"part": "cavity_double_2x2", "x": 2, "y": 7},
            {"part": "bg_win_merchant_1w", "x": 4, "y": 7},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 5, "y": 7},
        ],
        "doorEvents": [_double_oak_door(2, 7)],
    })

    # =========================================================================
    # 14. `c44_semidetached_stone_pair` — 맞벽 반독립 석조 2세대 주택 (11x8, 2 doors)
    # Stepped 11x8 semi-detached stone pair with shared noble twin chimney:
    # Recessed Left 6w Ashlar House (Door #1) + Forward Right 5w Limestone House (Door #2)!
    # =========================================================================
    buildings.append({
        "id": "c44_semidetached_stone_pair",
        "name": "맞벽 반독립 석조 2세대 주택",
        "enName": "Semi-Detached Stone Pair",
        "description": "경계벽 위의 쌍굴뚝을 공유하면서도 전후 바닥선을 한 칸 어긋나게 배치한 11x8 반독립 석조 2세대 주택(세미디태치드). 두 세대 모두 정갈한 석재 평지붕과 전용 출입문을 지닌다.",
        "cat": "town",
        "interior": ["house"],
        "tags": _th_tags(
            "반독립주택", "세미디태치드", "2세대석조주택", "맞벽2가구", "투도어주택",
            "semi-detached", "stone-pair", "two-door", "twin-households", "shared-chimney",
        ),
        "width": 11,
        "height": 8,
        "stamps": [
            # Recessed Left 6w Dressed-Ashlar House A (x=0..6 backing, visible x=0..5, y=0..6, baseline y=6)
            *_flat_parapet_deck(0, 0, 7, 2, stone_slabs, west_parapet=True, east_parapet=False),
            {"part": "dw_chimney_limestone_1x2", "x": 1, "y": 0},
            {"part": "c11_roof_skylight_2x1", "x": 3, "y": 1},
            {
                "macro": "wall_span", "x": 0, "y": 3, "w": 7,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
                "right": "sl_wall_ashlar_mA",
            },
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 0, "y": 3},
            {"part": "sl_win_ashlar_day_2w", "x": 1, "y": 3},
            {"part": "sl_win_ashlar_lit_2w", "x": 3, "y": 3},
            {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 3},
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 7,
                "left": "sl_wall_plinth_l",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_m",
            },
            {"part": "c39_sign_brass_plaque_1x1", "x": 0, "y": 5},
            {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 5},
            {"part": "cavity_arch_2x2", "x": 3, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 5, "y": 5},
            *_paved_walk(0, 6, 7, 7),
            {"part": "c01_addon_flowerbed_2x1", "x": 1, "y": 7},
            {"part": "c44_addon_stoop_stairs_2x1", "x": 3, "y": 7},

            # Forward Right 5w Rusticated Limestone House B (x=6..10, y=0..7, baseline y=7)
            *_flat_parapet_deck(6, 0, 5, 2, slate_slabs),
            {"part": "c08_chimney_noble_pair_2x2", "x": 6, "y": 0},
            {"part": "c13_roof_potted_herbs_2x1", "x": 8, "y": 1},
            {
                "macro": "wall_span", "x": 6, "y": 3, "w": 5,
                "left": "rm_wall_marble2f_l",
                "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
                "right": "rm_wall_marble2f_r",
            },
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 6, "y": 3},
            {"part": "c44_win_iron_bay_planter_2w", "x": 7, "y": 3},
            {"part": "sl_win_balustrade_1w", "x": 9, "y": 3},
            {
                "macro": "band_span", "x": 6, "y": 5, "w": 5,
                "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
            },
            {
                "macro": "wall_span", "x": 6, "y": 6, "w": 5,
                "left": "rm_wall_rustic1f_l",
                "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
                "right": "rm_wall_rustic1f_r",
            },
            {"part": "c39_sign_brass_plaque_1x1", "x": 6, "y": 6},
            {"part": "cavity_single_1x2", "x": 7, "y": 6},
            {"part": "rm_win_pediment_day_2w", "x": 8, "y": 6},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 10, "y": 6},
        ],
        "doorEvents": [
            _arch_iron_door(3, 5),
            _single_oak_door(7, 6),
        ],
    })

    # =========================================================================
    # 15. `c44_conservatory_wing_townhouse` — 유리온실 익랑 석조 타운하우스 (11x9)
    # Refined 11x9 townhome: Forward Left 7w Limestone & French-Balcony House
    # + Recessed Right 4w True-3/4 Iron-and-Glass Botanical Conservatory Wing!
    # =========================================================================
    buildings.append({
        "id": "c44_conservatory_wing_townhouse",
        "name": "유리온실 익랑 석조 타운하우스",
        "enName": "Conservatory-Wing Limestone Townhouse",
        "description": "프렌치 발코니와 부채살 채광창 현관을 갖춘 7칸 석회암 타운하우스 옆으로, 완만한 3/4 유리 지붕의 철골 식물 온실(컨서버토리) 익랑이 한 칸 물러서 결합된 11x9 저택.",
        "cat": "town",
        "interior": ["house", "study"],
        "tags": _th_tags(
            "유리온실주택", "컨서버토리", "온실익랑", "식물원주택", "석회암타운하우스",
            "conservatory-wing", "winter-garden", "greenhouse-house", "botanical-townhome",
        ),
        "width": 11,
        "height": 9,
        "stamps": [
            # Recessed Right 4w True-3/4 Iron-and-Glass Conservatory Wing (x=6..10 backing, visible x=7..10, y=3..7)
            {
                "macro": "ridge_span", "x": 6, "y": 3, "w": 5,
                "left": "c05_greenhouse_roof_l",
                "mids": ["c05_greenhouse_roof_m"],
                "right": "c05_greenhouse_roof_r",
            },
            {"part": "c05_greenhouse_gable_4x2", "x": 7, "y": 4},
            {"part": "c05_greenhouse_wall_2w", "x": 6, "y": 6},
            {"part": "c05_greenhouse_wall_2w", "x": 8, "y": 6},
            {"part": "c05_greenhouse_wall_2w", "x": 9, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 7, "y": 6},
            *_paved_walk(6, 10, 8, 8),
            {"part": "c05_addon_herb_planters_2x1", "x": 8, "y": 8},

            # Forward Left 7w Marble-Coped Limestone Townhouse (x=0..6, y=0..8, baseline y=8)
            *_flat_parapet_deck(
                0, 0, 7, 2, slate_slabs,
                north_mid="c19_parapet_marble_n", south_mid="c19_parapet_marble_s",
            ),
            {"part": "dw_chimney_limestone_1x2", "x": 0, "y": 0},
            {"part": "c39_crown_skylight_rail_3x1", "x": 2, "y": 1},
            *_marble_eave_span(0, 3, 7),
            {
                "macro": "wall_span", "x": 0, "y": 4, "w": 7,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 0, "y": 4},
            {"part": "c08_win_french_balcony_2w", "x": 1, "y": 4},
            {"part": "c08_win_french_balcony_2w", "x": 4, "y": 4},
            {
                "macro": "band_span", "x": 0, "y": 6, "w": 7,
                "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r",
            },
            {"part": "c44_addon_fanlight_transom_2x1", "x": 2, "y": 6},
            {
                "macro": "wall_span", "x": 0, "y": 7, "w": 7,
                "left": "sl_wall_plinth_l",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_r",
            },
            {"part": "c39_sign_brass_plaque_1x1", "x": 0, "y": 7},
            {"part": "sl_win_balustrade_1w", "x": 1, "y": 7},
            {"part": "cavity_double_2x2", "x": 2, "y": 7},
            {"part": "sl_win_ashlar_lit_2w", "x": 4, "y": 7},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 6, "y": 7},
        ],
        "doorEvents": [_double_oak_door(2, 7)],
    })

    # =========================================================================
    # 16. `c44_ucourt_brick_villa` — U자 중정 적벽돌 가족 빌라 (11x9)
    # `#050`-kinship U-Courtyard Brick Family Villa: Twin Forward (+2 tiles south)
    # 3w Brick Wings framing a 5w Paved Entry Courtyard & Cupola-Crowned Hall!
    # =========================================================================
    buildings.append({
        "id": "c44_ucourt_brick_villa",
        "name": "U자 중정 적벽돌 가족 빌라",
        "enName": "U-Court Brick Family Villa",
        "description": "좌우 3칸 적벽돌 날개동이 남쪽으로 2칸 돌출되어 아늑한 포석 앞마당(U자 중정)과 현관 계단을 감싸 안는 11x9 대가족 빌라. 본관 지붕의 채광 큐폴라가 중심축을 잡아준다.",
        "cat": "town",
        "interior": ["house", "study"],
        "tags": _th_tags(
            "U자중정", "중정빌라", "적벽돌빌라", "대가족주택", "안마당저택", "050계보",
            "u-courtyard", "courtyard-villa", "brick-villa", "family-villa",
        ),
        "width": 11,
        "height": 9,
        "stamps": [
            # Central Recessed 5w Entrance Hall (x=2..8 backing, visible x=3..7, y=0..6, baseline y=6)
            *_flat_parapet_deck(2, 0, 7, 2, stone_slabs),
            {"part": "c12_roof_lantern_cupola_2x2", "x": 4, "y": 0},
            {
                "macro": "wall_span", "x": 2, "y": 3, "w": 7,
                "left": "tc2_wall_plaster2f_mA",
                "mids": ["tc2_wall_plaster2f_mB", "tc2_wall_plaster2f_mA"],
                "right": "tc2_wall_plaster2f_mA",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 3},
            {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 3},
            {"part": "tc2_win_guild_arch_2w", "x": 4, "y": 3},
            {"part": "tc2_win_guild_arch_1w", "x": 6, "y": 3},
            {
                "macro": "wall_span", "x": 2, "y": 5, "w": 7,
                "left": "tc2_wall_brick1f_mA",
                "mids": ["tc2_wall_brick1f_mB", "tc2_wall_brick1f_mA"],
                "right": "tc2_wall_brick1f_mA",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 3, "y": 5},
            {"part": "c12_ao_seam_left_1x3", "x": 7, "y": 5},
            {"part": "c39_sign_brass_plaque_1x1", "x": 3, "y": 5},
            {"part": "cavity_arch_2x2", "x": 4, "y": 5},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 6, "y": 5},
            # Paved Central U-Courtyard & Stoop Approach (x=3..7, y=7..8)
            *_paved_walk(3, 7, 7, 8),
            {"part": "c44_addon_stoop_stairs_2x1", "x": 4, "y": 7},
            {"part": "c01_addon_flowerbed_2x1", "x": 6, "y": 8},

            # West Forward (+2 tiles south to y=8!) 3w Brick Wing (x=0..2, y=1..8)
            *_flat_parapet_deck(
                0, 1, 3, 2, plaster_slabs,
                north_mid="c25_brick_parapet_n", south_mid="c25_brick_parapet_s",
            ),
            {"part": "c01_chimney_brick_cottage_1x2", "x": 0, "y": 0},
            {
                "macro": "wall_span", "x": 0, "y": 4, "w": 3,
                "left": "tc2_wall_plaster2f_l",
                "mids": ["tc2_wall_plaster2f_mA"],
                "right": "tc2_wall_plaster2f_r",
            },
            {"part": "bg_win_merchant_1w", "x": 1, "y": 4},
            {
                "macro": "band_span", "x": 0, "y": 6, "w": 3,
                "left": "tc2_frieze_brick_l", "mids": ["tc2_frieze_brick_mA"], "right": "tc2_frieze_brick_r",
            },
            {
                "macro": "wall_span", "x": 0, "y": 7, "w": 3,
                "left": "tc2_wall_brick1f_l",
                "mids": ["tc2_wall_brick1f_mA"],
                "right": "tc2_wall_brick1f_r",
            },
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 0, "y": 7},
            {"part": "bg_win_merchant_1w", "x": 1, "y": 7},

            # East Forward (+2 tiles south to y=8!) 3w Brick Wing (x=8..10, y=1..8)
            *_flat_parapet_deck(
                8, 1, 3, 2, plaster_slabs,
                north_mid="c25_brick_parapet_n", south_mid="c25_brick_parapet_s",
            ),
            {"part": "c11_roof_hatch_1x1", "x": 9, "y": 2},
            {
                "macro": "wall_span", "x": 8, "y": 4, "w": 3,
                "left": "tc2_wall_plaster2f_l",
                "mids": ["tc2_wall_plaster2f_mB"],
                "right": "tc2_wall_plaster2f_r",
            },
            {"part": "bg_win_merchant_1w", "x": 9, "y": 4},
            {
                "macro": "band_span", "x": 8, "y": 6, "w": 3,
                "left": "tc2_frieze_brick_l", "mids": ["tc2_frieze_brick_mB"], "right": "tc2_frieze_brick_r",
            },
            {
                "macro": "wall_span", "x": 8, "y": 7, "w": 3,
                "left": "tc2_wall_brick1f_l",
                "mids": ["tc2_wall_brick1f_mB"],
                "right": "tc2_wall_brick1f_r",
            },
            {"part": "bg_win_merchant_1w", "x": 9, "y": 7},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 10, "y": 7},
        ],
        "doorEvents": [_arch_iron_door(4, 5)],
    })

    # =========================================================================
    # 17. `c44_double_balcony_limestone` — 더블발코니 석회암 저택 (12x9, featured GIF)
    # Symmetrical 3 + 6 + 3 stepped grand limestone residence with twin 2F French
    # balconies + flanking Juliette/balustrade bays, marble parapet & fanlight!
    # =========================================================================
    buildings.append({
        "id": "c44_double_balcony_limestone",
        "name": "더블발코니 석회암 저택",
        "enName": "Double-Balcony Limestone Residence",
        "description": "한 칸 전진한 중앙 6칸 본관 2층에 나란히 걸린 쌍둥이 프렌치 발코니와 부채살 채광창 대문이 기품을 드러내고, 좌우 3칸 후퇴 익랑이 균형미를 완성하는 12x9 석회암 저택.",
        "cat": "town",
        "interior": ["house", "library", "study"],
        "tags": _th_tags(
            "더블발코니", "프렌치발코니", "대칭석회암저택", "부르주아저택", "명문가주택",
            "double-balcony", "limestone-residence", "french-balcony", "symmetrical-facade",
        ),
        "width": 12,
        "height": 9,
        "stamps": [
            # Recessed Flanking 3w + 3w Limestone Wings (x=0..11 backing, y=1..7, baseline y=7)
            *_flat_parapet_deck(
                0, 1, 12, 2, slate_slabs,
                north_mid="c19_parapet_marble_n", south_mid="c19_parapet_marble_s",
            ),
            {"part": "dw_chimney_limestone_1x2", "x": 0, "y": 0},
            {"part": "dw_chimney_limestone_1x2", "x": 11, "y": 0},
            {"part": "c13_roof_potted_herbs_2x1", "x": 1, "y": 2},
            {"part": "c13_roof_potted_herbs_2x1", "x": 9, "y": 2},
            {
                "macro": "wall_span", "x": 0, "y": 4, "w": 12,
                "left": "rm_wall_marble2f_l",
                "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
                "right": "rm_wall_marble2f_r",
            },
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 0, "y": 4},
            {"part": "sl_win_balustrade_1w", "x": 1, "y": 4},
            {"part": "sl_win_balustrade_1w", "x": 10, "y": 4},
            {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 4},
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 4},
            {
                "macro": "wall_span", "x": 0, "y": 6, "w": 12,
                "left": "rm_wall_rustic1f_l",
                "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
                "right": "rm_wall_rustic1f_r",
            },
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 0, "y": 6},
            {"part": "sl_win_balustrade_1w", "x": 1, "y": 6},
            {"part": "sl_win_balustrade_1w", "x": 10, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},
            *_paved_walk(0, 3, 8, 8),
            *_paved_walk(8, 11, 8, 8),
            {"part": "c08_addon_marble_balustrade_2x1", "x": 0, "y": 8},
            {"part": "c08_addon_marble_balustrade_2x1", "x": 10, "y": 8},

            # Center Forward (+1 tile south to y=8!) 6w Double-Balcony Pavilion (x=3..8, y=0..8)
            *_flat_parapet_deck(
                3, 0, 6, 2, stone_slabs,
                north_mid="c19_parapet_marble_n", south_mid="c19_parapet_marble_s",
            ),
            {"part": "c08_crest_pediment_2x1", "x": 5, "y": 0},
            {"part": "c39_crown_skylight_rail_3x1", "x": 4, "y": 1},
            *_marble_eave_span(3, 3, 6),
            {
                "macro": "wall_span", "x": 3, "y": 4, "w": 6,
                "left": "rm_wall_marble2f_l",
                "mids": ["rm_wall_marble2f_mA", "rm_wall_marble2f_mB"],
                "right": "rm_wall_marble2f_r",
            },
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 3, "y": 4},
            {"part": "c08_win_french_balcony_2w", "x": 4, "y": 4},
            {"part": "c08_win_french_balcony_2w", "x": 6, "y": 4},
            {
                "macro": "band_span", "x": 3, "y": 6, "w": 6,
                "left": "rm_band_l", "mids": ["rm_band_m"], "right": "rm_band_r",
            },
            {"part": "c44_addon_fanlight_transom_2x1", "x": 5, "y": 6},
            {
                "macro": "wall_span", "x": 3, "y": 7, "w": 6,
                "left": "rm_wall_rustic1f_l",
                "mids": ["rm_wall_rustic1f_mA", "rm_wall_rustic1f_mB"],
                "right": "rm_wall_rustic1f_r",
            },
            {"part": "c39_sign_brass_plaque_1x1", "x": 3, "y": 7},
            {"part": "sl_win_balustrade_1w", "x": 4, "y": 7},
            {"part": "cavity_double_2x2", "x": 5, "y": 7},
            {"part": "sl_win_balustrade_1w", "x": 7, "y": 7},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 8, "y": 7},
        ],
        "doorEvents": [_double_oak_door(5, 7)],
    })

    # =========================================================================
    # 18. `c44_compact_slate_eave_cottage` — 소형 청석처마 코티지 타운하우스 (6x8)
    # Cozy 6x8 stepped cottage-townhouse: Forward Left 4w Pitched Blue-Slate &
    # Dormer Cottage-Townhouse + Recessed Right 2w Slate-Flat Pantry Nook!
    # =========================================================================
    buildings.append({
        "id": "c44_compact_slate_eave_cottage",
        "name": "소형 청석처마 코티지 타운하우스",
        "enName": "Compact Slate-Eave Cottage-Townhouse",
        "description": "청석 지붕 도머와 청석 처마 스커트를 두른 4칸 코티지 본채에 2칸 평지붕 다용도실이 아담하게 단차 결합된 6x8 소형 도심 외곽 타운하우스.",
        "cat": "town",
        "interior": ["house"],
        "tags": _th_tags(
            "소형타운하우스", "청석처마", "코티지타운하우스", "아담한돌집", "도머코티지",
            "compact-townhouse", "slate-eave", "cottage-townhouse", "small-home",
        ),
        "width": 6,
        "height": 8,
        "stamps": [
            # Recessed Right 2w Slate-Flat Pantry Nook (x=3..5 backing, visible x=4..5, y=1..6)
            *_flat_parapet_deck(3, 1, 3, 2, slate_slabs, west_parapet=False, east_parapet=True),
            {"part": "c01_chimney_brick_cottage_1x2", "x": 5, "y": 0},
            *_slate_eave_span(3, 4, 3, right_cap=True),
            {
                "macro": "wall_span", "x": 3, "y": 5, "w": 3,
                "left": "tc_wall_stone1f_mA",
                "mids": ["tc_wall_stone1f_mB"],
                "right": "tc_wall_stone1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 5},
            {"part": "tc_win_casement_lit_1w", "x": 4, "y": 5},
            *_paved_walk(3, 5, 7, 7),
            {"part": "c01_addon_flowerbed_2x1", "x": 4, "y": 7},

            # Forward Left 4w Slate-Hip & Dormer Cottage-Townhouse (x=0..3, y=0..7, baseline y=7)
            {"part": "sl_roof_hip_l", "x": 0, "y": 0},
            {"part": "sl_roof_hip_r", "x": 2, "y": 0},
            {"part": "c44_crown_slate_dormer_2x2", "x": 1, "y": 0},
            {
                "macro": "wall_span", "x": 0, "y": 3, "w": 4,
                "left": "ci_wall_plaster2f_l",
                "mids": ["ci_wall_plaster2f_mA", "ci_wall_plaster2f_mB"],
                "right": "ci_wall_plaster2f_r",
            },
            {"part": "ci_win_green_flowerbox_2w", "x": 1, "y": 3},
            *_slate_eave_span(0, 5, 4, right_cap=True),
            {
                "macro": "wall_span", "x": 0, "y": 6, "w": 4,
                "left": "tc_wall_stone1f_l",
                "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
                "right": "tc_wall_stone1f_r",
            },
            {"part": "c01_sign_home_wreath_1x1", "x": 0, "y": 6},
            {"part": "cavity_single_1x2", "x": 1, "y": 6},
            {"part": "c01_win_curtain_cottage_2w", "x": 2, "y": 6},
        ],
        "doorEvents": [_single_oak_door(1, 6)],
    })

    # =========================================================================
    # 19. `c44_ivy_scholars_townhouse` — 담쟁이 학자의 석조 타운하우스 (7x9)
    # Romantic 7x9 mossy-stone & ivy-draped scholar's townhouse with rooftop
    # brass telescope/skylight study & forward stepped iron-bay entrance wing!
    # =========================================================================
    buildings.append({
        "id": "c44_ivy_scholars_townhouse",
        "name": "담쟁이 학자의 석조 타운하우스",
        "enName": "Ivy-Walled Scholar's Townhouse",
        "description": "세월 깃든 이끼 석벽을 타고 오르는 푸른 담쟁이덩굴과 옥상 황동 천체망원경, 부엉이 서재 문장이 어우러진 7x9 인문학자·역사가의 고즈넉한 석조 타운하우스.",
        "cat": "town",
        "interior": ["house", "study", "library"],
        "tags": _th_tags(
            "학자의집", "담쟁이주택", "서재타운하우스", "이끼돌집", "고서재", "천체망원경",
            "scholar-townhouse", "ivy-house", "study-home", "mossy-stone", "library-house",
        ),
        "width": 7,
        "height": 9,
        "stamps": [
            # Recessed Left 4w Mossy-Stone Library & Rooftop Telescope Block (x=0..3, y=0..7, baseline y=7)
            *_flat_parapet_deck(0, 0, 4, 2, moss_slabs),
            {"part": "mc_chimney_1x2", "x": 0, "y": 0},
            {"part": "c17_roof_brass_telescope_2x2", "x": 1, "y": 0},
            {
                "macro": "wall_span", "x": 0, "y": 3, "w": 4,
                "left": "mc_wall_stucco2f_l",
                "mids": ["mc_wall_stucco2f_mA", "mc_wall_stucco2f_mB"],
                "right": "mc_wall_stucco2f_mA",
            },
            {"part": "tc2_vine_climb_1x2", "x": 0, "y": 3},
            {"part": "c05_win_arcane_stained_2w", "x": 1, "y": 3},
            {
                "macro": "band_span", "x": 0, "y": 5, "w": 4,
                "left": "mc_band_l", "mids": ["mc_band_m"], "right": "mc_band_m",
            },
            {
                "macro": "wall_span", "x": 0, "y": 6, "w": 4,
                "left": "mc_wall_field1f_l",
                "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
                "right": "mc_wall_field1f_mA",
            },
            {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 6},
            {"part": "mc_win_ivy_lit_2w", "x": 1, "y": 6},
            {"part": "c12_ao_seam_left_1x3", "x": 2, "y": 5},
            *_paved_walk(0, 3, 8, 8),
            {"part": "c01_addon_flowerbed_2x1", "x": 0, "y": 8},

            # Forward Right 4w Vine-Arbor & Bay-Window Scholar's Entry Wing (x=3..6, y=2..8, baseline y=8)
            *_flat_parapet_deck(3, 2, 4, 2, moss_slabs),
            {"part": "c20_roof_vine_arbor_3x1", "x": 3, "y": 2},
            {
                "macro": "wall_span", "x": 3, "y": 5, "w": 4,
                "left": "mc_wall_stucco2f_l",
                "mids": ["mc_wall_stucco2f_mA", "mc_wall_stucco2f_mB"],
                "right": "mc_wall_stucco2f_r",
            },
            {"part": "c17_sign_owl_book_1x1", "x": 3, "y": 5},
            {"part": "c44_win_iron_bay_planter_2w", "x": 4, "y": 5},
            {"part": "tc2_vine_climb_1x2", "x": 6, "y": 5},
            {
                "macro": "wall_span", "x": 3, "y": 7, "w": 4,
                "left": "mc_wall_field1f_l",
                "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
                "right": "mc_wall_field1f_r",
            },
            {"part": "c39_sign_brass_plaque_1x1", "x": 3, "y": 7},
            {"part": "cavity_arch_2x2", "x": 4, "y": 7},
            {"part": "mc_addon_ivy_wall_1x2", "x": 6, "y": 7},
        ],
        "doorEvents": [_arch_iron_door(4, 7)],
    })

    # =========================================================================
    # 20. `c44_grand_corner_estate` — 그랜드 도심 코너 석조 타운하우스 대저택 (12x10)
    # 3-plane grand urban corner estate:
    # - Plane 1 (Left x=0..3, baseline y=9): 3F Cupola & Mansard Corner Tower
    # - Plane 2 (Center x=4..8, baseline y=8): Marble-Parapet Main Hall + Stoop Stairs
    # - Plane 3 (Right x=9..11, baseline y=7): Recessed Walled Garden & Iron Gate!
    # =========================================================================
    buildings.append({
        "id": "c44_grand_corner_estate",
        "name": "그랜드 도심 코너 석조 타운하우스 대저택",
        "enName": "Grand Urban Corner Townhouse Estate",
        "description": "큐폴라 맨사드 3층 코너 타워, 대리석 난간과 부채살 채광창·현관 계단을 갖춘 중앙 본관, 철제 정원문 너머 비공개 정원 익랑이 3단 깊이로 펼쳐지는 12x10 최상급 도심 코너 대저택.",
        "cat": "town",
        "interior": ["house", "library", "study", "storeroom"],
        "tags": _th_tags(
            "도심대저택", "코너대저택", "타운하우스에스테이트", "3단단차저택", "명문가본가",
            "grand-townhouse", "urban-estate", "corner-estate", "three-plane", "mansard-tower",
        ),
        "width": 12,
        "height": 10,
        "stamps": [
            # Plane 3: Recessed Right 3w Walled Garden & Iron Gate Wing (x=8..11 backing, visible x=9..11, y=3..7)
            *_flat_parapet_deck(8, 3, 4, 2, copper_slabs, west_parapet=False, east_parapet=True),
            {"part": "c20_roof_cypress_urn_1x2", "x": 10, "y": 2},
            {
                "macro": "wall_span", "x": 8, "y": 6, "w": 4,
                "left": "ge_wall_plinth_m",
                "mids": ["ge_wall_plinth_m"],
                "right": "ge_wall_plinth_r",
            },
            {"part": "c44_arcade_garden_gate_2x2", "x": 9, "y": 6},
            {"part": "rd_ao_seam_right_1x2", "x": 9, "y": 6},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 11, "y": 6},
            *_paved_walk(8, 11, 8, 9),
            {"part": "c05_addon_herb_planters_2x1", "x": 9, "y": 9},
            {"part": "c08_addon_topiary_urn_1x2", "x": 11, "y": 8},

            # Plane 2: Center 5w Stepped Noble Main Hall & Stoop Entrance (x=3..8 backing, visible x=4..8, y=1..8)
            *_flat_parapet_deck(
                3, 1, 6, 2, stone_slabs,
                west_parapet=False, east_parapet=True,
                north_mid="c19_parapet_marble_n", south_mid="c19_parapet_marble_s",
            ),
            {"part": "c08_chimney_noble_pair_2x2", "x": 7, "y": 0},
            {"part": "c39_crown_skylight_rail_3x1", "x": 4, "y": 1},
            {
                "macro": "wall_span", "x": 3, "y": 4, "w": 6,
                "left": "rm_wall_marble2f_mA",
                "mids": ["rm_wall_marble2f_mB", "rm_wall_marble2f_mA"],
                "right": "rm_wall_marble2f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 4},
            {"part": "c08_win_french_balcony_2w", "x": 5, "y": 4},
            {"part": "sl_win_balustrade_1w", "x": 7, "y": 4},
            {
                "macro": "band_span", "x": 3, "y": 6, "w": 6,
                "left": "rm_band_m", "mids": ["rm_band_m"], "right": "rm_band_r",
            },
            {"part": "c44_addon_fanlight_transom_2x1", "x": 5, "y": 6},
            {
                "macro": "wall_span", "x": 3, "y": 7, "w": 6,
                "left": "rm_wall_rustic1f_mA",
                "mids": ["rm_wall_rustic1f_mB", "rm_wall_rustic1f_mA"],
                "right": "rm_wall_rustic1f_r",
            },
            {"part": "rd_ao_seam_right_1x2", "x": 4, "y": 7},
            {"part": "c39_sign_brass_plaque_1x1", "x": 4, "y": 7},
            {"part": "cavity_double_2x2", "x": 5, "y": 7},
            {"part": "sl_win_ashlar_day_2w", "x": 7, "y": 7},
            *_paved_walk(3, 8, 9, 9),
            {"part": "c44_addon_stoop_stairs_2x1", "x": 5, "y": 9},
            {"part": "c08_addon_marble_balustrade_2x1", "x": 7, "y": 9},

            # Plane 1: Forward Left 4w 3F Cupola & Mansard Corner Tower (x=0..3, y=0..9, baseline y=9)
            *_mansard_crown(0, 0, 4, 2, slate_slabs),
            {"part": "c08_crown_estate_cupola_2x2", "x": 1, "y": 0},
            {"part": "c44_crown_slate_dormer_2x2", "x": 1, "y": 3},
            {
                "macro": "wall_span", "x": 0, "y": 5, "w": 4,
                "left": "sl_wall_ashlar_l",
                "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
                "right": "sl_wall_ashlar_r",
            },
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 0, "y": 5},
            {"part": "c44_win_iron_bay_planter_2w", "x": 1, "y": 5},
            {
                "macro": "band_span", "x": 0, "y": 7, "w": 4,
                "left": "sl_band_cornice_l", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_r",
            },
            {
                "macro": "wall_span", "x": 0, "y": 8, "w": 4,
                "left": "sl_wall_plinth_l",
                "mids": ["sl_wall_plinth_m"],
                "right": "sl_wall_plinth_r",
            },
            {"part": "c44_addon_pilaster_quoin_1x2", "x": 0, "y": 8},
            {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 8},
            {"part": "c39_addon_lamp_bracket_1x2", "x": 3, "y": 8},
        ],
        "doorEvents": [_double_oak_door(5, 7)],
    })

    # Strict contract checks on all 20 recipes before compilation
    assert len(buildings) == 20, f"Expected 20 buildings, got {len(buildings)}"
    seen_ids: set[str] = set()
    for b in buildings:
        bid = b["id"]
        assert bid.startswith("c44_") and bid not in seen_ids, f"Duplicate/invalid id: {bid}"
        seen_ids.add(bid)
        assert b["cat"] == "town", f"{bid}: cat must be 'town'"
        bad_int = set(b["interior"]) - CANONICAL_INTERIORS
        assert not bad_int, f"{bid}: non-canonical interiors {bad_int}"

    return buildings


def _audit_zero_defects(buildings: list[dict[str, Any]], lib: UnifiedPartLibrary) -> None:
    """Anti-Prosecutor pixel audit across all 20 rendered buildings:
    - Zero interior sky/transparent pinholes trapped inside opaque masonry/roofs
    - Zero overhanging full-tile roof columns floating over empty air
    """
    from collections import deque
    from building_gen.combinator import LayeredTileAtlas

    atlas = LayeredTileAtlas()
    for b in buildings:
        res = lib.compile_building(b, atlas, render_images=True)
        arr = np.asarray(res["closedImage"])
        alpha = arr[:, :, 3] > 0
        h, w = alpha.shape

        # Flood-fill exterior transparent sky from top/left/right/bottom borders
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

        # Check bottom baseline row for zero 1-2px transparent slits between forward wall and sidewalk
        bot_row = alpha[h - 1, :]
        xs = np.where(bot_row)[0]
        assert len(xs) > 0, f"{b['id']}: empty bottom row!"
        bot_gaps = np.where(~bot_row[int(xs[0]) : int(xs[-1]) + 1])[0]
        assert len(bot_gaps) == 0, f"{b['id']}: bottom-row transparent slit pixels detected: {len(bot_gaps)}"

        # Check every tile column `tx`: no roof/wall column may float above empty bottom tiles
        tw, th = int(b["width"]), int(b["height"])
        col_has_ground = []
        for tx in range(tw):
            sub_bot = alpha[(th - 1) * 16 : th * 16, tx * 16 : (tx + 1) * 16]
            col_has_ground.append(bool(sub_bot.any()))
        assert all(col_has_ground), f"{b['id']}: floating/overhanging tile column detected: {col_has_ground}"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)

    saved_parts = author_c44_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_20_stone_townhomes()
    _audit_zero_defects(buildings, lib)

    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=16,  # #17 12x9 Double-Balcony Limestone Residence!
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
